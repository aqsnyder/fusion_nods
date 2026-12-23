#!/usr/bin/env python3
"""membus: does a fast parallel bus, such as LPDDR4, work with the tracks as they are routed?

    python3 hw/tools/membus.py hw/<board>          needs kicad-physics (hw/requirements-tools.txt); a few minutes; writes hw/<board>/<board>.membus/
    python3 hw/tools/membus.py hw/<board> --check  is the record about the board as it is now? Needs nothing but Python

It reads the bus of <board>.membus.toml from the board, cuts every track into pieces of half a millimetre and solves each piece's
cross-section with kicad-physics's field solver: its own capacitance and inductance, and those it shares with the tracks beside it.
Vias, pads and the lines inside the two packages come on top. The result is one network of a few thousand coils and capacitors.
Each driver steps once. From the steps follows the worst eye there can be: every other bit of the line and of all its neighbours
has the value that hurts most (peak distortion analysis). Each [[case]] is worked out twice:

    weak      slow edge, large pin capacitance, strong termination
    strong    fast edge, small pin capacitance, weak termination

A line works while its worst eye is open by the receiver's mask: so many millivolts, for so long. All lines of a byte have to be
open at once, because they share a strobe. What is left of that time beyond the mask is for jitter and for the strobe's place in it.
A controller that times every line by itself has more: left_alone_ps.
Not in it: noise on the supplies, gaps in the planes, and what only the makers' own models of the chips can tell.
"""
import fnmatch
import hashlib
import json
import math
import os
import re
import sys
import tomllib
from collections import defaultdict

STEP = 0.5                      # mm: the longest piece of track
REACH = 0.75                    # mm between two tracks' centre lines: further apart they don't matter
DT, SPAN = 2.0, 4000.0          # ps: one step of the calculation, and how long each driver's step is followed
OHM_MM = 0.045                  # a 0.09 mm track of 15 um copper at 1.25 GHz, where the current runs in the skin
VIA_NH, VIA_PF, BACK = 0.2, 0.2, 0.9        # nH per mm for each factor of e, pF per mm, and mm to the ground vias that carry the current back
PAD_PF = 0.07                   # a BGA pad over its plane


def files(folder):
    name = os.path.basename(os.path.normpath(folder))
    return name, {end: os.path.join(folder, name + end) for end in ('.kicad_pcb', '.membus.toml')}


def digests(paths):
    return {os.path.basename(p): hashlib.sha256(open(p, 'rb').read()).hexdigest() for p in paths.values()}


def state(folder):
    """("ok", "stale", "missing" or "failing", why) of the board's record."""
    name, paths = files(folder)
    at = os.path.join(folder, name + '.membus', 'summary.json')
    if not os.path.exists(at):
        return 'missing', f'no {name}.membus/: python3 hw/tools/membus.py hw/{name}'
    record = json.load(open(at, encoding='utf-8'))
    changed = [f for f, d in digests(paths).items() if record['files'].get(f) != d]
    if changed:
        return 'stale', f"{name}.membus/: {', '.join(changed)} changed since"
    over = [c['name'] for c in record['cases'] if c['status'] == 'over']
    return ('failing', 'the eye is too small: ' + '; '.join(over)) if over else ('ok', '')


class Copper:
    """The board's stack-up, planes and tracks, and the cross-sections already solved."""

    def __init__(self, path, own):
        import shapely
        from kicad_physics import board as kboard
        from kicad_physics.checks import impedance
        from kicad_physics.geometry import clean, fill_poly
        self.b, self.imp, self.known = kboard.load(path), impedance, {}
        self.gaps, self.mask = impedance._stack(self.b, impedance.settings({}), [])
        self.level = {name: k for k, name in enumerate(self.b.copper)}
        self.planes = {}
        for name, k in self.level.items():
            pours = [fill_poly(f) for f in self.b.fills if f.layer == name and f.net not in own]
            if pours:
                self.planes[k] = clean(shapely.unary_union(pours))
                shapely.prepare(self.planes[k])
        self.inside = lambda k, x, y: k in self.planes and shapely.contains_xy(self.planes[k], x, y)

    def beside(self, k, x, y):
        """The planes next to layer k at this place: (below, above), -1 for none."""
        last = len(self.b.copper) - 1
        down = next((j for j in range(k + 1, last + 1) if self.inside(j, x, y)), -1)
        up = next((j for j in range(k - 1, -1, -1) if self.inside(j, x, y)), -1)
        if down < 0 and up < 0:                                 # in the planes' clearance round a via
            down, up = (k + 1, -1) if k == 0 else (-1, k - 1) if k == last else (k + 1, k - 1)
        return down, up

    def modes(self, k, planes, w, gap=None):
        """(pF, nH) per mm: {'one': ..} of a single track, {'even': .., 'odd': ..} of two alike."""
        from kicad_physics.solvers import tline
        key = (k, planes, round(w, 3), gap)
        if key not in self.known:
            sec = self.imp._section(self.b, self.gaps, self.mask, k, *planes, w, gap)
            near = min(d - (sec.t if side else 0) for side, (d, shut) in enumerate(zip(sec.depths(), sec.planes())) if shut)
            fine = min(w, gap or w, near, 4 * sec.t)
            a, c = (tline._solve(sec, fine / n) for n in (4, 8))        # two grids, carried to the limit
            self.known[key] = {m: ((2 * c[m][0] - a[m][0]) * 8.8542e-3, 1.25664 / (2 * c[m][1] - a[m][1])) for m in a}
        return self.known[key]

    def net(self, name, chips):
        """A net's copper as a graph: points, pieces of track (point, point, layer, x0, y0, x1, y1, width), vias with their barrels
        (x, y, [point on each layer it serves]) and the point at each chip's pads {chip: [point, ..]}."""
        b = self.b
        tracks = [(self.level[t.layer], t.x1, t.y1, t.x2, t.y2, t.w) for t in b.tracks if t.net == name]
        pads = [(p.ref, self.level[layer], p.x, p.y) for p in b.all_pads() if p.net == name for layer in p.layers if layer in self.level]
        points, joints, vias, at_chip = [], [], [], {c: [] for c in chips}

        def point(k, x, y):
            for n, (kk, xx, yy, r) in joints:
                if kk == k and math.hypot(xx - x, yy - y) <= r:
                    return n
            joints.append((len(points), (k, x, y, 0.02)))
            points.append((k, x, y))
            return len(points) - 1
        for v in (v for v in b.vias if v.net == name):
            served = {k for k, x0, y0, x1, y1, _ in tracks for x, y in ((x0, y0), (x1, y1)) if math.hypot(x - v.x, y - v.y) <= v.size / 2 + 0.01}
            served |= {k for _, k, x, y in pads if math.hypot(x - v.x, y - v.y) < 0.25}
            on = []
            for k in sorted(served):
                on.append(len(points))
                joints.append((len(points), (k, v.x, v.y, v.size / 2 + 0.01)))
                points.append((k, v.x, v.y))
            vias.append((v.x, v.y, on))
        for ref, k, x, y in pads:
            n = point(k, x, y)
            joints.append((n, (k, x, y, 0.2)))
            if ref in chips:
                at_chip[ref].append(n)
        ends = [(point(k, x0, y0), point(k, x1, y1)) for k, x0, y0, x1, y1, _ in tracks]
        pieces = []
        for (a, z), (k, x0, y0, x1, y1, w) in zip(ends, tracks):
            long = math.hypot(x1 - x0, y1 - y0)
            if a == z or long < 1e-6:
                continue
            ux, uy = (x1 - x0) / long, (y1 - y0) / long
            cuts = [(0.0, a), (long, z)]                        # and wherever another track ends on this one
            for n, (kk, x, y) in enumerate(points):
                s = (x - x0) * ux + (y - y0) * uy
                if kk == k and n not in (a, z) and 0.02 < s < long - 0.02 and abs((x - x0) * uy - (y - y0) * ux) < w / 2:
                    cuts.append((s, n))
            cuts.sort()
            pieces += [(p, q, k, x0 + ux * s, y0 + uy * s, x0 + ux * e, y0 + uy * e, w) for (s, p), (e, q) in zip(cuts, cuts[1:]) if p != q]
        group = list(range(len(points)))

        def head(n):
            while group[n] != n:
                n = group[n]
            return n
        for a, z in [p[:2] for p in pieces] + [pair for _, _, on in vias for pair in zip(on, on[1:])]:
            group[head(a)] = head(z)
        while len({head(n) for on in at_chip.values() for n in on}) > 1:        # two round ends that overlap without meeting
            gap, a, z = min(((math.dist(p[1:], q[1:]), i, j) for i, p in enumerate(points) for j, q in enumerate(points[:i])
                             if p[0] == q[0] and head(i) != head(j)), default=(math.inf, 0, 0))
            if gap > 0.08:
                raise SystemExit(f"{name}: no copper all the way between {' and '.join(chips)}")
            pieces.append((a, z, points[a][0], *points[a][1:], *points[z][1:], 0.09))
            group[head(a)] = head(z)
        if not all(at_chip.values()):
            raise SystemExit(f"{name}: not at both of {' and '.join(chips)}")
        return points, pieces, vias, at_chip


class Bus:
    """The bus as a network. x holds the voltage of every node and the current of every coil: E dx/dt + A x = f, in V, A, ohm, pF, nH and ps."""

    def __init__(self, copper, nets, packages, ohm=None, gap=None, off=1.0):
        """ohm, gap: every line made this wide apart and this impedance instead of its own. off: the board's impedance is off by this factor."""
        from scipy.spatial import cKDTree
        self.nets, self.nodes, self.coils = nets, 0, []
        self.pF, self.nH, self.die, self.mm = defaultdict(float), defaultdict(float), {}, {}
        tracks, barrels = [], []
        for net in nets:
            points, pieces, vias, at_chip = copper.net(net, packages)
            base = self.nodes
            self.nodes += len(points)
            self.mm[net] = sum(math.hypot(p[5] - p[3], p[6] - p[4]) for p in pieces)
            for a, z, k, x0, y0, x1, y1, w in pieces:
                n, last = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / STEP)), base + a
                for i in range(n):
                    node = base + z if i == n - 1 else self.node()
                    s, e = i / n, (i + 1) / n
                    tracks.append((net, k, x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, w, last, node))
                    last = node
            z_of = copper.b.z
            for x, y, on in vias:
                for n in on:
                    self.ground(base + n, VIA_PF * 1.6 / len(on))
                for n, m in zip(on, on[1:]):
                    high = abs(z_of[copper.b.copper[points[n][0]]] - z_of[copper.b.copper[points[m][0]]])
                    barrels.append((net, x, y, high, self.coil(base + n, base + m, VIA_NH * math.log(BACK / 0.075) * high, 0.01)))
            for ref, (z0, ps) in packages.items():
                for n in at_chip[ref]:
                    self.ground(base + n, PAD_PF)
                    last, parts = base + n, max(2, round(ps / 8))
                    for _ in range(parts):
                        node = self.node()
                        self.coil(last, node, z0 * ps / parts * 1e-3, 0.0)
                        self.ground(last, ps / parts / z0 / 2)
                        self.ground(node, ps / parts / z0 / 2)
                        last = node
                    self.die.setdefault((net, ref), []).append(last)

        def scaled(pf, nh, z):
            f = (ohm / z if ohm else 1.0) * off
            return pf / f, nh * f
        own, place = [], []
        for net, k, x0, y0, x1, y1, w, a, z in tracks:
            long, planes = math.hypot(x1 - x0, y1 - y0), copper.beside(k, (x0 + x1) / 2, (y0 + y1) / 2)
            pf, nh = copper.modes(k, planes, w)['one']
            z0 = math.sqrt(nh * 1e3 / pf)
            pf, nh = scaled(pf, nh, z0)
            own.append((long, planes, z0, self.coil(a, z, nh * long, OHM_MM * long)))
            place.append(((x0 + x1) / 2, (y0 + y1) / 2))
            self.ground(a, pf * long / 2)
            self.ground(z, pf * long / 2)
        for i, j in sorted(cKDTree(place).query_pairs(REACH + STEP)):
            p, q = tracks[i], tracks[j]
            if p[0] == q[0] or p[1] != q[1]:
                continue
            (long, planes, z0, coil), (other, _, _, coil2) = own[i], own[j]
            ux, uy, vx, vy = (p[4] - p[2]) / long, (p[5] - p[3]) / long, (q[4] - q[2]) / other, (q[5] - q[3]) / other
            along = ux * vx + uy * vy
            s = sorted((x - p[2]) * ux + (y - p[3]) * uy for x, y in (q[2:4], q[4:6]))
            both = min(long, s[1]) - max(0.0, s[0])
            apart = abs((place[j][0] - place[i][0]) * uy - (place[j][1] - place[i][1]) * ux)
            w = (p[6] + q[6]) / 2
            if abs(along) < 0.94 or both < 1e-3 or not w < apart < REACH:
                continue
            space = gap or max(0.05, round((apart - w) / 0.03) * 0.03)
            pair, one = copper.modes(p[1], planes, w, space), copper.modes(p[1], planes, w)['one']
            (ce, le), (co, lo) = pair['even'], pair['odd']
            share, mutual = scaled((co - ce) / 2, (le - lo) / 2, z0)
            more = scaled((ce + co) / 2 - one[0], 0.0, z0)[0]       # a neighbour also adds a little to the track's own
            self.nH[coil, coil2] += math.copysign(mutual * both, along)
            for n, m in ((p[7], q[7]), (p[8], q[8])) if along > 0 else ((p[7], q[8]), (p[8], q[7])):
                self.pF[min(n, m), max(n, m)] -= share * both / 2
                self.ground(n, more * both / 2)
                self.ground(m, more * both / 2)
        for i, (net, x, y, high, coil) in enumerate(barrels):
            for net2, x2, y2, high2, coil2 in barrels[:i]:
                d = math.hypot(x - x2, y - y2)
                if net != net2 and d < BACK:
                    self.nH[coil2, coil] += 0.7 * VIA_NH * math.log(BACK / d) * min(high, high2)

    def node(self):
        self.nodes += 1
        return self.nodes - 1

    def ground(self, node, pf):
        self.pF[node, node] += pf

    def coil(self, a, z, nh, ohm):
        self.coils.append((a, z, nh, ohm))
        return len(self.coils) - 1

    def steps(self, drivers, watch, resistors, capacitors, edge):
        """The voltage at every watched node when each driver alone goes to 1 V behind its own resistor: [time, watched, driver].
        drivers: [(node, ohm, sign), ...] lists, one per signal, because a strobe drives two lines."""
        import numpy as np
        from scipy import sparse
        from scipy.sparse.linalg import splu
        n, size = self.nodes, self.nodes + len(self.coils)
        e = [(i, j, v) for (i, j), v in self.pF.items()] + [(j, i, v) for (i, j), v in self.pF.items() if i != j]
        e += [(i, i, v) for i, v in capacitors]
        e += [(n + k, n + k, nh * 1e3) for k, (_, _, nh, _) in enumerate(self.coils)]
        e += [t for (p, q), v in self.nH.items() for t in ((n + p, n + q, v * 1e3), (n + q, n + p, v * 1e3))]
        a = [(i, i, 1 / ohm) for i, ohm in resistors]
        for k, (p, q, _, ohm) in enumerate(self.coils):
            a += [(p, n + k, 1.0), (q, n + k, -1.0), (n + k, p, -1.0), (n + k, q, 1.0), (n + k, n + k, ohm)]
        E, A = (sparse.csc_matrix((v, (i, j)), shape=(size, size)) for i, j, v in (zip(*e), zip(*a)))
        lu, right = splu((E / DT + A / 2).tocsc()), (E / DT - A / 2).tocsr()
        push = np.zeros((size, len(drivers)))
        for c, ends in enumerate(drivers):
            for node, ohm, sign in ends:
                push[node, c] = sign / ohm
        rise = [0.5 - 0.5 * math.cos(math.pi * min(t * DT / edge, 1)) for t in range(int(SPAN / DT) + 1)]
        x, out = np.zeros_like(push), np.zeros((len(rise), len(watch), len(drivers)), dtype=np.float32)
        for t in range(1, len(rise)):
            x = lu.solve(right @ x + push * (rise[t] + rise[t - 1]) / 2)
            out[t] = x[watch]
        return out


CORNERS = {'weak': dict(edge=1, pf=1, driver=1.1, load=0.9), 'strong': dict(edge=0, pf=0, driver=0.9, load=1.1)}


def signals(nets):
    """{signal: [(net, sign), ...]}: a single line, or the two of a pair, which carry opposite bits."""
    out = {}
    for net in nets:
        pair = net[:-2] + net[-2:].replace('_P', '_N')
        if net.endswith('_P') and pair in nets:
            out[net[:-2]] = [(net, 1.0), (pair, -1.0)]
        elif not (net.endswith('_N') and net[:-2] + '_P' in nets):
            out[net] = [(net, 1.0)]
    return out


def respond(bus, case, cfg, corner):
    """Every signal's step at every receiver, in volts: ([time, receiver, signal], signals, receivers as (signal, die)).
    A pair's receiver sees the difference of its two lines."""
    import numpy as np
    c, sig = CORNERS[corner], signals(bus.nets)
    source, sink = case['from'], case['to']
    ohm, load = case['driver_ohm'] * c['driver'], case['load_ohm'] * c['load']
    volts = case.get('open_V', cfg['swing_V'] * (1 + case['driver_ohm'] / (case['load_ohm'] or math.inf)))
    pins = {n: chip for (_, chip), nodes in bus.die.items() for n in nodes}
    drivers = [[(bus.die[net, source][0], ohm, sign * volts) for net, sign in ends] for ends in sig.values()]
    resistors = [(node, ohm) for ends in drivers for node, _, _ in ends] + [(n, load) for n, chip in pins.items() if chip == sink and load]
    capacitors = [(n, cfg['chip'][chip]['pF'][c['pf']]) for n, chip in pins.items()]
    receivers = [(name, d) for name, ends in sig.items() for d in range(len(bus.die[ends[0][0], sink]))]
    watch = [(bus.die[net, sink][d], r, sign) for r, (name, d) in enumerate(receivers) for net, sign in sig[name]]
    seen = bus.steps(drivers, [node for node, _, _ in watch], resistors, capacitors, cfg['edge_ps'][c['edge']])
    out = np.zeros((len(seen), len(receivers), len(sig)), seen.dtype)
    for i, (_, r, sign) in enumerate(watch):
        out[:, r] += sign * seen[:, i]
    return out, list(sig), receivers, {name for name, ends in sig.items() if len(ends) > 1}


def bits(step, ui):
    """The answer to one bit of `ui` time steps, from the step answer, cut into bits: [place in the bit, bit, ...]."""
    import numpy as np
    late = np.concatenate([np.zeros((ui, *step.shape[1:]), step.dtype), step])
    pulse = np.concatenate([step, np.repeat(step[-1:], ui, axis=0)]) - late
    n = len(pulse) // ui
    return pulse[:n * ui].reshape(n, ui, *step.shape[1:]).swapaxes(0, 1)


def eyes(step, names, receivers, pairs, lane, ui):
    """The worst eye of every receiver: {receiver: (lowest one, highest zero)} over time from the driver's step, V."""
    import numpy as np
    cut = bits(step, ui)
    low, high = np.minimum(cut, 0).sum(1), np.maximum(cut, 0).sum(1)            # [place, receiver, signal]
    out = {}
    for r, who in enumerate(receivers):
        me = names.index(who[0])
        down, up = low[:, r, me].copy(), high[:, r, me].copy()
        for j, name in enumerate(names):
            if j != me:                     # its own byte switches in step with it, a strobe and the other bytes at any time
                together = lane[name] == lane[who[0]] and not {name, who[0]} & pairs
                down += low[:, r, j] if together else low[:, r, j].min()
                up += high[:, r, j] if together else high[:, r, j].max()
        own = cut[:, :, r, me].T.ravel()
        place = np.arange(len(own)) % ui
        out[who] = own + down[place] - np.minimum(own, 0), up[place] - np.maximum(own, 0)
    return out


def windows(worst, middle, half):
    """{receiver: (from, to)}, ps after the driver's step: where even the worst eye is open by `half` above and below `middle`, V."""
    import numpy as np
    out = {}
    for who, (one, zero) in worst.items():
        held = (one >= middle + half) & (zero <= middle - half)
        if held.any():
            k = int(np.argmax(np.where(held, one - zero, -9)))
            shut = np.flatnonzero(~held)
            before, after = shut[shut < k], shut[shut > k]
            out[who] = (DT * (before[-1] + 1 if len(before) else 0), DT * (after[0] - 1 if len(after) else len(held) - 1))
        else:
            out[who] = (0.0, 0.0)
    return out


def judge(answer, lanes, case, ui):
    """The receiver's middle voltage that leaves the most time to the data lines, and what is left there."""
    import numpy as np
    step, names, receivers, pairs = answer
    lane = {s: next(k for k, nets in lanes.items() if any(fnmatch.fnmatch(n, p) for p in nets for n in (s, s + '_P'))) for s in names}
    worst = {who: eye for who, eye in eyes(step, names, receivers, pairs, lane, ui).items() if who[0] not in pairs}
    best = None
    for middle in np.arange(0.08, 0.40, 0.0044):                                # the memory sets it in such steps
        w = windows(worst, middle, case['mask_mV'] / 2e3)
        together = {k: (max(a for who, (a, _) in w.items() if lane[who[0]] == k), min(z for who, (_, z) in w.items() if lane[who[0]] == k))
                    for k in dict.fromkeys(lane[who[0]] for who in w)}
        left = min(z - a for a, z in together.values()) - case['mask_UI'] * ui * DT
        if best is None or left > best['left_ps']:
            best = {'left_ps': left, 'middle_V': float(middle), 'windows': w, 'lanes': together}
    tight = min(best['windows'], key=lambda who: best['windows'][who][1] - best['windows'][who][0])
    a, z = best['windows'][tight]
    one, zero = worst[tight]
    k = int((a + z) / 2 / DT)
    return {**best, 'tight': tight, 'eye_ps': z - a, 'eye_mV': 1e3 * float(one[k] - zero[k]), 'worst': worst, 'lane': lane}


def strobes(answer, ui):
    """{pair: how far it swings at the receiver, mV from peak to peak}, while it toggles with every bit and all other lines do the worst."""
    import numpy as np
    step, names, receivers, pairs = answer
    cut, twice = bits(step, ui), bits(np.concatenate([step, np.repeat(step[-1:], 2 * ui, axis=0)]), ui)
    low, high = np.minimum(cut, 0).sum(1).min(0), np.maximum(cut, 0).sum(1).max(0)
    out = {}
    for r, who in enumerate(receivers):
        if who[0] in pairs:
            me = names.index(who[0])
            swing = twice[:, ::2, r, me].sum(1), twice[:, 1::2, r, me].sum(1)       # the bit now, and the bit before
            wave, others = np.concatenate(swing), [j for j in range(len(names)) if j != me]
            out[who] = 1e3 * float(wave.max() - wave.min() + low[r, others].sum() - high[r, others].sum())
    return out


def main(folder):
    name, paths = files(folder)
    cfg = tomllib.load(open(paths['.membus.toml'], 'rb'))
    lanes = {k: v if isinstance(v, list) else [v] for k, v in cfg['lane'].items()}
    out = os.path.join(folder, name + '.membus')
    os.makedirs(out, exist_ok=True)
    for old in os.listdir(out):
        os.remove(os.path.join(out, old))
    on_board = sorted(set(re.findall(r'\(net "([^"]+)"\)', open(paths['.kicad_pcb'], encoding='utf-8').read())))
    copper = Copper(paths['.kicad_pcb'], {n for n in on_board if any(fnmatch.fnmatch(n, p) for ps in lanes.values() for p in ps)})
    packages = {ref: tuple(c['package']) for ref, c in cfg['chip'].items()}
    built, results, drawn = {}, [], []
    print('| Case | Tightest line | Its worst eye (ps) | (mV) | Its byte together (ps) | The mask (ps) | Left (ps) | Strobes (mV) |\n|---|---|---|---|---|---|---|---|')
    for case in cfg['case']:
        mine = {k: lanes[k] for k in case['lanes']}
        key = (tuple(case['lanes']), case.get('line_ohm'), case.get('line_gap'))
        if key not in built:
            nets = [n for n in on_board if any(fnmatch.fnmatch(n, p) for ps in mine.values() for p in ps)]
            built[key] = Bus(copper, nets, packages, *key[1:], off=cfg['board_off'])
        bus, ui_ps = built[key], case.get('bits', 1) * 1e3 / cfg['gbit_s']
        found, sweep = {}, {}
        for corner in CORNERS:
            answer = respond(bus, case, cfg, corner)
            found[corner] = judge(answer, mine, case, round(ui_ps / DT))
            found[corner].update(answer=answer, strobes=strobes(answer, round(1e3 / cfg['gbit_s'] / DT)))
            for rate in case.get('rates', []):
                left = judge(answer, mine, case, round(case.get('bits', 1) * 1e3 / rate / DT))['left_ps']
                sweep[rate] = min(sweep.get(rate, math.inf), left)
        corner = min(found, key=lambda c: found[c]['left_ps'])
        f = found[corner]
        spare, strobe = cfg['spare_UI'] * ui_ps, min(min(g['strobes'].values()) for g in found.values())
        r = {'name': case['name'], 'status': 'shown' if case.get('only_show') else 'ok' if f['left_ps'] >= spare and strobe >= case['pair_mV'] else 'over', 'corner': corner,
             'bit_ps': ui_ps, 'mask': {'mV': case['mask_mV'], 'ps': case['mask_UI'] * ui_ps}, 'tightest': f['tight'][0], 'eye_ps': f['eye_ps'], 'eye_mV': round(f['eye_mV']),
             'lanes_ps': {k: z - a for k, (a, z) in f['lanes'].items()}, 'middle_mV': round(1e3 * f['middle_V']), 'left_ps': f['left_ps'], 'asked_ps': spare,
             'left_alone_ps': min(g['eye_ps'] for g in found.values()) - case['mask_UI'] * ui_ps,
             'strobe_mV': round(strobe), 'strobe_asked_mV': case['pair_mV'],
             'left_by_corner_ps': {c: found[c]['left_ps'] for c in found}, 'left_by_gbit_s': sweep,
             'windows_ps': {f'{n}' + (f' ({d + 1})' if len(bus.die[n, case['to']]) > 1 else ''): list(w) for (n, d), w in f['windows'].items()}}
        results.append(r)
        drawn.append((case, r, f))
        print('| %s | %s | %.0f | %d | %.0f | %.0f | %.0f | %d |' % (r['name'], r['tightest'], r['eye_ps'], r['eye_mV'], min(r['lanes_ps'].values()), r['mask']['ps'], r['left_ps'], r['strobe_mV']), flush=True)
    draw(out, cfg, drawn)
    summary = {'made_by': "hw/tools/membus.py, on kicad-physics's field solver", 'files': digests(paths), 'gbit_s': cfg['gbit_s'],
               'mm': {n: round(v, 1) for b in built.values() for n, v in b.mm.items()}, 'cases': results}
    with open(os.path.join(out, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    return any(r['status'] == 'over' for r in results)


INK, SOFT, GRID, BLUE, ORANGE, BAND = '#191919', '#666666', '#dddddd', '#257de0', '#f47230', '#eeeeea'      # as in mechanical/optics/figures.py


def draw(out, cfg, drawn):
    """eyes.png: random bits on every line, seen at the tightest one; its worst eye; and in the middle the mask. windows.png: when each line is open."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.patches import Rectangle
    plt.rcParams.update({'font.family': ['Liberation Sans', 'DejaVu Sans'], 'font.size': 10.5, 'text.color': INK, 'axes.edgecolor': SOFT, 'axes.labelcolor': SOFT,
                         'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.linewidth': 0.8})
    shown = [d for d in drawn if d[0].get('eye')]
    fig, axes = plt.subplots(1, len(shown), figsize=(5.4 * len(shown), 3.7), sharey=True, squeeze=False)
    for ax, (case, r, f) in zip(axes[0], shown):
        step, names, receivers, _ = f['answer']
        ui, row = round(r['bit_ps'] / DT), receivers.index(f['tight'])
        cut = bits(step[:, row], ui)
        pulse = cut.swapaxes(0, 1).reshape(-1, len(names))
        rng = np.random.default_rng(1)
        many = 420
        wave = np.zeros(many * ui + len(pulse))
        for j in range(len(names)):
            train = np.zeros(many * ui)
            train[::ui] = rng.integers(0, 2, many)
            wave += np.fft.irfft(np.fft.rfft(train, len(wave)) * np.fft.rfft(pulse[:, j], len(wave)), len(wave))
        a, z = r['windows_ps'][next(k for k in r['windows_ps'] if k.split(' (')[0] == f['tight'][0])]
        mid = round((a + z) / 2 / DT)
        t = (np.arange(2 * ui) - ui) * DT
        for n in range(12, many - 2):
            ax.plot(t, 1e3 * wave[n * ui + mid - ui:n * ui + mid + ui], color=BLUE, lw=0.5, alpha=0.10, rasterized=True)
        one, zero = f['worst'][f['tight']]
        near = np.arange(mid - ui // 2, mid + ui // 2)
        held = one[near] > zero[near]
        for edge in (one, zero):
            ax.plot((near[held] - mid) * DT, 1e3 * edge[near[held]], color=ORANGE, lw=1.6)
        wide, high = r['mask']['ps'], r['mask']['mV']
        ax.add_patch(Rectangle((-wide / 2, r['middle_mV'] - high / 2), wide, high, fc=BAND, ec=INK, lw=1.0, zorder=5))
        ax.text(0, r['middle_mV'], f'{wide:.0f} ps\n{high:.0f} mV', ha='center', va='center', fontsize=9.5, zorder=6)
        ax.set_title(case['eye'] + ', ' + f['tight'][0].removeprefix('DDR_'), fontsize=11.5, color=INK, loc='left')
        ax.set_xlim(t[0], t[-1])
        ax.set_xlabel('ps')
        ax.grid(color=GRID, lw=0.7)
        ax.set_axisbelow(True)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
    axes[0][0].set_ylabel('mV')
    fig.tight_layout()
    fig.savefig(os.path.join(out, 'eyes.png'), dpi=170)
    plt.close(fig)
    case, r, f = next(d for d in drawn if d[0].get('eye'))
    groups = case['lanes']
    rows = max(sum(1 for who in f['windows'] if f['lane'][who[0]] == g) for g in groups)
    fig, axes = plt.subplots(1, len(groups), figsize=(10.8, 0.235 * rows + 1.35), sharex=True, squeeze=False)
    first = min(a for a, _ in f['windows'].values())
    for ax, g in zip(axes[0], groups):
        mine = sorted((who for who in f['windows'] if f['lane'][who[0]] == g), key=lambda who: ('DQ' not in who[0], len(who[0]), who[0]))
        a, z = f['lanes'][g]
        ax.axvspan(a - first, z - first, color=BAND, lw=0)
        for y, who in enumerate(mine):
            s, e = f['windows'][who]
            ax.plot([s - first, e - first], [y, y], color=BLUE, lw=5, solid_capstyle='butt')
        ax.set_yticks(range(len(mine)), [who[0].removeprefix('DDR_').removesuffix('_A').removesuffix('_B') for who in mine], fontsize=9)
        ax.set_ylim(rows - 0.4, -1.5)
        ax.text((a + z) / 2 - first, -1.0, f'{z - a:.0f} ps together', ha='center', va='center', fontsize=9.5)
        ax.set_title(cfg.get('lane_names', {}).get(g, g), fontsize=11, color=INK, loc='left')
        ax.set_xlabel('ps')
        ax.tick_params(length=0)
        for side in ('top', 'right', 'left'):
            ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(out, 'windows.png'), dpi=170)
    plt.close(fig)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--check']
    if len(args) != 1:
        raise SystemExit(__doc__)
    if '--check' in sys.argv:
        word, why = state(args[0])
        print(word, why)
        sys.exit(word != 'ok')
    sys.exit(main(args[0]))

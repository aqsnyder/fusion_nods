"""routing: the copper of the main board. `build` places the parts, puts a via at every pad of a supply net, draws the
fixed stubs and writes the router's input; `finish` reads the router's answer, draws the tracks, and pours the planes.
Called by layout.py."""
import json
import math
import os
import sys

import pcbnew

import design
import place as P
import widen

Y = sys.modules['__main__']                                 # layout.py, which runs this ('import layout' finds board C's)

L, MM, mm, F, B = Y.L, Y.MM, Y.mm, Y.F, Y.B
SIG = Y.SIG
ALL = (1 << len(SIG)) - 1
TOP, BOT = 1, 1 << (len(SIG) - 1)
GRID = 0.05
CLR = 0.09
TRACK, WIDE, PAIR_W, PAIR_OFF = 0.09, 0.2, 0.08, 0.085
VIA_PAIR = 0.25
VR = 0.185                                                  # via radius that keeps tracks 0.2 mm from the hole
# nets that live on the two supply planes; each of their pads gets a via
PLANES = ('GND', '+0V95', '+0V85', '+1V1', '+1V8', '+3V3', '+3V3_FPGA', '+3V3_CORE', '+3V8', '+5V3', 'VIN_SYS', 'VBAT', 'VBUS',
          'VPOD_L', 'VPOD_R', '+1V8_MIPI')
WIDES = ('+0V95_A', '+0V85_PLL', '3V3_CORE_SW', 'CORE_VBUS')
ESCAPE = {'U%d.%d' % (u, p) for u in range(6, 13) for p in (3, 4, 5, 6, 7)} - {'U8.6', 'U11.6', 'U9.6', 'U9.5'} | {'U4.9', 'J4.26', 'J5.26', 'J4.27', 'J5.27', 'J4.28', 'J5.28'}
CK_X, CK_Y = -15.9, (1.6, -1.65)                            # the clock runs between columns 8 and 9 of the DRAM
CK_LAYER = 2
ZONE = (-18.95, -7.0, -9.65, 7.0)


def pairs():
    """name -> (P net, N net) of every pair that is routed as one."""
    nets = {n for q in design.parts().values() for n in q.nets.values() if n}
    out = {}
    for n in sorted(nets):
        if n.endswith('_P') and n[:-2] + '_N' in nets and n.startswith(('DSI_', 'CSI_', 'DDR_')):
            out[n[:-2]] = (n, n[:-2] + '_N')
    return out


class Space:
    """Fixed copper, for finding room for a via: boxes and circles in a coarse grid of buckets."""

    def __init__(self):
        self.b = {}
        self.out = []

    def add(self, net, mask, clr, x0, y0, x1, y1, r=0.0, hole=0.0):
        s = (net, mask, clr, x0, y0, x1, y1, r, hole)
        self.out.append(s)
        for i in range(int((x0 - r + 100) // 1), int((x1 + r + 100) // 1) + 1):
            for j in range(int((y0 - r + 100) // 1), int((y1 + r + 100) // 1) + 1):
                self.b.setdefault((i, j), []).append(s)

    def near(self, x, y):
        seen = set()
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for s in self.b.get((int((x + 100) // 1) + i, int((y + 100) // 1) + j), ()):
                    if id(s) not in seen:
                        seen.add(id(s))
                        yield s

    def via_ok(self, net, x, y):
        for n, mask, clr, x0, y0, x1, y1, r, hole in self.near(x, y):
            d = math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) - r
            if n != net and d < clr + VR - 1e-6:
                return False
            if hole and x0 == x1 and d + r < 0.075 + hole + 0.25 - 1e-6:    # drill to drill; a slot's pad is wide enough
                return False
        return True

    def seg_ok(self, net, mask, a, b, w):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05))
        for k in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            for nn, m, clr, x0, y0, x1, y1, r, hole in self.near(x, y):
                if nn != net and m & mask and math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) - r < clr + w / 2 - 1e-6:
                    return False
        return True


def frame(bb):
    return (mm(bb.GetLeft()) - L.ORIGIN[0], mm(bb.GetTop()) - L.ORIGIN[1], mm(bb.GetRight()) - L.ORIGIN[0], mm(bb.GetBottom()) - L.ORIGIN[1])


# stand-in bodies for KiCad's own footprints that have none (sizes in mklib.py)
BODIES = {'U4': 'QFN-48_7x7mm_standin.step', 'U20': 'Texas_RSW0010A_standin.step', 'X1': 'ECS-2520MV_standin.step'}


def load():
    """A fresh board with every part where placed.json has it."""
    comps, libs = L.read_netlist(), L.lib_table()
    where = json.load(open(Y.PLACED))
    Y.fresh_board()
    bd = L.Board(pcbnew.LoadBoard(L.PCB))
    for ref, c in sorted(comps.items()):
        if not c['board'] or not c['footprint']:
            continue
        lib, name = c['footprint'].split(':')
        at = where.get(ref)
        fp = L.make_footprint(bd, c, libs)
        bd.b.Add(fp)
        bd.fps[ref] = fp
        L.place(fp, *(at or Y.PLACE[ref]))
        if ref.startswith('TP'):
            fp.SetExcludedFromPosFiles(False)                     # the fab's position file wants every pad in the schematic
        if ref in BODIES:
            m = pcbnew.FP_3DMODEL()                               # a loop over Models() gives copies
            m.m_Offset, m.m_Rotation, m.m_Scale = (getattr(fp.Models()[0], q) for q in ('m_Offset', 'm_Rotation', 'm_Scale'))
            m.m_Filename = '${KIPRJMOD}/../lib/3d_models/' + BODIES[ref]
            fp.Models().clear()
            fp.Models().push_back(m)
    Y.outline(bd)
    return bd


def pad_list(bd):
    """(ref, number, net, mask, box, round, hole) of every pad."""
    out = []
    for ref, fp in bd.fps.items():
        side = TOP if fp.GetLayer() == F else BOT
        for p in fp.Pads():
            box = frame(p.GetBoundingBox())
            hole = mm(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2 if p.HasHole() else 0
            mask = ALL if p.HasHole() else side
            if not hole and not p.IsOnLayer(F) and not p.IsOnLayer(B):
                continue                                          # paste only
            if ref in Y.QUIET and round(p.GetOrientation().AsDegrees()) % 90:      # as six round pieces: its box would be far too large
                a = math.radians(p.GetOrientation().AsDegrees())
                w, h = mm(p.GetSize().x) / 2, mm(p.GetSize().y) / 2
                k = 0.5 * h                                       # radius of its corners
                for u, v, r in [(s * (w - k), t * (h - k), k) for s in (-1, 1) for t in (-1, 1)] + [(s * (w - h), 0, h) for s in (-1, 1)]:
                    x, y = (box[0] + box[2]) / 2 + u * math.cos(a) + v * math.sin(a), (box[1] + box[3]) / 2 - u * math.sin(a) + v * math.cos(a)
                    r += 0.007
                    out.append((ref, p.GetNumber(), p.GetNetname(), mask, (x - r, y - r, x + r, y + r), True, 0))
                continue
            out.append((ref, p.GetNumber(), p.GetNetname(), mask, box, p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE, hole))
    return out


def grid(v):
    return round(round(v / GRID) * GRID, 4)


POD_SHELL = (-6.0, -4.4, -2.8, -0.8, 0.8, 2.8, 4.4, 6.0)     # the shell's pads in front of J4's and J5's contacts


def pod_end(sp, name, ref, a, b, s):
    """The same for a screen connector: the pair closes up in front of its contacts, passes between two of the shell's pads
    and changes layer beyond them."""
    at = Y.PLACE[ref]
    ax, bx = (a[0] + a[2]) / 2, (b[0] + b[2]) / 2
    x0, top = (ax + bx) / 2, min(a[1], b[1])
    lo = max(at[0] + q for q in POD_SHELL if at[0] + q < x0) + 0.225 + CLR + PAIR_OFF + PAIR_W / 2 + 0.005
    hi = min(at[0] + q for q in POD_SHELL if at[0] + q > x0) - 0.225 - CLR - PAIR_OFF - PAIR_W / 2 - 0.005
    lane, front = min(max(x0, lo), hi), at[1] - 3.52
    for _, x, out in sorted((1.5 * abs(i) + j, x0 + i * 0.05, 0.2 + j * 0.05) for i in range(-30, 31) for j in range(50)):
        x, y = grid(x), grid(front - out)
        turn = y + 0.25 + abs(x - lane)                         # 45 degrees from there
        if turn > front:
            continue
        pts, ends = {}, []
        for i, (px, q) in enumerate(((ax, s), (bx, -s))):
            v = (round(x + q * VIA_PAIR, 4), y)
            near = lane + q * PAIR_OFF
            pts[i] = [(px, top + 0.3), (px, top + 0.05), (near, top + 0.05 - abs(px - near))]
            pts[i] += shifted([(lane, front), (lane, turn), (x, y + 0.25), (x, y)], -q * PAIR_OFF)[1:3] + [v]
            ends.append(v)
        if not all(sp.via_ok(name, *v) for v in ends):
            continue
        if all(sp.seg_ok(name, BOT, p, q, PAIR_W) for i in (0, 1) for p, q in zip(pts[i], pts[i][1:])):
            return pts, ends, -1
    raise SystemExit('no way out of %s for %s' % (ref, name))


def connector_end(bd, sp, name, ref, pins):
    """The way out of a flat cable or coax connector on the bottom, for the pair whose P pad is pins[0] and N pad pins[1]: two
    vias in front of it, as near as the other copper lets them be. Returns the tracks and the vias."""
    a, b = bd.pad_box('%s.%s' % (ref, pins[0])), bd.pad_box('%s.%s' % (ref, pins[1]))
    ax, bx = (a[0] + a[2]) / 2, (b[0] + b[2]) / 2
    x0 = (ax + bx) / 2
    s = 1 if ax > bx else -1
    if ref in ('J6', 'J7', 'J8'):                                # a little nearer to its partner, away from the ground pin's via
        if a[1] > b[1]:
            ax -= 0.02 * s
        else:
            bx += 0.02 * s
    if ref in ('J4', 'J5'):
        return pod_end(sp, name, ref, a, b, s)
    spots = [(1.5 * abs(i) + j, x0 + i * 0.05, 0.45 + j * 0.05, -1) for i in range(-28, 29) for j in range(60)]
    for _, x, out, way in sorted(spots):
        top = min(a[1], b[1]) if way < 0 else max(a[3], b[3])
        x, y, edge = grid(x), grid(top + way * out), top + way * 0.12
        pts, ends = {}, []
        for i, (box, px, q) in enumerate(((a, ax, s), (b, bx, -s))):
            v = (round(x + q * VIA_PAIR, 4), y)
            pts[i] = [(px, (box[1] + box[3]) / 2), (px, edge)]
            if abs(x - x0) > 0.03 or out > 0.6:
                turn = y - way * (0.25 + abs(x - x0))              # 45 degrees from there
                if (turn - edge) * way < 0.2:
                    break
                pts[i] += shifted([(x0, edge + way * 0.2), (x0, turn), (x, y - way * 0.25), (x, y)], way * q * PAIR_OFF)[:3]
            pts[i].append(v)
            ends.append(v)
        if len(ends) < 2 or not all(sp.via_ok(name, *v) for v in ends):
            continue
        if not all(sp.seg_ok(name, BOT, p, q, PAIR_W) for i in (0, 1) for p, q in zip(pts[i], pts[i][1:])):
            continue
        if any(n != name and m == ALL and math.hypot(max(u0 - x, 0, x - u1), max(v0 - y - way * 0.4, 0, y + way * 0.4 - v1)) - q < 0.215 for n, m, _, u0, v0, u1, v1, q, _ in sp.near(x, y + way * 0.4)):
            continue
        return pts, ends, way
    x, y = grid(x0), grid(min(a[1], b[1]) - 1.05)
    for dx in (-VIA_PAIR, VIA_PAIR):
        for q in sp.near(x + dx, y):
            d = math.hypot(max(q[3] - x - dx, 0, x + dx - q[5]), max(q[4] - y, 0, y - q[6])) - q[7]
            if q[0] != name and d < 0.4:
                print('  near', round(x + dx, 2), y, q, round(d, 3))
    raise SystemExit('no way out of %s for %s' % (ref, name))


# copper kept for the FPGA's core supply on the lower supply layer, from its converter to its balls. The notch lets +1V8 reach
# a ball in the middle.
# And for +3V3 along the board's rear edge, from its converter to the thermal core's switch, which carries 1.03 A.
# On the upper one for +1V1 along the front edge and down to the memory, 0.8 A without a hole in its way: when the router had the choice, all of it
# went through three single vias and lost 40 mV. And for the battery's 2.2 A, from its connector to the multiplexer U13.
BAND = (('+0V95', 1, 6.9, -1.9, 14.6, 2.2), ('+0V95', 1, -0.4, 0.25, 6.9, 2.2), ('+0V95', 1, -0.4, -1.9, 2.7, 0.25),
        ('+3V3', 1, 10.6, 9.7, 40.5, 11.6), ('+3V3', 1, 10.6, 8.2, 13.6, 9.7), ('+3V3', 1, 37.2, 5.8, 40.5, 9.7),
        ('+1V1', 0, -9.0, -11.85, 17.9, -9.9), ('+1V1', 0, -9.0, -9.9, -5.0, -4.8), ('VBAT', 0, 27.4, -3.2, 34.6, -0.6))
# room beside a pair that no other line may take, or its two lines can't part afterwards (widen.py): pair, number in SIG, where it will lie then.
# A line of the left camera ran close beside each of these two, and 6 mm of both stayed at 85 ohm.
ROOM = (('CSI_L_D0', 3, -20.9, 11.345, -15.1, 11.69), ('DSI_L2_2', 1, -17.3, 7.4, -9.9, 7.665))
EXTRA = {'U7': 8, 'U10': 5}                                 # more vias at the output pins of the converters, 3 unless named here
# drawn by hand, as short and wide as there is room: from the thermal core's switch to its bead. (net, layer, points, width, pads that it joins)
WIRES = (('3V3_CORE_SW', 0, ((9.55, 8.1), (9.95, 7.98), (12.65, 7.98), (13.25, 8.6)), 0.4, ('FB1.1', 'U17.6')),)
NO_VIA = ((31.2, 7.4, 31.95, 9.6),)                           # U12's pad: two slow lines pass between J7's rows here


def build(work):
    bd = load()
    net_pair, pr = {}, pairs()
    for k, (p, n) in pr.items():
        net_pair[p] = net_pair[n] = k
    pads = pad_list(bd)
    sp = Space()
    vias, tracks = [], []
    for ref, num, net, mask, box, rnd, hole in pads:
        own = net_pair.get(net, net) or '-'
        if ref[0] == 'H' and ref[1:].isdigit():
            x, y = Y.PLACE[ref][:2]
            sp.add('-', ALL, 0.25, x, y, x, y, 1.1, 1.1)
            sp.add('-', TOP | BOT, 0.0, x, y, x, y, 2.2)
        elif rnd:
            r = (box[2] - box[0]) / 2
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            sp.add(own, mask, 0.25 if hole and not net else CLR, cx, cy, cx, cy, r, hole)
        else:
            sp.add(own, mask, 0.2 if hole else CLR, *box, 0.0, hole)
    poly = Y.outline_poly()
    for a, b in zip(poly, poly[1:] + poly[:1]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.2))
        if abs(a[0] - b[0]) < 1e-6 or abs(a[1] - b[1]) < 1e-6:
            sp.add('-', ALL, 0.25, min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
        else:
            for k in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                sp.add('-', ALL, 0.25, x, y, x, y, 0.0)
    where = {}
    for ref, num, net, mask, box, rnd, hole in pads:
        if net and not (ref[0] == 'H' and ref[1:].isdigit()):     # the rings round the screws get their vias at the end, joints()
            where.setdefault(net, []).append((ref, num, mask, box, rnd, hole))

    def via(net, x, y):
        vias.append((net, x, y))
        sp.add(net_pair.get(net, net), ALL, CLR, x, y, x, y, VR, 0.075)

    def line(net, k, pts, w):
        tracks.append((net, k, pts, w))
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05))
            for i in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                sp.add(net_pair.get(net, net), 1 << k, CLR, x, y, x, y, w / 2)

    def beside(net, mask, box, tx, ty, reaches):
        """A via near tx, ty: in the pad, or next to it on a short track."""
        x, y, w, h = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, box[2] - box[0], box[3] - box[1]
        rx, ry = max(w / 2 - 0.1, 0), max(h / 2 - 0.1, 0)
        for reach in reaches:
            best = None
            for i in range(-24, 25):
                for j in range(-24, 25):
                    dx, dy = i * 0.05, j * 0.05
                    vx, vy = round(tx + dx, 3), round(ty + dy, 3)
                    out = math.hypot(max(abs(vx - x) - rx, 0), max(abs(vy - y) - ry, 0))
                    if out > reach + 1e-6 or any(u0 < vx < u1 and v0 < vy < v1 for u0, v0, u1, v1 in NO_VIA + closed):
                        continue
                    c = math.hypot(dx, dy) + 2 * out
                    if (best is None or c < best[0]) and sp.via_ok(net, vx, vy):
                        foot = (min(max(vx, x - rx), x + rx), min(max(vy, y - ry), y + ry))
                        if sp.seg_ok(net, mask, foot, (vx, vy), 0.15):
                            best = (c, vx, vy, foot)
            if best:
                via(net, best[1], best[2])
                if math.hypot(best[3][0] - best[1], best[3][1] - best[2]) > 0.01:
                    line(net, 0 if mask == TOP else len(SIG) - 1, [best[3], (best[1], best[2])], 0.15)
                return True
        return False

    for net, k, pts, w, _ in WIRES:
        line(net, k, list(pts), w)
    escaped = {}
    at_ball = {num: net for ref, num, net, *_ in pads if ref == 'U1'}
    for ref, (ball, way) in Y.QUIET.items():
        if not isinstance(way, str):                              # the ground vias that the FPGA's quiet supplies have of their own
            x, y = (round(q, 3) for q in bd.pad_at(ref + '.2'))
            assert sp.via_ok('GND', x, y), 'no room for the ground via of ' + ref
            via('GND', x, y)
        if at_ball[ball] not in PLANES:                           # and one in the ball where the supply is no plane, so that the part below is joined to it
            escaped['U1', ball] = tuple(round(q, 3) for q in bd.pad_at('U1.' + ball))
            via(at_ball[ball], *escaped['U1', ball])
    closed = tuple((at[0] - 3.7, at[1] - 4.2, at[0] + 5.7, at[1] - 1.9) for at in (P.POD_L, P.POD_R))     # the way out of J4 and J5
    for ref, num, net, mask, box, rnd, hole in pads:            # pins that the supply vias would wall in
        if '%s.%s' % (ref, num) in ESCAPE:
            before = len(vias)
            assert beside(net, mask, box, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (0, 0.4, 0.8, 1.2)), (ref, num)
            escaped[ref, num] = vias[before][1:]

    closed = ()

    # ---- the ends of the pairs
    lines, ends = [], {}
    outside = {'D0': 0, 'D3': 1, 'D2': 2, 'D1': 3, 'CK': 4}       # the camera pairs in the middle have the hardest way out
    for name, (np, nn) in sorted(pr.items(), key=lambda q: (outside.get(q[0][6:], 0) if q[0][0] == 'C' else 0, q[0])):
        lines.append('pair %s' % name)
        by = {}
        for i, net in enumerate((np, nn)):
            for q in where.get(net, ()):
                by.setdefault(q[0], {}).setdefault(i, []).append(q)
        e = 0
        for ref, got in sorted(by.items(), key=lambda kv: kv[0] != 'U1'):
            if ref in ('U1', 'U2') and name != 'DDR_CK' or ref == 'U1':
                (x0, y0), (x1, y1) = [((q[0][3][0] + q[0][3][2]) / 2, (q[0][3][1] + q[0][3][3]) / 2) for q in (got[0], got[1])]
                via(np, x0, y0)
                via(nn, x1, y1)
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                for s in (-1, 1):
                    dx, dy = (0, s) if abs(y0 - y1) < 0.01 else (s, 0)
                    px, py = x0 - mx, y0 - my
                    # the middle of a 0.65 mm pair of rows may lie between two grid points: layout.finish() uses the true one
                    lines.append('port %s %d %d %.3f %.3f %.3f %.3f %d' % (name, e, ALL, grid(mx + 0.4 * dx), grid(my + 0.4 * dy), grid(mx), grid(my), dx * py - dy * px < 0))
                ends.setdefault(name, []).append(((x0, y0), (x1, y1)))
            elif ref == 'U2':                                    # the clock: past both channels' balls
                for net, sx in ((np, 1), (nn, -1)):
                    x = CK_X + sx * PAIR_OFF
                    line(net, CK_LAYER, [(x, CK_Y[1] - 0.45), (x, CK_Y[0] + 0.45)], PAIR_W)
                    for y in CK_Y:
                        via(net, CK_X + 0.4 * sx, y)
                        line(net, CK_LAYER, [(CK_X + 0.4 * sx, y), (x, y)], PAIR_W)
                for y, s in ((CK_Y[0], 1), (CK_Y[1], -1)):
                    lines.append('port %s %d %d %.3f %.3f %.3f %.3f %d' % (name, e, 1 << CK_LAYER, CK_X, grid(y + 0.45 * s), CK_X, grid(y + 0.35 * s), s > 0))
                ends.setdefault(name, []).append('stub')
            else:
                pts, (vp, vn), way = connector_end(bd, sp, name, ref, [got[i][0][1] for i in (0, 1)])
                for i, net in enumerate((np, nn)):
                    via(net, *(vp, vn)[i])
                    line(net, len(SIG) - 1, pts[i], PAIR_W)
                mx, my = grid((vp[0] + vn[0]) / 2), vp[1]
                sp.add(name, ALL, CLR, mx, my + way * 0.4, mx, my + way * 0.4, 0.125)
                for s in (-1, 1):
                    lines.append('port %s %d %d %.3f %.3f %.3f %.3f %d' % (name, e, ALL if s == way else ALL & ~BOT, mx, grid(my + 0.4 * s), mx, my, s * (vp[0] - mx) > 0))
                ends.setdefault(name, []).append((vp, vn))
            e += 1
        if e != 2:
            print('pair %s has %d ends' % (name, e))
            lines = [q for q in lines if q.split()[1] != name]
            ends.pop(name, None)

    # ---- a via for every pad of a supply
    bare = []
    supply = [(net,) + q for net in PLANES for q in where.get(net, ()) if not q[5] and q[0] not in Y.QUIET]      # those stand on vias
    size = lambda q: (q[4][2] - q[4][0]) * (q[4][3] - q[4][1])
    supply.sort(key=lambda q: (not q[5], -(size(q) > 0.8), q[1][0] == 'C', size(q)))          # balls first, then big pads and pins
    for net, ref, num, mask, box, rnd, hole in supply:
        if True:
            x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            if rnd:
                if sp.via_ok(net, x, y):
                    via(net, x, y)
                else:
                    bare.append((net, ref, num))
                continue
            w, h = box[2] - box[0], box[3] - box[1]
            if w * h < 0.3 and any(vn == net and box[0] - 0.1 < vx < box[2] + 0.1 and box[1] - 0.1 < vy < box[3] + 0.1 for vn, vx, vy in vias):
                continue                                          # a capacitor on the back of a ball
            step = 1.2 if min(w, h) > 3 else 0.6
            nx, ny = (max(1, int((v - 0.3) / step) + 1) if min(w, h) > 0.4 and w * h > 0.8 else 1 for v in (w, h))
            want = [(x + (i - (nx - 1) / 2) * step, y + (j - (ny - 1) / 2) * step) for i in range(nx) for j in range(ny)]
            done = 0
            for tx, ty in want:
                if beside(net, mask, box, tx, ty, (0, 0.4) if not done else (0,)):
                    done += 1
            if not done:                                          # a short track to a via that is there already
                k = 0 if mask == TOP else len(SIG) - 1
                for d, vx, vy in sorted((math.hypot(vx - x, vy - y), vx, vy) for vn, vx, vy in vias if vn == net):
                    foot = (min(max(vx, box[0] + 0.1), box[2] - 0.1), min(max(vy, box[1] + 0.1), box[3] - 0.1))
                    if d < 1.6 and sp.seg_ok(net, mask, foot, (vx, vy), 0.15):
                        line(net, k, [foot, (vx, vy)], 0.15)
                        done = 1
                        break
            if not done:
                bare.append((net, ref, num))
    crowded = [('U%d' % u, ('9', '10')) for u in range(6, 13)] + [('U13', (n,)) for n in ('7', '1', '8')] + [('J1', (n,)) for n in '1234'] + [('U17', ('1',))]
    for ref, nums in crowded:                                     # more vias where the current is, as near as they fit
        pins = [(num, net, mask, box) for r, num, net, mask, box, _, _ in pads if r == ref and num in nums]
        done, cy = 0, sum(q[3][1] + q[3][3] for q in pins) / 2 / len(pins)
        cx = sum(q[3][0] + q[3][2] for q in pins) / 2 / len(pins)
        spots = [(cx + i * 0.1, cy + j * 0.1) for i in range(-14, 15) for j in range(-14, 15)]
        for tx, ty in sorted(spots, key=lambda q: math.hypot(q[0] - cx, q[1] - cy)):
            num, net, mask, box = min(pins, key=lambda q: abs((q[3][1] + q[3][3]) / 2 - ty))
            x, y = min(max(tx, box[0] + 0.1), box[2] - 0.1), min(max(ty, box[1] + 0.1), box[3] - 0.1)
            if done < EXTRA.get(ref, 3) and sp.via_ok(net, tx, ty) and sp.seg_ok(net, mask, (x, y), (tx, ty), 0.15) \
                    and all(math.hypot(tx - vx, ty - vy) > 0.42 for vn, vx, vy in vias if vn == net):
                via(net, round(tx, 3), round(ty, 3))
                if math.hypot(tx - x, ty - y) > 0.01:
                    line(net, 0 if mask == TOP else len(SIG) - 1, [(x, y), (round(tx, 3), round(ty, 3))], 0.15)
                done += 1
        print('%s.%s: %d more vias' % (ref, nums[0], done))
    print('%d vias on supply pads; no room at: %s' % (len(vias), ' '.join('%s.%s(%s)' % (r, n, q) for q, r, n in bare)))

    # ---- everything else is a tree
    for net, got in sorted(where.items()):
        if net in PLANES or net in net_pair or len(got) < 2:
            continue
        lines.append('net %s %d 1' % (net, net in WIDES))
        by_hand = {pad: joined[0] for n, _, _, _, joined in WIRES if n == net for pad in joined}
        by_hand.update({ref + '.1': 'U1.' + ball for ref, (ball, _) in Y.QUIET.items()})
        ends_of = [by_hand.get('%s.%s' % q[:2], '%s.%s' % q[:2]) for q in got]
        whole = list(dict.fromkeys(ends_of))                     # pads with one number are joined already
        for g, (ref, num, mask, box, rnd, hole) in ((whole.index(e), q) for e, q in zip(ends_of, got)):
            x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            if rnd or (box[2] - box[0] < 0.3 and box[3] - box[1] < 0.3):
                b = (grid(x), grid(y)) * 2
            else:
                b = (box[0] + min(0.06, (box[2] - box[0]) / 2 - 0.03), box[1] + min(0.06, (box[3] - box[1]) / 2 - 0.03),
                     box[2] - min(0.06, (box[2] - box[0]) / 2 - 0.03), box[3] - min(0.06, (box[3] - box[1]) / 2 - 0.03))
            lines.append('term %s %d %d %.4f %.4f %.4f %.4f' % ((net, g, mask) + tuple(b)))
            if (ref, num) in escaped:
                x, y = (grid(v) for v in escaped[ref, num])
                lines.append('term %s %d %d %.4f %.4f %.4f %.4f' % (net, g, ALL, x, y, x, y))
    for net in sorted({q[0] for q in bare}):                     # supply pads without a via: to the nearest one
        lines.append('net %s 1 1' % net)
        for vn, x, y in vias:
            if vn == net:
                lines.append('term %s 0 %d %.3f %.3f %.3f %.3f' % (net, ALL, grid(x), grid(y), grid(x), grid(y)))
        once = {}                                                # contacts that share a pad count once
        for ref, num, mask, box, rnd, hole in where[net]:
            if (net, ref, num) in bare:
                if rnd:                                          # its square, not the box round it
                    q = 0.146 * (box[2] - box[0])
                    box = (box[0] + q, box[1] + q, box[2] - q, box[3] - q)
                once.setdefault((mask, tuple(round(v, 2) for v in box)), (mask, box))
        for g, (mask, box) in enumerate(once.values(), 1):
            lines.append('term %s %d %d %.4f %.4f %.4f %.4f' % (net, g, mask, box[0] + 0.05, box[1] + 0.05, box[2] - 0.05, box[3] - 0.05))
    known = {q.split()[1] for q in lines}
    head = ['area -46.5 -12.2 46.5 12.2 %g' % GRID, 'layers %d 1.3 1 1 1 1 1.3' % len(SIG), 'zone %g %g %g %g' % ZONE]
    for net, mask, clr, x0, y0, x1, y1, r, hole in sp.out:
        n = net if net in known else '-'
        if net == 'DDR_CK' and abs(x0 - CK_X) < 0.45 and CK_Y[1] - 0.2 < y0 < CK_Y[0] + 0.2:
            n = '-'                                               # the clock joins its line at an end, not from the side
        # a pad that no router net owns still lets nothing through
        if r or x0 == x1 and y0 == y1:
            lines.append('circ %s %d %g %.4f %.4f %.4f' % (n, mask, clr, x0, y0, r))
        else:
            lines.append('rect %s %d %g %.4f %.4f %.4f %.4f' % (n, mask, clr, x0, y0, x1, y1))
    lines += ['rect %s %d 0.2 %g %g %g %g' % ((net, 1 << k) + tuple(box)) for net, k, *box in ROOM]
    lines += ['hole %s %.4f %.4f' % v for v in vias]
    last = os.path.join(work, 'power.out')                       # after a small change: no line changes layer where a supply passed in the last run
    if os.path.exists(last):
        for k in (q.split() for q in open(last)):
            x0, y0, x1, y1 = map(float, k[3:7])
            n = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / 0.1))
            lines += ['circ - 0 %g %.4f %.4f 0.1' % (CLR, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    with open(os.path.join(work, 'route.in'), 'w') as f:
        f.write('\n'.join(head + lines) + '\n')
    with open(os.path.join(work, 'fixed.json'), 'w') as f:
        json.dump({'vias': vias, 'tracks': tracks, 'ends': ends, 'pads': pads}, f)
    print('%d pairs, %d nets for the router' % (sum(q.startswith('pair') for q in lines), sum(q.startswith('net') for q in lines)))


# ---------------------------------------------------------------- after the router
def shifted(pts, d):
    """The line `d` to the left of a line of points, with its corners mitred; it has the same number of points."""
    out = []
    for i, p in enumerate(pts):
        n = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < len(pts):
                dx, dy = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
                q = math.hypot(dx, dy)
                if q > 1e-6:
                    n.append((dy / q, -dx / q))
        if len(n) == 2:
            k = 1 + n[0][0] * n[1][0] + n[0][1] * n[1][1]
            k = max(k, 0.3)
            m = ((n[0][0] + n[1][0]) / k, (n[0][1] + n[1][1]) / k)
        else:
            m = n[0]
        out.append((p[0] + d * m[0], p[1] + d * m[1]))
    return out


def pair_copper(name, nets, path, ends):
    """Two tracks and their vias from the middle line the router gave: [(x, y, layer)]. The first end is the FPGA."""
    runs = [[path[0]]]
    for a, b in zip(path, path[1:]):
        if b[2] != a[2]:
            runs.append([b])
        else:
            runs[-1].append(b)
    p0, n0 = ends[0]
    mid = ((p0[0] + n0[0]) / 2, (p0[1] + n0[1]) / 2)
    dx, dy = path[0][0] - mid[0], path[0][1] - mid[1]
    side = 1 if dx * (p0[1] - mid[1]) - dy * (p0[0] - mid[0]) < 0 else -1          # +1: P runs on the left
    tracks, vias = [], []
    for i, run in enumerate(runs):
        layer = run[0][2]
        pts = [(x, y) for x, y, _ in run]
        first, last = i == 0, i == len(runs) - 1
        for k, s in ((0, side), (1, -side)):
            q = list(pts)
            if first:
                q.insert(0, mid)
            else:                                                 # from the vias: in line with them, then together
                a, b = q[0], q[1]
                n = math.hypot(b[0] - a[0], b[1] - a[1])
                t = min(0.3, n / 2)
                q.insert(1, (a[0] + (b[0] - a[0]) / n * t, a[1] + (b[1] - a[1]) / n * t))
            if last and ends[1] == 'stub':
                ax, ay = q[-1]                                    # connectors lie to the rear, the clock's balls inward
                q.append((ax, ay + (0.3 if name != 'DDR_CK' or ay < 0 else -0.3)))
            elif last:
                q.append(((ends[1][0][0] + ends[1][1][0]) / 2, (ends[1][0][1] + ends[1][1][1]) / 2))
            else:
                a, b = q[-2], q[-1]
                n = math.hypot(b[0] - a[0], b[1] - a[1])
                t = min(0.3, n / 2)
                q.insert(-1, (b[0] - (b[0] - a[0]) / n * t, b[1] - (b[1] - a[1]) / n * t))
            o = shifted(q, s * PAIR_OFF)
            wide = shifted(q, s * VIA_PAIR)
            if first:
                o[0] = tuple(ends[0][k])
            else:
                o[0] = wide[0]
            if last and ends[1] == 'stub':
                o.pop()
            elif last:
                o[-1] = tuple(ends[1][k])
            else:
                o[-1] = wide[-1]
                vias.append((nets[k], round(o[-1][0], 4), round(o[-1][1], 4)))
            tracks.append((nets[k], layer, [(round(x, 4), round(y, 4)) for x, y in o]))
    return tracks, vias


def answer(work):
    """All copper so far: the fixed part of `build` and the router's answer. (vias, tracks, open nets)"""
    fixed = json.load(open(os.path.join(work, 'fixed.json')))
    vias = [tuple(v) for v in fixed['vias']]
    tracks = [(n, k, [tuple(p) for p in pts], w) for n, k, pts, w in fixed['tracks']]
    left, pr, old = [], pairs(), list(vias)
    for ln in open(os.path.join(work, 'route.out')):
        f = ln.split()
        if f[0] == 'open':
            left.append(f[1])
        elif f[0] == 'track':
            pts = [(float(f[3]), float(f[4])), (float(f[5]), float(f[6]))]
            wide = f[1] in WIDES or f[1] in PLANES
            tracks.append((f[1], int(f[2]), pts, WIDE if wide else TRACK))
        elif f[0] == 'via':
            x, y = float(f[2]), float(f[3])
            if not any(n == f[1] and math.hypot(x - a, y - b) < 0.05 for n, a, b in old):
                vias.append((f[1], x, y))
        elif f[0] == 'pair':
            v = [float(q) for q in f[2:]]
            path = [(v[i], v[i + 1], int(v[i + 2])) for i in range(0, len(v), 3)]
            t, w = pair_copper(f[1], pr[f[1]], path, fixed['ends'][f[1]])
            tracks += [q + (PAIR_W,) for q in t]
            vias += w
    end = [t for t in tracks if t[0] == 'DDR_CK_P' and t[3] == PAIR_W and t[1] == CK_LAYER and any(abs(x - CK_X) > 0.2 for x, _ in t[2])]
    top = min((y for t in end for x, y in t[2] if abs(x - CK_X) < 0.12), default=0)
    for i, (n, k, pts, w) in enumerate(tracks):                  # the clock's line stops at the last ball
        if n.startswith('DDR_CK_') and len(pts) == 2 and abs(pts[0][0] - pts[1][0]) < 1e-6 and abs(pts[0][1] - pts[1][1]) > 3:
            tracks[i] = (n, k, [(x, min(y, CK_Y[0]) if top < CK_Y[1] - 0.3 else max(y, CK_Y[1])) for x, y in pts], w)
    seen, once = set(), []
    for n, x, y in vias:
        if (n, round(x, 2), round(y, 2)) not in seen:
            seen.add((n, round(x, 2), round(y, 2)))
            once.append((n, x, y))
    return once, widen.wider(tracks, fixed['pads'], once), left


POWER_LAYERS = 2


def power(work):
    """The router's second task: join the vias of each supply on the two middle layers, before the planes are cut."""
    vias, tracks, left = answer(work)
    vias, tracks = needed(work, *eased(work, vias, tracks))
    tracks = widen.spread(tracks, vias, json.load(open(os.path.join(work, 'fixed.json')))['pads'], Y.outline_poly(), len(SIG))
    with open(os.path.join(work, 'final.json'), 'w') as f:
        json.dump([vias, tracks, left], f)
    lines = ['area -46.5 -12.2 46.5 12.2 %g' % GRID, 'layers 2 1 1']
    nets = sorted({n for n, x, y in vias if n in PLANES and n != 'GND'})
    for n in nets:
        lines.append('net %s 1 0' % n)
        for g, (_, x, y) in enumerate(q for q in vias if q[0] == n):
            lines.append('term %s %d 3 %.3f %.3f %.3f %.3f' % (n, g, grid(x), grid(y), grid(x), grid(y)))
    for n, x, y in vias:
        lines.append('circ %s 3 %g %.4f %.4f %.4f' % (n if n in nets else '-', CLR, x, y, 0.185))
    for net, k, x0, y0, x1, y1 in BAND:
        lines.append('rect %s %d 0.1 %g %g %g %g' % (net, 1 << k, x0, y0, x1, y1))
    for ref, (x, y, _, _) in Y.PLACE.items():
        if ref[0] == 'H':
            lines.append('circ - 3 0.3 %g %g 1.1' % (x, y))
    for ref, num, net, mask, box, rnd, hole in json.load(open(os.path.join(work, 'fixed.json')))['pads']:
        if hole and ref[0] != 'H':
            lines.append('rect %s 3 0.2 %.4f %.4f %.4f %.4f' % ((net if net in nets else '-',) + tuple(box)))
    poly = Y.outline_poly()
    for a, b in zip(poly, poly[1:] + poly[:1]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.2))
        for k in range(n + 1):
            lines.append('circ - 3 0.4 %.3f %.3f 0' % (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    with open(os.path.join(work, 'power.in'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('%d supplies for the middle layers' % len(nets))


def eased(work, vias, tracks):
    """Vias and tracks, moved off the grid where it left them a little too near."""
    from relax import relax
    keep = max(Y.VIA / 2 + CLR, Y.DRILL / 2 + 0.2)
    pads = json.load(open(os.path.join(work, 'fixed.json')))
    own = {(n, round(x, 3), round(y, 3)) for n, x, y in vias} - {(n, round(x, 3), round(y, 3)) for n, x, y in pads['vias']}
    own = {(n, x, y) for n, x, y in own if not any(q[2] == n and q[4][0] - 0.05 < x < q[4][2] + 0.05 and q[4][1] - 0.05 < y < q[4][3] + 0.05 for q in pads['pads'])}
    loose = [(n, x, y, keep) for n, x, y in vias if (n, round(x, 3), round(y, 3)) in own]
    held = [(n, x, y) for n, x, y in vias if (n, round(x, 3), round(y, 3)) not in own]
    blocks = [(n, ALL, (x, y, x, y), keep) for n, x, y in held]
    for ref, num, net, mask, box, rnd, hole in pads['pads']:
        x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        if ref[0] == 'H' and ref[1:].isdigit():
            continue
        if rnd:
            blocks.append((net, mask, (x, y, x, y), (box[2] - box[0]) / 2 + (0.2 if hole else CLR)))
        else:
            blocks.append((net, mask, tuple(box), 0.2 if hole else CLR))
    tracks, loose, near, turns = relax(tracks, blocks, loose)
    print('%d places still too near after %d turns' % (len(near), turns))
    for q in near[:40]:
        print('  ', *q)
    return held + [tuple(v[:3]) for v in loose], tracks


def needed(work, vias, tracks):
    """Without the vias that lead nowhere, those of a pin or a connector whose track stayed on the pad's own side, and
    without the short tracks to them."""
    runs, pads = {}, {}
    for q, (n, k, pts, w) in enumerate(tracks):
        runs.setdefault(n, []).extend((q, k, a, b) for a, b in zip(pts, pts[1:]))
    for ref, num, net, mask, box, rnd, hole in json.load(open(os.path.join(work, 'fixed.json')))['pads']:
        pads.setdefault(net, []).append((mask, box))
    keep, drop = [], set()
    for n, x, y in vias:
        near = [(q, k) for q, k, a, b in runs.get(n, ()) if Y.L._seg_dist(x, y, *a, *b) < 0.1]
        on, own = 0, 0
        for q, k in near:
            on |= 1 << k
        for mask, b in pads.get(n, ()):
            if b[0] < x < b[2] and b[1] < y < b[3]:
                own |= mask
        if n in PLANES or (on | own) & ((on | own) - 1):
            keep.append((n, x, y))
        elif not own and len({q for q, _ in near}) == 1:
            drop.add(near[0][0])
    print('%d vias not needed' % (len(vias) - len(keep)))
    return keep, [t for q, t in enumerate(tracks) if q not in drop]


def inside(poly, x, y):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            c = not c
    return c


# printed beside the plugs that could be mixed up: the wearer's left and right
PLUGS = {'J4': 'SCREEN L', 'J5': 'SCREEN R', 'J6': 'CAM L', 'J7': 'CAM R', 'J8': 'CORE'}


def names(bd):
    """Puts the board's name on its left end, a word beside each of PLUGS where it can be read with the parts on, and
    each reference on the silkscreen where it is clear of pads, lines and other names; one without room goes.
    On F.Fab and B.Fab, from which the fab package draws for the assembler, the names stand alone: the values would cover them."""
    for fp in bd.b.GetFootprints():
        fp.Value().SetVisible(False)
        if fp.GetReference().startswith('TP'):                   # this footprint has no name there, so its own goes there
            t = fp.Reference()
            t.SetLayer(pcbnew.B_Fab if fp.GetLayer() == B else pcbnew.F_Fab)
            t.SetPosition(fp.GetPosition())
            t.SetTextSize(pcbnew.VECTOR2I_MM(0.4, 0.4))
            t.SetTextThickness(pcbnew.FromMM(0.06))
            t.SetVisible(True)
    for g in [g for g in bd.b.GetDrawings() if g.GetClass() == 'PCB_TEXT']:
        bd.b.Delete(g)

    bd.text('BOARD A', -44.0, 0.5, pcbnew.F_SilkS, rot=90)
    bd.text('REV ${REVISION}', -42.4, 0.5, pcbnew.F_SilkS, rot=90)
    taken = {pcbnew.F_SilkS: [], pcbnew.B_SilkS: []}
    bodies = {pcbnew.F_SilkS: [], pcbnew.B_SilkS: []}
    texts = []
    for fp in bd.b.GetFootprints():
        bodies[pcbnew.B_SilkS if fp.GetLayer() == B else pcbnew.F_SilkS].append(frame(fp.GetCourtyard(fp.GetLayer()).BBox()))
        for p in fp.Pads():
            for l, cu in ((pcbnew.F_SilkS, F), (pcbnew.B_SilkS, B)):
                if p.IsOnLayer(cu) or p.HasHole():
                    taken[l].append(frame(p.GetBoundingBox()))
        for g in fp.GraphicalItems():
            if g.GetLayer() in taken:
                b = frame(g.GetBoundingBox())
                if min(b[2] - b[0], b[3] - b[1]) > 2 and g.GetClass() == 'PCB_SHAPE' and not g.IsSolidFill():
                    taken[g.GetLayer()] += [(b[0], b[1], b[2], b[1]), (b[0], b[3], b[2], b[3]), (b[0], b[1], b[0], b[3]), (b[2], b[1], b[2], b[3])]
                else:
                    taken[g.GetLayer()].append(b)
        t = fp.Reference()
        if t.IsVisible() and t.GetLayer() in taken:
            t.SetTextSize(pcbnew.VECTOR2I_MM(*L.LETTERS))
            texts.append((fp, t))
    for g in bd.b.GetDrawings():
        if g.GetLayer() in taken:
            taken[g.GetLayer()].append(frame(g.GetBoundingBox()))
    texts.sort(key=lambda q: (q[1].GetText()[0] not in 'JU', len(q[1].GetText()), q[1].GetText()))
    poly = Y.outline_poly()
    gone = []

    def put(fp, t, not_on, reach=1.4):
        """Moves the text to the nearest free place, reach mm round the part at most. False if there is none."""
        best = None
        x0, y0, x1, y1 = frame(fp.GetCourtyard(fp.GetLayer()).BBox())
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for turn in (0, 90):
            t.SetTextAngle(pcbnew.EDA_ANGLE(turn, pcbnew.DEGREES_T))
            b = frame(t.GetBoundingBox())
            px, py = mm(t.GetPosition().x) - L.ORIGIN[0], mm(t.GetPosition().y) - L.ORIGIN[1]
            hw, hh = (b[2] - b[0]) / 2, (b[3] - b[1]) / 2
            ox, oy = (b[0] + b[2]) / 2 - px, (b[1] + b[3]) / 2 - py
            for i in range(int((x1 - x0) / 0.2) + 1 + round(reach / 0.1)):
                for j in range(int((y1 - y0) / 0.2) + 1 + round(reach / 0.1)):
                    x, y = x0 - reach + i * 0.2, y0 - reach + j * 0.2
                    cost = max(abs(x - cx) - (x1 - x0) / 2, 0) + max(abs(y - cy) - (y1 - y0) / 2, 0) + 0.1 * math.hypot(x - cx, y - cy) + turn / 400
                    if best and cost >= best[0]:
                        continue
                    if any(q[0] < x + hw + 0.12 and q[2] > x - hw - 0.12 and q[1] < y + hh + 0.12 and q[3] > y - hh - 0.12 for q in not_on):
                        continue
                    if not all(inside(poly, x + sx * (hw + 0.3), y + sy * (hh + 0.3)) for sx in (-1, 1) for sy in (-1, 1)):
                        continue
                    best = (cost, turn, x - ox, y - oy, (x - hw, y - hh, x + hw, y + hh))
        if best:
            t.SetTextAngle(pcbnew.EDA_ANGLE(best[1], pcbnew.DEGREES_T))
            t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(best[2] + L.ORIGIN[0]), pcbnew.FromMM(best[3] + L.ORIGIN[1])))
            taken[t.GetLayer()].append(best[4])
        return bool(best)

    for ref, name in PLUGS.items():
        fp = bd.b.FindFootprintByReference(ref)
        l = pcbnew.B_SilkS if fp.GetLayer() == B else pcbnew.F_SilkS
        assert put(fp, bd.text(name, 0, 0, l), taken[l] + bodies[l], 6.0), name
    for fp, t in texts:
        if not put(fp, t, taken[t.GetLayer()]):
            t.SetVisible(False)
            gone.append(t.GetText())
    print('no room on the silkscreen for the names of: ' + (' '.join(gone) or 'none'))


def joints(bd, work, vias, tracks):
    """Ground vias for the bare rings on which the housing clamps the board (D-118): in each sixth round a screw the nearest place
    with room in all layers and a straight way to the ring on one of the faces."""
    sp = Space()

    def lay(net, mask, a, b, r):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.1))
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            sp.add(net, mask, CLR + 0.005, x, y, x, y, r)            # the line between two of these points is a hair nearer

    holes = {}
    for ref, num, net, mask, box, rnd, hole in pad_list(bd):
        if ref[0] == 'H' and ref[1:].isdigit():
            holes[ref] = Y.PLACE[ref][:2]
        else:
            sp.add(net or '-', mask, 0.2 if hole else CLR, *box, 0.0, hole)
    for n, x, y in vias:
        sp.add(n, ALL, CLR, x, y, x, y, VR, 0.075)
    for n, k, pts, w in tracks:
        for a, b in zip(pts, pts[1:]):
            lay(n, 1 << k, a, b, w / 2)
    for ln in open(os.path.join(work, 'power.out')):
        f = ln.split()
        if f[0] == 'track':                                          # the supplies on the two middle layers
            x0, y0, x1, y1 = map(float, f[3:])
            lay(f[1], 0, (x0, y0), (x1, y1), 0.1)
    poly = Y.outline_poly()
    new = []
    for ref, (hx, hy) in sorted(holes.items()):
        for sixth in range(6):
            for r, turn in ((q / 20, a) for q in [33] + list(range(45, 64)) for a in sorted(range(-30, 30, 2), key=abs)):
                c, s = math.cos(math.radians(60 * sixth + turn)), math.sin(math.radians(60 * sixth + turn))
                x, y = round(hx + r * c, 3), round(hy + r * s, 3)
                if (inside(poly, x, y) and min(L._seg_dist(x, y, *p, *q) for p, q in zip(poly, poly[1:] + poly[:1])) > VR + 0.3 and sp.via_ok('GND', x, y)
                        and all(math.hypot(x - u, y - v) > 0.8 for _, u, v in new)
                        and any(sp.seg_ok('GND', side, (hx + 1.65 * c, hy + 1.65 * s), (x, y), 0.35) for side in (TOP, BOT))):
                    new.append(('GND', x, y))
                    break
    print('%d ground vias round the %d screws' % (len(new), len(holes)))
    return new


def finish(work):
    bd = load()
    vias, tracks, left = json.load(open(os.path.join(work, 'final.json')))
    vias = [tuple(v) for v in vias] + joints(bd, work, vias, tracks)
    for n, x, y in vias:
        v = bd.via(n, x, y, Y.VIA, Y.DRILL)
        v.SetFillingMode(pcbnew.FILLING_MODE_FILLED)                 # they stand in pads: the drill files must say so
        v.SetCappingMode(pcbnew.CAPPING_MODE_CAPPED)
    for n, k, pts, w in tracks:
        bd.track(n, [p for i, p in enumerate(pts) if not i or p != pts[i - 1]], w, SIG[k])
    if os.path.exists(os.path.join(work, 'power.out')):
        import planes
        planes.pour(bd, work, vias, tracks)
    names(bd)
    L.name_uuids(bd.b)
    pcbnew.ZONE_FILLER(bd.b).Fill(bd.b.Zones())
    pcbnew.SaveBoard(L.PCB, bd.b)
    print('%d vias, %d lines of track; the router left open: %s' % (len(vias), len(tracks), ' '.join(left) or 'nothing'))
    report(tracks)


def report(tracks):
    """Lengths of the fast nets, against the limits in docs: skew inside a pair, inside a byte, and across an MIPI link."""
    length = {}
    for n, k, pts, w in tracks:
        length[n] = length.get(n, 0) + sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    for p, n in pairs().values():
        if p.startswith('CSI_') and p in length:                 # the rear contact's track passes under the connector; on the flex its
            length[p] -= 1.4 + 1.475                             # line is shorter by as much
    ps = 7.0                                                     # per millimetre at a dielectric constant of 4.4
    rows = []
    worst = max((abs(length[p] - length[n]), k) for k, (p, n) in pairs().items() if p in length and n in length)
    rows.append('largest difference inside a pair: %.2f mm, %.1f ps (%s)' % (worst[0], worst[0] * ps, worst[1]))
    for ch in 'AB':
        for b in (0, 1):
            dqs = length.get('DDR_DQS%d_%s_P' % (b, ch), 0)
            d = [length.get('DDR_DQ%d_%s' % (i, ch), dqs) - dqs for i in range(8 * b, 8 * b + 8)]
            rows.append('byte %d of channel %s: strobe %.1f mm, data %+.0f to %+.0f ps against it' % (b, ch, dqs, min(d) * ps, max(d) * ps))
    ck = length.get('DDR_CK_P', 0)
    ca = [length['DDR_CA%d' % i] - ck for i in range(6) if 'DDR_CA%d' % i in length]
    rows.append('clock %.1f mm; address lines %+.0f to %+.0f ps, whole tree' % (ck, min(ca) * ps, max(ca) * ps))
    for link in ('CSI_L', 'CSI_R', 'DSI_L1', 'DSI_L2', 'DSI_R1', 'DSI_R2'):
        v = [length[k + '_P'] for k in pairs() if k.startswith(link + '_') and k + '_P' in length]
        if v:
            rows.append('%s: lanes %.1f to %.1f mm, %.0f ps apart' % (link, min(v), max(v), (max(v) - min(v)) * ps))
    print('\n'.join(rows))

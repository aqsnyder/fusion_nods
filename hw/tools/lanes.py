#!/usr/bin/env python3
"""lanes: do the lanes of a fast link arrive together with their clock, over all the boards, plugs and cables between two chips?

    python3 hw/tools/lanes.py             needs kicad-physics (hw/requirements-tools.txt); a minute; reads hw/lanes.toml, writes hw/lanes.json
                                          and draws docs/assets/img/boards/lanes.svg from it
    python3 hw/tools/lanes.py --check     is the record about the boards as they are now? Needs nothing but Python

No board can tell this by itself: a lane that is late on one may be early on the next. So this follows every line of a link from the
one chip's land to the other's. On a board it adds up the tracks, at the speed that kicad-physics's field solver finds for them, and
the vias, as far as the signal runs through them. A lane arrives when the middle of its P and N does. What is left between it and the
clock has to stay below the share of a bit that the link's standard leaves to the wiring.
Not in it: what lies inside the two chips. Their own shares of the bit have to cover that.
"""
import hashlib
import json
import math
import re
import sys
import tomllib
from pathlib import Path

HW = Path(__file__).resolve().parents[1]
LINKS, RECORD, PICTURE = HW / 'lanes.toml', HW / 'lanes.json', HW.parent / 'docs/assets/img/boards/lanes.svg'
LIGHT = 3.33564                                         # ps for a millimetre of vacuum


def files(cfg):
    boards = {step.split(':')[0] for link in cfg['link'] for step in link['way']} - {'plug', 'cable'}
    return [LINKS] + [HW / b / f'{b}.kicad_pcb' for b in sorted(boards)]


def digests(cfg):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files(cfg)}


def state():
    """("ok", "stale", "missing" or "failing", what to say about it) of the record."""
    if not RECORD.exists():
        return 'missing', 'no hw/lanes.json: python3 hw/tools/lanes.py'
    record = json.loads(RECORD.read_text(encoding='utf-8'))
    changed = [f for f, d in digests(tomllib.loads(LINKS.read_text(encoding='utf-8'))).items() if record['files'].get(f) != d]
    if changed:
        return 'stale', f"hw/lanes.json: {', '.join(changed)} changed since: python3 hw/tools/lanes.py"
    over = [link['name'] for link in record['links'] if link['status'] != 'ok']
    if over:
        return 'failing', 'lanes too far from their clock: ' + '; '.join(over)
    most = max(record['links'], key=lambda link: link['worst_ps'] / link['limit_ps'])
    return 'ok', (f"the lanes of all {len(record['links'])} arrive together with their clocks. The {most['name'].lower()} comes nearest to its limit, "
                  f"{most['worst_ps']:.0f} of {most['limit_ps']:.0f} ps")


class Wires:
    """The lines of one board: where each leads, and how long a signal takes on it."""

    def __init__(self, name):
        from kicad_physics import board
        self.name, self.b = name, board.load(HW / name / f'{name}.kicad_pcb')
        self.pairs, self.speeds = set(), {}
        ers = [s['epsilon_r'] for s in self.b.stack if s['epsilon_r'] and s['type'] in ('core', 'prepreg')]
        self.barrel = LIGHT * math.sqrt(sum(ers) / len(ers))

    def contacts(self, part):
        """{contact: net} of one part."""
        return {pin: pads[0].net for (ref, pin), pads in self.b.pads.items() if ref == part}

    def solve(self):
        """The speed of every pair on every layer it uses, from its cross-sections."""
        from kicad_physics.checks import impedance
        from kicad_physics.geometry import Copper
        lines = [{'name': f'{p} {n}', 'pair': [p, n]} for p, n in sorted(self.pairs)]
        for r, _ in impedance.run(self.b, Copper(self.b), {'line': lines}):
            if r['status'] == 'error':
                raise SystemExit(f"{self.name}, {r['name']}: {r['detail']}")
            by = {}
            for row in r['rows']:
                if row['ohm'] is not None:
                    by.setdefault(row['layer'], []).append((row['length_mm'], row['ps_mm']))
            for net in r['nets']:
                self.speeds[net] = {layer: sum(mm * ps for mm, ps in v) / sum(mm for mm, _ in v) for layer, v in by.items()}

    def time(self, net):
        """(ps, mm) along a line from the middle of its one pad to the middle of the other."""
        speed, tracks = self.speeds[net], [t for t in self.b.tracks if t.net == net]
        pads, vias = [p for p in self.b.all_pads() if p.net == net], [v for v in self.b.vias if v.net == net]
        if len(pads) != 2:
            raise SystemExit(f'{self.name}, {net}: {len(pads)} pads. This can only follow a line that leads from one to another')
        spots = [(t.layer, x, y) for t in tracks for x, y in ((t.x1, t.y1), (t.x2, t.y2))]
        parts = [(math.hypot(t.x2 - t.x1, t.y2 - t.y1), speed[t.layer]) for t in tracks]
        for v in vias:
            used = {k for k, x, y in spots if math.hypot(x - v.x, y - v.y) < v.size / 2}
            used |= {k for p in pads if p.contains(v.x, v.y) for k in p.layers}
            parts.append((max(self.b.z[k] for k in used) - min(self.b.z[k] for k in used), self.barrel))
        for p in pads:                                  # a flex's tracks end short of the middle of its long contacts
            if not any(p.contains(v.x, v.y) for v in vias):
                d, k = min((math.hypot(x - p.x, y - p.y), k) for k, x, y in spots if k in p.layers)
                parts.append((d, speed[k]))
        return sum(mm * ps for mm, ps in parts), sum(mm for mm, _ in parts)


def follow(link, cfg, wires):
    """{(lane, half): [step, ...]} of one link; a step is a board and a net on it, or the ps that a plug or a cable takes."""
    at, steps = {}, {}
    for step in link['way']:
        kind, what = step.split(':')
        if kind == 'plug':
            plug = cfg['plug'][what]
            for line, pin in at.items():
                steps[line].append(plug['odd_mm' if int(pin) % 2 else 'even_mm'] * plug['ps_mm'])
        elif kind == 'cable':
            cable = cfg['cable'][what]
            for line, pin in at.items():
                steps[line].append(cable['mm'] * cable['ps_mm'])
                at[line] = str(cable['contacts'] - int(pin))
        else:
            comes, leaves = (wires[kind].contacts(part) for part in what.split('-'))
            if not at:                                  # the first chip: its nets have the names of the lanes
                at = {m.groups(): pin for pin, net in comes.items() if (m := re.fullmatch(link['lines'], net))}
                steps = {line: [] for line in at}
            ends = {net: pin for pin, net in leaves.items()}
            nets = {line: comes[pin] for line, pin in at.items()}
            lost = sorted(set(nets.values()) - set(ends))
            if lost:
                raise SystemExit(f"{link['name']}: {', '.join(lost)} of {kind} does not lead from one to the other of {what}")
            wires[kind].pairs |= {(nets[lane, 'P'], nets[lane, 'N']) for lane, _ in nets}
            for line, net in nets.items():
                steps[line].append((kind, net))
                at[line] = ends[net]
    return steps


def measure(link, steps, wires, allowed):
    """The record of one link."""
    ps, mm = {}, {}
    for line, way in steps.items():
        ps[line], mm[line] = (sum(v) for v in zip(*(wires[s[0]].time(s[1]) if isinstance(s, tuple) else (s, 0.0) for s in way)))
    middle = {lane: (ps[lane, 'P'] + ps[lane, 'N']) / 2 for lane, _ in ps}
    lanes = [{'lane': lane, 'to_clock_ps': round(middle[lane] - middle['CLK'], 1), 'p_to_n_ps': round(ps[lane, 'P'] - ps[lane, 'N'], 1),
              'mm_on_boards': round((mm[lane, 'P'] + mm[lane, 'N']) / 2, 1)} for lane in sorted(middle)]
    bit = 1e6 / link['Mbps']
    worst = max(abs(k['to_clock_ps']) for k in lanes)
    return {'name': link['name'], 'status': 'ok' if worst <= allowed * bit else 'over', 'Mbps': link['Mbps'], 'bit_ps': round(bit, 1), 'limit_ps': round(allowed * bit, 1),
            'worst_ps': worst, 'worst_p_to_n_ps': max(abs(k['p_to_n_ps']) for k in lanes), 'lanes': lanes}


def draw(links):
    """One row for each link: its lanes as dots, before or after the clock, on a band as wide as the wiring's share of a bit."""
    out, zero, px, top, high = [], 400, 2.0, 58, 38         # px for a ps
    bottom = top + high * len(links)
    INK, SOFT, LINE, BAND, DOT = '#191919', '#666666', '#dddddd', '#dfe8f2', '#257de0'

    def text(x, y, words, ink=INK, anchor='start'):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}" text-anchor="{anchor}">{words}</text>')

    def band(x, y, wide):
        out.append(f'<rect x="{x:.1f}" y="{y - 11:.0f}" width="{wide:.1f}" height="22" rx="4" fill="{BAND}"/>')

    def dot(x, y):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.0f}" r="6.5" fill="{DOT}" stroke="#ffffff" stroke-width="2"/>')

    rows = [top + high * (i + 0.5) for i in range(len(links))]
    for y, link in zip(rows, links):
        band(zero - link['limit_ps'] * px, y, 2 * link['limit_ps'] * px)
    for ps in range(-100, 101, 50):
        out.append(f'<path d="M{zero + ps * px:.0f} {top}V{bottom}" stroke="{LINE if ps else SOFT}"/>')
        text(zero + ps * px, bottom + 19, f'{ps:+d} ps' if ps else 'clock', SOFT, 'middle')
    text(zero - 125 * px, bottom + 40, 'before the clock', SOFT)
    text(zero + 125 * px, bottom + 40, 'after it', SOFT, 'end')
    band(zero - 290, 24, 26)
    text(zero - 256, 29, "the wiring's share, a tenth of a bit", SOFT)
    dot(zero + 60, 24)
    text(zero + 73, 29, 'one lane, the middle of its P and N', SOFT)
    for y, link in zip(rows, links):
        lanes = sorted((k for k in link['lanes'] if k['lane'] != 'CLK'), key=lambda k: abs(k['to_clock_ps']))
        for k in lanes:
            dot(zero + k['to_clock_ps'] * px, y)
        far, side = lanes[-1]['to_clock_ps'], 1 if lanes[-1]['to_clock_ps'] > 0 else -1
        text(zero + far * px + 11 * side, y + 5, lanes[-1]['lane'], INK, 'start' if side > 0 else 'end')
        text(12, y + 5, link['name'])
        text(zero + 145 * px, y + 5, f"{link['worst_ps']:.0f} of {link['limit_ps']:.0f} ps")
    PICTURE.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {zero + 190 * px:.0f} {bottom + 52}" font-family="sans-serif" font-size="14">\n'
                       '<rect width="100%" height="100%" fill="#ffffff"/>\n' + '\n'.join(out) + '\n</svg>\n', encoding='utf-8')


def main():
    cfg = tomllib.loads(LINKS.read_text(encoding='utf-8'))
    wires = {p.stem: Wires(p.stem) for p in files(cfg)[1:]}
    ways = [follow(link, cfg, wires) for link in cfg['link']]
    for w in wires.values():
        w.solve()
    links = [measure(link, steps, wires, cfg['allowed']) for link, steps in zip(cfg['link'], ways)]
    RECORD.write_text(json.dumps({'made_by': "hw/tools/lanes.py, on kicad-physics's field solver", 'files': digests(cfg), 'links': links}, indent=1) + '\n', encoding='utf-8')
    draw(links)
    print('| Link | Lane | Before (-) or after its clock | P after N | Way on the boards |\n|---|---|---|---|---|')
    for link in links:
        for k in link['lanes']:
            print(f"| {link['name']} | {k['lane']} | {k['to_clock_ps']:+.1f} ps | {k['p_to_n_ps']:+.1f} ps | {k['mm_on_boards']} mm |")
        print(f"| {link['name']} | **most** | **{link['worst_ps']:.0f} of {link['limit_ps']:.0f} ps** | {link['worst_p_to_n_ps']:.0f} ps | |")
    return any(link['status'] != 'ok' for link in links)


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--check']):
        raise SystemExit(__doc__)
    if sys.argv[1:]:
        word, said = state()
        print(f'{word}: {said}')
        sys.exit(word != 'ok')
    sys.exit(main())

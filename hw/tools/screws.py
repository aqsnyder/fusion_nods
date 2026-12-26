#!/usr/bin/env python3
"""screws: what the heads of the screws, and the posts under them, touch on each board.

usage, from the repository root:
    python3 hw/tools/screws.py            # every hole: what lies under the metal, on both faces
    python3 hw/tools/screws.py --check    # one line; exit code 1 when a board isn't as meant

A head or a post bears on the highest thing under it. Solder mask on a pour stands some 20 um above a bare pad beside it. So a head
that is wider than its pad's opening in the mask rests on lacquer and grounds nothing; and where a supply runs under it, that lacquer
is all that keeps the supply off the housing. No rule check asks for either: to KiCad a screw has no width. It does keep parts away,
by the courtyards of the holes.

BOARDS says what is meant (D-118, docs/boards.md, "Where the boards' ground meets the housing"):
  ground   joined to the housing: bare ground all round the hole, no mask on copper under the head, no other net under any metal
  free     not joined: no copper at all under any metal
  clear    no matter, as on the bench: only no other net than ground under a head
  later    not as meant yet; what is wrong is cured with the model's next version
"""
import bisect
import math
import re
import sys
from pathlib import Path

HW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HW / 'tools'))
import boardgeom  # noqa: E402
import schdraw  # noqa: E402

HEAD = {1.7: 1.6, 2.2: 2.0, 3.2: 2.8}      # radius of a pan head by the width of its hole: M1.6, M2, M3 (ISO 7045)
FACES = {'front': 'F', 'back': 'B'}
# what is meant, and where a post is wider than the head: its radius by the width of the hole, from the model
BOARDS = {
    'main-board': ('later', {'front': {2.2: 2.2}, 'back': {2.2: 2.2}}),
    'sensor-board': ('ground', {}),        # its other face lies on an insulating film
    'display-board': ('ground', {}),
    'battery-board': ('later', {'back': {2.2: 2.4}}),
    'ui-board': ('ground', {'back': {1.7: 1.75}}),
    'thermal-adapter': ('clear', {}),
    'screen-adapter': ('clear', {}),
}
STEP, FURTHER = 0.1, 1.0                   # the grid that is looked at, and how far beyond the metal the nearest other net is looked for, mm


def number(node, key, default=0.0):
    found = schdraw.first(node, key)
    return float(found[1]) if found else default


class Hole:
    """A screw hole: a place, a direction for a slot, its own copper and its openings in the mask as rings round it."""
    def __init__(self, node, margin):
        part = boardgeom.Footprint(node)
        self.ref, self.at, self.reach = part.ref, (part.x, part.y), (0.0, 0.0)
        self.copper, self.open = {f: [] for f in FACES}, {f: [] for f in FACES}
        for pad in schdraw.find(node, 'pad'):
            size = [float(v) for v in schdraw.first(pad, 'size')[1:3]]
            offset = [float(v) for v in schdraw.first(pad, 'at')[1:3]]
            drill = [float(v) for v in (schdraw.first(pad, 'drill') or [])[1:] if re.match(r'[\d.]+$', str(v))]
            ring = (0.0, min(size) / 2)
            if drill:
                self.width = min(drill)
                if len(drill) > 1:                             # a slot: from its middle to the middle of its round end
                    end = part.place(((drill[0] - min(drill)) / 2, (drill[1] - min(drill)) / 2))
                    self.reach = (end[0] - part.x, end[1] - part.y)
            drawn = schdraw.first(pad, 'primitives')
            if drawn:                                          # a ring drawn as a circle with a thick line
                circle = schdraw.first(drawn, 'gr_circle')
                middle, rim = ([float(v) for v in schdraw.first(circle, k)[1:3]] for k in ('center', 'end'))
                offset = [a + b for a, b in zip(offset, middle)]
                radius, line = math.dist(middle, rim), number(circle, 'width')
                ring = (radius - line / 2, radius + line / 2)
            if math.hypot(*offset) > 1e-6:
                raise SystemExit('%s: a pad that is not round its hole, screws.py cannot read that' % part.ref)
            layers = [str(v) for v in schdraw.first(pad, 'layers')[1:]]
            net = schdraw.first(pad, 'net')
            for face, letter in FACES.items():
                if net and {'*.Cu', letter + '.Cu'} & set(layers):
                    self.copper[face].append((*ring, net[-1]))
                if {'*.Mask', letter + '.Mask'} & set(layers):
                    self.open[face].append((ring[0] - number(pad, 'solder_mask_margin', margin), ring[1] + number(pad, 'solder_mask_margin', margin)))

    def off(self, x, y):
        """Distance of a point from the middle of the hole, or from the line between a slot's two middles."""
        px, py, (rx, ry) = x - self.at[0], y - self.at[1], self.reach
        t = max(-1.0, min(1.0, (px * rx + py * ry) / ((rx * rx + ry * ry) or 1.0)))
        return math.hypot(px - t * rx, py - t * ry)


def stretches(outline, rows):
    """{row: [(x, x)]}: what of each level row lies inside an outline. Holes that KiCad joins to the rim by a slit cancel out."""
    out, low, high = {}, rows[0], rows[-1]
    ax, ay = outline[-1]
    for bx, by in outline:
        if ay != by and (ay >= low or by >= low) and (ay <= high or by <= high):
            for y in rows[bisect.bisect_right(rows, min(ay, by)):bisect.bisect_right(rows, max(ay, by))]:
                out.setdefault(y, []).append(ax + (y - ay) * (bx - ax) / (by - ay))
        ax, ay = bx, by
    return {y: list(zip(xs[::2], xs[1::2])) for y, found in out.items() for xs in [sorted(found)]}


def read(board):
    """(holes, {face: [(net, outline)]} of the pours, {face: [(net, from, to, width)]} of tracks and vias)."""
    text = (HW / board / (board + '.kicad_pcb')).read_text(encoding='utf-8')
    margin = float((re.search(r'\(pad_to_mask_clearance ([-\d.]+)\)', text) or ['', '0'])[1])
    holes, pours, lines = [], {f: [] for f in FACES}, {f: [] for f in FACES}
    for block in re.split(r'\n\t(?=\()', text):
        if block.startswith('(footprint') and re.search(r'"Reference" "H\d+"', block):
            holes.append(Hole(schdraw.parse(block), margin))
        elif block.startswith('(zone'):
            net = re.search(r'\(net "([^"]*)"\)', block)
            for face, letter in FACES.items():
                for fill in re.findall(r'\(filled_polygon\s*\(layer "%s\.Cu"\)(.*?)\n\t\t\)' % letter, block, re.S):
                    pours[face].append((net[1], [(float(x), float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', fill)]))
        elif block.startswith(('(segment', '(arc', '(via')):
            node = schdraw.parse(block)
            net = schdraw.first(node, 'net')[-1]
            for face, letter in FACES.items():
                if block.startswith('(via'):
                    at = tuple(float(v) for v in schdraw.first(node, 'at')[1:3])
                    lines[face].append((net, at, at, number(node, 'size')))
                elif schdraw.first(node, 'layer')[1] == letter + '.Cu':
                    points = [tuple(float(v) for v in schdraw.first(node, k)[1:3]) for k in ('start', 'mid', 'end') if schdraw.first(node, k)]
                    points = boardgeom.arc_points(*points) if len(points) == 3 else points
                    lines[face] += [(net, a, b, number(node, 'width')) for a, b in zip(points, points[1:])]
    return sorted(holes, key=lambda h: int(h.ref[1:])), pours, lines


def beside(p, a, b):
    """Distance of a point from a straight piece."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1.0)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def round_a_hole(hole, face, pours, lines, wide):
    """What lies round a hole on one face, as far as wide, at the points of a grid: [(distance from the hole's middle, direction,
    net or None, bare?)]."""
    count = math.ceil((wide + math.hypot(*hole.reach)) / STEP)
    rows = [round(hole.at[1] + (k + 0.5) * STEP, 4) for k in range(-count, count)]
    fills = [(net, inside) for net, outline in pours if (inside := stretches(outline, rows))]
    ways = [(net, a, b, w / 2) for net, a, b, w in lines if beside(hole.at, a, b) < count * STEP * 1.5 + w / 2]
    out = []
    for y in rows:
        for k in range(-count, count):
            x = hole.at[0] + (k + 0.5) * STEP
            d = hole.off(x, y)
            if hole.width / 2 < d <= wide:
                net = next((n for low, high, n in hole.copper[face] if low <= d <= high), None)
                net = net or next((n for n, a, b, r in ways if beside((x, y), a, b) <= r), None)
                net = net or next((n for n, inside in fills if any(a <= x <= b for a, b in inside.get(y, ()))), None)
                out.append((d, math.atan2(y - hole.at[1], x - hole.at[0]), net, any(low <= d <= high for low, high in hole.open[face])))
    return out


def look(board):
    """[(hole's name, face, radius of the metal, nearest other net as (distance, name) or None, [what isn't as meant])]."""
    meant, posts = BOARDS[board]
    holes, pours, lines = read(board)
    out = []
    for hole in holes:
        head = HEAD[hole.width]
        for face in FACES:
            metal = max(head, posts.get(face, {}).get(hole.width, 0.0))
            found = round_a_hole(hole, face, pours[face], lines[face], metal + FURTHER)
            others = sorted((d, n) for d, _, n, _ in found if n and n != 'GND')
            wrong = ['%s under the metal' % ' and '.join(sorted({n for d, n in others if d <= metal}))] if others and others[0][0] <= metal else []
            if meant == 'free' and any(d <= metal and n == 'GND' for d, _, n, _ in found):
                wrong.append('ground under the metal')
            if meant == 'ground':
                mask = [d for d, _, n, bare in found if d <= head and n and not bare]
                if mask:
                    wrong.append('the head rests on solder mask from %.1f mm on' % min(mask))
                if len({int(18 * (way / math.pi + 1)) % 36 for d, way, n, bare in found if d <= head and n == 'GND' and bare}) < 36:
                    wrong.append('no bare ground all round')
            out.append((hole.ref, face, metal, others[0] if others else None, wrong))
    return out


def state():
    """('ok' or 'wrong', why) for hw/toolcheck.py."""
    seen = {b: look(b) for b in BOARDS if BOARDS[b][0] != 'later'}
    bad = ['%s %s, %s: %s' % (b, ref, face, ', '.join(wrong)) for b, rows in seen.items() for ref, face, _, _, wrong in rows if wrong]
    late = [b for b in BOARDS if BOARDS[b][0] == 'later']
    return ('wrong', '; '.join(bad)) if bad else ('ok', 'heads and posts touch what they are meant to at the %d holes of %d boards%s' % (
        sum(len(rows) // 2 for rows in seen.values()), len(seen), '; to be cured: ' + ', '.join(late) if late else ''))


def main():
    if sys.argv[1:] == ['--check']:
        word, why = state()
        print('Screws: %s, %s' % (word, why))
        return word != 'ok'
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    bad = False
    for board, (meant, _) in BOARDS.items():
        print('%s, meant: %s' % (board, meant))
        for ref, face, metal, other, wrong in look(board):
            print('  %s %-5s  metal out to %.2f mm, %s%s' % (ref, face, metal, 'next other net %s at %.2f' % other[::-1] if other else 'no other net near', ''.join('  ! ' + w for w in wrong)))
            bad = bad or bool(wrong) and meant != 'later'
    return bad


if __name__ == '__main__':
    sys.exit(main())

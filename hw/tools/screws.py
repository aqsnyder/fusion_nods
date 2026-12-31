#!/usr/bin/env python3
"""screws: what the heads of the screws, and the posts under them, touch on each board.

usage, from the repository root:
    python3 hw/tools/screws.py            # every hole: what lies under the metal, on both faces
    python3 hw/tools/screws.py --check    # one line; exit code 1 when a board isn't as meant

A head or a post bears on the highest thing under it. Solder mask on a pour stands some 20 um above a bare pad beside it. So a head
that is wider than its pad's opening in the mask rests on lacquer and grounds nothing; and where a supply runs under it, that lacquer
is all that keeps the supply off the housing. No rule check asks for either: to KiCad a screw has no width. Nor does a screw sit in
the middle of its hole: the thinnest one in the widest hole may stand 0.17 mm off (M1.6, plated), and no other net may lie where a head
or a post gets to with that. Left out is that the fab may set the hole itself 0.075 mm beside its place. By that about one head in 70,000
would get over the next line at H1 on the back of board A, by 0.04 mm at most, and no other metal on any board of the goggle.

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

HEAD = {1.7: 1.6, 2.2: 1.9, 3.2: 2.8}      # radius of the widest head by the width of its hole: M1.6 and M3 with pan heads (ISO 7045), M2 with low ones (ISO 14580)
THIN = {1.7: 1.496, 2.2: 1.886, 3.2: 2.874}   # the thinnest of these screws (ISO 965, 6g)
WIDER = {'thru_hole': 0.13, 'np_thru_hole': 0.2}   # mm, how much wider JLCPCB may make a plated and a plain hole (of plain ones its page names only slots)
BESIDE = 0.09                              # mm, what JLCPCB asks for between an opening in the mask and other copper
FACES = {'front': 'F', 'back': 'B'}
# what is meant, and where a post is wider than the head: its radius by the width of the hole, from the model
BOARDS = {
    'main-board': ('ground', {}),          # its posts are 3.6 mm wide, less than a head
    'sensor-board': ('ground', {}),        # its other face lies on an insulating film
    'display-board': ('ground', {}),
    'battery-board': ('free', {'back': {2.2: 2.4, 1.7: 1.8}}),
    'ui-board': ('ground', {'back': {1.7: 1.75}}),
    'thermal-adapter': ('clear', {}),
    'screen-adapter': ('clear', {}),
}
STEP = 0.1                                 # mm, the grid of points that is looked at under a head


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
                self.play = (self.width + WIDER[pad[2]] - THIN[self.width]) / 2       # how far off its middle a screw may stand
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


def pad_outline(part, pad):
    """A pad as the rectangle between the middles of its rounded corners, and the radius of those."""
    at, (w, h) = [float(v) for v in schdraw.first(pad, 'at')[1:]], (float(v) for v in schdraw.first(pad, 'size')[1:3])
    r = min(w, h) * {'circle': 0.5, 'oval': 0.5, 'roundrect': number(pad, 'roundrect_rratio')}.get(str(pad[3]), 0.0)
    x, y = part.place(at[:2])
    turn = math.radians(at[2] if len(at) > 2 else 0.0)
    corners = [(a * (w / 2 - r), b * (h / 2 - r)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return [(x + a * math.cos(turn) + b * math.sin(turn), y - a * math.sin(turn) + b * math.cos(turn)) for a, b in corners], r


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
    """(holes, {face: [(net, outline, 0)]} of the pours, {face: [(net, from, to, width)]} of tracks and vias, {face: [(net, outline, how far the
    copper goes beyond it)]} of the other parts' pads)."""
    text = (HW / board / (board + '.kicad_pcb')).read_text(encoding='utf-8')
    margin = float((re.search(r'\(pad_to_mask_clearance ([-\d.]+)\)', text) or ['', '0'])[1])
    holes, pours, lines, pads = [], {f: [] for f in FACES}, {f: [] for f in FACES}, {f: [] for f in FACES}
    for block in re.split(r'\n\t(?=\()', text):
        if block.startswith('(footprint') and re.search(r'"Reference" "H\d+"', block):
            holes.append(Hole(schdraw.parse(block), margin))
        elif block.startswith('(footprint'):
            node = schdraw.parse(block)
            part = boardgeom.Footprint(node)
            for pad in schdraw.find(node, 'pad'):
                net, layers = schdraw.first(pad, 'net'), {str(v) for v in schdraw.first(pad, 'layers')[1:]}
                for face, letter in FACES.items():
                    if net and {'*.Cu', letter + '.Cu'} & layers:
                        pads[face].append((net[-1], *pad_outline(part, pad)))
        elif block.startswith('(zone'):
            net = re.search(r'\(net "([^"]*)"\)', block)
            for face, letter in FACES.items():
                for fill in re.findall(r'\(filled_polygon\s*\(layer "%s\.Cu"\)(.*?)\n\t\t\)' % letter, block, re.S):
                    pours[face].append((net[1], [(float(x), float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', fill)], 0.0))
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
    return sorted(holes, key=lambda h: int(h.ref[1:])), pours, lines, pads


def beside(p, a, b):
    """Distance of a point from a straight piece."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1.0)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def others(hole, pours, lines, pads):
    """[(distance from the hole's middle, net)] of all copper on a face that isn't ground, the nearest first."""
    ends = [tuple(a + k * b for a, b in zip(hole.at, hole.reach)) for k in (-1, 1)]
    gap = lambda a, b: min(beside(ends[0], a, b), beside(ends[1], a, b), beside(a, *ends), beside(b, *ends))       # noqa: E731
    out = [(gap(a, b) - w / 2, net) for net, a, b, w in lines if net != 'GND']
    out += [(min(gap(a, b) for a, b in zip(outline, outline[1:] + outline[:1])) - r, net) for net, outline, r in pours + pads if net != 'GND']
    return sorted(out)


def round_a_hole(hole, face, pours, lines, wide):
    """What lies round a hole on one face, as far as wide, at the points of a grid: [(distance from the hole's middle, direction,
    net or None, bare?)]."""
    count = math.ceil((wide + math.hypot(*hole.reach)) / STEP)
    rows = [round(hole.at[1] + (k + 0.5) * STEP, 4) for k in range(-count, count)]
    fills = [(net, inside) for net, outline, _ in pours if (inside := stretches(outline, rows))]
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
    """[(hole's name, face, how far from its middle metal can get, nearest other net as (distance, name), [what isn't as meant])]."""
    meant, posts = BOARDS[board]
    holes, pours, lines, pads = read(board)
    out = []
    for hole in holes:
        head = HEAD[hole.width]
        for face in FACES:
            metal = max(head, posts.get(face, {}).get(hole.width, 0.0)) + hole.play
            found = round_a_hole(hole, face, pours[face], lines[face], metal)
            near = others(hole, pours[face], lines[face], pads[face])
            opening = max((high for _, high in hole.open[face]), default=0.0)
            wrong = []
            if near[0][0] < metal:
                wrong.append('%s where metal can get to' % ' and '.join(sorted({n for d, n in near if d < metal})))
            elif near[0][0] < opening + BESIDE:
                wrong.append('%s %.2f mm beside the opening in the mask' % (near[0][1], near[0][0] - opening))
            if meant == 'free' and any(n == 'GND' for _, _, n, _ in found):
                wrong.append('ground where metal can get to')
            if meant == 'ground':
                mask = [d for d, _, n, bare in found if d <= head and n and not bare]
                if mask:
                    wrong.append('the head rests on solder mask from %.1f mm on' % min(mask))
                if len({int(18 * (way / math.pi + 1)) % 36 for d, way, n, bare in found if d <= head and n == 'GND' and bare}) < 36:
                    wrong.append('no bare ground all round')
            out.append((hole.ref, face, metal, near[0], wrong))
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
            print('  %s %-5s  metal out to %.2f mm, next other net %s at %.2f%s' % (ref, face, metal, *other[::-1], ''.join('  ! ' + w for w in wrong)))
            bad = bad or bool(wrong) and meant != 'later'
    return bad


if __name__ == '__main__':
    sys.exit(main())

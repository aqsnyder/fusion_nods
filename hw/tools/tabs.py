#!/usr/bin/env python3
"""tabs: where a fab may hold each board while its parts go on.

usage, from the repository root:
    python3 hw/tools/tabs.py            # every place with what is near it, and the line for each order sheet
    python3 hw/tools/tabs.py --check    # one line; exit code 1 when a place is no longer good or an order sheet says something else
    python3 hw/tools/tabs.py --draw     # docs/assets/img/boards/tabs.svg

An assembly line takes no board as small as ours: JLCPCB's begins at 70 x 70 mm
(https://jlcpcb.com/capabilities/pcb-assembly-capabilities). So the fab puts a frame round a board, joins the two by a few small
tabs, cuts the board free at the end, and asks nobody where the tabs may be. Here it matters. Beside some edges the goggle leaves
0.2 or 0.3 mm, and what is left of a tab there would push the board, on board B the image sensor with it, out of its place. And a
tab that is broken off bends the board, which cracks ceramic capacitors close by.

TABS is the one list of good places. The room comes from the model, through mechanical/ecad/edges.json (fit.py edges), the parts from
the board file. A board whose outline or parts have moved is checked here again; hw/toolcheck.py does it too. After a change here put
the new line into the board's fab-rules.toml, under [notes] fab.

Not in the list: the flexes, which come cut out by laser or knife, and the light boards. Those are aluminium, are ordered singly (JLCPCB
makes them from 5 x 5 mm, https://jlcpcb.com/help/article/pcb-dimensions), and carry one LED each.
"""
import json
import math
import re
import sys
import tomllib
from pathlib import Path

HW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HW / 'tools'))
import boardgeom  # noqa: E402
import schdraw  # noqa: E402

EDGES = HW.parent / 'mechanical' / 'ecad' / 'edges.json'
PICTURE = HW.parent / 'docs' / 'assets' / 'img' / 'boards' / 'tabs.svg'
WIDTH, GAP = 5.0, 2.0        # of a tab with its row of small holes, and between board and frame: https://jlcpcb.com/capabilities/pcb-capabilities
STUB, ROUTED = 0.3, 0.2      # what may be left of a tab, our choice; and how far off a routed outline may be, the same page
CERAMIC = 1.5                # least distance of a ceramic capacitor from a tab, mm. An estimate: makers only say "not near" and "not across"
# the middle of each tab, mm from the upper left corner of the outline, seen from the front
TABS = {
    'main-board': [(21.0, 0), (65.5, 0), (26.0, 24.0), (66.3, 24.0)],
    'sensor-board': [(18.5, 0), (4.9, 23.4), (18.5, 23.4)],
    'display-board': [(0, 16.0), (0, 28.0), (33.4, 12.4), (33.4, 28.5)],
    'battery-board': [(29.5, 0), (0, 7.7), (56.0, 7.7)],
    'ui-board': [(0, 9.0), (25.6, 8.0), (21.0, 23.1)],
    'screen-adapter': [(0, 16.6), (42.0, 19.0)],
    'thermal-adapter': [(6.0, 0), (25.0, 0), (4.3, 46.0), (44.0, 46.0)],
}


def read(board):
    """A board file's size, straight edges and components: (width, height), [(p, q)], [(reference, front?, box, ceramic?, how far its
    body stands out over the outline)], all from the outline's upper left corner."""
    blocks = re.split(r'\n\t(?=\()', (HW / board / (board + '.kicad_pcb')).read_text(encoding='utf-8'))
    edge = [boardgeom.graphic(schdraw.parse(b)) for b in blocks if b.startswith('(gr_') and '(layer "Edge.Cuts")' in b]
    points = [p for s in edge for p in boardgeom.shape_points(s)]
    x0, y0, x1, y1 = (f(p[i] for p in points) for f in (min, max) for i in (0, 1))
    lines = [(s[1], s[2]) for s in edge if s[0] == 'line']
    lines += [pair for s in edge if s[0] in ('poly', 'path') for pair in zip(s[1], s[1][1:] + s[1][:s[0] == 'poly'])]
    parts = []
    for node in (schdraw.parse(b) for b in blocks if b.startswith('(footprint')):
        part = boardgeom.Footprint(node)
        body = [p for g in node[2:] if isinstance(g, list) and str(g[0]).startswith('fp_') and str((schdraw.first(g, 'layer') or ['', ''])[1]).endswith('.Fab')
                and (shape := boardgeom.graphic(g, part.place, part.scale)) for p in boardgeom.shape_points(shape)]
        out = max([0.0] + [max(x0 - x, x - x1, y0 - y, y - y1) for x, y in body])
        box = tuple(v - o for v, o in zip(part.box, (x0, y0, x0, y0)))
        if part.ref and not re.match(r'(TP|FID|H)\d', part.ref):
            parts.append((part.ref, part.side == 'top', box, bool(re.match(r'C\d', part.ref)) and ':CP_' not in part.lib_id, out))
    return (x1 - x0, y1 - y0), [tuple((x - x0, y - y0) for x, y in line) for line in lines], parts


def ends(place, size):
    """The piece of the edge that a tab takes, and the way out of the board there."""
    x, y = place
    if min(x, size[0] - x) < 0.05:
        return ((x, y - WIDTH / 2), (x, y + WIDTH / 2)), (-1 if x < 1 else 1, 0)
    return ((x - WIDTH / 2, y), (x + WIDTH / 2, y)), (0, -1 if y < 1 else 1)


def off(point, line):
    """Distance of a point from a line's piece."""
    (ax, ay), (bx, by) = line
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((point[0] - ax) * dx + (point[1] - ay) * dy) / ((dx * dx + dy * dy) or 1)))
    return math.hypot(point[0] - ax - t * dx, point[1] - ay - t * dy)


def apart(line, box):
    """Distance of a level or upright piece of the edge from a component."""
    (ax, ay), (bx, by) = line
    return math.hypot(max(box[0] - bx, ax - box[2], 0), max(box[1] - by, ay - box[3], 0))


def room(board, line):
    """The least room in the goggle outside a piece of the edge; None on the boards of the bench. A tab may reach over two rows."""
    rows = json.loads(EDGES.read_text(encoding='utf-8'))['boards'].get(board)
    if rows is None:
        return None
    (ax, ay), (bx, by) = line
    level = ay == by
    found = []
    for r in rows['edges']:
        (px, py), (qx, qy) = sorted((r['from'], r['to']))
        same = abs(py - ay) < 0.11 and abs(qy - ay) < 0.11 if level else abs(px - ax) < 0.11 and abs(qx - ax) < 0.11
        if same and (min(qx, bx) - max(px, ax) if level else min(max(py, qy), by) - max(min(py, qy), ay)) > 0:
            found.append(r['room'])
    return min(found, default=0)


def places(board, known=None):
    """[(place, on a straight edge?, room, nearest component, nearest ceramic capacitor)]; the last two as (distance, reference)."""
    size, lines, parts = known or read(board)
    out = []
    for place in TABS[board]:
        piece, _ = ends(place, size)
        near = sorted((apart(piece, box), ref, ceramic) for ref, _, box, ceramic, _ in parts)
        out.append((place, any(off(piece[0], e) < 0.02 and off(piece[1], e) < 0.02 for e in lines), room(board, piece), near[0][:2],
                    next((n[:2] for n in near if n[2]), (99, 'none'))))
    return out


def tightest(board):
    """The least room beside any edge of a board in the goggle, or None."""
    rows = json.loads(EDGES.read_text(encoding='utf-8'))['boards'].get(board)
    return min(r['room'] for r in rows['edges']) if rows else None


def words(board, known=None):
    """The line for the order sheet."""
    parts = (known or read(board))[2]
    at = ['(%g, %g)' % p for p in TABS[board]]
    least = tightest(board)
    text = ('Frame for assembly: hold the board only by breakaway tabs of %g mm with their middle at %s and %s mm from the upper left corner of the outline, seen from '
            'the front. No V-cut and no tab anywhere else%s. The small holes of a tab lie outside the outline, and at most %g mm may be left standing out over it. '
            'Mill or cut the tabs, never break them. The gap to the frame is %g mm') % (
                WIDTH, ', '.join(at[:-1]), at[-1], ': the housing leaves as little as %.1f mm beside this board' % least if least is not None and least < STUB + ROUTED else '', STUB, GAP)
    over = ['%s stands %.1f mm out over the edge' % (ref, out) for ref, _, _, _, out in parts if out >= 0.05]
    return text + (': ' + ' and '.join(over) if over else '') + '.'


def wrong(board):
    """What is not right with a board's places, in words; empty when all is."""
    known = read(board)
    out = []
    for place, straight, free, part, ceramic in places(board, known):
        name = 'the tab at (%g, %g)' % place
        if not straight:
            out.append(name + ' is on no straight edge')
        if free is not None and free < STUB + ROUTED:
            out.append('%s has only %.2f mm of room in the goggle' % (name, free))
        if part[0] < 0.1:
            out.append('%s is in the way of %s' % (part[1], name))
        if ceramic[0] < CERAMIC:
            out.append('%s is %.1f mm from %s' % (ceramic[1], ceramic[0], name))
    out += ['%s stands too far out for a gap of %g mm' % (p[0], GAP) for p in known[2] if p[4] > GAP - 0.4]
    drawn = json.loads(EDGES.read_text(encoding='utf-8'))['boards'].get(board)
    if drawn:
        model = json.loads((EDGES.parent / (board + '_interface.json')).read_text(encoding='utf-8'))['onshape']['version']
        if drawn['version'] != model:
            out.append("mechanical/ecad/edges.json is of the model's %s, not %s: fit.py edges" % (drawn['version'], model))
        if any(abs(a - b) > 0.06 for a, b in zip(drawn['size'], known[0])):
            out.append('mechanical/ecad/edges.json has it %g x %g mm large' % tuple(drawn['size']))
    notes = tomllib.loads((HW / board / 'fab-rules.toml').read_text(encoding='utf-8')).get('notes', {})
    if words(board, known) not in notes.get('fab', []):
        out.append('fab-rules.toml does not say it, under [notes] fab')
    return out


def state():
    """('ok' or 'wrong', why) for hw/toolcheck.py."""
    bad = ['%s: %s' % (b, ', '.join(w)) for b in TABS if (w := wrong(b))]
    return ('wrong', '; '.join(bad)) if bad else ('ok', '%d places to hold the %d rigid boards by, all clear of parts and of the housing' % (
        sum(map(len, TABS.values())), len(TABS)))


def draw():
    """The goggle's boards at one scale, their components, the tabs, and the edges where nothing may be left standing."""
    names = {'main-board': 'A, main', 'sensor-board': 'B, camera sensor', 'display-board': 'D, screen', 'battery-board': 'E, battery', 'ui-board': 'F, buttons and lights'}
    scale, wide, margin = 7.4, 860, 60.0
    rows = [['main-board'], ['sensor-board', 'display-board', 'ui-board'], ['battery-board']]
    top, body = 14.0, []

    def rect(x, y, w, h, more):
        body.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (x, y, w, h, more))

    def text(x, y, words, more=''):
        body.append('<text x="%.1f" y="%.1f"%s>%s</text>' % (x, y, more, words))

    for row in rows:
        known = {b: read(b) for b in row}
        left, high = margin, max(known[b][0][1] for b in row) * scale
        for board in row:
            size, lines, parts = known[board]
            x0, y0 = left, top + 40
            text(x0, top + 12, names[board], ' font-weight="600"')
            for ref, front, box, _, _ in parts:
                rect(x0 + box[0] * scale, y0 + box[1] * scale, (box[2] - box[0]) * scale, (box[3] - box[1]) * scale,
                     'fill="#dfe8f2"' if front else 'fill="none" stroke="#c4c4c4" stroke-dasharray="3 2"')
            blocks = re.split(r'\n\t(?=\()', (HW / board / (board + '.kicad_pcb')).read_text(encoding='utf-8'))
            shapes = [boardgeom.shape_points(boardgeom.graphic(schdraw.parse(b))) for b in blocks if b.startswith('(gr_') and '(layer "Edge.Cuts")' in b]
            low = [min(p[i] for s in shapes for p in s) for i in (0, 1)]
            for s in shapes:
                body.append('<polyline points="%s" fill="none" stroke="#191919" stroke-width="1.6"/>' % ' '.join(
                    '%.1f,%.1f' % (x0 + (x - low[0]) * scale, y0 + (y - low[1]) * scale) for x, y in s))
            model = json.loads(EDGES.read_text(encoding='utf-8'))['boards'].get(board, {'edges': []})
            for r in model['edges']:
                if r['room'] < STUB + ROUTED and math.dist(r['from'], r['to']) > 3:
                    (ax, ay), (bx, by) = r['from'], r['to']
                    out = (-1 if ax < 1 else 1, 0) if ax == bx else (0, -1 if ay < 1 else 1)
                    body.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="4"/>' % tuple(
                        o + v * scale + d * 3.5 for o, v, d in ((x0, ax, out[0]), (y0, ay, out[1]), (x0, bx, out[0]), (y0, by, out[1]))))
                    mx, my = x0 + (ax + bx) / 2 * scale + out[0] * 12, y0 + (ay + by) / 2 * scale + out[1] * 20
                    text(mx, my + 4, '%.2f' % r['room'], ' fill="#c0392b" text-anchor="%s"' % {-1: 'end', 0: 'middle', 1: 'start'}[out[0]])
            for place in TABS[board]:
                (p, q), out = ends(place, size)
                a = [min(p[i], q[i]) + min(0, out[i]) * GAP for i in (0, 1)]
                rect(x0 + a[0] * scale, y0 + a[1] * scale, (abs(q[0] - p[0]) + abs(out[0]) * GAP) * scale, (abs(q[1] - p[1]) + abs(out[1]) * GAP) * scale, 'fill="#f47230"')
            left += size[0] * scale + 74
        top += high + 76
    key = [('fill="#f47230"', 'tab, 5 mm'), ('fill="#c0392b"', 'less than %g mm of room in the goggle' % (STUB + ROUTED)), ('fill="#dfe8f2"', 'part on the front'),
           ('fill="none" stroke="#c4c4c4" stroke-dasharray="3 2"', 'on the back')]
    x = margin
    for look, what in key:
        rect(x, top + 2, 16, 12, look)
        text(x + 22, top + 13, what)
        x += 48 + 7.3 * len(what)
    PICTURE.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="sans-serif" font-size="14">\n<rect width="100%%" height="100%%" fill="#ffffff"/>\n%s\n</svg>\n' % (
        wide, top + 28, '\n'.join(body)), encoding='utf-8', newline='\n')
    print('%s written' % PICTURE.relative_to(HW.parent))


def main():
    if sys.argv[1:] == ['--check']:
        word, why = state()
        print('Tabs: %s, %s' % (word, why))
        return word != 'ok'
    if sys.argv[1:] == ['--draw']:
        return draw()
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    bad = False
    for board in TABS:
        known = read(board)
        print('%s, %.1f x %.1f mm' % (board, *known[0]))
        for place, straight, free, part, ceramic in places(board, known):
            print('  (%4.1f, %4.1f)  %s  %s %.1f mm, nearest ceramic capacitor %s %.1f mm%s' % (
                *place, 'room  -  ' if free is None else 'room %.2f' % free, part[1], part[0], ceramic[1], ceramic[0], '' if straight else '  ! no straight edge'))
        print('  ' + words(board, known))
        for w in wrong(board):
            bad = True
            print('  ! ' + w)
    return bad


if __name__ == '__main__':
    sys.exit(main())

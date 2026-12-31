#!/usr/bin/env python3
"""Does the solder have a way out of a pad?

A via whose hole lies in a pad draws the joint's solder into it. A hole of 0.2 mm through a board of 0.8 takes 0.025 mm3, more than the
0.017 that a stencil of 0.10 mm leaves on a pad of size 0402. Lacquer can't close it there, because a pad is an opening in the lacquer.
JLCPCB fills such holes and plates them over, from six layers up as a matter of course, on four for a charge
(https://jlcpcb.com/blog/five-via-finishes), and only if somebody knows of them: to KiCad a via in a pad of its own net is fine. So no hole
comes nearer than 0.1 mm to a pad with solder paste, unless the board's vias are ordered filled and capped, as the main board's are.

Under a chip's heat pad holes are wanted, they carry the heat away. Its paste comes through openings of its own, and TI's drawings ask that
vias under them be "filled, plugged or tented". So there the lacquer has to close the hole on the far face.

    python3 hw/tools/holes.py            # every board: its vias, how they are ordered, and those that a pad's solder can run into
    python3 hw/tools/holes.py --check    # one line, exit code 1 if there is one

Standard library only. hw/toolcheck.py asks for the same.
"""
import re
import sys
from pathlib import Path

HW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HW / 'tools'))
import boardgeom  # noqa: E402
import schdraw  # noqa: E402
import screws  # noqa: E402

AWAY = 0.1                                          # mm from a hole's edge to a pad's: JLCPCB may set the hole 0.075 mm beside its place
FACES = {'F': 'front', 'B': 'back'}
LATER = {}                                          # {board: when it is cured}, known to have such holes


def beyond(p, corners, r):
    """How far a point lies outside a pad, negative inside: the pad is the rectangle between the middles of its round corners, and r more."""
    edge = min(screws.beside(p, a, b) for a, b in zip(corners, corners[1:] + corners[:1]))
    turns = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for a, b in zip(corners, corners[1:] + corners[:1])]
    inside = all(t > 0 for t in turns) or all(t < 0 for t in turns)
    return (-edge if inside else edge) - r


def closed(node, what, face):
    """Whether a via, or the board for all of them, has this face tented, or its hole filled or capped."""
    found = schdraw.first(node, what)
    if not found:
        return None
    word = schdraw.first(found, {'F': 'front', 'B': 'back'}[face]) if len(found) > 1 and isinstance(found[1], list) else None
    return str(word[1] if word else found[1]) in ('yes', FACES[face])


def read(board):
    """([(place, hole's width, net, filled and capped, {face: tented})] of the vias, [(name, face, corners, r, a window of paste alone)] of all
    openings in the stencils)."""
    text = (HW / board / (board + '.kicad_pcb')).read_text(encoding='utf-8')
    vias, pads = [], []
    setup = schdraw.parse(re.search(r'\n\t(\(setup.*?\n\t\))', text, re.S)[1])
    for block in re.split(r'\n\t(?=\()', text):
        if block.startswith('(via'):
            node = schdraw.parse(block)
            tented = {}
            for face in FACES:
                own = closed(node, 'tenting', face)
                tented[face] = closed(setup, 'tenting', face) if own is None else own
            vias.append((tuple(float(v) for v in schdraw.first(node, 'at')[1:3]), screws.number(node, 'drill'), str(schdraw.first(node, 'net')[-1]),
                         bool(closed(node, 'filling', 'F') and closed(node, 'capping', 'F')), tented))
        elif block.startswith('(footprint'):
            node = schdraw.parse(block)
            part = boardgeom.Footprint(node)
            for pad in schdraw.find(node, 'pad'):
                layers = {str(v) for v in schdraw.first(pad, 'layers')[1:]}
                if schdraw.first(pad, 'drill'):
                    continue
                for face in FACES:
                    if {'*.Paste', face + '.Paste'} & layers:
                        pads.append(('%s.%s' % (part.ref, pad[1]), face, *screws.pad_outline(part, pad), not str(pad[1])))
    return vias, pads


def look(board):
    """(vias, how many of them are filled and capped, [(distance, hole's net and place, pad, face, what is wrong)])."""
    vias, pads = read(board)
    out = []
    for name, face, corners, r, window in pads:
        x0, x1 = min(c[0] for c in corners) - r - 1, max(c[0] for c in corners) + r + 1
        y0, y1 = min(c[1] for c in corners) - r - 1, max(c[1] for c in corners) + r + 1
        for at, width, net, full, tented in vias:
            if full or not (x0 < at[0] < x1 and y0 < at[1] < y1):
                continue
            gap = beyond(at, corners, r) - width / 2
            far = {'F': 'B', 'B': 'F'}[face]
            if gap < AWAY - 1e-3 and not (window and tented[far]):
                out.append((gap, '%s at %.2f, %.2f' % (net, *at), name, face, 'open on the far face too' if window else 'solder runs into it'))
    return len(vias), sum(v[3] for v in vias), sorted(out)


def seen():
    return {p.parent.name: look(p.parent.name) for p in sorted(HW.glob('*/*.kicad_pcb'))}


def state(boards=None):
    """('ok' or 'wrong', why) for hw/toolcheck.py."""
    boards = boards or seen()
    bad = ['%s: %d holes in or beside pads (%s)' % (b, len(rows), ', '.join(dict.fromkeys(q[2] for q in rows[:6])) + (' ...' if len(rows) > 6 else ''))
           for b, (_, _, rows) in boards.items() if rows and b not in LATER]
    bad += ['%s stands in LATER and has no such hole' % b for b in LATER if not boards[b][2]]
    late = ['%s, %d holes, %s' % (b, len(boards[b][2]), LATER[b]) for b in LATER]
    full = [b for b, row in boards.items() if row[0] and row[1] == row[0]]
    return ('wrong', '; '.join(bad)) if bad else ('ok', 'none of %d vias lets the solder out of a pad%s%s' % (
        sum(row[0] for b, row in boards.items() if b not in LATER), ' (%s: all filled and capped)' % ', '.join(full) if full else '',
        '; to be cured: ' + '; '.join(late) if late else ''))


def main():
    boards = seen()
    if sys.argv[1:] == ['--check']:
        word, why = state(boards)
        print('Holes: %s, %s' % (word, why))
        return word != 'ok'
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    for board, (count, full, rows) in boards.items():
        print('%-16s %4d vias, %s' % (board, count, 'all filled and capped' if count and full == count else '%d filled and capped' % full))
        for gap, hole, pad, face, why in rows:
            print('    ! %-9s %-5s %-34s %5.2f mm %s' % (pad, FACES[face], hole, gap, 'off its edge: ' + why if gap > 0 else 'in it: ' + why))
    return state(boards)[0] != 'ok'


if __name__ == '__main__':
    sys.exit(main())

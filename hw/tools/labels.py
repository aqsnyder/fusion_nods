#!/usr/bin/env python3
"""Can every label on the boards be read once it is printed?

A fab prints letters only from a certain size on. JLCPCB wants 1.0 mm of height and strokes of 0.15 mm, and says of smaller ones that they "will be
unidentifiable" (https://jlcpcb.com/capabilities/pcb-capabilities). Its finer printing takes 0.8 mm and 0.10, when the order asks for it
(https://jlcpcb.com/blog/character-design-specifications). PCBWay takes 0.8 and 0.15 (https://www.pcbway.com/capabilities.html).
KiCad's rule check finds letters that are too small, but only as a warning, and our own checks ask for errors. So this reads every visible text on
both silkscreens of every board. That none of them touches a pad or another label is still the rule check's work: run it with
--severity-warning too.

    python3 hw/tools/labels.py            # every board: its labels, the smallest of them, and those that are too small
    python3 hw/tools/labels.py --check    # one line, exit code 1 if a label can't be read or the order doesn't ask for the finer printing

Standard library only. hw/toolcheck.py asks for the same.
"""
import re
import sys
import tomllib
from pathlib import Path

HW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HW / 'tools'))
import schdraw  # noqa: E402

LEAST = {'jlcpcb': (1.0, 0.15), 'pcbway': (0.8, 0.15)}       # height and stroke, mm, by the first word of the board's fab profile
FINER, ASKED = {'jlcpcb': (0.8, 0.10)}, 'high-precision'     # with the finer printing, and the word by which an order sheet asks for it
LATER = {}                                                      # {board: when it is cured}, known to be too small


def read(board):
    """[(text, height, stroke)] of all labels that are printed."""
    tree = schdraw.parse((HW / board / (board + '.kicad_pcb')).read_text(encoding='utf-8'))
    nodes = [(n, 1) for n in schdraw.find(tree, 'gr_text')]
    for part in schdraw.find(tree, 'footprint'):
        nodes += [(n, 2) for kind in ('property', 'fp_text') for n in schdraw.find(part, kind)]
    out = []
    for node, words in nodes:
        layer = schdraw.first(node, 'layer')
        if not layer or str(layer[1]) not in ('F.SilkS', 'B.SilkS') or schdraw.is_hidden(node) or not str(node[words]).strip():
            continue
        font = schdraw.first(schdraw.first(node, 'effects'), 'font')
        out.append((str(node[words]), float(schdraw.first(font, 'size')[1]), float(schdraw.first(font, 'thickness')[1])))
    return out


def limits(board):
    """(height, stroke, whether the order asks for the finer printing)."""
    fab = re.search(r'^# fab-profile: (\w+)', (HW / board / (board + '.kicad_dru')).read_text(encoding='utf-8'), re.M)[1]
    rules = HW / board / 'fab-rules.toml'
    spec = tomllib.loads(rules.read_text(encoding='utf-8')).get('spec', {}) if rules.exists() else {}
    fine = fab in FINER and ASKED in spec.get('silkscreen', '').lower()
    return (*(FINER[fab] if fine else LEAST[fab]), fine)


def look():
    """{board: (its labels, those that are too small, height, stroke, finer printing)}."""
    out = {}
    for path in sorted(HW.glob('*/*.kicad_pcb')):
        board = path.parent.name
        labels, (height, stroke, fine) = read(board), limits(board)
        out[board] = labels, [q for q in labels if q[1] < height - 1e-6 or q[2] < stroke - 1e-6], height, stroke, fine
    return out


def state():
    """('ok' or 'wrong', why) for hw/toolcheck.py."""
    seen = look()
    bad = ['%s: %d labels under %.1f mm (%s)' % (b, len(small), height, ', '.join(q[0] for q in small[:6]) + (' ...' if len(small) > 6 else ''))
           for b, (_, small, height, _, _) in seen.items() if small and b not in LATER]
    bad += ['%s stands in LATER and has no label that is too small' % b for b in LATER if not seen[b][1]]
    late = ['%s, %d labels, %s' % (b, len(seen[b][1]), LATER[b]) for b in LATER]
    fine = [b for b, row in seen.items() if row[4]]
    good = sum(len(row[0]) - len(row[1]) for row in seen.values())
    return ('wrong', '; '.join(bad)) if bad else ('ok', '%d labels on %d boards are large enough for their fab%s%s' % (
        good, len(seen) - len(LATER), ' (%s with the finer printing that its order asks for)' % ', '.join(fine) if fine else '',
        '; to be cured: ' + '; '.join(late) if late else ''))


def main():
    if sys.argv[1:] == ['--check']:
        word, why = state()
        print('Labels: %s, %s' % (word, why))
        return word != 'ok'
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    for board, (labels, small, height, stroke, fine) in look().items():
        print('%-16s %3d labels, the smallest %.1f mm high with strokes of %.2f. Asked for: %.1f and %.2f%s' % (
            board, len(labels), min(q[1] for q in labels), min(q[2] for q in labels), height, stroke, ', finer printing' if fine else ''))
        for text, h, s in small:
            print('    ! %-40s %.1f mm, %.2f' % (text[:40], h, s))
    return state()[0] != 'ok'


if __name__ == '__main__':
    sys.exit(main())

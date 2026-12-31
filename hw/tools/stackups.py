#!/usr/bin/env python3
"""stackups: what each board is built from, layer by layer, as a fab lists it.

usage, from the repository root:
    python3 hw/tools/stackups.py            # every board's build, and whether its files say the same
    python3 hw/tools/stackups.py --check    # one line; exit code 1 when a board's files say something else

Every gen/layout.py takes its board's layers from here, so that the widths of the fast lines, the losses and the heat are worked out
with what will really be made. Another build means: change it here, run that board's scripts, correct its fab-rules.toml and its
note on the front page and its row in order/supplies.json, then every tool (hw/README.md).

Where the numbers come from, all read on 2026-12-25:
  JLCPCB   names and thicknesses: https://jlcpcb.com/pcb-impedance-calculator . For every number of layers and thickness it offers
           several; ours are among those that it does not mark as special. Permittivities and the solder mask: its guide to that
           page, https://jlcpcb.com/help/article/User-Guide-to-the-JLCPCB-Impedance-Calculator (laminates Nan Ya NP-155F up to
           eight layers, Shengyi S1000-2M from ten on). Copper inside is 0.5 oz there unless 1 oz is asked for: another build.
  PCBWay   https://pcbway.com/pcb_prototype/Stack_up_for_FPC.html , two layers, number 4
"""
import json
import re
import sys
import tomllib
from pathlib import Path

HW = Path(__file__).resolve().parents[1]
OZ, HALF, ONE = 0.035, 0.0152, 0.030                         # copper as finished: outside, 0.5 oz inside, 1 oz inside
NP, SY = 'NP-155F', 'S1000-2M'
# name: (the fab's own name, nominal mm, copper inside, [(kind, what, mm, permittivity)] from the front to the back)
BUILDS = {
    'JLC04081H-3313': ('JLCPCB', 0.8, HALF, NP, [('prepreg', '3313', 0.0994, 4.1), ('core', '', 0.5, 4.48),
                                                 ('prepreg', '3313', 0.0994, 4.1)]),
    'JLC04101H-3313': ('JLCPCB', 1.0, HALF, NP, [('prepreg', '3313', 0.0994, 4.1), ('core', '', 0.7, 4.53),
                                                 ('prepreg', '3313', 0.0994, 4.1)]),
    'JLC041211-3313': ('JLCPCB', 1.2, ONE, NP, [('prepreg', '3313', 0.092, 4.1), ('core', '', 0.83, 4.43),
                                                ('prepreg', '3313', 0.092, 4.1)]),
    'JLC04161H-3313': ('JLCPCB', 1.6, HALF, NP, [('prepreg', '3313', 0.0994, 4.1), ('core', '', 1.265, 4.43),
                                                 ('prepreg', '3313', 0.0994, 4.1)]),
    'JLC04161H-7628': ('JLCPCB', 1.6, HALF, NP, [('prepreg', '7628', 0.2104, 4.4), ('core', '', 1.065, 4.43),
                                                 ('prepreg', '7628', 0.2104, 4.4)]),
    'JLC061211-2116': ('JLCPCB', 1.2, ONE, NP, [('prepreg', '2116', 0.109, 4.16), ('core', '', 0.3, 4.41),
                                                ('prepreg', '2116', 0.218, 4.16), ('core', '', 0.3, 4.41),
                                                ('prepreg', '2116', 0.109, 4.16)]),
    'JLC12161H-2313': ('JLCPCB', 1.6, HALF, SY, [('prepreg', '2313', 0.0964, 4.31)]
                       + [('core', '', 0.15, 4.53), ('prepreg', '2116', 0.1118, 4.29)] * 4
                       + [('core', '', 0.15, 4.53), ('prepreg', '2313', 0.0964, 4.31)]),
    'FPC 2 layers, no. 4': ('PCBWay', 0.156, None, '', [('core', 'Polyimide 25 um, 20 um of glue on both faces', 0.065, 3.5)]),
}
BOARDS = {'main-board': 'JLC12161H-2313', 'sensor-board': 'JLC061211-2116', 'thermal-adapter': 'JLC04161H-7628',
          'display-board': 'JLC04081H-3313', 'battery-board': 'JLC041211-3313', 'ui-board': 'JLC04101H-3313',
          'screen-adapter': 'JLC04161H-3313', 'thermal-flex': 'FPC 2 layers, no. 4', 'camera-flex': 'FPC 2 layers, no. 4'}
PLAIN = {'battery-board', 'ui-board'}                        # these two have no line whose impedance counts
BLACK = {'sensor-board'}                                     # solder mask, against stray light behind the lens. The others: green, the flexes' cover yellow
LOSS = {NP: 0.02, SY: 0.018, '': 0.02}
FOIL, COVERLAY, MASK = 0.018, (0.0275, 3.5), (0.01524, 3.8)  # a flex's copper and cover; the solder mask over a rigid board's copper


def nominal(board):
    """The thickness that is ordered, mm."""
    return BUILDS[BOARDS[board]][1]


def colour(board):
    """Of the solder mask, or of a flex's cover."""
    return 'Yellow' if BUILDS[BOARDS[board]][2] is None else 'Black' if board in BLACK else 'Green'


def layers(board):
    """[(name, kind, mm, material, permittivity, loss)] from F.Cu to B.Cu."""
    _, _, inner, laminate, between = BUILDS[BOARDS[board]]
    outer = FOIL if inner is None else OZ
    out = [('F.Cu', 'copper', outer, '', 0, 0)]
    for i, (kind, what, mm, er) in enumerate(between, 1):
        name = 'FR4 %s(%s)' % (what + ' ' if what else '', laminate) if laminate else what
        out += [('dielectric %d' % i, kind, mm, name, er, LOSS[laminate]), ('In%d.Cu' % i, 'copper', inner, '', 0, 0)]
    return out[:-1] + [('B.Cu', 'copper', outer, '', 0, 0)]


def section(board):
    """The (stackup …) of a .kicad_pcb, as KiCad writes it."""
    flex = BUILDS[BOARDS[board]][2] is None
    t, er = COVERLAY if flex else MASK
    out = ['(stackup']

    def layer(name, kind, *more):
        out.extend(['\t(layer "%s"' % name, '\t\t(type "%s")' % kind] + ['\t\t(%s)' % m for m in more] + ['\t)'])
    # KiCad keeps a permittivity only beside a material
    cover = ['color "%s"' % colour(board)] * (colour(board) != 'Green') + ['thickness %g' % t, 'material "%s"' % ('Polyimide coverlay' if flex else 'Liquid Ink'),
                                         'epsilon_r %g' % er, 'loss_tangent 0.02']
    layer('F.SilkS', 'Top Silk Screen')
    layer('F.Paste', 'Top Solder Paste')
    layer('F.Mask', 'Top Solder Mask', *cover)
    for name, kind, mm, material, k, loss in layers(board):
        layer(name, kind, 'thickness %g' % mm, *([] if kind == 'copper' else ['material "%s"' % material, 'epsilon_r %g' % k, 'loss_tangent %g' % loss]))
    layer('B.Mask', 'Bottom Solder Mask', *cover)
    layer('B.Paste', 'Bottom Solder Paste')
    layer('B.SilkS', 'Bottom Silk Screen')
    out.append('\t(copper_finish "ENIG")')
    out.append('\t(dielectric_constraints %s)' % ('no' if board in PLAIN else 'yes'))
    return ('\n\t\t'.join(out) + '\n\t\t)')


def span(text):
    """Where the (stackup …) of a board file begins and ends."""
    i, depth = text.index('(stackup'), 0
    for j in range(i, len(text)):
        depth += (text[j] == '(') - (text[j] == ')')
        if not depth:
            return i, j + 1
    raise ValueError('the stack-up has no end')


def put(text, board):
    """The text of a board file with this board's build in it, and its thickness."""
    i, j = span(text)
    text = text[:i] + section(board) + text[j:]
    return re.sub(r'(\(general\s*\(thickness )[\d.]+', lambda m: m.group(1) + '%g' % nominal(board), text, count=1)


def held(text):
    """What a board file says: [(name, mm, permittivity)] of its copper, its insulation and its mask, and its thickness."""
    i, j = span(text)
    got = []
    for name, body in re.findall(r'\(layer "([^"]+)"(.*?)(?=\(layer "|\(copper_finish|\Z)', text[i:j], re.S):
        mm, er = re.search(r'\(thickness ([\d.]+)', body), re.search(r'\(epsilon_r ([\d.]+)', body)
        if mm:
            got.append((name, float(mm.group(1)), float(er.group(1)) if er else 0))
    return got, float(re.search(r'\(general\s*\(thickness ([\d.]+)', text).group(1))


def copper(board):
    inner = BUILDS[BOARDS[board]][2]
    return '0.5 oz' if inner is None else '1 oz outside, %s inside' % ('1 oz' if inner == ONE else '0.5 oz')


def note(board):
    """The line about the layers on a board's front page. wrong() looks for the build's name there."""
    name = BOARDS[board]
    fab, mm, inner, _, _ = BUILDS[name]
    return "Layers: %s's %s, %s." % (fab, name, '%g mm' % mm if inner is None else copper(board))


def ordered(board, text):
    """What does not fit this board in the list of what to order, order/supplies.json."""
    fab, mm, _, _, between = BUILDS[BOARDS[board]]
    rows = [r for g in json.loads((HW.parent / 'order' / 'supplies.json').read_text(encoding='utf-8'))['groups'] for r in g['items']]
    row = next((r for r in rows if r.get('url', '').endswith('/hw/%s/README.md' % board)), None)
    if row is None:
        return ['order/supplies.json does not have it']
    points = [(float(x), float(y)) for kind, body in re.findall(r'\n\t\(gr_(line|arc|rect|poly)(.*?)\n\t\)', text, re.S) if '(layer "Edge.Cuts")' in body
              for x, y in re.findall(r'\((?:start|mid|end|xy) ([-\d.]+) ([-\d.]+)\)', body)]
    size = ' x '.join('%.1f' % (max(c) - min(c)) for c in zip(*points))
    want = [size, '%.3g mm' % mm if mm < 0.5 else 'x %.1f mm' % mm, '%d layers' % (len(between) + 1), BOARDS[board].split(', ')[-1]]
    return ['order/supplies.json does not say "%s"' % w for w in want if w not in row['part']] + ['order/supplies.json does not send it to %s' % fab] * (row['where'] != fab)


def wrong(board):
    """What does not fit this board's build in its files, in words; empty when all does."""
    out, folder = [], HW / board
    text = (folder / (board + '.kicad_pcb')).read_text(encoding='utf-8')
    got, thick = held(text)
    want, _ = held(put('(general (thickness 0)) (stackup )', board))
    if [(n, round(t, 5), e) for n, t, e in got] != [(n, round(t, 5), e) for n, t, e in want]:
        out.append('its file holds other layers')
    if abs(thick - nominal(board)) > 1e-6:
        out.append('its file says %g mm, not %g' % (thick, nominal(board)))
    spec = tomllib.loads((folder / 'fab-rules.toml').read_text(encoding='utf-8')).get('spec', {})
    name = BOARDS[board]
    if name not in spec.get('fab_stackup', ''):
        out.append('fab-rules.toml does not name %s' % name)
    if board not in PLAIN and 'ohm' not in spec.get('impedance', ''):
        out.append('fab-rules.toml asks for no impedance')
    drawn = {c or 'Green' for c in re.findall(r'\(layer "[FB]\.Mask"\s*\(type "[^"]*"\)\s*(?:\(color "(\w+)"\))?', text)}
    if drawn != {colour(board)} or not spec.get('solder_mask', '').startswith(colour(board)):
        out.append('its file or its order has a solder mask that is not %s' % colour(board).lower())
    note = folder / 'frontpages.json'
    if note.exists() and name not in note.read_text(encoding='utf-8'):
        out.append('its front page does not name %s' % name)
    return out + ordered(board, text)


def state():
    """('ok' or 'wrong', why) for hw/toolcheck.py."""
    bad = ['%s: %s' % (b, ', '.join(w)) for b in BOARDS if (w := wrong(b))]
    return ('wrong', '; '.join(bad)) if bad else ('ok', 'all %d boards hold the layers that a fab lists' % len(BOARDS))


def main():
    if sys.argv[1:] == ['--check']:
        word, why = state()
        print('Stack-ups: %s, %s' % (word, why))
        return word != 'ok'
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    for board, name in BOARDS.items():
        fab, mm, _, _, between = BUILDS[name]
        print('%-16s %s, %s: %g mm, copper %s; between the copper %s mm' % (
            board, fab, name, mm, copper(board), ' / '.join('%g' % b[2] for b in between)))
        for w in wrong(board):
            print('%-16s   ! %s' % ('', w))
    return any(wrong(b) for b in BOARDS)


if __name__ == '__main__':
    sys.exit(main())

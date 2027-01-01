#!/usr/bin/env python3
"""gen_sch: draw the thermal flex's sheet, put it on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/thermal-flex/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/thermal-flex

The schematic is this script's output: change the script (or pins.py for a pin), not the sheets.
"""
import io
import json
import os

import shared
import pins as X

G = shared.gen_sch('thermal-flex')
Page, TOP, m = G.Page, G.TOP, G.m
FP_C = G.FP_C
SHAPE = {'USB_D_P': 'bidirectional', 'USB_D_N': 'bidirectional', 'USB_VBUS': 'input', 'UART_SIN': 'input',
         'UART_SOUT': 'output', 'RESET': 'input', 'EXT_SYNC': 'bidirectional'}
CAPS = {'C1': ('10u', 'GRM155C80J106ME11D'), 'C2': ('10u', 'GRM155C80J106ME11D'), 'C3': ('100n', 'GRM155R71C104KA88D')}
RES = {'R1': ('10k', 'ERJ-2RKF1002X'), 'R2': ('12k', 'ERJ-2RKF1202X'), 'R3': ('10k', 'ERJ-2RKF1002X'), 'R4': ('12k', 'ERJ-2RKF1202X')}


def pwr_label(self, name, at):
    self.sh.glabel(name, G.pt(at), 'up', 'input')


Page.pwr_label = pwr_label


def flex_sheet(page):
    g = Page('Flex', 'flex.kicad_sch', page, (
        'The thermal core\'s connector, three capacitors and the', '39 contacts that go into board A.'))
    J1 = dict(lib_id='fn_connectors:Boson_Core_80pin', value='Boson+ / Boson',
              footprint='fn_connectors:Hirose_DF40C-80DS-0.4V_Boson', mpn='DF40C-80DS-0.4V(51)', mfr='Hirose')
    g.add('J1', unit=1, fields={'Description': 'Mate of the Boson and Boson+ main connector, 80 pins, 0.4 mm pitch, 1.5 mm stack'},
          **J1)
    g.add('J1', unit=2, fields={'Description': 'Mate of the Boson and Boson+ main connector, 80 pins, 0.4 mm pitch, 1.5 mm stack'},
          **J1)
    g.add('J2', 'fn_connectors:Flex_Tail_FH26-39', 'to board A, FH26-39', 'fn_connectors:Flex_Tail_FH26-39_P0.3mm',
          in_bom=False)
    for ref, (value, mpn) in CAPS.items():
        g.add(ref, 'Device:C', value, FP_C, mpn, G.MURATA)
    for ref, (value, mpn) in RES.items():
        g.add(ref, 'Device:R', value, G.FP_R, mpn, G.PANA)

    # ---- the core's connector
    g.block(8, TOP, 100, 74, 'THERMAL CORE CONNECTOR',
            'J1, 1.5 mm stack, on the face toward the core. Pin numbers and names are FLIR\'s. Every signal is 1.8 V: 1.98 V maximum')
    j = g.put('J1', 56, 46, unit=1)
    for sig, n in X.CORE.items():
        p = g.pin(j, str(n))
        right = sig.startswith('CMOS_')
        at = (p[0] + 4, p[1]) if right else (p[0] - 4, p[1])
        g.w(p, at)
        g.gl(X.net(sig), at, 'right' if right else 'left', 'output' if right else SHAPE[sig])
    p = g.pin(j, '58')
    g.w(p, (p[0] - 4, p[1]))
    g.lab('CORE_GPIO2', (p[0] - 4, p[1]), 'left')
    v = g.pin(j, '2')
    rail = v[1] - 3
    g.w(v, (v[0], rail), (22, rail))
    g.gl(X.SUPPLY, (22, rail), 'left', 'input')
    g.flag((25, rail))
    for ref, x in (('C1', 30), ('C2', 34), ('C3', 38)):
        g.shunt(ref, x, rail)
    gnd = g.pin(j, '1')
    g.w(gnd, (gnd[0], gnd[1] + 1), (gnd[0] + 5, gnd[1] + 1))
    g.flag((gnd[0] + 5, gnd[1] + 1))
    g.gnd((gnd[0], gnd[1] + 1))
    g.put('J1', 84, 46, unit=2, fields='below', value=False)
    g.note('C1 to C3 sit on the stiffened part, beside pins 2\nto 8. Board A has the regulator (3.14 V to 3.46 V,\n60 mV of ripple).', 10, 41)
    g.note('Unit 2: pins the goggle does not use.\nFLIR: leave unused signals open.', 72, 62)
    # FLIR asks for 4.7 k to 10 k up to 1.8 V on UART_SIN and pin 58. The flex has only 3.3 V: two dividers
    for a, b, name, x, use in (('R1', 'R2', 'CORE_GPIO2', 16, 'lab'), ('R3', 'R4', 'CORE_UART_SIN', 29, 'gl')):
        g.w((x, 53), (x, 53.5))
        g.pwr_label(X.SUPPLY, (x, 53))
        mid = g.vert(a, x, 53.5)
        g.w(mid, (x, mid[1] + 1))
        g.gnd(g.vert(b, x, mid[1] + 1))
        g.w((x, mid[1] + 0.5), (x + 2, mid[1] + 0.5))
        (g.lab if use == 'lab' else g.gl)(name, (x + 2, mid[1] + 0.5))
    g.note('FLIR asks for a pull-up of 4.7 k to 10 k to 1.8 V on both.\nEach divider is 1.85 V behind 5.5 k (1.89 V at 3.46 V in),\nand is only live when the core is.', 10, 64)

    # ---- the tail
    g.block(104, TOP, 146, 74, 'TAIL TO BOARD A',
            'J2: copper at the end of the flex, for Hirose FH26W-39S-0.3SHW(60) on board A')
    t = g.put('J2', 130, 46, ref_at=(m(128), m(24.5)), val_at=(m(128), m(25.5)))
    for n, sig in X.TAIL.items():
        p = g.pin(t, str(n))
        at = (p[0] - 2, p[1])
        g.w(p, at)
        if sig == 'GND':
            g.gl('GND', at, 'left', 'passive')
        elif sig == X.SUPPLY:
            g.gl(X.SUPPLY, at, 'left', 'output')
        else:
            shape = 'input' if sig.startswith('CMOS_') else {'input': 'output', 'output': 'input'}.get(SHAPE[sig], 'bidirectional')
            g.gl(X.net(sig), at, 'left', shape)
    g.note('Contact 1 is at the\nwearer\'s right. The order\nfollows the core\'s own\nconnector, so nothing\ncrosses.', 133, 60)

    # ---- how it is made and fitted
    g.callout('CRITICAL: CHECK J1 AGAINST A CORE BEFORE PLUGGING ONE IN\n'
              'J1\'s pads carry FLIR\'s pin numbers, placed from the rear view in the Boson datasheet (figure 5), not from a '
              'part in hand. With no core fitted, power the flex from board A and measure at J1: pads 2, 4, 6, 8 at 3.3 V, pads '
              '1, 3, 5, 7 at 0 V. On the core, pins 1, 3, 5, 7 are the ones with continuity to its frame. A used Boson 320 goes '
              'on first, the Boson+ only after it has run.', 8, 77, 67, 'critical')
    g.callout('LAYOUT: BUILD\n'
              '2 copper layers, 18 um, on 25 um polyimide with 20 um of glue on each face, coverlay 12.5 + 15 um on both, ENIG: '
              '0.156 mm. L1: signals 0.10 mm wide, 53 ohm, the USB pair 0.12 mm. L2: ground, ends 3.0 mm before the tip. '
              'FR4 stiffener 0.3 mm behind all parts, polyimide '
              'stiffener behind the contacts for 0.20 mm +-0.03 in all. Three bends of 1.2 mm radius (layer Bends).', 77, 77, 69, 'layout')
    g.callout('ASSEMBLY\n'
              'Form the three bends over a 1.2 mm radius before fitting, so that the flex does not pull on the connectors. Press '
              'J1 onto the core, fit the core, bring the tail down through the window in the housing\'s floor, then fit board A, '
              'open the actuator, push the tail in square and to the stop, and close it.', 8, 86, 66, 'info')
    return g


COMMENT = 'Rev 0.1 draft: drawn, placed and routed by script, not ordered.'
OVERVIEW = [
    'Board C of the fusion goggle in its goggle form: a flex that carries the mate of a Teledyne FLIR Boson+ or Boson (80 pin '
    'Hirose DF40) and plugs into board A with a 39 way, 0.3 mm tail. There are no chips on it: board A has the supply, and '
    'the FPGA bank it reaches is fixed at 1.8 V.',
    '- Video: 16 bit parallel CMOS, pixel clock with a ground on each side, syncs.',
    '- Control: UART, reset, EXT_SYNC, USB 2.0 for FLIR\'s own software.',
    '- Supply: five contacts and four core pins for 3.3 V, up to 1.03 A while the core\'s shutter moves.',
    '- The bench adapter (hw/thermal-adapter) does the same job on the development kit, with buffers on every signal.',
    '- Requirements, decisions and open questions: docs/thermal.md, docs/boards.md, hw/thermal-flex/README.md.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). 2 layer flex, see the BUILD note on the Flex sheet.',
    G.stackups.note('thermal-flex'),
    'Send the stiffener and bend drawing with the Gerbers (layers Stiffener.Back and Bends).',
    'Outline at the tail: 12.0 mm +-0.05 and 0.20 mm +-0.03 thick, as Hirose\'s drawing EDC3-323714-05 asks.',
    'J1 needs a stencil (0.4 mm pitch). Order it assembled: a hand-soldered DF40 on a flex is a gamble.',
    'Do not order without Aaron\'s go-ahead.',
]
REVISIONS = [['0.1', 'First draft: schematic and layout generated by hw/thermal-flex/gen, DRC clean.', '2026-12-22',
              '${FAB}; draft, not ordered']]


def front_pages():
    content = {
        '//': 'Written by hw/thermal-flex/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/thermal-flex/gen/gen_sch.py',
        'comment': COMMENT,
        'status': 'DRAFT',
        'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW, 'architecture': 'architecture/thermal-flex_architecture.py',
        'sheets': {'Flex': 'core connector, supply capacitors, two pull-ups, 39 way tail to board A'},
        'ordering': ORDERING,
        'labels': {'J1': [None, 'Thermal core'],
                   'J2': [None, 'Board A']},
        'positions': 'Path, bends and stiffeners follow the goggle model (Onshape, part FN-205).',
        'revisions': REVISIONS,
        'revisions_note': 'Oldest first. The rows are REVISIONS in hw/thermal-flex/gen/gen_sch.py.',
    }
    with io.open(os.path.join(G.BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    p = flex_sheet(3)
    warnings = list(p.sh.save(quiet=True))
    G.add_root_sheets([p])
    front_pages()
    print('1 sheet written; %d lint warning%s' % (len(warnings), '' if len(warnings) == 1 else 's'))
    for w in warnings:
        print('  lint:', w)


if __name__ == '__main__':
    main()

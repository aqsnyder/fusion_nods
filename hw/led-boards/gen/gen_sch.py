#!/usr/bin/env python3
"""gen_sch: draw the sheet of the infrared light boards, put it on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/led-boards/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/led-boards

The schematic is this script's output: change the script, not the sheets. It uses the helpers of hw/thermal-flex/gen.
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'thermal-flex', 'gen'))
import shared                                                                                             # noqa: E402

G = shared.gen_sch('led-boards')
Page, TOP, m = G.Page, G.TOP, G.m
LED = dict(lib_id='Device:LED_Pad', value='SFH 4715B', footprint='fn_optoelectronics_displays:OSRAM_OSLON-Black_SFH4715B_3.75x3.75mm',
           mpn='Q65115A4813', mfr='ams OSRAM')            # the order code: Q65113A9877, the same LED, is ending
WIRE = 'Connector_Wire:SolderWirePad_1x01_SMD_1x2mm'

# board: (LED, thermistor or None, fitted, [(wire pad, what it says on the board, net, the other end)])
BOARDS = {
    'FLOOD, LEFT': ('D1', 'RT1', True, [('J1', '+', 'FL_A', 'Board F, J2 pin 1'), ('J2', '-', 'FL_K', 'Flood right, pad +'),
                                        ('J3', 'T', 'TL_1', 'Board F, J2 pin 4'), ('J4', 'T', 'TL_2', 'Board F, J2 pin 3')]),
    'FLOOD, RIGHT': ('D2', 'RT2', False, [('J5', '+', 'FR_A', 'Flood left, pad -'), ('J6', '-', 'FR_K', 'Board F, J2 pin 2'),
                                          ('J7', 'T', 'TR_1', 'not used'), ('J8', 'T', 'TR_2', 'not used')]),
    'SPOT': ('D3', None, False, [('J9', '+', 'SP_A', 'Board F, J2 pin 6'), ('J10', '-', 'SP_K', 'Board F, J2 pin 5')]),
}


def light_sheet(page):
    g = Page('Lights', 'lights.kicad_sch', page, ('Two flood boards and the spot board,', 'joined by wires only.'))
    x0 = 8
    for title, (led, rt, fitted, wires) in BOARDS.items():
        g.block(x0, TOP, x0 + 43, 52, title + ' BOARD', 'One infrared LED on an aluminium core board'
                + ('' if rt is None else '. Thermistor fitted' if fitted else '. The same board, thermistor not fitted'))
        g.add(led, fields={'Description': 'Infrared LED, 858 nm, 80 degree beam, 1.55 V at 1 A'}, **LED)
        for ref, mark, net, far in wires:
            g.add(ref, 'Connector_Generic:Conn_01x01', far, WIRE, in_bom=False)
        y = 27
        d = g.put(led, x0 + 21.5, y, 180, ref_at=(m(x0 + 20), m(y + 2.5)), val_at=(m(x0 + 20), m(y + 3.5)))
        pad = g.pin(d, '3')                                     # the middle pad is the anode as well
        side = 1 if pad[1] > y else -1
        g.w(pad, (pad[0], pad[1] + side))
        g.lab(wires[0][2], (pad[0], pad[1] + side))
        for (ref, mark, net, far), pin, left in ((wires[0], '2', True), (wires[1], '1', False)):
            j = g.put(ref, x0 + (8 if left else 35), y, 180 if left else 0,
                      ref_at=(m(x0 + (6 if left else 34)), m(y - 3)), val_at=(m(x0 + (6 if left else 34)), m(y - 2)))
            g.w(g.pin(j, '1'), g.pin(d, pin))
            g.lab(net, (x0 + (12 if left else 25), y))
        if rt:
            y = 39
            # the place that stays empty has pads without solder paste
            fp = 'Resistor_SMD:R_0402_1005Metric' if fitted else 'fn_passives:R_0402_1005Metric_NoPaste'
            g.add(rt, 'Device:Thermistor_NTC', '10k B3380', fp, 'NCU15XH103F60RC', G.MURATA, dnp=not fitted)
            r = g.put(rt, x0 + 21.5, y, 90, ref_at=(m(x0 + 20), m(y - 4)), val_at=(m(x0 + 20), m(y - 3)))
            ends = sorted((g.pin(r, '1'), g.pin(r, '2')))
            for (ref, mark, net, far), end, left in ((wires[2], ends[0], True), (wires[3], ends[1], False)):
                j = g.put(ref, x0 + (8 if left else 35), y, 180 if left else 0,
                          ref_at=(m(x0 + (6 if left else 34)), m(y - 3)), val_at=(m(x0 + (6 if left else 34)), m(y - 2)))
                g.w(g.pin(j, '1'), end)
                g.lab(net, (x0 + (12 if left else 25), y))
        x0 += 47
    g.callout('POLARITY\n'
              'Pad 1 is the cathode. The middle pad, which carries the heat, and pad 2 are the anode. On the board the cathode is on '
              'the right and the two marks on top of the package point to the wires.', 8, 56, 66, 'critical')
    g.callout('WIRING\n'
              'The two flood LEDs are in series: 3.1 V typical, 3.7 V at most at 0.90 A. Seven wires, 28 AWG: six to board F\'s '
              'connector J2 and one from flood left to flood right. Never connect an LED to a live driver: with no LED its '
              'output stands at the battery voltage.', 78, 56, 68, 'critical')
    g.callout('LAYOUT\n'
              'One copper layer, 35 um, on a 1.0 mm aluminium core. The anode\'s copper runs under the middle pad and is as wide as '
              'the board allows. The solder mask ends at the pads. Black mask, so that stray light is not thrown back at the '
              'cameras.', 8, 67, 66, 'layout')
    g.callout('ASSEMBLY\n'
              'Solder the LEDs by reflow, then the wires. Bond the flood boards to the posts behind their windows and the spot '
              'board to the floor of its barrel with thermal epoxy, 0.1 mm or less. The core is bare metal at the edges: keep '
              'wires off it.', 78, 67, 68, 'info')
    return g


COMMENT = 'Rev 0.1 draft: drawn, placed and routed by script, not ordered.'
OVERVIEW = [
    'The three infrared lights of the goggle: two flood boards behind sapphire windows on the chin and one spot board behind '
    'a 10 mm lens. One LED each, on a small aluminium core board that carries its heat into the housing.',
    '- Flood: two SFH 4715B in series, no lens, 80 degree beam. Spot: one, 18.5 degrees with the Carclo 10412 lens.',
    '- 0.90 A each from board F, dimmed by pulses in step with the cameras\' pictures.',
    '- One 10 k thermistor on the left flood board tells the microcontroller when to turn the light down.',
    '- Requirements, decisions and open questions: docs/low-light.md, hw/led-boards/README.md.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). Aluminium core, 1.0 mm, 1 oz, black mask.',
    'Three outlines in one file: order as a panel with tabs. One set needs the flood outline twice and the spot outline once.',
    'Do not order without Aaron\'s go-ahead.',
]
REVISIONS = [['0.1', 'First draft: schematic and layout generated by hw/led-boards/gen, DRC clean.', '2026-12-22',
              '${FAB}; draft, not ordered']]


def front_pages():
    labels = {'D1': ['FLOOD LEFT', 'Infrared LED, with the thermistor beside it'], 'D2': ['FLOOD RIGHT', 'Infrared LED'],
              'D3': ['SPOT', 'Infrared LED, behind the 10 mm lens']}
    content = {
        '//': 'Written by hw/led-boards/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/led-boards/gen/gen_sch.py',
        'comment': COMMENT,
        'status': 'DRAFT',
        'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW, 'architecture': 'architecture/led-boards_architecture.py',
        'sheets': {'Lights': 'two flood boards, one spot board and their wires'},
        'ordering': ORDERING,
        'labels': labels,
        'positions': 'Outlines and LED positions follow the goggle model (Onshape, part FN-209).',
        'revisions': REVISIONS,
        'revisions_note': 'Oldest first. The rows are REVISIONS in hw/led-boards/gen/gen_sch.py.',
    }
    with io.open(os.path.join(G.BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    p = light_sheet(3)
    warnings = list(p.sh.save(quiet=True))
    G.add_root_sheets([p])
    front_pages()
    print('1 sheet written; %d lint warning%s' % (len(warnings), '' if len(warnings) == 1 else 's'))
    for w in warnings:
        print('  lint:', w)


if __name__ == '__main__':
    main()

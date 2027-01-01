#!/usr/bin/env python3
"""gen_sch: draw the screen adapter's two design sheets, put them on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/screen-adapter/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/screen-adapter

The schematic is this script's output: change the script (or design.py for a pin), not the sheets. The Page helper is
board F's (hw/ui-board/gen/gen_sch.py). Positions are in steps of 2.54 mm ("u").
"""
import importlib.util
import io
import json
import os
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import design as X  # noqa: E402

_spec = importlib.util.spec_from_file_location('gen_f', os.path.join(HERE, '..', '..', 'ui-board', 'gen', 'gen_sch.py'))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
G.BOARD, G.PROJECT = BOARD, 'screen-adapter'
G.ROOT_SCH = os.path.join(BOARD, 'screen-adapter.kicad_sch')
G.ROOT_UUID = re.search(r'\(uuid "([^"]+)"\)', open(G.ROOT_SCH, encoding='utf-8').read()).group(1)
G.NS = uuid.UUID('0d7a4c1e-93b5-4a57-8f36-5c2e1b7d9a08')
TOP, TI, MURATA, WE, pt, m = G.TOP, G.TI, G.MURATA, 'Wurth Elektronik', G.pt, G.m
G.R_MPN.update({'2k2': 'ERJ-2RKF2201X', '56k': 'ERJ-2RKF5602X'})
G.C_PART.update({'1u 25V': (G.FP_C6, 'C0603C105K3RACTU', 'KEMET'), '10u': (G.FP_C6, 'GRM188C81C106MA73D')})
HEADER = 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'


def header(g, ref, lib_id, value, what):
    g.add(ref, lib_id, value, HEADER, '61300311121', WE, fields={'Description': '1 x 3 pin header, 2.54 mm: ' + what})


# ================================================================ sheet 1: the two connectors
def connector_sheet(page):
    g = G.Page('Kit and screen cable', 'connectors.kicad_sch', page, (
        'Development kit P3 or P4 to the 30 way pod cable,', 'the slow lines by wire, their pull resistors.'))
    g.add('J1', 'fn_connectors:Samtec_QTE-020-01-x-D-A', 'QTE-020-01-F-D-A', 'fn_connectors:Samtec_QTE-020-01-x-D-A',
          'QTE-020-01-F-D-A', 'Samtec')
    g.add('J2', 'Connector_Generic_MountingPin:Conn_01x30_MountingPin', 'SCREEN CABLE',
          'fn_connectors:IPEX_CABLINE-CA-II_20682-030E-02', '20682-030E-02', 'I-PEX',
          fields={'Description': '30 way 0.4 mm micro-coax receptacle, CABLINE-CA II, 1.1 mm mated height',
                  'Datasheet': 'https://www.i-pex.com/product/cabline-ca-ii'})
    header(g, 'J4', 'Connector_Generic:Conn_01x03', 'EN - RST', 'enable and reset by wire, ground between them')
    header(g, 'J5', 'Connector_Generic:Conn_01x03', 'SDA - SCL', 'I2C by wire, ground between them')
    for r, v in (('R6', '2k2'), ('R7', '2k2'), ('R8', '1k'), ('R9', '1k')):
        g.res(r, v)
    for i in (1, 2):
        g.add('H%d' % i, 'Mechanical:MountingHole', 'M3 slot', 'fn_mechanicals_misc:MountingSlot_M3_3.2x5.2mm', in_bom=False)
    for i in (1, 2, 3):
        g.add('FID%d' % i, 'Mechanical:Fiducial', 'Fiducial', 'Fiducial:Fiducial_1mm_Mask2mm', in_bom=False)

    # ---- the kit's connector
    g.block(8, TOP, 72, 66, 'DEVELOPMENT KIT, P3 OR P4', 'J1 plugs into either: both are wired alike. Pin n of J1 meets pin n of the kit')
    j = g.put('J1', 40, 43)
    shapes = {'+3V3': 'passive', '+5V_KIT': 'output', 'POD_SDA': 'bidirectional', 'POD_SCL': 'output'}
    for n in range(1, 41):
        p = g.pin(j, str(n))
        dx = -1 if n % 2 else 1
        if n in X.KIT_GND:
            g.w(p, (p[0] + 4 * dx, p[1]))
            g.gl('GND', (p[0] + 4 * dx, p[1]), 'left' if dx < 0 else 'right', 'passive')
            continue
        if n in X.KIT_NC:
            g.nc(p)
            continue
        net = X.KIT[n]
        if net == '+3V3':
            g.w(p, (p[0] - 4, p[1]))
            g.flag((p[0] - 2, p[1]))
            g.rail('+3V3', (p[0] - 4, p[1]))
            continue
        g.w(p, (p[0] + 4 * dx, p[1]))
        g.gl(net, (p[0] + 4 * dx, p[1]), 'left' if dx < 0 else 'right', shapes.get(net, 'output'))
    g.gnd(g.pin(j, 'G1'))
    g.note('Efinix sends the halves of a pair as TXDP on 2, 7, 8, 13 ...\nand TXDN two pins on. The cable has them the other way\n'
           'round, in all ten pairs: turn them in the MIPI block.', 10, 58)

    # ---- the pod cable
    g.block(76, TOP, 112, 66, 'SCREEN CABLE', 'The pin list of J4 and J5 on the main board')
    j = g.put('J2', 104, 40, fields='above')
    shape = {'POD_SDA': 'bidirectional'}
    vs = []
    for n in range(1, 31):
        x, y = g.pin(j, str(n))
        net = X.POD[n]
        if net == 'GND':
            g.w((x, y), (x - 5, y))
            g.gl('GND', (x - 5, y), 'left', 'passive')
        elif net == 'VPOD':
            g.w((x, y), (x - 6, y))
            vs.append((x - 6, y))
        else:
            g.w((x, y), (x - 5, y))
            g.gl(net, (x - 5, y), 'left', shape.get(net, 'input'))
    vs.sort(key=lambda p: p[1])
    g.w(vs[0], vs[-1])
    g.w(vs[2], (vs[2][0] - 8, vs[2][1]))
    g.gl('VPOD', (vs[2][0] - 8, vs[2][1]), 'left', 'input')
    g.gnd(g.pin(j, 'MP'))

    # ---- the slow lines
    g.block(116, TOP, 159, 66, 'PULL RESISTORS', '1.8 V. The I2C pulled up as on the main board, the others down until the FPGA speaks')
    g.pwr('+1V8', (128, 26))
    g.w((128, 26), (138, 26))
    for r, x, net, y in (('R6', 138, 'POD_SDA', 31), ('R7', 128, 'POD_SCL', 37)):
        e = g.vert(r, x, 26)
        g.w(e, (x, y))
        g.w((x, y), (148, y))
        g.gl(net, (148, y), 'right', 'bidirectional')
    for r, x, net, y in (('R8', 128, 'POD_EN', 44), ('R9', 138, 'POD_RST_N', 51)):
        g.w((x, y), (148, y))
        g.gl(net, (148, y), 'right', 'input')
        g.shunt(r, x, y)
    g.note('The kit pulls all four lines up with 10 k, and the FPGA adds 18 to 47 k\n'
           'while it configures itself. R8 and R9 hold their lines under 0.4 V\nthen: the screen board needs more than 1.0 V to start.', 118, 60)

    # ---- the slow lines by wire
    g.block(8, 70, 72, 92, 'SLOW LINES BY WIRE', 'As the kit is sold, pins 32, 34, 38 and 40 of P3 and P4 are not joined to the FPGA')
    for ref, y in (('J4', 78), ('J5', 87)):
        h = g.put(ref, 60, y, fields='above')
        for k, net in X.WIRE[ref].items():
            x, y1 = g.pin(h, str(k))
            if net == 'GND':
                g.w((x, y1), (52, y1))
                g.gl('GND', (52, y1), 'left', 'passive')
            else:
                g.w((x, y1), (52, y1))
                g.gl(net, (52, y1), 'left', 'bidirectional' if ref == 'J5' else 'output')
    g.note('1.8 V. For the left eye from the pins of the same\nnumbers on Efinix\'s expansion card, plugged onto\nJ2 of the FMC card. The README has the table,\n'
           'and the four resistors that take the place\nof the wires.', 10, 77)

    # ---- mechanical
    g.block(76, 70, 159, 92, 'MOUNTING AND FIDUCIALS', 'M3 screws into the kit\'s standoffs, 5 mm high, beside P3 and P4')
    for i in (1, 2):
        g.put('H%d' % i, 74 + 14 * i, 82, fields='above')
    for i in (1, 2, 3):
        g.put('FID%d' % i, 112 + 10 * i, 82, fields='above')
    g.callout('SET THE KIT UP BEFORE THIS BOARD IS PLUGGED ON\n'
              'The slow lines need 1.8 V: jumper J10 of the kit on 1-2 and 3-4, as it comes. Plug and unplug only with the kit switched off.',
              8, 96, 38, 'caution')
    g.callout('LANES\nThe kit\'s lanes 0, 1, 2, 3, 4 meet the screen\'s lanes 2, 1, clock, 0, 3, in both ports. The README has '
              'the table with the FPGA\'s balls for P3 and P4.', 49, 96, 36, 'info')
    return g


# ================================================================ sheet 2: supply
def supply_sheet(page):
    g = G.Page('Screen supply', 'supply.kicad_sch', page, (
        '5.3 V for the screen board from a bench supply', 'or the kit, behind an electronic fuse; 1.8 V.'))
    header(g, 'J3', 'Connector_Generic:Conn_01x03', 'BENCH SUPPLY', 'ground, +5.3 V, ground: reads the same from both ends')
    header(g, 'JP1', 'Jumper:Jumper_3_Open', 'EXT / KIT', 'with a shunt, 1-2 bench supply, 2-3 the kit\'s 5 V')
    header(g, 'JP2', 'Jumper:Jumper_3_Open', 'ON / OFF', 'with a shunt, 1-2 on, 2-3 off; or a wire from the microcontroller on 2 and 3')
    g.cap('C1', '1u 25V')
    g.add('U1', 'fn_power_management:TPS25200DRV', 'TPS25200', 'Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm', 'TPS25200DRVR', TI)
    g.res('R1', '56k')
    g.res('R2', '100k')
    g.cap('C2', '10u')
    g.res('R3', '10k')
    g.res('R4', '100k')
    g.res('R5', '1k')
    g.add('D1', 'Device:LED', 'green', 'LED_SMD:LED_0603_1608Metric', '150060GS75000', WE)
    g.add('JP3', 'Jumper:SolderJumper_2_Bridged', 'cut: LED off', 'Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm', in_bom=False)
    g.add('U2', 'Regulator_Linear:TLV75518PDBV', 'TLV75518', 'Package_TO_SOT_SMD:SOT-23-5', 'TLV75518PDBVR', TI)
    g.cap('C3', '1u')
    g.cap('C4', '1u')

    # ---- source
    g.block(8, TOP, 50, 48, 'WHERE THE 5.3 V COMES FROM', 'A bench supply at 5.3 V, limited to 0.2 A for the first power-up without a screen')
    h = g.put('J3', 16, 30, mirror='y', fields='above')
    a, b, c = (g.pin(h, k) for k in '123')
    g.w(a, (a[0] + 2, a[1]))
    g.gl('GND', (a[0] + 2, a[1]), 'right', 'passive')
    g.w(c, (c[0] + 2, c[1]), (c[0] + 2, c[1] + 1))
    g.gnd((c[0] + 2, c[1] + 1))
    jp = g.put('JP1', 34, 30, fields='above')
    a1, a2, a3 = (g.pin(jp, k) for k in '123')
    g.w(b, (b[0] + 5, b[1]), (b[0] + 5, a1[1]), a1)
    g.lab('VEXT', (b[0] + 6, a1[1]))
    g.flag((b[0] + 5, a1[1]))
    g.w(a3, (a3[0] + 2, a3[1]))
    g.gl('+5V_KIT', (a3[0] + 2, a3[1]), 'right', 'input')
    g.w(a2, (a2[0], 40), (46, 40))
    g.gl('VIN', (46, 40), 'right', 'output')
    g.note('The kit\'s own supply is set to 5.1 V: about 5.0 V then reach the screen board,\n'
           'which wants 5.15 V and works from 4.75 V.', 10, 44)

    # ---- eFuse
    g.block(54, TOP, 112, 48, 'ELECTRONIC FUSE', 'U1 clamps at 5.4 V, opens above 7.6 V, limits at 1.7 A, stands 20 V at its input')
    u = g.put('U1', 84, 32)
    vin, en, ilim = g.pin(u, 'IN'), g.pin(u, 'EN'), g.pin(u, 'ILIM')
    out, flt = g.pin(u, 'OUT'), g.pin(u, '3')
    g.gl('VIN', (60, vin[1]), 'left', 'input')
    g.w((60, vin[1]), vin)
    g.flag((62, vin[1]))
    g.shunt('C1', 65, vin[1])
    g.gl('SCREEN_ON', (76, en[1]), 'left', 'input')
    g.w((76, en[1]), en)
    g.w(ilim, (79, ilim[1]), (79, ilim[1] + 2.5))
    g.gnd(g.vert('R1', 79, ilim[1] + 2.5))
    g.gnd(g.pin(u, '5'))
    g.w(out, (105, out[1]))
    g.gl('VPOD', (105, out[1]), 'right', 'output')
    fl = g.shunt('R2', 91, out[1], gnd=False)
    g.w(flt, (89, flt[1]), (89, fl[1]), (95, fl[1]))
    g.testpoint('FAULT', (95, fl[1]))
    g.shunt('C2', 99, out[1])
    g.testpoint('VPOD', (103, out[1]))
    g.note('FAULT low: U1 has limited for 8 ms, has opened or is too hot.\nR1 = 56 k: 1.6 to 1.9 A. Board D takes 1.5 A for 2 ms\nwhile its store fills, and 0.6 A at most afterwards.', 56, 42)

    # ---- on and off
    g.block(116, TOP, 159, 48, 'ON AND OFF', 'The screen has its supply only while the kit is on')
    jp = g.put('JP2', 134, 28, fields='above')
    a1, a2, a3 = (g.pin(jp, k) for k in '123')
    e = g.horiz('R3', a1[0] - 4, a1[1], fields='above')
    g.w(e, a1)
    g.w((a1[0] - 4, a1[1]), (a1[0] - 7, a1[1]))
    g.rail('+3V3', (a1[0] - 7, a1[1]))
    g.w(a3, (a3[0] + 2, a3[1]), (a3[0] + 2, a3[1] + 1))
    g.gnd((a3[0] + 2, a3[1] + 1))
    g.w(a2, (a2[0], 34), (146, 34))
    g.gl('SCREEN_ON', (146, 34), 'right', 'output')
    g.shunt('R4', 141, 34)
    g.note('On the bench with the microcontroller: no shunt, its pin PC10 (left) or\nPC11 (right) on 2 and its ground on 3.', 118, 44)

    # ---- 1.8 V
    g.block(8, 52, 72, 78, '1.8 V', 'For the two pull-ups of the screen\'s I2C')
    u = g.put('U2', 34, 65)
    vin, en, out = g.pin(u, 'IN'), g.pin(u, 'EN'), g.pin(u, 'OUT')
    g.w((18, vin[1]), vin)
    g.rail('+3V3', (18, vin[1]))
    g.shunt('C3', 24, vin[1])
    g.w(en, (29, en[1]), (29, vin[1]))
    g.gnd(g.pin(u, 'GND'))
    g.w(out, (56, out[1]))
    g.rail('+1V8', (56, out[1]))
    g.shunt('C4', 44, out[1])
    g.testpoint('1V8', (51, out[1]))

    # ---- lamp and ground
    g.block(76, 52, 112, 78, 'LAMP AND GROUND', 'D1 lights while the screen board has its supply')
    g.gl('VPOD', (82, 58), 'left', 'input')
    g.w((82, 58), (86, 58))
    e = g.vert('R5', 86, 58)
    d = g.put('D1', 86, e[1] + 1.5, 90, fields='right')
    assert g.pin(d, 'A') == e, (g.pin(d, 'A'), e)
    k = g.pin(d, 'K')
    j = g.put('JP3', 86, k[1] + 2, 270, fields='right')
    g.gnd(g.pin(j, '2'))
    for i in (0, 1):
        g.testpoint('GND', (100 + 5 * i, 62))
    g.w((100, 62), (105, 62), (105, 63))
    g.gnd((105, 63))
    g.flag((103, 62))
    g.callout('FIRST POWER-UP, WITHOUT THE SCREEN\n'
              'Screen board on the cable, no screen in it. Bench supply 5.3 V at 0.2 A, JP1 on EXT, JP2 on OFF, kit switched on: VPOD '
              'reads 0 V. JP2 on ON: VPOD reads 5.2 to 5.4 V, D1 lights, and the screen board draws a few mA. POD_EN high from the FPGA: its '
              'three supplies come up in their order. Only then fit a screen and allow 1 A.', 8, 82, 64, 'bringup')
    g.callout('NEVER ABOVE 5.5 V\nThe screen board stands 5.5 V. U1 lets a wrong 12 V supply through for a moment only, clamped at 5.4 V.',
              76, 82, 50, 'critical')
    return g


OVERVIEW = [
    'The bench\'s link between the Efinix development kit and a screen board (board D). It plugs onto the kit\'s connector P3 or P4 and '
    'takes the same 30 way micro-coax cable that leads to the screen in the goggle.',
    '- Two MIPI DSI ports of four lanes, straight through, 100 ohm: one adapter per eye.',
    '- Enable, reset and I2C of the screen board at 1.8 V, held off while the FPGA configures itself.',
    '- 5.3 V for the screen board from a bench supply, or the kit\'s 5 V, behind an electronic fuse that stands a wrong supply.',
    '- It is never part of a goggle. Notes: hw/screen-adapter/README.md and docs/bench.md. Q-35, D-95.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). 4 layers, 1.6 mm, ENIG.',
    G.stackups.note('screen-adapter'),
    'Controlled impedance: 100 ohm differential, ten pairs (DSI_*) on both outer layers, over the ground planes below them.',
    'Smallest passive 0402, finest pitch 0.4 mm (J2). J1 is on the bottom.',
    'Not fitted by the fab: J3, J4, J5, JP1, JP2 (headers, by hand). JP3 is a copper bridge.',
    'Do not order without Aaron\'s go-ahead.',
]


def front_pages():
    content = {
        '//': 'Written by hw/screen-adapter/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/screen-adapter/gen/gen_sch.py',
        'comment': 'Rev 0.1 draft: drawn, placed and routed by script, not ordered.',
        'status': 'DRAFT', 'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW, 'architecture': 'architecture/screen-adapter_architecture.py',
        'sheets': {'Kit and screen cable': 'Samtec QTE to the kit, I-PEX to the pod cable, the slow lines by wire',
                   'Screen supply': 'source select, electronic fuse, on and off, 1.8 V'},
        'ordering': ORDERING,
        'labels': {'J1': [None, 'Kit, P3 or P4'],
                   'J2': ['SCREEN', 'Cable to the screen'],
                   'J3': ['BENCH SUPPLY', 'Bench supply, 5.3 V'],
                   'J4': ['EN, RST', 'Wires, 1.8 V'],
                   'J5': ['I2C', 'Wires, 1.8 V']},
        'positions': 'H1 and H2 are M3 slots for the kit\'s standoffs, 29.65 mm apart by the pitch of the connector beside them in the maker\'s '
                     'photographs. The board reaches out over the kit\'s edge.',
        'revisions': [['0.1', 'First draft: schematic and layout generated by hw/screen-adapter/gen.', '2026-12-24', '${FAB}; draft, not ordered']],
        'revisions_note': 'Oldest first. The rows are in hw/screen-adapter/gen/gen_sch.py.',
    }
    with io.open(os.path.join(BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    pages, warnings = [], []
    for i, build in enumerate((connector_sheet, supply_sheet)):
        p = build(i + 3)
        warnings += ['%s: %s' % (p.filename, w) for w in p.sh.save(quiet=True)]
        pages.append(p)
    G.add_root_sheets(pages)
    front_pages()
    print('%d sheets written; %d lint warnings' % (len(pages), len(warnings)))
    for w in warnings:
        print('  lint:', w)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""gen_sch: draw board D's three design sheets, put them on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/display-board/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/display-board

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
G.BOARD, G.PROJECT = BOARD, 'display-board'
G.ROOT_SCH = os.path.join(BOARD, 'display-board.kicad_sch')
G.ROOT_UUID = re.search(r'\(uuid "([^"]+)"\)', open(G.ROOT_SCH, encoding='utf-8').read()).group(1)
G.NS = uuid.UUID('6a1be1c4-52a7-4f64-9f0e-7f3d3c1f0d04')
TOP, TI, MURATA, PANA, pt, m = G.TOP, G.TI, G.MURATA, G.PANA, G.pt, G.m
FP_C, FP_C6, FP_C8 = G.FP_C, G.FP_C6, G.FP_C8
G.R_MPN.update({'33R': 'ERJ-2RKF33R0X', '100R': 'ERJ-2RKF1000X', '2k2': 'ERJ-2RKF2201X', '4k7': 'ERJ-2RKF4701X',
                '47k': 'ERJ-2RKF4702X', '121k': 'ERJ-2RKF1213X', '200k': 'ERJ-2RKF2003X', '73k2': 'ERJ-2RKF7322X',
                '324k': 'ERJ-2RKF3243X', '68k1 0.1%': 'ERA-2AEB6812X', '10k7 0.1%': 'ERA-2AEB1072X'})
G.C_PART.update({
    '2u2': (FP_C, 'GRM155R61A225KE95D'), '4u7': (FP_C, 'GRM155R60J475ME47D'),
    '10u': (FP_C6, 'GRM188R61A106KE69D'), '10u 16V': (FP_C6, 'GRM188R61C106KAALD'), '22u': (FP_C8, 'GRM21BR61A226ME44L')})


def ds(name):
    return {'Datasheet': 'https://www.ti.com/lit/ds/symlink/%s.pdf' % name}


# ================================================================ sheet 1: cable and sequencing
def control_sheet(page):
    g = G.Page('Cable and sequencing', 'control.kicad_sch', page, (
        'Pod cable from board A, power-up sequencer,', 'reset gate, I2C isolation.'))
    g.add('J1', 'Connector_Generic_MountingPin:Conn_01x30_MountingPin', 'TO BOARD A',
          'fn_connectors:IPEX_CABLINE-CA-II_20682-030E-02', '20682-030E-02', 'I-PEX',
          fields={'Description': '30 way 0.4 mm micro-coax receptacle, CABLINE-CA II, 1.1 mm mated height',
                  'Datasheet': 'https://www.i-pex.com/product/cabline-ca-ii'})
    g.block(8, TOP, 52, 62, 'POD CABLE TO BOARD A', 'Pin n here is pin 31 - n on board A. Every coax shield and the shell are ground')
    j = g.put('J1', 14, 38, mirror='y', fields='above')
    shape = {'POD_TE': 'input', 'POD_SDA': 'bidirectional', 'POD_SCL': 'bidirectional'}
    vs = []
    for n in range(1, 31):
        x, y = g.pin(j, str(n))
        net = X.CABLE[n]
        if net == 'GND':
            g.w((x, y), (x + 3, y))
            g.sh.power('GND', pt((x + 3, y)), 'right')
        elif net == '+5V':
            g.w((x, y), (x + 14, y))
            vs.append((x + 14, y))
        else:
            g.w((x, y), (x + 5, y))
            g.gl('DSI_' + net if net in X.LANES else net, (x + 5, y), 'right', shape.get(net, 'output'))
    vs.sort(key=lambda p: p[1])
    g.w(vs[0], vs[-1])
    vx, vy = vs[-1]
    g.w((vx, vy), (48, vy))
    g.rail('+5V', (48, vy))
    g.flag((vx + 3, vy))
    g.testpoint('5V', (vx + 6, vy))
    g.cap('C1', '22u')
    g.shunt('C1', 45, vy)
    g.gnd(g.pin(j, 'MP'))

    # ---- sequencer
    g.block(56, TOP, 108, 62, 'POWER-UP SEQUENCER',
            'U1 releases 1, 2, 3 at 30 ms steps when POD_EN rises and takes them back 3, 2, 1')
    g.add('U1', 'Power_Supervisor:LM3880', 'LM3880-1AB', 'Package_TO_SOT_SMD:SOT-23-6', 'LM3880MF-1AB/NOPB', TI, fields=ds('lm3880'))
    g.res('R1', '47k')
    g.cap('C2', '100n')
    for r in ('R2', 'R3', 'R4'):
        g.res(r, '100k')
    u = g.put('U1', 76, 38, fields='bl')
    v, en = g.pin(u, 'VCC'), g.pin(u, 'EN')
    f1, f2, f3 = g.pin(u, '6'), g.pin(u, '5'), g.pin(u, '4')
    R5 = 24
    g.w((64, R5), (92, R5))
    g.rail('+5V', (64, R5))
    g.w(v, (v[0], R5))
    g.shunt('C2', 68, R5)
    g.gnd(g.pin(u, 'GND'))
    g.w((62, en[1]), en)
    g.gl('POD_EN', (62, en[1]), 'left', 'input')
    g.shunt('R1', 66, en[1])
    for r, x, f, net in (('R2', 84, f1, 'EN_VDDI'), ('R3', 88, f2, 'EN_AVDD'), ('R4', 92, f3, 'EN_AVEE')):
        e = g.vert(r, x, R5)
        g.w(e, (x, f[1]))
        g.w(f, (97, f[1]))
        g.gl(net, (97, f[1]), 'right', 'output')
    g.note('R1 beats the 7 uA pull-up inside U1: an open cable leaves the screen off (0.33 V at EN, threshold 1.0 V).\n'
           'Order: 1.8 V, then +5.9 V, then -4.5 V, then reset is released. Off: reset first, then the reverse order.\n'
           'Board A must keep 5 V up for 0.5 s after it takes POD_EN low.', 58, 54)

    # ---- reset
    g.block(112, TOP, 159, 62, 'RESET GATE', 'Reset leaves low only when POD_EN is high, all rails are up and board A releases it')
    g.add('U6', '74xGxx:74LVC1G17', '74LVC1G17', 'Package_TO_SOT_SMD:SOT-353_SC-70-5', 'SN74LVC1G17DCKR', TI, fields=ds('sn74lvc1g17'))
    g.add('U5', '74xGxx:74LVC1G11', '74LVC1G11', 'Package_TO_SOT_SMD:SOT-363_SC-70-6', 'SN74LVC1G11DCKR', TI, fields=ds('sn74lvc1g11'))
    g.res('R5', '100k')
    g.res('R6', '100k')
    g.res('R7', '100k')
    g.cap('C3', '1u')
    g.cap('C4', '100n')
    g.cap('C5', '100n')
    s = g.put('U6', 134, 26, fields='br')
    a, y, vc = g.pin(s, '2'), g.pin(s, '4'), g.pin(s, '5')
    g.gl('EN_AVEE', (119, a[1]), 'left', 'input')
    g.w((119, a[1]), (120, a[1]))
    e = g.horiz('R5', 120, a[1], fields='above')
    g.w(e, a)
    g.shunt('C3', 126, a[1])
    g.pwr('+1V8', vc)
    g.gnd(g.pin(s, '3'))
    g.w(y, (145, y[1]))
    g.lab('RAILS_UP', (140, y[1]))
    h = g.put('U5', 138, 43, fields='br')
    i1, i3, i6, o, vc = g.pin(h, '1'), g.pin(h, '3'), g.pin(h, '6'), g.pin(h, '4'), g.pin(h, '5')
    g.w((145, y[1]), (145, 33), (128, 33), (128, i6[1]), i6)
    g.gl('POD_EN', (124, i1[1]), 'left', 'input')
    g.w((124, i1[1]), i1)
    g.gl('POD_RESET', (124, i3[1]), 'left', 'input')
    g.w((124, i3[1]), i3)
    g.shunt('R6', 128, i3[1])
    g.pwr('+1V8', vc)
    g.gnd(g.pin(h, '2'))
    g.w(o, (152, o[1]))
    g.gl('SCR_RESET', (152, o[1]), 'right', 'output')
    g.shunt('R7', 148, o[1])
    for c, x in (('C4', 150), ('C5', 154)):
        g.shunt(c, x, 23)
        g.pwr('+1V8', (x, 23))
    g.note('R5 and C3 wait about 25 ms after the -4.5 V supply starts.\nU5 and U6 accept their inputs while they have no supply.', 114, 57)

    # ---- I2C
    g.block(8, 66, 84, 96, 'I2C ISOLATION', 'Q1, Q2 pass the bus only while the screen has its 1.8 V, so board A may keep its pull-ups on')
    for q, r, x, net in (('Q1', 'R8', 20, 'SCL'), ('Q2', 'R9', 56, 'SDA')):
        g.add(q, 'Transistor_FET:DMG1012T', 'DMG1012T', 'Package_TO_SOT_SMD:SOT-523', 'DMG1012T-7', 'Diodes Incorporated')
        g.res(r, '4k7')
        t = g.put(q, x, 84, 90, mirror='x', fields='below')
        d, s_, gt = g.pin(t, 'D'), g.pin(t, 'S'), g.pin(t, 'G')
        lft, rgt = (d, s_) if d[0] < s_[0] else (s_, d)
        assert lft == d, (q, d, s_)
        g.w((x - 5, d[1]), d)
        g.gl('POD_' + net, (x - 5, d[1]), 'left', 'bidirectional')
        g.w(s_, (x + 12, s_[1]))
        g.gl('SCR_' + net, (x + 12, s_[1]), 'right', 'bidirectional')
        T = 76
        g.w(gt, (gt[0], T), (x + 7, T))
        g.pwr('+1V8', (x + 7, T))
        e = g.vert(r, x + 7, T + (s_[1] - T - 3))
        g.w((x + 7, T), (x + 7, T + (s_[1] - T - 3)))
    # ---- mechanical
    g.block(88, 66, 159, 78, 'MOUNTING AND FIDUCIALS', 'M1.6 screws through the pod cover into the display carrier')
    for i in (1, 2, 3, 4):
        g.add('H%d' % i, 'Mechanical:MountingHole_Pad', 'M1.6', 'fn_mechanicals_misc:MountingHole_1.7mm_M1.6_Pad', in_bom=False)
        h = g.put('H%d' % i, 86 + 8 * i, 73, fields='above')
        g.gnd(g.pin(h, '1'))
    for i in (1, 2, 3):
        g.add('FID%d' % i, 'Mechanical:Fiducial', 'Fiducial', 'Fiducial:Fiducial_0.75mm_Mask1.5mm', in_bom=False)
        g.put('FID%d' % i, 120 + 9 * i, 74, fields='above')
    return g


# ================================================================ sheet 2: supplies
def supply_sheet(page):
    g = G.Page('Supplies', 'supplies.kicad_sch', page, ('1.8 V buck, +5.9 V boost and regulator,', '-4.5 V inverter.'))
    # ---- 1.8 V
    g.block(8, TOP, 76, 47, '1.8 V BUCK', 'VDDI of the screen, 0.2 A at most. 0.6 V x (1 + R10 / R11) = 1.80 V, forced PWM')
    g.add('U2', 'Regulator_Switching:TPS62A01ADRL', 'TPS62A01A', 'Package_TO_SOT_SMD:SOT-563', 'TPS62A01ADRLR', TI, fields=ds('tps62a01a'))
    g.add('L1', 'Device:L', '1u', 'Inductor_SMD:L_Murata_DFE201610P', 'DFE201610E-1R0M=P2', MURATA)
    g.cap('C10', '10u')
    g.cap('C11', '10u')
    g.cap('C12', '10u')
    g.res('R10', '200k')
    g.res('R11', '100k')
    u = g.put('U2', 30, 28, fields='tl')
    vin, en, sw, fb, pg = (g.pin(u, k) for k in ('VIN', 'EN', 'SW', 'FB', 'PG'))
    g.w((18, vin[1]), vin)
    g.rail('+5V', (18, vin[1]))
    g.shunt('C10', 18, vin[1])
    g.w((25, en[1]), en)
    g.w((25, en[1]), (25, 34))
    g.gl('EN_VDDI', (25, 34), 'down', 'input')
    g.gnd(g.pin(u, 'GND'))
    g.nc(pg)
    g.w(sw, (40, sw[1]))
    g.lab('SW_1V8', (33.5, sw[1]))
    e = g.horiz('L1', 40, sw[1], fields='above')
    g.w(e, (66, sw[1]))
    g.rail('+1V8', (66, sw[1]))
    x = 47
    b = g.shunt('R10', x, sw[1], gnd=False)
    g.w(b, (x, b[1] + 0.5))
    g.gnd(g.vert('R11', x, b[1] + 0.5))
    g.w(fb, (37, fb[1]), (37, b[1]), b)
    g.shunt('C11', 53, sw[1])
    g.shunt('C12', 58, sw[1])
    g.flag((62, sw[1]))
    g.testpoint('1V8', (64, sw[1]))

    # ---- 5.9 V
    g.block(80, TOP, 159, 47, '+5.9 V REGULATOR',
            'AVDD of the screen, 0.18 A at most. 0.8 V x (1 + R20 / R21) = 5.89 V, 5.82 to 5.96 V over temperature')
    g.add('U4', 'Regulator_Linear:TLV76701DRVx', 'TLV76701', 'Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm', 'TLV76701DRVR', TI, fields=ds('tlv767'))
    g.cap('C13', '1u')
    g.cap('C14', '10u 16V')
    g.res('R20', '68k1 0.1%')
    g.res('R21', '10k7 0.1%')
    u = g.put('U4', 108, 28, fields='tl')
    vin, en, out, fb = (g.pin(u, k) for k in ('IN', 'EN', 'OUT', 'FB'))
    g.w((92, vin[1]), vin)
    g.gl('VPOS', (92, vin[1]), 'left', 'input')
    g.shunt('C13', 97, vin[1])
    g.w((103, en[1]), en)
    g.w((103, en[1]), (103, 34))
    g.gl('EN_AVDD', (103, 34), 'down', 'input')
    g.gnd(g.pin(u, '3'))
    g.gnd(g.pin(u, '7'))
    g.w(out, (138, out[1]))
    g.gl('AVDD', (138, out[1]), 'right', 'output')
    b = g.shunt('R20', 118, out[1], gnd=False)
    g.w(b, (118, b[1] + 0.5))
    g.gnd(g.vert('R21', 118, b[1] + 0.5))
    g.w(fb, (114, fb[1]), (114, b[1]), b)
    g.shunt('C14', 125, out[1])
    g.testpoint('AVDD', (133, out[1]))
    g.note('The screen accepts a window of only 0.2 V here. The converter alone is 3 % wide,\n'
           'so it makes 6.6 V and U4, 1 % and quiet, takes it down. U4 also discharges AVDD.', 82, 41)

    # ---- boost
    g.block(8, 51, 76, 76, '+6.6 V BOOST', 'U3 feeds U4. 0.795 V x (1 + R22 / R23) = 6.61 V, 1 MHz. Off, it cuts the path from 5 V')
    g.add('U3', 'Regulator_Switching:TLV61046ADB', 'TLV61046A', 'Package_TO_SOT_SMD:SOT-23-6', 'TLV61046ADBVR', TI, fields=ds('tlv61046a'))
    g.add('L2', 'Device:L', '4u7', 'Inductor_SMD:L_1008_2520Metric', 'DFE252012F-4R7M=P2', MURATA,
          fields={'Description': '4.7 uH, 1.5 A rated, 2.1 A saturation, 0.19 ohm max, 2.5 x 2.0 x 1.2 mm'})
    for c, v in (('C20', '10u'), ('C21', '10u 16V'), ('C22', '10u'), ('C23', '1u'), ('C24', '10u 16V'), ('C25', '10u 16V')):
        g.cap(c, v)
    for r, v in (('R22', '73k2'), ('R23', '10k'), ('R24', '324k'), ('R25', '121k'), ('R26', '2k2')):
        g.res(r, v)
    u = g.put('U3', 40, 66, fields='bl')
    vin, en, sw, out, fb = (g.pin(u, k) for k in ('VI', 'EN', 'SW', 'VOUT', 'FB'))
    g.w((14, vin[1]), vin)
    g.rail('+5V', (14, vin[1]))
    g.shunt('C20', 18, vin[1])
    g.w((25, vin[1]), (25, 59))
    e = g.horiz('L2', 30, 59, fields='above')
    g.w((25, 59), (30, 59))
    g.w(e, (sw[0] + 2, 59), (sw[0] + 2, sw[1]), sw)
    g.lab('SW_POS', (35, 59))
    g.flag((41, 59))
    g.w((34, en[1]), en)
    g.gl('EN_AVDD', (34, en[1]), 'left', 'input')
    g.gnd(g.pin(u, 'GND'))
    g.w(out, (70, out[1]))
    g.gl('VPOS', (70, out[1]), 'right', 'output')
    b = g.shunt('R22', 53, out[1], gnd=False)
    g.w(b, (53, b[1] + 0.5))
    g.gnd(g.vert('R23', 53, b[1] + 0.5))
    g.w(fb, (46, fb[1]), (46, b[1]), b)
    g.lab('FB_POS', (47, b[1]))
    g.shunt('C21', 61, out[1])

    # ---- inverter
    g.block(80, 51, 159, 76, '-4.5 V INVERTER AND REGULATOR',
            'AVEE of the screen, 0.18 A at most. -1.22 V x (1 + R24 / R25) = -4.49 V. No inductor: a charge pump and a quiet regulator')
    g.add('U7', 'Regulator_SwitchedCapacitor:LM27761', 'LM27761', 'Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm',
          'LM27761DSGR', TI, fields=ds('lm27761'))
    u = g.put('U7', 104, 62, fields='bl')
    vin, en, cp, cn, out, fb, po = (g.pin(u, k) for k in ('1', '6', '8', '7', '4', '5', '3'))
    g.w((84, vin[1]), vin)
    g.rail('+5V', (84, vin[1]))
    g.shunt('C22', 86, vin[1])
    g.w((96, en[1]), en)
    g.gl('EN_AVEE', (96, en[1]), 'left', 'input')
    e = g.vert('C23', 96, cp[1], fields='left')
    g.w((96, cp[1]), cp)
    g.w(e, (96, cn[1]), cn)
    g.lab('CFLY_P', (96.5, cp[1]))
    g.lab('CFLY_N', (96.5, cn[1]))
    g.gnd(g.pin(u, '2'))
    g.gnd(g.pin(u, '9'))
    g.w(out, (142, out[1]))
    g.gl('AVEE', (142, out[1]), 'right', 'output')
    b = g.shunt('R24', 118, out[1], gnd=False)
    g.w(b, (118, b[1] + 0.5))
    g.gnd(g.vert('R25', 118, b[1] + 0.5))
    g.w(fb, (113, fb[1]), (113, b[1]), b)
    g.lab('FB_NEG', (114, b[1]))
    g.shunt('C24', 110, po[1])
    g.w(po, (110, po[1]))
    g.lab('CPOUT', (108.5, po[1]))
    g.shunt('C25', 125, out[1])
    g.shunt('R26', 132, out[1])
    g.testpoint('AVEE', (138, out[1]))

    g.callout('WHAT IT DRAWS\n'
              'All-white at full brightness the screen takes about 1.9 W from AVDD and AVEE and 0.36 W at 1.8 V: *0.55 A* from the 5 V '
              'of the cable (limit 0.6 A). At night brightness it is a small part of that.', 8, 79, 46, 'info')
    g.callout('AVEE FOLLOWS THE CABLE VOLTAGE AT FULL LOAD\n'
              'U7 can only give what it is fed, less about 0.45 V at 0.18 A. With 4.75 V here an all-white picture gets -4.2 V, still '
              'inside the -4 to -5.5 V the sellers publish. 5.3 V from board A keeps -4.5 V always (Q-66).', 57, 79, 50, 'info')
    g.callout('FIRST POWER-UP\n'
              'Without the screen: raise POD_EN and check 1.80 V, 5.89 V, -4.5 V in that order at 30 ms steps, then '
              'SCR_RESET. Lower POD_EN and check the reverse order. Only then fit the screen.', 110, 79, 49, 'caution')
    return g


# ================================================================ sheet 3: the screen
def screen_sheet(page):
    g = G.Page('Screen', 'screen.kicad_sch', page, ('1.03 inch micro-OLED, 81 way tail,', 'its own regulators\' capacitors.'))
    g.add('J2', 'fn_connectors:Screen_1.03in_81pin', 'SCREEN', 'Connector_FFC-FPC:JAE_FF0881SA1_2Rows-81Pins_P0.40mm_Horizontal', 'FF0881SA1',
          'JAE Electronics')
    g.block(8, TOP, 76, 62, 'SCREEN', 'Contact n of J2 touches finger 82 - n of the tail, whose contacts face the board after the fold')
    j = g.put('J2', 40, 37, ref_at=(m(47), m(22)), val_at=(m(47), m(23)))
    for net, name in (('VDDI', None), ('AVDD', 'AVDD'), ('AVEE', 'AVEE')):
        p = g.pin(j, net)
        g.w((p[0] - 6, p[1]), p)
        if name:
            g.gl(name, (p[0] - 6, p[1]), 'left', 'input')
        else:
            g.w((p[0] - 6, p[1]), (p[0] - 6, p[1] - 1))
            g.pwr('+1V8', (p[0] - 6, p[1] - 1))
    for net in ('ELVDD', 'VCOM', 'VDD', 'MVDD', 'OVDD', 'OTP_VDD2', 'VGMP', 'VGSP', 'VREF1', 'VREF2', 'VREF3', 'IM0', 'GPIO', 'OCP_OUT'):
        p = g.pin(j, net)
        g.w((p[0] - 6, p[1]), p)
        g.lab({'GPIO': 'SCR_GPIO'}.get(net, net), (p[0] - 6, p[1]))
    for pin, net in (('~{RESET}', 'SCR_RESET'), ('SCL', 'SCR_SCL'), ('SDA', 'SCR_SDA')):
        p = g.pin(j, pin)
        g.w((p[0] - 6, p[1]), p)
        g.gl(net, (p[0] - 6, p[1]), 'left', 'input' if net != 'SCR_SDA' else 'bidirectional')
    g.nc(g.pin(j, 'MIPI_TEST'))
    for n in X.LANES:
        p = g.pin(j, n)
        g.w(p, (p[0] + 4, p[1]))
        g.gl('DSI_' + n, (p[0] + 4, p[1]), 'right', 'input')
    ps = [g.pin(j, k) for k in ('VSS', 'AVSS', 'OVSS', 'MVSS', 'OTP_PWR', 'EN_EXT_VDD', 'EN_AOI', 'IF_SEL')]
    yb = ps[0][1] + 1
    for p in ps:
        g.w(p, (p[0], yb))
    g.w((ps[0][0], yb), (ps[-1][0], yb))
    g.gnd((ps[4][0], yb))
    g.note('OTP_PWR, EN_EXT_VDD, EN_AOI and IF_SEL are strapped to ground: internal VDD, D-PHY.', 20, 57.5)

    # ---- capacitors
    g.block(80, TOP, 159, 62, 'CAPACITORS OF THE SCREEN\'S SUPPLIES AND REGULATORS', 'Each beside its contact of J2')
    caps = [('C40', '2u2', '+1V8'), ('C41', '2u2', '+1V8'), ('C42', '1u', 'AVDD'), ('C43', '1u', 'AVDD'), ('C44', '1u', 'AVEE'), ('C45', '1u', 'AVEE'),
            ('C46', '2u2', 'ELVDD'), ('C47', '2u2', 'ELVDD'), ('C48', '2u2', 'VCOM'), ('C49', '4u7', 'VDD'), ('C50', '4u7', 'VDD'),
            ('C51', '1u', 'MVDD'), ('C52', '1u', 'OVDD'), ('C53', '1u', 'OTP_VDD2'), ('C54', '1u', 'VGMP'), ('C55', '1u', 'VGSP'),
            ('C56', '1u', 'VREF1'), ('C57', '1u', 'VREF2'), ('C58', '1u', 'VREF3')]
    g.add('D3', 'Device:D_Schottky', 'RB521CS30L', 'Diode_SMD:D_SOD-882', 'RB521CS30L,315', 'Nexperia')
    g.add('D4', 'Device:D_TVS', 'D8V0L1B2LP', 'Diode_SMD:D_SOD-882', 'D8V0L1B2LP-7B', 'Diodes Incorporated',
          fields={'Description': 'Bidirectional TVS, 8 V standoff, X1-DFN1006-2'})
    items = caps + [('D3', None, 'VREF3'), ('D4', None, 'VCOM')]
    for k, (ref, val, net) in enumerate(items):
        x, y = 85 + 10 * (k % 7), 26 + 12 * (k // 7)
        if val:
            g.cap(ref, val)
            g.w((x, y), (x, y + 0.5))
            g.gnd(g.vert(ref, x, y + 0.5))
        else:                                              # D3: anode on VREF3, cathode on ground
            rot = 90
            g.w((x, y), (x, y + 0.5))
            d = g.put(ref, x, y + 2, rot, fields='right')
            top = min(g.pin(d, '1'), g.pin(d, '2'), key=lambda p: p[1])
            if ref == 'D3':
                assert top == g.pin(d, 'A'), 'D3 is the wrong way round'
            g.gnd((x, y + 3.5))
        if net == '+1V8':
            g.pwr('+1V8', (x, y))
        elif net in ('AVDD', 'AVEE'):
            g.gl(net, (x, y), 'up', 'input')
        else:
            g.w((x - 3, y), (x, y))
            g.lab(net, (x - 3, y))

    # ---- interface select and frame signal
    g.block(8, 66, 76, 92, 'INTERFACE SELECT AND FRAME SIGNAL', 'IM0 high: commands over I2C or MIPI. Pictures always come over MIPI')
    g.res('R30', '10k')
    g.res('R31', '33R')
    g.res('R32', '100k')
    g.pwr('+1V8', (16, 76))
    e = g.vert('R30', 16, 76)
    g.w(e, (16, 80), (20, 80))
    g.lab('IM0', (20, 80))
    g.w((30, 78), (36, 78))
    g.lab('SCR_GPIO', (30, 78))
    e = g.horiz('R31', 36, 78, fields='above')
    g.w(e, (48, 78))
    g.gl('POD_TE', (48, 78), 'right', 'output')
    g.shunt('R32', 44, 78)
    g.w((60, 78), (68, 78))
    g.lab('OCP_OUT', (60, 78))
    g.testpoint('OCP', (68, 78))
    g.note('Which pad gives the frame signal is not stated: the general purpose pin is the likely one (Q-67).\n'
           'The FPGA times the picture itself, so nothing depends on it.', 10, 86)
    g.callout('SCREEN CARE\nThe rails must come and go in order: a wrong order can kill the panel. The sequencer does it without '
              'firmware. Pulling the pod cable while the screen runs skips the order: lower POD_EN first.', 80, 66, 60, 'critical')
    g.testpoint('GND', (84, 84))
    g.w((84, 84), (87, 84))
    g.gnd((87, 84))
    g.flag((87, 84))
    return g


OVERVIEW = [
    'Board D of the fusion goggle, one behind each screen. It joins the 81-way tail of the 1.03 inch micro-OLED to the 30-way '
    'pod cable from board A and makes the screen\'s supplies.',
    '- Two MIPI DSI ports of four lanes, straight through, 100 ohm.',
    '- 1.8 V, +5.9 V and -4.5 V from the 5 V of the cable, switched on and off in the screen\'s order by a sequencer.',
    '- Reset is held low in hardware until all rails are up. I2C is cut off while the screen is off.',
    '- Requirements: DSP, PWR-3, MEC. Notes: hw/display-board/README.md.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). 4 layers, 0.8 mm, 1 oz, ENIG.',
    'Controlled impedance: 100 ohm differential on the bottom layer over L3.',
    'Parts on the top side only. Smallest passive 0402, finest pitch 0.4 mm in two rows (J2).',
    'Do not order without Aaron\'s go-ahead.',
]


def front_pages():
    content = {
        '//': 'Written by hw/display-board/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/display-board/gen/gen_sch.py',
        'comment': 'Rev 0.1 draft: drawn, placed and routed by script, not ordered.',
        'status': 'DRAFT', 'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW,
        'sheets': {'Cable and sequencing': 'pod cable, power-up order, reset gate, I2C isolation',
                   'Supplies': '1.8 V buck, 6.6 V boost and 5.9 V regulator, -4.5 V inverter',
                   'Screen': 'the 81-way screen connector and its capacitors'},
        'ordering': ORDERING,
        'labels': {'J1': ['BOARD A', '30 way micro-coax pod cable to board A'], 'J2': ['SCREEN', '81 way tail of the 1.03 inch screen']},
        'positions': 'Outline, holes and connector places are mechanical/ecad/display-board_* (Onshape v0.4).',
        'revisions': [['0.1', 'First draft: schematic and layout generated by hw/display-board/gen.', '2026-12-22', '${FAB}; draft, not ordered']],
        'revisions_note': 'Oldest first. The rows are in hw/display-board/gen/gen_sch.py.',
    }
    with io.open(os.path.join(BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    pages, warnings = [], []
    for i, build in enumerate((control_sheet, supply_sheet, screen_sheet)):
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

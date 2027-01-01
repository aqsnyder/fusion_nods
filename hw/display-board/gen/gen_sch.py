#!/usr/bin/env python3
"""gen_sch: draw board D's four design sheets, put them on the root sheet and write frontpages.json.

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
FP_C, FP_C6 = G.FP_C, G.FP_C6
G.R_MPN.update({'33R': 'ERJ-2RKF33R0X', '100R': 'ERJ-2RKF1000X', '2k2': 'ERJ-2RKF2201X', '4k7': 'ERJ-2RKF4701X',
                '47k': 'ERJ-2RKF4702X', '121k': 'ERJ-2RKF1213X', '200k': 'ERJ-2RKF2003X', '73k2': 'ERJ-2RKF7322X',
                '324k': 'ERJ-2RKF3243X', '68k1 0.1%': 'ERA-2AEB6812X', '10k7 0.1%': 'ERA-2AEB1072X', '22R': 'ERJ-2RKF22R0X',
                '97k6': 'ERJ-2RKF9762X', '3k32': 'ERJ-2RKF3321X'})
G.C_PART.update({
    '1u': (FP_C, 'GRM155Z71A105KE01D'), '470n': (FP_C, 'GRM155R71C474KE01D'), '2u2': (FP_C, 'GRM155C81C225KE11D'), '4u7': (FP_C, 'GRM155C80J475MEAAD'),
    '10n C0G': (FP_C, 'GRM1555C1E103JE01D'), '10u': (FP_C6, 'GRM188C81C106MA73D')})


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
    shape = {'POD_SDA': 'bidirectional', 'POD_SCL': 'bidirectional'}
    vs = []
    for n in range(1, 31):
        x, y = g.pin(j, str(n))
        net = X.CABLE[n]
        if net == 'GND':
            g.w((x, y), (x + 5, y))
            g.gl('GND', (x + 5, y), 'right', 'passive')
        elif net == '+5V_IN':
            g.w((x, y), (x + 14, y))
            vs.append((x + 14, y))
        else:
            g.w((x, y), (x + 5, y))
            g.gl('DSI_' + net if net in X.LANES else net, (x + 5, y), 'right', shape.get(net, 'output'))
    vs.sort(key=lambda p: p[1])
    g.w(vs[0], vs[-1])
    vx, vy = vs[-1]
    g.w((vx, vy), (40, vy))
    g.gl('+5V_IN', (40, vy), 'right', 'output')
    g.flag((vx + 3, vy))
    g.testpoint('5V IN', (vx + 6, vy))
    g.gnd(g.pin(j, 'MP'))

    # ---- sequencer
    g.block(56, TOP, 108, 62, 'POWER-UP SEQUENCER',
            'U1 releases 1, 2, 3 at 30 ms steps when RUN rises and takes them back 3, 2, 1')
    g.add('U1', 'Power_Supervisor:LM3880', 'LM3880-1AB', 'Package_TO_SOT_SMD:SOT-23-6', 'LM3880MF-1AB/NOPB', TI, fields=ds('lm3880'))
    g.res('R1', '12k')
    g.res('R16', '2k2')
    g.cap('C2', '100n')
    for r in ('R2', 'R3', 'R4'):
        g.res(r, '100k')
    u = g.put('U1', 76, 38, fields='bl')
    v, en = g.pin(u, 'VCC'), g.pin(u, 'EN')
    f1, f2, f3 = g.pin(u, '6'), g.pin(u, '5'), g.pin(u, '4')
    R5 = 24
    g.w((64, R5), (99, R5))
    g.rail('+5V', (64, R5))
    g.w(v, (v[0], R5))
    g.shunt('C2', 68, R5)
    g.gnd(g.pin(u, 'GND'))
    g.gl('POD_EN', (62, en[1]), 'left', 'input')
    e = g.horiz('R16', 62, en[1], fields='above')
    g.w(e, en)
    g.shunt('R1', 67, en[1])
    g.w((70, en[1]), (70, en[1] + 6))
    g.gl('RUN', (70, en[1] + 6), 'down', 'output')
    for r, x, f, net in (('R2', 81, f1, 'EN_VDDI'), ('R3', 90, f2, 'EN_AVDD'), ('R4', 99, f3, 'EN_AVEE')):
        e = g.vert(r, x, R5)                               # each label ends before the next resistor's wire: no crossing
        g.w(e, (x, f[1]))
        g.w(f, (x + 1, f[1]))
        g.gl(net, (x + 1, f[1]), 'right', 'output')
    g.note('R1 holds EN low while the cable is open, against 7 uA from inside U1, and while the FPGA is not loaded yet and\n'
           'pulls POD_EN up by 18 k or more: 0.76 V at most, threshold 1.0 to 1.4 V. POD_EN driven high makes 1.5 V there.\n'
           'Order: 1.8 V, then +5.9 V, then -4.5 V, then reset is released. Off: reset first, then the reverse order.\n'
           'RUN is POD_EN behind R16, so that the Shutdown sheet can take it low while board A still holds POD_EN high.\n'
           'Board A keeps the 5 V up for 0.5 s after it takes POD_EN low. If the 5 V goes first, the Shutdown sheet takes over.', 58, 54)

    # ---- reset
    g.block(112, TOP, 159, 62, 'RESET GATE', 'Reset leaves low only when RUN is high, all rails are up and board A releases it')
    g.add('U6', '74xGxx:74LVC1G17', '74LVC1G17', 'Package_TO_SOT_SMD:SOT-353_SC-70-5', 'SN74LVC1G17DCKR', TI, fields=ds('sn74lvc1g17'))
    g.add('U5', '74xGxx:74LVC1G11', '74LVC1G11', 'Package_TO_SOT_SMD:SOT-363_SC-70-6', 'SN74LVC1G11DCKR', TI, fields=ds('sn74lvc1g11'))
    g.res('R5', '47k')
    g.res('R6', '100k')
    g.res('R7', '100k')
    g.cap('C3', '470n')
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
    g.gl('RUN', (124, i1[1]), 'left', 'input')
    g.w((124, i1[1]), i1)
    g.gl('POD_RESET', (124, i3[1]), 'left', 'input')
    g.w((124, i3[1]), i3)
    g.shunt('R6', 128, i3[1])
    g.pwr('+1V8', vc)
    g.gnd(g.pin(h, '2'))
    g.w(o, (152, o[1]))
    g.gl('SCR_RESET', (152, o[1]), 'right', 'output')
    g.shunt('R7', 148, o[1])
    for c, x in (('C4', 149), ('C5', 154)):
        g.shunt(c, x, 23)
        g.pwr('+1V8', (x, 23))
    g.note('R4, R5 and C3 wait 15 ms after EN_AVEE, 5 to 45 ms by all limits, and are empty again 50 to 100 ms after it.\n'
           'README, "When the reset goes". U5 and U6 accept their inputs while they have no supply.', 114, 57)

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
        g.add('H%d' % i, 'Mechanical:MountingHole_Pad', 'M1.6', 'fn_mechanicals_misc:MountingHole_1.7mm_M1.6_Pad2.5mm', in_bom=False)
        h = g.put('H%d' % i, 86 + 8 * i, 73, fields='above')
        g.gnd(g.pin(h, '1'))
    for i in (1, 2, 3):
        g.add('FID%d' % i, 'Mechanical:Fiducial', 'Fiducial', 'Fiducial:Fiducial_0.75mm_Mask1.5mm', in_bom=False)
        g.put('FID%d' % i, 120 + 9 * i, 74, fields='above')

    # ---- warmth and damp
    g.block(88, 80, 159, 95, 'WARMTH AND DAMP BEHIND THE SCREEN', 'U11 hangs on the screen\'s own bus and its 1.8 V, so it needs no wire to board A')
    g.add('U11', 'Sensor_Humidity:SHT4x', 'SHT40', 'Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad', 'SHT40-AD1B-R2', 'Sensirion',
          fields={'Description': 'Thermometer and humidity sensor, 0.2 C and 1.8 % RH typical, I2C address 0x44, 1.08 to 3.6 V, -40 to 125 C',
                  'Datasheet': 'https://sensirion.com/resource/datasheet/sht4x'})
    g.cap('C66', '100n')
    s = g.put('U11', 107, 89, fields='right')
    for k, net, shape in (('SCL', 'SCR_SCL', 'input'), ('SDA', 'SCR_SDA', 'bidirectional')):
        p = g.pin(s, k)
        g.w((100, p[1]), p)
        g.gl(net, (100, p[1]), 'left', shape)
    g.pwr('+1V8', g.pin(s, 'VDD'))
    g.gnd(g.pin(s, 'VSS'))
    g.shunt('C66', 120, 87)
    g.pwr('+1V8', (120, 87))
    g.note('It answers at 0x44 as long as the screen has its 1.8 V.\n'
           'No copper under it: it is to feel the air, not the board.', 127, 88)
    return g


# ================================================================ sheet 2: shutdown when the 5 V goes away
def shutdown_sheet(page):
    g = G.Page('Shutdown', 'shutdown.kicad_sch', page, ('Energy store, watch on the cable voltage, timer:', 'the screen goes down in order when a plug is pulled.'))
    # ---- input
    g.block(8, TOP, 76, 47, 'INPUT SWITCH AND ENERGY STORE', 'U10 lets 1 A in and nothing back out, so C60 to C64 can feed this board while it shuts the screen down')
    g.add('U10', 'fn_power_management:TPS259472ARPW', 'TPS259472A', 'fn_power_management:Texas_RPW0010A_VQFN-HR-10_2x2mm', 'TPS259472ARPWR', TI,
          fields=ds('tps25947'))
    for c, v in (('C6', '1u'), ('C1', '1u'), ('C65', '10n C0G'), ('C67', '100n')):
        g.cap(c, v)
    for r, v in (('R33', '121k'), ('R34', '47k'), ('R35', '3k32')):
        g.res(r, v)
    for c in X.STORE:
        g.add(c, 'Device:C_Polarized', '100u', 'Capacitor_Tantalum_SMD:CP_EIA-3216-18_Kemet-A', 'T520A107M006ATE045', 'KEMET',
              fields={'Description': '100 uF 6.3 V polymer tantalum, 45 mohm, 1.8 mm high at most, -55 to 105 C'})
    R = 27
    u = g.put('U10', 31, R + 2, fields='above')
    vin, en, sel, pgth, out, pg, timer, dvdt, ilm = (g.pin(u, k) for k in ('5', '1', '2', '4', '6', '3', '10', '7', '9'))
    g.gl('+5V_IN', (12, R), 'left', 'input')
    g.w((12, R), vin)
    g.shunt('C6', 13.5, R)
    b = g.shunt('R33', 17, R, gnd=False)
    g.w(b, (17, b[1] + 0.5))
    g.gnd(g.vert('R34', 17, b[1] + 0.5))
    g.w(en, (25, en[1]), (25, b[1]), b)
    g.shunt('C67', 20.5, b[1])
    g.lab('U10_EN', (21.5, b[1]))
    g.w(pgth, (25, pgth[1]), (25, pgth[1] + 0.5))
    g.gnd((25, pgth[1] + 0.5))
    for p in (sel, pg, timer):
        g.nc(p)
    g.gnd(g.pin(u, '8'))
    for c, x, p in (('R35', 38, ilm), ('C65', 42, dvdt)):
        g.w(p, (x, p[1]))
        g.shunt(c, x, p[1])
    g.w(out, (74, R))
    for i, c in enumerate(['C1'] + X.STORE):
        g.shunt(c, 46 + 4.5 * i, R)
    g.testpoint('5V', (72, R))
    g.rail('+5V', (74, R))
    g.note('R33 and R34 switch U10 on at 4.3 V and off at 3.9. C67 holds it on through a short dip: U8 has to speak first, because U10 takes\n'
           '30 ms to come back. R35 sets 0.85 to 1.15 A, C65 a rise of 0.17 V in a millisecond.\n'
           'OVCSEL open: if the 5.3 V supply on board A should fail, 5.7 V get through, 6.2 at most, and not the 8.4 V of the battery.\n'
           'U10 holds 17 mV across itself at a light load and shuts before the store can flow back. A part that waits for 0.5 A backwards\n'
           'would let board A empty it.', 10, 39)

    # ---- watch
    g.block(80, TOP, 159, 47, 'WATCH ON THE CABLE VOLTAGE',
            'CABLE_OK falls 30 us after +5V_IN goes under 4.36 V = 0.405 V x (1 + R12 / R13), and stays low for 0.18 to 0.42 s')
    for ref, v in (('U8', 'TPS3808EG01'), ('U9', 'TPS3808EG01')):
        g.add(ref, 'fn_power_management:TPS3808DBV_OD', v, 'Package_TO_SOT_SMD:SOT-23-6', 'TPS3808EG01DBVR', TI, fields=ds('tps3808e'))
    for r, v in (('R12', '97k6'), ('R13', '10k'), ('R14', '100k'), ('R15', '100k'), ('R17', '47k'), ('R18', '47k'), ('R19', '100k'),
                 ('R27', '22R'), ('R28', '22R'), ('R29', '100k')):
        g.res(r, v)
    g.cap('C7', '100n')
    g.cap('C8', '100n')
    g.cap('C9', '10n C0G')
    for d in ('D1', 'D2'):
        g.add(d, 'Device:D_Schottky', 'RB521CS30L', 'Diode_SMD:D_SOD-882', 'RB521CS30L,315', 'Nexperia')
    T = 21
    g.gl('+5V_IN', (86, 24), 'left', 'input')
    g.w((86, 24), (88, 24))
    e = g.vert('R12', 88, 24)
    u = g.put('U8', 105, 29, fields='br')
    sense, mr, ct, vdd, rst = (g.pin(u, k) for k in ('5', '3', '4', '6', '1'))
    g.w(e, (88, sense[1]), sense)
    g.gnd(g.vert('R13', 88, sense[1]))
    g.w(mr, (96, mr[1]), (96, ct[1] + 1))
    g.w((93, ct[1] + 1), (97, ct[1] + 1))
    g.pwr('+5V', (93, ct[1] + 1))
    e = g.horiz('R29', 97, ct[1] + 1, fields='below')
    g.w(e, (e[0], ct[1]), ct)
    g.gnd(g.pin(u, '2'))
    g.rail('+5V', (105, T))
    g.w((105, T), vdd)
    g.w((105, T), (117, T))
    g.shunt('C7', 111, T)
    e = g.vert('R14', 117, T)
    g.w(e, (117, rst[1]))
    g.w(rst, (131, rst[1]))
    g.lab('CABLE_OK', (119, rst[1]))
    for d, y, net in (('D1', rst[1], 'EN_AVEE'), ('D2', rst[1] + 5, 'RUN')):
        t = g.put(d, 132.5, y, fields='above')
        k, a = g.pin(t, 'K'), g.pin(t, 'A')
        assert k == (131, y), (d, k)
        g.w(a, (138, y))
        g.gl(net, (138, y), 'right', 'output')
    g.w((129, rst[1]), (129, rst[1] + 5), (131, rst[1] + 5))
    g.note('Low, it takes RUN down (reset falls at once) and switches the -4.5 V supply off.\n'
           'High again, the screen starts anew by itself if board A still holds POD_EN high.', 110, 40)

    # ---- timer
    g.block(8, 51, 76, 76, 'TIMER FOR AVDD', 'EN_AVDD goes low 2.2 to 2.9 ms after CABLE_OK: R15 x C9 x ln(+5V / 0.405 V)')
    u = g.put('U9', 42, 63, fields='br')
    sense, mr, ct, vdd, rst = (g.pin(u, k) for k in ('5', '3', '4', '6', '1'))
    g.w((13, sense[1]), (18, sense[1]))
    g.lab('CABLE_OK', (13, sense[1]))
    e = g.horiz('R15', 18, sense[1], fields='above')
    g.w(e, sense)
    g.lab('AVDD_TIMER', (29, sense[1]))
    g.shunt('C9', 24, sense[1])
    g.w(mr, (36, mr[1]), (36, mr[1] + 2), (33, mr[1] + 2))
    g.pwr('+5V', (33, mr[1] + 2))
    g.nc(ct)
    g.gnd(g.pin(u, '2'))
    g.rail('+5V', (42, 57))
    g.w((42, 57), vdd)
    g.w((42, 57), (48, 57))
    g.shunt('C8', 48, 57)
    g.w(rst, (58, rst[1]))
    g.gl('EN_AVDD', (58, rst[1]), 'right', 'output')
    g.note('CT open: U9 lets EN_AVDD go again 20 ms after CABLE_OK is back.', 10, 72)

    # ---- the switches that empty the supplies
    g.block(80, 51, 159, 76, 'SWITCHES THAT EMPTY AVEE AND AVDD', 'Without them the capacitors would hold AVEE and AVDD up for tens of milliseconds')
    for q in ('Q3', 'Q4'):
        for unit in (1, 2):
            g.add(q, 'Transistor_FET:PMDT290UCE', 'SSM6L36FE', 'Package_TO_SOT_SMD:SOT-563', 'SSM6L36FE,LM', 'Toshiba', unit=unit,
                  fields={'Description': 'N and P channel MOSFET pair, 20 V, 0.5 A and 0.33 A, ES6. Same pins as the PMDT290UCE of the symbol',
                          'Datasheet': 'https://toshiba.semicon-storage.com/info/SSM6L36FE_datasheet_en_20140301.pdf?did=11223&prodName=SSM6L36FE'})
    for q, x, net, rtop, rbot in (('Q3', 92, None, 'R17', 'R18'), ('Q4', 128, 'EN_AVDD', None, 'R19')):
        p = g.put(q, x, 58, unit=2, fields='right')
        gp, sp, dp = g.pin(p, '5'), g.pin(p, '4'), g.pin(p, '3')
        if net:
            g.gl(net, (gp[0] - 2, gp[1]), 'left', 'input')
        else:
            g.lab('CABLE_OK', (gp[0] - 2, gp[1]), 'left')
        g.w((gp[0] - 2, gp[1]), gp)
        g.pwr('+5V', sp)
        n = g.put(q, x + 11, 65, unit=1, fields='right')
        gn, sn, dn = g.pin(n, '2'), g.pin(n, '1'), g.pin(n, '6')
        if rtop:
            e = g.vert(rtop, dp[0], dp[1] + 0.5)
            g.w(dp, (dp[0], dp[1] + 0.5))
        else:
            e = dp
        g.w(e, (dp[0], gn[1]), gn)
        e = g.vert(rbot, dp[0], gn[1] + 0.5)
        g.w((dp[0], gn[1]), (dp[0], gn[1] + 0.5))
        top = 'R27' if q == 'Q3' else 'R28'
        e2 = g.vert(top, dn[0], dn[1] - 3.5)
        g.w(e2, dn)
        if q == 'Q3':                                       # ground through R27 into AVEE
            g.w((dn[0], dn[1] - 3.5), (dn[0] + 4, dn[1] - 3.5))
            g.gnd((dn[0] + 4, dn[1] - 3.5))
            y = 71
            g.w(e, (dp[0], y), (sn[0] + 4, y))
            g.w(sn, (sn[0], y))
            g.gl('AVEE', (sn[0] + 4, y), 'right', 'input')
        else:
            g.w((dn[0], dn[1] - 3.5), (dn[0] + 4, dn[1] - 3.5))
            g.gl('AVDD', (dn[0] + 4, dn[1] - 3.5), 'right', 'input')
            g.gnd(e)
            g.gnd(sn)

    g.callout('WHEN A PLUG IS PULLED\n'
              'Reset falls and AVEE goes to ground at once. 2.2 ms later at the earliest AVDD follows, and 1.8 V stands until the store '
              'is empty. That is the order the maker of the screen asks for, with time to spare. It is the same for '
              'the battery plug, the pod cable and a 5 V that board A switches off too early.', 8, 79, 50, 'critical')
    g.callout('WHAT BOARD A HAS TO KNOW\n'
              'POD_EN counts only 0.18 to 0.42 s after the 5 V has come up. After a dip under 4.36 V the screen has lost its '
              'settings: take POD_EN low, wait 0.5 s, start it anew.', 61, 79, 47, 'info')
    g.callout('THE FIRST MOMENT\n'
              'U10 fills C60 to C64 with 0.1 A in 30 ms, at the worst with 0.2 A or in 90 ms. Plug the pod cable in with its 5 V off '
              'all the same: the picture\'s lines would reach the screen before its supplies.', 111, 79, 48, 'info')
    return g


# ================================================================ sheet 3: supplies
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
    g.cap('C14', '10u')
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
           'so it makes 6.6 V and U4, 1 % and quiet, takes it down. Q4 on the Shutdown sheet empties AVDD.', 82, 41)

    # ---- boost
    g.block(8, 51, 76, 76, '+6.6 V BOOST', 'U3 feeds U4. 0.795 V x (1 + R22 / R23) = 6.61 V, 1 MHz. Off, it cuts the path from 5 V')
    g.add('U3', 'Regulator_Switching:TLV61046ADB', 'TLV61046A', 'Package_TO_SOT_SMD:SOT-23-6', 'TLV61046ADBVR', TI, fields=ds('tlv61046a'))
    g.add('L2', 'Device:L', '4u7', 'Inductor_SMD:L_1008_2520Metric', 'DFE252012F-4R7M=P2', MURATA,
          fields={'Description': '4.7 uH, 1.5 A rated, 2.1 A saturation, 0.19 ohm max, 2.5 x 2.0 x 1.2 mm'})
    for c, v in (('C20', '10u'), ('C21', '10u'), ('C22', '10u'), ('C23', '1u'), ('C24', '10u'), ('C25', '10u')):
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
              'All-white at full brightness the screen takes about 1.9 W from AVDD and AVEE and 0.36 W at 1.8 V: 0.55 A from the 5 V '
              'of the cable (limit 0.6 A). At night brightness it is a small part of that.', 8, 79, 46, 'info')
    g.callout('AVEE FOLLOWS THE CABLE VOLTAGE AT FULL LOAD\n'
              'U7 can only give what it is fed, less about 0.45 V at 0.18 A. With 4.75 V at the cable an all-white picture gets -4.2 V, still '
              'inside the -4 to -5.5 V the sellers publish. 5.3 V from board A keeps -4.5 V always (Q-66).', 57, 79, 50, 'info')
    g.callout('FIRST POWER-UP\n'
              'Without the screen: raise POD_EN and check 1.80 V, 5.89 V, -4.5 V in that order at 30 ms steps, then '
              'SCR_RESET. Lower POD_EN and check the reverse order. Only then fit the screen.', 110, 79, 49, 'caution')
    return g


# ================================================================ sheet 4: the screen
def screen_sheet(page):
    g = G.Page('Screen', 'screen.kicad_sch', page, ('1.03 inch micro-OLED, 81 way tail,', 'its own regulators\' capacitors.'))
    g.add('J2', 'fn_connectors:Screen_1.03in_81pin', 'SCREEN', 'Connector_FFC-FPC:JAE_FF0881SA1_2Rows-81Pins_P0.40mm_Horizontal', 'FF0881SA1',
          'JAE Electronics')
    g.block(8, TOP, 76, 62, 'SCREEN', 'Contact n of J2 touches finger n of the tail, whose contacts face the board')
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
    xg = ps[4][0] - 0.5                                     # between two pins: no four-way junction
    g.w((xg, yb), (xg, yb + 1))
    g.gnd((xg, yb + 1))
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
    g.block(8, 66, 76, 92, 'INTERFACE SELECT AND SPARE SIGNALS', 'IM0 high: commands over I2C or MIPI. Pictures always come over MIPI')
    g.res('R30', '10k')
    g.res('R32', '100k')
    g.pwr('+1V8', (16, 76))
    e = g.vert('R30', 16, 76)
    g.w(e, (16, 80), (20, 80))
    g.lab('IM0', (20, 80))
    g.w((30, 78), (46, 78))
    g.lab('SCR_GPIO', (30, 78))
    g.shunt('R32', 41, 78)
    g.testpoint('GPIO', (46, 78))
    g.w((60, 78), (68, 78))
    g.lab('OCP_OUT', (60, 78))
    g.testpoint('OCP', (68, 78))
    g.note('The general purpose pin may give a frame signal (Q-67). The FPGA times the picture itself, so nothing depends\n'
           'on it: it ends on a test pad, and its wire in the pod cable carries 5 V instead.', 10, 86)
    g.callout('SCREEN CARE\nThe rails must come and go in order: a wrong order can kill the panel. The sequencer does it without '
              'firmware. If the battery plug or the pod cable is pulled while the screen runs, the Shutdown sheet does it from the '
              'board\'s own energy store.', 80, 66, 60, 'critical')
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
    '- A sensor on that bus tells how warm and how damp it is behind the screen.',
    '- When the battery plug or the pod cable is pulled, the board\'s own energy store brings the screen down in the same order.',
    '- Requirements: DSP, PWR-3, MEC. Notes: hw/display-board/README.md.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). 4 layers, 0.8 mm, ENIG.',
    G.stackups.note('display-board'),
    'Controlled impedance: 100 ohm differential, ten pairs (DSI_*) on the bottom layer over L3 and the top layer over L2.',
    'Parts on the top side only. Smallest passive 0402, finest pitch 0.4 mm in two rows (J2).',
    'Do not order without Aaron\'s go-ahead.',
]


def front_pages():
    content = {
        '//': 'Written by hw/display-board/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/display-board/gen/gen_sch.py',
        'comment': 'Rev 0.1 draft: drawn, placed and routed by script, not ordered.',
        'status': 'DRAFT', 'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW, 'architecture': 'architecture/display-board_architecture.py',
        'sheets': {'Cable and sequencing': 'pod cable, power-up order, reset gate, I2C isolation, warmth and damp',
                   'Shutdown': 'energy store and the order of the supplies when a plug is pulled',
                   'Supplies': '1.8 V buck, 6.6 V boost and 5.9 V regulator, -4.5 V inverter',
                   'Screen': 'the 81-way screen connector and its capacitors'},
        'ordering': ORDERING,
        'labels': {'J1': [None, 'Cable to board A'], 'J2': [None, 'Tail of the screen']},
        'positions': 'Outline, holes and connector places are mechanical/ecad/display-board_* (Onshape v0.4).',
        'revisions': [['0.1', 'First draft: schematic and layout generated by hw/display-board/gen.', '2026-12-22', '${FAB}; draft, not ordered'],
                      ['0.1', 'Shutdown sheet, two legs at the lower edge for it, a third contact for the 5 V, capacitors for the cold.',
                       '2026-12-23', '${FAB}; draft, not ordered'],
                      ['0.1', 'A switch with a current limit before the store, five smaller capacitors clear of the cover, a sensor for warmth and damp.',
                       '2027-01-01', '${FAB}; draft, not ordered']],
        'revisions_note': 'Oldest first. The rows are in hw/display-board/gen/gen_sch.py.',
    }
    with io.open(os.path.join(BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    pages, warnings = [], []
    for i, build in enumerate((control_sheet, shutdown_sheet, supply_sheet, screen_sheet)):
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

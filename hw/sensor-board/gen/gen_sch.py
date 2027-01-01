#!/usr/bin/env python3
"""gen_sch: draw board B's three design sheets, put them on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/sensor-board/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/sensor-board

The schematic is this script's output: change the script (or imx585.py for a pin), not the sheets. Every part's uuid
comes from its reference, so the board keeps its links when the sheets are drawn again. The Page helper is the one of
hw/thermal-adapter/gen/gen_sch.py. Positions are in steps of 2.54 mm ("u"), half steps allowed.
"""
import io
import json
import os

import imx585 as X
import shared

G = shared.gen_sch()
D, F, Page, TOP, pt = G.D, G.F, G.Page, G.TOP, G.pt
FP_C, FP_C6 = G.FP_C, G.FP_C6
G.R_MPN.update({'2k2': 'ERJ-2RKF2201X', '47k': 'ERJ-2RKF4702X', '82k': 'ERJ-2RKF8202X', '82k5': 'ERJ-2RKF8252X'})
G.C_PART.update({'10n': (FP_C, 'GRM155R71H103KA88D'), '220n': (FP_C, 'GRM155R71A224KE01D'),
                 '470n': (FP_C, 'GRM155R71C474KE01D'), '4u7': (FP_C, 'GRM155C80J475MEAAD'),
                 '10u 6.3V': (FP_C, 'GRM155C80J106ME11D'), '22u 6.3V': (FP_C6, 'CL10X226MQ8QRWC', 'Samsung')})
SENSOR = 'fn_sensors:IMX585-AAMJ1'
SENSOR_FP = 'fn_sensors:Sony_LGA-122_20x16.8mm_P1.5mm'
LDO = ('Regulator_Linear:TPS7A20xxxDQN', 'fn_power_management:Texas_DQN0004A_X2SON-4_1x1mm')


def sensor(g, unit):
    g.add('U1', SENSOR, 'IMX585-AAMJ1', SENSOR_FP, 'IMX585AAMJ1-C', 'Sony', unit=unit)


# ================================================================ sheet 1: the sensor's signals and the flex
def signal_sheet(page):
    g = Page('Image sensor and flex', 'sensor.kicad_sch', page, (
        'IMX585 signals, slave address and sync straps,', 'the 39 way flex to board A.'))
    # ---- J1
    g.block(8, TOP, 54, 68, 'CAMERA FLEX TO BOARD A', 'Pin n here is pin 40 - n on board A. Of every pair, P is the even pin')
    g.add('J1', 'Connector_Generic_MountingPin:Conn_01x39_MountingPin', 'TO BOARD A',
          'Connector_FFC-FPC:Hirose_FH26-39S-0.3SHW_2Rows-39Pins-1MP_P0.60mm_Horizontal', 'FH26W-39S-0.3SHW(60)', 'Hirose',
          fields={'Description': '39 way 0.3 mm flex connector, front flip, bottom contact, 1.0 mm high, 0.2 A per contact',
                  'Datasheet': 'https://www.hirose.com/en/product/series/FH26'})
    j = g.put('J1', 16, 42, mirror='y', fields='above')
    n = 1
    while n <= 39:
        net = X.FLEX[n]
        x, y = g.pin(j, str(n))
        last = n
        while net in ('GND', '+3V8') and last < 39 and X.FLEX[last + 1] == net:
            last += 1
        for k in range(n, last + 1):                      # one straight wire each: schdraw merges no chains
            g.w((x, y + k - n), (x + (2 if k > n else 28 if net == '+3V8' else 4), y + k - n))
        if last > n:
            g.w((x + 2, y), (x + 2, y + last - n))
        if net == 'GND':
            g.gl('GND', (x + 4, y), 'right', 'passive')
        elif net == '+3V8':
            g.rail('+3V8', (x + 28, y))
            g.flag((34, y))
            g.testpoint('3V8', (38, y))
        else:
            g.gl(net, (x + 4, y), 'right', 'input' if net.startswith('CSI') else 'bidirectional')
        n = last + 1
    g.gnd(g.pin(j, 'MP'))
    g.note('+3V8: 3.8 V, 0.3 A at most: four contacts\nat 0.14 A each when all carry current.', 30, 63)
    # ---- the sensor
    g.block(58, TOP, 124, 48, 'IMX585: SIGNALS', 'Four data lanes. Lane numbers in the net names are CSI-2\'s, from 0; Sony counts from 1')
    sensor(g, 1)
    u = g.put('U1', 92, 31, unit=1, fields='above')
    for lane, s in X.LANES.items():
        for e in 'PN':
            x, y = g.pin(u, s + e)
            g.w((x, y), (x + 3, y))
            g.gl('CSI_%s_%s' % (lane, e), (x + 3, y), 'right', 'output')
    for s, net in (('INCK', 'CAM_INCK'), ('XCLR', 'CAM_XCLR'), ('SCL', 'CAM_SCL'), ('SDA', 'CAM_SDA')):
        x, y = g.pin(u, s)
        g.w((x - 4, y), (x, y))
        g.gl(net, (x - 4, y), 'left', 'bidirectional' if s == 'SDA' else 'input')
    for s in ('XVS', 'XHS', 'XMASTER'):
        x, y = g.pin(u, s)
        far = 4 if s != 'XMASTER' else 10                       # clear of the XCLR flag above it
        g.w((x - far, y), (x, y))
        g.lab('SEN_' + s if s != 'XMASTER' else s, (x - far, y), 'left')
    a, b = g.pin(u, 'SLAMODE0'), g.pin(u, 'SLAMODE1')
    g.w(a, (a[0] - 2, a[1]), (a[0] - 2, b[1]))
    g.w((a[0] - 4, b[1]), b)
    g.gl('GND', (a[0] - 4, b[1]), 'left', 'passive')
    for i, (s, ref, val) in enumerate((('VLOADLM', 'C1', '1u'), ('VRHT', 'C2', '1u'), ('VRLFR', 'C3', '1u'), ('VRLST', 'C4', '4u7'))):
        x, y = g.pin(u, s)
        g.w((x - 4 * (4 - i) - 1, y), (x, y))
        g.cap(ref, val)
        cx = x - 4 * (4 - i) - 1
        g.w((cx, y), (cx, 41.5))
        g.gnd(g.vert(ref, cx, 41.5, fields='right'))
    # ---- straps
    g.block(58, 52, 124, 68, 'STRAPS, PULL-UPS AND SYNC', 'R1 fitted: sync slave, board A drives XVS and XHS. R2 instead of R1: sync master')
    g.res('R1', '10k')
    g.add('R2', 'Device:R', '10k', 'fn_passives:R_0402_1005Metric_NoPaste', G.R_MPN['10k'], G.PANA, dnp=True)
    g.rail('+1V8', (62, 58))
    e = g.vert('R1', 62, 58)
    g.w(e, (62, 62))
    g.gnd(g.vert('R2', 62, 62))
    g.w((62, 61.5), (66, 61.5))
    g.lab('XMASTER', (66, 61.5))
    for ref, net, y in (('R3', 'XVS', 58), ('R4', 'XHS', 62)):
        g.res(ref, '33R')
        g.gl('CAM_' + net, (78, y), 'left', 'bidirectional')
        g.w((78, y), (79, y))
        e = g.horiz(ref, 79, y, fields='above')
        g.w(e, (84, y))
        g.lab('SEN_' + net, (84, y))
    for ref, net, x in (('R5', 'CAM_SCL', 96), ('R6', 'CAM_SDA', 105)):
        g.res(ref, '2k2')
        g.rail('+1V8', (x, 58))
        e = g.vert(ref, x, 58)
        g.w(e, (x + 1, e[1]))
        g.gl(net, (x + 1, e[1]), 'right', 'bidirectional')
    # ---- notes
    g.callout('INPUTS ONLY WHILE THE BOARD IS ON\n'
              'No input of the sensor may stand more than 0.3 V above its own 1.8 V rail. Board A holds INCK, XVS, XHS, XCLR, '
              'SCL and SDA low, or lets them float, from the moment it takes CAM_EN low until 1.8 V is up again.',
              127, TOP, 31, 'caution')
    # ---- held low
    g.block(84, 72, 124, 92, 'HELD LOW WHILE THE FPGA LOADS', 'Until then it pulls each line up, 18 to 47 k: 0.21 V at most here. R10 is for CAM_EN')
    for ref, net, x, y in (('R7', 'CAM_XCLR', 95, 78), ('R16', 'CAM_INCK', 113, 78), ('R17', 'SEN_XVS', 95, 85), ('R18', 'SEN_XHS', 113, 85)):
        g.res(ref, '2k2')
        (g.gl(net, (x, y), 'left', 'input') if net.startswith('CAM') else g.lab(net, (x - 4, y)))
        g.w((x if net.startswith('CAM') else x - 4, y), (x + 2, y))
        g.shunt(ref, x + 2, y)
    g.callout('START\n1. CAM_EN high, XCLR low, clock off.\n2. Wait 100 ms: the three rails come up in order.\n'
              '3. XCLR high.\n4. 1 us later the clock, 20 us later I2C (address 0x1A).\n'
              '5. Leave standby, wait 24 ms, then XVS and XHS.', 127, TOP + 14, 31, 'info')
    g.callout('SYNC\nBoth cameras are slaves to one XVS and XHS pair from the FPGA, so both eyes are exposed at the same '
              'instant (LL-5). Never fit R1 and R2 together. With R2 the sensor drives XVS and XHS: board A must not.',
              127, TOP + 26, 31, 'info')
    # ---- mechanical
    g.block(8, 72, 80, 92, 'MOUNTING AND FIDUCIALS', 'M1.6 screws into the camera cell. The pads tie ground to the metal')
    for i in (1, 2, 3, 4):
        g.add('H%d' % i, 'Mechanical:MountingHole_Pad', 'M1.6', 'fn_mechanicals_misc:MountingHole_1.7mm_M1.6_Pad', in_bom=False)
        h = g.put('H%d' % i, 6 + 8 * i, 82, fields='above')
        g.gnd(g.pin(h, '1'))
    for i in (1, 2, 3, 4):
        g.add('FID%d' % i, 'Mechanical:Fiducial', 'Fiducial', 'Fiducial:Fiducial_0.5mm_Mask1mm', in_bom=False)
        g.put('FID%d' % i, 44 + 7 * i, 82, fields='above')
    return g


# ================================================================ sheet 2: the sensor's supplies
DECAP = [   # rail, first row, [(reference, value, pin group it stands beside)]
    ('+3.3VA', [('C10', '10u 6.3V', 'HPX'), ('C11', '10n', 'D4'), ('C12', '10n', 'E8'), ('C13', '10n', 'J4'), ('C14', '10n', 'J8'),
               ('C15', '10u 6.3V', 'HCM'), ('C16', '10n', 'D8'), ('C17', '10n', 'K8'), ('C18', '10u 6.3V', 'HDA'), ('C19', '10n', 'D7'),
               ('C20', '10u 6.3V', 'HCP'), ('C21', '10n', 'D6'), ('C22', '10u 6.3V', 'SUB'), ('C23', '10n', 'B6')]),
    ('+1V1', [('C30', '10u 6.3V', 'left'), ('C31', '10u 6.3V', 'right'), ('C32', '100n', 'A4'), ('C33', '100n', 'A8'), ('C34', '100n', 'C11'),
              ('C35', '100n', 'H11'), ('C36', '100n', 'J11'), ('C37', '100n', 'J1'), ('C38', '100n', 'L5'), ('C39', '100n', 'L6'),
              ('C40', '100n', 'L7'), ('C41', '100n', 'N6')]),
    ('+1V8', [('C50', '1u', 'MIO'), ('C51', '10n', 'A3'), ('C52', '10n', 'A9'), ('C53', '10n', 'H1'), ('C54', '1u', 'MIF'), ('C55', '10n', 'L8')]),
]


def supply_sheet(page):
    g = Page('Sensor supplies', 'supplies.kicad_sch', page, (
        'IMX585 supply pins and their decoupling,', 'three rails, one ground.'))
    g.block(8, TOP, 62, 62, 'IMX585: SUPPLIES', 'One ground for all VSS groups. The N.C. pads go to ground as well: they carry heat away')
    sensor(g, 2)
    u = g.put('U1', 38, 36, unit=2, fields='above')
    for rail, names, x0 in (('+3.3VA', ('VDDHPX', 'VDDHCM', 'VDDHDA', 'VDDHCP', 'VDDSUB'), 25), ('+1V8', ('VDDMIO', 'VDDMIF'), 17),
                            ('+1V1', ('VDDLSC', 'VDDLCN', 'VDDLPL1', 'VDDLPL2', 'VDDLIF'), 25)):
        ys = []
        for s in names:
            x, y = g.pin(u, s)
            g.w((x0, y), (x, y))
            ys.append(y)
        g.w((x0, ys[0]), (x0, ys[-1]))
        y = ys[-1] if rail == '+1V1' else ys[0]      # beside its first pin the arrow would touch the wire of +1V8
        g.w((x0 - 4, y), (x0, y))
        g.rail(rail, (x0 - 4, y))
    a, b = g.pin(u, 'VSS'), g.pin(u, 'NC(GND)')
    g.w(a, (a[0], a[1] + 1), (b[0], a[1] + 1), b)
    g.gnd((a[0], a[1] + 1))
    for k, (rail, caps) in enumerate(DECAP):
        y0 = TOP + 16 * k
        g.block(66, y0, 158, y0 + 13, '%s AT THE SENSOR' % rail.replace('+', ''),
                {'+3.3VA': 'Analogue: VDDHPX, VDDHCM, VDDHDA, VDDHCP, VDDSUB', '+1V1': 'Digital: VDDLSC, VDDLCN, VDDLPL1, VDDLPL2, VDDLIF. '
                 'At most 47 uF in all with C63: the limit of U2', '+1V8': 'Interface: VDDMIO, VDDMIF'}[rail])
        R = y0 + 6
        g.rail(rail, (69, R))
        xs = [70.5 + 6 * i for i in range(len(caps))]
        g.w((69, R), (xs[-1], R))
        for x, (ref, val, _) in zip(xs, caps):
            g.cap(ref, val)
            g.shunt(ref, x, R, fields='right')
    g.note('Values and grouping follow Sony\'s peripheral circuit and StarlightEye. The small capacitor of each pin stands under it on '
           'the bottom side.', 67, 64)
    return g


# ================================================================ sheet 3: regulators
def power_sheet(page):
    g = Page('Regulators', 'power.kicad_sch', page, (
        '1.1 V buck, 1.8 V and 3.3 V LDOs,', 'supply order up 1.1, 1.8, 3.3 V and down in reverse.'))
    g.add('U2', 'fn_power_management:TPS62826ADMQ', 'TPS62824A', 'fn_power_management:Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm',
          'TPS62824ADMQR', G.TI, fields={'Description': '2.4 V to 5.5 V input, 1 A step-down converter, 2.2 MHz, forced PWM, adjustable, '
                                         'VSON-HR 6 pin 1.5 x 1.5 mm', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/tps62824a.pdf'})
    for ref, v in (('U3', '18'), ('U4', '33')):
        g.add(ref, LDO[0], 'TPS7A20' + v, LDO[1], 'TPS7A20%sPDQNR' % v, G.TI,
              fields={'Datasheet': 'https://www.ti.com/lit/ds/symlink/tps7a20.pdf'})
    # ---- order
    g.block(8, TOP, 158, 44, 'SUPPLY ORDER', 'Sony: 1.1 V, then 1.8 V, then 3.3 V; the reverse to switch off; each within 200 ms, 25 mV/us at most')
    Y = 25
    g.gl('CAM_EN', (18, Y), 'left', 'input')
    g.w((18, Y), (114, Y))
    g.res('R10', '2k2')                                     # as strong as R7 and R16 to R18, for the same reason
    g.shunt('R10', 20, Y)
    # 1.1 V: on at once through D1, off late through R11
    D_MPN = dict(mpn='BAT54XV2T1G', mfr='onsemi', fields={'Description': 'Schottky diode, 30 V, 200 mA, SOD-523'})
    g.add('D1', 'Device:D_Schottky', 'BAT54XV2', 'Diode_SMD:D_SOD-523', **D_MPN)
    d = g.put('D1', 35.5, 32, 180, fields='below')
    a, k = g.pin(d, 'A'), g.pin(d, 'K')
    if a[0] > k[0]:
        raise SystemExit('D1 points the wrong way')
    g.res('R11', '82k')
    g.cap('C60', '1u')
    g.w((30, Y), (30, 29))
    g.w((30, 29), (34, 29))
    g.w((30, 29), (30, 32), a)
    e = g.horiz('R11', 34, 29, fields='above')
    g.w(e, (50, 29))
    g.w(k, (40, 32), (40, 29))
    g.shunt('C60', 45, 29, fields='right')
    g.lab('EN_1V1', (50, 29))
    # 1.8 V: a delay both ways, held off until the 1.1 V rail is good
    g.res('R12', '47k')
    g.cap('C61', '470n')
    g.w((62, Y), (62, 29))
    e = g.horiz('R12', 62, 29, fields='above')
    g.w(e, (84, 29))
    g.shunt('C61', 72, 29, fields='right')
    g.lab('EN_1V8', (78, 29))
    # 3.3 V: later still, off at once through D2
    g.res('R13', '100k')
    g.cap('C62', '220n')
    e = g.horiz('R13', 84, 29, fields='above')
    r13 = e
    g.shunt('C62', 92, 29, fields='right')
    g.lab('EN_3V3', (98, 29))
    g.add('D2', 'Device:D_Schottky', 'BAT54XV2', 'Diode_SMD:D_SOD-523', **D_MPN)
    d = g.put('D2', 109.5, 29, 180, fields='below')
    a, k = g.pin(d, 'A'), g.pin(d, 'K')
    g.w(r13, a)
    g.w(k, (114, 29), (114, Y))
    g.note('On: D1 raises EN_1V1 at once. U2\'s PG holds EN_1V8 low until 1.1 V is good, then R12 and C61 charge, then R13 and C62.\n'
           'Off: D2 pulls EN_3V3 down at once, EN_1V8 follows through R12, EN_1V1 last through R11.', 28, 39.5)
    g.callout('KEEP +3V8 ON FOR 0.2 s AFTER CAM_EN GOES LOW\nThe order on the way down needs its supply. If +3V8 vanishes first, '
              'the rails fall together.', 118, 24, 38, 'caution')
    # ---- buck
    g.block(8, 48, 82, 84, '1.1 V BUCK', 'U2: 2.2 MHz, forced PWM. Out = 0.6 V x (1 + R14 / R15) = 1.095 V. An LDO would burn 0.75 W here')
    R = 58
    g.cap('C64', '10u')
    g.cap('C65', '100n')
    g.cap('C63', '22u 6.3V')
    g.cap('C66', '120p')
    g.res('R14', '82k5')
    g.res('R15', '100k')
    g.add('L1', 'Device:L', '470n', 'Inductor_SMD:L_Murata_DFE201610P', 'DFE201610E-R47M=P2', G.MURATA)
    u = g.put('U2', 34, R + 1)
    vin, en, sw, fb, pg = (g.pin(u, q) for q in ('VIN', 'EN', 'SW', 'FB', 'PG'))
    g.w((12, vin[1]), vin)
    g.rail('+3V8', (12, vin[1]))
    g.shunt('C64', 14, vin[1], fields='right')
    g.shunt('C65', 20, vin[1], fields='right')
    g.w((28, en[1]), en)
    g.lab('EN_1V1', (28, en[1]), 'left')
    g.gnd(g.pin(u, 'GND'))
    g.w(sw, (43, sw[1]))
    g.lab('SW_1V1', (39, sw[1]))
    e = g.horiz('L1', 43, sw[1], fields='above')
    g.w(e, (78, sw[1]))
    g.rail('+1V1', (78, sw[1]))
    fbn = g.shunt('R14', 51, sw[1], gnd=False, fields='right')
    g.w(fbn, (51, fbn[1] + 0.5))
    g.gnd(g.vert('R15', 51, fbn[1] + 0.5, fields='right'))
    ce = g.shunt('C66', 57, sw[1], gnd=False, fields='right')
    g.w(ce, (57, fbn[1] + 0.5), (51, fbn[1] + 0.5))
    g.w(fb, (47, fb[1]), (47, fbn[1]), fbn)
    g.w(pg, (41, pg[1]), (41, pg[1] + 9), (43, pg[1] + 9))
    g.lab('EN_1V8', (43, pg[1] + 9))
    g.shunt('C63', 64, sw[1], fields='right')
    g.flag((69, sw[1]))
    g.testpoint('1V1', (73, sw[1]))
    # ---- LDOs
    g.block(86, 48, 158, 65, '1.8 V LDO', 'U3: interface, 6 mA')
    g.block(86, 67, 158, 84, '3.3 V LDO, LOW NOISE', 'U4: 7 uV rms, 0.18 A at most. FB1 keeps U2\'s ripple away from it')
    for ref, y0, en_net, rail, cin, cout, tp in (('U3', 48, 'EN_1V8', '+1V8', 'C67', 'C68', '1V8'), ('U4', 67, 'EN_3V3', '+3.3VA', 'C69', 'C70', '3V3A')):
        u = g.put(ref, 122, y0 + 8)
        vin, en, out = g.pin(u, 'IN'), g.pin(u, 'EN'), g.pin(u, 'OUT')
        g.cap(cin, '1u' if ref == 'U3' else '10u 6.3V')
        g.cap(cout, '1u')
        if ref == 'U4':
            g.add('FB1', 'Device:FerriteBead', '120R 3A', 'Inductor_SMD:L_0603_1608Metric', 'BLM18KG121TN1D', G.MURATA)
            g.rail('+3V8', (92, vin[1]))
            g.w((92, vin[1]), (94, vin[1]))
            e = g.horiz('FB1', 94, vin[1], fields='above')
            g.w(e, vin)
            g.lab('VIN_3V3A', (98, vin[1]))
            g.flag((107, vin[1]))
        else:
            g.rail('+3V8', (92, vin[1]))
            g.w((92, vin[1]), vin)
        g.shunt(cin, 110, vin[1], fields='left')
        g.w((116, en[1]), en)
        g.lab(en_net, (116, en[1]), 'left')
        gnd, pad = g.pin(u, 'GND'), g.pin(u, 'Pad')
        g.w(gnd, (gnd[0], gnd[1] + 1), (pad[0], gnd[1] + 1), pad)
        g.gnd((gnd[0], gnd[1] + 1))
        g.w(out, (150, out[1]))
        g.rail(rail, (150, out[1]))
        g.shunt(cout, 134, out[1], fields='right')
        g.testpoint(tp, (144, out[1]))
    g.testpoint('GND', (142, 80))
    g.w((142, 80), (145, 80))
    g.gnd((145, 80))
    g.flag((145, 80))
    return g


COMMENT = 'Rev 0.1 draft: drawn, placed and routed by script, not ordered.'
OVERVIEW = [
    'Board B of the fusion goggle, one behind each low-light lens. It carries the Sony IMX585 monochrome image sensor on '
    'the front and everything else on the back.',
    '- Four MIPI CSI-2 lanes and a clock to board A, 100 ohm, through one 39 way flex.',
    '- 3.8 V in. A buck makes 1.1 V, two LDOs make 1.8 V and a quiet 3.3 V, switched in the order the sensor asks for.',
    '- The clock, frame sync and line sync come from board A, so both cameras expose at the same instant.',
    '- Requirements and open questions: LL-1, LL-5, docs/low-light.md, docs/boards.md, hw/sensor-board/README.md.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). 6 layers, 1.2 mm, ENIG.',
    G.stackups.note('sensor-board'),
    'Controlled impedance: 100 ohm differential, five pairs (CSI_*) on L4 between L3 and L5.',
    'Switch fabs: python3 hw/fab.py set <profile> ${PROJECTNAME}',
    'Parts on both sides, only the sensor on top. Solder the bottom first: the sensor allows one reflow, 245 C at the glass, and no X-ray.',
    'Do not order without Aaron\'s go-ahead. Lay a sensor on a bare board before one is soldered.',
]
REVISIONS = [['0.1', 'First draft: schematic and layout generated by hw/sensor-board/gen.', '2026-12-22', '${FAB}; draft, not ordered']]


def add_root_sheets(pages):
    """The design sheets' symbols on the root sheet, pages 3 and up."""
    tree = F.read_tree(G.ROOT_SCH)
    ours = {p.filename for p in pages}
    tree[:] = [x for x in tree if not (isinstance(x, list) and x[0] == 'sheet' and F.sheet_props(x)['Sheetfile'][2] in ours)]
    S, Sym = D.S, D.Sym

    def prop(key, value, v):
        return S('property', key, value, S('at', 0, 0, 0), S('show_name', Sym('no')), S('do_not_autoplace', Sym('no')),
                 S('effects', S('font', S('size', 1.27, 1.27)), S('justify', Sym('left'), Sym(v))))

    nodes = []
    for i, p in enumerate(pages):
        nodes.append(S('sheet', S('at', 0, 0), S('size', 10, 10), S('exclude_from_sim', Sym('no')),
                       S('in_bom', Sym('yes')), S('on_board', Sym('yes')), S('dnp', Sym('no')),
                       S('stroke', S('width', 0.1524), S('type', Sym('solid'))), S('fill', S('color', 0, 0, 0, 0)),
                       S('uuid', G.sheet_uuid(p.name)), prop('Sheetname', p.name, 'bottom'), prop('Sheetfile', p.filename, 'top'),
                       S('instances', S('project', G.PROJECT, S('path', '/' + G.ROOT_UUID, S('page', str(i + 3)))))))
    F.append_drawn(tree, nodes)
    with io.open(G.ROOT_SCH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(F.sheet_text(tree))


def front_pages():
    content = {
        '//': 'Written by hw/sensor-board/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/sensor-board/gen/gen_sch.py',
        'comment': COMMENT, 'status': 'DRAFT', 'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW, 'architecture': 'architecture/sensor-board_architecture.py',
        'sheets': {'Image sensor and flex': 'sensor signals, sync and address straps, the flex to board A',
                   'Sensor supplies': 'supply pins of the sensor and their decoupling',
                   'Regulators': '1.1 V buck, 1.8 V and 3.3 V LDOs and the supply order'},
        'ordering': ORDERING,
        'labels': {'J1': ['BOARD A', 'Flex to board A']},
        'positions': 'Outline and holes are mechanical/ecad/sensor-board_* (Onshape v0.3). J1 sits 0.5 mm lower than there.',
        'revisions': REVISIONS,
        'revisions_note': 'Oldest first. The rows are REVISIONS in hw/sensor-board/gen/gen_sch.py.',
    }
    with io.open(os.path.join(shared.BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    X.check()
    pages, warnings = [], []
    for i, build in enumerate((signal_sheet, supply_sheet, power_sheet)):
        p = build(i + 3)
        for w in p.sh.save(quiet=True):
            warnings.append('%s: %s' % (p.filename, w))
        pages.append(p)
    add_root_sheets(pages)
    front_pages()
    print('%d sheets written; %d lint warning%s' % (len(pages), len(warnings), '' if len(warnings) == 1 else 's'))
    for w in warnings:
        print('  lint:', w)


if __name__ == '__main__':
    main()

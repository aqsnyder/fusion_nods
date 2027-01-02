#!/usr/bin/env python3
"""gen_sch: draw the battery board's two design sheets, put them on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/battery-board/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/battery-board

The schematic is this script's output: change the script, not the sheets. Positions are in steps of 2.54 mm. Every
part's uuid comes from its reference, so the board keeps its links when the sheets are drawn again.
"""
import io
import json
import os

import shared

G = shared.gen_sch()                                # the page class of board C's generator, set to this board
TI, MURATA, PANA, WE = G.TI, G.MURATA, G.PANA, G.WE
TOP = G.TOP
G.R_MPN.update({'10R': 'ERJ-2RKF10R0X', '5R1': 'ERJ-2GEJ5R1X', '442R': 'ERJ-2RKF4420X', '909R': 'ERJ-2RKF9090X',
                '2k2': 'ERJ-2RKF2201X', '5k23': 'ERJ-2RKF5231X', '5k76': 'ERJ-2RKF5761X', '30k1': 'ERJ-2RKF3012X',
                '324k': 'ERJ-2RKF3243X', '10M': 'ERJ-2GEJ106X'})
G.C_PART.update({'10n': (G.FP_C, 'GRM155R71E103KA01D'), '47n': (G.FP_C, 'C0402C473K3RACTU', 'KEMET'),
                 '4u7': (G.FP_C6, 'GRM188Z71A475KE15D'), '2u2 25V': (G.FP_C6, 'GRM188Z71E225KE43D'),
                 '10u 25V': (G.FP_C8, 'GRM21BZ71E106KE15L')})
FP_WIRE = 'Connector_Wire:SolderWire-0.5sqmm_1x01_D0.9mm_OD2.1mm'


def tvs(g, ref):
    g.add(ref, 'Device:D_Zener', 'SMF10A', 'Diode_SMD:D_SMF', 'SMF10A', 'Littelfuse',
          fields={'Description': 'TVS, unidirectional, 10 V standoff, 17 V clamp at 11.8 A, SOD-123FL. Pad 1 is the cathode',
                  'Datasheet': 'https://www.littelfuse.com/products/tvs-diodes/surface-mount/smf.aspx'})


# ================================================================ sheet 1: charger and output
TESTPADS = (('+PACK', 'global'), ('+SYS', 'global'), ('+VOUT', 'global'), ('REGN', 'local'), ('GAUGE_SCL', 'global'),
            ('GAUGE_SDA', 'global'), ('GND', 'gnd'))


def charger_sheet(page):
    g = G.Page('Charger and output', 'charger.kicad_sch', page, (
        'USB-C 5 V in, two-cell boost charger with power path,', 'current-limited output to the head unit.'))
    g.add('J1', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C',
          'Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal', 'USB4105-GF-A', 'GCT')
    g.res('R1', '5k1')
    g.res('R2', '5k1')
    g.add('U4', 'Power_Protection:TPD2E2U06DRL', 'TPD2E2U06', 'Package_TO_SOT_SMD:SOT-553', 'TPD2E2U06DRLR', TI)
    tvs(g, 'D1')
    g.cap('C1', '1u 25V')
    g.add('U1', 'Battery_Management:BQ25886RGE', 'BQ25886', None, 'BQ25886RGER', TI)
    g.add('L1', 'Device:L', '1u', 'Inductor_SMD:L_Coilcraft_XAL4020-XXX', 'XAL4020-102MEC', 'Coilcraft')
    g.cap('C2', '10u 25V')
    g.cap('C3', '10u 25V')
    g.cap('C4', '47n')
    g.cap('C5', '4u7')
    g.cap('C6', '100n')
    # no ceramic capacitor longer than 2 mm on a board that may fall (D-117), so seven of 0805 and not four of 1206
    for r in ('C7', 'C8', 'C9', 'C10', 'C24', 'C25', 'C26'):
        g.cap(r, '22u')
    g.res('R3', '5k76')
    g.res('R4', '442R')
    g.add('JP1', 'Jumper:SolderJumper_2_Open', 'bridge: 8.2 V', 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm',
          in_bom=False)
    g.res('R5', '5k23')
    g.res('R6', '30k1')
    g.add('TH2', 'Device:Thermistor_NTC', '10k 103AT-2', 'fn_sensors:Thermistor_Leads_P2.0mm', '103AT-2', 'Semitec',
          fields={'Description': 'NTC bead, 10 k at 25 C, B 3435 K, taped to a cell'})
    g.res('R7', '2k2')
    g.add('D3', 'Device:LED', 'red', 'LED_SMD:LED_0603_1608Metric', '150060RS75000', WE)
    g.add('U3', 'fn_power_management:TPS259571DSG', 'TPS259571', None, 'TPS259571DSGR', TI)
    g.cap('C11', '1u 25V')
    g.res('R8', '324k')
    g.res('R9', '100k')
    g.res('R10', '909R')
    g.cap('C12', '10n')
    g.cap('C13', '1u 25V')
    tvs(g, 'D2')
    g.add('J2', 'Connector_Generic_MountingPin:Conn_01x06_MountingPin', 'HEAD UNIT',
          'fn_connectors:Molex_Pico-EZmate_78171-0006', '78171-5006', 'Molex',
          fields={'Description': '6 way 1.2 mm receptacle, 1.65 mm mated height, -40 to 105 C. Takes the plug of the battery socket\'s wires',
                  'Datasheet': 'https://www.molex.com/en-us/products/part-detail/781715006'})
    for r in ('R11', 'R12', 'R13', 'R14'):
        g.res(r, '100R')
    g.add('U5', 'Power_Protection:TPD2E2U06DRL', 'TPD2E2U06', 'Package_TO_SOT_SMD:SOT-553', 'TPD2E2U06DRLR', TI)

    # ---- USB-C
    g.block(8, TOP, 48, 60, 'USB-C INPUT', 'J1: 5 V only, up to 2.5 A. D+ and D- only tell U1 what kind of charger it is')
    j = g.put('J1', 17, 32)
    vb = g.pin(j, 'A4')
    g.w(vb, (45, vb[1]))
    g.rail('VBUS', (45, vb[1]))
    g.flag((29, vb[1]))
    cc1, cc2 = g.pin(j, 'A5'), g.pin(j, 'B5')
    g.w(cc2, (32, cc2[1]), (32, cc2[1] + 0.5))
    g.gnd(g.vert('R2', 32, cc2[1] + 0.5))
    g.w(cc1, (36, cc1[1]), (36, cc1[1] + 0.5))
    g.gnd(g.vert('R1', 36, cc1[1] + 0.5))
    for a, b, name in (('A7', 'B7', 'USB_D_N'), ('A6', 'B6', 'USB_D_P')):
        p, q = g.pin(j, a), g.pin(j, b)
        top, bot = (p, q) if p[1] < q[1] else (q, p)
        # the two rows of one signal are joined next to the socket
        g.w(bot, (bot[0] + 1, bot[1]), (bot[0] + 1, top[1]))
        g.w(top, (top[0] + 2, top[1]))
        g.lab(name, (top[0] + 2, top[1]))
    g.nc(g.pin(j, 'A8'))
    g.nc(g.pin(j, 'B8'))
    g.gnd(g.pin(j, 'A1'))
    g.gnd(g.pin(j, 'SH'))
    sh = g.pin(j, 'SH')
    g.w(sh, (sh[0] - 2, sh[1]))
    g.flag((sh[0] - 2, sh[1]))
    g.w((40, vb[1]), (40, vb[1] + 0.5))
    d = g.put('D1', 40, vb[1] + 2, 270, fields='right')
    g.gnd(g.pin(d, '2'))
    u4 = g.put('U4', 32, 50, fields='above')
    for k, name in (('3', 'USB_D_N'), ('5', 'USB_D_P')):
        p = g.pin(u4, k)
        g.w(p, (p[0] - 3, p[1]))
        g.lab(name, (p[0] - 3, p[1]), 'left')
    g.nc(g.pin(u4, '1'))
    g.nc(g.pin(u4, '2'))
    g.gnd(g.pin(u4, '4'))
    g.note('U4: next to J1. No supply pin, so a wrong 9 V to 20 V\ncharger cannot reach it. D1 clamps VBUS at 17 V; U1\n'
           'stands 20 V and stops above 6.2 V.', 10, 54.5)

    # ---- charger
    g.block(50, TOP, 116, 60, 'TWO-CELL BOOST CHARGER WITH POWER PATH',
            'U1 is set by resistors alone: 8.4 V, 1.5 A, 2.5 A from USB. No software can raise its limits')
    u = g.put('U1', 78, 36, fields='tl')
    P = {k: g.pin(u, k) for k in ('VBUS', 'D+', 'D-', '~{CE}', 'OTG', 'ICHGSET', 'VSET', 'ILIM', 'STAT', '~{PG}', '21',
                                  '17', 'BTST', '15', '13', 'REGN', 'TS')}
    v = P['VBUS']
    g.w((55, v[1]), v)
    g.rail('VBUS', (55, v[1]))
    g.shunt('C1', 59, v[1])
    for k, name in (('D+', 'USB_D_P'), ('D-', 'USB_D_N')):
        g.w(P[k], (P[k][0] - 3, P[k][1]))
        g.lab(name, (P[k][0] - 3, P[k][1]), 'left')
    ce, otg = P['~{CE}'], P['OTG']
    g.w(otg, (71, otg[1]), (71, ce[1]))
    g.w(ce, (71, ce[1]))
    g.w((71, ce[1]), (69, ce[1]), (69, ce[1] + 0.5))
    g.gnd((69, ce[1] + 0.5))
    for ref, k, x in (('R3', 'ICHGSET', 56), ('JP1', 'VSET', 62), ('R4', 'ILIM', 70)):
        p = P[k]
        g.w(p, (x, p[1]), (x, 45))
        if ref == 'JP1':
            jp = g.put('JP1', x, 47, 270, fields='right')
            g.w((x, 45), g.pin(jp, '1'))
            g.gnd(g.pin(jp, '2'))
        else:
            g.gnd(g.vert(ref, x, 45))
    g.gnd(g.pin(u, 'GND'))
    # right side
    st = P['STAT']
    g.w(st, (84, st[1]))
    g.lab('CHG_STAT_N', (84, st[1]))
    g.nc(P['~{PG}'])
    pm, sw, bt, sy, ba, rg, ts = (P[k] for k in ('21', '17', 'BTST', '15', '13', 'REGN', 'TS'))
    g.w(pm, (104, pm[1]))
    g.lab('PMID', (95, pm[1]))
    g.shunt('C2', 98, pm[1])
    g.shunt('C3', 104, pm[1])
    # the inductor stands between the PMID and SW rows
    le = g.shunt('L1', 91, pm[1], gnd=False)
    g.w(le, (88, le[1]), (88, sw[1]), sw)
    g.lab('CHG_SW', (83, sw[1]))
    g.flag((87, sw[1]))
    g.w(bt, (83, bt[1]))
    e = g.horiz('C4', 83, bt[1], fields='split')
    g.w(e, (88, e[1]), (88, le[1]))
    g.w(sy, (112, sy[1]))
    g.gl('+SYS', (112, sy[1]), 'right', 'output')
    for i, r in enumerate(('C6', 'C7', 'C8', 'C9', 'C24', 'C25')):
        g.shunt(r, 90 + 4 * i, sy[1])
    g.w(ba, (86, ba[1]), (86, 43.5), (112, 43.5))
    g.gl('+PACK', (112, 43.5), 'right')
    g.shunt('C10', 100, 43.5)
    g.shunt('C26', 105.5, 43.5)
    g.w(rg, (84, rg[1]), (84, 49), (108, 49))
    g.lab('REGN', (88, 49))
    g.shunt('C5', 104, 49)
    mid = g.shunt('R5', 95, 49, gnd=False)
    g.w(ts, (82.5, ts[1]), (82.5, mid[1]), mid)
    g.lab('CHG_TS', (83, mid[1]))
    g.w(mid, (95, 53.5))
    g.gnd(g.vert('R6', 95, 53.5))
    g.w((95, 53), (100, 53), (100, 53.5))
    g.gnd(g.vert('TH2', 100, 53.5))
    g.w((108, 49), (108, 49.5))
    e = g.vert('R7', 108, 49.5)
    d = g.put('D3', 108, e[1] + 1.5, 90, 'y', fields='right')
    k = g.pin(d, 'K')
    g.w(k, (108, k[1] + 1), (109, k[1] + 1))
    g.lab('CHG_STAT_N', (109, k[1] + 1))

    # ---- output
    g.block(118, TOP, 160, 60, 'OUTPUT TO THE HEAD UNIT', 'U3: 2.2 A limit, slow turn-on, off below 5.3 V whatever the gauge does')
    u = g.put('U3', 139, 30)
    i, en, dv, out, fl, il = (g.pin(u, k) for k in ('3', 'EN/UVLO', 'dVdt', 'OUT', '~{FLT}', 'ILM'))
    g.w((122, i[1]), i)
    g.gl('+SYS', (122, i[1]), 'left', 'input')
    g.shunt('C11', 123, i[1])
    mid = g.shunt('R8', 130.5, i[1], gnd=False, fields='left')
    g.w(mid, (130.5, 33))
    g.gnd(g.vert('R9', 130.5, 33, fields='left'))
    g.w(en, (133, en[1]), (133, 32), (130.5, 32))
    g.w((130.5, 32.5), (129.5, 32.5))
    g.lab('OUT_EN', (129.5, 32.5), 'left')
    g.w(dv, (134, dv[1]), (134, 36))
    g.gnd(g.vert('C12', 134, 36))
    g.gnd(g.pin(u, 'GND'))
    g.nc(fl)
    g.w(il, (144, il[1]), (144, 34))
    g.gnd(g.vert('R10', 144, 34))
    g.w(out, (158, out[1]))
    g.gl('+VOUT', (158, out[1]), 'up', 'output')
    g.shunt('C13', 147, out[1])
    g.w((153, out[1]), (153, out[1] + 0.5))
    d = g.put('D2', 153, out[1] + 2, 270, fields='right')
    g.gnd(g.pin(d, '2'))
    j = g.put('J2', 153, 46, fields='above')
    p = [g.pin(j, str(n)) for n in range(1, 7)]
    x = p[0][0]
    g.w(p[0], (x - 2, p[0][1]))
    g.w(p[1], (x - 2, p[1][1]), (x - 2, p[0][1]))
    g.w((x - 2, p[0][1]), (x - 4, p[0][1]))
    g.gl('+VOUT', (x - 4, p[0][1]), 'left', 'input')
    g.w(p[2], (x - 2, p[2][1]), (x - 2, p[3][1]))
    g.w(p[3], (x - 2, p[3][1]))
    g.w((x - 2, p[2][1]), (x - 6, p[2][1]), (x - 6, p[2][1] + 0.5))
    g.gnd((x - 6, p[2][1] + 0.5))
    mp = g.pin(j, 'MP')
    g.gnd(mp)
    # gauge bus: series resistor, clamp, series resistor
    for n, (net, r1, r2, y) in enumerate((('GAUGE_SCL', 'R11', 'R12', 50.5), ('GAUGE_SDA', 'R13', 'R14', 54.5))):
        q = p[4 + n]
        lab = ('HEAD_SCL', 'HEAD_SDA')[n]
        g.w(q, (x - 1, q[1]))
        g.lab(lab, (x - 1, q[1]), 'left')
        g.w((125, y), (127, y))
        g.gl(net, (125, y), 'left')
        e = g.horiz(r1, 127, y, fields='above')
        g.w(e, (135, y))
        g.lab(('BUS_SCL', 'BUS_SDA')[n], (131, y))
        e = g.horiz(r2, 135, y, fields='above')
        g.w(e, (140, y))
        g.lab(lab, (140, y))
    u5 = g.put('U5', 154, 56, fields='above')
    for k, name in (('3', 'BUS_SCL'), ('5', 'BUS_SDA')):
        a = g.pin(u5, k)
        g.w(a, (a[0] - 1, a[1]))
        g.lab(name, (a[0] - 1, a[1]), 'left')
    g.nc(g.pin(u5, '1'))
    g.nc(g.pin(u5, '2'))
    g.gnd(g.pin(u5, '4'))

    # ---- test pads
    g.block(8, 74, 116, 86, 'TEST PADS', 'Bare 1 mm pads on the bottom, for bring-up and for setting up U2 without a cable in J2')
    for i, (net, kind) in enumerate(TESTPADS):
        x = 14 + 12 * i
        g.testpoint(net, (x, 81))
        g.w((x, 81), (x, 82.5)) if kind == 'gnd' else g.w((x, 81), (x, 82.5), (x + 1, 82.5))
        if kind == 'gnd':
            g.gnd((x, 82.5))
        elif kind == 'global':
            g.gl(net, (x + 1, 82.5))
        else:
            g.lab(net, (x + 1, 82.5))

    g.callout('CHARGE SETTINGS\n'
              'R3: 3810 ohm per ampere, so 5.76 k is 1.5 A: four cells in about 8 h, with U1 cooled by the soft pad under the board. JP1 open: 8.40 V. '
              'JP1 bridged: 8.20 V, about 10 % less run time and a longer cell life. R4: 1110 / 442 = 2.51 A from USB, less when D+ and D- '
              'show a 500 mA port. TH2: no charge below 0 C or above 60 C, 0.3 A below 10 C, 8.0 V above 45 C.',
              8, 64, 50, 'info')
    g.callout('OUTPUT SETTINGS\n'
              'R10: 2000 / 909 + 0.04 = 2.24 A. R8, R9: on above 5.1 V, off below 4.7 V. The goggle stops before, at 5.4 V, '
              'and U2 at 2.6 V per cell. C12: 4.2 V/ms, so '
              '100 uF in the head unit draws 0.4 A at switch-on. J2: two contacts each way.',
              61, 64, 46, 'info')
    g.callout('LAYOUT: BOOST HOT LOOP\n'
              'The loop is SYS pins, C6, ground, GND pins of U1. C6 and C7 sit at the SYS pins with vias straight into the '
              'ground plane (battery-board.physics.toml). C24 and C25 have no room there and stand at U3.', 110, 64, 46, 'layout')
    return g


# ================================================================ sheet 2: cells, gauge, protection
def cells_sheet(page):
    g = G.Page('Cells and protection', 'cells.kicad_sch', page, (
        'Two pairs of 21700 cells in series, fuse, protection', 'FETs, gauge with balancing.'))
    for i, (v, what) in enumerate((('CELL +', 'top cell +'), ('MID', 'between the cells'), ('CELL -', 'bottom cell -')), 1):
        g.add('W%d' % i, 'Connector_Generic:Conn_01x01', v, FP_WIRE, in_bom=False,
              fields={'Description': 'Wire pad, %s' % what})
    g.add('F1', 'Device:Fuse', '5A', 'fn_protection:Littelfuse_NANO2_451_453', '0451005.MRL', 'Littelfuse',
          fields={'Description': 'Fuse, 5 A very fast, breaks 300 A at 32 V DC, 12.5 mOhm'})
    for q in ('Q1', 'Q2'):
        g.add(q, 'Transistor_FET:CSD17577Q3A', 'CSD17577Q3A', None, 'CSD17577Q3A', TI)
    g.add('U2', 'fn_power_management:BQ28Z610DRZ', 'BQ28Z610-R1', None, 'BQ28Z610DRZR-R1', TI)
    for ref, v in (('R15', '10M'), ('R16', '10M'), ('R17', '5k1'), ('R18', '5k1'), ('R19', '10R'), ('R20', '5R1'),
                   ('R21', '100R'), ('R22', '100R'), ('R23', '100R')):
        g.res(ref, v)
    g.add('R24', 'Device:R', '3m', 'fn_passives:R_1206_Vishay_WSLP_2m-5m9', 'WSLP12063L000FEA', 'Vishay Dale',
          fields={'Description': 'Current sense, 3 mOhm, 1 %, 150 ppm/K, 1 W, 1206, -65 to 170 C',
                  'Datasheet': 'https://www.vishay.com/docs/30122/wslp.pdf'})
    for c in ('C14', 'C15', 'C16', 'C17', 'C18', 'C19', 'C20', 'C21'):
        g.cap(c, '100n')
    g.cap('C22', '2u2 25V')
    g.cap('C23', '1u 25V')
    g.add('TH1', 'Device:Thermistor_NTC', '10k 103AT-2', 'fn_sensors:Thermistor_Leads_P2.0mm', '103AT-2', 'Semitec',
          fields={'Description': 'NTC bead, 10 k at 25 C, B 3435 K, taped to a cell'})
    for i in (1, 2):
        g.add('H%d' % i, 'Mechanical:MountingHole', 'M2', 'MountingHole:MountingHole_2.2mm_M2', in_bom=False)
    g.add('H3', 'Mechanical:MountingHole', 'M1.6', 'fn_mechanicals_misc:MountingHole_1.7mm_M1.6', in_bom=False)
    for i in (1, 2, 3):
        g.add('FID%d' % i, 'Mechanical:Fiducial', 'Fiducial', 'Fiducial:Fiducial_1mm_Mask2mm', in_bom=False)

    # ---- power path along the top
    g.block(8, TOP, 118, 43, 'CELLS, FUSE AND PROTECTION FETS',
            'Q1 blocks charge, Q2 blocks discharge. Both stay off until U2 is set up (FET_EN = 0 as shipped)')
    Y = 25
    for ref, y in (('W1', Y), ('W2', 32), ('W3', 39)):
        g.put(ref, 12, y, 180, fields='above')
    g.w((14, Y), (23, Y))
    g.w((16, Y), (16, Y + 1.5), (17, Y + 1.5))
    g.gl('+CELL', (17, Y + 1.5))
    g.w((14, 32), (17, 32))
    g.gl('CELL_MID', (17, 32))
    g.w((14, 39), (17, 39))
    g.gl('CELL_NEG', (17, 39))
    g.put('F1', 24.5, Y, 90, fields='above')
    q1 = g.put('Q1', 40, Y + 1, 90, 'y', fields='above')
    q2 = g.put('Q2', 60, Y + 1, 90, fields='above')
    g.w((26, Y), g.pin(q1, 'S'))
    g.lab('+FUSED', (30.5, Y))
    g.w(g.pin(q1, 'D'), g.pin(q2, 'D'))
    g.lab('FET_DRAIN', (47, Y))
    g.w(g.pin(q2, 'S'), (104, Y))
    g.gl('+PACK', (104, Y), 'right')
    for q, r_gate, r_off, x, net in ((q1, 'R17', 'R15', 34, 'GATE_CHG'), (q2, 'R18', 'R16', 67, 'GATE_DSG')):
        gx, gy = g.pin(q, 'G')
        e = g.shunt(r_off, x, Y, gnd=False)
        g.w(e, (x, 31), (gx, 31), (gx, gy))
        e = g.vert(r_gate, gx, 32)
        g.w((gx, 31), (gx, 32))
        g.w(e, (gx, 37), (gx + 1, 37))
        g.lab(net, (gx + 1, 37))
    # two capacitors in series across the FET pair, and across the pack
    g.w((30, Y), (30, 21), (46, 21))
    e = g.horiz('C14', 46, 21, fields='above')
    g.w(e, (51, 21))
    e = g.horiz('C15', 51, 21, fields='above')
    g.w(e, (72, 21), (72, Y))
    e = g.shunt('C16', 80, Y, gnd=False)
    g.w(e, (80, e[1] + 0.5))
    g.gnd(g.vert('C17', 80, e[1] + 0.5))
    e = g.shunt('R19', 90, Y, gnd=False)
    g.w(e, (90, e[1] + 1), (91, e[1] + 1))
    g.lab('GAUGE_PACK', (91, e[1] + 1))
    g.note('C14 to C17: two in series, so one\nshorted capacitor does not short\nthe FETs or the pack.', 90, 34)

    # ---- gauge
    g.block(8, 46, 118, 86, 'GAUGE, PROTECTOR AND CELL BALANCING',
            'U2 sits on the cells\' side of the sense resistor R24: its ground is CELL_NEG, not GND')
    u = g.put('U2', 62, 64)
    P = {k: g.pin(u, k) for k in ('SCL', 'SDA', 'TS1', 'SRN', 'SRP', 'PACK', 'DSG', 'CHG', 'PBI', 'VC2', 'VC1', 'VSS')}
    for k, shape in (('SCL', 'input'), ('SDA', 'bidirectional')):
        g.w(P[k], (P[k][0] - 3, P[k][1]))
        g.gl('GAUGE_' + k, (P[k][0] - 3, P[k][1]), 'left', shape)
    for k, n in (('PACK', 'GAUGE_PACK'), ('DSG', 'GATE_DSG'), ('CHG', 'GATE_CHG')):
        g.w(P[k], (P[k][0] + 2, P[k][1]))
        g.lab(n, (P[k][0] + 2, P[k][1]))
    ts = P['TS1']
    g.w(ts, (ts[0] - 3, ts[1]))
    g.lab('GAUGE_TS', (ts[0] - 3, ts[1]), 'left')
    NEG = 81
    # sense resistor in the cells' negative lead, and its filter
    g.w((12, NEG), (14, NEG))
    e = g.horiz('R24', 14, NEG, fields='below')
    g.w(e, (108, NEG))
    g.gnd((12, NEG))
    srn, srp = P['SRN'], P['SRP']
    g.w((12, NEG), (12, srn[1]), (30, srn[1]))
    e = g.horiz('R22', 30, srn[1], fields='above')
    g.w(e, srn)
    g.w(srp, (55, srp[1]), (55, 72), (33, 72))
    g.horiz('R23', 30, 72, fields='above')
    g.w((30, 72), (24, 72), (24, NEG))
    e = g.shunt('C19', 47, srn[1], gnd=False)
    g.w(e, (47, 72))
    e = g.shunt('C18', 41, srn[1], gnd=False)
    g.w(e, (39, e[1]))
    g.gl('CELL_NEG', (39, e[1]), 'left')
    e = g.shunt('C21', 51, 72, gnd=False)
    g.w(e, (51, NEG))
    g.w(P['VSS'], (P['VSS'][0], NEG))
    g.w((36, NEG), (36, NEG + 1), (37, NEG + 1))
    g.gl('CELL_NEG', (37, NEG + 1))
    g.flag((30, NEG))
    # cell taps
    vc2, vc1, pbi = P['VC2'], P['VC1'], P['PBI']
    g.w(vc1, (69, vc1[1]), (69, 73), (86, 73))
    e = g.horiz('R21', 86, 73, fields='above')
    g.w(e, (91, 73))
    g.gl('CELL_MID', (91, 73), 'right', 'input')
    g.w(vc2, (86, vc2[1]))
    e = g.horiz('R20', 86, vc2[1], fields='below')
    g.w(e, (91, vc2[1]))
    g.gl('+CELL', (91, vc2[1]), 'right', 'input')
    g.flag((82, vc2[1]), 'down')
    e = g.shunt('C23', 74, vc2[1], gnd=False)
    g.w(e, (74, 73))
    e = g.shunt('C20', 79, 73, gnd=False)
    g.w(e, (79, NEG))
    g.w(pbi, (102, pbi[1]))
    e = g.shunt('C22', 102, pbi[1], gnd=False)
    g.w(e, (102, NEG))
    g.w((108, 61), (108, 62))
    g.lab('GAUGE_TS', (108, 61), 'right')
    e = g.vert('TH1', 108, 62)
    g.w(e, (108, NEG))

    # ---- mechanical parts
    g.block(122, TOP, 160, 43, 'MOUNTING AND FIDUCIALS', 'Screws into the posts of the battery tray. H3 keeps the board from bending in a fall')
    for i in (1, 2, 3):
        g.put('H%d' % i, 130 + 10 * (i - 1), 25, fields='below')
    for i in (1, 2, 3):
        g.put('FID%d' % i, 130 + 10 * (i - 1), 34, fields='below')

    g.callout('CRITICAL: WIRE THE CELLS IN THIS ORDER\n'
              'Four new cells of one batch, within 20 mV of each other before two are joined side by side. Cells and board are in the tray by then: '
              'solder from the front, W3 (CELL -) first, then W2 (MID), then W1 (CELL +). Take them off in the reverse order. The cells can deliver '
              'over 200 A into a slip of the iron: tape the open tabs.', 122, 46, 37, 'critical')
    g.callout('BRING-UP: THE PACK IS OFF UNTIL U2 IS SET UP\n'
              'TI\'s own limits don\'t fit these cells. Begin with a supply in place of the cells. Put 5 V into J1 once to '
              'wake U2, connect a Raspberry Pi to TP5, TP6 and TP7, and run gauge/gauge.py write, then calibrate. The settings with their reasons are in '
              'gauge/settings.csv, the steps in hw/battery-board/README.md.', 122, 62, 37, 'bringup')
    return g


COMMENT = 'Rev 0.1 draft: drawn and placed by script, not ordered. Protection settings must be loaded into U2 before use.'
OVERVIEW = [
    'Board E of the fusion goggle: it sits under the four 21700 cells of the pack at the back of the helmet, charges them '
    'from USB-C, protects and balances them, counts their charge and feeds the head unit through the battery cable.',
    '- Charge: U1 (BQ25886) boosts 5 V to 8.4 V at 1.5 A and runs the head unit from USB at the same time.',
    '- Protection: fuse F1, FETs Q1 and Q2 under the gauge U2 (BQ28Z610-R1), which also balances the cells.',
    '- Output: U3 (TPS259571) limits the cable to 2.2 A and cuts off below 5.3 V without any firmware.',
    '- Requirements PWR-1, PWR-2 and PWR-4. Notes: docs/power.md, hw/battery-board/README.md.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). 4 layers, 1.2 mm, ENIG.',
    G.stackups.note('battery-board'),
    'Switch fabs: python3 hw/fab.py set <profile> ${PROJECTNAME}',
    'Parts on both sides. U1 to U3, Q1 and Q2 have pads under the body: stencil and hot air or an oven.',
    'By hand after assembly, from the front: cell wires W1 to W3, thermistors TH1 and TH2.',
    "Do not order without Aaron's go-ahead.",
]
REVISIONS = [['0.1', 'First draft: schematic and layout generated by hw/battery-board/gen.', '2026-12-22',
              '${FAB}; draft, not ordered']]


def front_pages():
    content = {
        '//': 'Written by hw/battery-board/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/battery-board/gen/gen_sch.py',
        'comment': COMMENT,
        'status': 'DRAFT',
        'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW, 'architecture': 'architecture/battery-board_architecture.py',
        'sheets': {'Charger and output': 'USB-C, boost charger with power path, eFuse, head-unit connector',
                   'Cells and protection': 'cell wires, fuse, FETs, gauge, balancing, thermistor'},
        'ordering': ORDERING,
        'labels': {'J1': ['USB-C', 'USB-C: charging, 5 V'],
                   'J2': ['HEAD UNIT', 'To the battery socket'],
                   'W1': ['CELL +', 'Cells, positive'], 'W2': ['MID', 'Cells, middle'],
                   'W3': ['CELL -', 'Cells, negative']},
        'positions': 'Outline, holes, USB-C and cable positions from mechanical/ecad/battery-board_interface.json.',
        'revisions': REVISIONS,
        'revisions_note': 'Oldest first. The rows are REVISIONS in hw/battery-board/gen/gen_sch.py.',
    }
    with io.open(os.path.join(shared.BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    pages, n = [], 0
    for i, build in enumerate((charger_sheet, cells_sheet)):
        p = build(i + 3)
        for w in p.sh.save(quiet=True):
            print('  lint: %s: %s' % (p.filename, w))
            n += 1
        pages.append(p)
    G.add_root_sheets(pages)
    front_pages()
    print('%d sheets written; %d lint warnings' % (len(pages), n))


if __name__ == '__main__':
    main()

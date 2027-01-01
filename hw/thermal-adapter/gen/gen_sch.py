#!/usr/bin/env python3
"""gen_sch: draw the thermal adapter's three design sheets, put them on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/thermal-adapter/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/thermal-adapter

The schematic is this script's output: change the script (or gen/design.py for a pin assignment), not the
sheets. Sheets: power.kicad_sch, boson.kicad_sch, host.kicad_sch. Every part's uuid comes from its reference,
so the board keeps its links when the sheets are drawn again.

Units: positions are in steps of 2.54 mm ("u"), half steps allowed, so everything lands on the 1.27 mm grid.
"""
import io
import json
import os
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.normpath(os.path.join(HERE, '..'))
HW = os.path.normpath(os.path.join(BOARD, '..'))
sys.path.insert(0, os.path.join(HW, 'tools'))
sys.path.insert(0, HERE)
import frontpages as F  # noqa: E402
import schdraw as D  # noqa: E402
import stackups  # noqa: E402
import design as X  # noqa: E402

PROJECT = 'thermal-adapter'
LIB = os.path.join(HW, 'lib', 'lib_sym')
ROOT_SCH = os.path.join(BOARD, PROJECT + '.kicad_sch')
ROOT_UUID = re.search(r'\(uuid "([^"]+)"\)', open(ROOT_SCH, encoding='utf-8').read()).group(1)
NS = uuid.UUID('0d6f6c1e-3b55-4c0e-8a57-3f0b6f1c7a11')
PAPER = 'A3'
U = 2.54
TOP = 15                                # first row under the page heading (frontpages.CLEAR_TOP is 35.56 mm)

PANA, MURATA, TI, WE = 'Panasonic', 'Murata', 'Texas Instruments', 'Wurth Elektronik'
FP_R, FP_C = 'Resistor_SMD:R_0402_1005Metric', 'Capacitor_SMD:C_0402_1005Metric'
FP_C6, FP_C8 = 'Capacitor_SMD:C_0603_1608Metric', 'Capacitor_SMD:C_0805_2012Metric'
FP_TP = 'fn_mechanicals_misc:TestPoint_Pad_D1.0mm_NoSilk'
FP_SJ = 'Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm'
# Panasonic where no maker is named: their 49.9 kohm of 0.1 % is sold out until April 2027
R_MPN = {'0R': 'ERJ-2GE0R00X', '33R': 'ERJ-2RKF33R0X', '100R': 'ERJ-2RKF1000X', '1k': 'ERJ-2RKF1001X',
         '5k1': 'ERJ-2RKF5101X', '10k': 'ERJ-2RKF1002X', '56k': 'ERJ-2RKF5602X', '100k': 'ERJ-2RKF1003X',
         '10k7 0.1%': 'ERA-2AEB1072X', '49k9 0.1%': ('RG1005P-4992-B-T5', 'Susumu')}
C_PART = {                                      # value -> (footprint, part), and its maker if that isn't Murata
    '120p': (FP_C, 'GRM1555C1H121JA01D'), '220p': (FP_C, 'GRM1555C1H221JA01D'), '1n': (FP_C, 'GRM1555C1H102JA01D'),
    '100n': (FP_C, 'GRM155R71C104KA88D'), '1u': (FP_C, 'GRM155Z71A105KE01D'),
    '1u 25V': (FP_C6, 'C0603C105K3RACTU', 'KEMET'), '10u': (FP_C6, 'GRM188C81C106MA73D'),
    '22u': (FP_C8, 'GRM21BC81C226ME44L'),
}


def sheet_uuid(name):
    return str(uuid.uuid5(NS, 'sheet:' + name))


def m(v):
    return round(v * U, 4)


def pt(p):
    return (m(p[0]), m(p[1]))


class Page:
    """One design sheet. Coordinates in u (2.54 mm)."""

    def __init__(self, name, filename, page, comments=()):
        self.name, self.filename = name, filename
        self.sh = D.Sheet.new(os.path.join(BOARD, filename), sheet_uuid(name), PROJECT,
                              '/%s/%s' % (ROOT_UUID, sheet_uuid(name)), page=page, paper=PAPER, title=name,
                              lib_dir=LIB)
        tb = self.sh._head('title_block')
        for i, line in enumerate(comments[:4]):
            tb.append(D.S('comment', i + 1, line))
        self.tp = 0

    # ---- parts
    def add(self, ref, lib_id, value, footprint, mpn='', mfr='', **kw):
        fields = dict(kw.pop('fields', {}))
        if mpn:
            fields.update(MPN=mpn, Manufacturer=mfr)
        self.sh.add_symbol(ref, lib_id, value, footprint, fields,
                           uuid=str(uuid.uuid5(NS, 'sym:%s:%d' % (ref, kw.get('unit', 1)))), **kw)

    def put(self, ref, x, y, rot=0, mirror=None, **kw):
        return self.sh.place(ref, m(x), m(y), rot, mirror, **kw)

    def res(self, ref, value, **kw):
        mpn = R_MPN[value]
        self.add(ref, 'Device:R', value, FP_R, *(mpn if isinstance(mpn, tuple) else (mpn, PANA)), **kw)

    def cap(self, ref, value, **kw):
        fp, mpn, maker = (C_PART[value] + (MURATA,))[:3]
        self.add(ref, 'Device:C', value, fp, mpn, maker, **kw)

    def vert(self, ref, x, ytop, **kw):
        """A two pin part standing up with pin 1 at (x, ytop). Returns its lower end (x, ytop + 3)."""
        self.put(ref, x, ytop + 1.5, **kw)
        return (x, ytop + 3)

    def horiz(self, ref, xleft, y, **kw):
        """A two pin part lying down with pin 1 at (xleft, y). Returns its right end (xleft + 3, y)."""
        self.put(ref, xleft + 1.5, y, 90, **kw)
        return (xleft + 3, y)

    def shunt(self, ref, x, yrail, gnd=True, **kw):
        """A two pin part from a rail (a wire along row yrail) down to ground. Returns its lower end."""
        self.w((x, yrail), (x, yrail + 0.5))
        end = self.vert(ref, x, yrail + 0.5, **kw)
        if gnd:
            self.gnd(end)
        return end

    def testpoint(self, net_text, at):
        """A bare 1 mm pad on the net at `at` (the pad's symbol stands on the wire)."""
        TP_COUNT[0] += 1
        ref = 'TP%d' % TP_COUNT[0]
        self.add(ref, 'Connector:TestPoint', net_text, FP_TP, in_bom=False)
        return self.sh.place(ref, m(at[0]), m(at[1]), fields='above', ref_at=None)

    # ---- drawing
    def w(self, *pts):
        return self.sh.wire(*[pt(p) for p in pts])

    def gnd(self, at):
        return self.sh.power('GND', pt(at))

    def pwr(self, name, at, direction=None):
        return self.sh.power(name, pt(at), direction)

    def rail(self, name, at):
        """A rail symbol one step above a wire end."""
        self.w(at, (at[0], at[1] - 1))
        return self.pwr(name, (at[0], at[1] - 1))

    def flag(self, at, direction='up'):
        return self.sh.flag(pt(at), direction)

    def gl(self, name, at, side='right', shape='bidirectional'):
        return self.sh.glabel(name, pt(at), side, shape)

    def lab(self, name, at, side='right'):
        return self.sh.label(name, pt(at), side)

    def nc(self, at):
        self.sh.nc(pt(at))

    def block(self, x0, y0, x1, y1, title, sub=None):
        self.sh.block(m(x0), m(y0), m(x1), m(y1), title, sub)

    def note(self, s, x, y, **kw):
        self.sh.note(s, m(x), m(y), **kw)

    def callout(self, s, x, y, w, kind):
        text = wrap(s, m(w) - 2.0)
        self.sh.callout(text, m(x), m(y), m(w), box_height(text), kind)

    def pin(self, part, key):
        p = part.pin(key)
        return (p[0] / U, p[1] / U)


def wrap(text, width, size=1.27):
    """Break the paragraphs of a boxed note so that they fit `width` mm."""
    out = []
    for para in text.split('\n'):
        line = ''
        for word in para.split(' '):
            trial = (line + ' ' + word).strip()
            if line and D.text_width(trial, size) > width:
                out.append(line)
                line = word
            else:
                line = trial
        out.append(line)
    return '\n'.join(out)


def box_height(text, size=1.27):
    return round(text.count('\n') * size * 1.62 + size * 1.62 + 2.6, 2)


TP_COUNT = [0]


# ================================================================ sheet 1: Power
def power_sheet(page):
    g = Page('Power', 'power.kicad_sch', page, (
        '5 V in from USB-C or the host, eFuse, 3.3 V buck,', 'core switch with a controlled rise, 1.8 V I/O rail.'))
    # ---- parts
    g.add('J3', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C',
          'Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal', 'USB4105-GF-A', 'GCT')
    g.res('R1', '5k1')
    g.res('R2', '5k1')
    g.cap('C1', '1u 25V')
    g.add('U5', 'Power_Protection:USBLC6-2SC6', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 'USBLC6-2SC6',
          'STMicroelectronics')
    g.add('JP1', 'Jumper:Jumper_3_Open', '5V: USB / HOST', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
          '61300311121', WE, fields={'Description': '1 x 3 pin header, 2.54 mm, with a shunt: 1-2 USB-C, 2-3 host'})
    g.cap('C2', '1u 25V')
    g.res('R3', '100k')
    g.res('R4', '100k')
    g.res('R5', '56k')
    g.res('R6', '100k')
    g.add('U4', 'fn_power_management:TPS25200DRV', 'TPS25200', 'Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm',
          'TPS25200DRVR', TI)
    g.cap('C3', '10u')
    g.add('U1', 'fn_power_management:TPS62826ADMQ', 'TPS62826A',
          'fn_power_management:Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm', 'TPS62826ADMQR', TI)
    g.cap('C4', '10u')
    g.cap('C5', '22u')
    g.add('L1', 'Device:L', '470n', 'Inductor_SMD:L_Murata_DFE201610P', 'DFE201610E-R47M=P2', MURATA)
    g.res('R7', '49k9 0.1%')
    g.res('R8', '10k7 0.1%')
    g.cap('C6', '1n')
    g.cap('C7', '22u')
    g.cap('C8', '22u')
    g.add('JP2', 'Jumper:Jumper_3_Open', 'CORE: ON / HOST', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
          '61300311121', WE, fields={'Description': '1 x 3 pin header, 2.54 mm, with a shunt: 1-2 always on, '
                                                    '2-3 the host switches the core'})
    g.res('R9', '10k')
    g.res('R10', '10k')
    g.res('R11', '100k')
    g.res('R24', '0R')
    g.add('U2', 'Power_Management:TPS22917DBV', 'TPS22918', 'Package_TO_SOT_SMD:SOT-23-6', 'TPS22918DBVR', TI,
          fields={'Datasheet': 'https://www.ti.com/lit/ds/symlink/tps22918.pdf',
                  'Description': '5.5 V, 2 A, 52 mOhm load switch, rise time set at CT, quick output discharge '
                                 'through QOD'})
    g.cap('C9', '1u')
    g.cap('C10', '220p')
    g.add('JP3', 'Jumper:Jumper_2_Open', 'I CORE', 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
          '61300211121', WE, fields={'Description': '1 x 2 pin header, 2.54 mm: ammeter or current probe loop '
                                                    'across JP4 (cut JP4 first)'})
    g.add('JP4', 'Jumper:SolderJumper_2_Bridged', 'cut to measure', FP_SJ, in_bom=False)
    g.add('FB1', 'Device:FerriteBead', '120R 3A', 'Inductor_SMD:L_0603_1608Metric', 'BLM18KG121TN1D', MURATA)
    g.cap('C11', '22u')
    g.cap('C12', '10u')
    g.res('R12', '1k')
    g.add('D1', 'Device:LED', 'green', 'LED_SMD:LED_0603_1608Metric', '150060GS75000', WE)
    g.add('JP5', 'Jumper:SolderJumper_2_Bridged', 'cut: LED off', FP_SJ, in_bom=False)
    g.add('U3', 'Regulator_Linear:TLV75518PDBV', 'TLV75518', 'Package_TO_SOT_SMD:SOT-23-5', 'TLV75518PDBVR', TI)
    g.cap('C13', '1u')
    g.cap('C14', '1u')
    g.res('R13', '1k')

    # ---- USB-C socket
    X0, Y0 = 8, TOP
    g.block(X0, Y0, 50, 48, 'USB-C: BENCH SUPPLY AND THE CORE\'S USB 2.0', 'J3, 5 V only (5.1 k on CC1 and CC2)')
    j = g.put('J3', 18, 34)
    vb = g.pin(j, 'A4')
    g.w(vb, (47, vb[1]))
    g.rail('VBUS', (47, vb[1]))
    g.flag((40, vb[1]))
    cc1, cc2 = g.pin(j, 'A5'), g.pin(j, 'B5')
    g.w(cc2, (33, cc2[1]), (33, cc2[1] + 0.5))
    g.gnd(g.vert('R2', 33, cc2[1] + 0.5))
    g.w(cc1, (37, cc1[1]), (37, cc1[1] + 0.5))
    g.gnd(g.vert('R1', 37, cc1[1] + 0.5))
    dn1, dn2, dp1, dp2 = g.pin(j, 'A7'), g.pin(j, 'B7'), g.pin(j, 'A6'), g.pin(j, 'B6')
    for a, b, name in ((dn1, dn2, 'USBC_D_N'), (dp1, dp2, 'USBC_D_P')):
        top, bot = (a, b) if a[1] < b[1] else (b, a)
        g.w(bot, (bot[0] + 1, bot[1]), (bot[0] + 1, top[1]))
        g.w(top, (top[0] + 2, top[1]))
        g.lab(name, (top[0] + 2, top[1]))
    g.nc(g.pin(j, 'A8'))
    g.nc(g.pin(j, 'B8'))
    g.gnd(g.pin(j, 'A1'))
    g.gnd(g.pin(j, 'SH'))
    g.shunt('C1', 43, vb[1])
    u5 = g.put('U5', 38, 43, ref_at=(m(40), m(39.5)), val_at=(m(40), m(40.5)))
    a1, a2, b1, b2 = g.pin(u5, '1'), g.pin(u5, '3'), g.pin(u5, '6'), g.pin(u5, '4')
    g.w(a1, (a1[0] - 2, a1[1]))
    g.lab('USBC_D_N', (a1[0] - 2, a1[1]), 'left')
    g.w(a2, (a2[0] - 2, a2[1]))
    g.lab('USBC_D_P', (a2[0] - 2, a2[1]), 'left')
    g.w(b1, (b1[0] + 2, b1[1]))
    g.gl('USB_D_N', (b1[0] + 2, b1[1]))
    g.w(b2, (b2[0] + 2, b2[1]))
    g.gl('USB_D_P', (b2[0] + 2, b2[1]))
    v5 = g.pin(u5, '5')
    g.rail('VBUS', (v5[0], v5[1]))
    g.gnd(g.pin(u5, '2'))
    g.note('U5: flow-through ESD array next to J3.\nNo common-mode choke: D+ and D- run 30 mm on this board.',
           10, 46)

    # ---- source select and eFuse
    g.block(52, Y0, 104, 48, '5 V SOURCE AND INPUT PROTECTION',
            'JP1 picks the source; U4 clamps at 5.4 V, opens above 7.6 V, limits at 1.7 A')
    jp = g.put('JP1', 60, 27, fields='above')
    a, c, b = g.pin(jp, '1'), g.pin(jp, '2'), g.pin(jp, '3')
    g.w(a, (56, a[1]))
    g.rail('VBUS', (56, a[1]))
    g.w(b, (64, b[1]))
    g.gl('+5V_HOST', (64, b[1]), 'right', 'input')
    u4 = g.put('U4', 84, 32)
    vin, en, ilim = g.pin(u4, 'IN'), g.pin(u4, 'EN'), g.pin(u4, 'ILIM')
    out, flt = g.pin(u4, 'OUT'), g.pin(u4, '3')
    g.w(c, (c[0], vin[1]), vin)
    g.lab('VIN_5V', (62, vin[1]))
    g.flag((70, vin[1]))
    g.shunt('C2', 67, vin[1])
    mid = g.shunt('R3', 73, vin[1], gnd=False)
    g.w(mid, (73, mid[1] + 0.5))
    g.gnd(g.vert('R4', 73, mid[1] + 0.5))
    g.w(en, (77, en[1]), (77, mid[1]), mid)
    g.w(ilim, (79, ilim[1]), (79, ilim[1] + 2.5))
    g.gnd(g.vert('R5', 79, ilim[1] + 2.5))
    g.gnd(g.pin(u4, '5'))
    g.w(out, (101, out[1]))
    g.rail('+5V', (101, out[1]))
    fl = g.shunt('R6', 91, out[1], gnd=False)
    g.w(flt, (89, flt[1]), (89, fl[1]), (95, fl[1]))
    g.testpoint('FAULT', (95, fl[1]))
    g.shunt('C3', 98, out[1])
    g.note('R3, R4: EN at half of VIN_5V, so EN stays under its 7 V limit up to 14 V in.\n'
           'TP1 low: the eFuse is limiting, clamping or too hot.', 54, 42)

    # ---- buck
    g.block(106, Y0, 158, 48, '3.3 V BUCK', 'U1: 2.2 MHz forced PWM, 3 A. Out = 0.6 V x (1 + R7 / R8) = 3.398 V, as on board A, for 3.14 V at the core with 1.03 A')
    u1 = g.put('U1', 120, 32)
    vin, en, sw, fb, pg = (g.pin(u1, k) for k in ('VIN', 'EN', 'SW', 'FB', 'PG'))
    g.w((109, vin[1]), vin)
    g.rail('+5V', (109, vin[1]))
    g.shunt('C5', 109, vin[1])
    g.shunt('C4', 113, vin[1])
    g.w(en, (115, en[1]), (115, vin[1]))
    g.gnd(g.pin(u1, 'GND'))
    g.w(sw, (126, sw[1]))
    le = g.horiz('L1', 126, sw[1], fields='above')
    g.w(le, (154, sw[1]))
    g.rail('+3V3', (154, sw[1]))
    fbn = g.shunt('R7', 133, sw[1], gnd=False, fields='left')
    g.w(fbn, (133, fbn[1] + 0.5))
    g.gnd(g.vert('R8', 133, fbn[1] + 0.5))
    ce = g.shunt('C6', 137, sw[1], gnd=False)
    g.w(ce, fbn)
    g.w(fb, (125, fb[1]), (125, fbn[1] + 0.5), (133, fbn[1] + 0.5))
    g.w(pg, (124, pg[1]), (124, 41), (127, 41))
    g.gl('CORE_EN', (127, 41), 'right', 'output')
    g.shunt('C7', 142, sw[1])
    g.shunt('C8', 146, sw[1])
    g.flag((150, sw[1]))
    g.testpoint('+3V3', (151.5, sw[1]))
    g.note('C4 and C5 at the VIN and GND pins, C4 nearest: the hot loop (thermal-adapter.physics.toml).\n'
           'PG is open drain: it holds CORE_EN low until the rail is in regulation.', 108, 43.5)

    # ---- core enable and switch
    Y1 = 52
    g.block(X0, Y1, 104, 92, 'CORE SWITCH, CURRENT MEASUREMENT AND FILTER',
            'U2 sets the rise of the core rail: C10 = 220 pF gives 0.46 ms from 10 % to 90 % (FLIR: under 1 ms). R24 sets the discharge')
    jp = g.put('JP2', 22, 62, fields='above')
    a, c, b = g.pin(jp, '1'), g.pin(jp, '2'), g.pin(jp, '3')
    le = g.horiz('R9', a[0] - 4, a[1], fields='above')
    g.w(le, a)
    g.w((a[0] - 4, a[1]), (a[0] - 6, a[1]))
    g.rail('+3V3', (a[0] - 6, a[1]))
    g.w(b, (b[0] + 1, b[1]))
    le = g.horiz('R10', b[0] + 1, b[1], fields='above')
    g.w(le, (le[0] + 2, le[1]))
    g.gl('HOST_PWR_EN', (le[0] + 2, le[1]), 'right', 'input')
    EN = 69                                              # clear of C10's ground symbol
    u2 = g.put('U2', 58, 64)
    vin, ct, on, vout, qod = (g.pin(u2, k) for k in ('VIN', 'CT', 'ON', 'VOUT', 'QOD'))
    g.w(c, (c[0], EN))
    g.w((14, EN), (53, EN), (53, on[1]), on)
    g.gl('CORE_EN', (14, EN), 'left', 'input')
    g.shunt('R11', 28, EN)
    g.testpoint('CORE_EN', (33, EN))
    g.w((43, vin[1]), vin)
    g.rail('+3V3', (43, vin[1]))
    g.shunt('C9', 43, vin[1])
    g.w(ct, (48, ct[1]), (48, ct[1] + 0.5))
    g.gnd(g.vert('C10', 48, ct[1] + 0.5))
    g.gnd(g.pin(u2, 'GND'))
    g.w(vout, (70, vout[1]))
    g.w(qod, (63, qod[1]))
    g.horiz('R24', 63, qod[1], fields='below')
    j4 = g.put('JP4', 72, vout[1], fields='below')
    j3 = g.put('JP3', 72, vout[1] - 4, fields='above')
    g.w((68, vout[1]), (68, vout[1] - 4), g.pin(j3, '1'))
    g.w(g.pin(j3, '2'), (76, vout[1] - 4), (76, vout[1]))
    g.w(g.pin(j4, '2'), (78, vout[1]))
    le = g.horiz('FB1', 78, vout[1], fields='above')
    g.w(le, (96.5, vout[1]))
    g.gl('+3V3_BOSON', (96.5, vout[1]), 'right', 'output')
    g.shunt('C11', 84, vout[1])
    g.shunt('C12', 88, vout[1])
    g.flag((91, vout[1]))
    g.testpoint('+3V3_BOSON', (94, vout[1]))
    # core rail to the LDO, and the lamp
    g.w((66, vout[1]), (66, 72))
    g.w((66, 72), (70, 72))
    g.gl('+3V3_CORE', (70, 72), 'right', 'output')
    e = g.vert('R12', 66, 72.5)
    g.w((66, 72), (66, 72.5))
    d = g.put('D1', 66, e[1] + 1.5, 90, fields='right')
    assert g.pin(d, 'A') == e, (g.pin(d, 'A'), e)
    k = g.pin(d, 'K')
    j5 = g.put('JP5', 66, k[1] + 2, 270, fields='right')
    g.gnd(g.pin(j5, '2'))
    g.note('JP3, JP4: the core\'s supply current. JP4 is bridged in copper: cut it and\n'
           'put a meter or a current-probe loop on JP3. Solder JP4 again afterwards.\n'
           'D1 lights when the core rail is on. Cut JP5 for dark-room tests.', 72, 78)
    g.note('JP2 1-2: the core is on whenever the buck is good.\n'
           'JP2 2-3: the host switches it (HOST_PWR_EN, high = on).\n'
           'No shunt: off (R11).', 10, 76)

    # ---- 1.8 V
    g.block(106, Y1, 158, 92, '1.8 V I/O RAIL', 'U3 feeds both sides of the buffers, from the switched core rail: '
            'core off means buffers off')
    u3 = g.put('U3', 126, 65)
    vin, en, out = g.pin(u3, 'IN'), g.pin(u3, 'EN'), g.pin(u3, 'OUT')
    g.w((112, vin[1]), vin)
    g.gl('+3V3_CORE', (112, vin[1]), 'left', 'input')
    g.shunt('C13', 117, vin[1])
    g.w(en, (121, en[1]), (121, vin[1]))
    g.gnd(g.pin(u3, 'GND'))
    g.w(out, (150, out[1]))
    g.rail('+1V8', (150, out[1]))
    g.shunt('C14', 133, out[1])
    g.shunt('R13', 138, out[1])
    g.testpoint('+1V8', (144, out[1]))
    g.note('R13 sinks what the adapter card\'s 10 k pull-ups to VADJ push into the\n'
           'buffer outputs when VADJ is 3.3 V (six pins, 0.9 mA). U3 cannot sink.', 108, 72)

    # ---- ground test points
    g.block(X0, 96, 34, 110, 'GROUND TEST POINTS', 'Bare 1 mm pads, net name in silk')
    for i in range(3):
        t = g.testpoint('GND', (14 + 8 * i, 104))
        g.gnd((14 + 8 * i, 104))
    g.w((14, 104), (11, 104))
    g.flag((11, 104))
    g.callout('BRING-UP: RAILS BEFORE A CORE\n'
              'With no core fitted: JP1 to USB, JP2 1-2. Measure +5V (at C5), +3V3 (3.27 V to 3.38 V), +3V3_BOSON and +1V8 '
              '(1.78 V to 1.82 V). Scope +3V3_BOSON while moving the JP2 shunt: the rise must take 0.3 ms to 0.9 ms '
              'and be monotonic, and the ripple must stay under 60 mV peak to peak with a 1 A load. Only then fit a '
              'core (Boson core sheet).', 37, 96, 48, 'bringup')
    return g


def add_root_sheets(pages):
    tree = F.read_tree(ROOT_SCH)
    ours = {p.filename for p in pages}

    def mine(x):
        return isinstance(x, list) and x[0] == 'sheet' and F.sheet_props(x)['Sheetfile'][2] in ours

    tree[:] = [x for x in tree if not mine(x)]
    S, Sym = D.S, D.Sym

    def prop(key, value, v):
        return S('property', key, value, S('at', 0, 0, 0), S('show_name', Sym('no')),
                 S('do_not_autoplace', Sym('no')),
                 S('effects', S('font', S('size', 1.27, 1.27)), S('justify', Sym('left'), Sym(v))))

    nodes = []
    for i, p in enumerate(pages):
        nodes.append(S('sheet', S('at', 0, 0), S('size', 10, 10), S('exclude_from_sim', Sym('no')),
                       S('in_bom', Sym('yes')), S('on_board', Sym('yes')), S('dnp', Sym('no')),
                       S('stroke', S('width', 0.1524), S('type', Sym('solid'))), S('fill', S('color', 0, 0, 0, 0)),
                       S('uuid', sheet_uuid(p.name)), prop('Sheetname', p.name, 'bottom'),
                       prop('Sheetfile', p.filename, 'top'),
                       S('instances', S('project', PROJECT, S('path', '/' + ROOT_UUID, S('page', str(i + 3)))))))
    F.append_drawn(tree, nodes)
    with io.open(ROOT_SCH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(F.sheet_text(tree))


COMMENT = ('Rev 0.1 draft: drawn and placed by script, signals autorouted, not yet ordered. '
           'First fit: a used Boson 320.')
OVERVIEW = [
    'Board C of the fusion goggle: the only board that changes if the thermal core does. It carries the mate of '
    'a Teledyne FLIR Boson or Boson+ (80 pin Hirose DF40) and plugs into QSE1 of the FMC to QSE adapter card of '
    'the Efinix Ti180 J484 development kit.',
    '- Supply: 5 V from USB-C (J3) or the host (JP1), eFuse U4, 3.3 V buck U1, core switch U2 with a 0.5 ms rise, '
    'ferrite filter. 1.8 V for the I/O from U3, fed from the switched rail.',
    '- Video: 16 bit parallel CMOS, pixel clock and syncs through three SN74AVC8T245 at 1.8 V with 33 ohm in '
    'series, so nothing the host does reaches a core pin directly.',
    '- Control: UART, reset (open drain), EXT_SYNC in either direction (HOST_SYNC_DIR), USB 2.0 on J3.',
    '- Requirements, decisions and open questions: docs/thermal.md, docs/boards.md, hw/thermal-adapter/README.md.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). 4 layers, 1.6 mm, ENIG.',
    stackups.note(PROJECT),
    'Controlled impedance: 90 ohm differential, one pair (USB_D_P, USB_D_N) on the top layer over L2.',
    'Switch fabs: python3 hw/fab.py set <profile> ${PROJECTNAME}',
    'J1 (0.4 mm pitch) and U1 need a stencil; the rest is 0402 and larger.',
    'Not fitted by the fab: JP1 to JP3 (headers, by hand). JP4 and JP5 are copper bridges.',
    'Do not order without Aaron\'s go-ahead.',
]
REVISIONS = [['0.1', 'First draft: schematic and layout generated by hw/thermal-adapter/gen, DRC clean.', '2026-12-15',
              '${FAB}; draft, not ordered']]


def front_pages(pages):
    content = {
        '//': 'Written by hw/thermal-adapter/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/thermal-adapter/gen/gen_sch.py',
        'comment': COMMENT,
        'status': 'DRAFT',
        'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW, 'architecture': 'architecture/thermal-adapter_architecture.py',
        'sheets': {'Power': 'USB-C, 5 V source select, eFuse, 3.3 V buck, core switch, 1.8 V rail',
                   'Boson core': 'core connector, decoupling, reset driver, EXT_SYNC transceiver',
                   'Buffers and host': '1.8 V buffers, series termination, Samtec QTE to the Ti180 kit'},
        'ordering': ORDERING,
        'labels': {'J1': [None, 'Boson core'],
                   'J2': [None, 'Adapter card, QSE1'],
                   'J3': ['USB-C', 'USB-C']},
        'positions': 'H1 and H2 are M3 slots for the adapter card\'s standoffs. Its holes are 29.65 mm apart, by the '
                     'pitch of the connector beside them in the maker\'s photographs. The board reaches out over the '
                     'card\'s edge.',
        'revisions': REVISIONS,
        'revisions_note': 'Oldest first. The rows are REVISIONS in hw/thermal-adapter/gen/gen_sch.py.',
    }
    with io.open(os.path.join(BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    builders = [power_sheet]
    try:
        from sheets2 import boson_sheet, host_sheet
        builders += [boson_sheet, host_sheet]
    except ImportError:
        pass
    pages, warnings = [], []
    for i, build in enumerate(builders):
        p = build(i + 3)
        for wmsg in p.sh.save(quiet=True):
            warnings.append('%s: %s' % (p.filename, wmsg))
        pages.append(p)
    add_root_sheets(pages)
    front_pages(pages)
    print('%d sheets written; %d lint warning%s' % (len(pages), len(warnings), '' if len(warnings) == 1 else 's'))
    for wmsg in warnings:
        print('  lint:', wmsg)


if __name__ == '__main__':
    import gen_sch                      # one copy of this module, shared with sheets2
    gen_sch.main()

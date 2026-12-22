#!/usr/bin/env python3
"""gen_sch: draw board F's two design sheets, put them on the root sheet and write frontpages.json.

usage (from the repository root, KiCad's symbol libraries installed):
    python3 hw/ui-board/gen/gen_sch.py
    python3 hw/tools/frontpages.py hw/ui-board

The schematic is this script's output: change the script, not the sheets. Sheets: interface.kicad_sch,
illuminator.kicad_sch. Every part's uuid comes from its reference, so the board keeps its links when the sheets
are drawn again. The Page helper is the one of hw/thermal-adapter/gen/gen_sch.py.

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
import frontpages as F  # noqa: E402
import schdraw as D  # noqa: E402

PROJECT = 'ui-board'
LIB = os.path.join(HW, 'lib', 'lib_sym')
ROOT_SCH = os.path.join(BOARD, PROJECT + '.kicad_sch')
ROOT_UUID = re.search(r'\(uuid "([^"]+)"\)', open(ROOT_SCH, encoding='utf-8').read()).group(1)
NS = uuid.UUID('3f0c8c52-6d0e-4b57-9a0a-5b9f0a6d2f06')
PAPER = 'A3'
U = 2.54
TOP = 15                                # first row under the page heading (frontpages.CLEAR_TOP is 35.56 mm)

PANA, MURATA, TI = 'Panasonic', 'Murata', 'Texas Instruments'
FP_R, FP_C = 'Resistor_SMD:R_0402_1005Metric', 'Capacitor_SMD:C_0402_1005Metric'
FP_C6, FP_C8 = 'Capacitor_SMD:C_0603_1608Metric', 'Capacitor_SMD:C_0805_2012Metric'
FP_TP = 'fn_mechanicals_misc:TestPoint_Pad_D1.0mm_NoSilk'
R_MPN = {'1k': 'ERJ-2RKF1001X', '10k': 'ERJ-2RKF1002X', '12k': 'ERJ-2RKF1202X', '100k': 'ERJ-2RKF1003X'}
C_PART = {                                      # value -> (footprint, Murata part)
    '100n': (FP_C, 'GRM155R71C104KA88D'), '100n 50V': (FP_C, 'GRM155R71H104KE14D'),
    '1u': (FP_C, 'GRM155R61A105KE15D'), '10u 25V': (FP_C6, 'GRM188R61E106MA73D'),
    '22u 25V': (FP_C8, 'GRM21BR61E226ME44L'),
}
# J1, pin by pin. It reads the same from both ends where it matters: a flat cable fitted the wrong way round (pin
# n on pin 21 - n) still finds supply on supply and ground on ground, 3.3 V on the thermistor line, and the
# board's outputs behind 1 k. Pins 5 and 16 are left open to keep 8.4 V a pin away from the logic.
J1 = ['GND', 'GND', 'VBAT_IN', 'VBAT_IN', None, '+3V3', 'BTN1', 'BTN2', 'BTN3', 'ILLUM_ARM',
      'SPOT_LEVEL', 'FLOOD_LEVEL', 'SPOT_STROBE', 'FLOOD_STROBE', 'LED_TEMP', None, 'VBAT_IN', 'VBAT_IN', 'GND', 'GND']
assert len(J1) == 20 and all((J1[i] == J1[19 - i]) for i in (0, 1, 2, 3, 4))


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
        self.add(ref, 'Device:R', value, FP_R, R_MPN[value], PANA, **kw)

    def cap(self, ref, value, **kw):
        fp, mpn = C_PART[value]
        self.add(ref, 'Device:C', value, fp, mpn, MURATA, **kw)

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


# ================================================================ sheet 1: interface and buttons
def interface_sheet(page):
    g = Page('Interface and buttons', 'interface.kicad_sch', page, (
        'Flat cable to board A, fuse and bulk capacitors,', 'three buttons, the illuminator\'s thermistor.'))
    g.add('J1', 'Connector_Generic_MountingPin:Conn_01x20_MountingPin', 'TO BOARD A',
          'Connector_FFC-FPC:Hirose_FH12-20S-0.5SH_1x20-1MP_P0.50mm_Horizontal', 'FH12-20S-0.5SH(55)', 'Hirose',
          fields={'Description': '20 way 0.5 mm flat cable connector, bottom contact, 2.0 mm high, 0.5 A per contact'})
    g.add('F1', 'Device:Fuse', '3A', 'Fuse:Fuse_0603_1608Metric', '0467003.NR', 'Littelfuse',
          fields={'Description': '3 A very fast acting fuse, 32 V, 0603'})
    g.cap('C1', '22u 25V')
    g.cap('C2', '22u 25V')
    g.cap('C3', '1u')
    g.res('R1', '100k')
    g.res('R2', '10k')
    g.cap('C4', '100n')
    for i in (1, 2, 3):
        g.add('SW%d' % i, 'Switch:SW_Push', ('LEFT', 'CENTRE', 'RIGHT')[i - 1], 'Button_Switch_SMD:SW_SPST_SKQG_WithStem',
              'SKQGAFE010', 'Alps Alpine',
              fields={'Description': 'Tactile switch 5.2 x 5.2 mm, 1.5 mm high, 0.98 N, 500 000 cycles',
                      'Datasheet': 'https://tech.alpsalpine.com/e/products/detail/SKQGAFE010/'})
        g.res('R%d' % (2 * i + 1), '10k')
        g.res('R%d' % (2 * i + 2), '1k')
        g.cap('C%d' % (i + 4), '100n')
    for i in (1, 2):
        g.add('H%d' % i, 'Mechanical:MountingHole_Pad', 'M2', 'MountingHole:MountingHole_2.2mm_M2_Pad_TopBottom', in_bom=False)
    for i in (1, 2, 3):
        g.add('FID%d' % i, 'Mechanical:Fiducial', 'Fiducial', 'Fiducial:Fiducial_0.75mm_Mask1.5mm', in_bom=False)

    # ---- J1
    g.block(8, TOP, 52, 52, 'FLAT CABLE TO BOARD A',
            'J1 reads the same from both ends for supply and ground: a cable the wrong way round does no harm')
    j = g.put('J1', 14, 34, mirror='y', fields='above')
    for i, net in enumerate(J1):
        x, y = g.pin(j, str(i + 1))
        if net is None:
            g.nc((x, y))
        elif net == 'GND':
            g.w((x, y), (x + 2, y))
        elif net == 'VBAT_IN':
            g.w((x, y), (x + 2, y))
        elif net == '+3V3':
            g.w((x, y), (44, y))
        else:
            shape = 'output' if net in ('BTN1', 'BTN2', 'BTN3', 'LED_TEMP') else 'input'
            g.w((x, y), (x + 5, y))
            g.gl(net, (x + 5, y), 'right', 'input' if shape == 'output' else 'output')
    for a, b, net in ((1, 2, 'GND'), (3, 4, 'VBAT_IN'), (17, 18, 'VBAT_IN'), (19, 20, 'GND')):
        (x, ya), (_, yb) = g.pin(j, str(a)), g.pin(j, str(b))
        g.w((x + 2, ya), (x + 2, yb))
        y = ya if a in (1, 17) else yb
        g.w((x + 2, y), (x + 5, y))
        if net == 'GND':
            g.sh.power('GND', pt((x + 5, y)), 'right')
        else:
            g.gl(net, (x + 5, y), 'right', 'output')
    g.gnd(g.pin(j, 'MP'))
    x6, y6 = g.pin(j, '6')
    g.rail('+3V3', (44, y6))
    g.shunt('C3', 40, y6)
    g.flag((36, y6))
    g.testpoint('3V3', (33, y6))
    g.note('Four contacts each for supply and ground: 2 A at 0.5 A\nper contact, against 1.3 A with both LEDs on.\n'
           '+3V3 is board A\'s always-on logic rail (10 mA).', 26, 46.5)

    # ---- supply
    g.block(56, TOP, 108, 38, 'SUPPLY', '2S pack, 6.0 to 8.4 V. F1 protects the cable and the pack')
    R = 26
    g.gl('VBAT_IN', (64, R), 'left', 'input')
    g.w((64, R), (68, R))
    g.put('F1', 69.5, R, 90, fields='above')
    g.w((71, R), (102, R))
    g.rail('+BATT', (102, R))
    g.flag((76, R))
    g.shunt('C1', 84, R)
    g.shunt('C2', 91, R)
    g.testpoint('VBAT', (97, R))
    g.testpoint('GND', (60, 34))
    g.w((60, 34), (63, 34))
    g.gnd((63, 34))
    g.flag((63, 34))

    # ---- arm default and thermistor
    g.block(112, TOP, 158, 38, 'ARM DEFAULT AND LED TEMPERATURE', 'Nothing drives ILLUM_ARM: both LEDs stay off')
    g.w((124, 24), (130, 24))
    g.gl('ILLUM_ARM', (124, 24), 'left', 'input')
    g.shunt('R1', 130, 24)
    e = g.vert('R2', 142, 24)
    g.rail('+3V3', (142, 24))
    g.w(e, (150, e[1]))
    g.gl('LED_TEMP', (150, e[1]), 'right', 'output')
    g.shunt('C4', 147, e[1])
    g.note('10 k NTC in the illuminator, on J2. Open cable reads 3.3 V: firmware treats it as a fault.', 114, 35)

    # ---- buttons
    g.block(56, 42, 158, 74, 'BUTTONS', 'Active low. R and C keep static and contact bounce off board A')
    for i in (1, 2, 3):
        x = 62 + 33 * (i - 1)
        g.rail('+3V3', (x + 6, 50))
        e = g.vert('R%d' % (2 * i + 1), x + 6, 50)
        N = e[1] + 1
        g.w(e, (x + 6, N))
        g.put('SW%d' % i, x + 6, N + 3, 90, fields='left')
        g.w((x + 6, N), (x + 6, N + 1))
        g.gnd((x + 6, N + 5))
        g.w((x + 6, N), (x + 9, N))
        e = g.horiz('R%d' % (2 * i + 2), x + 9, N, fields='above')
        g.w(e, (x + 17, N))
        g.gl('BTN%d' % i, (x + 17, N), 'right', 'output')
        g.shunt('C%d' % (i + 4), x + 14, N)
    g.note('SW1 is the wearer\'s left, SW3 the right, seen from above with the front of the goggle up.', 58, 71)

    # ---- mechanical
    g.block(8, 78, 80, 98, 'MOUNTING AND FIDUCIALS',
            'M2 screws into the bridge lid. The pads tie ground to the metal and carry the drivers\' heat into it')
    for i in (1, 2):
        h = g.put('H%d' % i, 6 + 10 * i, 88, fields='above')
        g.gnd(g.pin(h, '1'))
    for i in (1, 2, 3):
        g.put('FID%d' % i, 36 + 10 * i, 88, fields='above')
    return g


# ================================================================ sheet 2: the two LED drivers
def channel(g, y0, pre, title, n, jref):
    """One illuminator channel. n: 0 for flood, 1 for spot. Nets are named after `pre`."""
    r = lambda k: 'R%d' % (k + 20 + 10 * n)                                          # noqa: E731
    c = lambda k: 'C%d' % (k + 20 + 10 * n)                                          # noqa: E731
    drv, gate, sw = 'U%d' % (1 + n), 'U%d' % (3 + n), 'U%d' % (5 + n)
    g.block(8, y0, 124, y0 + 35, title,
            'LED on when ILLUM_ARM and %s_STROBE are both high. 0.90 A at full level, set by %s' % (pre, r(5)))
    g.add(gate, '74xx:74LV1T08GW', '74LV1T08', 'Package_TO_SOT_SMD:SOT-353_SC-70-5', 'SN74LV1T08DCKR', TI,
          fields={'Datasheet': 'https://www.ti.com/lit/ds/symlink/sn74lv1t08.pdf'})
    for unit in (1, 2):
        g.add(sw, '74xGxx:74LVC1G3157', '74LVC1G3157', 'Package_TO_SOT_SMD:SOT-363_SC-70-6', 'SN74LVC1G3157DCKR', TI,
              unit=unit, fields={'Datasheet': 'https://www.ti.com/lit/ds/symlink/sn74lvc1g3157.pdf'})
    g.add(drv, 'Driver_LED:TPS92200D1DDC', 'TPS92200D1', 'Package_TO_SOT_SMD:TSOT-23-6', 'TPS92200D1DDCR', TI,
          fields={'Datasheet': 'https://www.ti.com/lit/ds/symlink/tps92200.pdf'})
    g.add('L%d' % (1 + n), 'Device:L', '4u7', 'Inductor_SMD:L_1008_2520Metric', 'DFE252012F-4R7M=P2', MURATA,
          fields={'Description': '4.7 uH, 1.5 A rated, 2.1 A saturation, 0.19 ohm max, 2.5 x 2.0 x 1.2 mm'})
    g.res(r(1), '100k')
    g.res(r(2), '12k')
    g.res(r(3), '10k')
    g.res(r(4), '100k')
    g.add(r(5), 'Device:R', '0R11', 'Resistor_SMD:R_0603_1608Metric', 'ERJ-3BSFR11V', PANA,
          fields={'Description': 'Current sense, 0.11 ohm 1 %, 0.25 W, 0603'})
    g.cap(c(1), '100n')
    g.cap(c(2), '100n')
    g.cap(c(3), '10u 25V')
    g.cap(c(4), '100n 50V')
    g.cap(c(5), '100n 50V')
    g.cap(c(6), '10u 25V')
    if n == 0:
        g.add(jref, 'Connector_Generic_MountingPin:Conn_01x04_MountingPin', 'FLOOD LED + NTC',
              'fn_connectors:Molex_Pico-EZmate_78171-0004', '0781710004', 'Molex',
              fields={'Description': 'Pico-EZmate 1.2 mm, 4 circuits, 1.5 A per contact, 1.55 mm mated height. '
                                     'Mates housing 78172'})
    else:
        g.add(jref, 'Connector_Generic_MountingPin:Conn_01x02_MountingPin', 'SPOT LED',
              'fn_connectors:Molex_Pico-EZmate_78171-0002', '0781710002', 'Molex',
              fields={'Description': 'Pico-EZmate 1.2 mm, 2 circuits, 1.5 A per contact, 1.55 mm mated height. '
                                     'Mates housing 78172'})
    lo, up = pre.lower(), pre
    # ---- gate: ARM and STROBE
    Y = y0 + 12
    u = g.put(gate, 26, Y, ref_at=(m(27), m(Y - 4)), val_at=(m(27), m(Y - 3)))
    b, a, y = g.pin(u, '1'), g.pin(u, '2'), g.pin(u, '4')
    g.w((15, a[1]), a)
    g.gl('ILLUM_ARM', (15, a[1]), 'left', 'input')
    g.w((15, b[1]), b)
    g.gl(up + '_STROBE', (15, b[1]), 'left', 'input')
    g.shunt(r(1), 18, b[1])
    v = g.pin(u, '5')
    g.rail('+3V3', v)
    g.gnd(g.pin(u, '3'))
    g.w(y, (33, y[1]))
    g.lab(up + '_ON', (33, y[1]))
    g.shunt(c(1), 40, y0 + 9)
    g.pwr('+3V3', (40, y0 + 9))
    # ---- level: filtered PWM
    Y = y0 + 20
    s = g.put(sw, 48, Y, mirror='y', fields='br')
    b2, b1, com, sel = g.pin(s, '1'), g.pin(s, '3'), g.pin(s, '4'), g.pin(s, '6')
    if b2[1] > b1[1]:
        raise SystemExit('switch pins are the other way up')
    g.gl(up + '_LEVEL', (14, b2[1] + 1), 'left', 'input')
    g.w((14, b2[1] + 1), (22, b2[1] + 1))
    e = g.horiz(r(2), 22, b2[1] + 1, fields='above')
    L = e[1]
    g.w(e, (41, L), (41, b2[1]), b2)
    g.lab(up + '_REF', (35, L))
    g.shunt(r(3), 28, L)
    g.shunt(c(2), 33, L)
    g.w(b1, (43, b1[1]), (43, b1[1] + 3))
    g.gnd((43, b1[1] + 3))
    s2 = g.put(sw, 45, y0 + 11, unit=2, fields='right', value=False)
    g.rail('+3V3', g.pin(s2, '5'))
    g.gnd(g.pin(s2, '2'))
    g.w(sel, (sel[0] + 2, sel[1]))
    g.lab(up + '_ON', (sel[0] + 2, sel[1]))
    # ---- driver
    u = g.put(drv, 74, y0 + 18, fields='tl')
    vin, dim, fb, swn, boot = (g.pin(u, k) for k in ('VIN', 'DIM', 'FB', 'SW', 'BOOT'))
    assert com[1] == dim[1], (com, dim)
    g.w(com, dim)
    g.lab(up + '_DIM', (58, dim[1]))
    g.shunt(r(4), 64, dim[1])
    g.testpoint(lo.capitalize() + ' DIM', (56, dim[1]))
    TOPR = y0 + 9
    g.w(vin, (69, vin[1]), (69, TOPR), (50, TOPR))
    g.rail('+BATT', (50, TOPR))
    g.shunt(c(3), 54, TOPR)
    g.shunt(c(4), 61, TOPR)
    g.gnd(g.pin(u, 'GND'))
    g.w(swn, (86, swn[1]))
    g.lab(up + '_SW', (79, swn[1]))
    g.w(boot, (81, boot[1]))
    e = g.horiz(c(5), 81, boot[1], fields='below')
    g.w(e, (e[0], swn[1]))
    e = g.horiz('L%d' % (1 + n), 86, swn[1], fields='above')
    ROW = swn[1]
    jy = ROW + (1 if n == 0 else 0)
    j = g.put(jref, 118, jy, fields='above')
    p1, p2 = g.pin(j, '1'), g.pin(j, '2')
    g.w(e, p1)
    g.lab(up + '_LED_A', (96, ROW))
    g.shunt(c(6), 91, ROW)
    K = y0 + 26
    g.w(fb, (78.5, fb[1]), (78.5, K), (104, K), (104, p2[1]), p2)
    g.lab(up + '_LED_K', (84, K))
    g.shunt(r(5), 96, K)
    g.gnd(g.pin(j, 'MP'))
    if n == 0:
        t, gn = g.pin(j, '3'), g.pin(j, '4')
        g.w((114, t[1]), t)
        g.gl('LED_TEMP', (114, t[1]), 'left', 'input')
        g.w(gn, (gn[0], gn[1] + 1))
        g.gnd((gn[0], gn[1] + 1))


def illuminator_sheet(page):
    g = Page('Illuminator drivers', 'illuminator.kicad_sch', page, (
        'Two 850 nm LED channels, constant current,', 'strobed from the sensor exposure.'))
    channel(g, TOP, 'FLOOD', 'FLOOD CHANNEL', 0, 'J2')
    channel(g, TOP + 38, 'SPOT', 'SPOT CHANNEL', 1, 'J3')
    g.callout('CURRENT LIMIT IN HARDWARE\n'
              'The driver holds 99 mV (102 mV at most) across the sense resistor, so 0.11 ohm gives 0.90 A and never '
              'more than 0.94 A, whatever the FPGA or the firmware does. The LED is rated 1.0 A continuous. '
              'One LED, or two in series: a pair of 2.9 V LEDs keeps 0.90 A down to about 6.2 V at the battery and dims '
              'below that (estimate). 0.22 ohm gives 0.45 A. '
              'A shorted LED or resistor trips the driver\'s own limit and it retries every 60 ms.', 127, TOP, 32, 'info')
    g.callout('LEVEL AND STROBE\n'
              'LEVEL is a 3.3 V PWM of 50 kHz or more. 12 k and 10 k scale it to 0 to 1.5 V and 100 nF smooths it. '
              'The driver reads 0.65 V to 1.2 V at DIM as 5 % to 100 % current: duty 43 % to 80 %. Above 80 % is full '
              'current, below 43 % is off.\n'
              'The switch puts DIM on that voltage while the strobe is high and on ground otherwise, so the level does '
              'not droop between strobes. Strobe and arm take 1.8 V or 3.3 V logic.', 127, TOP + 26, 32, 'info')
    g.callout('CAUTION: DO NOT PLUG AN LED IN LIVE\n'
              'With no LED connected and the channel on, the output sits at the battery voltage. Plugging an LED into '
              'that dumps the output capacitor through it. Connect the LEDs first, then the battery.',
              127, TOP + 59, 32, 'caution')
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


COMMENT = 'Rev 0.1 draft: drawn and placed by script, signals not routed, not ordered. LED choice and outline may still change.'
OVERVIEW = [
    'Board F of the fusion goggle. It hangs under the front of the bridge lid and carries the three buttons and the '
    'drivers of the infrared illuminator.',
    '- Buttons: three tactile switches under the lid\'s silicone caps, active low, filtered.',
    '- Illuminator: two independent 850 nm channels (flood and spot), 0.90 A constant current each, limited in '
    'hardware, strobed by the FPGA and armed by the microcontroller. Brightness by a filtered PWM per channel.',
    '- One 20 way flat cable to board A: 2S battery, 3.3 V, strobes, levels, arm, buttons, LED temperature.',
    '- Requirements and open questions: LL-6 and MEC, docs/low-light.md, docs/boards.md, hw/ui-board/README.md.',
]
ORDERING = [
    'Fab: ${FAB} (rules: ${PROJECTNAME}.kicad_dru and Board Setup). 4 layers, 0.8 mm, 1 oz, ENIG.',
    'Switch fabs: python3 hw/fab.py set <profile> ${PROJECTNAME}',
    'Parts on both sides. Smallest passive 0402, finest pitch 0.5 mm (J1).',
    'Do not order without Aaron\'s go-ahead.',
]
REVISIONS = [['0.1', 'First draft: schematic and trial placement generated by hw/ui-board/gen.', '2026-12-22',
              '${FAB}; draft, not ordered']]


def front_pages():
    content = {
        '//': 'Written by hw/ui-board/gen/gen_sch.py: edit that script, not this file.',
        'written_by': 'hw/ui-board/gen/gen_sch.py',
        'comment': COMMENT,
        'status': 'DRAFT',
        'views': [['TOP VIEW', 'top'], ['BOTTOM VIEW', 'bottom']],
        'overview': OVERVIEW,
        'sheets': {'Interface and buttons': 'flat cable to board A, fuse, buttons, LED temperature',
                   'Illuminator drivers': 'two constant-current LED channels with arm, strobe and level'},
        'ordering': ORDERING,
        'labels': {'J1': ['BOARD A', '20 way 0.5 mm flat cable to board A (bottom side, leaves to the rear)'],
                   'J2': ['FLOOD', 'Flood LED and thermistor, Pico-EZmate 4 way (bottom side)'],
                   'J3': ['SPOT', 'Spot LED, Pico-EZmate 2 way (bottom side)']},
        'positions': 'Outline, holes and switch places are mechanical/ecad/ui-board_* (Onshape v0.2.1 parts).',
        'revisions': REVISIONS,
        'revisions_note': 'Oldest first. The rows are REVISIONS in hw/ui-board/gen/gen_sch.py.',
    }
    with io.open(os.path.join(BOARD, 'frontpages.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def main():
    pages, warnings = [], []
    for i, build in enumerate((interface_sheet, illuminator_sheet)):
        p = build(i + 3)
        for wmsg in p.sh.save(quiet=True):
            warnings.append('%s: %s' % (p.filename, wmsg))
        pages.append(p)
    add_root_sheets(pages)
    front_pages()
    print('%d sheets written; %d lint warning%s' % (len(pages), len(warnings), '' if len(warnings) == 1 else 's'))
    for wmsg in warnings:
        print('  lint:', wmsg)


if __name__ == '__main__':
    main()

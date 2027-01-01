#!/usr/bin/env python3
"""mklib: write the parts board D needs that KiCad lacks into hw/lib.

    python3 hw/display-board/gen/mklib.py            (needs KiCad 10's stock libraries)

  fn_connectors  Screen_1.03in_81pin: the screen's symbol, by contact of J2. Its footprint is KiCad's own JAE FF0881SA1.
  fn_connectors  IPEX_CABLINE-CA-II_20682-030E-02: the pod cable connector, from I-PEX's drawing 20682,
                 revision 20. Boards A and D use the same one.
  fn_power_management  TPS259472ARPW, the switch before the store, and its footprint Texas_RPW0010A, from TI's drawing 4225183/A;
                 and TPS3808DBV_OD: KiCad's TPS3808DBV with its RESET pin as the open drain it is, so that the rule check lets it
                 share a net with another open drain output.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design as X  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'thermal-adapter', 'gen'))
import mklib as M  # noqa: E402  (board C's library writer)

LEFT = [('VDDI', 'power_in'), ('AVDD', 'power_in'), ('AVEE', 'power_in'), None,
        ('ELVDD', 'passive'), ('VCOM', 'passive'), ('VDD', 'passive'), ('MVDD', 'passive'), ('OVDD', 'passive'),
        ('OTP_VDD2', 'passive'), ('VGMP', 'passive'), ('VGSP', 'passive'), ('VREF1', 'passive'), ('VREF2', 'passive'),
        ('VREF3', 'passive'), None, ('~{RESET}', 'input'), ('SCL', 'input'), ('SDA', 'bidirectional'), ('IM0', 'input'),
        ('GPIO', 'output'), ('OCP_OUT', 'output'), ('MIPI_TEST', 'passive')]
RIGHT = []
for _i, _n in enumerate(X.LANES):
    if _i and _i % 10 == 0:
        RIGHT.append(None)
    RIGHT.append((_n, 'input'))
STRAPS = ['OTP_PWR', 'EN_EXT_VDD', 'EN_AOI', 'IF_SEL']
GROUNDS = ['VSS', 'AVSS', 'OVSS', 'MVSS']


def screen():
    top, foot = 11 * 2.54, -13 * 2.54                       # two rows more at the bottom: the lower pins' names stand upright
    u = [M.rect(-15.24, top + 2.54, 15.24, foot - 2.54)]
    for i, p in enumerate(LEFT):
        if p:
            u += M.stack(p[1], -17.78, top - i * 2.54, 0, p[0], X.SCREEN[p[0]])
    for i, p in enumerate(RIGHT):
        if p:
            u += M.stack(p[1], 17.78, top - i * 2.54, 180, p[0], X.SCREEN[p[0]])
    for i, g in enumerate(GROUNDS + STRAPS):
        u += M.stack('passive', -8.89 + 2.54 * i, foot - 5.08, 90, g, X.SCREEN[g])
    return M.symbol('Screen_1.03in_81pin', 'J', 'Connector_FFC-FPC:JAE_FF0881SA1_2Rows-81Pins_P0.40mm_Horizontal',
                    'https://www.displaymodule.com/products/1-03-inch-micro-oled-display-2560x2560-with-mipi',
                    '1.03 inch 2560 x 2560 micro-OLED, 81 way 0.2 mm tail, by its connector JAE FF0881SA1 (bottom contact, '
                    '1.0 mm high, 0.3 A per contact)', 'micro-OLED display MIPI DSI', {1: u}, (-15.24, top + 3.81), (0, top + 3.81))


def pod_connector():
    """I-PEX's recommended pattern (drawing 20682 rev 20, sheet 5), turned so that the cable leaves upward (-y) and the
    contacts' tails point down: y here is 2.65 less the drawing's distance from the contact pads' far edge. Pin 1 is on the
    right. Contacts centred on y = 2.35."""
    name = 'IPEX_CABLINE-CA-II_20682-030E-02'
    f = M.Fp('fn_connectors', name,
             'I-PEX CABLINE-CA II 20682-030E-02 receptacle, 30 contacts at 0.4 mm, 0.95 mm high with the plug. Land pattern from '
             "I-PEX drawing 20682 rev 20 sheet 5; stencil 0.12 mm. The courtyard is the maker's area for no other part. 3D model: a "
             'box round the connector with its plug, a stand-in', 'I-PEX CABLINE-CA II micro-coax 0.4mm')
    f.header(-4.2, 5.3, 'https://www.i-pex.com/product/cabline-ca-ii')
    pad = lambda n, x, y0, y1, w: f.pad(n, x, round(2.65 - (y0 + y1) / 2, 4), w, round(y1 - y0, 4), rr=0.1)   # noqa: E731
    for i in range(30):
        pad(i + 1, 5.8 - 0.4 * i, 0, 0.60, 0.20)
    for x in (-6.0, -4.4, -2.8, -0.8, 0.8, 2.8, 4.4, 6.0):       # the shell, outside the tails
        pad('MP', x, -0.83, -0.25, 0.45)
    for x in (-4.8, -2.4, 0, 2.4, 4.8):                          # the shell, inside
        pad('MP', x, 0.85, 1.40, 0.55)
    for sx in (-1, 1):
        pad('MP', sx * 6.70, 0, 0.70, 0.55)
        pad('MP', sx * 8.445, 0.35, 1.65, 0.71)
        pad('MP', sx * 8.445, 2.40, 4.25, 0.71)
    x, y0, y1 = 9.48, -2.52, 3.68                                # with the plug and its lock bar
    f.rect(-x, y0, x, y1, 'F.Fab')
    f.line(6.2, y1, 5.8, y1 - 0.5, 'F.Fab')
    f.line(5.8, y1 - 0.5, 5.4, y1, 'F.Fab')
    f.rect(-9.8, -3.13, 9.8, 4.37, 'F.CrtYd')
    for sx in (-1, 1):
        f.line(sx * 9.5, y0, sx * 9.5, y1, 'F.SilkS')
        f.line(sx * 9.5, y1, sx * 7.4, y1, 'F.SilkS')
    f.circle(6.75, 3.7, 0.1, 'F.SilkS', w=0.2)                   # pin 1
    f.text('${REFERENCE}', 0, 0, 'F.Fab', size=0.8, thickness=0.12)
    f.model(name + '_standin.step')
    f.out[-1] = f.out[-1].replace('(xyz 0 0 0)', '(xyz 0 -0.58 0)', 1)          # the plug lies off the origin
    f.save()
    M.box_step(name + '_standin.step', 19.0, 6.2, 0.95)


EFUSE_DS = 'https://www.ti.com/lit/ds/symlink/tps25947.pdf'


def efuse():
    u = [M.rect(-10.16, 7.62, 10.16, -10.16),
         M.pin('power_in', -12.7, 5.08, 0, 'IN', 5), M.pin('input', -12.7, 0, 0, 'EN/UVLO', 1),
         M.pin('input', -12.7, -2.54, 0, 'OVCSEL', 2), M.pin('input', -12.7, -7.62, 0, 'PGTH', 4),
         M.pin('power_out', 12.7, 5.08, 180, 'OUT', 6), M.pin('open_collector', 12.7, 2.54, 180, 'PG', 3),
         M.pin('passive', 12.7, 0, 180, 'ITIMER', 10), M.pin('passive', 12.7, -5.08, 180, 'DVDT', 7),
         M.pin('passive', 12.7, -7.62, 180, 'ILM', 9), M.pin('power_in', 0, -12.7, 90, 'GND', 8)]
    return M.symbol('TPS259472ARPW', 'U', 'fn_power_management:Texas_RPW0010A_VQFN-HR-10_2x2mm', EFUSE_DS,
                    'eFuse, 2.7 V to 23 V, 28 mohm, current limit set by a resistor, reverse current blocking, slew rate set by a '
                    'capacitor, output clamp at 3.8, 5.7 or 13.8 V, tries again after a fault, VQFN-HR 10 pin 2 x 2 mm',
                    'eFuse current limit reverse current blocking inrush ideal diode', {1: u}, (-10.16, 8.89), (-1.27, 8.89))


def efuse_footprint():
    """TI's land pattern and stencil examples for RPW0010A (drawing 4225183/A): pins 1 to 4 down the left, 10 to 7 down the right, the
    bars 5 (IN) and 6 (OUT) between them. The four pads in the corners are L-shaped: each is two oblongs here."""
    name = 'Texas_RPW0010A_VQFN-HR-10_2x2mm'
    f = M.Fp('fn_power_management', name,
             "Texas Instruments RPW0010A, VQFN-HR 10 pin, 2 x 2 x 1.0 mm (TPS25947 family). TI's land pattern example "
             '4225183/A: side pads 0.6 x 0.25 mm, the four in the corners L-shaped, two bars 0.3 x 2.4 mm. Stencil as in its example, '
             '0.1 mm: 93 % of the corner pads, 82 % of the bars. 3D model: a stand-in', 'TI RPW VQFN-HR 10 TPS25947 eFuse')
    f.header(-2.2, 2.2, EFUSE_DS)
    paste = []
    for sx, top, upper, lower, foot in ((-1, 1, 2, 3, 4), (1, 10, 9, 8, 7)):
        for sy, n in ((-1, top), (1, foot)):
            f.pad(n, sx * 0.9, sy * 0.7, 0.6, 0.3, rr=0.17, paste=False)
            f.pad(n, sx * 0.725, sy * 0.875, 0.25, 0.65, rr=0.2, paste=False)
            paste += [(sx * 0.9, sy * 0.6875, 0.6, 0.275), (sx * 0.7125, sy * 0.875, 0.225, 0.65)]
        for y, n in ((-0.225, upper), (0.225, lower)):
            f.pad(n, sx * 0.9, y, 0.6, 0.25, rr=0.2)
    for n, x in ((5, -0.25), (6, 0.25)):
        f.pad(n, x, 0, 0.3, 2.4, rr=0.17, paste=False)
        paste += [(x, -0.63, 0.28, 1.06), (x, 0.63, 0.28, 1.06)]
    for x, y, w, h in paste:
        f.out.append('\t(pad "" smd roundrect\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(layers "F.Paste")\n'
                     '\t\t(roundrect_rratio 0.2)\n\t\t(uuid "%s")\n\t)' % (*map(M.fnum, (x, y, w, h)), f._u()))
    f.rect(-1, -1, 1, 1, 'F.Fab')
    f.line(-1, -0.5, -0.5, -1, 'F.Fab')
    f.rect(-1.45, -1.45, 1.45, 1.45, 'F.CrtYd')
    f.circle(-1.25, -1.25, 0.1, 'F.SilkS', w=0.2)                # pin 1
    f.text('${REFERENCE}', 0, 0, 'F.Fab', size=0.6, thickness=0.1)
    f.model('Texas_RPW0010A_standin.step')
    f.save()
    M.box_step('Texas_RPW0010A_standin.step', 2.0, 2.0, 1.0)


def supervisor():
    u = [M.rect(-7.62, 5.08, 7.62, -5.08),
         M.pin('open_collector', 10.16, 0, 180, '~{RESET}', 1), M.pin('power_in', 0, -7.62, 90, 'GND', 2),
         M.pin('input', -10.16, 0, 0, '~{MR}', 3), M.pin('input', -10.16, -2.54, 0, 'CT', 4),
         M.pin('input', -10.16, 2.54, 0, 'SENSE', 5), M.pin('power_in', 0, 7.62, 270, 'VDD', 6)]
    return M.symbol('TPS3808DBV_OD', 'U', 'Package_TO_SOT_SMD:SOT-23-6', 'https://www.ti.com/lit/ds/symlink/tps3808e.pdf',
                    'Voltage supervisor with a sense pin, delay set by CT (open 20 ms, to VDD 300 ms), open drain output, SOT-23-6',
                    'supervisor reset delay open drain', {1: u}, (-7.62, 6.35), (2.54, 6.35))


if __name__ == '__main__':
    pod_connector()
    efuse_footprint()
    M.box_step('JAE_FF0881SA1_standin.step', 3.3, 18.3, 1.0)      # KiCad has the footprints of these three without a model
    M.box_step('SOT-523_standin.step', 0.8, 1.6, 0.85)
    M.box_step('Sensirion_SHT4x_standin.step', 1.5, 1.5, 0.54)
    M.write_symbols('fn_connectors', [screen()])
    M.write_symbols('fn_power_management', [efuse(), supervisor()])

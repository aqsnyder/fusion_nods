#!/usr/bin/env python3
"""mklib: write the library parts the thermal adapter needs into hw/lib.

    python3 hw/thermal-adapter/gen/mklib.py            (needs KiCad 10: kicad-cli and the stock libraries)

Everything here is drawn by hand from the vendor's drawing, because no vendor KiCad download could be fetched for
it. Change a part here and run the script again; do not edit its files in hw/lib.

  fn_connectors       Boson_Core_80pin (symbol), Hirose_DF40HC(4.0)-80DS-0.4V_Boson (footprint)
                      Samtec_QTE-020-01-x-D-A (symbol and footprint)
  fn_power_management TPS62826ADMQ and TPS25200DRV (symbols), Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm (footprint)
  fn_mechanicals_misc TestPoint_Pad_D1.0mm_NoSilk (footprint)
  3d_models           stand-in bodies (boxes) for the two connectors, KiCad's WSON-6 for the DMQ package
"""
import os
import re
import shutil
import subprocess
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, '..', '..'))
LIB = os.path.join(HW, 'lib')
sys.path.insert(0, os.path.join(HW, 'tools'))
import schdraw as D  # noqa: E402

S, Sym = D.S, D.Sym
SHARE = D.SHARE
NS = uuid.UUID('5b1d4c0e-8a53-4b7e-9d0f-0c5a7e2b0c01')
MODEL = '${KIPRJMOD}/../lib/3d_models/'

BOSON_DS = 'https://www.flir.com/products/boson/'
QTE_DS = 'https://suddendocs.samtec.com/prints/qte-xxx-xx-x-d-xxx-footprint.pdf'
TPS_DS = 'https://www.ti.com/lit/ds/symlink/tps62826.pdf'


def uid(what):
    return str(uuid.uuid5(NS, what))


# ---------------------------------------------------------------- the Boson's 80 pins (datasheet 102-2013-40
# rev 340, tables 2 and 3). name, number, type. USED pins are on unit 1; the rest, which FLIR says to leave open,
# are no-connect pins on unit 2.
BOSON_LEFT = [('USB_D_P', 11, 'bidirectional'), ('USB_D_N', 9, 'bidirectional'), ('USB_VBUS', 15, 'input'), None,
              ('UART_SIN', 33, 'input'), ('UART_SOUT', 43, 'output'), None,
              ('~{RESET}', 24, 'bidirectional'), ('EXT_SYNC', 72, 'bidirectional'), None,
              ('GPIO2', 58, 'bidirectional')]
BOSON_DATA = [77, 62, 51, 56, 27, 28, 32, 31, 25, 46, 45, 48, 47, 41, 21, 38]       # cmos_data_0 .. 15
BOSON_RIGHT = [('CMOS_PCLK', 55, 'output'), ('CMOS_VSYNC', 53, 'output'), ('CMOS_HSYNC', 73, 'output'),
               ('CMOS_VALID', 78, 'output'), None] + [('CMOS_D%d' % i, n, 'output') for i, n in enumerate(BOSON_DATA)]
BOSON_GND = [1, 3, 5, 7, 10, 13, 19, 20, 29, 30, 39, 40, 49, 50, 59, 60, 69, 70, 79]
BOSON_3V3 = [2, 4, 6, 8]
BOSON_OPEN = [('USB_ID', 17), ('USB3_TX_N', 12), ('USB3_TX_P', 14), ('USB3_RX_N', 16), ('USB3_RX_P', 18),
              ('GPIO0', 23), ('GPIO1', 26), ('GPIO3', 44),
              ('CMOS_D16', 34), ('CMOS_D17', 22), ('CMOS_D18', 42), ('CMOS_D19', 37), ('CMOS_D20', 52),
              ('CMOS_D21', 54), ('CMOS_D22', 35), ('CMOS_D23', 36),
              ('I2C_SCL', 63), ('I2C_SDA', 67),
              ('SD_CLK', 75), ('SD_CMD', 66), ('SD_DAT0', 65), ('SD_DAT1', 68), ('SD_DAT2', 61), ('SD_DAT3', 64),
              ('SPI_MOSI', 57), ('SPI_MISO', 76), ('SPI_SCLK', 74), ('SPI_SS', 71), ('NC', 80)]
BOSON_NAMES = {n: nm for nm, n, _ in [x for x in BOSON_LEFT + BOSON_RIGHT if x]}
BOSON_NAMES.update({n: nm for nm, n in BOSON_OPEN})
BOSON_NAMES.update({n: 'GND' for n in BOSON_GND})
BOSON_NAMES.update({n: '3V3' for n in BOSON_3V3})
assert sorted(BOSON_NAMES) == list(range(1, 81)), 'the Boson pin table does not cover pins 1 to 80 once each'


# ---------------------------------------------------------------- symbols
def font(size=1.27):
    return S('effects', S('font', S('size', size, size)))


def prop(name, value, x=0, y=0, hide=True):
    p = S('property', name, value, S('at', x, y, 0), S('show_name', Sym('no')), S('do_not_autoplace', Sym('no')))
    if hide:
        p.append(S('hide', Sym('yes')))
    p.append(font())
    return p


def pin(kind, x, y, angle, name, number, hide=False, length=2.54):
    p = S('pin', Sym(kind), Sym('line'), S('at', x, y, angle), S('length', length))
    if hide:
        p.append(S('hide', Sym('yes')))
    p += [S('name', name, font()), S('number', str(number), font())]
    return p


def rect(x0, y0, x1, y1):
    return S('rectangle', S('start', x0, y0), S('end', x1, y1), S('stroke', S('width', 0.254), S('type', Sym('default'))),
             S('fill', S('type', Sym('background'))))


def text(s, x, y, size=1.27):
    return S('text', s, S('at', x, y, 0), font(size))


def symbol(name, ref, footprint, datasheet, descr, keywords, units, ref_at, val_at, extra=()):
    """units: {unit number: [graphics and pins]}; unit 0 is drawn on every unit."""
    node = S('symbol', name, S('exclude_from_sim', Sym('no')), S('in_bom', Sym('yes')), S('on_board', Sym('yes')),
             S('in_pos_files', Sym('yes')), S('duplicate_pin_numbers_are_jumpers', Sym('no')),
             prop('Reference', ref, ref_at[0], ref_at[1], hide=False), prop('Value', name, val_at[0], val_at[1], hide=False),
             prop('Footprint', footprint), prop('Datasheet', datasheet), prop('Description', descr),
             prop('ki_keywords', keywords))
    for k, v in extra:
        node.append(prop(k, v))
    for u in sorted(units):
        node.append(S('symbol', '%s_%d_1' % (name, u), *units[u]))
    node.append(S('embedded_fonts', Sym('no')))
    return node


def stack(kind, x, y, angle, name, numbers, length=2.54):
    """One visible pin and the others hidden on it, as KiCad's own symbols stack supply pins."""
    return [pin(kind if i == 0 else 'passive', x, y, angle, name, n, i > 0, length) for i, n in enumerate(numbers)]


def boson_symbol():
    rows = max(len(BOSON_LEFT), len(BOSON_RIGHT))
    top = (rows - 1) / 2 * 2.54
    u1 = [rect(-20.32, top + 5.08, 20.32, -top - 5.08)]
    for i, p in enumerate(BOSON_LEFT):
        if p:
            u1.append(pin(p[2], -22.86, top - i * 2.54, 0, p[0], p[1]))
    for i, p in enumerate(BOSON_RIGHT):
        if p:
            u1.append(pin(p[2], 22.86, top - i * 2.54, 180, p[0], p[1]))
    u1 += stack('power_in', 0, top + 7.62, 270, '3V3', BOSON_3V3)
    u1 += stack('power_in', 0, -top - 7.62, 90, 'GND', BOSON_GND)
    half = (len(BOSON_OPEN) + 1) // 2
    t2 = (half - 1) / 2 * 2.54
    t2 = round(t2 / 1.27) * 1.27
    u2 = [rect(-15.24, t2 + 5.08, 15.24, -t2 - 2.54), text('LEAVE OPEN', 0, t2 + 2.54)]
    for i, (nm, n) in enumerate(BOSON_OPEN):
        if i < half:
            u2.append(pin('no_connect', -17.78, t2 - i * 2.54, 0, nm, n))
        else:
            u2.append(pin('no_connect', 17.78, t2 - (i - half) * 2.54, 180, nm, n))
    return symbol('Boson_Core_80pin', 'J', 'fn_connectors:Hirose_DF40HC(4.0)-80DS-0.4V_Boson', BOSON_DS,
                  'Teledyne FLIR Boson and Boson+ main connector, seen from the host board: pin numbers and names as '
                  'in the Boson datasheet (tables 2 and 3). The part on the board is the mate, Hirose '
                  'DF40HC(4.0)-80DS-0.4V(51), 4.0 mm stack. Unit 2 holds the pins FLIR says to leave open.',
                  'FLIR Boson thermal core LWIR 80 pin DF40', {1: u1, 2: u2}, (-20.32, top + 6.35), (5.08, top + 6.35))


def qte_symbol():
    top = 19 / 2 * 2.54
    u1 = [rect(-7.62, top + 2.54, 7.62, -top - 2.54)]
    for i in range(20):
        u1.append(pin('passive', -10.16, top - i * 2.54, 0, 'P%02d' % (2 * i + 1), 2 * i + 1))
        u1.append(pin('passive', 10.16, top - i * 2.54, 180, 'P%02d' % (2 * i + 2), 2 * i + 2))
    for i, g in enumerate(('G1', 'G2', 'G3', 'G4')):
        u1.append(pin('passive', 0, -top - 5.08, 90, 'GND_BAR', g, hide=i > 0))
    return symbol('Samtec_QTE-020-01-x-D-A', 'J', 'fn_connectors:Samtec_QTE-020-01-x-D-A', QTE_DS,
                  'Samtec Q Strip terminal, 0.8 mm, 2 x 20 with a centre ground blade (G1 to G4) and alignment pins. '
                  'Mates QSE-020-01-x-D-A at 5 mm. Pin n mates pin n.',
                  'Samtec QTE Q-Strip mezzanine 0.8mm 40 pin ground plane', {1: u1}, (-7.62, top + 3.81), (-7.62, -top - 3.81))


def tps_symbol():
    u1 = [rect(-7.62, 5.08, 7.62, -5.08),
          pin('power_in', -10.16, 2.54, 0, 'VIN', 6), pin('input', -10.16, 0, 0, 'EN', 1),
          pin('output', 10.16, 2.54, 180, 'SW', 5), pin('input', 10.16, 0, 180, 'FB', 3),
          pin('open_collector', 10.16, -2.54, 180, 'PG', 2), pin('power_in', 0, -7.62, 90, 'GND', 4)]
    return symbol('TPS62826ADMQ', 'U', 'fn_power_management:Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm', TPS_DS,
                  '2.4 V to 5.5 V input, 3 A step-down converter, 2.2 MHz, forced PWM (A version), adjustable, '
                  'VSON-HR 6 pin 1.5 x 1.5 mm. The same pins as TPS62824/5/6/7 and their A versions.',
                  'buck step-down DCS-Control forced PWM', {1: u1}, (-7.62, 6.35), (0, 6.35))


def write_symbols(lib, nodes):
    """Put the symbols into hw/lib/lib_sym/<lib>.kicad_sym, replacing the ones of the same name."""
    path = os.path.join(LIB, 'lib_sym', lib + '.kicad_sym')
    tree = D.parse(open(path, encoding='utf-8').read())
    names = {n[1] for n in nodes}
    keep = [x for x in tree[1:] if isinstance(x, list) and x[0] == 'symbol' and x[1] not in names]
    out = [Sym('kicad_symbol_lib'), S('version', Sym('20251024')), S('generator', 'kicad_symbol_editor'),
           S('generator_version', '10.0')] + sorted(keep + nodes, key=lambda n: n[1])
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(D.dump(out) + '\n')
    print('symbols   %s: %s' % (lib, ', '.join(sorted(names))))


# ---------------------------------------------------------------- footprints
def fnum(v):
    return D.fmt(round(v, 4))


class Fp:
    def __init__(self, lib, name, descr, tags, attr='smd'):
        self.lib, self.name = lib, name
        self.out = ['(footprint "%s"' % name, '\t(version 20260206)', '\t(generator "pcbnew")', '\t(generator_version "10.0")',
                    '\t(layer "F.Cu")', '\t(descr "%s")' % descr.replace('"', "'"), '\t(tags "%s")' % tags]
        self.attr = attr
        self.n = 0

    def _u(self):
        self.n += 1
        return uid('%s:%s:%d' % (self.lib, self.name, self.n))

    def prop(self, key, value, x, y, layer, hide=False, size=1.0):
        self.out.append('\t(property "%s" "%s"\n\t\t(at %s %s 0)\n\t\t(layer "%s")%s\n\t\t(uuid "%s")\n\t\t(effects\n\t\t\t'
                        '(font\n\t\t\t\t(size %s %s)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)'
                        % (key, value, fnum(x), fnum(y), layer, '\n\t\t(hide yes)' if hide else '', self._u(),
                           fnum(size), fnum(size)))

    def header(self, ref_y, val_y, datasheet=''):
        self.prop('Reference', 'REF**', 0, ref_y, 'F.SilkS')
        self.prop('Value', self.name, 0, val_y, 'F.Fab')
        self.prop('Datasheet', datasheet, 0, 0, 'F.Fab', hide=True)
        self.prop('Description', '', 0, 0, 'F.Fab', hide=True)
        self.out.append('\t(attr %s)' % self.attr)

    def line(self, x0, y0, x1, y1, layer, w=None):
        w = w or {'F.SilkS': 0.15, 'F.Fab': 0.1, 'F.CrtYd': 0.05}.get(layer, 0.1)
        self.out.append('\t(fp_line\n\t\t(start %s %s)\n\t\t(end %s %s)\n\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type solid)\n\t\t)\n'
                        '\t\t(layer "%s")\n\t\t(uuid "%s")\n\t)' % (fnum(x0), fnum(y0), fnum(x1), fnum(y1), fnum(w), layer, self._u()))

    def rect(self, x0, y0, x1, y1, layer, w=None):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            self.line(a[0], a[1], b[0], b[1], layer, w)

    def circle(self, x, y, r, layer, w=0.15, fill=False):
        self.out.append('\t(fp_circle\n\t\t(center %s %s)\n\t\t(end %s %s)\n\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type solid)\n\t\t)\n'
                        '\t\t(fill %s)\n\t\t(layer "%s")\n\t\t(uuid "%s")\n\t)'
                        % (fnum(x), fnum(y), fnum(x + r), fnum(y), fnum(w), 'yes' if fill else 'no', layer, self._u()))

    def text(self, s, x, y, layer, size=1.0, thickness=0.15):
        self.out.append('\t(fp_text user "%s"\n\t\t(at %s %s 0)\n\t\t(layer "%s")\n\t\t(uuid "%s")\n\t\t(effects\n\t\t\t(font\n'
                        '\t\t\t\t(size %s %s)\n\t\t\t\t(thickness %s)\n\t\t\t)\n\t\t)\n\t)'
                        % (s, fnum(x), fnum(y), layer, self._u(), fnum(size), fnum(size), fnum(thickness)))

    def pad(self, num, x, y, w, h, rr=0.25, paste=True):
        layers = '"F.Cu" "F.Mask" "F.Paste"' if paste else '"F.Cu" "F.Mask"'
        self.out.append('\t(pad "%s" smd roundrect\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(layers %s)\n\t\t(roundrect_rratio %s)\n'
                        '\t\t(uuid "%s")\n\t)' % (num, fnum(x), fnum(y), fnum(w), fnum(h), layers, fnum(rr), self._u()))

    def npth(self, x, y, d):
        self.out.append('\t(pad "" np_thru_hole circle\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(drill %s)\n\t\t(layers "*.Cu" "*.Mask")\n'
                        '\t\t(uuid "%s")\n\t)' % (fnum(x), fnum(y), fnum(d), fnum(d), fnum(d), self._u()))

    def model(self, filename):
        self.out.append('\t(embedded_fonts no)\n\t(model "%s%s"\n\t\t(offset\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t\t(scale\n\t\t\t(xyz 1 1 1)\n\t\t)\n'
                        '\t\t(rotate\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t)' % (MODEL, filename))

    def save(self):
        path = os.path.join(LIB, 'lib_fp', self.lib + '.pretty', self.name + '.kicad_mod')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(self.out) + '\n)\n')
        print('footprint %s:%s' % (self.lib, self.name))


def box_step(filename, w, h, z):
    """A w x h x z mm box as a STEP file in hw/lib/3d_models: centred on the origin, underside at z = 0.
    kicad-cli makes it, from a board of that outline and thickness. A model that is already there stays: hw/tools/standins.py
    has drawn a better one."""
    out = os.path.join(LIB, '3d_models', filename)
    if os.path.exists(out):
        print('3d model  %s (kept, see hw/tools/standins.py)' % filename)
        return
    pcb = ('(kicad_pcb (version 20241229) (generator "mklib") (generator_version "10.0")\n (general (thickness %(z)g))\n'
           ' (paper "A4")\n (layers (0 "F.Cu" signal) (2 "B.Cu" signal) (25 "Edge.Cuts" user))\n'
           ' (setup (stackup (layer "F.Cu" (type "copper") (thickness 0.001)) (layer "dielectric 1" (type "core") '
           '(thickness %(d)g) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02)) (layer "B.Cu" (type "copper") '
           '(thickness 0.001)) (copper_finish "None") (dielectric_constraints no)))\n (net 0 "")\n'
           ' (gr_rect (start %(x0)g %(y0)g) (end %(x1)g %(y1)g) (stroke (width 0.05) (type default)) (fill no) '
           '(layer "Edge.Cuts") (uuid "00000000-0000-0000-0000-0000000000b0"))\n)\n'
           % dict(z=z, d=z - 0.002, x0=-w / 2, y0=-h / 2, x1=w / 2, y1=h / 2))
    tmp = out + '.kicad_pcb'
    with open(tmp, 'w') as f:
        f.write(pcb)
    r = subprocess.run(['kicad-cli', 'pcb', 'export', 'step', '--force', '--user-origin', '0x0mm', '--board-only',
                        '-o', out, tmp], capture_output=True, text=True)
    for junk in (tmp, out + '.kicad_prl', out + '.kicad_pro'):
        if os.path.exists(junk):
            os.remove(junk)
    if r.returncode or not os.path.exists(out):
        sys.exit('kicad-cli could not write %s:\n%s%s' % (out, r.stdout, r.stderr))
    # the file's header carries the time it was written: fix it, so a second run writes the same bytes
    t = open(out, encoding='utf-8', errors='replace').read()
    t = re.sub(r"FILE_NAME\('[^']*','[^']*'", "FILE_NAME('%s','2026-12-15T00:00:00'" % filename, t)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print('3d model  %s (%g x %g x %g mm box, a stand-in)' % (filename, w, h, z))


def qte_footprint():
    """Samtec's recommended land, print QTE-XXX-XX-X-D-XXX-FOOTPRINT rev E, one bank (-020), -A option."""
    f = Fp('fn_connectors', 'Samtec_QTE-020-01-x-D-A',
           'Samtec QTE-020-01-x-D-A, 0.8 mm Q Strip terminal, 2 x 20 and a centre ground blade, alignment pins. Land from '
           "Samtec's footprint print rev E: signal pads 0.46 x 1.45 mm at 0.80 mm pitch, rows 6.17 mm apart; ground pads "
           '0.64 mm wide, two of 2.54 mm at +/-8.445 and two of 4.70 mm at +/-3.175; two 1.02 mm unplated holes at '
           '+/-9.24, 1.05 mm inside the odd row. Odd pins on the hole side. Mates QSE-020-01 at 5.00 mm, pin n to pin n. '
           '3D model: a 20.0 x 5.97 x 4.27 mm box, a stand-in', 'Samtec QTE Q-Strip 0.8mm mezzanine terminal 40')
    f.header(-5.3, 5.3, QTE_DS)
    for i in range(20):
        x = -7.6 + 0.8 * i
        f.pad(2 * i + 1, x, -3.085, 0.46, 1.45)
        f.pad(2 * i + 2, x, 3.085, 0.46, 1.45)
    for g, (x, w) in zip(('G1', 'G2', 'G3', 'G4'), ((-8.445, 2.54), (-3.175, 4.70), (3.175, 4.70), (8.445, 2.54))):
        f.pad(g, x, 0, w, 0.64, rr=0.2)
    for x in (-9.24, 9.24):
        f.npth(x, -2.035, 1.02)
    f.rect(-10.0, -2.985, 10.0, 2.985, 'F.Fab')
    f.line(-10.0, -1.9, -9.0, -2.985, 'F.Fab')
    f.rect(-10.5, -4.1, 10.5, 4.1, 'F.CrtYd')
    for sx in (-1, 1):                                      # the body's ends, clear of the pads
        f.line(sx * 10.15, -2.9, sx * 10.15, 2.9, 'F.SilkS')
        for sy in (-1, 1):
            f.line(sx * 10.15, sy * 2.9, sx * 8.4, sy * 2.9, 'F.SilkS') if sy == 1 else \
                f.line(sx * 10.15, sy * 2.9, sx * 9.9, sy * 2.9, 'F.SilkS')
    f.circle(-8.6, -4.45, 0.15, 'F.SilkS', w=0.3)           # pin 1
    f.text('${REFERENCE}', 0, 1.6, 'F.Fab', size=0.8, thickness=0.12)
    f.model('Samtec_QTE-020-01-x-D-A_standin.step')
    f.save()
    box_step('Samtec_QTE-020-01-x-D-A_standin.step', 20.0, 5.97, 4.27)


def contact_areas(name, inner):
    """Two rule areas without copper pours for a DF40 footprint. Hirose's drawings hatch a strip inside each pad, as wide as
    the pad, from 1.19 mm to `inner` off the middle line: the contact lies on the board there, and only copper of its own
    circuit may be under it. Tracks and vias of the pad itself are allowed; layout.py's check_contacts() looks at the rest."""
    u = Fp('fn_connectors', name + ' contact areas', '', '')
    return ''.join(
        '\t(zone\n\t\t(layers "F.Cu")\n\t\t(uuid "%s")\n\t\t(name "contacts of the DF40")\n\t\t(hatch edge 0.5)\n'
        '\t\t(connect_pads\n\t\t\t(clearance 0)\n\t\t)\n\t\t(min_thickness 0.25)\n'
        '\t\t(keepout\n\t\t\t(tracks allowed)\n\t\t\t(vias allowed)\n\t\t\t(pads allowed)\n\t\t\t(copperpour not_allowed)\n'
        '\t\t\t(footprints allowed)\n\t\t)\n\t\t(placement\n\t\t\t(enabled no)\n\t\t\t(sheetname "")\n\t\t)\n'
        '\t\t(fill\n\t\t\t(thermal_gap 0.5)\n\t\t\t(thermal_bridge_width 0.5)\n\t\t)\n'
        '\t\t(polygon\n\t\t\t(pts\n\t\t\t\t(xy -7.95 %s) (xy 7.95 %s) (xy 7.95 %s) (xy -7.95 %s)\n\t\t\t)\n\t\t)\n\t)\n'
        % (u._u(), fnum(a), fnum(a), fnum(b), fnum(b)) for a, b in ((-1.19, -inner), (inner, 1.19)))


def boson_footprint():
    """KiCad's DF40HC(4.0)-80DS land with the pads numbered as the Boson numbers them.

    The Boson datasheet's figure 5 looks at the back of the core: pin 1 top right, pin 2 under it, pin 79 top left,
    the connector above the centre line. The host board faces that view, so on the host, with the camera's up
    side toward the top of the screen, pin 1 is top LEFT and pin 2 under it. KiCad's footprint numbers the same
    land with pin 1 bottom left: mirrored top to bottom. Its pads and drawing are mirrored here (y to -y).
    """
    src = os.path.join(SHARE, 'footprints', 'Connector_Hirose_DF40.pretty',
                       'Hirose_DF40HC(4.0)-80DS-0.4V_2x40_P0.4mm.kicad_mod')
    t = open(src, encoding='utf-8').read()
    name = 'Hirose_DF40HC(4.0)-80DS-0.4V_Boson'

    def flip(m):
        return '(%s %s %s' % (m.group(1), m.group(2), fnum(-float(m.group(3))))
    t = re.sub(r'\((at|start|end|mid|center|xy) (-?[\d.]+) (-?[\d.]+)', flip, t)
    t = t.replace('"Hirose_DF40HC(4.0)-80DS-0.4V_2x40_P0.4mm"', '"%s"' % name)
    t = re.sub(r'\(descr "[^"]*"\)',
               '(descr "Hirose DF40HC(4.0)-80DS-0.4V(51), the mate of the Boson and Boson+ main connector, 4.0 mm stack. '
               "KiCad's land for the part, with the pads numbered as the Boson datasheet numbers its pins (figure 5): "
               'odd pins on the row toward the top of the camera, pin 1 at the left seen from above the host board. '
               'The camera body (21 x 21 mm, its centre about 4.5 mm below the connector, scaled from figure 5) is '
               'on Cmts.User. BEFORE A CORE IS PLUGGED IN: check pins 1, 3, 5, 7 (GND) and 2, 4, 6, 8 (3V3) against '
               'the core. 3D model: an 18.6 x 2.9 x 3.6 mm box, a stand-in")', t)
    t = re.sub(r'\(model "[^"]*"', '(model "%s%s"' % (MODEL, 'Hirose_DF40HC_4.0_80DS_standin.step'), t)
    extra = Fp('fn_connectors', name, '', '')
    extra.out = []
    extra.rect(-10.5, -6.0, 10.5, 15.0, 'Cmts.User', 0.1)
    extra.text('Boson body, 21 x 21 (approx.)', 0, 13.8, 'Cmts.User', size=0.8, thickness=0.12)
    extra.text('TOP OF IMAGE', 0, -5.0, 'Cmts.User', size=0.8, thickness=0.12)
    i = t.rindex('\t(embedded_fonts') if '\t(embedded_fonts' in t else t.rindex('\t(model')
    t = t[:i] + '\n'.join(extra.out) + '\n' + contact_areas(name, 0.46) + t[i:]     # drawing EDC3-318045-01: 0.92 mm
    path = os.path.join(LIB, 'lib_fp', 'fn_connectors.pretty', name + '.kicad_mod')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    pads = dict(re.findall(r'\(pad "(\d+)" smd roundrect\s+\(at (-?[\d.]+ -?[\d.]+)', t))
    assert pads['1'] == '-7.8 -1.54' and pads['2'] == '-7.8 1.54' and pads['79'] == '7.8 -1.54', pads['1']
    print('footprint fn_connectors:%s (pad 1 at %s, pad 2 at %s)' % (name, pads['1'], pads['2']))
    box_step('Hirose_DF40HC_4.0_80DS_standin.step', 18.6, 2.9, 3.6)


def dmq_footprint():
    """TI's land pattern example for DMQ0006A (drawing 4222645/E): pins 1 to 3 down the left, 6 to 4 down the right."""
    f = Fp('fn_power_management', 'Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm',
           "Texas Instruments DMQ0006A, VSON-HR 6 pin, 1.5 x 1.5 x 1.0 mm (TPS62824 to TPS62827 and their A versions). "
           "TI's land pattern example 4222645/E: pins 1 to 3 are 0.6 x 0.25 mm at x -0.65, pins 4 to 6 are 1.0 x 0.2 mm "
           "at x +0.45, rows 0.5 mm apart. 3D model: KiCad's WSON-6 1.5 x 1.5 mm, a stand-in",
           'TI DMQ VSON-HR 6 TPS62826 TPS62825')
    f.header(-1.9, 1.9, TPS_DS)
    for i, y in enumerate((-0.5, 0, 0.5)):
        f.pad(i + 1, -0.65, y, 0.6, 0.25, rr=0.2)
        f.pad(6 - i, 0.45, y, 1.0, 0.2, rr=0.25)
    f.rect(-0.75, -0.75, 0.75, 0.75, 'F.Fab')
    f.line(-0.75, -0.35, -0.35, -0.75, 'F.Fab')
    f.rect(-1.2, -1.0, 1.2, 1.0, 'F.CrtYd')
    f.line(-0.75, -0.95, 0.75, -0.95, 'F.SilkS')
    f.line(-0.75, 0.95, 0.75, 0.95, 'F.SilkS')
    f.circle(-1.25, -0.95, 0.1, 'F.SilkS', w=0.2)           # pin 1
    f.text('${REFERENCE}', 0, 0, 'F.Fab', size=0.4, thickness=0.06)
    f.model('WSON-6_1.5x1.5mm_P0.5mm.step')
    f.save()
    shutil.copyfile(os.path.join(SHARE, '3dmodels', 'Package_SON.3dshapes', 'WSON-6_1.5x1.5mm_P0.5mm.step'),
                    os.path.join(LIB, '3d_models', 'WSON-6_1.5x1.5mm_P0.5mm.step'))
    print('3d model  WSON-6_1.5x1.5mm_P0.5mm.step (KiCad\'s, a stand-in)')


def testpoint_footprint():
    """KiCad's TestPoint_Pad_D1.0mm without its silkscreen ring: the net name is printed beside the bare pad."""
    f = Fp('fn_mechanicals_misc', 'TestPoint_Pad_D1.0mm_NoSilk',
           "SMD test pad, 1.0 mm round, no silkscreen ring: KiCad's TestPoint_Pad_D1.0mm without the ring, so a net "
           'name fits beside it. No paste, no 3D body', 'test point SMD pad', attr='exclude_from_pos_files exclude_from_bom')
    f.header(-1.4, 1.4)
    f.out[7] = f.out[7].replace('(layer "F.SilkS")', '(layer "F.SilkS")\n\t\t(hide yes)')
    f.out.append('\t(pad "1" smd circle\n\t\t(at 0 0)\n\t\t(size 1 1)\n\t\t(layers "F.Cu" "F.Mask")\n\t\t(uuid "%s")\n\t)' % f._u())
    f.circle(0, 0, 0.75, 'F.CrtYd', w=0.05)
    f.out.append('\t(embedded_fonts no)')
    f.save()


def slot_footprint():
    """An M3 slot, 3.2 mm wide and 5.2 mm long along x: a screw position that is known to about 1 mm."""
    f = Fp('fn_mechanicals_misc', 'MountingSlot_M3_3.2x5.2mm',
           'Unplated M3 mounting slot, 3.2 x 5.2 mm, long axis along x: takes an M3 screw 1 mm either side of '
           'centre. Courtyard is the room for a 6 mm screw head or standoff over that range. No 3D body',
           'mounting slot M3 NPTH', attr='exclude_from_pos_files exclude_from_bom')
    f.header(0, -4.0)
    f.out[7] = f.out[7].replace('(layer "F.SilkS")', '(layer "F.SilkS")\n\t\t(hide yes)')
    f.out.append('\t(pad "" np_thru_hole oval\n\t\t(at 0 0)\n\t\t(size 5.2 3.2)\n\t\t(drill oval 5.2 3.2)\n'
                 '\t\t(layers "*.Cu" "*.Mask")\n\t\t(uuid "%s")\n\t)' % f._u())
    f.rect(-4.0, -3.0, 4.0, 3.0, 'F.CrtYd')
    f.rect(-4.0, -3.0, 4.0, 3.0, 'B.CrtYd', w=0.05)
    f.out.append('\t(embedded_fonts no)')
    f.save()


def efuse_symbol():
    u1 = [rect(-7.62, 5.08, 7.62, -5.08),
          pin('power_in', -10.16, 2.54, 0, 'IN', 6), pin('input', -10.16, 0, 0, 'EN', 4),
          pin('passive', -10.16, -2.54, 0, 'ILIM', 2),
          pin('power_out', 10.16, 2.54, 180, 'OUT', 1), pin('open_collector', 10.16, -2.54, 180, '~{FAULT}', 3),
          pin('power_in', 0, -7.62, 90, 'GND', 5), pin('passive', 0, -7.62, 90, 'GND', 7, hide=True)]
    return symbol('TPS25200DRV', 'U', 'Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm',
                  'https://www.ti.com/lit/ds/symlink/tps25200.pdf',
                  '5 V eFuse: input withstands 20 V, output clamped to 5.4 V, shut-off above 7.6 V, current limit '
                  'set by a resistor at ILIM (56 k: 1.6 A to 1.9 A), WSON 6 pin 2 x 2 mm. Pad 7 is the thermal pad.',
                  'eFuse overvoltage clamp current limit USB', {1: u1}, (-7.62, 6.35), (0, 6.35))


def main():
    write_symbols('fn_connectors', [boson_symbol(), qte_symbol()])
    write_symbols('fn_power_management', [tps_symbol(), efuse_symbol()])
    boson_footprint()
    qte_footprint()
    dmq_footprint()
    testpoint_footprint()
    slot_footprint()
    for d in os.listdir(os.path.join(LIB, 'lib_fp')):           # git keeps no empty folders; KiCad wants them all
        p = os.path.join(LIB, 'lib_fp', d)
        if os.path.isdir(p) and not os.listdir(p):
            open(os.path.join(p, '.gitkeep'), 'w').close()


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""mklib: write the library parts the main board needs into hw/lib.

    python3 hw/main-board/gen/mklib.py            (needs KiCad 10: kicad-cli and the stock libraries)

  fn_mcus_soc          Ti180J484 (symbol, from ti180_j484.csv, which is Efinix's pinout file v2.6)
  fn_memory_storage    LPDDR4_x32_200ball (symbol, from lpddr4_200ball.csv, which is the JEDEC 200-ball map)
  fn_power_management  TPSM82903 (symbol, footprint Texas_SIS0011A), TPS2121RUX (symbol, footprint Texas_RUX0012A),
                       TPS22919DCK, TPS22918DBV (symbols)
  fn_sensors           LSM6DSV16X (symbol)
  fn_ics_general       LMK1C1102PW (symbol)
  fn_connectors        Molex_Pico-EZmate_78171-0006 (footprint, the same as board F's)
  fn_mcus_soc, fn_memory_storage  KiCad's two BGA footprints with wider pads and a tight courtyard
  3d_models            stand-in bodies (boxes) where KiCad has no model

Change a part here and run the script again; do not edit its files in hw/lib.
"""
import csv
import os
import re

import shared

M = shared.mklib()
S, Sym = M.S, M.Sym
HERE = shared.HERE
TI = 'https://www.ti.com/lit/ds/symlink/%s.pdf'


def rows(name):
    return list(csv.DictReader(open(os.path.join(HERE, name), encoding='utf-8')))


def ball_key(b):
    r, c = re.match(r'([A-Z]+)(\d+)', b).groups()
    return (len(r), r, int(c))


# ---------------------------------------------------------------- symbols
BALL = 5.08                              # length of a pin that carries a ball number: "AB12" is 4.9 mm wide


def unit(left, right, half, title=None, stacks=(), length=2.54):
    """A box with pins at the left and right, one per 2.54 mm; None leaves a gap. stacks: supply pins at the
    top and bottom: (kind, 'top'|'bottom', x, name, numbers); the title then stands under the names of the upper
    ones. length: of the pins at the sides. Their ends stand 2.54 mm outside `half`, whatever their length."""
    n = max(len(left), len(right))
    top = round((n - 1) / 2) * 2.54
    names = 5.08 if title and any(s[1] == 'top' for s in stacks) else 0
    y1, y0 = top + 2.54 * (2 if title else 1) + names, top - n * 2.54
    out = [M.rect(-half - 2.54 + length, y1, half + 2.54 - length, y0)]
    if title:
        out.append(M.text(title, 0, y1 - names - 1.8))
    for i, p in enumerate(left):
        if p:
            out.append(M.pin(p[2], -half - 2.54, top - i * 2.54, 0, p[0], p[1], length=length))
    for i, p in enumerate(right):
        if p:
            out.append(M.pin(p[2], half + 2.54, top - i * 2.54, 180, p[0], p[1], length=length))
    for kind, where, x, name, nums in stacks:
        out += M.stack(kind, x, y1 + 2.54 if where == 'top' else y0 - 2.54, 270 if where == 'top' else 90, name, nums)
    return out, y1, y0


def halves(pins):
    k = (len(pins) + 1) // 2
    return pins[:k], pins[k:]


FPGA_UNITS = (                         # title, banks, name filter
    ('MIPI TX 0, 1', ('BL',), r'MIPI._TX'), ('MIPI TX 2, 3', ('TL',), r'MIPI._TX'),
    ('MIPI RX 0 TO 3', ('BL', 'TL'), r'MIPI._RX'), ('LPDDR4', ('DDR',), r'.'),
    ('BANKS 2A 2B 2C, 1.8 V', ('BANK2A', 'BANK2B', 'BANK2C'), r'.'),
    ('BANKS 3A 3B, 1.8 V', ('BANK3A', 'BANK3B'), r'.'), ('BANKS 4A 4B, 1.8 V', ('BANK4A', 'BANK4B'), r'.'),
    ('CONFIGURATION, 1.8 V', ('BANK4C',), r'.'),
    ('JTAG AND 3.3 V I/O', ('BL', 'TL', 'BR', 'TR'), r'GPIO|T[DCM]'),
)


def natural(s):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]


def fpga_symbol():
    pins = rows('ti180_j484.csv')
    units, used = {}, set()
    for u, (title, banks, pat) in enumerate(FPGA_UNITS, 1):
        mine = [p for p in pins if p['bank'] in banks and re.match(pat, p['name'])]
        mine.sort(key=lambda p: (banks.index(p['bank']), natural(p['name'])))
        used |= {p['ball'] for p in mine}
        lst = [(p['name'], p['ball'], 'passive' if p['name'].startswith('REF_RES') or p['name'] == 'DDR_CAL'
                else 'bidirectional') for p in mine]
        a, b = halves(lst)
        units[u], y1, _ = unit(a, b, 30.48 if u in (5, 6, 7, 8) else 20.32, title, length=BALL)
    sup = {}
    for p in pins:
        if p['ball'] not in used:
            sup.setdefault(p['name'], []).append(p['ball'])
    nc = sup.pop('NC')
    gnd = sup.pop('GND')
    left, right = halves(sorted(sup, key=natural))
    u = len(FPGA_UNITS) + 1
    foot = 2.54 * (10 - 2 * (len(left) - 1) - 1)          # one row under the last pair of names
    body = [M.rect(-27.94 + BALL, 2.54 * 13, 27.94 - BALL, foot), M.text('SUPPLIES', 0, 2.54 * 12)]
    for names, x, ang in ((left, -27.94, 0), (right, 27.94, 180)):
        for i, nm in enumerate(names):
            body += M.stack('power_in', x, 2.54 * (10 - 2 * i), ang, nm, sorted(sup[nm], key=ball_key), BALL)
    body += M.stack('power_in', 0, foot - 2.54, 90, 'GND', sorted(gnd, key=ball_key))
    for i, b in enumerate(nc):
        body.append(M.pin('no_connect', 7.62 + 2.54 * i, 2.54 * 13 + BALL, 270, 'NC', b, length=BALL))
    units[u] = body
    return M.symbol('Ti180J484', 'U', 'fn_mcus_soc:LFBGA-484_18x18mm_Layout22x22_P0.8mm_ViaInPad',
                    'https://www.efinixinc.com/docs/titanium180-ds-v3.5.pdf',
                    'Efinix Titanium Ti180 FPGA, 484-ball FBGA, 18 x 18 mm, 0.8 mm: hard LPDDR4 controller, four MIPI '
                    'D-PHY receivers and four transmitters. Pins from the vendor pinout file v2.6.',
                    'FPGA Efinix Titanium MIPI LPDDR4', units, (-20.32, y1 + 1.27), (5.08, y1 + 1.27))


def dram_symbol():
    by = {}
    for r in rows('lpddr4_200ball.csv'):
        by.setdefault(r['name'], []).append(r['ball'])
    units = {}
    for u, ch in ((1, 'A'), (2, 'B')):
        def g(names, kind='bidirectional'):
            return [(n + '_' + ch, by[n + '_' + ch][0], kind) for n in names]
        left = g(['DQ%d' % i for i in range(8)] + ['DMI0', 'DQS0_T', 'DQS0_C']) + [None] + \
            g(['CA%d' % i for i in range(6)], 'input')
        right = g(['DQ%d' % i for i in range(8, 16)] + ['DMI1', 'DQS1_T', 'DQS1_C']) + [None] + \
            g(['CK_T', 'CK_C', 'CKE0', 'CS0', 'ODT_CA'], 'input')
        if ch == 'A':
            right.append(('ZQ0', by['ZQ0'][0], 'passive'))
        else:
            right.append(('RESET_N', by['RESET_N'][0], 'input'))
        units[u], y1, _ = unit(left, right, 15.24, 'CHANNEL ' + ch, length=BALL)
    nc = [('DNU', b, 'no_connect') for b in by['DNU']] + [('NC', b, 'no_connect') for b in by['NC']]
    a, b = halves(nc)
    units[3], _, _ = unit(a, b, 15.24, 'SUPPLIES, UNUSED',
                          [('power_in', 'top', -7.62, 'VDD1', by['VDD1']), ('power_in', 'top', 0, 'VDD2', by['VDD2']),
                           ('power_in', 'top', 7.62, 'VDDQ', by['VDDQ']), ('power_in', 'bottom', 0, 'VSS', by['VSS'])],
                          length=BALL)
    return M.symbol('LPDDR4_x32_200ball', 'U', 'fn_memory_storage:BGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm_ViaInPad',
                    'https://www.issi.com/WW/pdf/43-46LQ32256B-128M32B.pdf',
                    'LPDDR4 SDRAM, two channels of 16 bits, one rank, JEDEC 200-ball FBGA 10 x 14.5 mm. The ball map is '
                    'the same for ISSI IS43LQ32256B and Micron MT53E256M32D2DS.', 'LPDDR4 SDRAM 200 ball',
                    units, (-15.24, y1 + 1.27), (0, y1 + 1.27))


def small(name, fp, ds, descr, kw, left, right, half=10.16, stacks=()):
    body, y1, y0 = unit(left, right, half, None, stacks)
    return M.symbol(name, 'U', fp, ds, descr, kw, {1: body}, (-half, y1 + 1.27), (2.54, y1 + 1.27))


def symbols():
    i, o, pi, po, pa, oc = 'input', 'output', 'power_in', 'power_out', 'passive', 'open_collector'
    M.write_symbols('fn_mcus_soc', [fpga_symbol()])
    M.write_symbols('fn_memory_storage', [dram_symbol()])
    tpsm = small('TPSM82903', 'fn_power_management:Texas_SIS0011A_uSiP-11_3x2.8mm', TI % 'tpsm82903',
                 '3 V to 17 V input, 3 A step-down module with the inductor inside, 3.0 x 2.8 x 1.6 mm. Output set by a '
                 'resistor at VSET or by a divider at FB, chosen at MODE/S-CONF.', 'buck module step-down inductor',
                 [('VIN', 1, pi), None, ('EN', 3, i), ('MODE/S-CONF', 4, i), ('SS/TR', 5, pa)],
                 [('VOUT', 9, po), None, ('FB/VSET', 7, i), ('PG', 6, oc), ('SW/NC', 8, 'no_connect')],
                 stacks=[(pi, 'bottom', 0, 'GND', [11])])
    # the second pads of VIN and VOUT sit hidden on the first
    body = next(x for x in tpsm if isinstance(x, list) and x[0] == 'symbol')
    y = 2 * 2.54
    body.append(M.pin(pa, -12.7, y, 0, 'VIN', 2, hide=True))
    body.append(M.pin(pa, 12.7, y, 180, 'VOUT', 10, hide=True))
    mux = small('TPS2121RUX', 'fn_power_management:Texas_RUX0012A_VQFN-HR-12_2x2.5mm', TI % 'tps2121',
                '2.7 V to 22 V, 4.5 A power multiplexer with priority input, adjustable current limit and soft start',
                'power mux priority OR-ing',
                [('IN1', 7, pi), ('PR1', 6, i), ('OV1', 5, i), None, ('IN2', 2, pi), ('OV2', 4, i), ('CP2', 3, i)],
                [('OUT', 1, po), None, ('ILIM', 10, pa), ('SS', 11, pa), None, ('ST', 9, oc)],
                stacks=[(pi, 'bottom', 0, 'GND', [12])])
    body = next(x for x in mux if isinstance(x, list) and x[0] == 'symbol')
    body.append(M.pin(pa, 12.7, 3 * 2.54, 180, 'OUT', 8, hide=True))
    # KiCad's symbols of the two load switches make QOD an output; it is tied to VOUT here, as TI's figures show
    sw = small('TPS22919DCK', 'Package_TO_SOT_SMD:SOT-363_SC-70-6', TI % 'tps22919',
               '1.6 V to 5.5 V, 1.5 A load switch, 90 mOhm, controlled rise, quick output discharge', 'load switch',
               [('IN', 1, pi), None, ('ON', 3, i)], [('OUT', 6, po), ('QOD', 5, pa), ('NC', 4, 'no_connect')],
               stacks=[(pi, 'bottom', 0, 'GND', [2])])
    sw2 = small('TPS22918DBV', 'Package_TO_SOT_SMD:SOT-23-6', TI % 'tps22918',
                '1 V to 5.5 V, 2 A load switch, 52 mOhm, rise time set at CT, quick output discharge', 'load switch',
                [('VIN', 1, pi), None, ('ON', 3, i)], [('VOUT', 6, po), ('QOD', 5, pa), ('CT', 4, pa)],
                stacks=[(pi, 'bottom', 0, 'GND', [2])])
    M.write_symbols('fn_power_management', [tpsm, mux, sw, sw2])
    M.write_symbols('fn_sensors', [small(
        'LSM6DSV16X', 'Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y', 'https://www.st.com/resource/en/datasheet/lsm6dsv16x.pdf',
        '6-axis motion sensor (accelerometer and gyroscope) with sensor fusion, SPI or I2C, LGA-14', 'IMU gyroscope accelerometer',
        [('CS', 12, i), ('SCL/SPC', 13, i), ('SDA/SDI', 14, 'bidirectional'), ('SDO/SA0', 1, 'bidirectional'), None,
         ('SDx', 2, i), ('SCx', 3, i)],
        [('INT1', 4, o), ('INT2', 9, 'bidirectional'), None, ('OCS_Aux', 10, 'no_connect'), ('SDO_Aux', 11, 'no_connect')], 12.7,
        stacks=[(pi, 'top', -2.54, 'VDDIO', [5]), (pi, 'top', 2.54, 'VDD', [8]), (pi, 'bottom', 0, 'GND', [6, 7])])])
    M.write_symbols('fn_ics_general', [small(
        'LMK1C1102PW', 'Package_SO:TSSOP-8_4.4x3mm_P0.65mm', TI % 'lmk1c1102', 'Clock buffer, 1 in, 2 out, LVCMOS, 1.8 V to 3.3 V',
        'clock buffer fanout', [('CLKIN', 1, i), ('1G', 2, i), None, None], [('Y0', 3, o), ('Y1', 8, o)],
        stacks=[(pi, 'top', 0, 'VDD', [6]), (pi, 'bottom', 0, 'GND', [4]), ('no_connect', 'bottom', 5.08, 'NC', [5]),
                ('no_connect', 'bottom', 7.62, 'NC', [7])])])


# ---------------------------------------------------------------- footprints
def tpsm_footprint():
    """TI drawing SIS0011A: 3.0 x 2.8 mm body, pads at two sides and the ground pad between them."""
    f = M.Fp('fn_power_management', 'Texas_SIS0011A_uSiP-11_3x2.8mm',
             'TI SIS0011A power module with built-in inductor, 3.0 x 2.8 x 1.6 mm, 11 pads, from the TPSM82903 data sheet',
             'uSiP TPSM82901 TPSM82902 TPSM82903')
    f.header(-2.6, 2.6, TI % 'tpsm82903')
    ys = (-1.1625, -0.5, 0, 0.5, 1.1625)
    for k, y in enumerate(ys):
        h = 0.575 if k in (0, 4) else 0.25
        f.pad(k + 1, -1.075, y, 0.55, h, 0.1)
        f.pad(10 - k, 1.075, y, 0.55, h, 0.1)
    f.pad(11, 0, 0, 0.9, 2.9, 0.05)
    f.rect(-1.4, -1.5, 1.4, 1.5, 'F.Fab')
    f.line(-1.4, -0.8, -0.7, -1.5, 'F.Fab')
    f.line(-1.4, -1.68, -0.65, -1.68, 'F.SilkS')
    f.line(0.65, -1.68, 1.4, -1.68, 'F.SilkS')
    f.line(-1.4, 1.68, -0.65, 1.68, 'F.SilkS')
    f.line(0.65, 1.68, 1.4, 1.68, 'F.SilkS')
    f.circle(-1.65, -1.45, 0.1, 'F.SilkS', fill=True)
    f.rect(-1.6, -1.75, 1.6, 1.75, 'F.CrtYd')
    f.text('${REFERENCE}', 0, 0, 'F.Fab', 0.7, 0.1)
    f.model('Texas_SIS0011A_standin.step')
    f.save()
    M.box_step('Texas_SIS0011A_standin.step', 2.8, 3.0, 1.6)


def mux_footprint():
    f = M.Fp('fn_power_management', 'Texas_RUX0012A_VQFN-HR-12_2x2.5mm',
             'TI RUX0012A, 2.0 x 2.5 x 0.9 mm, 12 pads, no thermal pad, from the TPS2121 data sheet', 'VQFN-HR TPS2120 TPS2121')
    f.header(-2.3, 2.3, TI % 'tps2121')
    f.pad(1, -0.675, -0.35, 1.05, 0.4, 0.1)
    f.pad(2, -0.675, 0.35, 1.05, 0.4, 0.1)
    f.pad(7, 0.675, 0.35, 1.05, 0.4, 0.1)
    f.pad(8, 0.675, -0.35, 1.05, 0.4, 0.1)
    for k, x in enumerate((-0.75, -0.25, 0.25, 0.75)):
        f.pad(3 + k, x, 1.15, 0.2, 0.6, 0.2)
        f.pad(12 - k, x, -1.15, 0.2, 0.6, 0.2)
    f.rect(-1.0, -1.25, 1.0, 1.25, 'F.Fab')
    f.line(-1.0, -0.75, -0.5, -1.25, 'F.Fab')
    f.line(-1.2, -1.3, -1.2, -0.75, 'F.SilkS')
    f.line(1.2, -1.3, 1.2, -0.75, 'F.SilkS')
    f.line(-1.2, 1.3, -1.2, 0.75, 'F.SilkS')
    f.line(1.2, 1.3, 1.2, 0.75, 'F.SilkS')
    f.circle(-1.5, -1.3, 0.1, 'F.SilkS', fill=True)
    f.rect(-1.45, -1.7, 1.45, 1.7, 'F.CrtYd')
    f.text('${REFERENCE}', 0, 0, 'F.Fab', 0.6, 0.1)
    f.model('Texas_RUX0012A_standin.step')
    f.save()
    M.box_step('Texas_RUX0012A_standin.step', 2.0, 2.5, 0.9)


# bodies KiCad has no model for: file, size, largest height above the board, from the makers' drawings. The last three belong to KiCad's own
# footprints, so layout.py hangs them on the parts
STANDINS = {'fn_mcus_soc': ('Efinix_J484_standin.step', 18.0, 18.0, 1.4), 'fn_memory_storage': ('LPDDR4_BGA-200_standin.step', 10.0, 14.5, 1.1),
            'U4': ('QFN-48_7x7mm_standin.step', 7.0, 7.0, 0.6), 'U20': ('Texas_RSW0010A_standin.step', 1.4, 1.8, 0.55),
            'X1': ('ECS-2520MV_standin.step', 2.5, 2.0, 0.9)}


def bga(lib, name, half, pad, copper):
    """KiCad's own BGA footprint with a courtyard 0.3 mm wide (two of them stand 0.7 mm apart here) and pads
    about as wide as the filled vias that sit in most of them; the solder mask opening stays the ball's."""
    src = open(os.path.join(M.SHARE, 'footprints', 'Package_BGA.pretty', name + '.kicad_mod'), encoding='utf-8').read()
    new = name + '_ViaInPad'
    t = src.replace('"%s"' % name, '"%s"' % new, 1)
    t = re.sub(r'\t\(fp_(?:line|rect|poly)\n(?:\t\t.*\n)*?\t\t\(layer "F.CrtYd"\)\n(?:\t\t.*\n)*?\t\)\n', '', t)
    n = t.count('(size %s %s)' % (pad, pad))
    assert n in (200, 484), n
    t = t.replace('(size %s %s)' % (pad, pad), '(size %g %g)' % (copper, copper))
    t = re.sub(r'(\(size %g %g\)\n' % (copper, copper) + r'(?:\t\t\(property.*\n)?\t\t\(layers [^\n]*\n)', r'\1\t\t(solder_mask_margin %.3f)\n' % ((pad - copper) / 2), t)
    x, y = half
    box = ('\t(fp_rect\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(stroke\n\t\t\t(width 0.05)\n\t\t\t(type solid)\n\t\t)\n'
           '\t\t(fill no)\n\t\t(layer "F.CrtYd")\n\t\t(uuid "%s")\n\t)\n' % (-x, -y, x, y, M.uid('crtyd:' + name)))
    t, n = re.subn(r'\(model "[^"]*"', '(model "%s%s"' % (M.MODEL.replace('\\', ''), STANDINS[lib][0]), t)
    assert n == 1
    k = t.index('\t(pad ')
    t = t[:k] + box + t[k:]
    with open(os.path.join(M.LIB, 'lib_fp', lib + '.pretty', new + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print('footprint %s:%s' % (lib, new))


def post_hole():
    """KiCad's M2 hole with a bare ground ring on both faces, 2.7 to 4.0 mm wide, for the metal that clamps the board there. The hole itself stays without
    copper: a plated one would have to be 0.3 mm from every line inside, and they pass at 0.25. The courtyard is as wide as the housing's posts, 4.4 mm."""
    stock, name = 'MountingHole_2.2mm_M2', 'MountingHole_2.2mm_M2_Ring4.0mm_Post4.4mm'
    t = open(os.path.join(M.SHARE, 'footprints', 'MountingHole.pretty', stock + '.kicad_mod'), encoding='utf-8').read()
    ring = '''	(pad "1" connect custom
		(at 1.675 0)
		(size 0.5 0.5)
		(layers "%s.Cu" "%s.Mask")
		(solder_mask_margin 0.08)
		(clearance 0.18)
		(zone_connect 2)
		(options
			(clearance outline)
			(anchor circle)
		)
		(primitives
			(gr_circle
				(center -1.675 0)
				(end 0 0)
				(width 0.65)
				(fill no)
			)
		)
	)
'''
    for a, b, n in (('"%s"' % stock, '"%s"' % name, 2), ('(end 2.45 0)', '(end 2.2 0)', 1), ('M2, no annular, ', 'M2, a bare ring on both faces, ', 1),
                    ('(attr exclude_from_pos_files exclude_from_bom)', '(attr exclude_from_pos_files exclude_from_bom allow_soldermask_bridges)', 1),     # ring and hole share an opening
                    ('\t\t(layers "*.Cu" "*.Mask")\n\t)\n', '\t\t(layers "*.Cu" "*.Mask")\n\t\t(solder_mask_margin 0.3)\n\t)\n' + ring % ('F', 'F') + ring % ('B', 'B'), 1)):
        assert t.count(a) == n, (a, t.count(a))
        t = t.replace(a, b)
    with open(os.path.join(M.LIB, 'lib_fp', 'fn_mechanicals_misc.pretty', name + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print('footprint fn_mechanicals_misc:%s' % name)


def main():
    bga('fn_mcus_soc', 'LFBGA-484_18x18mm_Layout22x22_P0.8mm', (9.3, 9.3), 0.32, 0.35)
    bga('fn_memory_storage', 'BGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm', (5.2, 7.37), 0.27, 0.3)
    post_hole()
    for body in STANDINS.values():
        M.box_step(*body)
    symbols()
    tpsm_footprint()
    mux_footprint()


if __name__ == '__main__':
    main()

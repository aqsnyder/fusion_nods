#!/usr/bin/env python3
"""mklib: write the library parts the battery board needs into hw/lib.

    python3 hw/battery-board/gen/mklib.py            (needs KiCad 10: kicad-cli and the stock libraries)

  fn_power_management BQ28Z610DRZ and TPS259571DSG (symbols); Texas_DRZ0012A and Texas_DSG0008A (footprints)
  fn_protection       Littelfuse_NANO2_451_453 (KiCad's land, with a 3D body that exists)
  fn_sensors          Thermistor_Leads_P2.0mm (two holes for the leads of a bead thermistor)
  fn_passives         R_1206_Vishay_WSLP_2m-5m9 (the sense resistor, on its maker's land)
  fn_mechanicals_misc MountingHole_1.7mm_M1.6 (KiCad's bare hole for M2, made smaller)
"""
import os
import re
import shutil

import shared  # noqa: E402

K = shared.mklib()
pin, rect = K.pin, K.rect
BQ_DS = 'https://www.ti.com/lit/ds/symlink/bq28z610-r1.pdf'
FUSE_DS = 'https://www.ti.com/lit/ds/symlink/tps2595.pdf'
WSLP_DS = 'https://www.vishay.com/docs/30122/wslp.pdf'


def bq_symbol():
    left = [('SCL', 5, 'input', 7.62), ('SDA', 6, 'bidirectional', 5.08), ('TS1', 4, 'passive', 0),
            ('SRN', 2, 'input', -5.08), ('SRP', 3, 'input', -7.62)]
    right = [('PACK', 8, 'passive', 7.62), ('DSG', 7, 'output', 5.08), ('CHG', 9, 'output', 2.54),
             ('PBI', 10, 'passive', -2.54), ('VC2', 11, 'power_in', -5.08), ('VC1', 12, 'input', -7.62)]
    u = [rect(-10.16, 10.16, 10.16, -10.16)]
    u += [pin(t, -12.7, y, 0, n, k) for n, k, t, y in left]
    u += [pin(t, 12.7, y, 180, n, k) for n, k, t, y in right]
    u += [pin('power_in', 0, -12.7, 90, 'VSS', 1), pin('passive', 0, -12.7, 90, 'VSS', 13, hide=True)]
    return K.symbol('BQ28Z610DRZ', 'U', 'fn_power_management:Texas_DRZ0012A_VSON-12-1EP_4x2.5mm_P0.4mm', BQ_DS,
                    'Fuel gauge, protector and cell balancer for one or two Li-ion cells in series, high-side N-channel FET '
                    'drive, I2C, VSON 12 pin 4 x 2.5 mm. Ships with FET control off (FET_EN = 0): no output until it is set '
                    'up. Pad 13 is the thermal pad, tied to VSS.',
                    'battery fuel gauge protector balancing 2S Impedance Track', {1: u}, (-10.16, 11.43), (0, 11.43))


def efuse_symbol():
    u = [rect(-7.62, 7.62, 7.62, -7.62),
         pin('power_in', -10.16, 5.08, 0, 'IN', 3), pin('passive', -10.16, 5.08, 0, 'IN', 4, hide=True),
         pin('input', -10.16, 0, 0, 'EN/UVLO', 2), pin('passive', -10.16, -5.08, 0, 'dVdt', 1),
         pin('power_out', 10.16, 5.08, 180, 'OUT', 5), pin('open_collector', 10.16, 0, 180, '~{FLT}', 6),
         pin('passive', 10.16, -5.08, 180, 'ILM', 7),
         pin('power_in', 0, -10.16, 90, 'GND', 8), pin('passive', 0, -10.16, 90, 'GND', 9, hide=True)]
    return K.symbol('TPS259571DSG', 'U', 'fn_power_management:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm', FUSE_DS,
                    '2.7 V to 18 V, 4 A, 34 mOhm eFuse: current limit, slew rate, undervoltage lockout, no output clamp, '
                    'retries after a fault, WSON 8 pin 2 x 2 mm. Pad 9 is the thermal pad.',
                    'eFuse load switch current limit UVLO', {1: u}, (-7.62, 8.89), (0, 8.89))


def drz_footprint():
    """TI's land pattern and stencil examples for DRZ0012A, drawing 4218895/B (data sheet pages 36 and 37)."""
    f = K.Fp('fn_power_management', 'Texas_DRZ0012A_VSON-12-1EP_4x2.5mm_P0.4mm',
             "Texas Instruments DRZ0012A, VSON 12 pin, 4 x 2.5 x 1.0 mm (BQ28Z610). TI's land pattern example 4218895/B: "
             'pads 0.6 x 0.2 mm at 0.4 mm pitch, rows 3.8 mm apart, thermal pad 2.45 x 1.95 mm with four 0.2 mm bars. '
             '3D model: a box, a stand-in', 'TI DRZ VSON 12 BQ28Z610')
    f.header(-2.4, 2.4, BQ_DS)
    for i in range(6):
        f.pad(i + 1, -1.9, -1 + 0.4 * i, 0.6, 0.2, rr=0.25)
        f.pad(12 - i, 1.9, -1 + 0.4 * i, 0.6, 0.2, rr=0.25)
    f.pad(13, 0, 0, 2.45, 1.95, rr=0, paste=False)
    windows = [(sx * 0.64, 0, 1.08, 1.75) for sx in (-1, 1)]             # TI's stencil example, 79 % of the pad
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.pad(13, sx * 1.125, sy * 1.2, 0.2, 0.5, rr=0, paste=False)
            windows.append((sx * 1.125, sy * 1.2625, 0.2, 0.375))
    for x, y, w, h in windows:
        f.out.append('\t(pad "" smd roundrect\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(layers "F.Paste")\n'
                     '\t\t(roundrect_rratio %s)\n\t\t(uuid "%s")\n\t)'
                     % (*map(K.fnum, (x, y, w, h, 0.05 if w > 1 else 0.25)), f._u()))
    f.rect(-2, -1.25, 2, 1.25, 'F.Fab')
    f.line(-2, -0.75, -1.5, -1.25, 'F.Fab')
    f.rect(-2.45, -1.7, 2.45, 1.7, 'F.CrtYd')
    f.line(-1.4, -1.65, 2, -1.65, 'F.SilkS')
    f.line(-2, 1.65, 2, 1.65, 'F.SilkS')
    f.circle(-2.0, -1.55, 0.1, 'F.SilkS', w=0.2)
    f.text('${REFERENCE}', 0, 0, 'F.Fab', size=0.8, thickness=0.12)
    f.model('VSON-12_4x2.5x1.0mm_standin.step')
    f.save()
    K.box_step('VSON-12_4x2.5x1.0mm_standin.step', 4.0, 2.5, 1.0)


def borrow(lib, name, src, model, note):
    """A stock footprint whose 3D model is missing from KiCad: the same land, with a model in hw/lib."""
    t = open(os.path.join(K.SHARE, 'footprints', src + '.kicad_mod'), encoding='utf-8').read()
    old = src.split('/')[-1]
    t = t.replace('"%s"' % old, '"%s"' % name)
    t = re.sub(r'\(descr "([^"]*)"\)', lambda m: '(descr "%s. %s")' % (m.group(1).rstrip('.'), note), t, count=1)
    t = re.sub(r'\(model "[^"]*"', '(model "%s%s"' % (K.MODEL, model), t)
    with open(os.path.join(K.LIB, 'lib_fp', lib + '.pretty', name + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print('footprint %s:%s' % (lib, name))


def thermistor_footprint():
    f = K.Fp('fn_sensors', 'Thermistor_Leads_P2.0mm',
             'Two plated holes, 0.7 mm, 2.0 mm apart, for the leads of a bead thermistor that is taped to a battery cell. '
             'No 3D body: the bead is not on the board', 'NTC thermistor leads 103AT', attr='through_hole')
    f.header(-1.6, 1.6)
    for n, x in ((1, -1), (2, 1)):
        f.out.append('\t(pad "%d" thru_hole circle\n\t\t(at %d 0)\n\t\t(size 1.3 1.3)\n\t\t(drill 0.7)\n\t\t(layers "*.Cu" "*.Mask")\n'
                     '\t\t(uuid "%s")\n\t)' % (n, x, f._u()))
    f.rect(-1.85, -0.85, 1.85, 0.85, 'F.CrtYd')
    f.rect(-1.65, -0.65, 1.65, 0.65, 'F.Fab')
    f.text('${REFERENCE}', 0, 0, 'F.Fab', size=0.6, thickness=0.1)
    f.out.append('\t(embedded_fonts no)')
    f.save()


def shunt_footprint():
    """Vishay's land for a WSLP1206 of 2 to 5.9 mOhm (document 30122, revision of 23 November 2026): a 1.78, b 1.93, l 1.55 mm."""
    f = K.Fp('fn_passives', 'R_1206_Vishay_WSLP_2m-5m9',
             "Vishay WSLP1206, 2 to 5.9 mOhm, 3.2 x 1.6 x 0.64 mm. Vishay's land: pads 1.78 x 1.93 mm, 1.55 mm between them. 3D model: KiCad's 1206 "
             'resistor', 'current sense resistor shunt WSLP1206')
    f.header(-2.0, 2.0, WSLP_DS)
    for n, x in ((1, -1.665), (2, 1.665)):
        f.pad(n, x, 0, 1.78, 1.93, rr=0.1)
    f.rect(-1.6, -0.8, 1.6, 0.8, 'F.Fab')
    f.rect(-2.81, -1.22, 2.81, 1.22, 'F.CrtYd')
    for y in (-0.92, 0.92):
        f.line(-0.45, y, 0.45, y, 'F.SilkS')
    f.text('${REFERENCE}', 0, 0, 'F.Fab', size=0.8, thickness=0.12)
    model = 'R_1206_3216Metric.step'
    shutil.copyfile(os.path.join(K.SHARE, '3dmodels', 'Resistor_SMD.3dshapes', model), os.path.join(K.LIB, '3d_models', model))
    f.model(model)
    f.save()


def mounting_hole():
    """A bare hole for the third screw. The circles are the head of the pan screw, 3.2 mm, and the room that it wants."""
    stock, name = 'MountingHole_2.2mm_M2', 'MountingHole_1.7mm_M1.6'
    t = open(os.path.join(K.SHARE, 'footprints', 'MountingHole.pretty', stock + '.kicad_mod'), encoding='utf-8').read()
    for a, b in ((stock, name), ('Mounting Hole 2.2mm, M2, no annular, generated by kicad-footprint-generator mountinghole.py',
                                 "Mounting hole 1.7 mm for M1.6, no copper. KiCad's M2 footprint, made smaller"),
                 ('mountinghole M2', 'mountinghole M1.6'), ('(size 2.2 2.2)', '(size 1.7 1.7)'), ('(drill 2.2)', '(drill 1.7)'),
                 ('(end 2.2 0)', '(end 1.6 0)'), ('(end 2.45 0)', '(end 1.85 0)')):
        assert a in t, a
        t = t.replace(a, b)
    with open(os.path.join(K.LIB, 'lib_fp', 'fn_mechanicals_misc.pretty', name + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print('footprint fn_mechanicals_misc:%s' % name)


def main():
    K.write_symbols('fn_power_management', [bq_symbol(), efuse_symbol()])
    drz_footprint()
    model = 'WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step'
    shutil.copyfile(os.path.join(K.SHARE, '3dmodels', 'Package_SON.3dshapes', model), os.path.join(K.LIB, '3d_models', model))
    borrow('fn_power_management', 'Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm',
           'Package_SON.pretty/Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm', model, "3D model: KiCad's generic WSON-8")
    K.box_step('Littelfuse_NANO2_451_standin.step', 6.1, 2.69, 2.69)
    borrow('fn_protection', 'Littelfuse_NANO2_451_453', 'Fuse.pretty/Fuse_Littelfuse-NANO2-451_453',
           'Littelfuse_NANO2_451_standin.step', '3D model: a 6.1 x 2.69 x 2.69 mm box, a stand-in')
    thermistor_footprint()
    shunt_footprint()
    mounting_hole()


if __name__ == '__main__':
    main()

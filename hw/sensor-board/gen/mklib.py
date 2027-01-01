#!/usr/bin/env python3
"""mklib: write the parts board B needs that KiCad lacks into hw/lib.

    python3 hw/sensor-board/gen/mklib.py            (needs KiCad 10: kicad-cli and the stock libraries)

  fn_sensors           IMX585-AAMJ1 (symbol, two units) and Sony_LGA-122_20x16.8mm_P1.5mm (footprint), stand-in body
  fn_passives          R_0402_1005Metric_NoPaste, for the strap that is not fitted
  fn_power_management  Texas_DQN0004A_X2SON-4_1x1mm: KiCad's X2SON-4 footprint with a stand-in body, because the
                       3D model KiCad names for it is not in KiCad's libraries. The TPS62824A uses board C's symbol
                       and footprint of the TPS62826A
"""
import os
import re

import imx585 as X
import shared

M = shared.mklib()
DS = 'https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf'
FP = 'Sony_LGA-122_20x16.8mm_P1.5mm'


def kind(sym):
    if sym.startswith('DMO') or sym.startswith('DCK'):
        return 'output'
    if sym in ('XVS', 'XHS', 'SDA'):
        return 'bidirectional'
    if sym.startswith(('TVMON', 'TOUT')):
        return 'no_connect'
    if sym.startswith('V') and X.supply(sym):
        return 'power_in'
    if sym.startswith('V'):
        return 'passive'                                # VLOADLM, VRHT, VRLFR, VRLST: a capacitor each
    return 'input'


PAD = 5.08                                   # length of a pin that carries a pad number: "K10" is 3.9 mm wide


def symbol():
    at = {}
    for p, s in X.PIN.items():
        at.setdefault(s, []).append(p)
    one = lambda s: at[s][0]                                                         # noqa: E731
    left = ['INCK', None, 'XCLR', 'XMASTER', None, 'XVS', 'XHS', None, 'SCL', 'SDA', 'SLAMODE0', 'SLAMODE1', None,
            'VLOADLM', 'VRHT', 'VRLFR', 'VRLST']
    right = []
    for lane in ('DMO1', 'DMO2', 'DMO3', 'DMO4', 'DCK1'):
        right += [lane + 'P', lane + 'N', None]
    right += ['TENABLE']
    top = 8 * 2.54
    half = 17.78 - PAD
    u1 = [M.rect(-half, top + 2.54, half, -top - 2.54)]
    for i, s in enumerate(left):
        if s:
            u1.append(M.pin(kind(s), -17.78, top - i * 2.54, 0, s, one(s), length=PAD))
    for i, s in enumerate(right):
        if s:
            u1.append(M.pin('no_connect' if s == 'TENABLE' else kind(s), 17.78, top - i * 2.54, 180, s, one(s), length=PAD))
    # unit 2: supplies, one visible pin per supply group, its other pads stacked on it; open pins on the right
    vdd = []
    for s in ('VDDHPX', 'VDDHCM', 'VDDHDA', 'VDDHCP', 'VDDSUB', None, 'VDDMIO', 'VDDMIF', None,
              'VDDLSC', 'VDDLCN', 'VDDLPL1', 'VDDLPL2', 'VDDLIF'):
        vdd.append(s)
    opens = ['DMO5', 'DMO6', 'DMO7', 'DMO8', 'DCK2']
    opens = [o + e for o in opens for e in 'PN'] + ['TOUT%d' % i for i in range(6)] + ['TVMON1', 'TVMON2']
    top2 = 9 * 2.54
    u2 = [M.rect(-half, top2 + 5.08, half, -top2 - 2.54), M.text('LEAVE OPEN', half - 6.35, top2 + 2.9)]
    for i, s in enumerate(vdd):
        if s:
            u2 += M.stack('power_in', -17.78, top2 - i * 2.54, 0, s, at[s], PAD)
    for i, s in enumerate(opens):
        u2.append(M.pin('no_connect', 17.78, top2 - i * 2.54, 180, s, one(s), length=PAD))
    gnd = [p for p, s in X.PIN.items() if s.startswith('VSS')]
    u2 += M.stack('power_in', -5.08, -top2 - 5.08, 90, 'VSS', gnd)
    u2 += M.stack('passive', 0, -top2 - 5.08, 90, 'NC(GND)', at['NC'])
    M.write_symbols('fn_sensors', [M.symbol(
        'IMX585-AAMJ1', 'U', 'fn_sensors:' + FP, DS,
        'Sony IMX585-AAMJ1, STARVIS 2 monochrome image sensor, 1/1.2 inch, 3840 x 2160, 2.9 um, MIPI CSI-2. '
        '3.3 V, 1.8 V and 1.1 V supplies. Pin list as in StarlightEye (MIT licence, Will Whang) and in the data sheet. '
        'N.C. pins may be connected to ground', 'image sensor CMOS monochrome STARVIS MIPI CSI-2',
        {1: u1, 2: u2}, (-half, top2 + 6.35), (0, top2 + 6.35))])


def footprint():
    f = M.Fp('fn_sensors', FP,
             'Sony IMX585 LGA, 122 lands, 20.0 x 16.8 mm, 1.5 mm grid. Lands 0.9 mm round and four of 2.4 mm at the corners, '
             'as on StarlightEye (MIT licence, Will Whang, https://github.com/will127534/StarlightEye), which is built and sold, '
             'and in the package drawing of Sony\'s data sheet (page 54, compared 2026-12-24). The optical centre is the package centre '
             'within 0.075 mm. 3D model: a stand-in as large as the sensor, 20 x 16.8 x 2.62 mm (+-0.2 high)', 'Sony IMX585 image sensor LGA 122')
    f.header(-9.6, 9.6, DS)
    f.out[7] = f.out[7].replace('(layer "F.SilkS")', '(layer "F.SilkS")\n\t\t(hide yes)')
    for p in X.PIN:
        x, y = X.pad_xy(p)
        f.pad(p, x, y, *((2.4, 2.4, 0.1) if p in X.CORNERS else (0.9, 0.9, 0.5)))
    f.rect(-10.0, -8.4, 10.0, 8.4, 'F.Fab')
    f.line(10.0, -7.4, 9.0, -8.4, 'F.Fab')                  # corner A1
    f.rect(-10.25, -8.65, 10.25, 8.65, 'F.CrtYd')
    f.rect(-5.59, -3.16, 5.59, 3.16, 'F.Fab')               # the image, 3856 x 2180 pixels of 2.9 um
    for sx in (-1, 1):                                      # corners of the package, clear of the lands
        for sy in (-1, 1):
            f.line(sx * 8.2, sy * 8.6, sx * 7.2, sy * 8.6, 'F.SilkS')
            f.line(sx * 10.2, sy * 8.1, sx * 10.2, sy * 7.1, 'F.SilkS')
    f.circle(10.75, -7.6, 0.15, 'F.SilkS', w=0.3)           # corner A1
    f.text('${REFERENCE}', 0, 0, 'F.Fab')
    f.model('Sony_IMX585_standin.step')
    f.save()
    M.box_step('Sony_IMX585_standin.step', 20.0, 16.8, 2.62)


def x2son():
    stock, name = 'Texas_X2SON-4_1x1mm_P0.65mm', 'Texas_DQN0004A_X2SON-4_1x1mm'
    t = open(os.path.join(M.SHARE, 'footprints', 'Package_SON.pretty', stock + '.kicad_mod'), encoding='utf-8').read()
    t = t.replace('"%s"' % stock, '"%s"' % name)
    t = re.sub(r'\(descr "', '(descr "KiCad\'s footprint with a stand-in 3D model, a 1 x 1 x 0.4 mm box. ', t, count=1)
    t = re.sub(r'\(model "[^"]*"', '(model "%sTexas_DQN0004A_standin.step"' % M.MODEL, t)
    assert '(size 0.58 0.58)' in t                         # centre pad: 0.15 mm from the pins, the fab's floor, not 0.12
    t = t.replace('(size 0.58 0.58)', '(size 0.51 0.51)')
    with open(os.path.join(M.LIB, 'lib_fp', 'fn_power_management.pretty', name + '.kicad_mod'), 'w', encoding='utf-8',
              newline='\n') as f:
        f.write(t)
    print('footprint fn_power_management:%s' % name)
    M.box_step('Texas_DQN0004A_standin.step', 1.0, 1.0, 0.4)


def no_paste():
    """KiCad's 0402 resistor without paste, for a place that stays empty: paste on bare pads leaves solder balls."""
    stock, name = 'R_0402_1005Metric', 'R_0402_1005Metric_NoPaste'
    t = open(os.path.join(M.SHARE, 'footprints', 'Resistor_SMD.pretty', stock + '.kicad_mod'), encoding='utf-8').read()
    t = t.replace('"%s"' % stock, '"%s"' % name)
    t = re.sub(r'\(descr "', '(descr "KiCad\'s footprint without solder paste, for a place that stays empty (DNP). ', t, count=1)
    assert t.count(' "F.Paste"') == 2
    t = t.replace(' "F.Paste"', '')
    with open(os.path.join(M.LIB, 'lib_fp', 'fn_passives.pretty', name + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print('footprint fn_passives:%s' % name)


if __name__ == '__main__':
    X.check()
    symbol()
    footprint()
    x2son()
    no_paste()

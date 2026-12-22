#!/usr/bin/env python3
"""mklib: write the library parts of the two flexes into hw/lib.

    python3 hw/thermal-flex/gen/mklib.py            (needs KiCad 10: kicad-cli and the stock libraries)

  fn_connectors   Flex_Tail_FH26-39 (symbol), Flex_Tail_FH26-39_P0.3mm (footprint): the end of a flex that goes into a
                  Hirose FH26W-39S-0.3SHW(60). Copper only, nothing is fitted
                  Hirose_DF40C-80DS-0.4V_Boson (footprint): the mate of the thermal core's connector, 1.5 mm stack
  3d_models       a stand-in body for the DF40C receptacle

Change a part here and run the script again; do not edit its files in hw/lib.
"""
import os
import re

import shared

M = shared.mklib()
D, S = M.D, M.S
FH26_DS = 'https://www.hirose.com/en/product/p/CL0580-2412-8-60'
DF40_DS = 'https://www.hirose.com/en/product/series/DF40'
WAYS, PITCH = 39, 0.3
TAIL = 'Flex_Tail_FH26-39_P0.3mm'
END = 2.6                                       # the pads run this far from the tip, just under the coverlay's edge


def contact_x(n):
    """Contact n of a tail whose tip points up, seen on the contact face: number 1 is at the right."""
    return round((WAYS - 1) / 2 * PITCH - PITCH * (n - 1), 4)


def tail_symbol():
    top = (WAYS - 1) / 2 * 2.54
    u = [M.rect(-2.54, top + 2.54, 5.08, -top - 2.54)]
    for i in range(WAYS):
        u.append(M.pin('passive', -5.08, top - i * 2.54, 0, '', i + 1))
    return M.symbol('Flex_Tail_FH26-39', 'J', 'fn_connectors:' + TAIL, FH26_DS,
                    'End of a flex for Hirose FH26W-39S-0.3SHW(60): 39 contacts, 0.3 mm pitch, in two staggered rows. '
                    'Part of the flex itself: nothing is fitted. Pin n goes to contact n of the connector.',
                    'flex tail FPC FH26 0.3mm 39', {1: u}, (-2.54, top + 3.81), (-2.54, -top - 3.81),
                    extra=())


def tail_footprint():
    """Hirose's recommended FPC, drawing EDC3-323714-05 sheet 2, for 39 contacts. The flex runs to +y. The numbers are distances
    from the tip; the origin is the middle of the contacts, where a position file expects it."""
    o = shared.TAIL_ORIGIN
    f = M.Fp('fn_connectors', TAIL,
             'End of a flex for the Hirose FH26W-39S-0.3SHW(60) connector: 39 contacts at 0.3 mm in two staggered rows, '
             "copper as in Hirose's drawing EDC3-323714-05, sheet 2. Tip at y = -%s, seen on the contact face, contact 1 " % M.fnum(o) +
             'at the right when the tip points up. The flex is 12.0 mm wide +-0.05, 0.20 mm thick +-0.03 over the '
             'stiffener, corner radius 0.2. Coverlay opens to 2.5 mm from the tip, stiffener on the other face to '
             '3.0 mm at least. Copper only, no part and no paste', 'flex tail FPC Hirose FH26 0.3mm 39',
             attr='smd exclude_from_pos_files exclude_from_bom allow_soldermask_bridges')
    f.header(4.4 - o, 5.6 - o, FH26_DS)
    for n in range(1, WAYS + 1):
        if n % 2:                                                       # the row next to the tip
            p = [(-.15, .3), (.15, .3), (.15, 1.0), (.05, 1.1), (.05, 2.1), (.1, 2.25), (.1, END),
                 (-.1, END), (-.1, 2.25), (-.05, 2.1), (-.05, 1.1), (-.15, 1.0)]
            if n == 1:                                                  # the outer edges of the end contacts are straight
                p = [(-.15, .3), (.15, .3), (.15, END), (-.1, END), (-.1, 2.25), (-.05, 2.1), (-.05, 1.1), (-.15, 1.0)]
            if n == WAYS:
                p = [(-.15, .3), (.15, .3), (.15, 1.0), (.05, 1.1), (.05, 2.1), (.1, 2.25), (.1, END), (-.15, END)]
            at = 0.65
        else:                                                           # the row behind it
            p = [(-.05, 1.0), (.05, 1.0), (.15, 1.1), (.15, 2.1), (.1, 2.25), (.1, END), (-.1, END), (-.1, 2.25),
                 (-.15, 2.1), (-.15, 1.1)]
            at = 1.6
        pts = ' '.join('(xy %s %s)' % (M.fnum(x), M.fnum(y - at)) for x, y in p)
        f.out.append('\t(pad "%d" smd custom\n\t\t(at %s %s)\n\t\t(size 0.09 0.4)\n\t\t(layers "F.Cu")\n'
                     '\t\t(options\n\t\t\t(clearance outline)\n\t\t\t(anchor rect)\n\t\t)\n'
                     '\t\t(primitives\n\t\t\t(gr_poly\n\t\t\t\t(pts\n\t\t\t\t\t%s\n\t\t\t\t)\n\t\t\t\t(width 0)\n\t\t\t\t(fill yes)\n'
                     '\t\t\t)\n\t\t)\n\t\t(uuid "%s")\n\t)' % (n, M.fnum(contact_x(n)), M.fnum(at - o), pts, f._u()))
    # one window in the coverlay over all contacts, past the board's edges
    f.out.append('\t(fp_poly\n\t\t(pts\n\t\t\t(xy -6.2 %s) (xy 6.2 %s) (xy 6.2 %s) (xy -6.2 %s)\n\t\t)\n\t\t(stroke\n'
                 '\t\t\t(width 0)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n\t\t(layer "F.Mask")\n\t\t(uuid "%s")\n\t)'
                 % (*(M.fnum(y - o) for y in (-0.2, -0.2, 2.5, 2.5)), f._u()))
    f.rect(-6.0, -o, 6.0, 3.2 - o, 'F.Fab')
    f.line(-6.6, 2.15 - o, 6.6, 2.15 - o, 'F.Fab')                              # how far it goes into the connector
    f.rect(-6.25, -0.25 - o, 6.25, 3.3 - o, 'F.CrtYd')
    f.text('${REFERENCE}', 0, 3.9 - o, 'F.Fab', size=0.8, thickness=0.12)
    f.out.append('\t(embedded_fonts no)')
    f.save()


def df40c_footprint():
    """KiCad's DF40C-80DS land with the pads numbered as the Boson numbers them (see boson_footprint in board C)."""
    src = os.path.join(M.SHARE, 'footprints', 'Connector_Hirose_DF40.pretty', 'Hirose_DF40C-80DS-0.4V_2x40_P0.4mm.kicad_mod')
    t = open(src, encoding='utf-8').read()
    name = 'Hirose_DF40C-80DS-0.4V_Boson'

    def flip(m):
        return '(%s %s %s' % (m.group(1), m.group(2), M.fnum(-float(m.group(3))))
    t = re.sub(r'\((at|start|end|mid|center|xy) (-?[\d.]+) (-?[\d.]+)', flip, t)
    t = t.replace('"Hirose_DF40C-80DS-0.4V_2x40_P0.4mm"', '"%s"' % name)
    t = re.sub(r'\(descr "[^"]*"\)',
               '(descr "Hirose DF40C-80DS-0.4V(51), the mate of the Boson and Boson+ main connector, 1.5 mm stack. '
               "KiCad's land for the part, with the pads numbered as the Boson datasheet numbers its pins (figure 5): "
               'odd pins on the row toward the top of the camera, pin 1 at the left seen from the face the part is on. '
               'BEFORE A CORE IS PLUGGED IN: check pins 1, 3, 5, 7 (GND) and 2, 4, 6, 8 (3V3) against the core. '
               '3D model: an 18.6 x 3.4 x 1.4 mm box, a stand-in")', t)
    t = re.sub(r'\(model "[^"]*"', '(model "%s%s"' % (M.MODEL, 'Hirose_DF40C_80DS_standin.step'), t)
    # the coverlay cannot keep a 0.2 mm web between 0.4 mm pads: one window over each row
    u = M.Fp('fn_connectors', name + ' windows', '', '')
    win = ''.join('\t(fp_poly\n\t\t(pts\n\t\t\t(xy -8 %s) (xy 8 %s) (xy 8 %s) (xy -8 %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n'
                  '\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n\t\t(layer "F.Mask")\n\t\t(uuid "%s")\n\t)\n' % (a, a, b, b, u._u())
                  for a, b in ((-1.96, -1.12), (1.12, 1.96)))
    t, n = re.subn(r'\n\t\(attr smd\)', '\n\t(attr smd allow_soldermask_bridges)', t)
    assert n == 1
    t = t.replace('\t(pad "', win + '\t(pad "', 1)
    i = t.rindex('\t(embedded_fonts') if '\t(embedded_fonts' in t else t.rindex('\t(model')
    t = t[:i] + M.contact_areas(name, 0.75) + t[i:]                                  # drawing EDC3-311352-00: 1.5 mm
    path = os.path.join(M.LIB, 'lib_fp', 'fn_connectors.pretty', name + '.kicad_mod')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    pads = dict(re.findall(r'\(pad "(\d+)" smd roundrect\s+\(at (-?[\d.]+ -?[\d.]+)', t))
    assert pads['1'] == '-7.8 -1.54' and pads['2'] == '-7.8 1.54' and pads['79'] == '7.8 -1.54', pads['1']
    print('footprint fn_connectors:%s (pad 1 at %s, pad 2 at %s)' % (name, pads['1'], pads['2']))
    M.box_step('Hirose_DF40C_80DS_standin.step', 18.6, 3.38, 1.4)


def main():
    M.write_symbols('fn_connectors', [tail_symbol()])
    tail_footprint()
    df40c_footprint()


if __name__ == '__main__':
    main()

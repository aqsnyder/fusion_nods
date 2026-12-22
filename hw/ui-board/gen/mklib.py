#!/usr/bin/env python3
"""mklib: write the two parts board F needs that KiCad has no 3D model for into hw/lib.

    python3 hw/ui-board/gen/mklib.py            (needs KiCad 10: kicad-cli and the stock libraries)

  fn_connectors  Molex_Pico-EZmate_78171-0002 and -0004: KiCad's own footprints, with the courtyard drawn 0.15 mm
                 outside the body and a 3D model that is in this repository
  3d_models      stand-in boxes for the mated pair, 1.55 mm high (KiCad names a model for these but ships none)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'thermal-adapter', 'gen'))
import mklib as M  # noqa: E402  (board C's library writer: paths, box_step)


def ezmate(n):
    name = 'Molex_Pico-EZmate_78171-%04d' % n
    stock = '%s_1x%02d-1MP_P1.20mm_Vertical' % (name, n)
    t = open(os.path.join(M.SHARE, 'footprints', 'Connector_Molex.pretty', stock + '.kicad_mod'), encoding='utf-8').read()
    t = t.replace('"%s"' % stock, '"%s"' % name)
    half = 0.9 + 0.6 * n                                       # half the body's width; the body is 4.5 mm deep
    y0, y1 = -1.98, 2.52
    t = re.sub(r'\t\(fp_(?:line|rect|poly)\n(?:\t\t.*\n)*?\t\t\(layer "F.CrtYd"\)\n(?:\t\t.*\n)*?\t\)\n', '', t)
    assert 'F.CrtYd' not in t
    x, top, bot = half + 0.15, min(y0, -2.3) - 0.15, y1 + 0.15  # the signal pads reach 0.3 mm past the body
    court = ('\t(fp_rect\n\t\t(start %.2f %.2f)\n\t\t(end %.2f %.2f)\n\t\t(stroke\n\t\t\t(width 0.05)\n\t\t\t(type solid)\n'
             '\t\t)\n\t\t(fill no)\n\t\t(layer "F.CrtYd")\n\t\t(uuid "%s")\n\t)\n'
             % (-x, top, x, bot, M.uid('fn_connectors:%s:courtyard' % name)))
    model = '%s_standin.step' % name
    t = re.sub(r'\(model "[^"]*"\s*\(offset\s*\(xyz [^)]*\)', '(model "%s%s"\n\t\t(offset\n\t\t\t(xyz 0 %.2f 0)'
               % (M.MODEL, model, -(y0 + y1) / 2), t)
    i = t.index('\t(model') if '\t(embedded_fonts' not in t else min(t.index('\t(embedded_fonts'), t.index('\t(model'))
    t = t[:i] + court + t[i:]
    t = re.sub(r'\(descr "', '(descr "3D model: a %.1f x 4.5 x 1.55 mm box for the mated pair, a stand-in. ' % (2 * half), t, count=1)
    path = os.path.join(M.LIB, 'lib_fp', 'fn_connectors.pretty', name + '.kicad_mod')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print('footprint fn_connectors:%s' % name)
    M.box_step(model, 2 * half, y1 - y0, 1.55)


if __name__ == '__main__':
    ezmate(2)
    ezmate(4)

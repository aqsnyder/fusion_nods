#!/usr/bin/env python3
"""mklib: write the infrared LED's footprint into hw/lib.

    python3 hw/led-boards/gen/mklib.py            (needs KiCad 10: kicad-cli and the stock libraries)

THE LAND PATTERN IS PROVISIONAL. The maker's drawing is a picture inside a PDF that this machine could not open, so the
three pads below are an estimate from the package size (3.75 mm square, three pads: anode, heat sink, cathode). Put the
numbers of "Recommended solder pad" in SFH 4715B's datasheet into LAND before anything is ordered (Q-70).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'thermal-flex', 'gen'))
import shared                                                                                             # noqa: E402

M = shared.mklib()
DS = 'https://look.ams-osram.com/asset/f713c97d-5305-4991-9b77-d3424ad3044a/SFH-4715B.pdf'
NAME = 'OSLON_Black_3.75x3.75mm_PROVISIONAL'
LAND = {'2': (-1.45, 0, 0.6, 3.2), '3': (0, 0, 1.5, 3.2), '1': (1.45, 0, 0.6, 3.2)}       # pad: x, y, width, height


def main():
    f = M.Fp('fn_optoelectronics_displays', NAME,
             'ams OSRAM OSLON Black, for example SFH 4715B: 3.75 mm square, 2.29 mm high, pad 1 cathode, 2 anode, 3 heat sink. '
             'PROVISIONAL LAND PATTERN: check it against the datasheet before an order. 3D model: a box, a stand-in',
             'LED infrared OSLON Black SFH 4715B', attr='smd')
    f.header(-2.9, 2.9, DS)
    for n, (x, y, w, h) in LAND.items():
        f.out.append('\t(pad "%s" smd roundrect\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(layers "F.Cu" "F.Mask" "F.Paste")\n'
                     '\t\t(roundrect_rratio 0.1)\n\t\t(uuid "%s")\n\t)' % (n, M.fnum(x), M.fnum(y), M.fnum(w), M.fnum(h), f._u()))
    f.rect(-1.875, -1.875, 1.875, 1.875, 'F.Fab')
    f.line(-1.875, -0.875, -0.875, -1.875, 'F.Fab')
    f.rect(-1.975, -1.975, 1.975, 1.975, 'F.CrtYd')
    f.model('OSLON_Black_standin.step')
    f.save()
    M.box_step('OSLON_Black_standin.step', 3.75, 3.75, 2.29)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""mklib: write the infrared LED's footprint into hw/lib.

    python3 hw/led-boards/gen/mklib.py            (needs KiCad 10: kicad-cli and the stock libraries)

Pads, solder mask and paste are the "Recommended Solder Pad" of the SFH 4715B datasheet, version 1.3 (2026-10-08), page 12,
drawing E062.3010.91-06: three pads in a 2.8 x 2.8 mm field, the cathode 0.55 mm, the anode 1.0 mm in the middle and a second
anode pad of 0.55 mm. The copper around them is meant to be larger, so the solder mask ends exactly at the pads. The paste is
smaller than the pads, with a gap of 0.3 mm in the middle one.

Here the maker's drawing is turned by 90 degrees clockwise: the cathode is on the right, and the two marks on top of the
package are at the bottom.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'thermal-flex', 'gen'))
import shared                                                                                             # noqa: E402

M = shared.mklib()
DS = 'https://look.ams-osram.com/m/1205c28e2c06128c/original/SFH-4715B.pdf'
NAME = 'OSRAM_OSLON-Black_SFH4715B_3.75x3.75mm'
LAND = {'1': (1.125, 0, 0.55, 2.8), '2': (-1.125, 0, 0.55, 2.8), '3': (0, 0, 1.0, 2.8)}   # pad: x, y, width, height
PASTE = [(1.1, 0, 0.4, 2.6), (-1.1, 0, 0.4, 2.6), (0, -0.725, 0.9, 1.15), (0, 0.725, 0.9, 1.15)]
MARKS = [(-1.36, 1.57, 0.6, 0.2), (1.36, 1.57, 0.6, 0.2)]                                 # on top of the package, scaled


def main():
    f = M.Fp('fn_optoelectronics_displays', NAME,
             'ams OSRAM OSLON Black SFH 4715B, 3.75 mm square, 2.29 mm high. Pad 1 cathode, pads 2 and 3 anode, joined inside the '
             'LED. Pads, mask and paste after drawing E062.3010.91-06 in the datasheet, version 1.3. The two package marks on the '
             'Fab layer show which way round it lies. 3D model: a box, a stand-in',
             'LED infrared OSLON Black SFH 4715B', attr='smd')
    f.header(-2.9, 2.9, DS)
    for n, (x, y, w, h) in LAND.items():
        f.out.append('\t(pad "%s" smd rect\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(layers "F.Cu" "F.Mask")\n'
                     '\t\t(solder_mask_margin 0)\n\t\t(zone_connect 2)\n\t\t(uuid "%s")\n\t)'
                     % (n, M.fnum(x), M.fnum(y), M.fnum(w), M.fnum(h), f._u()))
    for x, y, w, h in PASTE:
        f.out.append('\t(pad "" smd rect\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(layers "F.Paste")\n\t\t(uuid "%s")\n\t)'
                     % (M.fnum(x), M.fnum(y), M.fnum(w), M.fnum(h), f._u()))
    f.rect(-1.875, -1.875, 1.875, 1.875, 'F.Fab')
    f.circle(0, 0, 1.38, 'F.Fab', 0.1)
    for x, y, w, h in MARKS:
        f.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 'F.Fab')
    f.text('${REFERENCE}', 0, 0, 'F.Fab', size=0.8, thickness=0.12)
    f.rect(-1.975, -1.975, 1.975, 1.975, 'F.CrtYd')
    f.model('OSLON_Black_standin.step')
    f.save()
    M.box_step('OSLON_Black_standin.step', 3.75, 3.75, 2.29)


if __name__ == '__main__':
    main()

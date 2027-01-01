"""The architecture drawing of the camera flex. hw/tools/archdiagram.py draws and checks it, and
hw/tools/frontpages.py puts it on the board's Architecture page. Millimetres on the page, y down."""
import os

from archdiagram import Diagram

W, H = 380.0, 252.0
SPLIT = (200.0, 204.0)                       # the title block covers what is right of and below this point
NAME = os.path.splitext(os.path.basename(__file__))[0]


def build():
    d = Diagram(NAME, 'Architecture', W, H, keepout=(SPLIT[0], SPLIT[1], W, H))
    d.split = SPLIT
    d.legend_text['bundle'] = 'n lines or pairs drawn as one'
    d.line_class('csi', 'rgb(0, 194, 194)', 'MIPI CSI-2: pairs of 100 ohm')

    d.region(4, 4, 56, 196, 'CAMERA')
    j1 = d.block('J1', 10, 16, 44, 'To board B, J1', ['For a Hirose FH26W,', '39 way, 0.3 mm'], h=180, note=1)
    d.region(320, 4, 56, 196, 'MAIN BOARD')
    j2 = d.block('J2', 326, 16, 44, 'To board A, J6 or J7', ['For a Hirose FH26W,', '39 way, 0.3 mm'], h=180, note=1)
    d.region(66, 4, 248, 196, 'ON THE FLEX: COPPER ONLY')

    rows = ((40, 'csi', 'D0 to D3', 'D0 to D3', 'end', 4), (54, 'csi', 'CLK', 'CLK', 'end', 0),
            (74, 'clock', 'INCK', 'INCK', 'start', 0), (88, 'ctl', 'XVS, XHS, XCLR', 'XVS, XHS, XCLR', 'start', 3),
            (102, 'ctl', 'EN', 'EN', 'start', 0), (116, 'bus', 'SCL, SDA', 'SCL, SDA', 'both', 0),
            (136, 'power', '3.8 V', 'VCAM, 3.8 V', 'start', 0), (156, 'gnd', 'GND', 'GND', 'none', 0))
    for y, cls, name, there, arrow, n in rows:
        d.line(cls, [j1.pin('r', y, name), j2.pin('l', y, there)], arrow=arrow, n={'n': n, 't': 0.2} if n else None,
               label={'s': '0.3 A at most', 'at': 'above', 't': 0.5} if cls == 'power' else
               {'s': 'a whole plane on the back, but not in the last 3 mm at either end', 'at': 'above', 't': 0.5} if cls == 'gnd' else None)
    d.note(2, 190, 150)

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'Contact n at one end is contact 40 - n at the other. The same flex serves both eyes.',
        2: 'Hirose advises against copper on both sides of a flex beside this connector.'})
    return d

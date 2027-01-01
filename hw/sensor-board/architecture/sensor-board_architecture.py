"""The architecture drawing of board B, the camera's sensor board. hw/tools/archdiagram.py draws and checks it, and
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
    d.rail_sample = ('+3V8', 'power')
    d.line_class('csi', 'rgb(0, 194, 194)', 'MIPI CSI-2: pairs of 100 ohm')
    d.legend_text['pill'] = 'Resistor or bead in the line'

    # ---- the plug and the sensor
    d.region(4, 4, 56, 196, 'CAMERA FLEX')
    j1 = d.block('J1', 10, 16, 44, 'To board A', ['J1: Hirose FH26W,', '39 way, 0.3 mm'], h=180, note=1)
    d.region(320, 4, 56, 196, 'IMAGE SENSOR')
    u1 = d.block('U1', 326, 16, 44, 'IMX585, monochrome', ['U1 IMX585-AAMJ1,', '3840 x 2160, I2C 0x1A'], h=180, note=2)
    d.line('csi', [j1.pin('r', 38, 'CSI-2'), u1.pin('l', 38, 'CSI-2')], arrow='start', n={'n': 5, 't': 0.2},
           label={'s': 'four lanes and a clock', 'at': 'above', 't': 0.55})

    # ---- clock, sync, reset, I2C
    d.region(66, 48, 248, 88, 'CLOCK, SYNC AND RESET')
    for y, net, cls, down, x, series in ((62, 'INCK', 'clock', 'R16', 160, None), (74, 'XVS', 'ctl', 'R17', 176, 'R3'),
                                         (86, 'XHS', 'ctl', 'R18', 192, 'R4'), (98, 'XCLR', 'ctl', 'R7', 208, None)):
        a, b = j1.pin('r', y, 'CAM_' + net), u1.pin('l', y, net)
        if series:
            r = d.pill(series, 120, y, series)
            d.line(cls, [a, r.L()], arrow='none')
            d.line(cls, [r.R(), b])
        else:
            d.line(cls, [a, b])
        p = d.pill(down, x, y + 4.6, down)
        d.line(cls, [(x, y), p.T()], arrow='none', dot='s')
        d.gnd(x, p.y2)
    d.note(3, 168, 66.6)
    d.line('bus', [j1.pin('r', 110, 'CAM_SCL, SDA'), u1.pin('l', 110, 'SCL, SDA')])
    f = d.flag('+1V8 pull', 236, 103.4, '+1V8')
    d.line('bus', [f.B(), (236, 110)], arrow='none', dot='e', label={'s': 'R5, R6', 'at': 'right'})
    strap = d.block('R1', 210, 119, 60, 'Sync slave', ['R1 to 1.8 V: the FPGA sends the', 'sync, the same to both eyes'], note=4)
    d.line('ctl', [strap.R(), u1.pin('l', strap.cy, 'XMASTER')])

    # ---- the supplies and their order
    d.region(66, 140, 248, 62, 'REGULATORS')
    seq = d.block('order', 76, 152, 48, 'Supply order', ['R11 to R13, C60 to C62,', 'D1, D2. On: 1.1, 1.8, 3.3 V,', 'off in reverse, no firmware'],
                  h=32, note=5)
    d.line('ctl', [j1.pin('r', seq.cy, 'CAM_EN'), seq.L()])
    f = d.flag('+3V8 in', 82, 194, '+3V8')
    d.line('power', [j1.pin('r', 194, '+3V8'), f.L()], arrow='none')
    rows = (('U2', 150, '1.1 V buck', ['U2 TPS62824A,', '2.2 MHz, always PWM'], 'EN_1V1', '1.1 V, digital'),
            ('U3', 167, '1.8 V regulator', ['U3 TPS7A2018, waits', 'until 1.1 V is good'], 'EN_1V8', '1.8 V, interface'),
            ('U4', 184, '3.3 V regulator', ['U4 TPS7A2033,', '7 uV rms of noise'], 'EN_3V3', '3.3 V, analogue'))
    for k, (ref, y, title, lines, en, out) in enumerate(rows):
        u = d.block(ref, 216, y, 48, title, lines)
        f = d.flag('+3V8 ' + ref, 176, u.cy - 2.8, '+3V8')
        if ref == 'U4':
            fb = d.pill('FB1', 196, u.cy - 2.8, 'FB1')
            d.line('power', [f.R(), fb.L()], arrow='none')
            d.line('power', [fb.R(), u.L(dy=-2.8)])
        else:
            d.line('power', [f.R(), u.L(dy=-2.8)])
        x, start = 136, (u.cy + 2.8, 168, 178)[k]
        way = [seq.R(start), u.L(dy=2.8)] if k == 0 else [seq.R(start), (x, start), (x, u.cy + 2.8), u.L(dy=2.8)]
        d.line('ctl', way, label={'s': en, 'seg': len(way) - 2, 'at': 'below', 'x': 150})
        d.line('power', [u.R(), u1.pin('l', u.cy, out)])

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'Pin n is pin 40 - n on board A. In a pair, P is the even pin.',
        2: '1.0 W at most: it needs the camera cell as its heat sink.',
        3: '2.2 k to ground: low while the FPGA loads. R10 does it for CAM_EN.',
        4: 'R2 instead of R1 makes it the master. Never fit both.',
        5: 'Keep 3.8 V on for 0.2 s after CAM_EN goes low.'})
    return d

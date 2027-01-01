"""The architecture drawing of the screen adapter, which joins a screen board to the development kit. hw/tools/archdiagram.py
draws and checks it, and hw/tools/frontpages.py puts it on the board's Architecture page. Millimetres on the page, y down."""
import os

from archdiagram import Diagram

W, H = 380.0, 252.0
SPLIT = (200.0, 204.0)                       # the title block covers what is right of and below this point
NAME = os.path.splitext(os.path.basename(__file__))[0]


def build():
    d = Diagram(NAME, 'Architecture', W, H, keepout=(SPLIT[0], SPLIT[1], W, H))
    d.split = SPLIT
    d.legend_text['bundle'] = 'n lines or pairs drawn as one'
    d.rail_sample = ('+1V8', 'power')
    d.line_class('dsi', 'rgb(0, 100, 160)', 'MIPI DSI: pairs of 100 ohm')
    d.legend_text['pill'] = 'Resistor or LED'

    # ---- the kit and the cable to the screen
    d.region(4, 4, 56, 196, 'TI180 KIT')
    j1 = d.block('J1', 10, 16, 44, 'Onto P3 or P4', ['J1: Samtec QTE,', '40 way, 0.8 mm'], h=180, note=1)
    d.region(320, 4, 56, 196, 'POD CABLE')
    j2 = d.block('J2', 326, 16, 44, 'To the screen board', ['J2: CABLINE-CA II,', '30 way micro-coax'], h=180, note=2)
    for y, n, what in ((36, 1, 'four lanes and a clock, straight through'), (45, 2, 'the same again')):
        d.line('dsi', [j1.pin('r', y, 'DSI port %d' % n), j2.pin('l', y, 'DSI port %d' % n)], n={'n': 5, 't': 0.2},
               label={'s': what, 'at': 'above', 't': 0.55})

    # ---- enable, reset, I2C
    d.region(66, 54, 248, 60, 'SLOW LINES, 1.8 V')
    en, rst, i2c = 67, 87, 107
    j4 = d.block('J4', 176, 72, 50, 'Header', ['J4: enable, ground, reset'], h=10)
    j5 = d.block('J5', 176, 92, 50, 'Header', ['J5: data, ground, clock'], h=10)
    d.line('ctl', [j1.pin('r', en, 'POD_EN'), j2.pin('l', en, 'POD_EN')])
    d.line('ctl', [j1.pin('r', rst, 'POD_RST_N'), j2.pin('l', rst, 'POD_RST_N')])
    d.line('bus', [j1.pin('r', i2c, 'POD_SCL, SDA'), j2.pin('l', i2c, 'POD_SCL, SDA')])
    d.line('ctl', [(201, en), j4.T(201)], arrow='none', dot='s')
    d.line('ctl', [j4.B(201), (201, rst)], arrow='none', dot='e')
    d.line('bus', [j5.B(201), (201, i2c)], arrow='none', dot='e')
    for ref, y in (('R8', en), ('R9', rst)):
        r = d.pill(ref, 112, y + 4.8, ref)
        d.line('ctl', [(112, y), r.T()], arrow='none', dot='s')
        d.gnd(112, r.y2)
    d.note(3, 121, en + 4.8)
    f = d.flag('+1V8 pull', 252, 100, '+1V8')
    d.line('bus', [f.B(), (252, i2c)], arrow='none', dot='e', label={'s': 'R6, R7', 'at': 'right'})

    # ---- the screen's supply
    d.region(66, 118, 248, 82, 'SUPPLIES')
    j3 = d.block('J3', 74, 132, 42, 'Bench supply', ['J3: 5.3 V, 1 A.', 'Reads alike both ways'])
    jp1 = d.block('JP1', 134, 132, 34, 'Which 5 V', ['JP1: EXT is J3,', 'KIT is the kit'])
    u1 = d.block('U1', 186, 132, 60, 'eFuse', ['U1 TPS25200: holds 5.25 to 5.55 V,', '1.6 to 1.9 A at most, stands 20 V'], note=4)
    d.line('power', [j3.R(), jp1.L()])
    d.line('power', [jp1.R(), u1.L()])
    d.line('power', [u1.R(), j2.pin('l', u1.cy, 'VPOD, 5.3 V')])
    d1 = d.pill('D1', 280, 152, 'D1')
    d.line('power_local', [(280, u1.cy), d1.T()], dot='s')
    d.line('power', [j1.pin('r', 155, '+5V_KIT'), (151, 155), jp1.B(151)])
    f = d.flag('+3V3 made', 88, 172, '+3V3')
    d.line('power', [j1.pin('r', 172, '3.3 V'), f.L()], arrow='none')
    jp2 = d.block('JP2', 186, 166, 60, 'Screen on', ['JP2: ON follows the kit\'s 3.3 V. Or a', 'wire from the microcontroller instead'])
    f = d.flag('+3V3 on', 160, jp2.cy, '+3V3')
    d.line('ctl', [f.R(), jp2.L()])
    d.line('ctl', [jp2.T(216), u1.B(216)], label={'s': 'SCREEN_ON', 'at': 'right'})
    u2 = d.block('U2', 108, 184, 44, '1.8 V regulator', ['U2 TLV75518'])
    f = d.flag('+3V3 U2', 88, u2.cy, '+3V3')
    d.line('power', [f.R(), u2.L()])
    f = d.flag('+1V8 made', 168, u2.cy, '+1V8')
    d.line('power', [u2.R(), f.L()], arrow='none')

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'The kit\'s lanes 0 to 4 meet the screen\'s 2, 1, clock, 0 and 3, each pair with its halves exchanged: two settings of the FPGA.',
        2: 'Contact n is contact 31 - n on the screen board.',
        3: '1 k, because the kit pulls these lines up with 10 k.',
        4: 'Set the supply to 5.3 V: the screen board wants 5.5 V at most.'})
    return d

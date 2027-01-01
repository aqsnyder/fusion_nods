"""The architecture drawing of board D, the screen board. hw/tools/archdiagram.py draws and checks it, and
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
    d.rail_sample = ('+5V', 'power')
    d.line_class('dsi', 'rgb(0, 100, 160)', 'MIPI DSI: pairs of 100 ohm')

    # ---- the two connectors
    d.region(4, 4, 56, 196, 'POD CABLE')
    j1 = d.block('J1', 10, 16, 44, 'To board A', ['J1: CABLINE-CA II,', '30 way micro-coax'], h=180, note=1)
    d.region(320, 4, 56, 196, 'SCREEN')
    j2 = d.block('J2', 326, 16, 44, 'The screen\'s tail', ['J2: JAE FF0881SA1,', '81 way, 0.2 mm'], h=180, note=2)

    # ---- the picture goes straight through
    for y, n, what in ((38, 1, 'four lanes and a clock, straight through'), (46, 2, 'the same again')):
        d.line('dsi', [j1.pin('r', y, 'DSI port %d' % n), j2.pin('l', y, 'DSI port %d' % n)], n={'n': 5, 't': 0.2},
               label={'s': what, 'at': 'above', 't': 0.55})

    # ---- 5 V in, and what happens when a plug is pulled
    d.region(66, 52, 124, 79, 'SHUTDOWN')
    u10 = d.block('U10', 74, 62, 44, 'Input switch', ['U10 TPS259472A: 1 A at', 'most, none back out'])
    store = d.block('store', 134, 62, 44, 'Energy store', ['C60 to C64: 500 uF for', 'the last milliseconds'], note=3)
    u8 = d.block('U8', 74, 87, 44, 'Cable watch', ['U8 TPS3808: trips when', 'the 5 V fall under 4.36 V'])
    u9 = d.block('U9', 134, 87, 44, 'Timer', ['U9 TPS3808: the same,', '2.2 to 2.9 ms later'])
    q3 = d.block('Q3', 74, 115, 40, 'Empties AVEE', ['Q3, R27'])
    q4 = d.block('Q4', 138, 115, 40, 'Empties AVDD', ['Q4, R28'])
    five = u10.cy
    d.line('power', [j1.pin('r', five, '+5V_IN'), u10.L()])
    d.line('power', [u10.R(), store.L()], label={'s': '+5V', 'at': 'above'})
    d.line('analog', [(63, five), (63, u8.cy), u8.L()], dot='s')
    d.line('ctl', [u8.R(), u9.L()])
    d.line('ctl', [u8.B(94), q3.T(94)], label={'s': 'CABLE_OK', 'at': 'left'})
    d.line('ctl', [u9.B(158), q4.T(158)])

    # ---- the order of the supplies, reset, I2C
    d.region(66, 135, 124, 67, 'CABLE AND SEQUENCING')
    u1 = d.block('U1', 82, 151, 44, 'Power-up sequencer', ['U1 LM3880: 1, 2, 3 at', '30 ms steps, off in reverse'])
    gate = d.block('gate', 138, 170, 44, 'Reset gate', ['U6, U5: lets go when RUN', 'and all rails are up'])
    i2c = d.block('Q1', 82, 187, 44, 'I2C switch', ['Q1, Q2: open while the', 'screen has no 1.8 V'])
    run = u1.cy
    d.line('ctl', [j1.pin('r', run, 'POD_EN'), u1.L()], label={'s': 'RUN', 'at': 'above', 'x': 74.5})
    d.line('ctl', [(78, run), (78, gate.cy - 2.6), gate.L(dy=-2.6)], dot='s')
    d.line('ctl', [j1.pin('r', gate.cy + 2.6, 'POD_RESET'), gate.L(dy=2.6)])
    d.line('ctl', [gate.R(), j2.pin('l', gate.cy, 'RESET')], label={'s': 'SCR_RESET', 'at': 'above', 't': 0.5})
    d.line('bus', [j1.pin('r', i2c.cy, 'I2C, 1.8 V'), i2c.L()])
    d.line('bus', [i2c.R(), j2.pin('l', i2c.cy, 'I2C')], label={'s': 'SCR_SCL, SCR_SDA', 'at': 'above', 't': 0.62})
    u11 = d.block('U11', 256, 177, 44, 'Warmth and damp', ['U11 SHT40'], h=11)
    d.line('bus', [u11.B(), (u11.cx, i2c.cy)], arrow='none', dot='e')

    # ---- the supplies
    d.region(204, 52, 110, 104, 'SUPPLIES')
    u2 = d.block('U2', 230, 62, 44, '1.8 V buck', ['U2 TPS62A01A,', 'first on, last off'])
    u3 = d.block('U3', 230, 92, 34, '6.6 V boost', ['U3 TLV61046A,', 'second'])
    u4 = d.block('U4', 272, 92, 34, '5.9 V regulator', ['U4 TLV767, 1 %'], h=u3.h, note=4)
    u7 = d.block('U7', 230, 122, 44, '-4.5 V charge pump', ['U7 LM27761, no coil,', 'last on, first off'])
    d.line('power', [u3.R(), u4.L()])
    rows = ((u2, 'EN_VDDI', 193.0, u1.cy - 3.0), (u3, 'EN_AVDD', 196.0, u1.cy), (u7, 'EN_AVEE', 199.0, u1.cy + 3.0))
    for u, name, x, y in rows:
        f = d.flag('+5V ' + u.key, 216, u.cy - 2.8, '+5V')
        d.line('power', [f.R(), u.L(dy=-2.8)])
        d.line('ctl', [u1.R(y), (x, y), (x, u.cy + 2.8), u.L(dy=2.8)], label={'s': name, 'seg': 2, 'at': 'below', 'x': 214})
    for u, name in ((u2, 'VDDI, 1.8 V'), (u4, 'AVDD, 5.9 V'), (u7, 'AVEE, -4.5 V')):
        d.line('power', [u.R(), j2.pin('l', u.cy, name)])
    d.line('ctl', [u9.R(), (196, u9.cy)], arrow='none', dot='e')                    # open drains: they pull a line low
    low = 146.0
    d1, d2 = d.pill('D1', 160, low, 'D1'), d.pill('D2', 100, low, 'D2')
    d.legend_text['pill'] = 'Diode: takes the line beyond it low'
    d.line('ctl', [(126, u8.cy), (126, low), d1.L()], arrow='none', dot='s', dots=[(126, low)])
    d.line('ctl', [d1.R(), (199, low)], arrow='none', dot='e')
    d.line('ctl', [(126, low), d2.R()], arrow='none')
    d.line('ctl', [d2.L(), (78, low), (78, run)], arrow='none')

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'Pin n is pin 31 - n on board A. 5.15 to 5.5 V, up to 0.6 A.',
        2: 'Contact n touches finger n. The screen stands upside down: it has to turn the picture.',
        3: 'It lets the supplies go in the right order when a plug is pulled.',
        4: 'The screen takes 5.8 to 6.0 V only.'})
    return d

"""The architecture drawing of board E, the battery board. hw/tools/archdiagram.py draws and checks it, and
hw/tools/frontpages.py puts it on the board's Architecture page. Millimetres on the page, y down."""
import os

from archdiagram import Diagram

W, H = 380.0, 252.0
SPLIT = (200.0, 204.0)                       # the title block covers what is right of and below this point
NAME = os.path.splitext(os.path.basename(__file__))[0]


def build():
    d = Diagram(NAME, 'Architecture', W, H, keepout=(SPLIT[0], SPLIT[1], W, H))
    d.split = SPLIT
    d.rail_sample = ('+SYS', 'power')
    d.legend_text['pill'] = 'Small part in the line or at its end'

    # ---- what is outside: the charging socket, the cells, the cable to the goggle
    d.region(4, 4, 56, 84, 'CHARGING')
    j1 = d.block('J1', 10, 16, 44, 'USB-C', ['J1: 5 V, 2.5 A at most'], h=64)
    d.region(4, 92, 56, 108, 'CELLS')
    cells = d.block('cells', 10, 104, 44, 'Four cells, 2S2P', ['Molicel INR21700-P50B,', '10 Ah, 72 Wh'], h=88, note=1)
    d.region(320, 4, 56, 196, 'HEAD UNIT')
    j2 = d.block('J2', 326, 16, 44, 'Cable to the goggle', ['J2: Molex Pico-EZmate,', '6 way'], h=176)

    # ---- the charger and the output
    d.region(66, 4, 248, 84, 'CHARGER AND OUTPUT')
    u1 = d.block('U1', 126, 22, 66, 'Boost charger', ['U1 BQ25886: 8.4 V, 1.5 A for the cells.', 'No firmware: resistors set it.',
                                                        'JP1 bridged: 8.2 V, longer life'], h=52)
    u3 = d.block('U3', 232, 22, 58, 'Output switch', ['U3 TPS259571: 2.24 A at most,', 'starts slowly, off under 4.7 V'], h=28)
    d.line('power', [j1.pin('r', 42, 'VBUS'), u1.L(42)])
    u4 = d.pill('U4', 92, 54, 'U4')
    d.line('usb', [j1.pin('r', 54, 'D+, D-'), u4.L()], arrow='none')
    d.line('usb', [u4.R(), u1.L(54)], arrow='end', label={'s': 'what it may take', 'at': 'above'})
    th2 = d.pill('TH2', 92, 66, 'TH2')
    d.note(3, 81, 66)
    d.line('analog', [th2.R(), u1.L(66)], label={'s': 'cell temperature', 'at': 'above'})
    d.line('power', [u1.R(42), u3.L(42)], label={'s': '+SYS', 'at': 'above'})
    d.line('power', [u3.R(42), j2.pin('l', 42, '+VOUT')])
    d3 = d.pill('D3', 222, 66, 'D3')
    d.line('ctl', [u1.R(66), d3.L()], label={'s': 'charging', 'at': 'above'})

    # ---- protection and gauge
    d.region(66, 92, 248, 108, 'PROTECTION AND GAUGE')
    f1 = d.pill('F1', 86, 116, 'F1, 5 A')
    fets = d.block('Q1', 112, 106, 50, 'Two cell switches', ['Q1, Q2 CSD17577Q3A:', 'charge and discharge'], h=20)
    u2 = d.block('U2', 206, 126, 62, 'Gauge and protection', ['U2 BQ28Z610-R1: counts the charge,', 'balances the cells, opens Q1 and Q2'], h=42, note=2)
    d.line('power', [cells.pin('r', 116, 'W1, cell +'), f1.L()], arrow='start')
    d.line('power', [f1.R(), fets.L()], arrow='end')
    d.line('power', [fets.R(), (176, 116), u1.B(176)], arrow='both', label={'s': '+PACK', 'at': 'right', 'seg': 1, 'y': 103})
    d.line('ctl', [u2.L(140), (137, 140), fets.B(137)], label={'s': 'CHG, DSG', 'at': 'above', 'x': 180})
    d.line('analog', [(70, 116), (70, 150), u2.L(150)], dot='s', label={'s': 'VC2', 'at': 'above', 'x': 180})
    d.line('analog', [cells.pin('r', 160, 'W2, middle'), u2.L(160)], label={'s': 'VC1', 'at': 'above', 'x': 180})
    r24 = d.pill('R24', 237, 184, 'R24')
    d.line('power', [cells.pin('r', 184, 'W3, cell -'), r24.L()], arrow='none', label={'s': 'CELL_NEG', 'at': 'above', 'x': 180})
    d.line('gnd', [r24.R(), j2.pin('l', 184, 'GND')])
    d.note(4, 237, 191)
    d.line('analog', [(222, 184), u2.B(222)], dot='s')
    d.line('analog', [(252, 184), u2.B(252)], dot='s')
    u5 = d.pill('U5', 296, 140, 'U5')
    d.line('bus', [u2.R(140), u5.L()], arrow='start')
    d.line('bus', [u5.R(), j2.pin('l', 140, 'SCL, SDA')], arrow='end')
    d.note(5, 296, 133)
    th1 = d.pill('TH1', 296, 160, 'TH1')
    d.line('analog', [th1.L(), u2.R(160)])

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'Soldered last of all, with board and cells in the tray.',
        2: 'Gives no output until its settings are written: gauge/.',
        3: 'TH1 and TH2 are on leads, taped to a cell. No charge under 0 or over 60 degrees C.',
        4: '3 milliohm. CELL_NEG is not ground: all the current passes R24.',
        5: 'The pull-ups are on board A, so nothing feeds a head unit that is off.'})
    return d

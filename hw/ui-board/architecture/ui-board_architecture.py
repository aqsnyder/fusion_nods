"""The architecture drawing of board F, the buttons and the drivers of the infrared lights. hw/tools/archdiagram.py draws and
checks it, and hw/tools/frontpages.py puts it on the board's Architecture page. Millimetres on the page, y down."""
import os

from archdiagram import Diagram

W, H = 380.0, 252.0
SPLIT = (200.0, 204.0)                       # the title block covers what is right of and below this point
NAME = os.path.splitext(os.path.basename(__file__))[0]


def build():
    d = Diagram(NAME, 'Architecture', W, H, keepout=(SPLIT[0], SPLIT[1], W, H))
    d.split = SPLIT
    d.rail_sample = ('+BATT', 'power')
    d.legend_text['pill'] = 'Fuse or resistor in the line'

    # ---- the two cables
    d.region(4, 4, 56, 196, 'FLAT CABLE')
    j1 = d.block('J1', 10, 16, 44, 'To board A', ['J1: Hirose FH12,', '20 way, 0.5 mm'], h=180, note=1)
    d.region(320, 4, 56, 196, 'LIGHT CABLE')
    j2 = d.block('J2', 326, 16, 44, 'To the LEDs', ['J2: Molex Pico-EZmate,', '6 way'], h=180, note=2)

    # ---- the two lights: the same circuit twice, mirrored about the common line that arms them
    arm = 68.0
    d.line('ctl', [j1.pin('r', arm, 'ILLUM_ARM'), (97, arm)], arrow='none')
    for name, sgn, top, gate, mux, drv, sense, text in (
            ('FLOOD', -1, 4, 'U3', 'U5', 'U1', 'R25', 'L1 2.2 uH: two LEDs in series,'),
            ('SPOT', 1, 70, 'U4', 'U6', 'U2', 'R35', 'L2 2.2 uH: one LED,')):
        d.region(66, top, 248, 62, name + ' LIGHT')
        mid = arm + sgn * 28.0
        g = d.block(gate, 104, arm + sgn * 16.0 - 6, 46, 'Arm and strobe', [gate + ' 74LV1T08: both high,', 'or no light'], h=12)
        lev = d.block(name + ' level', 104, arm + sgn * 40.0 - 6, 46, 'Level', ['A filter makes a voltage', 'of the 50 kHz pulses'], h=12, note=3)
        m = d.block(mux, 168, mid - 6, 42, 'Switch', [mux + ' 74LVC1G3157:', 'the level, or 0 V'], h=12)
        u = d.block(drv, 228, mid - 11, 62, name.capitalize() + ' driver', [drv + ' TPS92200D1, ' + text, '0.90 A, held by ' + sense], h=22)
        d.line('ctl', [j1.pin('r', g.cy + sgn * 2.6, name + '_STROBE'), g.L(dy=sgn * 2.6)])
        d.line('ctl', [(97, arm), (97, g.cy - sgn * 2.6), g.L(dy=-sgn * 2.6)], dot='s' if sgn > 0 else '')
        d.line('ctl', [j1.pin('r', lev.cy, name + '_LEVEL'), lev.L()])
        d.line('ctl', [g.R(), (159, g.cy), (159, mid - sgn * 2.8), m.L(dy=-sgn * 2.8)])
        d.line('analog', [lev.R(), (159, lev.cy), (159, mid + sgn * 2.8), m.L(dy=sgn * 2.8)])
        d.line('analog', [m.R(), u.L()], label={'s': 'DIM', 'at': 'above'})
        f = d.flag('+BATT ' + drv, 259, u.y - 6.0, '+BATT')
        d.line('power', [f.B(), u.T(259)])
        d.line('power', [u.R(mid - 4), j2.pin('l', mid - 4, name.capitalize() + ' anode')])
        d.line('power_local', [j2.pin('l', mid + 5, name.capitalize() + ' cathode'), u.R(mid + 5)])
        r = d.pill(sense, 302, mid + 11.5, sense)
        d.line('power_local', [(302, mid + 5), r.T()], arrow='none', dot='s')
        d.gnd(302, r.y2)

    # ---- buttons, supply, temperature
    d.region(66, 136, 248, 64, 'BUTTONS AND SUPPLY')
    b = d.block('SW1', 104, 146, 106, 'Three buttons', ['SW1 front, SW2 rear, SW3 lower: Alps SKQG, 2.55 N, low when pressed.',
                                                        'Each has 10 k to 3.3 V, then 1 k and a capacitor'], h=24)
    for y, name in ((150, 'BTN1'), (158, 'BTN2'), (166, 'BTN3')):
        d.line('ctl', [b.L(y), j1.pin('r', y, name)])
    f1 = d.pill('F1', 84, 176, 'F1, 3 A')
    f = d.flag('+BATT made', 116, 176, '+BATT')
    d.line('power', [j1.pin('r', 176, 'VBAT_IN'), f1.L()], arrow='none')
    d.line('power', [f1.R(), f.L()], arrow='none')
    f = d.flag('+3V3 made', 84, 183, '+3V3')
    d.line('power', [j1.pin('r', 183, '+3V3'), f.L()], arrow='none')
    f = d.flag('+3V3 pull', 156, 178, '+3V3')
    d.line('analog', [j2.pin('l', 190, 'Thermistor'), j1.pin('r', 190, 'LED_TEMP')], label={'s': '10 k beside the flood LEDs, against R2, 10 k', 'at': 'above', 'x': 240})
    d.line('analog', [f.B(), (156, 190)], arrow='none', dot='e', label={'s': 'R2', 'at': 'right'})

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'Supply and ground are symmetrical: a cable fitted the wrong way round shorts nothing.',
        2: 'Never plug an LED in live: the output then stands at the battery\'s voltage.',
        3: 'Duty of 46 to 84.5 % is 5 to 100 % of the light. Shorten the strobe for less.'})
    return d

"""The architecture drawing of board A, the main board. hw/tools/archdiagram.py draws and checks it, and
hw/tools/frontpages.py puts it on the board's Architecture page. Millimetres on the page, y down."""
import os

from archdiagram import Diagram

W, H = 380.0, 252.0
SPLIT = (200.0, 204.0)                       # the title block covers what is right of and below this point
NAME = os.path.splitext(os.path.basename(__file__))[0]


def build():
    d = Diagram(NAME, 'Architecture', W, H, keepout=(SPLIT[0], SPLIT[1], W, H))
    d.split = SPLIT
    d.rail_sample = ('+3V8', 'power')
    d.line_class('mipi', 'rgb(0, 150, 120)', 'MIPI CSI-2, DSI')
    d.line_class('ddr', 'rgb(0, 100, 194)', 'LPDDR4', arrow='both')
    d.line_class('video', 'rgb(0, 132, 132)', 'Parallel video')
    d.line_text.update(power='Supply', analog='Analog', bus='I2C, SPI', ctl='Control line', debug='JTAG',
                       clock='Clock')                   # so many kinds of line that the legend has three columns
    d.legend_text.update(pill='Protection', bundle='n lines as one', hop='Not joined', dot='Joined', arrows='The way it flows',
                         fitted='Fitted block', rail='On that rail', region='One function')

    # ---- the plugs at the rear and the sides
    d.region(4, 4, 56, 196, 'BATTERY, BUTTONS, USB')
    j1 = d.block('J1', 10, 16, 44, 'Battery pack', ['J1: to board E'], h=30)
    j3 = d.block('J3', 10, 52, 44, 'Buttons and lights', ['J3: to board F'], h=66)
    j2 = d.block('J2', 10, 124, 44, 'USB-C', ['J2: sink, 5 V only'], h=70)

    # ---- the microcontroller
    d.region(66, 4, 88, 142, 'CONTROL')
    u5 = d.block('U5', 104, 10, 42, 'Motion', ['U5 LSM6DSV16X'])
    u4 = d.block('U4', 104, 27, 42, 'Microcontroller', ['U4 STM32G474CEU6'], h=95)
    u20 = d.block('U20', 82, 134, 36, 'USB switch', ['U20 TS3USB30E'], h=10, note=2)
    d.line('bus', [u4.T(125), u5.B(125)])
    u23 = d.pill('U23', 79, 40, 'U23')
    d.line('bus', [j1.pin('r', 40, 'SCL, SDA'), u23.L()], arrow='start')
    d.line('bus', [u23.R(), u4.pin('l', 40, 'Gauge')], arrow='end')
    d.line('ctl', [j3.pin('r', 68, 'BTN1 to BTN3'), u4.L(68)], n={'n': 3, 't': 0.5})
    d.line('ctl', [u4.L(75), j3.pin('r', 75, 'LEVEL, ILLUM_ARM')], n={'n': 3, 't': 0.5})
    d.line('analog', [j3.pin('r', 82, 'LED_TEMP'), u4.L(82)])
    f = d.flag('VBAT out', 80, 92, 'VBAT')
    d.line('power', [f.L(), j3.pin('r', 92, 'VBAT')])
    f = d.flag('+3V3 out', 80, 99, '+3V3')
    d.line('power', [f.L(), j3.pin('r', 99, '+3V3')])
    f = d.flag('VBAT in', 80, 32, 'VBAT')
    d.line('power', [j1.pin('r', 32, 'VBAT'), f.L()], arrow='none')

    # ---- the FPGA with its memory, flash and clock
    d.region(160, 4, 154, 142, 'PICTURE PATH')
    u1 = d.block('U1', 226, 14, 54, 'FPGA', ['U1 Efinix TI180J484I3:', 'both cameras and the', 'thermal core in, one picture', 'for each eye out'], h=128)
    u3 = d.block('U3', 168, 16, 44, 'Flash for its design', ['U3 W25Q128JW'])
    x1 = d.block('X1', 168, 32, 44, 'Clock', ['X1 27 MHz, U22: two copies'])
    u2 = d.block('U2', 168, 106, 44, 'LPDDR4, 8 Gbit', ['U2 IS43LQ32256B'])
    d.line('bus', [u3.R(), u1.L(u3.cy)])
    d.line('clock', [x1.R(), u1.L(x1.cy)])
    d.line('ddr', [u2.R(), u1.L(u2.cy)])
    for y, cls, name, arrow in ((54, 'bus', 'SPI', 'both'), (62, 'uart', 'UART', 'both'), (70, 'ctl', 'IRQ', 'start'),
                                (78, 'debug', 'JTAG', 'both'), (86, 'ctl', 'CRESET_N', 'end'), (94, 'ctl', 'CDONE', 'start')):
        d.line(cls, [u4.pin('r', y, name), u1.pin('l', y, name)], arrow=arrow)
    d.line('ctl', [u1.pin('l', 128, 'STROBE'), (96, 128), (96, 108), j3.pin('r', 108, 'STROBE')], n={'n': 2, 't': 0.3})
    u21 = d.pill('U21', 73, 139, 'U21')
    d.line('usb', [j2.pin('r', 139, 'D+, D-'), u21.L()], arrow='start')
    d.line('usb', [u21.R(), u20.L(139)], arrow='end')
    d.line('usb', [u20.R(139), (125, 139), u4.B(125)])

    # ---- the screens, the cameras, the thermal core
    d.region(320, 4, 56, 196, 'SCREENS, CAMERAS, CORE')
    j4 = d.block('J4', 326, 16, 44, 'Two screens', ['J4, J5: to boards D'], h=40)
    j6 = d.block('J6', 326, 62, 44, 'Two cameras', ['J6, J7: to boards B'], h=46)
    j8 = d.block('J8', 326, 114, 44, 'Thermal core', ['J8: Boson+ 640'], h=80)
    rows = (('mipi', j4, 32, 'DSI, two ports each', 'end', 20), ('ctl', j4, 39, 'EN, RST_N', 'end', 4), ('bus', j4, 46, 'SCL, SDA', 'both', 0),
            ('mipi', j6, 77, 'CSI-2', 'start', 10), ('clock', j6, 83, 'INCK', 'end', 2), ('ctl', j6, 89, 'XVS, XHS, XCLR, EN', 'end', 8),
            ('bus', j6, 95, 'SCL, SDA', 'both', 0),
            ('video', j8, 125, 'Video, 1.8 V', 'start', 20), ('clock', j8, 130, 'EXT_SYNC', 'both', 0), ('uart', j8, 135, 'UART', 'both', 0),
            ('ctl', j8, 140, 'RESET_N', 'end', 0))
    for cls, j, y, name, arrow, n in rows:
        d.line(cls, [u1.R(y), j.pin('l', y, name)], arrow=arrow, n={'n': n, 't': 0.3} if n else None)
    d.note(1, 303, 143.6)
    d.line('usb', [u20.B(100), (100, 148), j8.pin('l', 148, 'USB')])
    f = d.flag('VPOD out', 298, 52, 'VPOD')
    d.line('power', [f.R(), j4.pin('l', 52, 'VPOD_L, VPOD_R')])
    f = d.flag('+3V8 out', 298, 102, '+3V8')
    d.line('power', [f.R(), j6.pin('l', 102, '+3V8')])

    # ---- the supplies, step by step
    d.region(66, 150, 248, 50, 'SUPPLIES')
    u13 = d.block('U13', 72, 164, 34, 'Battery or USB', ['U13 TPS2121'])
    d.line('power', [j2.pin('r', u13.cy, 'VBUS'), u13.L()])
    f = d.flag('VBAT mux', 89, 182, 'VBAT')
    d.line('power', [f.T(), u13.B(89)])
    steps = (('U6', 'Always on', ['U6 3.4 V: U4, sensor,', 'core, board F']), ('U7', 'First', ['U7 0.95 V, FPGA', 'U8 0.85 V, LPDDR4, MIPI']),
             ('U9', 'Second', ['U9 1.8 V, I/O, flash', 'U14 3.3 V, FPGA']), ('U10', 'Third', ['U10 1.1 V, LPDDR4']),
             ('U11', 'Fourth', ['U11 5.3 V, screens', 'U12 3.8 V, cameras']))
    d.line('power', [u13.R(), (109, u13.cy), (109, 159), (294, 159)], arrow='none', label={'s': 'VIN_SYS', 'at': 'above', 'seg': 2, 'x': 124})
    before = None
    for k, (ref, title, lines) in enumerate(steps):
        x = 114 + 40.0 * k
        b = d.block(ref, x, 164, 35, title, lines, h=12, note=3 if k == 1 else None)
        d.line('power', [(x + 17.5, 159), b.T(x + 17.5)], dot='s' if k < 4 else '')
        if k > 1:
            d.line('ctl', [before.R(), b.L()])
        before = b
    sw = d.block('U15', 138, 184, 50, 'Screen switches', ['U15, U16, by POD_x_PWR'], note=4)
    f, g = d.flag('+5V3 sw', 124, sw.cy, '+5V3'), d.flag('VPOD made', 202, sw.cy, 'VPOD')
    d.line('power', [f.R(), sw.L()])
    d.line('power', [sw.R(), g.L()], arrow='none')
    cs = d.block('U17', 240, 184, 50, 'Core switch', ['U17, FB1, by CORE_EN'], note=4)
    f = d.flag('+3V3 sw', 224, cs.cy, '+3V3')
    d.line('power', [f.R(), cs.L()])
    d.line('power', [cs.R(), j8.pin('l', cs.cy, '3.3 V')])

    d.legend(4, 207, 112, cols=3)
    d.footnotes(122, 207, 76, {
        1: 'U19 keeps the core in reset until the FPGA is loaded.',
        2: 'USB_SEL leads the socket to the thermal core.',
        3: 'U4 raises PWR_EN. Then each step waits for the one before it, in hardware.',
        4: 'Closed before PWR_EN: the screens\' stores fill slowly, and the core has its supply before the FPGA pulls at its lines.'})
    return d

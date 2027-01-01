"""The architecture drawing of board C, the thermal adapter. hw/tools/archdiagram.py draws and checks it, and
hw/tools/frontpages.py puts it on the board's Architecture page. Millimetres on the page, y down."""
import os

from archdiagram import Diagram

W, H = 380.0, 252.0
SPLIT = (200.0, 204.0)                       # the title block covers what is right of and below this point
NAME = os.path.splitext(os.path.basename(__file__))[0]


def build():
    d = Diagram(NAME, 'Architecture', W, H, keepout=(SPLIT[0], SPLIT[1], W, H))
    d.split = SPLIT
    d.rail_sample = ('+1V8', 'power')
    d.line_class('video', 'rgb(0, 132, 132)', 'Parallel video: 1.8 V CMOS, 27 MHz')
    d.legend_text['pill'] = 'Bead or protection in the line'

    # ---- the core, the USB socket, the kit
    d.region(4, 4, 56, 126, 'THERMAL CORE')
    j1 = d.block('J1', 10, 16, 44, 'Boson or Boson+', ['J1: Hirose DF40,', '80 way, 0.4 mm'], h=108, note=1)
    d.region(4, 134, 56, 66, 'BENCH USB')
    j3 = d.block('J3', 10, 152, 44, 'USB-C', ['J3: 5 V, and the core\'s', 'own USB 2.0'], h=42)
    d.region(320, 4, 56, 196, 'TI180 KIT')
    j2 = d.block('J2', 326, 16, 44, 'To the adapter card', ['J2: Samtec QTE,', '40 way, onto QSE1'], h=180)
    u5 = d.pill('U5', 32, 143.5, 'U5')
    d.note(2, 46, 143.5)
    d.line('usb', [j1.B(32), u5.T()], arrow='both')
    d.line('usb', [u5.B(), j3.T(32)], arrow='both')

    # ---- video and the UART out
    d.region(66, 4, 248, 62, 'VIDEO OUT')
    buf = d.block('U6', 128, 16, 56, 'Buffers, core to host', ['U6 to U8 SN74AVC8T245: nothing', 'the host does reaches the core'], h=44, note=3)
    ser = d.block('RN1', 226, 16, 46, 'Series resistors', ['RN1 to RN6, 33 ohm'], h=44)
    for y, cls, name, there, n in ((34, 'video', 'D0 to D15', 'HOST_D0 to D15', 16), (42, 'video', 'PCLK, syncs, VALID', 'PCLK, syncs, VALID', 4),
                                   (52, 'uart', 'UART_SOUT', 'HOST_UART_TX', 0)):
        count = {'n': n, 't': 0.35} if n else None
        d.line(cls, [j1.pin('r', y, name), buf.L(y)], n=count, arrow='end')
        d.line(cls, [buf.R(y), ser.L(y)], arrow='end')
        d.line(cls, [ser.R(y), j2.pin('l', y, there)], arrow='end')

    # ---- UART in, reset, sync
    d.region(66, 70, 248, 60, 'UART, RESET AND SYNC')
    u10 = d.block('U10', 158, 81, 60, 'UART in', ['U10 SN74LVC1T45'])
    u11 = d.block('U11', 158, 95, 60, 'Reset', ['U11 74LVC1G07, open drain, no pull-up'])
    u9 = d.block('U9', 158, 109, 60, 'Sync, either way', ['U9 SN74LVC1T45. HOST_SYNC_DIR:', 'high (default) core to host, low back'])
    d.line('uart', [j2.pin('l', u10.cy, 'HOST_UART_RX'), u10.R()], arrow='end')
    d.line('uart', [u10.L(), j1.pin('r', u10.cy, 'UART_SIN')], arrow='end')
    d.line('ctl', [j2.pin('l', u11.cy, 'HOST_RESET_N'), u11.R()])
    d.line('ctl', [u11.L(), j1.pin('r', u11.cy, 'RESET')])
    d.line('clock', [j2.pin('l', u9.cy - 2.6, 'HOST_EXT_SYNC'), u9.R(dy=-2.6)], arrow='both')
    d.line('clock', [u9.L(), j1.pin('r', u9.cy, 'EXT_SYNC')], arrow='both')
    d.line('ctl', [j2.pin('l', u9.cy + 2.6, 'HOST_SYNC_DIR'), u9.R(dy=2.6)])

    # ---- the supplies
    d.region(66, 134, 248, 66, 'SUPPLIES')
    jp1 = d.block('JP1', 74, 152, 32, '5 V from', ['JP1: USB or', 'HOST'])
    u4 = d.block('U4', 118, 152, 34, 'eFuse', ['U4 TPS25200:', '1.7 A, clamps'])
    u1 = d.block('U1', 164, 152, 34, '3.4 V buck', ['U1 TPS62826A,', '2.2 MHz'])
    u2 = d.block('U2', 210, 152, 34, 'Core switch', ['U2 TPS22918,', '0.5 ms rise'])
    d.line('power', [j3.pin('r', jp1.cy, 'VBUS'), jp1.L()])
    f = d.flag('+5V_HOST jumper', 90, 145.6, '+5V_HOST')
    d.line('power', [f.B(), jp1.T(90)])
    d.line('power', [jp1.R(), u4.L()])
    d.line('power', [u4.R(), u1.L()])
    d.line('power', [u1.R(), u2.L()])
    jp4, fb1 = d.pill('JP4', 262, u2.cy, 'JP4'), d.pill('FB1', 275, u2.cy, 'FB1')
    core = d.flag('+3V3_BOSON made', 298, u2.cy, '+3V3_BOSON')
    d.line('power', [u2.R(), jp4.L()], arrow='none')
    d.line('power', [jp4.R(), fb1.L()], arrow='none')
    d.line('power', [fb1.R(), core.L()], arrow='none')
    u3 = d.block('U3', 262, 174, 34, '1.8 V regulator', ['U3 TLV75518'])
    d.note(4, 262, u2.cy - 6.4)
    f = d.flag('+1V8 made', 306, u3.cy, '+1V8')
    d.line('power', [(251, u2.cy), (251, u3.cy), u3.L()], dot='s')
    d.line('power', [u3.R(), f.L()], arrow='none')
    jp2 = d.block('JP2', 118, 178, 34, 'Core on', ['JP2: ON or HOST'])
    d.line('ctl', [jp2.R(), (227, jp2.cy), u2.B(227)], label={'s': 'CORE_EN', 'at': 'above', 'x': 206})
    d.line('ctl', [u1.B(181), (181, jp2.cy)], arrow='none', dot='e', label={'s': 'good', 'at': 'right'})
    d.line('ctl', [j2.pin('l', 193, 'HOST_PWR_EN'), (135, 193), jp2.B(135)])

    # ---- rails at the connectors
    f = d.flag('+3V3_BOSON core', 86, 122, '+3V3_BOSON')
    d.line('power', [f.L(), j1.pin('r', 122, '3.3 V')])
    f = d.flag('+5V_HOST kit', 300, 143, '+5V_HOST')
    d.line('power', [j2.pin('l', 143, '+5V_HOST'), f.R()], arrow='none')
    f = d.flag('+1V8 buffers', 200, 11, '+1V8')
    d.line('power', [f.L(), (156, 11), buf.T(156)])

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'Compare J1\'s numbering with the core in hand before anything is fitted.',
        2: 'A computer\'s port, not a charger: the core\'s sense pin takes 5.25 V at most.',
        3: 'Both sides at 1.8 V, from the switched rail: no signal reaches a core that is off.',
        4: 'JP4 is a copper bridge: cut it and put a meter across JP3 to read the core\'s current.'})
    return d

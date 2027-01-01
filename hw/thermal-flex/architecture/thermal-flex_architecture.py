"""The architecture drawing of the thermal flex. hw/tools/archdiagram.py draws and checks it, and
hw/tools/frontpages.py puts it on the board's Architecture page. Millimetres on the page, y down."""
import os

from archdiagram import Diagram

W, H = 380.0, 252.0
SPLIT = (200.0, 204.0)                       # the title block covers what is right of and below this point
NAME = os.path.splitext(os.path.basename(__file__))[0]


def build():
    d = Diagram(NAME, 'Architecture', W, H, keepout=(SPLIT[0], SPLIT[1], W, H))
    d.split = SPLIT
    d.rail_sample = ('+3V3_CORE', 'power')
    d.line_class('video', 'rgb(0, 132, 132)', 'Parallel video: 1.8 V CMOS')

    d.region(4, 4, 56, 196, 'THERMAL CORE')
    j1 = d.block('J1', 10, 16, 44, 'Boson+ or Boson', ['J1: Hirose DF40,', '80 way, 0.4 mm'], h=180, note=1)
    d.region(320, 4, 56, 196, 'MAIN BOARD')
    j2 = d.block('J2', 326, 16, 44, 'Tail to board A, J8', ['J2: for a Hirose FH26W,', '39 way, 0.3 mm'], h=180, note=2)
    d.region(66, 4, 248, 196, 'ON THE FLEX')

    rows = ((36, 'video', 'D0 to D15', 'CMOS_D0 to D15', 'end', 16), (48, 'video', 'PCLK, syncs, VALID', 'PCLK, syncs, VALID', 'end', 4),
            (62, 'uart', 'UART_SOUT', 'CORE_UART_SOUT', 'end', 0), (74, 'uart', 'UART_SIN', 'CORE_UART_SIN', 'start', 0),
            (88, 'clock', 'EXT_SYNC', 'CORE_EXT_SYNC', 'both', 0), (100, 'ctl', 'RESET', 'CORE_RESET_N', 'start', 0),
            (114, 'usb', 'USB D+, D-', 'USB_D_P, USB_D_N', 'both', 0), (126, 'ctl', 'USB sense', 'USB_VBUS', 'start', 0),
            (146, 'power', '3.3 V, four pads', '+3V3_CORE, five contacts', 'start', 0))
    for y, cls, name, there, arrow, n in rows:
        d.line(cls, [j1.pin('r', y, name), j2.pin('l', y, there)], arrow=arrow, n={'n': n, 't': 0.2} if n else None)
    d.note(3, 190, 96)
    caps = d.block('C1', 220, 160, 62, 'At the core', ['C1, C2 10 uF, C3 100 nF'])
    d.line('power', [(251, 146), caps.T(251)], dot='s')
    pulls = d.block('R1', 100, 160, 74, 'Two pull-ups to 1.83 V', ['R1 over R2 and R3 over R4: 10 k over 12 k'], h=14, note=4)
    d.line('power', [(150, 146), pulls.T(150)], dot='s')
    d.line('ctl', [pulls.L(), j1.pin('r', pulls.cy, 'Pin 58, UART_SIN')], n={'n': 2, 't': 0.5})

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'Its numbering follows FLIR\'s drawing: compare it with a real core first.',
        2: 'In the order of the core\'s own connector, so no line crosses another.',
        3: 'No pull-up here: FLIR wants this line to float while the core starts.',
        4: 'FLIR asks for 1.8 V there, and the flex has only 3.3 V. Live only while the core is.'})
    return d

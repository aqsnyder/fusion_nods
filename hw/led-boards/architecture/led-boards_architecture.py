"""The architecture drawing of the three infrared light boards. hw/tools/archdiagram.py draws and checks it, and
hw/tools/frontpages.py puts it on the board's Architecture page. Millimetres on the page, y down."""
import os

from archdiagram import Diagram

W, H = 380.0, 252.0
SPLIT = (200.0, 204.0)                       # the title block covers what is right of and below this point
NAME = os.path.splitext(os.path.basename(__file__))[0]


def build():
    d = Diagram(NAME, 'Architecture', W, H, keepout=(SPLIT[0], SPLIT[1], W, H))
    d.split = SPLIT
    d.line_text.update(power='Wire, 28 AWG: the light\'s current', analog='Wire, 28 AWG: the thermistor')

    d.region(4, 4, 84, 196, 'BUTTON BOARD')
    f = d.block('F', 12, 16, 68, 'Its light connector', ['Board F, J2: Molex Pico-EZmate, 6 way.', 'Two drivers, 0.94 A at most each'], h=176, kind='off', note=1)

    d.region(110, 4, 266, 112, 'FLOOD: TWO BOARDS BEHIND SAPPHIRE WINDOWS')
    left = d.block('D1', 130, 20, 84, 'Flood, left', ['D1 SFH 4715B, 858 nm,', 'RT1 10 k thermistor beside it'], h=66, note=2)
    right = d.block('D2', 268, 20, 84, 'Flood, right', ['D2 SFH 4715B. The same board,', 'its thermistor RT2 not fitted'], h=66)
    d.line('power', [f.pin('r', 40, 'Pin 1, flood anode'), left.pin('l', 40, '+')])
    d.line('power', [left.pin('r', 40, '-'), right.pin('l', 40, '+')])
    d.line('power', [right.B(310), (310, 100), f.pin('r', 100, 'Pin 2, flood cathode')], label={'s': 'from its -', 'at': 'right', 'seg': 0})
    for y, name in ((58, 'Pin 3, ground'), (70, 'Pin 4, LED_TEMP')):
        d.line('analog', [f.pin('r', y, name), left.pin('l', y, 'T')], arrow='none')

    d.region(110, 120, 266, 80, 'SPOT: ONE ROUND BOARD BEHIND A 10 MM LENS')
    spot = d.block('D3', 130, 136, 84, 'Spot', ['D3 SFH 4715B, 858 nm'], h=48)
    d.line('power', [f.pin('r', 156, 'Pin 6, spot anode'), spot.pin('l', 156, '+')])
    d.line('power', [spot.pin('l', 172, '-'), f.pin('r', 172, 'Pin 5, spot cathode')])

    d.legend(4, 207, 112, cols=2)
    d.footnotes(122, 207, 76, {
        1: 'Never plug a light into a live driver: with no LED its output stands at the battery\'s voltage.',
        2: 'Order the LED as Q65115A4813. Q65113A9877, the same LED, is ending.'})
    return d

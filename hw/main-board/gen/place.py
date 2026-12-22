"""place: where the big parts and the connectors sit. Millimetres from the board's centre, x to the wearer's right,
y to the rear (KiCad's way), so y is minus the y of mechanical/ecad/main-board_interface.json."""
import re

FPGA = (0.4, -2.2)              # row A at +x, row AB (the memory side) at -x, column 1 at the front
DRAM = (-14.3, -0.025)          # turned 180 degrees: columns 1 to 5 face the FPGA, channel A at the rear
POD_L, POD_R = (-29.0, -2.1), (18.6, -1.6)
CAM_L, CAM_R, CORE = (-31.0, 8.9), (31.0, 8.9), (0.0, 8.9)

ROWS = 'A B C D E F G H J K L M N P R T U V W Y AA AB'.split()


def split(ball):
    r, c = re.match(r'([A-Z]+)(\d+)', ball).groups()
    return ROWS.index(r), int(c) - 1


def fpga_ball(ball):
    r, c = split(ball)
    return round(FPGA[0] + 8.4 - 0.8 * r, 4), round(FPGA[1] - 8.4 + 0.8 * c, 4)


DRAM_ROWS = 'A B C D E F G H J K L M N P R T U V W Y AA AB'.split()


def dram_ball(ball):
    r, c = split(ball)
    return round(DRAM[0] + 4.4 - 0.8 * c, 4), round(DRAM[1] + 6.825 - 0.65 * r, 4)


def fh26_pin(at, n):
    """FH26-39S on the bottom, mouth to the rear: pin 1 at the wearer's right, odd pins on the mouth side."""
    return round(at[0] + 5.7 - 0.3 * (n - 1), 4), round(at[1] + (1.4 if n % 2 else -1.475), 4)


def pod_pin(at, n):
    """CABLINE-CA II, 30 contacts of 0.4 mm, on the bottom with its mouth to the rear: pin 1 at the wearer's left,
    if the placeholder footprint is right about it (Q-55)."""
    return round(at[0] - 5.8 + 0.4 * (n - 1), 4), round(at[1] - 2.35, 4)

"""design: the thermal adapter's connections that are a choice, in one place.

gen_sch.py draws the schematic from these tables and the layout script places and routes from them, so the
two cannot disagree. Change a table, run gen_sch.py, then the layout.

    BOSON     Boson signal -> pin of the core's 80 pin connector (FLIR Boson datasheet 102-2013-40, tables 2, 3)
    BUFFERS   which channel of which SN74AVC8T245 a core output goes through
    HOST      which pin of J2 (Samtec QTE, mates QSE1 = J1 of Efinix's FMC to QSE adapter card) a host net is on
    FPGA      J2 pin -> Ti180 J484 signal, ball and bank on the TI180J484C-DK through that adapter card
"""

# ---------------------------------------------------------------- the core's connector (what the board uses)
CMOS_DATA_PINS = [77, 62, 51, 56, 27, 28, 32, 31, 25, 46, 45, 48, 47, 41, 21, 38]      # cmos_data_0 .. 15
BOSON = dict({'CMOS_D%d' % i: n for i, n in enumerate(CMOS_DATA_PINS)},
             CMOS_PCLK=55, CMOS_VSYNC=53, CMOS_HSYNC=73, CMOS_VALID=78,
             UART_SIN=33, UART_SOUT=43, RESET=24, EXT_SYNC=72, GPIO2=58,
             USB_D_P=11, USB_D_N=9, USB_VBUS=15)

# ---------------------------------------------------------------- buffers: core outputs, A (core) to B (host)
# Channel order follows the board. The buffers sit on the top side with their A pins toward J1, so A8 is the
# leftmost channel and A1 the rightmost (seen from the top, J2 at the bottom edge): each list below is written
# left to right, as the nets leave J1, and reversed into A1..A8. None: a spare channel (input held low, output
# open).
_LEFT_TO_RIGHT = {
    'U6': ['CMOS_VALID', 'CMOS_D0', 'CMOS_HSYNC', 'CMOS_D1', 'CMOS_D3', 'CMOS_D11', 'CMOS_D9', 'CMOS_D15'],
    'U7': ['CMOS_D6', 'CMOS_PCLK', 'CMOS_VSYNC', 'CMOS_D2', 'CMOS_D12', 'CMOS_D10', 'UART_SOUT', 'CMOS_D13'],
    'U8': ['CMOS_D7', 'CMOS_D4', 'CMOS_D5', 'CMOS_D8', 'CMOS_D14', None, None, None],
}
BUFFERS = {ref: chans[::-1] for ref, chans in _LEFT_TO_RIGHT.items()}          # A1..A8
# the net after the buffer's 33 ohm series resistor, on the host connector
HOST_NAME = dict({'CMOS_D%d' % i: 'HOST_D%d' % i for i in range(16)},
                 CMOS_PCLK='HOST_PCLK', CMOS_VSYNC='HOST_VSYNC', CMOS_HSYNC='HOST_HSYNC', CMOS_VALID='HOST_VALID',
                 UART_SOUT='HOST_UART_TX')

# ---------------------------------------------------------------- host connector J2 (QSE1 of the adapter card)
# The card's even pins face its outer edge (Efinix's photographs), and this board reaches out over that edge, so J2's even
# row is the one toward J1. Seen from the top with J2 at the bottom edge, the pins then rise from left to right, and the
# list runs like the buffers above: nothing crosses. Left column: the row at the board's edge.
HOST = {
    1: '+3V3_HOST', 2: 'HOST_SYNC_DIR',
    3: '+5V_HOST', 4: 'HOST_EXT_SYNC',
    7: 'HOST_D0', 8: 'HOST_VALID',
    9: 'HOST_D1', 10: 'HOST_HSYNC',
    13: 'HOST_D11', 14: 'HOST_D3',
    15: 'HOST_D15', 16: 'HOST_D9',
    19: 'HOST_PCLK', 20: 'HOST_D6',
    21: 'HOST_D2', 22: 'HOST_VSYNC',
    25: 'HOST_D10', 26: 'HOST_D12',
    27: 'HOST_D13', 28: 'HOST_UART_TX',
    31: 'HOST_D4', 32: 'HOST_D7',
    33: 'HOST_PWR_EN', 34: 'HOST_D5',
    37: 'HOST_RESET_N', 38: 'HOST_D8',
    39: 'HOST_UART_RX', 40: 'HOST_D14',
}
HOST_GND = [5, 6, 11, 12, 17, 18, 23, 24, 29, 30, 35, 36]

# J2 pin -> (FMC pin, Ti180 signal, ball, bank). Efinix: FMC to QSE adapter card schematic, TI180J484C-DK
# schematic and the Ti180 J484 pinout table (checked 2026-12-15).
FPGA = {
    2: ('H10', 'GPIOR_P_23_CLK12_P', 'A15', '3B'), 4: ('H11', 'GPIOR_N_23_CLK12_N', 'A16', '3B'),
    7: ('G15', 'GPIOR_P_19', 'C14', '3B'), 8: ('G12', 'GPIOR_P_21_CLK14_P', 'E13', '3B'),
    9: ('G16', 'GPIOR_N_19', 'D14', '3B'), 10: ('G13', 'GPIOR_N_21_CLK14_N', 'E14', '3B'),
    13: ('C18', 'GPIOR_P_18', 'B13', '3B'), 14: ('G2', 'GPIOT_P_20_CLK23_P', 'C22', '2B'),
    15: ('C19', 'GPIOR_N_18', 'C13', '3B'), 16: ('G3', 'GPIOT_N_20_CLK23_N', 'C21', '2B'),
    19: ('C14', 'GPIOR_P_20_CLK15_P', 'C15', '3B'), 20: ('C10', 'GPIOR_P_22_CLK13_P', 'G11', '3B'),
    21: ('C15', 'GPIOR_N_20_CLK15_N', 'B15', '3B'), 22: ('C11', 'GPIOR_N_22_CLK13_N', 'G12', '3B'),
    25: ('G18', 'GPIOR_P_17', 'E11', '3B'), 26: ('H7', 'GPIOR_P_24_CLK11_P', 'D16', '3B'),
    27: ('G19', 'GPIOR_N_17', 'E12', '3B'), 28: ('H8', 'GPIOR_N_24_CLK11_N', 'C16', '3B'),
    31: ('G6', 'GPIOR_P_16_PLLIN1', 'A14', '3B'), 32: ('H16', 'GPIOT_P_12_EXTFB', 'G22', '2B'),
    33: ('G7', 'GPIOR_N_16', 'A13', '3B'), 34: ('H17', 'GPIOT_N_12', 'H22', '2B'),
    37: ('H4', 'GPIOT_P_13_CLK16_P', 'H19', '2B'), 38: ('H19', 'GPIOB_P_15_CLK2_P', 'C3', '4B'),
    39: ('H5', 'GPIOT_N_13_CLK16_N', 'J19', '2B'), 40: ('H20', 'GPIOB_N_15_CLK2_N', 'B3', '4B'),
}
PULLED_UP_ON_ADAPTER = [32, 34, 37, 38, 39, 40]         # 10 k to VADJ on the adapter card


def check():
    used = [n for chans in BUFFERS.values() for n in chans if n]
    assert len(used) == len(set(used)) == 21, used
    assert set(used) == set(HOST_NAME), set(HOST_NAME) ^ set(used)
    nets = [v for v in HOST.values()]
    assert len(nets) == len(set(nets))
    for n in HOST_NAME.values():
        assert n in nets, n
    assert not set(HOST) & set(HOST_GND)
    assert set(HOST) | set(HOST_GND) == set(range(1, 41)), sorted(set(range(1, 41)) - set(HOST) - set(HOST_GND))
    for pin, net in HOST.items():
        if pin > 4:
            assert pin in FPGA, pin
    pin = {net: p for p, net in HOST.items()}
    signal, bank = FPGA[pin['HOST_PCLK']][1], FPGA[pin['HOST_PCLK']][3]
    assert 'CLK' in signal and signal.endswith('_P') and bank == '3B', signal     # a clock input, in the bank of most data
    assert pin['HOST_PWR_EN'] not in PULLED_UP_ON_ADAPTER                         # or the core starts before the FPGA does


check()

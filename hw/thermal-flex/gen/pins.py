"""pins: which core pin goes to which contact of the tail. gen_sch.py and layout.py both read it.

The tail's numbers are board A's (its FH26 connector, contact 1 at the wearer's right). The order follows the core's own
connector, so no conductor crosses another. docs/boards.md holds the same table for board A.
"""
CMOS_DATA_PINS = [77, 62, 51, 56, 27, 28, 32, 31, 25, 46, 45, 48, 47, 41, 21, 38]      # cmos_data_0 .. 15
CORE = dict({'CMOS_D%d' % i: n for i, n in enumerate(CMOS_DATA_PINS)},
            CMOS_PCLK=55, CMOS_VSYNC=53, CMOS_HSYNC=73, CMOS_VALID=78, UART_SIN=33, UART_SOUT=43, RESET=24, EXT_SYNC=72,
            USB_D_P=11, USB_D_N=9, USB_VBUS=15)
CORE_GND = [1, 3, 5, 7, 10, 13, 19, 20, 29, 30, 39, 40, 49, 50, 59, 60, 69, 70, 79]
CORE_3V3 = [2, 4, 6, 8]
SUPPLY = '+3V3_CORE'

TAIL = {
    1: 'GND', 2: SUPPLY, 3: SUPPLY, 4: SUPPLY, 5: SUPPLY, 6: SUPPLY, 7: 'GND',
    8: 'USB_D_N', 9: 'USB_D_P', 10: 'GND', 11: 'USB_VBUS',
    12: 'CMOS_D14', 13: 'RESET', 14: 'CMOS_D8', 15: 'CMOS_D5', 16: 'CMOS_D4', 17: 'CMOS_D6', 18: 'CMOS_D7',
    19: 'UART_SIN', 20: 'CMOS_D15', 21: 'GND',
    22: 'CMOS_D13', 23: 'UART_SOUT', 24: 'CMOS_D9', 25: 'CMOS_D10', 26: 'CMOS_D11', 27: 'CMOS_D12', 28: 'CMOS_D2',
    29: 'CMOS_VSYNC', 30: 'CMOS_D3', 31: 'GND', 32: 'CMOS_PCLK', 33: 'GND',
    34: 'CMOS_D1', 35: 'EXT_SYNC', 36: 'CMOS_HSYNC', 37: 'CMOS_D0', 38: 'CMOS_VALID', 39: 'GND',
}


def net(signal):
    """The net's name on the sheets: the core's control pins say whose they are, as on the bench adapter."""
    return {'UART_SIN': 'CORE_UART_SIN', 'UART_SOUT': 'CORE_UART_SOUT', 'RESET': 'CORE_RESET_N',
            'EXT_SYNC': 'CORE_EXT_SYNC'}.get(signal, signal)


def column(core_pin):
    """The core connector's columns run 1/2, 3/4 ... 79/80 from the wearer's right."""
    return (core_pin - 1) // 2


def check():
    assert sorted(TAIL) == list(range(1, 40))
    signals = [s for s in TAIL.values() if s not in ('GND', SUPPLY)]
    assert len(signals) == len(set(signals)) and set(signals) == set(CORE), set(signals) ^ set(CORE)
    cols = [column(CORE[TAIL[n]]) for n in range(1, 40) if TAIL[n] in CORE]
    assert cols == sorted(cols), 'conductors would cross'


check()

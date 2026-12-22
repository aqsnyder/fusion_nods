"""assign_core: the thermal core's nets on J8, by pin."""
# thermal core, pin on J8 -> net
CORE = {38: 'CMOS_VALID', 37: 'CMOS_D0', 36: 'CMOS_HSYNC', 34: 'CMOS_D1', 32: 'CMOS_PCLK', 30: 'CMOS_D3',
        29: 'CMOS_VSYNC', 28: 'CMOS_D2', 27: 'CMOS_D12', 26: 'CMOS_D11', 25: 'CMOS_D10', 24: 'CMOS_D9',
        22: 'CMOS_D13', 20: 'CMOS_D15', 18: 'CMOS_D7', 17: 'CMOS_D6', 16: 'CMOS_D4', 15: 'CMOS_D5', 14: 'CMOS_D8',
        12: 'CMOS_D14'}
CORE_SLOW = {35: 'CORE_EXT_SYNC', 23: 'CORE_UART_SOUT', 19: 'CORE_UART_SIN', 13: 'CORE_RESET_N'}

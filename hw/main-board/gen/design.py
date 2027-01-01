"""design: every part of the main board with the net on each of its pins. gen_sch.py draws it, layout.py checks the
board's netlist against it. Change a connection here.

parts()[ref] = Part(lib_id, value, footprint, mpn, maker, nets, fields): nets maps a pin number to a net name, or to
None for a pin left open. Supply pins stacked on one another are given one by one."""
import csv
import json
import os
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
Part = namedtuple('Part', 'lib value fp mpn mfr nets fields')
TI, MURATA, PANA = 'Texas Instruments', 'Murata', 'Panasonic'

FP_R, FP_C = 'Resistor_SMD:R_0402_1005Metric', 'Capacitor_SMD:C_0402_1005Metric'
FP_C6, FP_C8 = 'Capacitor_SMD:C_0603_1608Metric', 'Capacitor_SMD:C_0805_2012Metric'
FP_R2 = 'Resistor_SMD:R_0201_0603Metric'
FP_TP = 'fn_mechanicals_misc:TestPoint_Pad_D1.0mm_NoSilk'
# Panasonic where no maker is named: their 49.9 kohm of 0.1 % is sold out until April 2027
R_MPN = {'0R': 'ERJ-2GE0R00X', '33R': 'ERJ-2RKF33R0X', '100R': 'ERJ-2RKF1000X', '240R': 'ERJ-2RKF2400X', '2k2': 'ERJ-2RKF2201X', '5k1': 'ERJ-2RKF5101X',
         '10k': 'ERJ-2RKF1002X', '21k': 'ERJ-2RKF2102X', '26k1': 'ERJ-2RKF2612X',
         '40k2': 'ERJ-2RKF4022X', '43k2': 'ERJ-2RKF4322X', '44k2': 'ERJ-2RKF4422X', '60k4': 'ERJ-2RKF6042X', '86k6': 'ERJ-2RKF8662X',
         '61k9': 'ERJ-2RKF6192X', '78k7': 'ERJ-2RKF7872X', '100k': 'ERJ-2RKF1003X', '390k': 'ERJ-2RKF3903X',
         '10k7 0.1%': 'ERA-2AEB1072X', '49k9 0.1%': ('RG1005P-4992-B-T5', 'Susumu')}
# Series that are made for new designs and stand 125 C (X7S, X7R) or 105 C (X6S), hw/lib/CHECKED.md and docs/part-forecast.md. Murata where no
# maker is named
C_PART = {'220p': (FP_C, 'GRM1555C1H221JA01D'), '4n7': (FP_C, 'GRM155R71H472KA01D'),
          '10n': (FP_C, 'GRM155R71E103KA01D'), '100n': (FP_C, 'GRM155R71C104KA88D'),
          '47n': (FP_C, 'C0402C473K3RACTU', 'KEMET'), '1u': (FP_C, 'GRM155Z71A105KE01D'), '4u7': (FP_C6, 'GRM188Z71A475KE15D'),
          '1u 25V': (FP_C6, 'C0603C105K3RACTU', 'KEMET'), '10u': (FP_C6, 'GRM188C81C106MA73D'),
          '10u 25V': (FP_C8, 'GRM21BZ71E106KE15L'), '22u': (FP_C8, 'GRM21BC81C226ME44L'),
          '1u 0201': ('Capacitor_SMD:C_0201_0603Metric', 'GRM033C81A105ME05D'),
          '22u 6V3': (FP_C6, 'CL10X226MQ8QRWC', 'Samsung')}

# FPGA supply pin name -> net
FPGA_SUPPLY = {
    'VCC': '+0V95', 'VCCA_BL': '+0V95_A', 'VCCA_BR': '+0V95_A', 'VCCA_TL': '+0V95_A', 'VCCA_TR': '+0V95_A',
    'VDD_PHY': '+0V85', 'VDDPLL_MCB_TOP_PHY': '+0V85_PLL',
    'VDDQ_PHY': '+1V1', 'VDDQX_PHY': '+1V1', 'VDDQ_CK_PHY': '+1V1',
    'VCC18A_MIPI0_1_RX': '+1V8_MIPI', 'VCC18A_MIPI0_1_TX': '+1V8_MIPI', 'VCC18A_MIPI2_3_RX': '+1V8_MIPI',
    'VCC18A_MIPI2_3_TX': '+1V8_MIPI', 'VCCAUX': '+1V8',
    'VCCIO2A_2B_2C': '+1V8', 'VCCIO3A': '+1V8', 'VCCIO3B_3C': '+1V8', 'VCCIO4A': '+1V8', 'VCCIO4B': '+1V8',
    'VCCIO4C': '+1V8', 'VCCIO33_BL': '+3V3_FPGA', 'VCCIO33_BR': '+3V3_FPGA', 'VCCIO33_TL': '+3V3_FPGA',
    'VCCIO33_TR': '+3V3_FPGA', 'VQPS': 'GND', 'GND': 'GND', 'NC': None}
# FPGA pin name -> net, for the balls whose use is fixed
FPGA_FIXED = {
    'TCK': 'JTAG_TCK', 'TMS': 'JTAG_TMS', 'TDI': 'JTAG_TDI', 'TDO': 'JTAG_TDO',
    'GPIOL_00_PLLIN1': 'FPGA_SPI_CS_N', 'GPIOL_03_CLK24': 'FPGA_SPI_SCK', 'GPIOL_04_CLK25': 'FPGA_SPI_MISO',
    'GPIOL_05_CLK26': 'FPGA_SPI_MOSI', 'GPIOL_06_CLK27': 'REFCLK_FRONT', 'GPIOL_07': 'REFCLK_FRONT',
    'GPIOL_26_PLLIN1': 'REFCLK_REAR', 'GPIOL_27_CLK28': 'REFCLK_REAR', 'GPIOL_28_CLK29': 'REFCLK_REAR',
    'GPIOL_32_PLLIN1': 'REFCLK_REAR',
    'GPIOR_70': 'FPGA_IRQ', 'GPIOR_69': 'FPGA_UART_RX', 'GPIOR_71': 'FPGA_UART_TX',
    'GPIOB_P_09_CDI0': 'CFG_D0', 'GPIOB_N_09_CDI1': 'CFG_D1', 'GPIOB_N_10_CDI2': 'CFG_D2',
    'GPIOB_P_10_CDI3': 'CFG_D3', 'GPIOB_N_01_CCK': 'CFG_CCK', 'GPIOB_P_08_SSL_N': 'CFG_SS_N',
    'GPIOB_P_02_CSI': 'CFG_CSI', 'CRESET_N': 'CRESET_N', 'CDONE': 'CDONE',
    'GPIOB_N_14_TEST_N_CLK1_N': 'CFG_TEST_N', 'GPIOB_P_14_NSTATUS_CLK1_P': 'CFG_NSTATUS',
    'GPIOB_P_13_CBSEL0_CLK0_P': 'CFG_CBSEL0', 'GPIOB_N_13_CBSEL1_CLK0_N': 'CFG_CBSEL1',
    'REF_RES_2A': 'REF_2A', 'REF_RES_2C': 'REF_2C', 'REF_RES_3A': 'REF_3A', 'REF_RES_4A': 'REF_4A',
    'REF_RES_4C': 'REF_4C',
    'DDR_CAL': 'DDR_CAL', 'DDR_CK': 'DDR_CK_P', 'DDR_CK_N': 'DDR_CK_N', 'DDR_CKE[0]': 'DDR_CKE',
    'DDR_RST_N': 'DDR_RESET_N', 'DDR_CS_N[0]': 'DDR_CS_A', 'DDR_CS_N[2]': 'DDR_CS_B',
}
FPGA_FIXED.update({'DDR_A[%d]' % i: 'DDR_CA%d' % i for i in range(6)})
for _b in range(4):
    _c = 'AB'[_b // 2]
    FPGA_FIXED['DDR_DM[%d]' % _b] = 'DDR_DMI%d_%s' % (_b % 2, _c)
    FPGA_FIXED['DDR_DQS[%d]' % _b] = 'DDR_DQS%d_%s_P' % (_b % 2, _c)
    FPGA_FIXED['DDR_DQS_N[%d]' % _b] = 'DDR_DQS%d_%s_N' % (_b % 2, _c)


def rows(name):
    return list(csv.DictReader(open(os.path.join(HERE, name), encoding='utf-8')))


def fpga_nets():
    moved = json.load(open(os.path.join(HERE, 'assign.json')))
    out = {}
    for p in rows('ti180_j484.csv'):
        fixed = FPGA_SUPPLY.get(p['name'], FPGA_FIXED.get(p['name']))
        assert not (fixed and p['ball'] in moved), p
        out[p['ball']] = fixed or moved.get(p['ball'])
    return out


def dram_nets():
    out = {}
    for r in rows('lpddr4_200ball.csv'):
        n, ch = r['name'], r['name'][-1]
        if n in ('NC', 'DNU'):
            net = None
        elif n in ('VSS', 'VDD1', 'VDD2', 'VDDQ'):
            net = {'VSS': 'GND', 'VDD1': '+1V8', 'VDD2': '+1V1', 'VDDQ': '+1V1'}[n]
        elif n.startswith('CA'):
            net = 'DDR_' + n[:3]                          # both channels share the address bus
        elif n.startswith('CK_'):
            net = 'DDR_CK_' + {'T': 'P', 'C': 'N'}[n[3]]
        elif n.startswith('DQS'):
            net = 'DDR_%s_%s_%s' % (n[:4], ch, {'T': 'P', 'C': 'N'}[n[5]])
        else:
            net = {'CKE0': 'DDR_CKE', 'CS0_': 'DDR_CS_' + ch, 'ODT_': 'DDR_ODT_' + ch, 'RESE': 'DDR_RESET_N',
                   'ZQ0': 'DDR_ZQ'}.get(n[:4], 'DDR_' + n)
        out[r['ball']] = net
    return out


BOARD_F = ('GND', 'GND', 'VBAT', 'VBAT', None, 'LED_TEMP', 'FLOOD_STROBE', 'SPOT_STROBE', 'FLOOD_LEVEL', 'SPOT_LEVEL',
           'ILLUM_ARM', 'BTN3', 'BTN2', 'BTN1', '+3V3', None, 'VBAT', 'VBAT', 'GND', 'GND')


def pod(side):
    n = {26: 'VPOD_' + side, 27: 'VPOD_' + side, 28: 'VPOD_' + side, 4: 'GND', 9: 'GND', 22: 'GND', 'MP': 'GND'}
    for k, s in ((1, 'EN'), (25, 'RST_N'), (29, 'SDA'), (30, 'SCL')):
        n[k] = 'POD_%s_%s' % (side, s)
    for port, firsts in ((1, (2, 5, 7, 10, 12)), (2, (14, 16, 18, 20, 23))):
        for lane, first in zip('12345', firsts):                 # which lane each pair carries is set in the gateware
            for j, q in enumerate('PN'):
                n[first + j] = 'DSI_%s%d_%s_%s' % (side, port, lane, q)
    return n


def camera(side):
    n = {k: 'GND' for k in list(range(1, 40)) + ['MP']}
    for p, neg, lane in ((37, 38, 'D0'), (35, 34, 'D2'), (31, 32, 'CK'), (29, 28, 'D1'), (25, 26, 'D3')):
        n[p], n[neg] = 'CSI_%s_%s_P' % (side, lane), 'CSI_%s_%s_N' % (side, lane)
    for k, s in ((23, 'INCK'), (21, 'XVS'), (20, 'XHS'), (18, 'XCLR'), (17, 'SCL'), (16, 'SDA'), (15, 'EN')):
        n[k] = 'CAM_%s_%s' % (side, s)
    for k in (9, 10, 11, 12):
        n[k] = '+3V8'
    return n


def thermal():
    from assign_core import CORE, CORE_SLOW
    n = {k: 'GND' for k in (39, 33, 31, 21, 10, 7, 1, 'MP')}
    n.update(CORE)
    n.update(CORE_SLOW)
    n.update({11: 'CORE_VBUS', 9: 'USB_CORE_P', 8: 'USB_CORE_N'})
    n.update({k: '+3V3_CORE' for k in (2, 3, 4, 5, 6)})
    return n


MCU = {
    'PC13': 'BTN1', 'PC14': 'BTN2', 'PC15': 'BTN3', 'PF0': 'MUX_ST', 'PF1': 'SYS_PG', 'PG10': 'MCU_NRST',
    'PA0': 'LED_TEMP', 'PA1': 'VBAT_SENSE', 'PA2': 'CDONE', 'PA3': 'VBUS_SENSE', 'PA4': 'FPGA_SPI_CS_N',
    'PA5': 'FPGA_SPI_SCK', 'PA6': 'FPGA_SPI_MISO', 'PA7': 'FPGA_SPI_MOSI', 'PC4': 'PWR_EN', 'PB0': 'FLOOD_LEVEL',
    'PB1': 'SPOT_LEVEL', 'PB2': 'ILLUM_ARM', 'PB10': 'FPGA_IRQ', 'PB11': 'IMU_INT1', 'PB12': 'IMU_SPI_CS_N',
    'PB13': 'IMU_SPI_SCK', 'PB14': 'IMU_SPI_MISO', 'PB15': 'IMU_SPI_MOSI', 'PC6': 'GAUGE_SCL', 'PA8': 'CRESET_N',
    'PA9': 'FPGA_UART_RX', 'PA10': 'FPGA_UART_TX', 'PA11': 'USB_MCU_N', 'PA12': 'USB_MCU_P', 'PA13': 'MCU_SWDIO',
    'PA14': 'MCU_SWCLK', 'PA15': 'JTAG_TMS', 'PC10': 'POD_L_PWR', 'PC11': 'POD_R_PWR', 'PB3': 'JTAG_TCK',
    'PB4': 'JTAG_TDO', 'PB5': 'JTAG_TDI', 'PB6': 'CORE_EN', 'PB7': 'GAUGE_SDA', 'PB8': 'MCU_BOOT0', 'PB9': 'USB_SEL'}
MCU_PINS = ('VBAT PC13 PC14 PC15 PF0 PF1 PG10 PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PC4 PB0 PB1 PB2 VREF+ VDDA PB10 VDD '
            'PB11 PB12 PB13 PB14 PB15 PC6 PA8 PA9 PA10 PA11 PA12 VDD PA13 PA14 PA15 PC10 PC11 PB3 PB4 PB5 PB6 PB7 PB8 '
            'PB9 VDD VSS').split()

# the seven converters: ref, output, enable, power-good net, how the output is set, first number of its parts
# +0V95 is set to 0.962 V, +0V85 to 0.859 V and +1V1 to 1.120 V, all within the chips' limits without load: 9 to 20 mV more than the name
# says, for what the copper takes under load.
# +3V3 is set to 3.398 V. The thermal core draws up to 1.03 A while its shutter moves, and FLIR wants 3.14 to 3.46 V at its pins even then,
# behind a switch, a bead, a flex and two connectors (README.md, "The thermal core's 3.3 V"). The FPGA's banks stand 3.465 V.
RAILS = (
    ('U6', '+3V3', 'VIN_SYS', None, '10k7 0.1%', '49k9 0.1%'),
    ('U7', '+0V95', 'PWR_EN', 'PG_CORE', '100k', '60k4'),
    ('U8', '+0V85', 'PWR_EN', 'PG_CORE', '100k', '43k2'),
    ('U9', '+1V8', 'PG_CORE', 'PG_1V8', '21k', None),
    ('U10', '+1V1', 'PG_1V8', 'SYS_PG', '100k', '86k6'),
    ('U11', '+5V3', 'SYS_PG', None, '10k', '78k7'),
    ('U12', '+3V8', 'SYS_PG', None, '61k9', None),
)
# All seven run at 2.5 MHz, set by the resistor at S-CONF: 0 ohm with an outside divider, 26.1 k with a voltage from the table. The setting for
# 1 MHz, 11 k, is only allowed for 0.4 to 2.0 V and 50 uF. At 2.5 MHz a module may have 100 uF behind it, so none has more by the names of its
# capacitors (README.md, "Supplies"): U10's second one is smaller, and BIG goes by the net
SECOND = {'U10': '10u 25V'}                                         # 22 uF elsewhere
# Soft start: 1.5 ms elsewhere. +5V3 takes 15 ms. The firmware closes the screens' switches U15 and U16 ahead of it, so on its way it fills the
# 440 uF of both screen boards (hw/display-board/README.md, "The switch before the store")
SOFT = {'U11': '47n'}

# decoupling under and round the chips: net -> (count of 1 uF 0201, count of big ones in 0603), by owner
BIG = {'+0V95': '10u', '+1V1': '10u', '+1V8': '10u'}                # 22 uF elsewhere
DECOUPLE = (
    ('U1', '+0V95', 10, 4), ('U1', '+0V95_A', 4, 0), ('U1', '+0V85', 6, 2), ('U1', '+0V85_PLL', 1, 0),
    ('U1', '+1V1', 8, 2), ('U1', '+1V8', 10, 2), ('U1', '+1V8_MIPI', 4, 1), ('U1', '+3V3_FPGA', 4, 1),
    ('U2', '+1V1', 10, 2), ('U2', '+1V8', 4, 1),
)


def parts():
    p = {}

    def add(ref, lib, value, fp, mpn, mfr, nets, **fields):
        assert ref not in p, ref
        p[ref] = Part(lib, value, fp, mpn, mfr, {str(k): v for k, v in nets.items()}, fields)

    def r(ref, value, a, b='GND'):
        mpn = R_MPN[value]
        add(ref, 'Device:R', value, FP_R, *(mpn if isinstance(mpn, tuple) else (mpn, PANA)), {1: a, 2: b})

    def c(ref, value, a, b='GND'):
        fp, mpn, mfr = (C_PART[value] + (MURATA,))[:3]
        add(ref, 'Device:C', value, fp, mpn, mfr, {1: a, 2: b})

    # ---- the chips
    add('U1', 'fn_mcus_soc:Ti180J484', 'TI180J484I3', None, 'TI180J484I3', 'Efinix', fpga_nets())
    add('U2', 'fn_memory_storage:LPDDR4_x32_200ball', 'IS43LQ32256B', None, 'IS43LQ32256B-053BLI', 'ISSI', dram_nets())
    add('U3', 'Memory_Flash:W25Q128JVP', 'W25Q128JW', 'Package_SON:WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4.3mm', 'W25Q128JWPIQ',
        'Winbond', {1: 'CFG_SS_N', 2: 'CFG_D1', 3: 'CFG_D2', 4: 'GND', 5: 'CFG_D0', 6: 'CFG_CCK', 7: 'CFG_D3',
                    8: '+1V8', 9: 'GND'},
        Description='128 Mbit quad SPI flash, 1.7 V to 1.95 V (JW, not the 3 V JV)',
        Datasheet='https://www.winbond.com/hq/product/code-storage-flash-memory/serial-nor-flash/?__locale=en&partNo=W25Q128JW')
    m = {}
    for i, name in enumerate(MCU_PINS, 1):
        m[i] = 'GND' if name == 'VSS' else '+3V3' if name[0] == 'V' else MCU.get(name)
    add('U4', 'MCU_ST_STM32G4:STM32G474CEUx', 'STM32G474CEU6', 'Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm',
        'STM32G474CEU6', 'STMicroelectronics', m)
    add('U5', 'fn_sensors:LSM6DSV16X', 'LSM6DSV16X', None, 'LSM6DSV16XTR', 'STMicroelectronics',
        {1: 'IMU_SPI_MISO', 2: 'GND', 3: 'GND', 4: 'IMU_INT1', 5: '+3V3', 6: 'GND', 7: 'GND', 8: '+3V3', 9: None,
         10: None, 11: None, 12: 'IMU_SPI_CS_N', 13: 'IMU_SPI_SCK', 14: 'IMU_SPI_MOSI'})

    # ---- input: battery, USB-C, power multiplexer
    add('J1', 'Connector_Generic_MountingPin:Conn_01x06_MountingPin', 'BATTERY',
        'fn_connectors:Molex_Pico-EZmate_78171-0006', '78171-5006', 'Molex',
        {1: 'VBAT', 2: 'VBAT', 3: 'GND', 4: 'GND', 5: 'BAT_SCL', 6: 'BAT_SDA', 'MP': 'GND'})
    add('D1', 'Device:D_Zener', 'SMF9.0A', 'Diode_SMD:D_SMF', 'SMF9.0A', 'Littelfuse', {1: 'VBAT', 2: 'GND'},
        Description='TVS, unidirectional, 9 V standoff, 15.4 V clamp, SOD-123FL. Pad 1 is the cathode',
        Datasheet='https://www.littelfuse.com/products/tvs-diodes/surface-mount/smf.aspx')
    # the battery cable unplugs at the goggle (D-57), so its two data contacts can be touched. The pull-ups are on the MCU's side
    add('U23', 'Power_Protection:TPD2E2U06DRL', 'TPD2E2U06', 'Package_TO_SOT_SMD:SOT-553', 'TPD2E2U06DRLR', TI,
        {1: None, 2: None, 3: 'BAT_SCL', 4: 'GND', 5: 'BAT_SDA'})
    r('R127', '100R', 'BAT_SCL', 'GAUGE_SCL')
    r('R128', '100R', 'BAT_SDA', 'GAUGE_SDA')
    u = {k: None for k in ('A8', 'B8')}
    u.update({k: 'GND' for k in ('A1', 'A12', 'B1', 'B12', 'SH')})
    u.update({k: 'VBUS' for k in ('A4', 'A9', 'B4', 'B9')})
    u.update({'A5': 'USB_CC1', 'B5': 'USB_CC2', 'A6': 'USB_C_P', 'B6': 'USB_C_P', 'A7': 'USB_C_N', 'B7': 'USB_C_N'})
    add('J2', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C',
        'Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal', 'USB4105-GF-A', 'GCT', u)
    r('R1', '5k1', 'USB_CC1')
    r('R2', '5k1', 'USB_CC2')
    add('U21', 'Power_Protection:USBLC6-2SC6', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 'USBLC6-2SC6',
        'STMicroelectronics', {1: 'USB_C_P', 2: 'GND', 3: 'USB_C_N', 4: 'USB_C_N', 5: 'VBUS', 6: 'USB_C_P'})
    add('U20', 'Interface_USB:TS3USB30ERSWR', 'TS3USB30E', 'Package_DFN_QFN:Texas_RSW0010A_UQFN-10_1.4x1.8mm_P0.4mm',
        'TS3USB30ERSWR', TI, {1: 'USB_MCU_P', 2: 'USB_CORE_P', 3: 'USB_C_P', 4: 'GND', 5: 'USB_C_N', 6: 'USB_CORE_N',
                              7: 'USB_MCU_N', 8: 'GND', 9: '+3V3', 10: 'USB_SEL'})
    c('C1', '100n', '+3V3')
    r('R3', '100k', 'USB_SEL')
    add('U13', 'fn_power_management:TPS2121RUX', 'TPS2121', None, 'TPS2121RUXR', TI,
        {1: 'VIN_SYS', 2: 'VBUS', 3: 'GND', 4: 'GND', 5: 'GND', 6: 'MUX_PR1', 7: 'VBAT', 8: 'VIN_SYS', 9: 'MUX_ST',
         10: 'MUX_ILIM', 11: 'MUX_SS', 12: 'GND'})
    r('R4', '390k', 'VBAT', 'MUX_PR1')
    r('R5', '100k', 'MUX_PR1')
    r('R6', '44k2', 'MUX_ILIM')
    c('C2', '10n', 'MUX_SS')
    r('R7', '10k', '+3V3', 'MUX_ST')
    c('C3', '1u 25V', 'VBAT')
    c('C4', '1u 25V', 'VBUS')
    c('C5', '10u 25V', 'VIN_SYS')
    c('C6', '10u 25V', 'VIN_SYS')
    r('R8', '100k', 'VBAT', 'VBAT_SENSE')
    r('R9', '40k2', 'VBAT_SENSE')
    c('C7', '100n', 'VBAT_SENSE')
    r('R10', '100k', 'VBUS', 'VBUS_SENSE')
    r('R11', '100k', 'VBUS_SENSE')

    # ---- the converters: U6 has parts R20.., C20..; the next one ten numbers on
    for k, (ref, out, en, pg, lo, hi) in enumerate(RAILS):
        n = 20 + 10 * k
        name = out.strip('+')
        fb, cfg, ss = 'FB_' + name, 'CFG_' + name, 'SS_' + name
        add(ref, 'fn_power_management:TPSM82903', 'TPSM82903', None, 'TPSM82903SISR', TI,
            {1: 'VIN_SYS', 2: 'VIN_SYS', 3: en, 4: cfg, 5: ss, 6: pg, 7: fb, 8: None, 9: out, 10: out, 11: 'GND'})
        r('R%d' % n, '0R' if hi else '26k1', cfg)
        r('R%d' % (n + 1), lo, fb)
        if hi:
            r('R%d' % (n + 2), hi, out, fb)
        c('C%d' % n, '10u 25V', 'VIN_SYS')
        c('C%d' % (n + 1), '22u', out)
        c('C%d' % (n + 2), SECOND.get(ref, '22u'), out)
        c('C%d' % (n + 3), SOFT.get(ref, '4n7'), ss)
    r('R12', '100k', 'PWR_EN')
    r('R13', '100k', '+3V3', 'PG_CORE')
    r('R14', '100k', '+3V3', 'PG_1V8')
    r('R15', '10k', '+1V8', 'SYS_PG')

    # ---- switched rails
    def switch(ref, vin, on, out, what):
        add(ref, 'fn_power_management:TPS22919DCK', 'TPS22919', 'Package_TO_SOT_SMD:SOT-363_SC-70-6', 'TPS22919DCKR', TI,
            {1: vin, 2: 'GND', 3: on, 4: None, 5: out, 6: out}, Description=what)
    switch('U14', '+3V3', 'PG_CORE', '+3V3_FPGA', '5.5 V, 1.5 A load switch: the 3.3 V of the FPGA, after its core supplies')
    switch('U15', '+5V3', 'POD_L_PWR', 'VPOD_L', '5.5 V, 1.5 A load switch: 5.3 V of the left screen')
    switch('U16', '+5V3', 'POD_R_PWR', 'VPOD_R', '5.5 V, 1.5 A load switch: 5.3 V of the right screen')
    switch('U18', 'VBUS', 'USB_SEL', 'CORE_VBUS', '5.5 V, 1.5 A load switch: USB supply sense of the thermal core')
    add('U17', 'fn_power_management:TPS22918DBV', 'TPS22918', 'Package_TO_SOT_SMD:SOT-23-6', 'TPS22918DBVR', TI,
        {1: '+3V3', 2: 'GND', 3: 'CORE_EN', 4: 'CORE_CT', 5: '3V3_CORE_SW', 6: '3V3_CORE_SW'},
        Datasheet='https://www.ti.com/lit/ds/symlink/tps22918.pdf',
        Description='5.5 V, 2 A, 52 mOhm load switch, rise time set at CT, quick output discharge through QOD')
    # Until it is loaded the FPGA pulls the core's lines up by itself. So the core gets its supply first, and U19 holds it in reset until CDONE
    # says that the FPGA is loaded. Then the line floats, as FLIR wants it while the core starts
    add('U19', '74xGxx:74LVC1G125', 'SN74LV1T125', 'Package_TO_SOT_SMD:SOT-353_SC-70-5', 'SN74LV1T125DCKR', TI,
        {1: 'CDONE', 2: 'GND', 3: 'GND', 4: 'CORE_RESET_N', 5: '+3V3'},
        Datasheet='https://www.ti.com/lit/ds/symlink/sn74lv1t125.pdf',
        Description='Buffer with a three-state output, on while /OE is low, with 1.8 V compatible inputs at a 3.3 V supply')
    r('R16', '100k', 'CORE_EN')
    r('R17', '100k', 'POD_L_PWR')
    r('R18', '100k', 'POD_R_PWR')
    c('C8', '220p', 'CORE_CT')
    c('C9', '1u', '3V3_CORE_SW')
    add('FB1', 'Device:FerriteBead', '26R 6A', 'Inductor_SMD:L_0603_1608Metric', 'BLM18KG260TN1D', MURATA,
        {1: '3V3_CORE_SW', 2: '+3V3_CORE'})
    c('C10', '22u', '+3V3_CORE')
    c('C87', '1u', '+3V3')                                          # at the inputs of U14, U15 and U16, as TI asks
    c('C88', '1u', '+5V3')
    c('C89', '1u', '+5V3')
    c('C11', '1u', 'VPOD_L')
    c('C12', '1u', 'VPOD_R')
    c('C13', '100n', '+3V3')
    c('C14', '1u', 'CORE_VBUS')
    c('C15', '10u', '+3V8')
    c('C16', '10u', '+3V8')

    # ---- FPGA odds and ends
    for ref, a, b, mpn, v in (('FB2', '+0V95', '+0V95_A', 'BLM15PG100SN1D', '10R 1A'),
                              ('FB3', '+0V85', '+0V85_PLL', 'BLM15PG100SN1D', '10R 1A'),
                              ('FB4', '+1V8', '+1V8_MIPI', 'BLM15PG100SN1D', '10R 1A')):
        add(ref, 'Device:FerriteBead', v, 'Inductor_SMD:L_0402_1005Metric', mpn, MURATA, {1: a, 2: b})
    for i, bank in enumerate(('2A', '2C', '3A', '4A', '4C')):
        r('R%d' % (100 + i), '10k', 'REF_' + bank)
    r('R105', '240R', 'DDR_CAL')
    r('R106', '240R', '+1V1', 'DDR_ZQ')
    r('R107', '10k', '+1V1', 'DDR_ODT_A')
    r('R108', '10k', '+1V1', 'DDR_ODT_B')
    for i, net in enumerate(('CFG_SS_N', 'CFG_CSI', 'CFG_TEST_N', 'CFG_NSTATUS', 'CDONE', 'CRESET_N')):
        r('R%d' % (109 + i), '10k', '+1V8', net)
    r('R115', '10k', 'CFG_CBSEL0')
    r('R116', '10k', 'CFG_CBSEL1')
    add('D2', 'Device:D_Schottky', 'BAT54XV2', 'Diode_SMD:D_SOD-523', 'BAT54XV2T1G', 'onsemi', {1: 'SYS_PG', 2: 'CRESET_N'})
    c('C17', '100n', '+1V8')
    # 27 MHz: one PLL of the FPGA makes 148.5 MHz, twice the cameras' clock, from it. 25 MHz would take two in a row
    add('X1', 'Oscillator:SG-210STF', '27 MHz', 'Oscillator:Oscillator_SMD_ECS_2520MV-xxx-xx-4Pin_2.5x2.0mm', 'SG-210STF 27.0000ML3', 'Epson',
        {1: '+3V3_FPGA', 2: 'GND', 3: 'REFCLK_OSC', 4: '+3V3_FPGA'})
    add('U22', 'fn_ics_general:LMK1C1102PW', 'LMK1C1102', None, 'LMK1C1102PWR', TI,
        {1: 'REFCLK_OSC', 2: '+3V3_FPGA', 3: 'REFCLK_Y0', 4: 'GND', 5: None, 6: '+3V3_FPGA', 7: None, 8: 'REFCLK_Y1'})
    r('R118', '33R', 'REFCLK_Y0', 'REFCLK_REAR')
    r('R119', '33R', 'REFCLK_Y1', 'REFCLK_FRONT')
    c('C18', '100n', '+3V3_FPGA')
    c('C19', '100n', '+3V3_FPGA')

    # ---- microcontroller and sensor
    for i, v in enumerate(('100n', '100n', '100n', '4u7', '1u', '1u')):
        c('C%d' % (90 + i), v, '+3V3')
    c('C96', '100n', 'MCU_NRST')
    r('R120', '10k', 'MCU_BOOT0')
    c('C97', '100n', '+3V3')
    c('C98', '100n', '+3V3')
    r('R121', '2k2', '+3V3', 'GAUGE_SCL')
    r('R122', '2k2', '+3V3', 'GAUGE_SDA')

    # ---- cables
    add('J3', 'Connector_Generic_MountingPin:Conn_01x20_MountingPin', 'BUTTONS, LIGHT',
        'Connector_FFC-FPC:Hirose_FH12-20S-0.5SH_1x20-1MP_P0.50mm_Horizontal', 'FH12-20S-0.5SH(55)', 'Hirose',
        dict({i: n for i, n in enumerate(BOARD_F, 1)}, MP='GND'))
    n = 123
    for ref, side, nets in (('J4', 'L', pod('L')), ('J5', 'R', pod('R'))):
        add(ref, 'Connector_Generic_MountingPin:Conn_01x30_MountingPin', 'SCREEN ' + side,
            'fn_connectors:IPEX_CABLINE-CA-II_20682-030E-02', '20682-030E-02', 'I-PEX', nets)
        for s in ('SCL', 'SDA'):
            r('R%d' % n, '2k2', '+1V8', 'POD_%s_%s' % (side, s))
            n += 1
    fh = 'Connector_FFC-FPC:Hirose_FH26-39S-0.3SHW_2Rows-39Pins-1MP_P0.60mm_Horizontal'
    for ref, value, nets in (('J6', 'CAMERA L', camera('L')), ('J7', 'CAMERA R', camera('R')), ('J8', 'THERMAL CORE', thermal())):
        add(ref, 'Connector_Generic_MountingPin:Conn_01x39_MountingPin', value, fh, 'FH26W-39S-0.3SHW(60)', 'Hirose', nets)

    # ---- decoupling
    n = 100
    for owner, net, small, big in DECOUPLE:
        for v, count in (('1u 0201', small), (BIG.get(net, '22u 6V3'), big)):
            for _ in range(count):
                c('C%d' % n, v, net)
                n += 1

    # ---- mechanical and test
    for i in range(1, 8):
        add('H%d' % i, 'Mechanical:MountingHole_Pad', 'M2', 'fn_mechanicals_misc:MountingHole_2.2mm_M2_Ring4.0mm_Post4.4mm', '', '', {1: 'GND'})
    for i in range(1, 7):
        add('FID%d' % i, 'Mechanical:Fiducial', 'Fiducial', 'Fiducial:Fiducial_0.5mm_Mask1mm', '', '', {})
    for i, net in enumerate(TESTPADS, 1):
        add('TP%d' % i, 'Connector:TestPoint', net, FP_TP, '', '', {1: net})
    return p


TESTPADS = ('GND', 'VIN_SYS', '+3V3', '+0V95', '+0V85', '+1V8', '+1V1', '+5V3', '+3V8', '+3V3_CORE', 'MCU_SWDIO', 'MCU_SWCLK',
            'MCU_NRST', 'MCU_BOOT0', 'JTAG_TCK', 'JTAG_TMS', 'JTAG_TDI', 'JTAG_TDO', 'CDONE', 'CFG_NSTATUS')


if __name__ == '__main__':
    P = parts()
    use = {}
    for ref, q in P.items():
        for pin, net in q.nets.items():
            if net:
                use.setdefault(net, []).append(ref + '.' + pin)
    print('%d parts, %d nets' % (len(P), len(use)))
    print('one pin only:', {k: v for k, v in use.items() if len(v) < 2})

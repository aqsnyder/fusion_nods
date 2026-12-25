"""imx585: the IMX585's pins, the flex connector's pins and how the two join. The schematic, the library and the
layout all read this file; `python3 imx585.py` checks the tables.

Sources of PINS (checked 2026-12-22, they agree on every pin):
  - StarlightEye by Will Whang, an open-hardware IMX585 camera (MIT licence), https://github.com/will127534/StarlightEye
  - Sony's pin description table, in the data sheet Khadas publishes for its IMX585 camera (link only, not copied here):
    https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf
"""
# pads: letter = column, A at x = +9.0 to N at x = -9.0 (no I); number = row, 1 at y = -7.5 to 11 at y = +7.5, 1.5 mm
# apart, seen from the top of the board with the footprint not turned. The die's cavity takes F5-F7, G5-G7, H5-H7.
COLS = 'ABCDEFGHJKLMN'
PINS = {
    'A': {3: 'VDDMIO', 4: 'VDDLSC', 5: 'TVMON2', 6: 'TVMON1', 7: 'VLOADLM', 8: 'VDDLSC', 9: 'VDDMIO'},
    'B': {3: 'VSSLSC', 4: 'VSSLSC', 5: 'NC', 6: 'VDDSUB', 7: 'NC', 8: 'VSSLSC', 9: 'NC'},
    'C': {1: 'SLAMODE0', 2: 'XCLR', 3: 'XMASTER', 4: 'NC', 5: 'VSSHPX', 6: 'VSSHCP', 7: 'VSSHDA', 8: 'VSSHPX', 9: 'NC',
          10: 'VSSLCN', 11: 'VDDLCN'},
    'D': {1: 'TENABLE', 2: 'SLAMODE1', 3: 'VSSHPX', 4: 'VDDHPX', 5: 'VRHT', 6: 'VDDHCP', 7: 'VDDHDA', 8: 'VDDHCM', 9: 'NC',
          10: 'NC', 11: 'NC'},
    'E': {1: 'XHS', 2: 'XVS', 3: 'VSSHPX', 4: 'VRLFR', 5: 'NC', 6: 'NC', 7: 'NC', 8: 'VDDHPX', 9: 'NC', 10: 'TOUT4', 11: 'TOUT5'},
    'F': {1: 'SDA', 2: 'SCL', 3: 'VSSHPX', 4: 'VRLST', 8: 'VSSHPX', 9: 'NC', 10: 'TOUT2', 11: 'TOUT3'},
    'G': {1: 'INCK', 2: 'VSSLPL2', 3: 'NC', 4: 'NC', 8: 'NC', 9: 'NC', 10: 'TOUT0', 11: 'TOUT1'},
    'H': {1: 'VDDMIO', 2: 'VSSLSC', 3: 'NC', 4: 'VSSHPX', 8: 'VSSHPX', 9: 'NC', 10: 'VSSLCN', 11: 'VDDLCN'},
    'J': {1: 'VDDLSC', 2: 'VSSLSC', 3: 'NC', 4: 'VDDHPX', 5: 'NC', 6: 'NC', 7: 'NC', 8: 'VDDHPX', 9: 'NC', 10: 'VSSLSC',
          11: 'VDDLSC'},
    'K': {1: 'DMO3N', 2: 'DMO3P', 3: 'VSSLSC', 4: 'NC', 5: 'VSSLPL1', 6: 'VSSLPL2', 7: 'VSSHPX', 8: 'VDDHCM', 9: 'VSSLSC',
          10: 'DMO8P', 11: 'DMO8N'},
    'L': {1: 'DMO1N', 2: 'DMO1P', 3: 'VSSLSC', 4: 'NC', 5: 'VDDLPL1', 6: 'VDDLPL2', 7: 'VDDLIF', 8: 'VDDMIF', 9: 'VSSLSC',
          10: 'DMO6P', 11: 'DMO6N'},
    'M': {3: 'DCK1P', 4: 'DMO2P', 5: 'DMO4P', 6: 'VSSLSC', 7: 'DMO7P', 8: 'DMO5P', 9: 'DCK2P'},
    'N': {3: 'DCK1N', 4: 'DMO2N', 5: 'DMO4N', 6: 'VDDLSC', 7: 'DMO7N', 8: 'DMO5N', 9: 'DCK2N'},
}
CORNERS = {'A1': (8.25, -6.75), 'A11': (8.25, 6.75), 'N1': (-8.25, -6.75), 'N11': (-8.25, 6.75)}     # 2.4 mm square, N.C.
PIN = {c + str(n): s for c, rows in PINS.items() for n, s in rows.items()}
PIN.update({k: 'NC' for k in CORNERS})


def pad_xy(pin):
    """Centre of a pad, footprint not turned, seen from the top, y down."""
    if pin in CORNERS:
        return CORNERS[pin]
    return (9.0 - 1.5 * COLS.index(pin[0]), -7.5 + 1.5 * (int(pin[1:]) - 1))


def supply(symbol):
    """The rail a supply pin belongs to: VDDH* and VDDSUB 3.3 V, VDDM* 1.8 V, VDDL* 1.1 V."""
    if symbol.startswith(('VDDH', 'VDDSUB')):
        return '+3.3VA'
    if symbol.startswith('VDDM'):
        return '+1V8'
    if symbol.startswith('VDDL'):
        return '+1V1'
    if symbol.startswith('VSS'):
        return 'GND'
    return None


# Sony's lane numbers from 1, CSI-2's from 0
LANES = {'D0': 'DMO1', 'D1': 'DMO2', 'D2': 'DMO3', 'D3': 'DMO4', 'CLK': 'DCK1'}
# J1, pin by pin on this board. On board A it is 40 minus the number. Which lane goes to which contact is chosen for the
# length of the whole way to the FPGA (layout.py, LINES); there and on the flex D0 to D3 are only names of the contacts.
# Of every pair P is the even pin, whose way through the connector is the longer one.
FLEX = {i: 'GND' for i in range(1, 40)}
FLEX.update({2: 'CSI_D1_P', 3: 'CSI_D1_N', 5: 'CSI_D3_N', 6: 'CSI_D3_P', 8: 'CSI_CLK_P', 9: 'CSI_CLK_N',
             11: 'CSI_D0_N', 12: 'CSI_D0_P', 14: 'CSI_D2_P', 15: 'CSI_D2_N',
             17: 'CAM_INCK', 19: 'CAM_XVS', 20: 'CAM_XHS', 22: 'CAM_XCLR', 23: 'CAM_SCL', 24: 'CAM_SDA', 25: 'CAM_EN',
             28: '+3V8', 29: '+3V8', 30: '+3V8', 31: '+3V8'})


def check():
    assert len(PIN) == 122, len(PIN)
    assert all(FLEX[n][-1] == ('N' if n % 2 else 'P') for n in FLEX if FLEX[n].startswith('CSI_'))
    count = {}
    for s in PIN.values():
        count[supply(s) or 'other'] = count.get(supply(s) or 'other', 0) + 1
    return count


if __name__ == '__main__':
    print(check())

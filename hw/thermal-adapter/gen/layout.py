#!/usr/bin/env python3
"""layout: build the thermal adapter's board from the schematic, with KiCad's Python (pcbnew).

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew; see gen/README.md):
    python3 hw/thermal-adapter/gen/layout.py draw            # the whole board, with the signal tracks in routes.txt

and, after parts have moved so far that routes.txt no longer fits, once with the autorouter:
    python3 hw/thermal-adapter/gen/layout.py build  WORK     # everything but the signals; WORK/board.dsn
    java -jar freerouting-1.9.0.jar -de WORK/board.dsn -do WORK/board.ses -mp 40 -da
    python3 hw/thermal-adapter/gen/layout.py finish WORK     # read WORK/board.ses, add plane vias, write routes.txt, draw
With `HOST_ +5V_HOST` after WORK, in both calls, only the nets whose names begin like that are routed; the others keep
their tracks.

What this script fixes: the board outline, every placement (PLACE), the four layers and their planes, the supply
path from USB-C to the core, the core's USB pair, the buck converter's hot loop, the ground spine and the fan-out
vias at J1, the ground of J2, the keep-out areas, the silkscreen. The signal tracks between those are the
autorouter's: finish() gives every ground and supply pad that is still on its own a via to its plane and keeps the
lot in routes.txt, which may be edited by hand. Do not move parts or tracks in the board editor, the next run would
put them back.

Frame: millimetres, x to the right and y down as in KiCad, origin at the centre of J1 (the Boson connector).
ORIGIN is where that point lies on the KiCad page.
"""
import math
import os
import re
import shutil
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_DIR = os.path.normpath(os.path.join(HERE, '..'))
NAME = 'thermal-adapter'
PCB = os.path.join(BOARD_DIR, NAME + '.kicad_pcb')
SCH = os.path.join(BOARD_DIR, NAME + '.kicad_sch')
STOCK_FP = os.path.join(os.environ.get('KICAD_SHARE', '/usr/share/kicad'), 'footprints')
ROUTES = os.path.join(HERE, 'routes.txt')
UUID_NS = uuid.UUID('7a1e3a2c-52a4-4b0b-9a38-1f0e5d2b7c41')
MM = pcbnew.FromMM
ORIGIN = (140.0, 100.0)
F, B, IN1, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu

# ---------------------------------------------------------------- the board
XL, XR, YT, YB = -19.5, 32.0, -17.5, 28.5          # outline
RADIUS = 1.0
YQ = 23.0                                          # J2 (bottom side), centred under J1
BOSON = (-10.5, -15.0, 10.5, 6.0)                  # the core's body over the board (datasheet figure 5, +-1 mm)
BX, BY = 25.2, 0.5                                 # U1, the buck converter

# ref: (x, y, rotation, side). Rotation is KiCad's (counter-clockwise on screen).
PLACE = {
    'J1': (0, 0, 180, 'F'), 'J2': (0, YQ, 0, 'B'),
    'U6': (-9.6, 11.6, 270, 'F'), 'U7': (0, 11.6, 270, 'F'), 'U8': (9.6, 11.6, 270, 'F'),
    'RN1': (-8.95, 16.6, 270, 'F'), 'RN2': (-11.6, 16.6, 270, 'F'),
    'RN3': (0.65, 16.6, 270, 'F'), 'RN4': (-2.0, 16.6, 270, 'F'),
    'RN5': (10.25, 16.6, 270, 'F'), 'RN6': (7.6, 16.6, 270, 'F'),
    # buffer decoupling: between one buffer's supply pin and the next one's ground pin
    'C24': (-4.8, 9.2, 90, 'F'), 'C25': (-4.8, 14.0, 90, 'F'),
    'C26': (4.8, 9.2, 90, 'F'), 'C27': (4.8, 14.0, 90, 'F'),
    'C28': (14.4, 9.2, 90, 'F'), 'C29': (14.4, 14.0, 90, 'F'),
    'R20': (3.6, 16.6, 0, 'F'), 'R25': (11.9, 7.1, 0, 'F'),
    # EXT_SYNC transceiver, left
    'U9': (-16.6, 9.5, 0, 'F'), 'C20': (-16.6, 7.0, 0, 'F'), 'R23': (-16.6, 5.9, 0, 'F'),
    'R18': (-16.6, 12.0, 0, 'F'), 'R22': (-16.6, 13.1, 0, 'F'), 'R19': (-16.6, 14.2, 0, 'F'),
    'R16': (-13.6, 4.6, 0, 'F'),
    # UART in and reset, right of the buffers
    'U10': (17.1, 10.5, 0, 'F'), 'C30': (17.1, 7.9, 0, 'F'), 'R15': (20.3, 10.0, 0, 'F'), 'R21': (20.3, 11.1, 0, 'F'),
    'U11': (17.1, 14.6, 0, 'F'), 'C19': (17.1, 17.3, 0, 'F'), 'R17': (20.3, 14.6, 0, 'F'),
    'R14': (12.6, 2.6, 0, 'F'),
    # the core's decoupling, bottom side right under pins 2 to 8
    'C17': (6.25, -4.23, 90, 'B'), 'C18': (7.35, -4.23, 90, 'B'), 'C16': (8.45, -4.23, 90, 'B'),
    'C15': (9.9, -3.6, 90, 'B'),
    # USB-C
    'J3': (XR - 3.675, -11.0, 90, 'F'), 'U5': (21.3, -11.0, 180, 'F'),
    'R1': (21.4, -8.4, 180, 'F'), 'R2': (21.4, -13.6, 180, 'F'), 'C1': (21.3, -15.5, 0, 'F'),
    'JP1': (13.6, -14.4, 0, 'F'),
    # eFuse
    'U4': (15.5, -4.6, 180, 'F'), 'C2': (12.9, -4.0, 90, 'F'), 'R3': (14.1, -6.8, 0, 'F'), 'R4': (16.2, -6.8, 0, 'F'),
    'R5': (18.4, -4.6, 0, 'F'), 'R6': (18.4, -5.8, 180, 'F'), 'C3': (16.6, -2.2, 0, 'F'),
    # buck
    'U1': (BX, BY, 90, 'F'), 'L1': (BX + 0.9, BY - 2.6, 0, 'F'),
    'C4': (BX - 1.9, BY - 2.05, 180, 'F'), 'C5': (BX - 2.2, BY - 4.0, 180, 'F'),
    'C7': (BX + 3.3, BY - 1.9, 270, 'F'), 'C8': (BX + 5.45, BY - 1.9, 270, 'F'),
    'R7': (BX + 2.4, BY + 1.0, 180, 'F'), 'C6': (BX + 2.4, BY + 2.1, 180, 'F'), 'R8': (BX + 0.3, BY + 2.3, 0, 'F'),
    # core switch, current measurement, filter
    'U2': (28.2, 6.4, 180, 'F'), 'C9': (31.0, 6.9, 90, 'F'), 'C10': (25.1, 5.45, 180, 'F'), 'R24': (25.1, 6.55, 180, 'F'),
    'JP4': (26.2, 9.9, 270, 'F'), 'JP3': (23.0, 8.9, 0, 'F'),
    'JP2': (29.9, 12.5, 0, 'F'), 'R9': (27.0, 12.5, 0, 'F'), 'R11': (27.0, 15.0, 0, 'F'), 'R10': (27.0, 17.6, 0, 'F'),
    'FB1': (24.4, 14.3, 180, 'F'), 'C11': (22.6, 16.4, 180, 'F'), 'C12': (22.6, 18.2, 180, 'F'),
    # 1.8 V, beside the plane it feeds
    'U3': (17.6, 3.6, 180, 'F'), 'C13': (20.5, 4.07, 90, 'F'), 'C14': (16.46, 6.35, 270, 'F'), 'R13': (14.1, 5.6, 180, 'F'),
    # lamp
    'R12': (29.8, 21.3, 90, 'F'), 'D1': (29.8, 24.0, 90, 'F'), 'JP5': (27.3, 25.2, 0, 'F'),
    # mechanical
    'H1': (-14.8, YQ, 0, 'F'), 'H2': (14.8, YQ, 0, 'F'),      # the card's M3 holes are 29.65 mm apart in Efinix's photographs
    'FID1': (-18.0, -16.0, 0, 'F'), 'FID2': (-18.0, 16.6, 0, 'F'), 'FID3': (30.5, 2.7, 0, 'F'),
}
# after placing, turn these parts by 180 degrees if needed so that the named pad faces n, s, e or w
FACE = {'C15': ('1', 's'), 'C16': ('1', 's'), 'C17': ('1', 's'), 'C18': ('1', 's'), 'C13': ('1', 's'),
        'C14': ('1', 'n'), 'C24': ('1', 'n'), 'C25': ('1', 's'), 'C26': ('1', 'n'), 'C27': ('1', 's'),
        'C28': ('1', 'n'), 'C29': ('1', 's'), 'C9': ('1', 's'), 'C2': ('1', 's')}
# where the reference of a part is printed: (x, y) or (x, y, angle). Only U, J, JP, D, L and FB show one.
REFS = {
    'J1': (-11.0, 0.0, 90), 'J2': (0.0, YQ - 7.6), 'J3': (27.3, -16.85), 'JP1': (13.6, -16.75),
    'JP2': (27.2, 18.95), 'JP3': (23.0, 6.5), 'JP4': (28.7, 9.2), 'JP5': (27.6, 23.4), 'D1': (31.25, 24.0, 90),
    'L1': (25.6, -3.7), 'FB1': (27.3, 13.75), 'U1': (23.2, 0.5), 'U2': (28.2, 4.1), 'U3': (17.6, 1.3),
    'U4': (19.0, -3.4), 'U5': (18.3, -11.9), 'U6': (-9.6, 7.1), 'U7': (0.0, 7.1), 'U8': (9.6, 7.1),
    'U9': (-16.6, 4.9), 'U10': (20.3, 8.8), 'U11': (20.2, 13.3),
}
# test points: schematic value (the name printed beside the pad) -> (x, y, where the name goes)
TESTPOINTS = {
    'FAULT': (22.2, -5.9, 'above'), '+3V3': (30.6, -4.8, 'left'), 'CORE_EN': (20.0, 23.5, 'right'),
    '+3V3_BOSON': (20.0, 21.6, 'right'), '+1V8': (14.7, 4.2, 'left'),
    'RESET_N': (20.0, 19.7, 'right'), 'OE_N': (5.4, 16.6, 'below'),
    'EXT_SYNC': (-7.7, 27.1, 'up'), 'VALID': (-5.5, 27.1, 'up'), 'D0': (-3.3, 27.1, 'up'),
    'HSYNC': (-1.1, 27.1, 'up'), 'PCLK': (1.1, 27.1, 'up'), 'VSYNC': (3.3, 27.1, 'up'),
    'UART_TX': (5.5, 27.1, 'up'), 'UART_RX': (7.7, 27.1, 'up'), '+3V3_HOST': (-10.25, 27.1, 'up'),
}
GND_TESTPOINTS = [(-15.4, -16.0, 'below'), (-17.9, 27.2, 'right'), (21.5, 27.0, 'right')]

# planes on In2.Cu (the rest of In2 and all of In1 are ground): one outline per net
PLANES = {
    '+1V8': [(-19.0, 6.4), (11.5, 6.4), (11.5, 5.0), (19.4, 5.0), (19.4, 19.6), (-19.0, 19.6)],
    '+3V3_BOSON': [(5.4, -3.6), (10.9, -3.6), (10.9, 1.0), (24.0, 1.0), (24.0, 12.8), (25.4, 12.8), (25.4, 19.3),
                   (19.9, 19.3), (19.9, 4.2), (5.4, 4.2)],
    '+5V': [(14.3, -5.4), (18.2, -5.4), (18.2, -6.9), (22.2, -6.9), (22.2, -5.4), (25.2, -5.4), (25.2, -0.4),
            (14.3, -0.4)],
    '+3V3': [(26.4, -4.4), (31.5, -4.4), (31.5, 9.2), (26.4, 9.2)],
    # the host's 5 V, from J2's left end to JP1, passes under HOST_SYNC_DIR here
    '+5V_HOST': [(-14.7, 15.2), (-12.95, 15.2), (-12.95, 18.9), (-9.5, 20.6), (-9.5, 23.1), (-10.9, 23.1), (-10.9, 21.2),
                 (-14.7, 18.0)],
}
# pours on the outer layers. Either pads, whose bounding box plus a margin is poured on their layer, or an
# outline on the top layer.
POURS = [
    ('+3V3', ['L1.2', 'C7.1', 'C8.1'], 0.25),
    ('+5V', ['C5.1', 'C4.1'], 0.25),
    ('+5V', ['U4.1', 'C3.1'], 0.2),
    ('+3V3_CORE', [(21.95, 6.0), (27.9, 6.0), (27.9, 9.95), (21.95, 9.95)], None),
    ('Net-(JP3-B)', [(22.0, 10.3), (27.15, 10.3), (27.15, 11.3), (25.9, 11.3), (25.9, 15.0), (24.5, 15.0),
                     (24.5, 12.5), (22.0, 12.5)], None),
    ('+3V3_BOSON', [(22.1, 13.45), (24.25, 13.45), (24.25, 15.4), (25.15, 15.4), (25.15, 19.0), (22.1, 19.0)], None),
    ('+3V3_BOSON', ['C15.1', 'C16.1', 'C17.1', 'C18.1'], 0.3),
    ('/Power/VIN_5V', ['JP1.2', 'C2.1', 'U4.6', 'R3.1'], 0.2),
    ('VBUS', ['J3.A4', 'J3.B4', 'C1.1', 'JP1.1'], 0.2),
]
# vias beside a pad, joined to it by a short track: (pad, dx, dy) from the pad's centre. Supply pads go to
# their plane on In2, ground pads to the ground plane on In1.
PAD_VIAS = [
    # supplies
    ('C3.1', -1.07, 0.0), ('C3.1', -0.1, 1.2), ('C5.1', 0.3, -1.25), ('C5.1', -0.35, -1.25),
    ('C7.1', 0.0, -1.25), ('C8.1', 0.0, -1.25), ('C9.1', 0.0, 1.07), ('R6.1', -0.16, -0.75),
    ('C11.1', 1.2, -0.45), ('C11.1', 1.2, 0.45), ('C12.1', 1.25, 0.2),
    ('U3.5', -1.01, 1.05),
    ('C24.1', 0.0, -1.07), ('C25.1', 0.0, 1.07), ('C26.1', 0.0, -1.07), ('C27.1', 0.0, 1.07),
    ('C28.1', 0.0, -1.07), ('C29.1', 0.0, 1.07),
    ('C20.1', -1.1, 0.0), ('C30.1', -1.1, 0.0), ('C19.1', -1.1, 0.0),
    # ground
    ('C1.2', 1.05, 0.0), ('C2.2', 0.0, -1.07), ('C3.2', 1.05, 0.0), ('C9.2', 0.0, -1.07), ('C10.2', -1.0, 0.0),
    ('C11.2', -1.1, 0.0), ('C12.2', -1.07, 0.0), ('C13.2', 0.0, -1.09), ('C14.2', 1.04, 0.0),
    ('C15.2', 0.0, -1.07), ('C16.2', 0.0, -1.05), ('C17.2', 0.0, -1.05), ('C18.2', 0.0, -1.05),
    ('C19.2', 1.05, 0.0), ('C20.2', 1.05, 0.0), ('C30.2', 1.05, 0.0),
    ('C24.2', 0.0, 1.07), ('C25.2', 0.0, -1.07), ('C26.2', 0.0, 1.07), ('C27.2', 0.0, -1.07),
    ('C28.2', 0.0, 1.07), ('C29.2', 0.0, -1.07), ('R8.2', 0.0, 1.05),
    ('U6.12', -1.03, 0.0), ('U6.13', -1.03, 0.0),
    ('C7.2', 1.05, 1.3), ('C8.2', 0.25, 1.4),
    ('R7.1', 0.85, 0.1), ('R5.2', 0.0, 1.05), ('R1.2', -1.04, 0.0), ('R2.2', -1.04, 0.0),
    ('R20.2', 0.0, 1.05), ('R22.2', 1.05, 0.0),
]
# short tracks drawn by hand: (net, width, [pads or points])
TRACKS = [
    # VBUS from both pad pairs of J3 to JP1 (the second pair and U5 join on the bottom, see vbus_links)
    ('VBUS', 0.5, [(24.3, -13.4), (23.3, -13.4), (22.75, -14.42), (20.53, -14.42), (13.6, -14.4)]),
    ('GND', 0.4, ['J3.A1', (25.22, -7.25)]), ('GND', 0.4, ['J3.A12', (25.22, -14.75)]),
    ('VBUS', 0.4, [(20.53, -14.42), 'C1.1']),
    # 5 V in: JP1 to the eFuse, round JP1's host pin
    ('/Power/VIN_5V', 0.5, ['JP1.2', (11.9, -11.86), (11.9, -3.22), 'C2.1']),
    ('/Power/VIN_5V', 0.3, ['C2.1', (13.6, -3.22), (14.0, -3.95), 'U4.6']),
    ('/Power/VIN_5V', 0.3, [(11.9, -6.8), 'R3.1']),
    ('+5V', 0.3, ['U4.1', (16.39, -3.2), 'C3.1']),
    ('+5V', 0.2, ['U1.6', 'U1.1']),
    # the core's supply path: switch, measuring jumper, bead, capacitors
    ('+3V3_CORE', 0.8, ['U2.6', 'JP4.1', 'JP3.1']),
    ('+3V3_CORE', 0.3, ['R24.2', (24.59, 9.05)]),
    ('Net-(JP3-B)', 0.8, ['JP3.2', 'JP4.2', (25.5, 11.6), (25.19, 13.2), 'FB1.1']),
    ('+3V3_BOSON', 0.8, ['FB1.2', 'C11.1', 'C12.1']),
    ('+3V3_CORE', 0.4, ['U3.1', 'C13.1', (21.1, 4.55), (22.6, 6.05), (22.6, 7.9), 'JP3.1']),
    ('+3V3_CORE', 0.25, ['U3.1', (17.6, 4.55), (17.6, 2.65), 'U3.3']),
    ('+1V8', 0.4, ['C14.1', (15.45, 5.6)]),
    ('+1V8', 0.3, ['R13.1', (15.45, 5.6)]),
    ('+1V8', 0.3, ['TP:+1V8', (16.0, 4.45)]),
    ('GND', 0.3, ['U3.2', 'C13.2']),
    ('+3V3', 0.5, ['U2.1', 'C9.1']),
    ('GND', 0.4, ['U2.2', 'C9.2']),
    ('+3V3', 0.4, [(30.65, -3.6), 'TP:+3V3']),
    ('+1V8', 0.3, ['U6.1', 'C24.1']), ('GND', 0.3, ['C24.2', (-3.6, 9.25)]),
    ('+1V8', 0.3, ['U6.24', 'C25.1']), ('GND', 0.3, ['C25.2', (-3.6, 13.95)]),
    ('+1V8', 0.3, ['U7.1', 'C26.1']), ('GND', 0.3, ['C26.2', (6.0, 9.25)]),
    ('+1V8', 0.3, ['U7.24', 'C27.1']), ('GND', 0.3, ['C27.2', (6.0, 13.95)]),
    ('+1V8', 0.3, ['U8.1', 'C28.1']), ('+1V8', 0.3, ['U8.24', 'C29.1']),
]
# The core's USB 2.0 as a pair, from U5 to J1: its centre line. 0.28 mm tracks 0.2 mm apart over the ground on L2 come
# to 90 ohm on this stack-up (kicad-physics). U5 has the two lines in the other order than J1, so D- dives under D+ once.
USB_W, USB_GAP = 0.28, 0.2
USB_PAIR = [(18.0, -9.5), (18.0, -8.75), (19.95, -6.8), (19.95, -0.2), (18.52, 1.23), (10.3, 1.23), (9.04, 2.49), (6.9, 2.49)]
VIDEO = ('CMOS_', 'HOST_', 'BOSON_', 'Net-(RN', 'Net-(U9-B)', '/Buffers and host/', '/Boson core/')


def X(v):
    return ORIGIN[0] + v


def Y(v):
    return ORIGIN[1] + v


def V(x, y):
    return pcbnew.VECTOR2I(MM(X(x)), MM(Y(y)))


# ---------------------------------------------------------------- netlist
def read_netlist():
    xml = os.path.join(os.environ.get('TMPDIR', '/tmp'), NAME + '-netlist.xml')
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', xml, SCH], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    r = ET.parse(xml).getroot()
    comps = {}
    for c in r.iter('comp'):
        f = {x.get('name'): (x.text or '') for x in c.find('fields')} if c.find('fields') is not None else {}
        props = {p.get('name'): p.get('value') for p in c.iter('property')}
        sp = c.find('sheetpath')
        f.setdefault('Datasheet', c.findtext('datasheet') or '')
        f.setdefault('Description', c.findtext('description') or '')
        comps[c.get('ref')] = dict(ref=c.get('ref'), value=c.findtext('value'), footprint=c.findtext('footprint'),
                                   fields=f, dnp='dnp' in props, bom='exclude_from_bom' not in props,
                                   board='exclude_from_board' not in props, sheet=sp.get('names'),
                                   sheetfile=props.get('Sheetfile', ''),
                                   path=sp.get('tstamps') + c.findtext('tstamps').split()[0], pins={})
    for n in r.iter('net'):
        name = n.get('name')
        if name.startswith('unconnected-('):              # the board file writes a slash in a pin's name so
            name = name.replace('/', '{slash}')
        for nd in n.iter('node'):
            if nd.get('ref') in comps:
                comps[nd.get('ref')]['pins'][nd.get('pin')] = name
    return comps


def lib_table():
    t = open(os.path.join(BOARD_DIR, 'fp-lib-table'), encoding='utf-8').read()
    return {name: os.path.normpath(uri.replace('${KIPRJMOD}', BOARD_DIR))
            for name, uri in re.findall(r'\(name "([^"]+)"\)\(type "KiCad"\)\(uri "([^"]+)"\)', t)}


class Board:
    def __init__(self, board):
        self.b = board
        self.nets = {}
        self.fps = {}
        self.tp = {}

    def net(self, name):
        if name not in self.nets:
            n = self.b.FindNet(name)
            if n is None:
                n = pcbnew.NETINFO_ITEM(self.b, name)
                self.b.Add(n)
            self.nets[name] = n
        return self.nets[name]

    def pad(self, key):
        ref, num = key.split('.')
        return next(p for p in self.fps[ref].Pads() if p.GetNumber() == num)

    def pad_at(self, key):
        p = self.pad(key).GetPosition()
        return (pcbnew.ToMM(p.x) - ORIGIN[0], pcbnew.ToMM(p.y) - ORIGIN[1])

    def pad_box(self, key):
        bb = self.pad(key).GetBoundingBox()
        return (pcbnew.ToMM(bb.GetLeft()) - ORIGIN[0], pcbnew.ToMM(bb.GetTop()) - ORIGIN[1],
                pcbnew.ToMM(bb.GetRight()) - ORIGIN[0], pcbnew.ToMM(bb.GetBottom()) - ORIGIN[1])

    # ---- copper
    def track(self, net, pts, width, layer=F, lock=True):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(V(x0, y0))
            t.SetEnd(V(x1, y1))
            t.SetWidth(MM(width))
            t.SetLayer(layer)
            t.SetNet(self.net(net))
            t.SetLocked(lock)                            # the autorouter leaves locked copper alone
            self.b.Add(t)

    def via(self, net, x, y, d=0.6, drill=0.3, lock=True):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(V(x, y))
        v.SetWidth(pcbnew.F_Cu, MM(d)) if _via_width_per_layer() else v.SetWidth(MM(d))
        v.SetDrill(MM(drill))
        v.SetNet(self.net(net))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(F, B)
        v.SetLocked(lock)
        self.b.Add(v)
        return v

    def zone(self, net, layer, pts, priority=0, name='', clearance=None, min_w=0.2, solid=True):
        if priority:                                     # zones that overlap need distinct priorities
            self.zones = getattr(self, 'zones', 0) + 1
            priority = priority * 20 + self.zones
        z = pcbnew.ZONE(self.b)
        z.SetLayer(layer)
        z.SetNet(self.net(net))
        z.SetZoneName(name)
        z.SetAssignedPriority(priority)
        z.SetMinThickness(MM(min_w))
        if clearance is not None:
            z.SetLocalClearance(MM(clearance))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(MM(0.25))
        z.SetThermalReliefSpokeWidth(MM(0.3))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        for x, y in pts:
            o.Append(MM(X(x)), MM(Y(y)))
        self.b.Add(z)
        return z

    # ---- graphics
    def line(self, x0, y0, x1, y1, layer, width=0.15):
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(x0, y0))
        s.SetEnd(V(x1, y1))
        s.SetLayer(layer)
        s.SetWidth(MM(width))
        self.b.Add(s)

    def arc(self, cx, cy, r, a0, layer, width):
        """A quarter circle from angle a0 to a0 + 90 degrees (screen angles, y down)."""
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        pm = (cx + r * math.cos(math.radians(a0 + 45)), cy + r * math.sin(math.radians(a0 + 45)))
        p1 = (cx + r * math.cos(math.radians(a0 + 90)), cy + r * math.sin(math.radians(a0 + 90)))
        s.SetArcGeometry(V(*p0), V(*pm), V(*p1))
        s.SetLayer(layer)
        s.SetWidth(MM(width))
        self.b.Add(s)

    def text(self, s, x, y, layer=pcbnew.F_SilkS, size=0.8, thick=0.15, rot=0, justify='center'):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s)
        t.SetPosition(V(x, y))
        t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
        t.SetTextThickness(MM(thick))
        t.SetTextAngleDegrees(rot)
        if layer in (pcbnew.B_SilkS, pcbnew.B_Fab, pcbnew.B_Cu):
            t.SetMirrored(True)
        t.SetHorizJustify({'left': pcbnew.GR_TEXT_H_ALIGN_LEFT, 'right': pcbnew.GR_TEXT_H_ALIGN_RIGHT,
                           'center': pcbnew.GR_TEXT_H_ALIGN_CENTER}[justify])
        self.b.Add(t)
        return t


def _via_width_per_layer():
    return False


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------------------------------------------------------------- footprints
SHOW_REF = ('U', 'J', 'JP', 'D', 'L', 'FB')


def make_footprint(bd, comp, libs):
    lib, name = comp['footprint'].split(':', 1)
    path = libs.get(lib, os.path.join(STOCK_FP, lib + '.pretty'))
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit('footprint not found: %s for %s' % (comp['footprint'], comp['ref']))
    fp.SetParent(bd.b)
    for g in fp.GraphicalItems():                      # the fab's narrowest silkscreen stroke is 0.15 mm
        if (g.GetClass() == 'PCB_SHAPE' and g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)
                and 0 < g.GetWidth() < MM(0.15)):
            g.SetWidth(MM(0.15))
    fp.SetFPIDAsString(comp['footprint'])
    fp.SetReference(comp['ref'])
    fp.SetValue(comp['value'])
    fp.SetPath(pcbnew.KIID_PATH(comp['path']))
    fp.SetSheetname('/' + comp['sheet'].strip('/').split('/')[-1] + '/')
    fp.SetSheetfile(comp['sheetfile'])
    for k, v in comp['fields'].items():
        if k in ('Reference', 'Value', 'Footprint'):
            continue
        if k == 'Datasheet':
            fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(v)
        elif k == 'Description':
            fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(v)
        elif fp.HasField(k):
            fp.GetField(k).SetText(v)
        else:
            f = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, k)
            f.SetText(v)
            f.SetVisible(False)
            f.SetLayer(pcbnew.F_Fab)
            fp.Add(f)
    fp.SetDNP(comp['dnp'])
    fp.SetExcludedFromBOM(not comp['bom'])
    for p in fp.Pads():
        n = comp['pins'].get(p.GetNumber())
        if n:
            p.SetNet(bd.net(n))
    ref = fp.Reference()
    ref.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
    ref.SetTextThickness(MM(0.15))
    prefix = re.match(r'[A-Z]+', comp['ref']).group(0)
    if prefix not in SHOW_REF:
        ref.SetVisible(False)
    return fp


def place(fp, x, y, rot, side):
    fp.SetPosition(V(x, y))
    if side == 'B':
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    want = FACE.get(fp.GetReference())
    if want:
        pad = next(p for p in fp.Pads() if p.GetNumber() == want[0])
        d = pad.GetPosition() - fp.GetPosition()
        now = ('e' if d.x > 0 else 'w') if abs(d.x) > abs(d.y) else ('s' if d.y > 0 else 'n')
        if now != want[1]:
            fp.SetOrientationDegrees(rot + 180)
            d = pad.GetPosition() - fp.GetPosition()
            now = ('e' if d.x > 0 else 'w') if abs(d.x) > abs(d.y) else ('s' if d.y > 0 else 'n')
            assert now == want[1], 'cannot face %s pad %s to %s' % (fp.GetReference(), want[0], want[1])


# ---------------------------------------------------------------- build
TEMPLATE = os.path.join(HERE, 'board-template.kicad_pcb')     # the board as kicad-project-template's new-board made it
# nominal PCBWay 4 layer, 1.6 mm: 1 oz everywhere, 0.2 mm prepreg (7628) under each outer layer. Confirm at order.
STACKUP = [('F.Cu', 'copper', 0.035), ('dielectric 1', 'prepreg', 0.2), ('In1.Cu', 'copper', 0.035),
           ('dielectric 2', 'core', 1.065), ('In2.Cu', 'copper', 0.035), ('dielectric 3', 'prepreg', 0.2),
           ('B.Cu', 'copper', 0.035)]


def drop_block(lines, head):
    """Remove a top-level item (one tab deep) that starts with `head`."""
    out, skip = [], False
    for ln in lines:
        if not skip and ln.startswith('\t(' + head):
            skip = True
        if not skip:
            out.append(ln)
        elif ln.rstrip() == '\t)':
            skip = False
    return out


def fresh_board():
    """Write the board file anew from the template: four copper layers, the stackup, nothing drawn."""
    lines = open(TEMPLATE, encoding='utf-8').read().split('\n')
    for head in ('gr_rect', 'gr_text'):
        lines = drop_block(lines, head)
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip() == '(0 "F.Cu" signal)':
            out += [ln, '\t\t(4 "In1.Cu" power)', '\t\t(6 "In2.Cu" power)']
        elif ln.strip() == '(layer "F.Cu"':                       # replace copper and dielectric down to B.Cu
            while lines[i].strip() != '(layer "B.Mask"':
                i += 1
            for name, kind, t in STACKUP:
                out.append('\t\t\t(layer "%s"' % name)
                out.append('\t\t\t\t(type "%s")' % kind)
                out.append('\t\t\t\t(thickness %s)' % t)
                if kind != 'copper':
                    out += ['\t\t\t\t(material "FR4")', '\t\t\t\t(epsilon_r 4.6)', '\t\t\t\t(loss_tangent 0.02)']
                out.append('\t\t\t)')
            continue
        else:
            out.append(ln)
        i += 1
    with open(PCB, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))


def outline(bd):
    L, w, r = pcbnew.Edge_Cuts, 0.1, RADIUS
    bd.line(XL + r, YT, XR - r, YT, L, w)
    bd.line(XR, YT + r, XR, YB - r, L, w)
    bd.line(XR - r, YB, XL + r, YB, L, w)
    bd.line(XL, YB - r, XL, YT + r, L, w)
    bd.arc(XR - r, YT + r, r, 270, L, w)
    bd.arc(XR - r, YB - r, r, 0, L, w)
    bd.arc(XL + r, YB - r, r, 90, L, w)
    bd.arc(XL + r, YT + r, r, 180, L, w)


def testpoints(bd, comps):
    """Place the test points by the name in their Value field, and print that name beside each pad."""
    gnd = list(GND_TESTPOINTS)
    for ref, c in sorted(comps.items()):
        if not ref.startswith('TP'):
            continue
        fp = bd.fps[ref]
        x, y, where = gnd.pop(0) if c['value'] == 'GND' else TESTPOINTS[c['value']]
        place(fp, x, y, 0, 'F')
        fab_name(fp)
        bd.tp[c['value']] = (x, y)
        name = c['value']
        if where == 'above':
            bd.text(name, x, y - 1.35)
        elif where == 'below':
            bd.text(name, x, y + 1.35)
        elif where == 'right':
            bd.text(name, x + 0.9, y, justify='left')
        elif where == 'left':
            bd.text(name, x - 0.9, y, justify='right')
        else:                                            # 'up': reads upward from the pad
            bd.text(name, x, y - 0.9, rot=90, justify='left')
    assert not gnd


def j1_ground_spine(bd):
    """Ground for J1's 19 ground pads: a spine between the two pad rows with vias to the ground plane, and a
    stub from each pad inward. The signal pads leave outward, so nothing crosses the spine."""
    comp_pins = [p for p in bd.fps['J1'].Pads() if p.GetNetname() == 'GND']
    xs = []
    for p in comp_pins:
        x, y = bd.pad_at('J1.' + p.GetNumber())
        bd.track('GND', [(x, y), (x, 0.0)], 0.2)
        xs.append(x)
    bd.track('GND', [(min(xs), 0.0), (max(xs), 0.0)], 0.5)
    for x in (-7.8, -5.8, -3.8, -1.8, 0.2, 2.2, 4.2, 5.4, 6.4, 7.6):
        bd.via('GND', x, 0.0, 0.5, 0.2)


def j1_supply(bd):
    """3V3 for J1 pads 2, 4, 6, 8: stubs outward to a bar and four vias, which come out on the bottom beside
    the core's decoupling capacitors and pass through the +3V3_BOSON plane on In2."""
    pts = [bd.pad_at('J1.%d' % n) for n in (2, 4, 6, 8)]
    yb = pts[0][1] - 1.16
    for x, y in pts:
        bd.track('+3V3_BOSON', [(x, y), (x, yb)], 0.2)
    xv = (6.3, 7.0, 7.7, 8.4)
    bd.track('+3V3_BOSON', [(xv[0], yb), (xv[-1], yb)], 0.5)
    for x in xv:
        bd.via('+3V3_BOSON', x, yb - 0.15, 0.5, 0.2)


def j1_fanout(bd):
    """J1's upper row (even pins) faces away from the buffers. Each signal there gets a via just above its pad,
    so that it runs under the connector on the bottom layer instead of round the connector's end."""
    used = []
    for p in bd.fps['J1'].Pads():
        net = p.GetNetname()
        if (int(p.GetNumber()) % 2 or net.startswith('unconnected')
                or net in ('GND', '+3V3_BOSON', '/Boson core/BOSON_GPIO2', 'BOSON_EXT_SYNC', 'BOSON_RESET_N',
                           'CMOS_VALID')):
            continue
        used.append((bd.pad_at('J1.' + p.GetNumber()), net))
    used.sort()
    yv = -2.55
    for i, ((x, y), net) in enumerate(used):
        left = i > 0 and x - used[i - 1][0][0] < 0.6            # the pin 0.4 mm to the left also has a via
        right = i + 1 < len(used) and used[i + 1][0][0] - x < 0.6
        xv = x + (0.3 if left else -0.3 if right else 0.0)
        bd.track(net, [(x, y), (x, -2.1), (xv, -2.1 - abs(xv - x)), (xv, yv)] if xv != x else [(x, y), (x, yv)], 0.15)
        bd.via(net, xv, yv, 0.5, 0.2)


def j2_ground(bd):
    """J2's ground pins join its centre blades on the bottom, and the blades go to the plane at five vias."""
    ys = sorted(bd.pad_at('J2.%d' % n)[1] for n in (1, 2))
    for sx in (-1, 1):
        for x in (1.2, 3.6):
            bd.track('GND', [(sx * x, ys[0]), (sx * x, ys[1])], 0.3, B)
        bd.track('GND', [(sx * 6.0, ys[0]), (sx * 6.0, YQ - 1.2), (sx * 5.3, YQ - 0.5), (sx * 5.3, YQ)], 0.3, B)
        bd.track('GND', [(sx * 6.0, ys[1]), (sx * 6.0, YQ + 1.2), (sx * 5.3, YQ + 0.5), (sx * 5.3, YQ)], 0.3, B)
        bd.via('GND', sx * 6.35, YQ)
        bd.track('GND', [(sx * 5.3, YQ), (sx * 7.4, YQ)], 0.4, B)
    bd.via('GND', 0.0, YQ)
    bd.track('GND', [(-1.0, YQ), (1.0, YQ)], 0.4, B)


def keepouts(bd):
    """No tracks or vias where a standoff or a screw head sits, nor beside a fiducial."""
    areas = []
    for ref in ('H1', 'H2'):
        x, y = PLACE[ref][:2]
        areas.append((ref, rect(x - 4.0, y - 3.0, x + 4.0, y + 3.0), False))
    for ref in ('FID1', 'FID2', 'FID3'):
        x, y = PLACE[ref][:2]
        areas.append((ref, rect(x - 1.15, y - 1.15, x + 1.15, y + 1.15), True))
    for ref, pts, pours in areas:
        z = pcbnew.ZONE(bd.b)
        z.SetIsRuleArea(True)
        z.SetZoneName('keep out, ' + ref)
        ls = pcbnew.LSET()
        ls.AddLayer(F)
        ls.AddLayer(B)
        z.SetLayerSet(ls)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        z.SetDoNotAllowZoneFills(pours)
        o = z.Outline()
        o.NewOutline()
        for x, y in pts:
            o.Append(MM(X(x)), MM(Y(y)))
        bd.b.Add(z)


def rn_stubs(bd):
    """Each series resistor's host side leaves straight toward J2 for a short way, so that the autorouter
    cannot run another net across under the pack and shut a pad in."""
    for ref, fp in bd.fps.items():
        if not ref.startswith('RN'):
            continue
        for p in fp.Pads():
            if p.GetNetname().startswith('HOST_'):
                x, y = bd.pad_at('%s.%s' % (ref, p.GetNumber()))
                bd.track(p.GetNetname(), [(x, y), (x, y + 1.0)], 0.15)


def vbus_links(bd):
    """On the bottom: J3's second pair of VBUS pads and U5's VBUS pin join the first pair, under the data lines."""
    x = 23.3
    for y in (-13.4, -8.6):
        bd.track('VBUS', [(24.3, y), (x, y)], 0.4)
        bd.via('VBUS', x, y)
    bd.track('VBUS', [(x, -13.4), (x, -8.6)], 0.5, B)
    ux, uy = bd.pad_at('U5.5')                            # U5's supply pin: under the trunk to JP1, and up to it
    bd.track('VBUS', [(ux, uy), (ux - 1.15, uy)], 0.3)
    bd.via('VBUS', ux - 1.15, uy)
    bd.track('VBUS', [(ux - 1.15, uy), (ux - 1.15, -14.42)], 0.4, B)
    bd.via('VBUS', ux - 1.15, -14.42)
    gx, gy = bd.pad_at('U5.2')                            # and its ground pin: a small via under the body
    bd.track('GND', [(gx, gy), (21.3, gy)], 0.3)
    bd.via('GND', 21.3, gy, 0.5, 0.2)


def beside(pts, d):
    """The line that runs d to the right of pts, seen along it, with mitred corners."""
    right = []                                           # one unit vector per leg, square to it
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        leg = math.hypot(bx - ax, by - ay)
        right.append((-(by - ay) / leg, (bx - ax) / leg))
    out = []
    for (x, y), (ux, uy), (vx, vy) in zip(pts, right[:1] + right, right + right[-1:]):
        k = d / (1 + ux * vx + uy * vy)
        out.append((x + k * (ux + vx), y + k * (uy + vy)))
    return out


def usb_pair(bd):
    """The core's USB data lines, side by side all the way from the protection to J1."""
    half = (USB_W + USB_GAP) / 2
    p, n = beside(USB_PAIR, -half), beside(USB_PAIR, half)
    bd.track('USB_D_P', [bd.pad_at('U5.4'), (18.9, -11.95), (p[0][0], -11.95 + 18.9 - p[0][0])] + p + [(6.38, p[-1][1])], USB_W)
    bd.track('USB_D_P', [(6.38, p[-1][1]), (5.8, p[-1][1] - 0.58), bd.pad_at('J1.11')], 0.15)
    dive, rise = (19.05, -10.05), (17.3, -10.05)
    bd.track('USB_D_N', [bd.pad_at('U5.6'), dive], USB_W)
    bd.via('USB_D_N', *dive, 0.5, 0.2)
    bd.track('USB_D_N', [dive, rise], USB_W, B)
    bd.via('USB_D_N', *rise, 0.5, 0.2)
    bd.track('USB_D_N', [rise, (n[0][0], rise[1] + n[0][0] - rise[0])] + n + [(6.46, n[-1][1])], USB_W)
    bd.track('USB_D_N', [(6.46, n[-1][1]), (6.2, n[-1][1] - 0.26), bd.pad_at('J1.9')], 0.15)
    bd.via('GND', 16.6, -10.6)                            # for the return current, which changes planes there


def buck(bd):
    """U1's switch node and its supply and ground pins: the hot loop, drawn by hand."""
    vin, sw, gnd = bd.pad_at('U1.6'), bd.pad_at('U1.5'), bd.pad_at('U1.4')
    l1, c4 = bd.pad_at('L1.1'), bd.pad_at('C4.1')
    bd.track('Net-(U1-SW)', [sw, (sw[0], l1[1] + 0.6), (l1[0], l1[1] + 0.3)], 0.25)
    bd.track('+5V', [vin, (vin[0], c4[1] + 0.55), (c4[0] + 0.2, c4[1] + 0.1)], 0.25)
    # ground pin: out to the right under L1's output pad, to the output capacitors and two vias to the plane
    c7 = bd.pad_at('C7.2')
    bd.track('GND', [gnd, (gnd[0], gnd[1] - 0.35), (gnd[0] + 0.55, gnd[1] - 0.35), (c7[0], c7[1])], 0.25)
    bd.via('GND', gnd[0] + 0.95, gnd[1] + 0.35)
    bd.track('GND', [(gnd[0] + 0.55, gnd[1] - 0.35), (gnd[0] + 0.95, gnd[1] + 0.35)], 0.25)
    # input capacitors: ground side straight down into the plane
    for key in ('C4.2', 'C5.2'):
        x, y = bd.pad_at(key)
        bd.via('GND', x - 1.05, y - 0.35)
        bd.via('GND', x - 1.05, y + 0.35)
        bd.track('GND', [(x, y), (x - 1.05, y - 0.35)], 0.4)
        bd.track('GND', [(x, y), (x - 1.05, y + 0.35)], 0.4)
    c8 = bd.pad_at('C8.2')
    bd.track('GND', [c7, c8], 0.4)


def pad_vias(bd):
    for key, dx, dy in PAD_VIAS:
        x, y = bd.pad_at(key)
        net = bd.pad(key).GetNetname()
        layer = bd.fps[key.split('.')[0]].GetLayer()
        bd.via(net, x + dx, y + dy)
        bd.track(net, [(x, y), (x + dx, y + dy)], 0.4, layer)


def hand_tracks(bd):
    for net, width, pts in TRACKS:
        line = []
        for p in pts:
            if isinstance(p, str) and p.startswith('TP:'):
                p = bd.tp[p[3:]]
            elif isinstance(p, str):
                assert bd.pad(p).GetNetname() == net, '%s is not on %s' % (p, net)
                p = bd.pad_at(p)
            line.append(p)
        bd.track(net, line, width)


def inner_planes(bd):
    whole = rect(XL, YT, XR, YB)
    # 0.2 mm from every via, not KiCad's 0.5: a row of vias then no longer cuts a slot into the plane
    bd.zone('GND', IN1, whole, 0, 'GND plane', 0.2)
    bd.zone('GND', IN2, whole, 0, 'GND fill, In2', 0.2)
    for net, pts in PLANES.items():
        bd.zone(net, IN2, pts, 1, '%s plane' % net, 0.2)


def check_contacts(board, ref):
    """Stop if copper of another net lies under a contact of the DF40 `ref`. The footprint's two rule areas say how far
    inward the contacts reach; each strip is as wide as its pad."""
    fp, found = board.FindFootprintByReference(ref), []
    layer = B if fp.IsFlipped() else F
    copper = []
    for t in board.GetTracks():
        if t.IsOnLayer(layer):
            shape = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(shape, layer, 0, 1000, pcbnew.ERROR_INSIDE)
            copper.append((t.GetNetname(), 'via' if t.GetClass() == 'PCB_VIA' else 'track', shape))
    copper += [(z.GetNetname(), 'pour', z.GetFilledPolysList(layer)) for z in board.Zones()
               if z.IsOnLayer(layer) and not z.GetIsRuleArea()]
    for area in fp.Zones():
        row = area.GetBoundingBox()
        for pad in fp.Pads():
            box = pad.GetBoundingBox()
            if not (row.GetTop() - 1000 <= box.GetBottom() and box.GetTop() <= row.GetBottom() + 1000):
                continue                                    # a pad of the other row
            strip = pcbnew.SHAPE_POLY_SET()
            strip.NewOutline()
            for x, y in rect(box.GetLeft(), row.GetTop(), box.GetRight(), row.GetBottom()):
                strip.Append(x, y)
            for net, what, shape in copper:
                if net != pad.GetNetname():
                    common = pcbnew.SHAPE_POLY_SET(strip)
                    common.BooleanIntersection(shape)
                    if common.Area() > 1e6:                 # nm2: a touch does not count
                        found.append('%s of %s under contact %s' % (what, net, pad.GetNumber()))
    if found:
        raise SystemExit('%s: %d times copper under a foreign contact: %s' % (ref, len(found), '; '.join(found[:12])))


def outer_pours(bd):
    whole = rect(XL, YT, XR, YB)
    bd.zone('GND', F, whole, 0, 'GND fill, top', solid=False)
    bd.zone('GND', B, whole, 0, 'GND fill, bottom', solid=False)
    for i, (net, what, margin) in enumerate(POURS):
        if margin is None:
            bd.zone(net, F, what, 2, '%s pour %d' % (net, i + 1))
            continue
        boxes = [bd.pad_box(k) for k in what]
        layer = bd.fps[what[0].split('.')[0]].GetLayer()
        r = (min(b[0] for b in boxes) - margin, min(b[1] for b in boxes) - margin,
             max(b[2] for b in boxes) + margin, max(b[3] for b in boxes) + margin)
        bd.zone(net, layer, rect(*r), 2, '%s pour %d' % (net, i + 1))


def silkscreen(bd):
    S = pcbnew.F_SilkS
    x0, y0, x1, y1 = BOSON
    # the core's body: corner marks only, so no ink runs through the parts
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        bd.line(cx, cy, cx + 2.5 * sx, cy, S)
        bd.line(cx, cy, cx, cy + 2.5 * sy, S)
    bd.text('BOSON', 0, -11.0, size=1.2, thick=0.2)
    bd.text('TOP OF IMAGE THIS SIDE', 0, 4.6, size=0.8)
    bd.text('CHECK J1 PINOUT AGAINST', 0, -8.6, size=0.8)
    bd.text('THE CORE BEFORE FITTING', 0, -7.3, size=0.8)
    bd.text('1', 8.9, 2.3)
    bd.text('2', 8.9, -2.3)
    bd.text('79', -9.1, 2.3)
    # the board's name reads upward along the left edge, beside the core
    bd.text('${BOARD_NAME}', -18.3, 3.0, size=1.0, thick=0.18, rot=90, justify='left')
    bd.text('REV ${REVISION}  ${RELEASE_DATE}', -16.7, 3.0, size=0.8, rot=90, justify='left')
    bd.text('fusion_nods', -15.3, 3.0, size=0.8, rot=90, justify='left')
    # jumpers
    x, y = PLACE['JP1'][:2]
    bd.text('USB', x + 1.9, y, justify='left')
    bd.text('5V', x + 1.9, y + 2.54, justify='left')
    bd.text('HOST', x + 1.9, y + 5.08, justify='left')
    x, y = PLACE['JP2'][:2]
    bd.text('ON', x, y - 3.6 + 1.3)
    bd.text('HOST', x, y + 5.08 + 2.35)
    bd.text('1V8 I/O ONLY', -1.5, 18.2, size=0.8)
    # bottom
    bd.text('J2: QSE1 OF THE FMC-QSE CARD', 0, YQ - 6.3, pcbnew.B_SilkS)
    bd.text('BANKS AND VADJ AT 1.8 V', 0, YQ - 5.0, pcbnew.B_SilkS)
    bd.text('${BOARD_NAME} REV ${REVISION}', 0, -12.0, pcbnew.B_SilkS, size=1.0, thick=0.18)
    bd.text('${RELEASE_DATE}', 0, -10.2, pcbnew.B_SilkS)


def name_uuids(board):
    """UUIDs from what an item is and where it lies, so that a rebuild writes the same file."""
    seen = {}

    def put(item, *key):
        text = '|'.join(str(k) for k in key)
        seen[text] = seen.get(text, 0) + 1
        item.SetUuid(pcbnew.KIID(str(uuid.uuid5(UUID_NS, '%s#%d' % (text, seen[text])))))

    def at(p):
        return '%d,%d' % (p.x, p.y)

    for fp in board.GetFootprints():
        ref = fp.GetReference()
        put(fp, 'footprint', ref)
        for f in fp.GetFields():
            put(f, ref, 'field', f.GetName())
        for kind, items in (('pad', fp.Pads()), ('graphic', fp.GraphicalItems()), ('zone', fp.Zones())):
            for i, item in enumerate(items):
                put(item, ref, kind, i)
    try:
        tracks = list(board.GetTracks())
    except TypeError:
        tracks = []
    for t in tracks:
        if t.GetClass() == 'PCB_VIA':
            put(t, 'via', t.GetNetname(), at(t.GetPosition()))
        else:
            put(t, 'track', t.GetNetname(), t.GetLayerName(), at(t.GetStart()), at(t.GetEnd()), t.GetWidth())
    for d in board.GetDrawings():
        if d.GetClass() == 'PCB_TEXT':
            put(d, 'text', d.GetLayerName(), at(d.GetPosition()), d.GetText())
        else:
            put(d, 'shape', d.GetLayerName(), d.GetShape(), at(d.GetStart()), at(d.GetEnd()), at(d.GetCenter()))
    for i in range(board.GetAreaCount()):
        z = board.GetArea(i)
        put(z, 'zone', z.GetZoneName(), z.GetLayerName(), z.GetNetname())


def in_position_file(fp):
    """Every part of the schematic belongs in the position file, fitted or not: kicad-fab-package lists the ones that are
    not placed. KiCad's own test points and solder jumpers are marked to stay out of it."""
    fp.SetExcludedFromPosFiles(False)


def fab_name(fp):
    """The reference on the fab layer, over the pad: for the assembly drawing, where the board itself prints a net name."""
    t = fp.Reference()
    t.SetLayer(pcbnew.F_Fab)
    t.SetPosition(fp.GetPosition())
    t.SetTextSize(pcbnew.VECTOR2I(MM(0.5), MM(0.5)))
    t.SetTextThickness(MM(0.08))
    t.SetVisible(True)


def fixed():
    """The board with everything but the signal tracks and the pours on the outer layers."""
    comps = read_netlist()
    libs = lib_table()
    fresh_board()
    board = pcbnew.LoadBoard(PCB)
    assert board.GetCopperLayerCount() == 4
    bd = Board(board)
    for ref, c in sorted(comps.items()):
        if not c['board'] or not c['footprint']:
            continue
        fp = make_footprint(bd, c, libs)
        if not re.match(r'(H|FID)\d', ref):
            in_position_file(fp)
        board.Add(fp)
        bd.fps[ref] = fp
    missing = [r for r in bd.fps if r not in PLACE and not r.startswith('TP')]
    assert not missing, 'no place for %s' % ' '.join(missing)
    for ref, (x, y, rot, side) in PLACE.items():
        place(bd.fps[ref], x, y, rot, side)
    for ref, at in REFS.items():
        t = bd.fps[ref].Reference()
        t.SetPosition(V(at[0], at[1]))
        t.SetTextAngleDegrees(at[2] if len(at) > 2 else 0)
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    for fp in bd.fps.values():
        fp.Value().SetVisible(False)                     # on the assembler's drawing (F.Fab) the values would cover the names
    for ref in ('JP4', 'JP5'):                           # KiCad's solder jumpers have no name there
        bd.text(ref, *PLACE[ref][:2], pcbnew.F_Fab, size=0.5, thick=0.08)
    testpoints(bd, comps)
    outline(bd)
    j1_ground_spine(bd)
    j1_supply(bd)
    j1_fanout(bd)
    usb_pair(bd)
    buck(bd)
    pad_vias(bd)
    hand_tracks(bd)
    vbus_links(bd)
    j2_ground(bd)
    keepouts(bd)
    silkscreen(bd)
    inner_planes(bd)
    return bd


def save(bd):
    name_uuids(bd.b)
    pcbnew.ZONE_FILLER(bd.b).Fill(bd.b.Zones())
    check_contacts(bd.b, 'J1')
    pcbnew.SaveBoard(PCB, bd.b)


def build(work, anew=()):
    """For the autorouter. It gets the inner planes only: it then drops a via at every ground and supply pad that the
    hand-drawn copper has not reached, instead of counting on an outer pour that its own tracks cut up. With `anew`, the
    beginnings of some nets' names, every other net keeps its tracks from routes.txt."""
    bd = fixed()
    if anew:
        print('%d lines of routes.txt stay' % read_routes(bd, but=tuple(anew), lock=True))
    rn_stubs(bd)
    pcbnew.ZONE_FILLER(bd.b).Fill(bd.b.Zones())
    os.makedirs(work, exist_ok=True)
    ok = pcbnew.ExportSpecctraDSN(bd.b, os.path.join(work, 'board.dsn'))
    outer_pours(bd)
    save(bd)
    print('%d footprints placed; board saved; DSN %s' % (len(bd.fps), 'written' if ok else 'FAILED'))


def draw():
    """The whole board, with the signal tracks from routes.txt."""
    bd = fixed()
    n = read_routes(bd)
    outer_pours(bd)
    save(bd)
    print('%d footprints, %d lines of routes.txt, zones filled, board saved: %d tracks and vias'
          % (len(bd.fps), n, len(list(bd.b.GetTracks()))))


# ---------------------------------------------------------------- routes.txt: the signal tracks as text
# One line per run of track: net, layer (F or B), width, then x y of each point. One line per via: net, "via",
# diameter/hole, x y. Tabs between the fields, millimetres in this file's frame.
def read_routes(bd, but=(), lock=False):
    n = 0
    for ln in open(ROUTES, encoding='utf-8'):
        if ln.startswith('#') or not ln.strip():
            continue
        net, what, size, at = ln.rstrip('\n').split('\t')
        if but and net.startswith(but):
            continue
        v = [float(t) for t in at.split()]
        assert bd.b.FindNet(net) is not None, 'routes.txt: the board has no net %s' % net
        if what == 'via':
            d, hole = size.split('/')
            bd.via(net, v[0], v[1], float(d), float(hole), lock=lock)
        else:
            bd.track(net, list(zip(v[::2], v[1::2])), float(size), {'F': F, 'B': B}[what], lock=lock)
        n += 1
    return n


def _runs(segs):
    """Segments joined end to end into runs of points."""
    left = sorted({tuple(sorted(s)) for s in segs if s[0] != s[1]})
    ends = {}
    for s in left:
        for p in s:
            ends[p] = ends.get(p, 0) + 1
    out = []
    while left:
        s = next((s for s in left if ends[s[0]] != 2 or ends[s[1]] != 2), left[0])
        left.remove(s)
        run = list(s) if ends[s[0]] != 2 else [s[1], s[0]]
        while ends[run[-1]] == 2:
            nxt = next((s for s in left if run[-1] in s), None)
            if nxt is None:
                break
            left.remove(nxt)
            run.append(nxt[1] if nxt[0] == run[-1] else nxt[0])
        out.append(run)
    return out


def write_routes(board, anew=()):
    """Every track and via that fixed() does not draw. With `anew`, only those of the nets whose names begin like that; the
    lines of the others stay as they stand."""
    kept = [ln.rstrip('\n') for ln in open(ROUTES, encoding='utf-8')
            if ln.strip() and not ln.startswith('#') and not ln.startswith(tuple(anew))] if anew else []
    def xy(p):
        return (round(pcbnew.ToMM(p.x) - ORIGIN[0], 4) + 0.0, round(pcbnew.ToMM(p.y) - ORIGIN[1], 4) + 0.0)

    def where(t):
        return (t.GetNetname(), t.GetLayer(), t.GetWidth(F) if t.GetClass() == 'PCB_VIA' else t.GetWidth()) + tuple(
            sorted((xy(t.GetStart()), xy(t.GetEnd()))))

    drawn = {where(t) for t in fixed().b.GetTracks()}
    segs, lines = {}, kept
    for t in board.GetTracks():
        if where(t) in drawn or (anew and not t.GetNetname().startswith(tuple(anew))):
            continue
        if t.GetClass() == 'PCB_VIA':
            lines.append('%s\tvia\t%g/%g\t%g %g' % ((t.GetNetname(), pcbnew.ToMM(t.GetWidth(F)), pcbnew.ToMM(t.GetDrill()))
                                                   + xy(t.GetPosition())))
        else:
            key = (t.GetNetname(), 'F' if t.GetLayer() == F else 'B', '%g' % pcbnew.ToMM(t.GetWidth()))
            segs.setdefault(key, []).append((xy(t.GetStart()), xy(t.GetEnd())))
    for key, ss in segs.items():
        lines += ['\t'.join(key) + '\t' + '  '.join('%g %g' % p for p in run) for run in _runs(ss)]
    with open(ROUTES, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# The signal tracks and the vias to the planes: read by layout.py draw, written by layout.py finish.\n'
                '# net, layer (F, B) and width or "via" and diameter/hole, then x y of each point, mm from the centre of J1.\n')
        f.write('\n'.join(sorted(lines)) + '\n')


# ---------------------------------------------------------------- finish: vias to the planes
def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _box_dist(px, py, box):
    dx = max(box[0] - px, 0.0, px - box[2])
    dy = max(box[1] - py, 0.0, py - box[3])
    return math.hypot(dx, dy)


def _inside(px, py, poly):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


class Copper:
    """What is on the board, in the layout frame, for the clearance tests of plane_vias()."""

    def __init__(self, board):
        mm = pcbnew.ToMM
        self.tracks, self.vias, self.pads = [], [], []
        for t in board.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                p = t.GetPosition()
                self.vias.append((mm(p.x) - ORIGIN[0], mm(p.y) - ORIGIN[1], mm(t.GetWidth(F)) / 2, t.GetNetname()))
            else:
                a, e = t.GetStart(), t.GetEnd()
                self.tracks.append((t.GetLayer(), mm(a.x) - ORIGIN[0], mm(a.y) - ORIGIN[1], mm(e.x) - ORIGIN[0],
                                    mm(e.y) - ORIGIN[1], mm(t.GetWidth()) / 2, t.GetNetname()))
        for fp in board.GetFootprints():
            for p in fp.Pads():
                bb = p.GetBoundingBox()
                box = (mm(bb.GetLeft()) - ORIGIN[0], mm(bb.GetTop()) - ORIGIN[1],
                       mm(bb.GetRight()) - ORIGIN[0], mm(bb.GetBottom()) - ORIGIN[1])
                layers = (F, B) if p.HasHole() else (fp.GetLayer(),)
                self.pads.append((layers, box, p.GetNetname(), (p.GetPosition().x, p.GetPosition().y, layers)))

    def free(self, x, y, r, layers, net, own=None, clr=0.2):
        """True if a disc of radius r at (x, y) on these layers keeps its clearance from everything else."""
        if not (XL + 0.6 + r < x < XR - 0.6 - r and YT + 0.6 + r < y < YB - 0.6 - r):
            return False
        for L, ax, ay, bx, by, hw, n in self.tracks:
            if L in layers and n != net and _seg_dist(x, y, ax, ay, bx, by) < r + hw + clr:
                return False
        for vx, vy, vr, n in self.vias:
            if math.hypot(x - vx, y - vy) < r + vr + (clr if n != net else 0.1):
                return False
        for Ls, box, n, p in self.pads:
            if p == own or not set(Ls) & set(layers):
                continue
            if _box_dist(x, y, box) < r + (clr + 0.05 if n != net else 0.1):
                return False
        return True


def _groups(cu, net, pads):
    """The copper of one net as connected groups: lists of ('pad', i) / ('via', i) / ('track', i)."""
    tracks = [t for t in cu.tracks if t[6] == net]
    vias = [v for v in cu.vias if v[3] == net]
    items = [('pad', i) for i in range(len(pads))] + [('via', i) for i in range(len(vias))] + \
            [('track', i) for i in range(len(tracks))]
    parent = {k: k for k in items}

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def join(a, b):
        parent[find(a)] = find(b)

    for i, (L, ax, ay, bx, by, hw, n) in enumerate(tracks):
        for end in ((ax, ay), (bx, by)):
            for j, (layers, box) in enumerate(pads):
                if L in layers and _box_dist(end[0], end[1], box) < 0.02:
                    join(('track', i), ('pad', j))
            for j, (vx, vy, vr, n2) in enumerate(vias):
                if math.hypot(end[0] - vx, end[1] - vy) < vr:
                    join(('track', i), ('via', j))
            for j, (L2, cx, cy, dx, dy, hw2, n2) in enumerate(tracks):
                if j != i and L2 == L and _seg_dist(end[0], end[1], cx, cy, dx, dy) < max(hw2, 0.02):
                    join(('track', i), ('track', j))
    for j, (vx, vy, vr, n2) in enumerate(vias):                # a via on a pad
        for k, (layers, box) in enumerate(pads):
            if _box_dist(vx, vy, box) < 0.02:
                join(('via', j), ('pad', k))
    out = {}
    for k in items:
        out.setdefault(find(k), []).append(k)
    return list(out.values())


def plane_vias(board, nets):
    """A via to its plane for every group of connected copper of these nets that has none: the autorouter
    leaves pads of a plane's net to the outer pours, which its own tracks cut into islands."""
    cu = Copper(board)
    mm = pcbnew.ToMM
    made = 0
    for net, plane in nets.items():
        pads, info = [], []
        for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
            for p in fp.Pads():
                if p.GetNetname() != net:
                    continue
                c, bb = p.GetPosition(), p.GetBoundingBox()
                px, py = mm(c.x) - ORIGIN[0], mm(c.y) - ORIGIN[1]
                hx, hy = mm(bb.GetWidth()) / 2, mm(bb.GetHeight()) / 2
                layers = (F, B) if p.HasHole() else (fp.GetLayer(),)
                pads.append((layers, (px - hx, py - hy, px + hx, py + hy)))
                info.append((p, px, py, hx, hy, fp.GetLayer(), p.HasHole(), (c.x, c.y, layers)))
        for group in _groups(cu, net, pads):
            if any(kind == 'via' or (kind == 'pad' and info[i][6]) for kind, i in group):
                continue                                          # already on the plane
            best = None
            for kind, i in group:
                if kind != 'pad':
                    continue
                p, px, py, hx, hy, layer, hole, key = info[i]
                if plane and not _inside(px, py, plane):
                    continue
                for k in range(16):
                    ang = k * math.pi / 8
                    ux, uy = math.cos(ang), math.sin(ang)
                    edge = min(hx / abs(ux) if abs(ux) > 1e-6 else 99, hy / abs(uy) if abs(uy) > 1e-6 else 99)
                    d = edge + 0.42
                    while d < edge + 2.4:
                        vx, vy = px + ux * d, py + uy * d
                        ok = cu.free(vx, vy, 0.3, (F, B), net, own=key)
                        if ok and plane:
                            ok = all(_inside(vx + ex, vy + ey, plane)
                                     for ex, ey in ((0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5)))
                        if ok:                                    # and the track from the pad to it
                            n = int(d / 0.05)
                            ok = all(cu.free(px + ux * d * j / n, py + uy * d * j / n, 0.125, (layer,), net, own=key)
                                     for j in range(n + 1))
                        if ok:
                            if best is None or d < best[0]:
                                best = (d, vx, vy, px, py, layer, p)
                            break
                        d += 0.1
            if best is None:
                continue
            d, vx, vy, px, py, layer, p = best
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(V(vx, vy))
            v.SetWidth(MM(0.6))
            v.SetDrill(MM(0.3))
            v.SetNet(p.GetNet())
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetLayerPair(F, B)
            board.Add(v)
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(V(px, py))
            t.SetEnd(V(vx, vy))
            t.SetWidth(MM(0.25))
            t.SetLayer(layer)
            t.SetNet(p.GetNet())
            board.Add(t)
            cu.vias.append((vx, vy, 0.3, net))
            cu.tracks.append((layer, px, py, vx, vy, 0.125, net))
            made += 1
    return made


def drop_stubs(board):
    """Take out segments of no length, which the session import leaves, and short segments with a free end
    (an escape stub the autorouter did not use). Done on the saved file as text, because removing items
    through pcbnew breaks its Python objects."""
    mm = pcbnew.ToMM
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            pads.append(((F, B) if p.HasHole() else (fp.GetLayer(),),
                         (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))))
    names = {'F.Cu': F, 'B.Cu': B, 'In1.Cu': IN1, 'In2.Cu': IN2}
    text = open(PCB, encoding='utf-8').read()
    seg = re.compile(r'\t\(segment\n\t\t\(start ([-\d.]+) ([-\d.]+)\)\n\t\t\(end ([-\d.]+) ([-\d.]+)\)\n'
                     r'(?:\t\t.*\n)*?\t\t\(layer "([^"]+)"\)\n(?:\t\t.*\n)*?\t\)\n')
    vias = [(float(x), float(y)) for x, y in re.findall(r'\t\(via\n(?:\t\t.*\n)*?\t\t\(at ([-\d.]+) ([-\d.]+)\)', text)]
    dropped = 0
    while True:
        segs = [(m, float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), names[m.group(5)])
                for m in seg.finditer(text)]
        change = None                                    # (match, replacement text)
        for m, x0, y0, x1, y1, L in segs:
            length = math.hypot(x1 - x0, y1 - y0)
            if length < 0.02:
                change = (m, '')
                break
            if length > 1.5:
                continue
            ends = ((x0, y0), (x1, y1))
            for e, (ex, ey) in enumerate(ends):
                held = (any(L in ls and _box_dist(ex, ey, box) < 0.02 for ls, box in pads)
                        or any(math.hypot(ex - vx, ey - vy) < 0.3 for vx, vy in vias)
                        or any(o is not m and oL == L and _seg_dist(ex, ey, ox0, oy0, ox1, oy1) < 0.05
                               for o, ox0, oy0, ox1, oy1, oL in segs))
                if held:
                    continue
                # a free end: cut the segment back to the last point where another track or a via joins it
                fx, fy = ends[1 - e]                     # the far, held end
                joins = [(math.hypot(px - fx, py - fy), px, py)
                         for o, ox0, oy0, ox1, oy1, oL in segs if o is not m and oL == L
                         for px, py in ((ox0, oy0), (ox1, oy1)) if _seg_dist(px, py, x0, y0, x1, y1) < 0.05]
                joins += [(math.hypot(vx - fx, vy - fy), vx, vy) for vx, vy in vias
                          if _seg_dist(vx, vy, x0, y0, x1, y1) < 0.05]
                joins = [j for j in joins if j[0] > 0.02]
                if not joins:
                    change = (m, '')
                else:
                    d, px, py = max(joins)
                    old = '(%s %s %s)' % ('start' if e == 0 else 'end', m.group(1 + 2 * e), m.group(2 + 2 * e))
                    new = '(%s %s %s)' % ('start' if e == 0 else 'end', ('%.4f' % px).rstrip('0').rstrip('.'),
                                          ('%.4f' % py).rstrip('0').rstrip('.'))
                    change = (m, m.group(0).replace(old, new, 1))
                break
            if change:
                break
        if change is None:
            break
        m, new = change
        text = text[:m.start()] + new + text[m.end():]
        dropped += 1
    with open(PCB, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    return dropped


def finish(work, anew=()):
    board = pcbnew.LoadBoard(PCB)
    ses = os.path.join(work, 'board.ses')
    if not pcbnew.ImportSpecctraSES(board, ses):
        raise SystemExit('could not read %s' % ses)
    nets = {'GND': None}
    nets.update(PLANES)
    n = plane_vias(board, nets)
    name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    stubs = drop_stubs(board)
    board = pcbnew.LoadBoard(PCB)                        # fill again without them
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    print('routes read, %d vias to the planes added, %d stubs removed' % (n, stubs))
    routed = os.path.join(work, 'routed.kicad_pcb')      # fixed() starts the board file anew
    shutil.move(PCB, routed)
    write_routes(pcbnew.LoadBoard(routed), anew)
    draw()


if __name__ == '__main__':
    if sys.argv[1:] == ['draw']:
        draw()
    elif len(sys.argv) > 2 and sys.argv[1] in ('build', 'finish'):
        {'build': build, 'finish': finish}[sys.argv[1]](sys.argv[2], sys.argv[3:])
    else:
        raise SystemExit(__doc__)

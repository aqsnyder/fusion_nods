#!/usr/bin/env python3
"""layout: build the battery board from the schematic, with KiCad's Python (pcbnew).

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew; see gen/README.md):
    python3 hw/battery-board/gen/layout.py build  WORK     # footprints, outline, planes, power copper; WORK/board.dsn
    java -jar freerouting-1.9.0.jar -de WORK/board.dsn -do WORK/board.ses -mp 25 -da
    python3 hw/battery-board/gen/layout.py finish WORK     # read WORK/board.ses, add plane vias, fill, save

Without the router: `build` and `finish` alone make the committed board again, from the router's last answer, which
`finish` keeps as gen/routes.ses.

The board functions are board C's (hw/thermal-adapter/gen/layout.py, loaded by shared.py). This file holds what
is particular to this board: outline, placement, planes, the charger's switching copper, the high-current path
from the cells to the output, and the four-wire connection of the sense resistor R24. The autorouter draws the
signal tracks between those. Change a table here and run all three steps again; do not move parts by hand.

Frame: millimetres, x to the right and y down as in KiCad, origin at the centre of the board, seen from the top
side, which faces away from the helmet. The interface file's y points up, so its y has the other sign here.
"""
import math
import os
import re
import shutil
import sys

import pcbnew

import shared

L = shared.layout()
F, B, IN1, IN2 = L.F, L.B, L.IN1, L.IN2
XL, XR, YT, YB = L.XL, L.XR, L.YT, L.YB = -28.0, 28.0, -7.6, 7.6
L.RADIUS = 1.5
ROUTES = os.path.join(L.HERE, 'routes.ses')
# x, y, how far the screw's head (top) and the tray's post (bottom) get when the screw sits at the edge of its hole (hw/tools/screws.py): two
# M2, and an M1.6 against the board's bending in a fall
HOLES = ((-25.0, 0.0, 2.3, 2.7), (25.0, 0.0, 2.3, 2.7), (4.6, -6.0, 1.85, 2.05))

UX, UY = -11.0, -2.0                               # U1, the charger
GX, GY = -15.5, 3.6                                # U2, the gauge
Q1, Q2 = (-14.4, -5.4), (-9.45, -5.4)              # the protection FETs
TX, TY = 11.5, -4.9                                # U3, the output eFuse

# ref: (x, y, rotation, side). Rotation is KiCad's (counter-clockwise on screen).
PLACE = L.PLACE = {
    # USB-C, its clamps and pull-downs
    'J1': (0, 5.325, 0, 'F'), 'U4': (-0.2, -1.2, 270, 'F'), 'R1': (-3.6, -0.63, 0, 'F'), 'R2': (3.4, -0.63, 0, 'F'),
    'D1': (7.85, 2.5, 0, 'F'), 'C1': (-6.95, 1.35, 0, 'F'),
    # charger: SYS capacitors left, inductor below, setting resistors above
    'U1': (UX, UY, 180, 'F'), 'L1': (-11.9, 3.3, 0, 'F'), 'C2': (-8.45, 4.0, 90, 'F'), 'C3': (-6.35, 4.0, 90, 'F'),
    'C6': (-14.55, -0.95, 90, 'F'), 'C7': (-16.3, -0.72, 90, 'F'), 'C8': (-18.75, -0.72, 90, 'F'),
    'C9': (-21.2, -0.72, 90, 'F'), 'C10': (-17.15, -4.95, 90, 'F'), 'C26': (-19.12, -4.95, 90, 'F'),
    'C5': (-13.4, -6.3, 0, 'F'), 'C4': (-13.2, -2.5, 90, 'B'),
    'R3': (-10.85, -5.75, 90, 'F'), 'R4': (-9.8, -5.75, 90, 'F'), 'R5': (-8.75, -5.75, 90, 'F'),
    'R6': (-6.05, -5.8, 90, 'F'), 'JP1': (-6.55, -3.05, 0, 'F'),
    'D3': (7.8, 6.6, 0, 'F'), 'R7': (7.8, 5.2, 0, 'F'),
    # output, and the other two of the charger's five SYS capacitors, which have no room beside the first three
    'U3': (TX, TY, 0, 'F'), 'C24': (11.6, -1.6, 90, 'F'), 'C25': (9.6, -1.6, 90, 'F'), 'C11': (8.4, -4.05, 0, 'F'), 'R8': (8.9, -5.45, 0, 'F'), 'R9': (8.9, -6.65, 0, 'F'),
    'C12': (10.95, -6.8, 0, 'F'), 'R10': (13.3, -6.8, 0, 'F'), 'C13': (15.95, -5.9, 0, 'F'), 'D2': (16.2, -3.75, 0, 'F'),
    'J2': (18.0, 2.5, 90, 'F'), 'U5': (20.5, -3.7, 0, 'F'),
    'R11': (19.4, -5.55, 0, 'F'), 'R12': (21.6, -5.55, 180, 'F'), 'R13': (19.4, -6.8, 0, 'F'), 'R14': (21.6, -6.8, 180, 'F'),
    # the cells' wires and the thermistors: soldered from the top, last of all, when cells and board are in the tray
    'W1': (-26.0, -5.6, 0, 'F'), 'W3': (-26.0, 5.6, 0, 'F'), 'W2': (-3.5, -5.9, 0, 'F'),
    'TH1': (-15.8, 6.6, 0, 'F'), 'TH2': (0.5, -6.5, 0, 'F'),
    # bottom: fuse, FETs
    'F1': (-20.4, -5.5, 180, 'B'), 'Q1': Q1 + (0, 'B'), 'Q2': Q2 + (180, 'B'),
    'R15': (-17.9, -2.7, 0, 'B'), 'R17': (-17.9, -1.6, 0, 'B'), 'C15': (-15.2, -2.7, 0, 'B'), 'C14': (-15.2, -1.6, 0, 'B'),
    'R16': (-7.6, -2.9, 0, 'B'), 'R18': (-7.9, -0.65, 0, 'B'), 'C16': (-5.2, -2.9, 0, 'B'), 'C17': (-5.2, -1.8, 0, 'B'),
    'R19': (-7.6, -1.86, 0, 'B'),
    # bottom: gauge
    'U2': (GX, GY, 0, 'B'), 'R24': (-21.1, 5.9, 0, 'B'),
    'R23': (-22.1, 3.65, 90, 'B'), 'R22': (-20.0, 3.65, 90, 'B'), 'C19': (-20.0, 1.79, 90, 'B'),
    'C21': (-21.4, 0.6, 0, 'B'), 'C18': (-21.05, 2.86, 90, 'B'),
    'C23': (-11.1, 4.4, 0, 'B'), 'C20': (-11.2, 5.75, 0, 'B'),
    'C22': (-11.2, 2.7, 0, 'B'),
    # at the wire pads, so that only short copper is on the cells without a resistor or the fuse in the way
    'R20': (-23.6, -3.6, 90, 'F'), 'R21': (-3.3, -3.7, 0, 'B'),
    'H1': HOLES[0][:2] + (0, 'F'), 'H2': HOLES[1][:2] + (0, 'F'), 'H3': HOLES[2][:2] + (0, 'F'),
    'FID1': (-22.3, -6.2, 0, 'F'), 'FID2': (-22.3, 6.1, 0, 'F'), 'FID3': (25.6, -6.0, 0, 'F'),
}
# after placing, turn these parts by 180 degrees if needed so that the named pad faces n, s, e or w
FACE = L.FACE = {
    'C1': ('1', 'w'), 'C2': ('1', 'n'), 'C3': ('1', 'n'), 'C6': ('1', 'n'), 'C7': ('1', 'n'), 'C8': ('1', 'n'),
    'C9': ('1', 'n'), 'C10': ('1', 's'), 'C26': ('1', 's'), 'C24': ('1', 'n'), 'C25': ('1', 'n'), 'TH1': ('1', 'w'), 'TH2': ('1', 'w'), 'C5': ('1', 'e'), 'C4': ('1', 'n'), 'L1': ('2', 'w'),
    'R3': ('1', 's'), 'R4': ('1', 's'), 'R5': ('2', 's'), 'R6': ('1', 's'), 'JP1': ('1', 'w'),
    'C11': ('1', 'e'), 'R8': ('2', 'e'), 'R9': ('1', 'e'), 'C12': ('1', 'w'), 'R10': ('1', 'w'), 'C13': ('1', 'w'),
    'D2': ('1', 'w'), 'D1': ('1', 'w'), 'F1': ('1', 'w'), 'R24': ('2', 'w'), 'R22': ('1', 's'), 'R23': ('1', 's'),
    'C19': ('1', 's'), 'C21': ('1', 'w'), 'C18': ('1', 'n'), 'C14': ('1', 'w'), 'C15': ('1', 'e'),
    'R15': ('1', 'e'), 'R17': ('1', 'w'), 'R16': ('1', 'e'), 'R18': ('1', 'w'), 'R19': ('1', 'e'),
    'C16': ('1', 'w'), 'C17': ('1', 'e'), 'C23': ('1', 'w'), 'C20': ('1', 'w'), 'C22': ('1', 'w'),
    'R20': ('2', 'n'), 'R21': ('2', 'e'), 'R1': ('1', 'e'), 'R2': ('1', 'w'), 'R12': ('1', 'w'), 'R14': ('1', 'w'), 'D3': ('2', 'w'), 'R7': ('2', 'w'),
}
L.SHOW_REF = ('U', 'J', 'F', 'JP')
# where the reference of a part is printed: (x, y) or (x, y, angle)
REFS = L.REFS = {
    'J1': (5.9, 4.4), 'J2': (21.3, 2.5, 90), 'JP1': (-4.2, -2.9, 90), 'U1': (-7.4, -0.5), 'U2': (-15.9, 1.15),
    'U3': (13.6, -5.54), 'U4': (1.9, -2.3), 'U5': (22.6, -3.7, 90), 'F1': (-20.4, -3.0),
}
# test pads on the bottom: schematic value -> (x, y, name printed below it)
TESTPADS = {
    '+PACK': (7.0, -4.2, 'PACK'), '+SYS': (13.4, -4.2, 'SYS'), '+VOUT': (16.6, -4.2, 'VOUT'), 'REGN': (20.8, -4.2, 'REGN'),
    'GAUGE_SCL': (8.0, -0.8, 'SCL'), 'GAUGE_SDA': (12.0, -0.8, 'SDA'), 'GND': (16.6, -0.8, 'GND'),
}

# areas on In2.Cu (the rest of In2 and all of In1 are ground): one outline per net
PLANES = L.PLANES = {
    '+SYS': [(-22.3, -3.05), (-13.55, -3.05), (-13.55, -0.55), (-9.2, -0.55), (-8.4, -1.35), (-8.4, -2.95), (7.4, -2.95),
             (7.4, -5.1), (10.35, -5.1), (10.35, -0.3), (-3.6, -0.3), (-3.6, 1.95), (-16.9, 1.95), (-16.9, -0.1),
             (-22.3, -0.1)],
    '+PACK': [(-17.4, -6.7), (-15.4, -6.7), (-15.4, -7.2), (-5.4, -7.2), (-5.4, -3.25), (-17.4, -3.25)],
    'CELL_NEG': [(-27.4, 2.6), (-22.4, 1.2), (-22.0, 0.1), (-19.2, 0.1), (-19.2, 3.1), (-8.0, 3.1), (-8.0, 7.2),
                 (-27.4, 7.2)],
    'VBUS': [(-3.3, -0.1), (7.2, -0.1), (7.2, 0.95), (-3.3, 0.95)],
}
# solid copper on the outer layers: (net, layer, outline)
R = L.rect
POURS = [
    # charger
    ('/Charger and output/CHG_SW', F, [(-12.55, -1.4), (-12.55, 2.0), (-12.5, 5.6), (-13.65, 5.6), (-13.65, 1.9), (-13.45, 1.7),
                                       (-13.45, -0.55), (-14.0, -0.55), (-14.0, -1.15), (-13.45, -1.4)]),
    ('/Charger and output/PMID', F, [(-11.4, -0.5), (-10.6, -0.5), (-10.6, 2.0), (-10.0, 2.3), (-5.6, 2.3), (-5.6, 3.9), (-10.0, 3.9),
                                     (-10.0, 5.6), (-11.4, 5.6)]),
    ('+SYS', F, [(-12.6, -2.45), (-12.6, -1.6), (-13.7, -1.6), (-14.2, -1.35), (-14.2, -1.0), (-15.1, -1.0), (-15.1, -0.35),
                 (-22.2, -0.35), (-22.2, -3.1), (-14.3, -3.1), (-13.6, -2.45)]),
    ('+PACK', F, [(-12.6, -3.4), (-12.6, -2.65), (-13.75, -2.65), (-14.4, -3.3), (-19.9, -3.3), (-19.9, -4.55), (-16.0, -4.55),
                  (-15.6, -4.15), (-13.55, -4.15), (-13.55, -3.4)]),
    ('VBUS', F, [(-10.4, 0.0), (-10.4, 0.62), (-10.15, 0.8), (-8.6, 2.0), (-6.75, 2.0), (-6.75, 0.8), (-2.75, 0.85), (-2.75, 2.3),
                 (-2.05, 2.3), (-2.05, -0.05), (-8.8, -0.05), (-9.3, 0.75), (-10.1, 0.75), (-10.1, 0.0)]),
    ('VBUS', F, [(2.05, 2.3), (2.75, 2.3), (2.75, 0.9), (5.4, 0.9), (5.4, 3.3), (7.0, 3.3), (7.0, -0.05), (2.05, -0.05)]),
    # output
    ('+SYS', F, [(8.8, -4.75), (11.0, -4.85), (11.0, -3.95), (10.8, -3.3), (12.4, -3.3), (12.4, -2.0), (8.8, -2.0)]),
    ('+VOUT', F, [(12.1, -4.35), (13.4, -4.35), (14.6, -6.5), (15.75, -6.5), (15.2, -4.0), (15.2, 3.75), (16.6, 3.75), (16.6, 6.05), (13.4, 6.05),
                  (12.9, 5.55), (12.9, -3.95), (12.1, -3.95)]),
    # cells to the pack rail
    ('+CELL', B, [(-27.2, -7.1), (-21.8, -7.1), (-21.8, -3.8), (-27.2, -3.8)]),
    ('/Cells and protection/+FUSED', B, [(-19.0, -7.1), (-15.5, -7.1), (-15.5, -6.7), (-15.45, -6.05), (-15.45, -4.1), (-19.0, -3.8)]),
    ('/Cells and protection/FET_DRAIN', B, R(-14.9, -6.65, -9.0, -4.15)),
    ('+PACK', B, [(-8.4, -6.7), (-5.5, -6.7), (-5.5, -4.0), (-7.2, -4.0), (-7.2, -4.75), (-8.4, -4.75)]),
    ('CELL_NEG', B, [(-27.2, 4.1), (-23.1, 4.1), (-22.8, 5.0), (-21.95, 5.0), (-21.95, 6.8), (-27.2, 6.95)]),
]
# vias: (net, x, y); a third pair of numbers would be diameter and drill
VIAS = (
    # U1: heat and the ground end of the switching loop, straight into the plane
    [('GND', UX + dx, UY + dy, 0.5, 0.2) for dx in (-0.95, 0.0, 0.95) for dy in (-0.95, 0.0, 0.95)]
    + [('GND', -14.55, 0.35, 0.5, 0.2)]
    + [('GND', x, y, 0.5, 0.2) for x, y in ((-17.52, 0.45), (-19.97, 0.45))]
    + [('+SYS', x + dx, -0.72, 0.5, 0.2) for x in (-16.3, -18.75, -21.2) for dx in (-0.55, 0.0, 0.55)]
    + [('+PACK', x, -3.62, 0.5, 0.2) for x in (-16.0, -15.4, -14.8, -14.2)]
    + [('+PACK', x, -4.35 + dy, 0.5, 0.2) for x in (-7.0,) for dy in (-0.45, -1.05, -1.65, -2.25)]
    + [('VBUS', x, y, 0.5, 0.2) for x in (-3.05, -2.4, 2.4, 3.05, 3.7) for y in (0.42,)]
    + [('GND', x, 5.65, 0.5, 0.2) for x in (-8.75, -8.1, -6.65)]
    + [('GND', x, y, 0.5, 0.2) for x, y in ((-18.15, 5.3), (-18.15, 5.9), (-18.15, 6.5), (-18.15, 7.05), (-17.55, 5.3))]
    + [('CELL_NEG', GX + dx, GY + dy, 0.5, 0.2) for dx in (-0.6, 0.6) for dy in (-0.08, 0.52)]
    + [('CELL_NEG', -24.2, y, 0.5, 0.2) for y in (4.4, 5.0)]
    + [('+SYS', x, -3.31, 0.5, 0.2) for x in (9.1, 9.7, 10.2)]          # between C11 and C25, their holes 0.16 mm from both pads
    + [('Net-(Q1-G)', -15.84, -7.05, 0.5, 0.2), ('Net-(Q1-G)', -20.6, -3.65, 0.5, 0.2), ('CELL_NEG', -9.55, 5.85, 0.5, 0.2),
       ('GND', -5.25, -6.31, 0.5, 0.2), ('GND', -4.85, -0.63, 0.5, 0.2), ('GND', -1.3, -0.7, 0.5, 0.2), ('GND', 4.7, -0.63, 0.5, 0.2),
       ('/Charger and output/REGN', -1.75, -6.0, 0.5, 0.2), ('GND', -11.68, -6.3, 0.5, 0.2), ('GND', -20.25, -6.05, 0.5, 0.2), ('GND', -20.25, -5.45, 0.5, 0.2),
       ('Net-(U2-VC2)', -15.15, -7.04, 0.5, 0.2)]
    + [('GAUGE_SDA', -18.0, 2.2, 0.5, 0.2), ('GAUGE_SCL', -18.5, 2.66, 0.5, 0.2), ('/Cells and protection/GAUGE_TS', -18.3, 3.32, 0.5, 0.2),
       ('GAUGE_SDA', -5.15, 3.75, 0.5, 0.2), ('GAUGE_SCL', -5.15, 4.4, 0.5, 0.2), 
       ('/Cells and protection/GATE_DSG', -14.25, 1.67, 0.5, 0.2), ('/Cells and protection/GATE_DSG', -6.0, -0.55, 0.5, 0.2), ('/Cells and protection/GAUGE_PACK', -14.25, 1.02, 0.5, 0.2),
       ('/Cells and protection/GAUGE_PACK', -6.7, -0.55, 0.5, 0.2), ('Net-(U1-BTST)', -12.2, -4.85, 0.5, 0.2),
       ('/Charger and output/CHG_SW', -13.72, -0.85, 0.5, 0.2)]
    + [('GND', TX, TY + dy, 0.5, 0.2) for dy in (-0.45, 0.45)] + [('GND', 10.6, 0.75, 0.5, 0.2)]
    + [('GND', x, 2.5 + dy, 0.5, 0.2) for x in (10.25,) for dy in (-0.4, 0.4)]
    + [('GND', x, -3.75 + dy, 0.5, 0.2) for x in (18.6,) for dy in (-0.4, 0.4)]
    + [('GND', x, y, 0.5, 0.2) for x in (17.4, 18.1) for y in (1.9, 3.1)]
)
# tracks drawn here, so that the autorouter finds the power path joined: (net, width, layer, [pads or points])
TRACKS = [
    ('/Charger and output/CHG_SW', 0.25, F, ['U1.17', 'U1.18', (-12.96, 0.6), 'L1.2']),
    ('/Charger and output/PMID', 0.25, F, ['U1.21', (-11.25, 0.4), 'L1.1']),
    ('/Charger and output/PMID', 0.25, F, ['U1.22', (-10.75, 0.4), 'L1.1']),
    ('/Charger and output/PMID', 0.8, F, ['L1.1', (-9.9, 3.05), 'C2.1', 'C3.1']),
    ('+SYS', 0.25, F, ['U1.15', 'U1.16', (-13.5, -1.75), 'C6.1']),
    ('+SYS', 0.25, F, ['U1.15', (-14.6, -2.25), 'C7.1']),
    ('+SYS', 0.8, F, ['C7.1', 'C8.1', 'C9.1']),
    *[('+SYS', 0.4, F, [c + '.1', (x, -0.72)]) for c, x in (('C7', -16.3), ('C8', -18.75), ('C9', -21.2))],
    *[('+SYS', 0.4, F, [(x - 0.55, -0.72), (x + 0.55, -0.72)]) for x in (-16.3, -18.75, -21.2)],
    ('+PACK', 0.25, F, ['U1.13', 'U1.14', (-14.2, -3.62)]),
    ('+PACK', 0.5, F, [(-14.2, -3.62), (-16.0, -3.62), 'C10.1', 'C26.1']),
    ('GND', 0.2, F, ['U1.19', (-12.25, -1.2), (-11.95, -1.05)]), ('GND', 0.2, F, ['U1.20', (-11.75, -1.05)]),
    ('GND', 0.4, F, ['C6.2', (-14.55, 0.35)]),
    ('VBUS', 0.25, F, ['U1.23', (-10.25, 0.45), (-9.9, 0.8), (-8.4, 1.35), 'C1.1']),
    ('VBUS', 0.45, F, ['C1.1', (-7.2, 0.38), (-3.0, 0.42), (-2.4, 0.42)]), ('VBUS', 0.4, F, [(-2.4, 0.42), 'J1.A4']),
    ('VBUS', 0.4, F, ['J1.A9', (2.4, 0.42)]), ('VBUS', 0.6, F, [(2.4, 0.42), (3.65, 0.42), (5.9, 0.42), 'D1.1']),
    ('+SYS', 0.25, F, ['U3.3', 'U3.4']), ('+SYS', 0.25, F, ['U3.4', 'C11.1']),
    ('+SYS', 0.5, F, ['C11.1', (9.1, -3.31), (9.6, -3.05), 'C25.1', 'C24.1']), ('+SYS', 0.4, F, [(9.1, -3.31), (10.2, -3.31)]),
    ('GND', 0.5, F, ['C25.2', 'C24.2']), ('GND', 0.4, F, [(10.6, -0.65), (10.6, 0.75)]),
    ('+VOUT', 0.25, F, ['U3.5', (13.9, -4.15), 'D2.1']), ('+VOUT', 0.8, F, ['D2.1', 'C13.1']),
    ('+VOUT', 0.6, F, ['D2.1', (14.4, -3.0), (14.4, 3.8), (14.9, 4.3), 'J2.2']), ('+VOUT', 0.6, F, [(14.4, 3.8), (14.4, 5.0), (14.9, 5.5), 'J2.1']),
    ('GND', 0.5, F, ['J2.3', (17.4, 3.1)]), ('GND', 0.5, F, ['J2.4', (17.4, 1.9)]),
    # inside the VBUS area on In2, so that no via of another net can cut the link between J1's two VBUS pads
    ('VBUS', 0.6, IN2, [(-3.05, 0.42), (3.7, 0.42)]),
    ('GND', 0.5, F, ['D1.2', (10.25, 2.1)]), ('GND', 0.5, F, ['D1.2', (10.25, 2.9)]),
    ('GND', 0.5, F, ['D2.2', (18.6, -4.15)]), ('GND', 0.5, F, ['D2.2', (18.6, -3.35)]),
    ('+CELL', 1.5, B, ['W1.1', 'F1.1']),
    ('/Cells and protection/+FUSED', 0.4, B, ['F1.2', 'Q1.2']), ('/Cells and protection/+FUSED', 0.35, B, ['Q1.1', 'Q1.2', 'Q1.3']),
    ('/Cells and protection/FET_DRAIN', 0.5, B, [(-14.0, -5.57), (-10.4, -5.57)]),
    ('+PACK', 0.35, B, ['Q2.1', 'Q2.2', 'Q2.3']), ('+PACK', 0.5, B, ['Q2.2', (-7.0, -5.75), (-7.0, -4.8)]),
    ('CELL_NEG', 1.2, B, ['W3.1', 'R24.2']),
    ('GND', 0.5, B, ['R24.1', (-18.15, 5.3)]), ('GND', 0.5, B, ['R24.1', (-18.15, 6.5)]),
    ('CELL_NEG', 0.2, B, ['U2.1', (-16.5, 4.6), (-16.1, 4.1)]),
    # four-wire connection of R24: both filters start at the inner edges of its pads
    ('CELL_NEG', 0.2, B, ['R23.1', (-22.1, 5.4)]),
    ('GND', 0.2, B, ['R22.1', (-20.0, 5.4)]),
    # the two filtered lines to U2, one inside the other
    ('Net-(U2-SRN)', 0.15, B, ['U2.2', (-19.0, 4.2), (-19.33, 3.87), (-19.33, 3.3), (-19.5, 3.14), 'R22.2', 'C19.1', 'C18.1']),
    ('Net-(U2-SRP)', 0.15, B, ['U2.3', (-18.85, 3.8), (-19.02, 3.63), (-19.02, 1.75), (-19.35, 1.42), 'C19.2', (-21.6, 1.42),
                         (-22.1, 1.92), 'R23.2']),
    ('Net-(U2-SRP)', 0.15, B, [(-21.88, 1.7), 'C21.1']),
    # gauge bus: down to In2, along the gap between the SYS and CELL_NEG areas, up left of J1
    ('GAUGE_SDA', 0.15, B, ['U2.6', (-17.7, 2.6), (-18.0, 2.2)]),
    ('GAUGE_SDA', 0.15, IN2, [(-18.0, 2.2), (-17.95, 2.15), (-5.7, 2.15), (-5.15, 2.7), (-5.15, 3.75)]),
    ('GAUGE_SCL', 0.15, B, ['U2.5', (-17.9, 3.0), (-18.06, 2.84), (-18.32, 2.84), (-18.5, 2.66)]),
    ('GAUGE_SCL', 0.15, IN2, [(-18.5, 2.66), (-18.45, 2.68), (-6.17, 2.68), (-5.85, 3.0), (-5.85, 3.9), (-5.35, 4.4), (-5.15, 4.4)]),
    ('/Cells and protection/GAUGE_TS', 0.15, B, ['U2.4', (-18.22, 3.4), (-18.3, 3.32)]),
    ('/Cells and protection/GAUGE_TS', 0.15, F, [(-18.3, 3.32), (-16.8, 4.82), 'TH1.1']),
    # gate drives and pack sense: DSG and PACK pass under CHG through the SYS area, along its current
    ('/Cells and protection/GATE_DSG', 0.15, B, ['U2.7', (-13.6, 2.35), (-14.25, 1.67)]),
    ('/Cells and protection/GATE_DSG', 0.15, IN2, [(-14.25, 1.67), (-7.42, 1.67), (-6.0, 0.25), (-6.0, -0.55)]), ('/Cells and protection/GATE_DSG', 0.15, B, [(-6.0, -0.55), (-6.18, -0.07), (-7.0, -0.07), 'R18.2']),
    ('/Cells and protection/GAUGE_PACK', 0.15, B, ['U2.8', (-13.15, 3.0), (-13.0, 2.85), (-13.0, 1.4), (-13.38, 1.02), (-14.25, 1.02)]),
    ('/Cells and protection/GAUGE_PACK', 0.15, IN2, [(-14.25, 1.02), (-13.9, 1.02), (-13.6, 1.32), (-7.52, 1.32), (-6.7, 0.5),
                                                     (-6.7, -0.55)]), ('/Cells and protection/GAUGE_PACK', 0.15, B, [(-6.7, -0.55), (-6.7, -0.97), (-6.93, -1.2), (-7.8, -1.2), 'R19.2']),
    ('/Cells and protection/GATE_CHG', 0.15, B, ['U2.9', (-12.85, 3.4), (-12.7, 3.25), (-12.7, 0.1), (-12.98, -0.18), (-17.2, -0.18), (-17.52, -0.5),
                           (-17.52, -1.6), 'R17.2']),
    ('Net-(Q1-G)', 0.15, B, ['Q1.4', (-15.84, -7.05)]),
    ('Net-(Q1-G)', 0.15, IN2, [(-15.84, -7.05), (-17.9, -7.05), (-20.6, -4.35), (-20.6, -3.65)]),
    ('Net-(Q1-G)', 0.15, B, [(-20.6, -3.65), (-19.65, -2.7), 'R15.2', 'R17.1']),
    ('Net-(U2-PBI)', 0.15, B, ['U2.10', (-12.6, 3.8), (-12.05, 3.25), 'C22.1']), ('CELL_NEG', 0.2, B, ['C22.2', (-9.55, 3.2), (-9.55, 5.85), 'C20.2']),
    ('+PACK', 0.25, B, ['R19.1', 'R16.1', (-7.0, -4.8)]),
    ('Net-(Q2-G)', 0.15, B, ['R18.1', (-8.75, -1.04), (-8.75, -2.6), 'R16.2']), ('Net-(Q2-G)', 0.15, B, ['R16.2', 'Q2.4']),
    ('Net-(JP1-A)', 0.15, F, ['U1.6', (-7.2, -3.25)]), ('/Charger and output/CHG_TS', 0.15, F, ['R5.2', (-8.75, -4.75), (-8.25, -4.25), (-6.5, -4.25), (-6.05, -4.7), 'R6.1']),
    ('/Charger and output/CHG_STAT_N', 0.15, F, ['U1.2', (-8.52, -1.25), (-7.8, -1.97), (-4.4, -1.97)]),
    ('+PACK', 0.25, B, ['C15.2', (-15.4, -3.62)]), ('/Cells and protection/+FUSED', 0.25, B, ['C14.1', (-16.78, -2.7), 'R15.1']),
    ('/Cells and protection/+FUSED', 0.3, B, ['R15.1', (-17.39, -4.2)]),
    ('+CELL', 0.4, F, ['W1.1', (-25.0, -5.51), 'R20.2']), ('CELL_MID', 0.3, B, ['W2.1', (-3.5, -4.4), 'R21.2']),
    # USB data pair out of U1
    ('/Charger and output/USB_D_P', 0.15, F, ['U1.24', (-9.55, -0.25), (-8.25, -0.25), (-7.26, -1.24), (0.1, -1.24), (0.3, -1.04), 'U4.5']),
    ('/Charger and output/USB_D_N', 0.15, F, ['U1.1', (-8.4, -0.75), (-7.56, -1.59), (-1.02, -1.59), 'U4.3']),
    ('Net-(U3-ILM)', 0.15, F, ['U3.7', (12.98, -5.15), (13.1, -5.27), (13.1, -6.4), 'R10.1']),
    ('GND', 0.2, F, [(-11.68, -6.3), 'R3.2', 'R4.2']), ('GND', 0.4, F, [(-14.17, -5.95), 'C10.2', 'C26.2', (-20.25, -6.05)]), ('GND', 0.4, F, ['C26.2', (-20.25, -5.45)]),
    ('GND', 0.4, F, ['C7.2', (-17.52, 0.45), 'C8.2', (-19.97, 0.45), 'C9.2']),
    ('GND', 0.25, F, ['R6.2', (-5.25, -6.31)]), ('GND', 0.25, F, ['U4.4', (-1.3, -0.7)]),
    ('/Charger and output/REGN', 0.15, F, ['R5.1', (-8.75, -7.1), (-8.59, -7.26), (-2.2, -7.26), (-1.75, -6.81), (-1.75, -6.0)]),
    # the top cell's voltage goes round the +PACK capacitors, along the board's edge
    ('Net-(U2-VC2)', 0.15, F, ['R20.1', (-22.2, -3.1), (-20.95, -4.35), (-20.95, -6.85), (-20.65, -7.15), (-16.73, -7.15), (-16.08, -6.5),
                         (-15.5, -6.5), (-15.15, -6.85), (-15.15, -7.04)]),
    ('Net-(U2-VC2)', 0.15, B, [(-15.15, -7.04), (-14.5, -7.04)]), ('GND', 0.25, F, ['R1.2', (-4.85, -0.63)]), ('GND', 0.25, F, ['R2.2', (4.7, -0.63)]),
    # bootstrap: U1's pin 12 through a slot in the FETs' drain copper to C4 on the bottom, and back to the switch node
    ('Net-(U1-BTST)', 0.25, F, ['U1.12', (-12.2, -4.85)]),
    ('Net-(U1-BTST)', 0.25, B, [(-12.2, -4.85), (-12.2, -3.8), (-12.97, -3.03), 'C4.1']),
    ('/Charger and output/CHG_SW', 0.25, B, ['C4.2', (-13.2, -1.37), (-13.72, -0.85)]),
    ('/Charger and output/CHG_SW', 0.25, F, [(-13.72, -0.85), 'U1.18']),
]


def testpads(bd, comps):
    for ref, c in comps.items():
        if ref.startswith('TP'):
            x, y, name = TESTPADS[c['value']]
            L.place(bd.fps[ref], x, y, 0, 'B')
            bd.text(name, x, y + 1.4, pcbnew.B_SilkS)


def rule_area(bd, name, layers, pts, tracks=True, pours=True, parts=False):
    z = pcbnew.ZONE(bd.b)
    z.SetIsRuleArea(True)
    z.SetZoneName(name)
    ls = pcbnew.LSET()
    for x in layers:
        ls.AddLayer(x)
    z.SetLayerSet(ls)
    z.SetDoNotAllowTracks(tracks)
    z.SetDoNotAllowVias(tracks)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(parts)
    z.SetDoNotAllowZoneFills(pours)
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(L.MM(L.X(x)), L.MM(L.Y(y)))
    bd.b.Add(z)


def circle(cx, cy, r, n=24):
    r = r / math.cos(math.pi / n)
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def keepouts(bd):
    for i, (x, y, head, post) in enumerate(HOLES, 1):                 # no ground either: the pack's case must not be joined to its cells (D-118)
        rule_area(bd, 'screw head, H%d' % i, [F], circle(x, y, head + 0.2))
        rule_area(bd, 'tray post, H%d' % i, [B], circle(x, y, post + 0.2))
    rule_area(bd, 'corner between TH2 and H3', [F, B], R(1.5, YT, 3.4, -6.35), tracks=False)       # what is left there hangs on nothing
    for ref in ('FID1', 'FID2', 'FID3'):
        x, y = PLACE[ref][:2]
        rule_area(bd, 'keep out, ' + ref, [F], circle(x, y, 1.15))


def fixed_copper(bd):
    for net, x, y, d, drill in VIAS:
        bd.via(net, x, y, d, drill)
    for net, width, layer, pts in TRACKS:
        line = []
        for p in pts:
            if isinstance(p, str):
                assert bd.pad(p).GetNetname() == net, '%s is not on %s' % (p, net)
                p = bd.pad_at(p)
            line.append(p)
        bd.track(net, line, width, layer)


def inner_planes(bd):
    whole = R(XL, YT, XR, YB)
    bd.zone('GND', IN1, whole, 0, 'GND plane', 0.2)
    bd.zone('GND', IN2, whole, 0, 'GND fill, In2', 0.2)
    for net, pts in PLANES.items():
        bd.zone(net, IN2, pts, 1, '%s area' % net, 0.2)


def outer_pours(bd):
    # no ground fill round R22's ground pad: it takes its ground from R24's pad alone
    rule_area(bd, 'four-wire connection of R24', [B], R(-20.55, 3.6, -19.45, 4.95), tracks=False)
    whole = R(XL, YT, XR, YB)
    bd.zone('GND', F, whole, 0, 'GND fill, top', 0.2, solid=False)
    bd.zone('GND', B, whole, 0, 'GND fill, bottom', 0.2, solid=False)
    bd.zone('GND', F, R(UX - 1.35, UY - 1.35, UX + 1.35, UY + 1.35), 2, 'U1 pad', 0.2)
    for i, (net, layer, pts) in enumerate(POURS, 1):
        bd.zone(net, layer, pts, 2, '%s pour %d' % (net.split('/')[-1], i), 0.2)


def silkscreen(bd):
    S, U = pcbnew.F_SilkS, pcbnew.B_SilkS
    bd.text('${BOARD_NAME}', 14.8, 1.95, U)
    bd.text('REV ${REVISION}  ${RELEASE_DATE}', 14.8, 3.72, U)
    bd.text('CHG', 10.7, 6.6)
    for side in (S, U):                              # the wires go in from the top; a meter's tip looks for them on both sides
        bd.text('B+', -26.0, -3.3, side)
        bd.text('B-', -26.0, 3.3, side)
    bd.text('MID', -2.4, -4.0, S)
    bd.text('TH1', -12.6, 6.7, S)
    bd.text('TH2', 0.5, -5.0, S)
    bd.text('TO HEAD UNIT: 1, 2 +VOUT', 14.8, 5.1, U)
    bd.text('3, 4 GND  5 SCL  6 SDA', 14.8, 6.6, U)


def build(work):
    comps = L.read_netlist()
    libs = L.lib_table()
    L.fresh_board()
    board = pcbnew.LoadBoard(L.PCB)
    assert board.GetCopperLayerCount() == 4
    bd = L.Board(board)
    for ref, c in sorted(comps.items()):
        if not c['board'] or not c['footprint']:
            continue
        fp = L.make_footprint(bd, c, libs)
        board.Add(fp)
        bd.fps[ref] = fp
    missing = [r for r in bd.fps if r not in PLACE and not r.startswith('TP')]
    assert not missing, 'no place for %s' % ' '.join(missing)
    for ref, (x, y, rot, side) in PLACE.items():
        L.place(bd.fps[ref], x, y, rot, side)
    for ref, at in REFS.items():
        t = bd.fps[ref].Reference()
        t.SetPosition(L.V(at[0], at[1]))
        t.SetTextAngleDegrees(at[2] if len(at) > 2 else 0)
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    for fp in bd.fps.values():
        fp.Value().SetVisible(False)                 # on the assembler's drawing (F.Fab) the values would cover the names
    testpads(bd, comps)
    L.outline(bd)
    fixed_copper(bd)
    keepouts(bd)
    silkscreen(bd)
    inner_planes(bd)                                 # the autorouter sees these; the outer pours come after it
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    os.makedirs(work, exist_ok=True)
    ok = pcbnew.ExportSpecctraDSN(board, os.path.join(work, 'board.dsn'))
    outer_pours(bd)
    L.name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    for fp in board.GetFootprints():
        # kicad-fab-package wants a placement row, marked "not placed", for the bare pads that carry no part
        if re.match(r'(JP|TP|W)\d', fp.GetReference()):
            fp.SetExcludedFromPosFiles(False)
        if fp.GetReference().startswith('W'):        # KiCad names a model for its wire pads and ships none
            fp.Models().clear()
        if re.match(r'(JP|TP)\d', fp.GetReference()):        # and it wants to read each name on the drawing. These two have none on their Fab layer
            t = fp.Reference()
            t.SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)
            t.SetPosition(fp.GetPosition())
            t.SetTextSize(pcbnew.VECTOR2I_MM(0.5, 0.5))
            t.SetTextThickness(pcbnew.FromMM(0.08))
            t.SetVisible(True)
    pcbnew.SaveBoard(L.PCB, board)
    print('%d footprints placed; board saved; DSN %s' % (len(bd.fps), 'written' if ok else 'FAILED'))


def finish(work):
    new = os.path.join(work, 'board.ses')
    if os.path.exists(new):
        shutil.copyfile(new, ROUTES)
    board = pcbnew.LoadBoard(L.PCB)
    if not pcbnew.ImportSpecctraSES(board, ROUTES):
        raise SystemExit('could not read %s' % ROUTES)
    n = L.plane_vias(board, {'GND': None, **PLANES})
    L.name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(L.PCB, board)
    stubs = L.drop_stubs(board)
    board = pcbnew.LoadBoard(L.PCB)                  # fill again without them
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(L.PCB, board)
    print('routes read, %d vias to the planes added, %d stubs removed' % (n, stubs))


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('build', 'finish'):
        raise SystemExit(__doc__)
    {'build': build, 'finish': finish}[sys.argv[1]](sys.argv[2])

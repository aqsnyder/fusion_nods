#!/usr/bin/env python3
"""layout: build board B from its schematic, with KiCad's Python (pcbnew).

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew; see gen/README.md):
    python3 hw/sensor-board/gen/layout.py build  WORK     # footprints, outline, planes, pairs, supplies; WORK/route.in
    g++ -O2 -o WORK/route hw/sensor-board/gen/route.cpp && WORK/route < WORK/route.in > WORK/route.out
    python3 hw/sensor-board/gen/layout.py finish WORK     # read WORK/route.out, add plane vias, fill, save

Drawn here: the outline, every placement, the planes, the five camera pairs, the supplies and the buck's switching
copper. The router (route.cpp) draws the slow logic. Change a table here and run all three steps again; do not move
parts in the board editor, the next run would put them back. The board functions are board C's (shared.py).

Frame: millimetres, seen from the front, the side with the sensor (F.Cu). x to the right, y down as in KiCad, origin
at the board's centre, which is the optical axis. mechanical/ecad/sensor-board_interface.json has y the other way.
"""
import math
import os
import sys

import pcbnew

import imx585 as X
import shared

L = shared.layout()
F, B = L.F, L.B
IN1, IN2, IN3, IN4 = pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu
XL, XR, YT, YB = L.XL, L.XR, L.YT, L.YB = -11.7, 11.7, -11.7, 11.7
L.RADIUS = 2.1
VIA, DRILL = 0.5, 0.2
CLR = 0.15
SOLID = ('C69.2', 'C37.2', 'J1.1', 'J1.4', 'J1.10', 'J1.MP', 'U1.C1', 'U1.G2', 'U1.H2')       # no room for two thermal spokes
HOLE = 9.9
SHEET = '/Regulators/'

# nominal 6 layer, 1.2 mm, 1 oz. Confirm the fab's own stack, and the pair widths with it, at order.
L.STACKUP = [('F.Cu', 'copper', 0.035), ('dielectric 1', 'prepreg', 0.18), ('In1.Cu', 'copper', 0.035),
             ('dielectric 2', 'core', 0.2), ('In2.Cu', 'copper', 0.035), ('dielectric 3', 'prepreg', 0.23),
             ('In3.Cu', 'copper', 0.035), ('dielectric 4', 'core', 0.2), ('In4.Cu', 'copper', 0.035),
             ('dielectric 5', 'prepreg', 0.18), ('B.Cu', 'copper', 0.035)]

# ref: (x, y, rotation, side). Rotation is KiCad's (counter-clockwise on screen).
PLACE = L.PLACE = {
    'U1': (0, 0, 180, 'F'), 'J1': (0, 8.7, 90, 'B'),
    'H1': (-HOLE, -HOLE, 0, 'F'), 'H2': (HOLE, -HOLE, 0, 'F'), 'H3': (-HOLE, HOLE, 0, 'F'), 'H4': (HOLE, HOLE, 0, 'F'),
    'FID1': (-7.0, 10.4, 0, 'F'), 'FID2': (7.0, -10.4, 0, 'F'), 'FID3': (10.6, 6.9, 0, 'B'), 'FID4': (-10.6, 6.9, 0, 'B'),
    # buck: along the top edge, its power pins to the left
    'U2': (-2.38, -8.65, 180, 'B'), 'L1': (-5.02, -8.65, 0, 'B'), 'C63': (-7.15, -8.65, 90, 'B'),
    'C64': (-4.9, -10.6, 0, 'B'), 'C65': (-2.38, -10.2, 0, 'B'),
    'R14': (0.28, -9.3, 0, 'B'), 'C66': (0.28, -8.2, 0, 'B'), 'R15': (0.28, -7.1, 0, 'B'),
    # supply order
    'D1': (2.6, -10.85, 0, 'B'), 'D2': (5.3, -10.85, 0, 'B'),
    'R11': (2.2, -9.5, 0, 'B'), 'C60': (4.15, -9.5, 0, 'B'), 'R10': (6.1, -9.5, 0, 'B'),
    'R12': (2.2, -8.45, 0, 'B'), 'C61': (4.15, -8.45, 0, 'B'), 'R13': (6.1, -8.45, 0, 'B'), 'C62': (6.1, -7.4, 0, 'B'),
    # LDOs: down the left edge
    'C67': (-10.45, -7.35, 0, 'B'), 'U3': (-10.45, -6.05, 180, 'B'), 'C68': (-10.45, -4.56, 0, 'B'),
    'FB1': (-10.45, -2.53, 90, 'B'), 'C69': (-10.45, -0.48, 0, 'B'), 'U4': (-10.45, 0.83, 180, 'B'), 'C70': (-10.45, 2.32, 0, 'B'),
    # straps and pull-ups
    'R1': (-5.8, 4.5, 0, 'B'), 'R2': (-3.85, 4.5, 0, 'B'), 'R5': (0.0, 4.4, 0, 'B'), 'R6': (2.1, 4.4, 0, 'B'),
    'R7': (-6.1, 5.8, 0, 'B'), 'R3': (-2.36, 5.85, 0, 'B'), 'R4': (-0.41, 5.85, 0, 'B'),
    # against the FPGA's pull-ups while it loads
    'R16': (2.2, 1.3, 0, 'B'), 'R17': (-4.23, 5.85, 0, 'B'), 'R18': (-1.925, 4.45, 0, 'B'),
}
TESTPOINTS = {'GND': (10.6, 5.2), '3V8': (-10.6, 5.3), '1V1': (10.6, -1.6), '1V8': (10.6, -3.4), '3V3A': (-10.6, 3.7)}
# Capacitors under the sensor: ref: (via, centre). The via is the one of the pin it serves, or None: then
# plane_vias() finds one. Rows lie under the rows of lands, vias in the pockets between four lands.
CAPS = {
    'C11': ((-5.25, 2.25), (-5.73, 3)), 'C10': ((-5.25, 2.25), (-3.8, 3)),
    'C21': ((-5.25, 0.75), (-5.73, 1.5)), 'C20': ((-5.25, 0.75), (-3.8, 1.5)),
    'C19': ((-5.25, -0.75), (-4.5, 0)), 'C18': ((-5.25, -0.75), (-4.77, -1.5)),
    'C16': ((-5.25, -2.25), (-5.73, -3)), 'C12': ((-3.75, -3.75), (-3.27, -3)), 'C15': ((-3.75, -3.75), (-3.27, -4.5)),
    'C23': ((-6.75, 0.75), (-6.35, 0)), 'C22': ((-6.75, 0.75), (-7.6, 1.5)),
    'C13': ((2.25, 2.25), (2.73, 3)), 'C14': ((2.25, -2.25), (1.77, -3)), 'C17': ((3.75, -2.25), (4.23, -3)),
    'C32': ((-8.25, 2.25), (-7.77, 3)), 'C33': ((-8.25, -2.25), (-7.77, -3)), 'C30': ((-8.25, -2.25), (-7.77, -1.5)),
    'C34': ((-5.25, -6.75), (-4.77, -6)), 'C35': ((2.25, -6.75), (1.77, -6)), 'C36': ((3.75, -6.75), (4.23, -6)),
    'C37': (None, (4.23, 4.3)), 'C38': ((5.25, 0.75), (5.73, 1.5)), 'C39': ((5.25, -0.75), (5.73, 0)),
    'C40': ((5.25, -2.25), (5.73, -1.5)), 'C41': ((8.25, 0.75), (8.73, 0)), 'C31': ((8.25, 0.75), (8.73, 1.5)),
    'C51': ((-8.25, 3.75), (-7.77, 4.5)), 'C50': ((-8.25, 3.75), (-8.0, 5.8)), 'C52': ((-8.25, -3.75), (-7.77, -4.5)),
    'C53': ((0.75, 5.25), (2.1, 5.8)), 'C55': ((6.75, -3.75), (7.23, -4.5)), 'C54': ((6.75, -3.75), (7.23, -3)),
    'C1': ((-8.25, -0.75), (-8.25, 0)), 'C2': ((-3.75, 0.75), (-1.9, 1.5)), 'C3': ((-2.25, 2.25), (-1.77, 3)),
    'C4': ((-0.75, 2.25), (0.2, 3)),
}
# the pin each via of CAPS serves: land -> via
LANDS = {'D4': (-5.25, 2.25), 'D6': (-5.25, 0.75), 'D7': (-5.25, -0.75), 'D8': (-5.25, -2.25), 'E8': (-3.75, -3.75),
         'B6': (-6.75, 0.75), 'J4': (2.25, 2.25), 'J8': (2.25, -2.25), 'K8': (3.75, -2.25),
         'A4': (-8.25, 2.25), 'A8': (-8.25, -2.25), 'C11': (-5.25, -6.75), 'H11': (2.25, -6.75), 'J11': (3.75, -6.75),
         'J1': (2.25, 5.1), 'L5': (5.25, 0.75), 'L6': (5.25, -0.75), 'L7': (5.25, -2.25), 'N6': (8.25, 0.75),
         'A3': (-8.25, 3.75), 'C3': (-5.25, 3.75), 'A9': (-8.25, -3.75), 'H1': (0.75, 5.25), 'L8': (6.75, -3.75),
         'A7': (-8.25, -0.75), 'D5': (-3.75, 0.75), 'E4': (-2.25, 2.25), 'F4': (-0.75, 2.25)}
for _ref, (_via, (_x, _y)) in CAPS.items():
    PLACE[_ref] = (_x, _y, 0, 'B')
L.FACE = {r: ('1', 'e' if v and v[0] > c[0] else 'w') for r, (v, c) in CAPS.items()}
L.FACE.update({'C63': ('1', 's'), 'C64': ('1', 'e'), 'C65': ('1', 'w'), 'L1': ('1', 'e'), 'C67': ('1', 'w'), 'C68': ('1', 'e'),
               'FB1': ('1', 'n'), 'C69': ('1', 'w'), 'C70': ('1', 'e'), 'J1': ('1', 'e'),
               'R1': ('1', 'w'), 'R2': ('1', 'w'), 'R5': ('1', 'e'), 'R6': ('1', 'w'), 'R3': ('1', 'e'), 'R4': ('1', 'e'), 'R14': ('1', 'w'), 'C66': ('1', 'w'), 'R15': ('1', 'w'),
               'R16': ('1', 'w'), 'R17': ('1', 'e'), 'R18': ('1', 'e')})

# planes. In1 and In4 are ground. In2 carries 3.3 V under the pixel array and 1.8 V around it, In3 carries 1.1 V and,
# round the left edge, the 3.8 V input. Lower right, both give way to ground: the camera pairs run there on In3.
EDGE = 0.25
XA, XB, YA, YZ = XL + EDGE, XR - EDGE, YT + EDGE, YB - EDGE
P33 = [(-7.6, -4.3), (4.9, -4.3), (4.9, 0.9), (3.75, 0.9), (3.75, 2.9), (-7.6, 2.9), (-7.6, 2.7), (-9.95, 2.7), (-9.95, 0.3),
       (-7.6, 0.3)]
GND2 = [(3.9, 1.1), (XB, 1.1), (XB, YZ), (1.15, YZ), (1.15, 4.3), (3.9, 4.3)]
GND3 = [(6.0, 1.15), (XB, 1.15), (XB, YZ), (0.9, YZ), (0.9, 5.55), (3.0, 5.55), (3.0, 4.7), (6.0, 4.7)]
P38 = [(XA, -8.2), (-9.0, -8.3), (-8.3, -9.0), (-8.2, YA), (-1.8, YA), (-1.8, -9.7), (-7.2, -9.9), (-7.4, -8.2), (-8.4, -7.2),
       (-9.6, -7.0), (-9.6, 6.9), (-8.2, 7.6), (-1.9, 7.6), (-1.9, 10.4), (-7.6, 10.4), (-8.0, 8.6), (XA, 7.9)]
WHOLE = L.rect(XL, YT, XR, YB)
KEPT = ((-0.75, 5.25),)                                # a pocket for SCL on its way from the sensor to R5: no plane's via there
# where a via finds each net, for plane_vias()
POURED = ('C63.1', 'C64.1', 'C65.1', 'U2.6', 'L1.2')     # these lie in a pour that has its own vias
PLANES = {'+3.3VA': P33, '+3V8': P38, '+1V1': None, '+1V8': None, 'GND': None}


def in_plane(net, x, y):
    """Is this point, with a margin, on the plane of its net?"""
    pts = [(x + ex, y + ey) for ex, ey in ((0, 0), (0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3))]
    inside = lambda poly: any(L._inside(px, py, poly) for px, py in pts)              # noqa: E731
    if net == 'GND':
        return True
    if net in ('+3.3VA', '+3V8'):
        return all(L._inside(px, py, PLANES[net]) for px, py in pts)
    return not any(inside(p) for p in ((P33, GND2) if net == '+1V8' else (P38, GND3)))


# ---------------------------------------------------------------- hand-drawn copper
def lands(bd):
    """Every supply land, and the four reference pins and XMASTER, to its via; then the capacitors on the other side."""
    for pin, (vx, vy) in LANDS.items():
        x, y = bd.pad_at('U1.' + pin)
        ex, ey = X.pad_xy(pin)
        assert math.hypot(x + ex, y + ey) < 0.01, 'U1 is not turned the way the tables think'
        net = bd.pad('U1.' + pin).GetNetname()
        if pin in ('J1', 'H1'):                        # past J2 and H2, down between two lands
            pts = [(x, y), (vx, y - 0.75), (vx, vy)]
        else:
            pts = [(x, y), (vx, vy)]
        bd.track(net, pts, 0.3)
    for v in sorted(set(LANDS.values())):
        pin = next(p for p, q in LANDS.items() if q == v)
        bd.via(bd.pad('U1.' + pin).GetNetname(), v[0], v[1], VIA, DRILL)
    for ref, (v, _) in CAPS.items():
        if v:
            x, y = bd.pad_at(ref + '.1')
            net = bd.pad(ref + '.1').GetNetname()
            pin = next(p for p, q in LANDS.items() if q == v)
            assert bd.pad('U1.' + pin).GetNetname() == net, '%s is not on the net of %s' % (ref, pin)
            dx = x - v[0]
            bend = [] if abs(dx) < 0.3 else [(x - math.copysign(min(abs(dx), 0.45), dx), v[1])]
            bd.track(net, [v] + bend + [(x, y)], 0.3, B)


def straps(bd):
    """XMASTER from its via to R1 and R2."""
    net, v = bd.pad('R1.2').GetNetname(), LANDS['C3']
    for key in ('R1.2', 'R2.1'):
        x, y = bd.pad_at(key)
        bd.track(net, [v, (x, v[1] + abs(x - v[0])) if abs(x - v[0]) < 0.4 else (x, v[1]), (x, y)], 0.15, B)


# The five camera pairs, all on In3 between two grounds. Each has the place on the connector that makes its whole way to the
# FPGA about as long as the clock's (hw/tools/lanes.py adds it up). Clock, D0 and D2 come to it from above, D1 and D3 round
# the right side. Of each pair: the lands of P and N, their vias, the middle of the stretch where both run side by side, seen
# from the sensor P to the right of it, and each line's own way before and after it.
W3, PITCH = 0.15, 0.4
UP, LOW = 8.65, 9.3                                    # the two rows of vias between J1's rows of pads


def from_above(x, p, n):
    """The last stretch of a pair that comes from the right above the connector's vias, P at height p and N at n below it:
    P straight into the upper via, N past it into the lower one."""
    return ([(x + 0.4, p), (x, p + 0.4), (x, UP)],
            [(x + 0.8, n), (x + 0.475, n + 0.325), (x + 0.475, LOW - 0.4), (x + 0.075, LOW), (x, LOW)])


LINES = {
    'CSI_CLK': (('M3', 'N3'), ((6.75, 5.1), (8.25, 5.1)), ([], []),
                [(7.5, 5.65), (7.5, 7.375), (6.9, 7.975), (4.4, 7.975)], from_above(3.55, 7.775, 8.175)),
    'CSI_D0': (('L2', 'L1'), ((5.25, 5.25), (5.25, 6.5)), ([(4.775, 5.725), (4.775, 6.5)], [(5.25, 6.9)]),
               [(4.3, 7.095), (3.4, 7.095)], from_above(2.55, 6.895, 7.295)),
    'CSI_D2': (('K2', 'K1'), ((3.75, 5.25), (3.75, 6.42)), ([], []),
               [(2.98, 6.22), (2.4, 6.22)], from_above(1.55, 6.02, 6.42)),
    'CSI_D1': (('M4', 'N4'), ((6.75, 3.75), (8.25, 3.75)), ([(7.225, 4.225), (8.45, 4.225)], [(8.75, 3.75)]),
               [(9.0, 4.55), (9.0, 7.05), (7.2, 8.85), (6.4, 8.85)], ([(5.75, UP)], [(6.3, 9.05), (6.05, LOW), (5.75, LOW)])),
    'CSI_D3': (('M5', 'N5'), ((6.75, 2.25), (8.25, 2.25)), ([(7.225, 2.725), (9.3, 2.725)], [(9.6, 2.25)]),
               [(9.85, 3.05), (9.85, 7.41), (7.285, 9.975), (5.6, 9.975)],
               ([(5.425, 9.775), (5.025, 9.375), (5.025, 9.075), (4.6, UP), (4.55, UP)], [(5.0, 10.175), (4.55, 9.725), (4.55, LOW)])),
}


def beside(line, d):
    """The line that runs d to the right of another one, seen along it (y points down)."""
    ways = [((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)) for a, b in zip(line, line[1:])]
    out = []
    for (x, y), a, b in zip(line, ways[:1] + ways, ways + ways[-1:]):
        k = d / (1 + a[0] * b[0] + a[1] * b[1])
        out.append((x - k * (a[1] + b[1]), y + k * (a[0] + b[0])))
    return out


def pairs(bd):
    pin = {bd.pad('J1.%d' % n).GetNetname(): 'J1.%d' % n for n in range(1, 40) if X.FLEX[n].startswith('CSI')}
    for name, (lands, vias, starts, middle, ends) in LINES.items():
        for half, land, (vx, vy), start, side, end in zip('PN', lands, vias, starts, (1, -1), ends):
            net, (x, y) = name + '_' + half, bd.pad_at('U1.' + land)
            assert bd.pad('U1.' + land).GetNetname() == net
            step = abs(vx - x)                          # from the land into the pocket beside it, then straight to the via
            bd.track(net, [(x, y), (vx, y + math.copysign(min(step, abs(vy - y)), vy - y)), (vx, vy)], 0.2)
            bd.track(net, [(vx, vy)] + start + beside(middle, side * PITCH / 2) + end, W3, IN3)
            (x, y), (px, py) = end[-1], bd.pad_at(pin[net])
            for at in ((vx, vy), (x, y)):
                bd.via(net, at[0], at[1], VIA, DRILL)
            s, c = 1 if py > y else -1, min(0.25, abs(px - x))         # on the bottom to the connector's pad
            bd.track(net, [(x, y), (px + math.copysign(c, x - px), y), (px, y + s * c), (px, py)], 0.2, B)


def clock(bd):
    """The sensor's own clock from the flex to its land and on to R16: the router would take it three times round the pairs."""
    net, flex, land, r = bd.pad('J1.17').GetNetname(), bd.pad_at('J1.17'), bd.pad_at('U1.G1'), bd.pad_at('R16.1')
    low, mid, top = (0.25, 8.45), (1.05, 3.75), (0.8, 2.25)
    for at in (low, mid, top):
        bd.via(net, at[0], at[1], VIA, DRILL)
    bd.track(net, [flex, (flex[0], 9.1), low], 0.15, B)
    bd.track(net, [land, (low[0], land[1] + low[0]), low], 0.15)
    bd.track(net, [low, (low[0], 4.55), mid], 0.15, IN3)
    bd.track(net, [mid, (mid[0], 3.55), (top[0], 3.3), top], 0.15)      # over SDA, which crosses on In3
    bd.track(net, [top, (r[0] - 0.2, 1.55), r], 0.15, B)


def supplies(bd):
    at = bd.pad_at
    # 3.8 V from the flex: four contacts, four vias
    for n, x, y in ((28, -2.55, UP), (30, -3.15, UP), (29, -2.55, LOW), (31, -3.15, LOW)):
        bd.via('+3V8', x, y, VIA, DRILL)
        bd.track('+3V8', [at('J1.%d' % n), (x, y)], 0.3, B)
    for x in (-2.55, -3.15):
        bd.track('+3V8', [(x, UP), (x, LOW)], 0.4, B)
    x, y = at('J1.10')                                 # a ground contact that the pour cannot reach between the pairs
    bd.track('GND', [(x, y), (x, 6.4), at('C53.2')], 0.25, B)
    # the buck: supply above U2, switch node to the left into L1, output down the left side
    bd.zone('+3V8', B, [(-4.65, -11.1), (-2.5, -11.1), (-2.5, -9.0), (-3.38, -9.0), (-3.68, -9.8), (-4.65, -9.8)], 2, 'buck supply in', clearance=0.2)
    for x in (-3.25, -2.65):
        bd.via('+3V8', x, -11.1, VIA, DRILL)
    sw, l1 = at('U2.5'), at('L1.1')
    net = bd.pad('U2.5').GetNetname()
    bd.track(net, [sw, (-3.62, sw[1])], 0.2, B)
    bd.track(net, [(-3.62, sw[1]), l1], 0.5, B)
    bd.zone('+1V1', B, [(-7.7, -8.5), (-6.2, -8.5), (-6.1, -9.5), (-5.4, -9.5), (-5.4, -7.45), (-5.6, -6.7), (-7.7, -6.7)], 2, 'buck out', clearance=0.2)
    for x, y in ((-6.3, -8.4), (-6.3, -7.8), (-6.62, -6.8)):
        bd.via('+1V1', x, y, VIA, DRILL)
    g = at('U2.4')
    for x in (-3.75, -2.25):                           # in the pockets between the sensor's lands
        bd.via('GND', x, -6.75, VIA, DRILL)
        bd.track('GND', [g, (g[0], -7.2), (x, -6.75)], 0.4, B)
    bd.track('+1V1', [at('R14.1'), at('C66.1')], 0.2, B)
    g = at('C65.2')
    bd.track('GND', [g, (g[0] + 0.1, -11.05)], 0.3, B)
    bd.via('GND', g[0] + 0.1, -11.05, VIA, DRILL)
    # the LDOs
    for vin, u, cin, cout, out, vias in (('+3V8', 'U3', 'C67', 'C68', '+1V8', ((-9.44, -3.75),)),
                                         (SHEET + 'VIN_3V3A', 'U4', 'C69', 'C70', '+3.3VA', ((-9.44, 0.75), (-9.44, 2.25)))):
        assert bd.pad(u + '.4').GetNetname() == vin, bd.pad(u + '.4').GetNetname()
        i, c = at(u + '.4'), at(cin + '.1')
        bd.track(vin, [c, (i[0] - 0.12, c[1] + 0.35), (i[0] - 0.12, i[1])], 0.2, B)
        o, c = at(u + '.1'), at(cout + '.1')
        bd.track(out, [(o[0] + 0.12, o[1]), (vias[0][0], o[1] + 0.3), (vias[0][0], c[1]), c], 0.25, B)
        for v in vias:
            bd.via(out, v[0], v[1], VIA, DRILL)
            bd.track(out, [v, (vias[0][0], c[1])], 0.3, B)
        y = bd.pad_at(u + '.5')[1] + 0.73              # ground: between the regulator and its output capacitor
        bd.via('GND', -10.3, y, VIA, DRILL)
        bd.track('GND', [at(u + '.5'), at(u + '.2'), (-10.3, y)], 0.2, B)
    bd.via('GND', -9.42, -0.75, VIA, DRILL)
    bd.track('GND', [at('C69.2'), (-9.42, -0.75)], 0.25, B)
    # In2's 1.8 V is in two halves, above and below the 3.3 V: 6 mA cross on In3
    bd.track('+1V8', [LANDS['A9'], (-8.85, -3.15), (-8.85, 3.15), LANDS['A3']], 0.2, IN3)
    a, b = at('C70.1'), at(next(r for r, f in bd.fps.items() if f.GetValue() == '3V3A') + '.1')
    bd.track('+3.3VA', [a, (a[0], a[1] + 0.8), b], 0.3, B)
    a = at(next(r for r, f in bd.fps.items() if f.GetValue() == '3V8') + '.1')
    bd.via('+3V8', -11.1, 4.5, VIA, DRILL)
    bd.track('+3V8', [a, (-11.1, 4.5)], 0.25, B)
    a, b = at('FB1.2'), at('C69.1')
    bd.track(SHEET + 'VIN_3V3A', [a, (a[0], -1.25), b], 0.3, B)
    f, c = at('FB1.1'), at('C67.1')
    for y in (f[1] + 0.15, f[1] + 0.8):
        bd.via('+3V8', -11.15, y, VIA, DRILL)
        bd.track('+3V8', [(-11.15, y), (f[0] - 0.25, f[1])], 0.3, B)
    bd.via('+3V8', -11.15, c[1] - 0.75, VIA, DRILL)
    bd.track('+3V8', [(-11.15, c[1] - 0.75), c], 0.3, B)


# ---------------------------------------------------------------- vias to the planes
class Copper:
    """What is on the board, in the layout frame. The sensor's round lands and the
    LDOs' turned centre pads are held as discs, everything else as a box."""

    def __init__(self, board):
        mm, O = pcbnew.ToMM, L.ORIGIN
        self.tracks, self.vias, self.pads = [], [], []
        for t in board.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                p = t.GetPosition()
                self.vias.append((mm(p.x) - O[0], mm(p.y) - O[1], mm(t.GetWidth(F)) / 2, t.GetNetname()))
            else:
                a, e = t.GetStart(), t.GetEnd()
                self.tracks.append((t.GetLayer(), mm(a.x) - O[0], mm(a.y) - O[1], mm(e.x) - O[0], mm(e.y) - O[1],
                                    mm(t.GetWidth()) / 2, t.GetNetname()))
        for fp in board.GetFootprints():
            for p in fp.Pads():
                bb, c = p.GetBoundingBox(), p.GetPosition()
                box = (mm(bb.GetLeft()) - O[0], mm(bb.GetTop()) - O[1], mm(bb.GetRight()) - O[0], mm(bb.GetBottom()) - O[1])
                layers = (F, IN3, B) if p.HasHole() else tuple(k for k in (F, B) if p.IsOnLayer(k))
                if not layers:
                    continue                                       # a paste opening
                w = mm(bb.GetWidth())
                r = w / 2 if fp.GetReference() == 'U1' and w < 1 else 0.31 if fp.GetReference() in ('U3', 'U4') and p.GetNumber() == '5' else None
                self.pads.append((layers, box, p.GetNetname(), (c.x, c.y, layers), r))
        self.discs = [(PLACE[k][0], PLACE[k][1], 1.0, {'F': F, 'B': B}[PLACE[k][3]]) for k in PLACE if k.startswith('FID')]

    def gap(self, pad, x, y):
        _, box, _, _, r = pad
        if r is None:
            return L._box_dist(x, y, box)
        return max(0.0, math.hypot(x - (box[0] + box[2]) / 2, y - (box[1] + box[3]) / 2) - r)

    def free(self, x, y, r, layers, net, own=None, vias=True):
        if not (XL + 0.3 + r < x < XR - 0.3 - r and YT + 0.3 + r < y < YB - 0.3 - r):
            return False
        if any(k in layers and math.hypot(x - cx, y - cy) < cr + r for cx, cy, cr, k in self.discs):
            return False
        for k, ax, ay, bx, by, hw, n in self.tracks:
            if k in layers and n != net and L._seg_dist(x, y, ax, ay, bx, by) < r + hw + CLR + 0.01:
                return False
        for vx, vy, vr, n in self.vias:
            if (vias or n != net) and math.hypot(x - vx, y - vy) < r + vr + (CLR + 0.01 if n != net else 0.1):
                return False
        for pad in self.pads:
            if pad[3] != own and set(pad[0]) & set(layers) and self.gap(pad, x, y) < r + (CLR + 0.01 if pad[2] != net else 0.02):
                return False
        return True


def plane_vias(bd):
    """A via to its plane for every group of connected pads and tracks of a plane's net that has none yet."""
    board, mm, O = bd.b, pcbnew.ToMM, L.ORIGIN
    cu, made, stuck = Copper(board), 0, []
    cu.vias += [(x, y, VIA / 2, 'kept') for x, y in KEPT]
    names = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            names[(p.GetPosition().x, p.GetPosition().y)] = '%s.%s' % (fp.GetReference(), p.GetNumber())
    for net in PLANES:
        mine = [p for p in cu.pads if p[2] == net]
        for group in L._groups(cu, net, [(p[0], p[1]) for p in mine]):
            pads = [mine[i] for kind, i in group if kind == 'pad' and names[mine[i][3][:2]] not in POURED]
            if not pads or any(kind == 'via' for kind, _ in group) or any(len(p[0]) > 1 for p in pads):
                continue
            best = None
            for layers, box, _, key, _ in pads:            # a via of the same net close by, in a straight line
                px, py = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
                for vx, vy, _, n2 in cu.vias:
                    d = math.hypot(vx - px, vy - py)
                    n = int(d / 0.05) + 1
                    if n2 == net and d < 1.4 and (not best or d < best[0]) and all(
                            cu.free(px + (vx - px) * j / n, py + (vy - py) * j / n, 0.125, layers, net, own=key, vias=False)
                            for j in range(n + 1)):
                        best = (d, vx, vy, px, py, layers[0])
            if best:
                _, vx, vy, px, py, layer = best
                bd.track(net, [(px, py), (vx, vy)], 0.25, layer)
                cu.tracks.append((layer, px, py, vx, vy, 0.125, net))
                continue
            for layers, box, _, key, _ in pads:
                px, py = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
                hx, hy = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
                for k in range(24):
                    ux, uy = math.cos(k * math.pi / 12), math.sin(k * math.pi / 12)
                    edge = min(hx / abs(ux) if abs(ux) > 1e-6 else 99, hy / abs(uy) if abs(uy) > 1e-6 else 99)
                    for step in range(48):
                        d = edge + 0.27 + 0.05 * step
                        if best and d >= best[0]:
                            break
                        vx, vy = px + ux * d, py + uy * d
                        if not (in_plane(net, vx, vy) and cu.free(vx, vy, VIA / 2, (F, IN3, B), net, own=key)):
                            continue
                        n = int(d / 0.05)
                        if all(cu.free(px + ux * d * j / n, py + uy * d * j / n, 0.125, layers, net, own=key) for j in range(n + 1)):
                            best = (d, vx, vy, px, py, layers[0])
                            break
            if best is None:
                stuck += [names[p[3][:2]] for p in pads]
                continue
            _, vx, vy, px, py, layer = best
            bd.via(net, vx, vy, VIA, DRILL)
            bd.track(net, [(px, py), (vx, vy)], 0.25, layer)
            cu.vias.append((vx, vy, VIA / 2, net))
            cu.tracks.append((layer, px, py, vx, vy, 0.125, net))
            made += 1
    return made, stuck


def stitching(bd):
    """Ground vias in every free pocket under the sensor and around the edge: heat, and the pairs' return current."""
    cu, made = Copper(bd.b), 0
    spots = [(-9.75 + 1.5 * i, -8.25 + 1.5 * j) for j in range(12) for i in range(14)]
    spots += [(s * 11.1, -7.5 + 1.5 * j) for j in range(11) for s in (-1, 1)] + [(-7.5 + 1.5 * i, s * 11.1) for i in range(11) for s in (-1, 1)]
    spots += [(6.75, 9.8), (0.75, 9.3), (0.75, 8.3), (7.2, 8.6)]
    for x, y in spots:
        if cu.free(x, y, VIA / 2 + 0.05, (F, IN3, B), 'GND'):
            bd.via('GND', x, y, VIA, DRILL)
            cu.vias.append((x, y, VIA / 2, 'GND'))
            made += 1
    return made


def island_vias(bd):
    """A via for every piece of the two outer ground fills that reaches no ground via or plated hole."""
    cu, made = Copper(bd.b), 0
    mm, O = pcbnew.ToMM, L.ORIGIN
    ground = [(v[0], v[1]) for v in cu.vias if v[3] == 'GND'] + [(sx * (HOLE - 1.2), sy * HOLE) for sx in (-1, 1) for sy in (-1, 1)]
    for i in range(bd.b.GetAreaCount()):
        z = bd.b.GetArea(i)
        if z.GetIsRuleArea() or z.GetNetname() != 'GND' or z.GetLayer() not in (F, B):
            continue
        fill = z.GetFilledPolysList(z.GetLayer())
        for k in range(fill.OutlineCount()):
            line = fill.Outline(k)
            pts = [line.CPoint(j) for j in range(line.PointCount())]
            poly = [(mm(p.x) - O[0], mm(p.y) - O[1]) for p in pts]
            if any(L._inside(x, y, poly) for x, y in ground):
                continue
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            spots = [(min(xs) + 0.1 * a, min(ys) + 0.1 * b) for a in range(int((max(xs) - min(xs)) * 10) + 1)
                     for b in range(int((max(ys) - min(ys)) * 10) + 1)]
            for x, y in spots:
                if L._inside(x, y, poly) and cu.free(x, y, VIA / 2, (F, IN3, B), 'GND'):
                    bd.via('GND', x, y, VIA, DRILL)
                    cu.vias.append((x, y, VIA / 2, 'GND'))
                    ground.append((x, y))
                    made += 1
                    break
            else:
                print('no room for a via in the ground piece round %.1f, %.1f' % (sum(xs) / len(xs), sum(ys) / len(ys)))
    return made


# ---------------------------------------------------------------- the router's input and output
MASK = {F: 1, IN3: 2, B: 4}
LAYERS = (F, IN3, B)              # In3 is the 1.1 V plane there: the router pays three times the price on it


def quote(net):
    return net.replace(' ', '~') if net else '-'


def write_route_input(bd, work):
    cu = Copper(bd.b)
    out = ['area %g %g %g %g 0.05' % (XL, YT, XR, YB), 'layers 3 1 3 1']
    rows, by_net = [], {}
    drawn = {t[6] for t in cu.tracks}
    for p in cu.pads:
        by_net.setdefault(p[2], []).append(p)
    for net, pads in sorted(by_net.items()):
        if not net or net in PLANES or net in drawn or len(pads) < 2:
            continue
        out.append('net %s 0.15 %g %g' % (quote(net), VIA, CLR))
        for g, (layers, b, _, _, r) in enumerate(pads):
            m = 0.07 if r is None else 0.16
            rows.append('term %s %d %d %.4f %.4f %.4f %.4f' % (quote(net), g, sum(MASK.get(k, 0) for k in layers),
                                                               b[0] + m, b[1] + m, b[2] - m, b[3] - m))
    for layers, b, net, _, r in cu.pads:
        m = sum(MASK.get(k, 0) for k in layers)
        if r is None:
            rows.append('block %s %d %g %.4f %.4f %.4f %.4f' % ((quote(net), m, CLR) + b))
        else:
            c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            rows.append('seg %s %d %g %.4f %.4f %.4f %.4f %.4f' % ((quote(net), m, CLR) + c + c + (r,)))
    for layers, b, _, _, r in cu.pads:                     # no via in a pad, not even in one of its own net
        if B in layers or r is None:
            rows.append('block - 0 -1 %.4f %.4f %.4f %.4f' % (b[0] + 0.03, b[1] + 0.03, b[2] - 0.03, b[3] - 0.03))
        else:
            c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            rows.append('seg - 0 -1 %.4f %.4f %.4f %.4f %.4f' % (c + c + (r - 0.03,)))
    for k, ax, ay, bx, by, hw, net in cu.tracks:           # on an inner layer: only a via must stay away
        rows.append('seg %s %d %g %.4f %.4f %.4f %.4f %.4f' % (quote(net), MASK.get(k, 0), CLR, ax, ay, bx, by, hw))
    for vx, vy, vr, net in cu.vias:
        rows.append('seg %s 7 %g %.4f %.4f %.4f %.4f %.4f' % (quote(net), CLR, vx, vy, vx, vy, vr))
    for x, y, r, k in cu.discs:
        rows.append('seg - %d -1 %g %g %g %g %g' % (MASK[k], x, y, x, y, r))
    for sx in (-1, 1):                                     # nothing under the screw heads
        for sy in (-1, 1):
            rows.append('seg - 4 -1 %g %g %g %g 2.0' % (sx * HOLE, sy * HOLE, sx * HOLE, sy * HOLE))
    for i in range(bd.b.GetAreaCount()):                   # the buck's copper; the ground fills give way
        z = bd.b.GetArea(i)
        if z.GetLayer() != B or z.GetAssignedPriority() == 0:
            continue
        pts = [z.Outline().CVertex(j) for j in range(z.Outline().TotalVertices())]
        xy = [(pcbnew.ToMM(p.x) - L.ORIGIN[0], pcbnew.ToMM(p.y) - L.ORIGIN[1]) for p in pts]
        for (ax, ay), (bx, by) in zip(xy, xy[1:] + xy[:1]):
            rows.append('seg %s 4 0.2 %.4f %.4f %.4f %.4f 0.01' % (quote(z.GetNetname()), ax, ay, bx, by))
    for net, poly in (('+3V8', P38), ('GND', GND3)):       # no logic across the 3.8 V feed or between the pairs
        ys = sorted({y for _, y in poly})
        for y0, y1 in zip(ys, ys[1:]):
            n = max(1, round((y1 - y0) / 0.2))
            for j in range(n):
                a, b = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
                cut = sorted(xa + (xb - xa) * ((a + b) / 2 - ya) / (yb - ya) for (xa, ya), (xb, yb) in zip(poly, poly[1:] + poly[:1])
                             if (ya > (a + b) / 2) != (yb > (a + b) / 2))
                for x0, x1 in zip(cut[::2], cut[1::2]):
                    rows.append('seg - 2 -2 %.3f %.3f %.3f %.3f 0.1' % (x0, (a + b) / 2, x1, (a + b) / 2))
    e = 0.3
    for b in ((XL - 1, YT - 1, XR + 1, YT), (XL - 1, YB, XR + 1, YB + 1), (XL - 1, YT, XL, YB), (XR, YT, XR + 1, YB)):
        rows.append('block - 7 %g %g %g %g %g' % ((e,) + b))
    with open(os.path.join(work, 'route.in'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out + rows) + '\n')


# ---------------------------------------------------------------- build and finish
def fresh_board():
    L.fresh_board()                                        # board C's: four layers' names, our stackup
    text = open(L.PCB, encoding='utf-8').read()
    old = '\t\t(4 "In1.Cu" power)\n\t\t(6 "In2.Cu" power)\n'
    assert old in text
    text = text.replace(old, '\t\t(4 "In1.Cu" power)\n\t\t(6 "In2.Cu" power)\n\t\t(8 "In3.Cu" mixed)\n\t\t(10 "In4.Cu" power)\n')
    with open(L.PCB, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def name_uuids(board):
    """Board C's, run twice: the first pass moves every item off the names that the second one gives out."""
    keep = L.UUID_NS
    L.UUID_NS = shared.uuid.uuid4()
    L.name_uuids(board)
    L.UUID_NS = keep
    L.name_uuids(board)


def planes(bd):
    bd.zone('GND', IN1, WHOLE, 0, 'GND plane, In1', clearance=CLR)
    bd.zone('GND', IN4, WHOLE, 0, 'GND plane, In4', clearance=CLR)
    bd.zone('+1V8', IN2, WHOLE, 0, '+1V8 plane', clearance=CLR)
    bd.zone('+3.3VA', IN2, P33, 1, '+3.3VA plane', clearance=CLR)
    bd.zone('GND', IN2, GND2, 1, 'GND over the pairs', clearance=CLR)
    bd.zone('+1V1', IN3, WHOLE, 0, '+1V1 plane', clearance=CLR)
    bd.zone('+3V8', IN3, P38, 1, '+3V8 from the flex', clearance=CLR)
    bd.zone('GND', IN3, GND3, 1, 'GND round the pairs', clearance=0.25)
    bd.zone('GND', F, WHOLE, 0, 'GND fill, top', clearance=0.2, solid=False)
    bd.zone('GND', B, WHOLE, 0, 'GND fill, bottom', clearance=0.2, solid=False)


def build(work):
    comps, libs = L.read_netlist(), L.lib_table()
    fresh_board()
    board = pcbnew.LoadBoard(L.PCB)
    assert board.GetCopperLayerCount() == 6
    board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(sum(s[2] for s in L.STACKUP)))   # not the template's 1.6 mm
    bd = L.Board(board)
    for ref, c in sorted(comps.items()):
        if c['board'] and c['footprint']:
            fp = L.make_footprint(bd, c, libs)
            board.Add(fp)
            bd.fps[ref] = fp
            fp.Reference().SetVisible(False)               # no room: the assembly drawing (F.Fab, B.Fab) shows them
            fp.Value().SetVisible(False)                   # there the values would cover the names
    missing = [r for r in bd.fps if r not in PLACE and not r.startswith('TP')]
    assert not missing, 'no place for %s' % ' '.join(missing)
    for ref, (x, y, rot, side) in PLACE.items():
        L.place(bd.fps[ref], x, y, rot, side)
    for ref, c in comps.items():
        if ref.startswith('TP'):
            L.place(bd.fps[ref], *TESTPOINTS[c['value']], 0, 'B')
            bd.fps[ref].SetExcludedFromPosFiles(False)     # kicad-fab-package lists them as not populated
            r = bd.fps[ref].Reference()                    # the assembly drawing's name for it: the footprint has none
            r.SetLayer(pcbnew.B_Fab)
            r.SetTextSize(pcbnew.VECTOR2I_MM(0.5, 0.5))
            r.SetTextThickness(pcbnew.FromMM(0.08))
            r.SetPosition(bd.fps[ref].GetPosition())
            r.SetVisible(True)
    x, y = bd.pad_at('J1.1')
    assert abs(x - 5.7) < 0.01 and y > 9.5, 'J1 is turned wrong: pin 1 at %.2f, %.2f' % (x, y)
    for key in SOLID:
        ref, num = key.split('.')
        for p in bd.fps[ref].Pads():
            if p.GetNumber() == num:
                p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    L.outline(bd)
    lands(bd)
    straps(bd)
    pairs(bd)
    clock(bd)
    supplies(bd)
    bd.track('+1V8', [bd.pad_at('R6.1'), (1.3, 4.7), LANDS['H1']], 0.2, B)
    bd.text('BOARD B  REV ${REVISION}', 0, -11.0, pcbnew.F_SilkS)
    bd.text('BOARD B', 7.4, 5.7, pcbnew.B_SilkS)
    n, stuck = plane_vias(bd)
    os.makedirs(work, exist_ok=True)
    write_route_input(bd, work)
    planes(bd)
    name_uuids(board)
    pcbnew.SaveBoard(L.PCB, board)
    print('%d footprints, %d plane vias, route.in written%s' % (len(bd.fps), n, '; NO VIA: ' + ' '.join(stuck) if stuck else ''))


def finish(work):
    board = pcbnew.LoadBoard(L.PCB)
    bd, left, last = L.Board(board), [], []
    for ln in open(os.path.join(work, 'route.out'), encoding='utf-8'):
        k = [w.replace('~', ' ') for w in ln.split()]
        if k[0] == 'track':
            x0, y0, x1, y1 = map(float, k[4:8])
            bd.track(k[1], [(x0, y0), (x1, y1)], float(k[3]), LAYERS[int(k[2])])
        elif k[0] == 'via':
            bd.via(k[1], float(k[2]), float(k[3]), float(k[4]), DRILL)
        else:
            left.append(k[1])
    n, stuck = plane_vias(bd)
    s = stitching(bd)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    s += island_vias(bd)
    name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(L.PCB, board)
    for what, names in (('OPEN', left), ('NO VIA', stuck)):
        if names:
            last.append('; %s: %s' % (what, ' '.join(names)))
    print('routes read, %d plane vias, %d stitching vias, zones filled, board saved%s' % (n, s, ''.join(last)))


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('build', 'finish'):
        raise SystemExit(__doc__)
    {'build': build, 'finish': finish}[sys.argv[1]](sys.argv[2])

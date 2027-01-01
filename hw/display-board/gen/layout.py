#!/usr/bin/env python3
"""layout: build board D from its schematic, with KiCad's Python (pcbnew). The method and the helper functions are
board F's (hw/ui-board/gen/layout.py).

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew; see README.md):
    python3 hw/display-board/gen/layout.py build  WORK     # footprints, outline, DSI pairs, pours; WORK/route.in
    g++ -O2 -o WORK/route hw/display-board/gen/route.cpp && WORK/route < WORK/route.in > WORK/route.out
    python3 hw/display-board/gen/layout.py finish WORK     # read WORK/route.out, fill, save

Drawn here: the outline, every placement, the twenty DSI tracks, the converters' copper and the planes. The router
draws the rest, supplies at 0.2 or 0.3 mm. Change a table here and run all three steps again; do not move parts in the board
editor, the next run would put them back.

Frame: millimetres, seen from the front of the goggle, which is the component side (F.Cu). x to the wearer's left, y
down, origin on the lens axis. mechanical/ecad/display-board_interface.json has y the other way.
Layers: F parts, In1 ground, In2 ground under the DSI pairs and +5V round them (right, below, lower left), B the DSI pairs.
"""
import importlib.util
import math
import os
import re
import sys
import uuid

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design as X  # noqa: E402

_spec = importlib.util.spec_from_file_location('layout_f', os.path.join(HERE, '..', '..', 'ui-board', 'gen', 'layout.py'))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
L.BOARD_DIR = os.path.normpath(os.path.join(HERE, '..'))
L.NAME = 'display-board'
L.PCB = os.path.join(L.BOARD_DIR, L.NAME + '.kicad_pcb')
L.SCH = os.path.join(L.BOARD_DIR, L.NAME + '.kicad_sch')
L.TEMPLATE = os.path.join(HERE, 'board-template.kicad_pcb')
L.UUID_NS = uuid.UUID('3c0f3a55-1f0e-4c56-9a53-60a0a7a6d404')
F, B, IN1, IN2, MM, V, ORIGIN, rect = L.F, L.B, L.IN1, L.IN2, L.MM, L.V, L.ORIGIN, L.rect
SUP, SCR, CTL = '/Supplies/', '/Screen/', '/Cable and sequencing/'

XL, XR, YT, YB = -16.7, 16.7, -12.7, 21.4
BAY, FLOOR = 4.5, 15.1                                   # between the two legs the pod cable turns forward, out of the pod
J2Y, J1Y = -2.4, 7.65
# ref: (x, y, rotation, side). Rotation is KiCad's (counter-clockwise on screen)
PLACE = {
    'J2': (0, J2Y, 90, 'F'), 'J1': (0, J1Y, 0, 'F'),
    'H1': (-15.2, -11.1, 0, 'F'), 'H2': (15.2, -11.1, 0, 'F'), 'H3': (-15.2, 13.4, 0, 'F'), 'H4': (15.2, 13.4, 0, 'F'),
    'FID1': (8.3, -7.6, 0, 'F'), 'FID2': (-12.4, 2.6, 0, 'F'), 'FID3': (-3.05, 13.4, 0, 'F'),
    # bottom right: boost, buck, bulk
    'U3': (12.88, 9.35, 0, 'F'), 'L2': (12.4, 6.2, 0, 'F'), 'C20': (15.76, 7.3, 90, 'F'), 'C21': (15.76, 10.28, 90, 'F'),
    'R22': (10.27, 8.68, 90, 'F'), 'R23': (10.27, 10.6, 90, 'F'),
    'U2': (7.92, 13.5, 180, 'F'), 'C10': (9.95, 13.5, 90, 'F'), 'L1': (12.05, 13.85, 0, 'F'), 'C11': (12.25, 11.88, 0, 'F'),
    'R11': (6.12, 13.05, 90, 'F'), 'R10': (7.87, 15.1, 0, 'F'), 'C12': (-0.2, 13.95, 0, 'F'),
    # right leg: the switch behind the cable's contacts, its capacitors and resistors, and three parts of the store. Those are 1.8 mm high and
    # stand 0.6 mm or more from the pod's cover: from its rim right of x = 15.64 and below y = 20.4, and from its post at (6.8, 18.6). Nothing
    # higher than 0.6 mm stands below J1, where the pod cable passes
    'U10': (6.3, 17.6, 0, 'F'), 'C6': (5.9, 15.02, 0, 'F'), 'C1': (6.82, 19.57, 0, 'F'), 'R35': (8.3, 17.3, 90, 'F'), 'C65': (8.3, 19.22, 90, 'F'),
    'R33': (3.95, 13.05, 90, 'F'), 'R34': (2.91, 13.05, 90, 'F'), 'C67': (1.87, 13.05, 90, 'F'),
    'C60': (9.88, 17.4, 90, 'F'), 'C61': (12.06, 17.4, 90, 'F'), 'C62': (14.24, 17.4, 90, 'F'),
    # upper left: the rest of the store
    'C63': (-12.93, -2.5, 90, 'F'), 'C64': (-10.73, -2.5, 90, 'F'),
    # left, far from what gets warm: the sensor for warmth and damp
    'U11': (-14.95, 4.29, 0, 'F'), 'C66': (-13.1, 4.62, 90, 'F'),
    # top right: inverter
    'U7': (13.88, -6.6, 0, 'F'), 'C23': (15.9, -7.1, 90, 'F'), 'C22': (11.65, -9.2, 90, 'F'), 'C24': (11.65, -6.15, 90, 'F'),
    'C25': (12.0, -3.1, 270, 'F'), 'R24': (15.3, -4.75, 0, 'F'), 'R25': (15.3, -3.7, 0, 'F'), 'R26': (10.3, -3.5, 270, 'F'),
    # top left: 5.9 V regulator, I2C isolation
    'U4': (-13.0, -6.4, 0, 'F'), 'C14': (-15.3, -6.6, 90, 'F'), 'C13': (-11.1, -6.6, 90, 'F'), 'R20': (-15.0, -4.6, 0, 'F'),
    'R21': (-15.0, -3.6, 0, 'F'), 'Q1': (-12.4, -11.3, 0, 'F'), 'Q2': (-12.4, -9.0, 0, 'F'), 'R8': (-15.1, -8.9, 0, 'F'),
    'R9': (-10.2, -8.35, 0, 'F'),
    # at the two sides, each beside its supply: the switches that empty AVEE and AVDD
    'Q3': (14.9, 1.1, 0, 'F'), 'R27': (14.95, -0.55, 0, 'F'), 'R17': (14.95, 3.05, 0, 'F'), 'R18': (14.95, 4.15, 0, 'F'),
    'Q4': (-15.0, 1.2, 0, 'F'), 'R28': (-14.95, -0.45, 0, 'F'), 'R19': (-14.95, 2.72, 0, 'F'),
    # bottom left: sequencer and reset gate
    'U1': (-14.0, 7.3, 0, 'F'), 'U6': (-14.6, 10.4, 0, 'F'), 'U5': (-12.05, 13.6, 0, 'F'), 'C4': (-12.35, 10.6, 90, 'F'),
    'C2': (-10.85, 5.8, 0, 'F'), 'R1': (-10.85, 6.8, 0, 'F'), 'R2': (-10.85, 7.8, 0, 'F'), 'R3': (-10.85, 8.8, 0, 'F'),
    'R4': (-10.85, 9.8, 0, 'F'), 'R5': (-10.85, 10.8, 0, 'F'), 'C3': (-10.75, 11.82, 0, 'F'),
    'C5': (-8.6, 12.52, 0, 'F'), 'R6': (-8.6, 13.47, 0, 'F'), 'R7': (-8.6, 14.42, 0, 'F'), 'R16': (-6.7, 13.0, 90, 'F'),
    # left leg: the watch on the cable voltage and the timer for AVDD
    'U8': (-7.9, 18.2, 0, 'F'), 'C7': (-6.65, 15.7, 0, 'F'), 'R12': (-5.15, 16.3, 90, 'F'), 'R13': (-5.15, 18.25, 90, 'F'), 'R29': (-7.0, 20.4, 0, 'F'),
    'R14': (-9.1, 20.4, 0, 'F'), 'D1': (-8.5, 15.58, 0, 'F'), 'D2': (-10.3, 15.58, 0, 'F'),
    'U9': (-13.25, 18.2, 0, 'F'), 'C8': (-12.2, 15.65, 0, 'F'), 'R15': (-10.6, 17.3, 90, 'F'), 'C9': (-10.6, 19.25, 90, 'F'),
}
R1Y, R2Y = 1.45, 3.55                                   # two rows of small capacitors in front of the screen's connector
for _i, _r in enumerate(('C51', 'C50', 'C41', 'C55', 'C56', 'C57', 'C43', 'C45', 'C47', 'C48')):
    PLACE[_r] = (4.0 + _i, R1Y, 270, 'F')
for _i, _r in enumerate((None, 'R32', 'C54', 'R30', 'C58', 'D3', None, None, None, 'D4')):
    if _r:
        PLACE[_r] = (4.0 + _i, R2Y, 270, 'F')
for _i, _r in enumerate(('C40', 'C42', 'C46', 'C44')):
    PLACE[_r] = (-7.5 - _i, R1Y, 270, 'F')
for _i, _r in enumerate(('C52', 'C53', 'C49')):
    PLACE[_r] = (-7.5 - _i, R2Y, 270, 'F')
PLACE['D3'] = (9.17, R2Y, 270, 'F')
L.PLACE = PLACE
FACE = {'C20': ('1', 'n'), 'C21': ('1', 'n'), 'R22': ('1', 'n'), 'R23': ('1', 'n'), 'C10': ('1', 'n'), 'L1': ('1', 'w'),
        'L2': ('2', 'w'), 'C11': ('1', 'e'), 'C1': ('1', 'w'), 'R11': ('1', 's'), 'R10': ('2', 'w'), 'C12': ('1', 'e'),
        'C6': ('1', 'e'), 'C60': ('1', 'n'), 'C61': ('1', 'n'), 'C62': ('1', 'n'), 'C63': ('1', 's'), 'C64': ('1', 's'), 'R35': ('1', 'n'), 'C65': ('1', 'n'),
        'R33': ('1', 'n'), 'R34': ('1', 's'), 'C67': ('1', 's'), 'C66': ('1', 's'), 'R18': ('1', 'e'), 'R12': ('1', 'n'), 'R13': ('1', 'n'), 'R14': ('1', 'e'),
        'R15': ('1', 'n'), 'C9': ('1', 'n'), 'R16': ('1', 'n'), 'D1': ('1', 'w'), 'D2': ('1', 'e'), 'C7': ('1', 'w'), 'C8': ('1', 'w'),
        'C23': ('1', 'n'), 'C22': ('1', 's'), 'C24': ('1', 's'), 'C25': ('1', 'n'), 'R24': ('2', 'w'), 'R25': ('1', 'w'),
        'R26': ('1', 'n'), 'C14': ('1', 'n'), 'C13': ('1', 'n'), 'R20': ('2', 'e'), 'R21': ('1', 'e'), 'D3': ('2', 'n')}
FACE.update({'C%d' % n: ('1', 'n') for n in range(40, 59)})
L.FACE = FACE
TESTPOINTS = {'5V IN': (-4.95, 14.0), '5V': (9.7, 20.55), 'GND': (11.3, 20.55), '1V8': (12.9, 20.55), 'GPIO': (11.5, 3.9), 'AVEE': (13.6, -3.4),
              'AVDD': (-12.4, 0.7), 'OCP': (12.1, -11.8)}
L.TESTPOINTS = TESTPOINTS


# ---------------------------------------------------------------- outline
L.XL, L.XR, L.YT, L.YB = XL, XR, YT, YB
EDGE = []                                                # the outline's points, once drawn
_free = L.Copper.free


def free(self, x, y, r, layers, net, *a, **k):
    """Board F's clearance test, with this board's notches."""
    if not L._inside(x, y, EDGE) or min(L._seg_dist(x, y, *p, *q) for p, q in zip(EDGE, EDGE[1:] + EDGE[:1])) < r + 0.3:
        return False
    return _free(self, x, y, r, layers, net, *a, **k)


L.Copper.free = free


def edge_points():
    """The outline as a closed list of points and arcs, clockwise from the upper notch's right corner. An arc is
    (centre x, centre y, radius, start angle, sweep), angles on the screen, y down."""
    r, c = 1.6, 2.75                                     # the lower corners follow the pod's opening
    right = [(10.9, YT), (XR - r, YT), ('arc', XR - r, YT + r, r, 270, 90), (XR, YB - c), ('arc', XR - c, YB - c, c, 0, 90),
             (BAY + 1, YB), ('arc', BAY + 1, YB - 1, 1.0, 90, 90), (BAY, FLOOR + 1), ('arc', BAY - 1, FLOOR + 1, 1.0, 0, -90)]
    left = [(1 - BAY, FLOOR), ('arc', 1 - BAY, FLOOR + 1, 1.0, 270, -90), (-BAY, YB - 1), ('arc', -BAY - 1, YB - 1, 1.0, 0, 90),
            (XL + c, YB), ('arc', XL + c, YB - c, c, 90, 90), (XL, YT + r), ('arc', XL + r, YT + r, r, 180, 90),
            (-10.9, YT), (-10.9, -10.0), ('arc', -9.9, -10.0, 1.0, 180, -90), (9.9, -9.0), ('arc', 9.9, -10.0, 1.0, 90, -90)]
    return right + left


def outline(bd, draw=True):
    """Draw it. Returns it as a polygon, for the router and for the pours."""
    poly, first, at = [], None, None
    w, L_ = 0.1, pcbnew.Edge_Cuts
    for p in edge_points() + [edge_points()[0]]:
        if p[0] == 'arc':
            _, cx, cy, r, a0, sw = p
            q = [(cx + r * math.cos(math.radians(a0 + sw * k / 8)), cy + r * math.sin(math.radians(a0 + sw * k / 8))) for k in range(9)]
            if draw and math.dist(at, q[0]) > 1e-6:
                bd.line(at[0], at[1], q[0][0], q[0][1], L_, w)
            s = pcbnew.PCB_SHAPE(bd.b)
            s.SetShape(pcbnew.SHAPE_T_ARC)
            s.SetArcGeometry(V(*q[0]), V(*q[4]), V(*q[8]))
            s.SetLayer(L_)
            s.SetWidth(MM(w))
            if draw:
                bd.b.Add(s)
            poly += q
            at = q[8]
        else:
            if draw and at and math.dist(at, p) > 1e-6:
                bd.line(at[0], at[1], p[0], p[1], L_, w)
            poly.append(p)
            at = p
    EDGE[:] = poly
    return poly


# ---------------------------------------------------------------- the DSI pairs
W, GAP, VIA, HOLE = 0.15, 0.20, 0.5, 0.2                 # 100 ohm on B over In2 with 0.12 mm between them (estimate)
HALF = (W + GAP) / 2                                     # of a pair, centre to track
WIDE = 0.2375                                            # the same where a pair passes a neighbour's via
PITCH = 0.95                                             # from pair to pair
FAN = [-1.8 + PITCH * (i - 4.5) + (0.25 if i > 4 else -0.25) for i in range(10)]       # a ground via fits between the ports
ROW_A, ROW_B = 1.95, 2.60                                # the vias in front of J2, by turns
NORTH, SOUTH = J2Y - 1.275, J2Y + 1.35                   # J2's even and odd contacts, centre
CONTACT = J1Y + 2.35                                      # J1's contacts, centre
INWARD, OUTWARD, BACK = CONTACT - 1.7, CONTACT + 1.55, CONTACT + 2.0    # vias on their two sides, and of the shell behind
STEP = 0.45                                              # between neighbouring diagonals, along x


def fan(items):
    """items: (x0, y0, x1) or (x0, y0, x1, via), all moving the same way, sorted so that the one that turns first is first. Each runs straight
    down from (x0, y0), then at 45 degrees to x1. Returns the points of each; neighbours keep STEP apart,
    and more past a neighbour that starts in a via."""
    out, last, step = [], None, STEP
    for x0, y0, x1, *via in items:
        s = 1 if x1 > x0 else -1                          # going right: x - y is constant on the diagonal; left: x + y
        k = y0 - s * x0
        if last is not None:
            k = max(k, last + step)
        last, step = k, 0.68 if via and via[0] else STEP
        out.append([(x0, y0), (x0, k + s * x0), (x1, k + s * x1)])
    return out


def tidy(pts):
    """The points without the ones that repeat their neighbour."""
    return [a for a, b in zip(pts, pts[1:] + [None]) if b is None or math.dist(a, b) > 1e-4]


def slim(v):
    """No copper ring on the inner layers, so that ground passes between the vias of a row."""
    v.SetRemoveUnconnected(True)
    v.SetKeepStartEnd(True)


def dsi(bd):
    """Twenty tracks from J2 to J1. J2's two rows hold P and N by turns: the north one drops through a via between the
    rows, the south one through a via in front, and the pair runs on the bottom to vias behind J1's pads."""
    net = lambda f: next('DSI_' + n for n, k in X.FINGER.items() if f in k)                 # noqa: E731
    net_at = lambda f: bd.pad('J2.%d' % f).GetNetname()                                     # noqa: E731
    fx = lambda f: (f - 41) * 0.2                                                           # noqa: E731
    south, north, gnd = {}, {}, {}
    for i in range(10):
        p, n = 20 + 3 * i, 21 + 3 * i                     # fingers
        s, m = (n, p) if p % 2 == 0 else (p, n)           # odd contacts are in the south row
        south[i], north[i] = s, m
    # -- on top: the south row's fan, with the ground contacts between the lanes
    jobs = [(fx(south[i]), FAN[i] + (WIDE if south[i] == 21 + 3 * i else -WIDE), i) for i in range(10)]
    for f, a, b in ((25, 1, 2), (31, 3, 4), (37, 5, 6), (43, 7, 8)):
        jobs.append((fx(f), (FAN[a] + FAN[b]) / 2, 'G'))
    y0 = SOUTH + 0.455
    left = sorted(j for j in jobs if j[1] < j[0])
    right = sorted((j for j in jobs if j[1] >= j[0]), reverse=True)
    for group in (left, right):
        for (x0, x1, i), pts in zip(group, fan([(x0, y0, x1) for x0, x1, _ in group])):
            pts[0] = (x0, SOUTH)
            if i == 'G':
                bd.track('GND', pts + [(x1, 3.4)], W, F)
            else:
                y = ROW_A if i % 2 == 0 else ROW_B
                assert pts[-1][1] < y, 'the fan is too long'
                bd.track(net(south[i]), pts + [(x1, y)], W, F)
                slim(bd.via(net(south[i]), x1, y, VIA, HOLE))
    bd.track('GND', [((FAN[1] + FAN[2]) / 2, 3.4), ((FAN[7] + FAN[8]) / 2, 3.4)], 0.3, F)          # joins those four
    # -- the north row: an inner via each, the outer one of two neighbours further up
    UP, DOWN = J2Y - 0.50, J2Y + 0.65
    ends, jl, jr = {}, [], []
    for i in range(10):
        f, x1 = north[i], FAN[i] + (WIDE if north[i] == 21 + 3 * i else -WIDE)
        x0 = fx(f)
        up = i in (0, 2, 3, 6, 7, 9)
        y = UP if up else DOWN
        s = 1 if x1 > x0 else -1
        x = x0 + {0: 0, 2: 0.1, 3: -0.05, 6: 0.05, 7: -0.1}.get(i, 0.08 * s) if up else x0                   # clear of the neighbour's track and via
        if i in (4, 5):                                   # a straight track, off its contact's middle, past the via beside it
            x0 = x = x0 + (0.03 if i == 4 else -0.03)
        bd.track(net(f), tidy([(x0, NORTH), (x0, y - 0.35), (x, y)]), W, F)
        slim(bd.via(net(f), x, y, VIA, HOLE))
        ends[i] = (x, y)
        (jr if s > 0 else jl).append((x, y, x1, not up, i))
    jl.sort()
    jr.sort(reverse=True)
    B_top = {}
    for group in (jl, jr):
        for (x, y, x1, _, i), pts in zip(group, fan([g[:4] for g in group])):
            B_top[i] = [ends[i]] + pts
    # -- the pairs on the bottom. At J1 one half of each comes up inside the connector, the other half passes under the
    #    contacts and comes up outside: the shell's pads leave no contact room for both on one side
    pins = {v: k for k, v in X.CABLE.items()}
    ends = []                                             # net, its x under the shell, contact, whether it goes outward
    for f in range(20, 50):
        if f % 3 != 1:                                    # 22, 25 ... 49 are ground
            n = net(f)
            x = round(bd.pad_at('J1.%d' % pins[n[4:]])[0], 3)
            ends.append([n, x, x, abs(x) in (0.2, 1.4, 2.2, 3.4, 3.8, 5.0)])
    need = [0.36 if a[3] and b[3] else 0.475 if a[3] or b[3] else 0.65 for a, b in zip(ends, ends[1:])]
    for _ in range(4000):                                 # push apart what stands too close, as little as it takes
        for k, d in enumerate(need):
            lack = d + 0.002 - (ends[k + 1][1] - ends[k][1])
            if lack > 0:
                ends[k][1] -= lack / 2
                ends[k + 1][1] += lack / 2
    last, tails = None, {}
    for n, x1, x0, out in reversed(ends):                 # all move right, the rightmost first
        f = X.FINGER[n[4:]][0]
        s = 1 if f % 3 == 0 else -1
        c = FAN[(f - 20) // 3] + s * HALF
        k = max(6.0 - c, last + STEP) if last is not None else 6.0 - c
        last = k
        pts = [(c, k + c), (x1, k + x1)]
        assert x1 > c and pts[-1][1] < INWARD - 0.3, 'the turn before J1 is too long: %s' % n
        if out:                                           # vias at least 0.65 apart, within what the shell leaves free
            v = x0 + {-3.8: -0.125, -3.4: 0.125, -0.2: -0.125, 0.2: 0.125}.get(x0, 0)
            y = INWARD + (0.8 if x0 == -3.8 else 0.5)     # behind its neighbour, which turns the same way
            pts += [(x1, y), (v, y + abs(v - x1)), (v, OUTWARD)]
            bd.track(n, tidy([(v, OUTWARD), (v, CONTACT + 0.45 + abs(v - x0)), (x0, CONTACT + 0.45), (x0, CONTACT)]), W, F)
        else:
            pts += [(x1, INWARD)]
            bd.track(n, tidy([(x1, INWARD), (x1, INWARD + 0.05), (x0, INWARD + 0.05 + abs(x1 - x0)), (x0, CONTACT)]), W, F)
        slim(bd.via(n, pts[-1][0], pts[-1][1], VIA, HOLE))
        tails[n] = pts
    for i in range(10):
        c = FAN[i]
        sgn = {net(20 + 3 * i): -1, net(21 + 3 * i): 1}
        for f in (20 + 3 * i, 21 + 3 * i):
            n, s = net(f), sgn[net(f)]
            tail = [(c + s * WIDE, 3.1), (c + s * HALF, 3.2)] + tails[n]
            if f == south[i]:
                start = [(c + s * WIDE, ROW_A if i % 2 == 0 else ROW_B)]
            else:
                start = B_top[i]
            pts = start + tail
            bd.track(n, tidy(pts), W, B)
    # -- the other ground contacts of J2: a stub outward to a via, shared where two are neighbours
    ground = {f for k in ('VSS', 'AVSS', 'OVSS', 'MVSS', 'OTP_PWR', 'EN_EXT_VDD', 'EN_AOI', 'IF_SEL') for f in X.FINGER[k]}
    for odd, y0, y0_ in ((0, NORTH, J2Y - 2.2), (1, SOUTH, J2Y + 2.2)):
        row = sorted(f for f in ground if f % 2 == odd and not (odd and 11 <= f <= 55))
        while row:
            f = row.pop(0)
            pair = [f] + ([row.pop(0)] if row and row[0] == f + 2 else [])
            x = sum(fx(k) for k in pair) / len(pair)
            for k in pair:
                bd.track('GND', [(fx(k), y0), (fx(k), y0_ + (-0.1 if odd else 0.1)), (x, y0_)], W, F)
            bd.via('GND', x, y0_, VIA, HOLE)
    for f, x in ((19, -4.3), (49, 1.5)):               # the pairs pass below these: a via between the rows
        bd.track('GND', [(fx(f), SOUTH), (fx(f), DOWN + 0.1), (x, DOWN)], W, F)
        bd.via('GND', x, DOWN, VIA, HOLE)
    # -- beside the pairs: neighbours of one net joined across, so that the south one gets out at the top
    for f, to, w in ((11, 10, 0.2), (13, 12, W), (17, 18, W), (51, 52, W), (53, 54, W), (55, 56, 0.2)):
        y0, y1 = (J2Y - 0.6, J2Y - 0.8) if f == 17 else (J2Y + 0.5, J2Y - 0.7)       # 17: round the first lane's via
        bd.track(net_at(f), [(fx(f), SOUTH), (fx(f), y0), (fx(to), y1), (fx(to), NORTH)], w, F)
    # -- ground: between the two ports, and J1's ground contacts
    for x, inner, outer in ((-4.6, -4.8, -4.4), (-2.6, -2.4, -2.8), (2.6, 2.4, 2.8)):       # to the shell on both sides
        bd.track('GND', [(inner, CONTACT - 0.825), (x, CONTACT - 0.6), (x, CONTACT + 0.6), (outer, CONTACT + 0.84)], W, F)
    for x in (-4.4, -2.8, -0.8, 0.8, 2.8):
        bd.track('GND', [(x, CONTACT + 0.84), (x, BACK)], W, F)
        bd.via('GND', x, BACK, VIA, HOLE)
    for x, y0, x1, y1 in ((4.8, CONTACT - 0.825, 4.8, INWARD), (4.4, CONTACT + 0.84, 4.2, OUTWARD)):    # out of the way of +5 V and SDA
        bd.track('GND', [(x, y0), (x, y1 - 0.04 if x != x1 else y1), (x1, y1)][:3 if x != x1 else 2], W, F)
        bd.via('GND', x1, y1, VIA, HOLE)
    x, y = bd.pad_at('J1.6')                             # the reset leaves between the shell's pads and drops to the back
    n = bd.pad('J1.6').GetNetname()
    bd.track(n, [(x, y), (x, CONTACT - 0.55), (4.2, CONTACT - 0.95), (4.2, INWARD - 0.3), (4.45, INWARD - 0.55)], W, F)
    bd.via(n, 4.45, INWARD - 0.55, VIA, HOLE)
    for y in (3.4, 5.8):
        bd.via('GND', -1.8, y, VIA, HOLE)
    # the middle pad of the shell in front has the pairs' vias on both sides and their tracks below: it reaches ground up there
    bd.track('GND', [(0, CONTACT - 0.825), (0, 6.6), (-0.8, 5.8), (-1.8, 5.8)], 0.2, F)


# ---------------------------------------------------------------- converters
def pour(bd, net, pts, name, layer=F):
    bd.zone(net, layer, pts, 2, name, clearance=0.15)


def converters(bd):
    at = bd.pad_at
    n = lambda k: bd.pad(k).GetNetname()                                                    # noqa: E731
    vias = lambda net, *pts: [bd.via(net, x, y, 0.5, 0.2) for x, y in pts]                  # noqa: E731
    # 5 V from the cable: J1's three contacts, past C6 into the top of U10's long pad
    pour(bd, '+5V_IN', [(4.1, 9.9), (5.1, 9.9), (5.1, 10.3), (5.6, 10.6), (5.6, 14.1), (6.2, 14.7), (6.63, 14.7), (6.63, 15.33), (6.2, 15.5), (6.2, 16.6),
                        (5.9, 16.6), (5.9, 16.25), (5.81, 16.1), (5.81, 15.4), (5.86, 15.3), (5.86, 14.62), (5.72, 14.54), (5.2, 14.54), (4.65, 14.0), (4.65, 11.35),
                        (4.79, 11.2), (4.79, 10.5), (4.5, 10.3), (4.1, 10.3)], '5 V from the cable')
    bd.track('+5V_IN', [at('J1.5'), at('J1.3')], 0.3)
    bd.track('+5V_IN', [(4.8, 12.54), at('R33.1')], 0.3)
    bd.track('GND', [at('C6.2'), (5.4, 15.8)], 0.3)
    vias('GND', (5.4, 15.8))
    bd.track(n('U10.1'), [at('C67.1'), (at('C67.1')[0], 13.56), (3.95, 13.56), (3.95, 14.1), (4.85, 15.0), (4.85, 16.75), (5.0, 16.9), (5.3, 16.9)], 0.15)
    bd.track('GND', [at('C67.2'), at('R34.2'), (2.8, BACK)], 0.25)                            # no hole of its own: that would cut the narrow way of +5V on L3
    # out of the top of the other long pad over R35 into the store, and by its holes to the plane, which feeds all the rest
    pour(bd, '+5V', [(6.38, 16.6), (6.38, 15.7), (6.5, 15.58), (8.88, 15.58), (9.12, 15.28), (15.0, 15.28), (15.0, 17.33), (9.1, 17.33), (9.1, 16.35), (8.9, 16.25),
                     (6.72, 16.25), (6.72, 16.6)], 'store')
    bd.track('+5V', [(6.55, 18.6), at('C1.1')], 0.3)
    for ref in ('C60', 'C61', 'C62'):
        x, y = at(ref + '.2')
        pour(bd, 'GND', [(x - 0.9, 17.48), (x + 0.9, 17.48), (x + 0.9, y + 0.35), (x + 0.5, y + 0.75), (x - 0.5, y + 0.75), (x - 0.9, y + 0.35)], 'ground of ' + ref)
        vias('+5V', *[(x + d, 17.03) for d in (-0.62, 0, 0.62)])
        vias('GND', *[(x + d, 17.76) for d in (-0.62, 0, 0.62)])
    # the buck's divider, past the corner of that and below U2's open pin
    bd.track(n('U2.5'), [at('U2.5'), (6.12, 13.5), (6.12, 13.77), (6.85, 14.5), (7.3, 14.95)], 0.15)
    # what measures: the limit's resistor, the ramp's capacitor, and their ground at U10's own
    bd.track(n('U10.9'), [at('U10.9'), (7.75, at('U10.9')[1]), at('R35.1')], 0.15)
    bd.track('GND', [at('U10.8'), at('R35.2'), (9.26, 17.76)], 0.25)
    bd.track('GND', [(5.58, 18.6), (5.2, 19.2)], 0.25)                                       # pin 4, not in use
    vias('GND', (5.2, 19.2))
    bd.track(n('U10.7'), [(7.03, 18.67), at('C65.1')], 0.15)
    # the other two parts of the store hang on the plane
    for ref in ('C63', 'C64'):
        x, y = at(ref + '.1')
        pour(bd, '+5V', rect(x - 0.72, y - 1.25, x + 0.72, y + 0.75), 'plus of ' + ref)
        vias('+5V', (x - 0.35, y - 0.98), (x + 0.35, y - 0.98))
        x, y = at(ref + '.2')
        pour(bd, 'GND', rect(x - 0.72, y - 0.75, x + 0.72, y + 1.25), 'ground of ' + ref)
        vias('GND', (x - 0.35, y + 0.98), (x + 0.35, y + 0.98))
    pour(bd, '+5V', [(7.6, 11.55), (10.5, 11.55), (10.5, 13.17), (8.3, 13.17), (8.3, 12.36), (7.6, 12.36)], 'buck supply')
    vias('+5V', (8.0, 11.9), (8.7, 11.9), (9.4, 11.9))
    # boost: L2 above U3, its switch end over pin 1 and its supply end over pin 6
    pour(bd, n('U3.1'), rect(10.95, 5.15, 12.0, 8.65), 'boost switch node')
    pour(bd, '+5V', [(12.85, 5.15), (14.1, 5.15), (16.2, 5.9), (16.2, 7.0), (14.65, 7.0), (14.65, 8.65), (13.4, 8.65), (12.85, 7.9)], 'boost supply')
    vias('+5V', (14.75, 5.85), (14.75, 6.5))
    pour(bd, 'VPOS', [(13.4, 9.05), (16.2, 9.05), (16.2, 9.95), (15.2, 9.95), (14.9, 9.65), (13.4, 9.65)], 'boost output')
    # buck: U2 with C10 across pins 3 and 1, L1 beyond
    bd.track(n('U2.2'), [at('U2.2'), (10.6, 13.5), at('L1.1')], 0.3)
    pour(bd, 'GND', [(8.3, 13.83), (10.42, 13.83), (10.42, 14.2), (10.9, 14.2), (10.9, 14.7), (10.42, 14.8), (8.9, 14.8), (8.6, 14.62), (8.3, 14.4)],
         'buck ground')
    vias('GND', (10.65, 14.45), (9.22, 14.56), (9.22, 14.06))                               # beside the pads of U2 and C10, not in them
    pour(bd, '+1V8', [(12.5, 14.7), (12.5, 11.4), (13.5, 11.4), (13.5, 12.6), (13.3, 13.0), (13.3, 13.7), (13.1, 14.7)], 'buck output')    # 1.88 mm from H4's middle
    # inverter: U7 with its three capacitors in a column, each beside its pin
    x3 = at('U7.3')[0]
    x4 = x3 + 0.2
    pour(bd, '+5V', [(11.2, -8.85), (x4, -8.85), (x4, -7.2), (12.6, -7.2), (12.2, -7.95), (11.2, -7.95)], 'inverter supply')
    vias('+5V', (12.9, -9.2), (13.5, -8.6))
    bd.track('+5V', [(13.5, -8.6), (12.9, -8.6)], 0.4)
    bd.track('+5V', [(12.9, -9.2), (12.9, -8.6)], 0.4)
    pour(bd, n('U7.3'), [(11.2, -5.8), (12.1, -5.9), (12.4, -6.5), (x4, -6.5), (x4, -6.2), (12.6, -6.2), (12.3, -4.95), (11.2, -4.95)],
         'charge pump output')
    pour(bd, 'AVEE', [(12.72, -6.0), (x4, -6.0), (x4, -5.0), (12.5, -3.45), (11.55, -3.45), (11.55, -4.3), (12.3, -4.4), (12.72, -5.2)], 'AVEE')
    bd.track('GND', [at('C24.2'), (12.4, at('U7.2')[1]), (13.88, at('U7.2')[1])], 0.25)
    y7, y8 = at('U7.7')[1], at('U7.8')[1]
    bd.track(n('U7.8'), [at('U7.8'), (x3 + 2.2, y8), (x3 + 2.45, y8 - 0.2), at('C23.1')], 0.3)
    bd.track(n('U7.7'), [at('U7.7'), (x3 + 2.4, y7), at('C23.2')], 0.3)
    vias('GND', (13.9, -7.0), (13.9, -6.2))
    bd.track('GND', [at('R25.2'), (16.35, -4.25), (16.35, -5.3), (16.15, -5.5)], 0.15)      # round R24, along the edge
    vias('GND', (16.15, -5.5))
    vias('GND', (11.3, 20.55))                                                               # each in its test point
    vias('+5V', (9.7, 20.55))
    bd.track('GND', [at('Q4.1'), (-15.6, 0.3)], 0.25)                                         # lines go round it on every side
    vias('GND', (-15.6, 0.3))
    # +5V where the parts stand too close for a via each
    bd.track('+5V', [at('R2.1'), at('R3.1'), at('R4.1')], 0.25)
    bd.track('+5V', [at('R14.1'), at('R29.1')], 0.25)
    for key, x, y in (('R3.1', -12.1, 9.15), ('C2.1', -11.95, 5.05), ('Q3.4', 15.95, 2.3), ('Q4.4', -13.75, 2.2)):
        bd.track('+5V', [(x, y), at(key)], 0.25)
        vias('+5V', (x, y))
    bd.track('GND', [at('U4.5'), at('U4.7')], 0.3)
    # the strap R30 stands between two capacitors, with no room for a via beside its pads: its 1.8 V leaves above them
    x, y = at('R30.1')
    bd.track('+1V8', [(x, y), (x, 2.5), (9.4, 2.5), (9.5, 2.6)], 0.2)
    vias('+1V8', (9.5, 2.6))
    bd.track('GND', [at('C43.2'), (10.2, 2.57)], 0.25)
    vias('GND', (10.2, 2.57))


# right of the DSI pairs, stepping back beside J1, where the last lane runs furthest right, with the right leg; then a narrow way below J1 to
# the left leg and the sequencer's corner, which draw a few milliamperes, and on to the store's two parts in the upper left
PLANE_5V = [(3.8, -9.5), (17, -9.5), (17, 22), (4.15, 22), (4.15, 13.15), (-7.7, 13.15), (-7.7, 15.2), (-4, 15.2), (-4, 22), (-17, 22), (-17, 0.9),
            (-14.2, 0.9), (-14.2, -2.6), (-9.6, -2.6), (-9.6, 4.3), (-7.7, 4.3), (-7.7, 12.55), (4.15, 12.55), (4.15, 3.0), (3.8, 3.0)]


def planes(bd, poly):
    bd.zone('GND', IN1, poly, 0, 'GND plane', min_w=0.15, clearance=0.2)
    bd.zone('GND', IN2, poly, 0, 'GND plane under the pairs', min_w=0.12, clearance=0.2)     # 0.14 mm of it pass between two holes of the pairs
    bd.zone('+5V', IN2, PLANE_5V, 2, '+5V plane', clearance=0.2)
    bd.zone('GND', F, poly, 0, 'GND fill, top', solid=False, clearance=0.2)
    bd.zone('GND', B, poly, 0, 'GND fill, bottom', solid=False, clearance=0.2)


def silkscreen(bd):
    T = pcbnew.F_SilkS
    bd.text('BOARD D  REV ${REVISION}', -2.0, -5.7, T)
    bd.text('SCREEN', 7.0, -5.7, T)
    bd.text('BOARD A', -1.0, 4.4, T)


def place_all(bd, comps):
    for ref, (x, y, rot, side) in PLACE.items():
        L.place(bd.fps[ref], x, y, rot, side)
    L.testpoints(bd, comps)


def keepouts(bd):
    round_ = lambda x, y: [(x + 0.95 * math.cos(math.pi / 8 + k * math.pi / 4), y + 0.95 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]   # noqa: E731
    x, y = PLACE['U11'][:2]                                # its maker wants no copper between its two rows of pads
    for ref, points in [(r, round_(*PLACE[r][:2])) for r in ('FID1', 'FID2', 'FID3')] + [('U11', rect(x - 0.42, y - 0.75, x + 0.42, y + 0.75))]:
        z = pcbnew.ZONE(bd.b)
        z.SetIsRuleArea(True)
        z.SetZoneName('keep clear, ' + ref)
        z.SetLayer(F)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        o = z.Outline()
        o.NewOutline()
        for px, py in points:
            o.Append(MM(L.X(px)), MM(L.Y(py)))
        bd.b.Add(z)


# ---------------------------------------------------------------- build
LIB3D = '${KIPRJMOD}/../lib/3d_models/'
MODELS = {'J2': LIB3D + 'JAE_FF0881SA1_standin.step', 'Q1': LIB3D + 'SOT-523_standin.step', 'Q2': LIB3D + 'SOT-523_standin.step',
          'U11': LIB3D + 'Sensirion_SHT4x_standin.step',
          'U7': '${KICAD10_3DMODEL_DIR}/Package_SON.3dshapes/WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step'}
SUPPLY = ('VPOS', '+5V')                                 # routed 0.3 mm wide
RAILS = ('+1V8', 'AVDD', 'AVEE', '+5V_IN')               # 0.2 A at most: 0.2 mm, to get out between J2's contacts. +5V_IN: the watch's wire
PLANES = {'GND': None, '+5V': PLANE_5V}
MASK = {F: 1, IN2: 2, B: 4}
LAYERS = (F, IN2, B)


def build(work):
    comps = L.read_netlist()
    libs = L.lib_table()
    L.fresh_board()
    board = pcbnew.LoadBoard(L.PCB)
    bd = L.Board(board)
    for ref, c in sorted(comps.items()):
        if not c['board'] or not c['footprint']:
            continue
        fp = L.make_footprint(bd, c, libs)
        board.Add(fp)
        bd.fps[ref] = fp
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)                     # on the assembler's drawing (F.Fab) the values would cover the names
        if ref.startswith('TP'):                         # this footprint has no reference on F.Fab, so move its own there
            fp.SetExcludedFromPosFiles(False)            # as its symbol says; kicad-fab-package lists it as not placed
            t = fp.Reference()
            t.SetLayer(pcbnew.F_Fab)
            t.SetPosition(fp.GetPosition())
            t.SetTextSize(pcbnew.VECTOR2I_MM(0.5, 0.5))
            t.SetTextThickness(pcbnew.FromMM(0.08))
            t.SetVisible(True)
    missing = [r for r in bd.fps if r not in PLACE and not r.startswith('TP')]
    assert not missing, 'no place for %s' % ' '.join(missing)
    place_all(bd, comps)
    for ref in ('H1', 'H2', 'H3', 'H4'):
        for p in bd.fps[ref].Pads():
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for p in bd.fps['J1'].Pads():
        if p.GetNumber() == 'MP':                           # the shell stands on its pads alone: all the copper it can get
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    j2 = bd.fps['J2']                                       # its long silkscreen line runs over the contacts' mask
    for g in [g for g in j2.GraphicalItems() if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == 'PCB_SHAPE'
              and abs(pcbnew.ToMM(g.GetCenter().y) - ORIGIN[1] - J2Y + 1.5) < 0.5]:
        j2.Remove(g)
    for key in ('U4.3', 'C40.2', 'C51.2', 'D4.1', 'R11.2', 'U11.4', 'U2.1', 'U5.2', 'J1.3', 'J1.4', 'J1.5'):          # too hemmed in for two thermal spokes
        bd.pad(key).SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for p in bd.fps['U10'].Pads():                          # an L of two pads in the corner
        if p.GetNumber() == '4':
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for ref, model in MODELS.items():                      # stand-ins for the models KiCad lacks
        m = bd.fps[ref].Models()
        m[0].m_Filename = model
    poly = outline(bd)
    keepouts(bd)
    dsi(bd)
    converters(bd)
    silkscreen(bd)
    os.makedirs(work, exist_ok=True)
    n = L.plane_vias(board, PLANES)
    lone = unplaned(board)
    assert not lone, 'no way to the 5 V plane: %s' % ' '.join(lone)                     # the router takes them all as joined
    write_route_input(bd, work, poly)
    planes(bd, poly)
    L.name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(L.PCB, board)
    print('%d footprints placed, %d vias to the planes added, board saved, route.in written' % (len(bd.fps), n))


def unplaned(board):
    """The pads of +5V that no via joins to its plane."""
    cu, pads, names = L.Copper(board), [], []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == '+5V':
                b = p.GetBoundingBox()
                x, y = pcbnew.ToMM(b.GetCenter().x) - ORIGIN[0], pcbnew.ToMM(b.GetCenter().y) - ORIGIN[1]
                w, h = pcbnew.ToMM(b.GetWidth()) / 2, pcbnew.ToMM(b.GetHeight()) / 2
                pads.append(((F,), (x - w, y - h, x + w, y + h)))
                names.append('%s.%s' % (fp.GetReference(), p.GetNumber()))
    pours = [q for n, layer, q in pours_of(board) if n == '+5V' and layer == F]
    out = []
    for group in L._groups(cu, '+5V', pads):
        if any(kind == 'via' for kind, _ in group):
            continue
        for kind, i in group:
            if kind == 'pad':
                b = pads[i][1]
                if not any(L._inside((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, q) for q in pours):
                    out.append(names[i])
    return out


def strips(poly, inside, step=0.1, margin=1.0):
    """A polygon (or what lies around it) as thin boxes, for the router."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    y, out = min(ys) - (0 if inside else margin), []
    while y < max(ys) + (0 if inside else margin) - 1e-9:
        m = y + step / 2
        cuts = sorted(ax + (m - ay) * (bx - ax) / (by - ay) for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]) if (ay > m) != (by > m))
        if not inside:
            cuts = [min(xs) - margin] + cuts + [max(xs) + margin]
        out += [(a, y, b, y + step) for a, b in zip(cuts[::2], cuts[1::2]) if b > a]
        y += step
    return out


def pours_of(board):
    mm, out = pcbnew.ToMM, []
    for i in range(board.GetAreaCount()):
        z = board.GetArea(i)
        if not z.GetIsRuleArea() and z.GetAssignedPriority() > 0 and z.GetLayer() in (F, B):
            o = z.Outline().Outline(0)
            out.append((z.GetNetname(), z.GetLayer(), [(mm(o.CPoint(k).x) - ORIGIN[0], mm(o.CPoint(k).y) - ORIGIN[1]) for k in range(o.PointCount())]))
    return out


def write_route_input(bd, work, poly):
    """What route.cpp needs: every net that is not finished, as groups of pads already joined, and all fixed copper."""
    board, cu = bd.b, L.Copper(bd.b)
    pours = pours_of(board)
    out = ['area %g %g %g %g 0.05' % (XL, YT, XR, YB), 'layers 3 1 4 1.3']
    rows, by_net = [], {}
    for layers, box, net, _ in cu.pads:
        by_net.setdefault(net, []).append((layers, box))
    mask = lambda ls: sum(MASK.get(x, 0) for x in ls)                                       # noqa: E731
    for net, pads in sorted(by_net.items()):
        if not net or net == 'GND' or net.startswith('DSI_') or len(pads) < 2:
            continue
        group, drawn = {}, []
        for g, items in enumerate(L._groups(cu, net, pads)):
            for kind, i in items:
                if kind == 'pad':
                    group[i] = g
            for kind, i in items:                          # a via drawn here is a place to go on from
                if kind == 'via' and any(k == 'pad' for k, _ in items):
                    x, y = [v for v in cu.vias if v[3] == net][i][:2]
                    drawn.append((min(j for k, j in items if k == 'pad'), x, y))
        mid = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for _, b in pads]
        sets = [[i for i, p in enumerate(mid) if L._inside(p[0], p[1], q)] for n, _, q in pours if n == net]
        if PLANES.get(net):
            sets.append([i for i, p in enumerate(mid) if L._inside(p[0], p[1], PLANES[net])])
        for s in sets:
            old = {group[i] for i in s}
            group = {i: min(old) if g in old else g for i, g in group.items()}
        names = sorted(set(group.values()))
        if len(names) < 2:
            continue
        out.append('net %s %g 0.5 0.15' % (net.replace(' ', '~'), 0.3 if net in SUPPLY else 0.2 if net in RAILS else 0.15))
        for i, (layers, b) in enumerate(pads):
            m = 0.07                                       # end well inside the pad's rounded corners
            rows.append('term %s %d %d %.4f %.4f %.4f %.4f' % (net.replace(' ', '~'), names.index(group[i]), mask(layers), b[0] + m, b[1] + m, b[2] - m, b[3] - m))
        for i, x, y in drawn:
            rows.append('term %s %d 7 %.4f %.4f %.4f %.4f' % (net.replace(' ', '~'), names.index(group[i]), x - 0.05, y - 0.05, x + 0.05, y + 0.05))
    name = lambda n: n.replace(' ', '~') or '-'                                             # noqa: E731
    for layers, box, net, _ in cu.pads:
        rows.append('block %s %d 0.15 %.4f %.4f %.4f %.4f' % ((name(net), 7 if len(layers) > 2 else mask(layers)) + box))
    rows += L.no_via_in_pads(board)
    for Ly, ax, ay, bx, by, hw, net in cu.tracks:
        rows.append('seg %s %d 0.15 %.4f %.4f %.4f %.4f %.4f' % (name(net), MASK[Ly], ax, ay, bx, by, hw))
    for vx, vy, vr, net in cu.vias:
        rows.append('seg %s 7 0.15 %.4f %.4f %.4f %.4f %.4f' % (name(net), vx, vy, vx, vy, vr))
    for box in cu.keepouts:
        rows.append('block - 1 -1 %.4f %.4f %.4f %.4f' % box)
    for net, Ly, q in pours:
        rows += ['block %s %d 0.15 %.4f %.4f %.4f %.4f' % ((name(net), MASK[Ly]) + b) for b in strips(q, True)]
    rows += ['block - 7 0.3 %.4f %.4f %.4f %.4f' % b for b in strips(poly, False)]
    for x1, y0, y1 in ((3.7, -3.8, 3.0), (4.0, 3.0, 12.2)):                                 # nothing cuts the ground under the pairs
        rows.append('block - 2 0 -7.2 %g %g %g' % (y0, x1, y1))
    rows.append('block - 2 0 -11 12.5 4.3 13.2')                                            # nor the way of +5V to the left leg and into it,
    rows.append('block - 2 0 4.15 12.5 6.6 16.8')                                           # nor what joins that to the right one
    rows.append('block - 2 0 -14.2 -2.6 -12.9 5')                                           # nor the way up to the store's two parts there
    for ref in ('H1', 'H2', 'H3', 'H4'):                                                    # screw heads and posts
        x, y = PLACE[ref][:2]
        rows.append('seg GND 5 -1 %g %g %g %g 1.85' % (x, y, x, y))                         # as far as a screw off centre takes them
    with open(os.path.join(work, 'route.in'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out + rows) + '\n')


def island_vias(board, bd):
    """A ground via in every piece of the outer pours that carries a pad and has none. Returns how many, and the
    pieces where none fits."""
    mm, made, left = pcbnew.ToMM, 0, []
    at = lambda p: (mm(p.x) - ORIGIN[0], mm(p.y) - ORIGIN[1])                               # noqa: E731
    for i in range(board.GetAreaCount()):
        z = board.GetArea(i)
        if z.GetIsRuleArea() or z.GetNetname() != 'GND' or z.GetLayer() not in (F, B):
            continue
        fill = z.GetFilledPolysList(z.GetLayer())
        for k in range(fill.OutlineCount()):
            o = fill.Outline(k)
            inside = lambda x, y: o.PointInside(V(x, y))                                    # noqa: E731
            pts = [at(o.CPoint(j)) for j in range(o.PointCount())]
            x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
            cu = L.Copper(board)
            if any(n == 'GND' and inside(x, y) for x, y, _, n in cu.vias):
                continue
            spots = [(x0 + 0.05 * a, y0 + 0.05 * b) for a in range(int((x1 - x0) / 0.05) + 1) for b in range(int((y1 - y0) / 0.05) + 1)]
            spot = next((q for q in spots if inside(*q) and cu.free(q[0], q[1], 0.25, (F, IN2, B), 'GND')), None)
            if spot:
                bd.via('GND', spot[0], spot[1], VIA, HOLE, locked=False)
                made += 1
            else:
                left.append('%.1f %.1f to %.1f %.1f' % (x0, y0, x1, y1))
    return made, left


def idle_vias(board):
    """Takes out the vias drawn by hand for a line that the router then led on the layer it was on."""
    for v in [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() not in PLANES]:
        on = set()
        for layer in LAYERS:
            ring = v.GetEffectiveShape(layer)
            meets = [t for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and t.GetLayer() == layer]
            meets += [p for p in board.GetPads() if p.IsOnLayer(layer)]
            if any(t.GetNetCode() == v.GetNetCode() and t.GetEffectiveShape(layer).Collide(ring, 0) for t in meets):
                on.add(layer)
        on |= {z.GetLayer() for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetCode() == v.GetNetCode()}
        if len(on) < 2:
            board.Delete(v)


def finish(work):
    board = pcbnew.LoadBoard(L.PCB)
    bd = L.Board(board)
    outline(bd, draw=False)
    left = []
    for k in L.one_hole([[w.replace('~', ' ') for w in ln.split()] for ln in open(os.path.join(work, 'route.out'), encoding='utf-8')]):
        if k[0] == 'track':
            x0, y0, x1, y1 = map(float, k[4:8])
            bd.track(k[1], [(x0, y0), (x1, y1)], float(k[3]), LAYERS[int(k[2])], locked=False)
        elif k[0] == 'via':
            bd.via(k[1], float(k[2]), float(k[3]), float(k[4]), 0.2, locked=False)
        else:
            left.append(k[1])
    idle_vias(board)
    L.into_test_points(board, bd)
    n = L.plane_vias(board, PLANES)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    more, bare = island_vias(board, bd)
    print('%d vias to pieces of the ground pours; none fits in: %s' % (more, '; '.join(bare) or '-'))
    for t in board.GetTracks():                              # out of the way of the names given next
        t.SetUuid(pcbnew.KIID())
    L.name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(L.PCB, board)
    print('routes read, %d vias to the planes added, zones filled, board saved: %d tracks and vias%s'
          % (n, len(list(board.GetTracks())), '; OPEN: ' + ' '.join(left) if left else ''))


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('build', 'finish'):
        raise SystemExit(__doc__)
    {'build': build, 'finish': finish}[sys.argv[1]](sys.argv[2])

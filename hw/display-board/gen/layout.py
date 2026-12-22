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
Layers: F parts, In1 ground, In2 ground under the DSI pairs and +5V to the right of them, B the DSI pairs.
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
# nominal 4 layer, 0.8 mm, 1 oz. Confirm the fab's own stack at order.
L.STACKUP = [('F.Cu', 'copper', 0.035), ('dielectric 1', 'prepreg', 0.12), ('In1.Cu', 'copper', 0.035),
             ('dielectric 2', 'core', 0.42), ('In2.Cu', 'copper', 0.035), ('dielectric 3', 'prepreg', 0.12), ('B.Cu', 'copper', 0.035)]
F, B, IN1, IN2, MM, V, ORIGIN, rect = L.F, L.B, L.IN1, L.IN2, L.MM, L.V, L.ORIGIN, L.rect
SUP, SCR, CTL = '/Supplies/', '/Screen/', '/Cable and sequencing/'

XL, XR, YT, YB = -16.7, 16.7, -12.7, 15.1
J2Y, J1Y = -2.4, 7.65
# ref: (x, y, rotation, side). Rotation is KiCad's (counter-clockwise on screen)
PLACE = {
    'J2': (0, J2Y, 270, 'F'), 'J1': (0, J1Y, 0, 'F'),
    'H1': (-15.2, -11.1, 0, 'F'), 'H2': (15.2, -11.1, 0, 'F'), 'H3': (-15.2, 13.4, 0, 'F'), 'H4': (15.2, 13.4, 0, 'F'),
    'FID1': (8.3, -7.6, 0, 'F'), 'FID2': (-12.4, 2.6, 0, 'F'), 'FID3': (-4.7, 14.0, 0, 'F'),
    # bottom right: boost, buck, bulk
    'U3': (12.88, 9.35, 0, 'F'), 'L2': (12.4, 6.2, 0, 'F'), 'C20': (15.76, 7.3, 90, 'F'), 'C21': (15.76, 10.28, 90, 'F'),
    'R22': (10.27, 8.68, 90, 'F'), 'R23': (10.27, 10.6, 90, 'F'),
    'U2': (7.92, 13.5, 180, 'F'), 'C10': (9.95, 13.5, 90, 'F'), 'L1': (12.05, 13.95, 0, 'F'), 'C11': (12.25, 11.88, 0, 'F'),
    'C1': (4.9, 13.02, 0, 'F'), 'R11': (5.72, 14.48, 0, 'F'), 'R10': (3.8, 14.48, 0, 'F'), 'C12': (1.3, 14.2, 0, 'F'),
    # top right: inverter
    'U7': (13.88, -6.6, 0, 'F'), 'C23': (15.9, -7.1, 90, 'F'), 'C22': (11.65, -9.2, 90, 'F'), 'C24': (11.65, -6.15, 90, 'F'),
    'C25': (12.0, -3.1, 270, 'F'), 'R24': (15.3, -4.75, 0, 'F'), 'R25': (15.3, -3.7, 0, 'F'), 'R26': (10.3, -3.5, 270, 'F'),
    # top left: 5.9 V regulator, I2C isolation
    'U4': (-13.0, -6.4, 0, 'F'), 'C14': (-15.3, -6.6, 90, 'F'), 'C13': (-11.1, -6.6, 90, 'F'), 'R20': (-15.0, -4.6, 0, 'F'),
    'R21': (-15.0, -3.6, 0, 'F'), 'Q1': (-12.4, -11.3, 0, 'F'), 'Q2': (-12.4, -9.0, 0, 'F'), 'R8': (-15.1, -9.0, 0, 'F'),
    'R9': (-10.2, -8.35, 0, 'F'),
    # bottom left: sequencer and reset gate
    'U1': (-14.0, 7.3, 0, 'F'), 'U6': (-14.6, 10.4, 0, 'F'), 'U5': (-12.05, 13.6, 0, 'F'), 'C4': (-12.35, 10.6, 90, 'F'),
    'C2': (-10.85, 5.8, 0, 'F'), 'R1': (-10.85, 6.8, 0, 'F'), 'R2': (-10.85, 7.8, 0, 'F'), 'R3': (-10.85, 8.8, 0, 'F'),
    'R4': (-10.85, 9.8, 0, 'F'), 'R5': (-10.85, 10.8, 0, 'F'), 'C3': (-10.75, 11.82, 0, 'F'),
    'C5': (-8.6, 12.52, 0, 'F'), 'R6': (-8.6, 13.47, 0, 'F'), 'R7': (-8.6, 14.42, 0, 'F'),
}
R1Y, R2Y = 1.45, 3.55                                   # two rows of small capacitors in front of the screen's connector
for _i, _r in enumerate(('C51', 'C50', 'C41', 'C55', 'C56', 'C57', 'C43', 'C45', 'C47', 'C48')):
    PLACE[_r] = (4.0 + _i, R1Y, 270, 'F')
for _i, _r in enumerate(('R31', 'R32', 'C54', 'R30', 'C58', 'D3', None, None, None, 'D4')):
    if _r:
        PLACE[_r] = (4.0 + _i, R2Y, 270, 'F')
for _i, _r in enumerate(('C40', 'C42', 'C46', 'C44')):
    PLACE[_r] = (-7.5 - _i, R1Y, 270, 'F')
for _i, _r in enumerate(('C52', 'C53', 'C49')):
    PLACE[_r] = (-7.5 - _i, R2Y, 270, 'F')
PLACE['D3'] = (9.17, R2Y, 270, 'F')
L.PLACE = PLACE
FACE = {'C20': ('1', 'n'), 'C21': ('1', 'n'), 'R22': ('1', 'n'), 'R23': ('1', 'n'), 'C10': ('1', 'n'), 'L1': ('1', 'w'),
        'L2': ('2', 'w'), 'C11': ('1', 'e'), 'C1': ('1', 'e'), 'R11': ('1', 'e'), 'R10': ('2', 'e'), 'C12': ('1', 'e'),
        'C23': ('1', 'n'), 'C22': ('1', 's'), 'C24': ('1', 's'), 'C25': ('1', 'n'), 'R24': ('2', 'w'), 'R25': ('1', 'w'),
        'R26': ('1', 'n'), 'C14': ('1', 'n'), 'C13': ('1', 'n'), 'R20': ('2', 'e'), 'R21': ('1', 'e'), 'D3': ('2', 'n')}
FACE.update({'C%d' % n: ('1', 'n') for n in range(40, 59)})
L.FACE = FACE
TESTPOINTS = {'1V8': (-1.3, 14.0), 'GND': (-2.9, 14.0), '5V': (11.5, 3.9), 'AVEE': (13.6, -3.4), 'AVDD': (-12.6, -3.6), 'OCP': (12.1, -11.8)}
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
    """The outline as a closed list of points and arcs, clockwise from the upper notch's left corner. An arc is
    (centre x, centre y, radius, start angle, sweep), angles on the screen, y down."""
    r = 1.6
    right = [(10.9, YT), (XR - r, YT), ('arc', XR - r, YT + r, r, 270, 90), (XR, -3.0), (14.7, -3.0),
             ('arc', 14.7, -2.0, 1.0, 270, -90), (13.7, 4.0), ('arc', 14.7, 4.0, 1.0, 180, -90), (XR, 5.0),
             (XR, YB - r), ('arc', XR - r, YB - r, r, 0, 90)]
    left = [(XL + r, YB), ('arc', XL + r, YB - r, r, 90, 90), (XL, 5.0), (-14.7, 5.0), ('arc', -14.7, 4.0, 1.0, 90, -90),
            (-13.7, -2.0), ('arc', -14.7, -2.0, 1.0, 0, -90), (XL, -3.0), (XL, YT + r), ('arc', XL + r, YT + r, r, 180, 90),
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
CONTACT = J1Y + 2.35                                      # J1's contacts, centre
INWARD, OUTWARD, BACK = CONTACT - 1.7, CONTACT + 1.55, CONTACT + 2.2    # vias on their two sides, and of the shell behind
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
    net_at = lambda f: bd.pad('J2.%d' % (82 - f)).GetNetname()                              # noqa: E731
    fx = lambda f: (f - 41) * 0.2                                                           # noqa: E731
    south, north, gnd = {}, {}, {}
    for i in range(10):
        p, n = 20 + 3 * i, 21 + 3 * i                     # fingers
        s, m = (p, n) if p % 2 == 0 else (n, p)
        south[i], north[i] = s, m
    # -- on top: the south row's fan, with the ground contacts between the lanes
    jobs = [(fx(south[i]), FAN[i] + (WIDE if south[i] == 21 + 3 * i else -WIDE), i) for i in range(10)]
    for f, a, b in ((22, 0, 1), (28, 2, 3), (34, 4, 5), (40, 6, 7), (46, 8, 9)):
        jobs.append((fx(f), (FAN[a] + FAN[b]) / 2, 'G'))
    y0 = J2Y + 1.275 + 0.53
    left = sorted(j for j in jobs if j[1] < j[0])
    right = sorted((j for j in jobs if j[1] >= j[0]), reverse=True)
    for group in (left, right):
        for (x0, x1, i), pts in zip(group, fan([(x0, y0, x1) for x0, x1, _ in group])):
            pts[0] = (x0, J2Y + 1.275)
            if i == 'G':
                bd.track('GND', pts + [(x1, 3.4)], W, F)
            else:
                y = ROW_A if i % 2 == 0 else ROW_B
                assert pts[-1][1] < y, 'the fan is too long'
                bd.track(net(south[i]), pts + [(x1, y)], W, F)
                slim(bd.via(net(south[i]), x1, y, VIA, HOLE))
    bd.track('GND', [((FAN[0] + FAN[1]) / 2, 3.4), ((FAN[8] + FAN[9]) / 2, 3.4)], 0.3, F)          # joins those five
    # -- the north row: an inner via each, the outer one of two neighbours further up
    UP, DOWN = J2Y - 0.65, J2Y + 0.50
    ends, jl, jr = {}, [], []
    for i in range(10):
        f, x1 = north[i], FAN[i] + (WIDE if north[i] == 21 + 3 * i else -WIDE)
        x0 = fx(f)
        up = (i % 2 == 0) if i < 5 else i in (7, 9)
        y = UP if up else DOWN
        s = 1 if x1 > x0 else -1
        x = x0 + 0.08 * s if up else x0                   # clear of the neighbour's track and via
        bd.track(net(f), [(x0, J2Y - 1.35), (x0, y - 0.35), (x, y)], W, F)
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
    for odd, y0, y0_ in ((1, J2Y - 1.35, J2Y - 2.2), (0, J2Y + 1.275, J2Y + 2.15)):
        row = sorted(f for f in ground if f % 2 == odd and (odd or not (22 <= f <= 46 or f in (12, 14, 54))))
        while row:
            f = row.pop(0)
            pair = [f] + ([row.pop(0)] if row and (row[0] == f + 2 or f == 49) else [])
            x = sum(fx(k) for k in pair) / len(pair) + {13: -0.2, 19: 0.2}.get(f, 0)         # room for two tracks between
            y1 = y0_ - 0.8 if f == 59 else y0_             # further out: two tracks each side of it
            for k in pair:
                bd.track('GND', [(fx(k), y0), (fx(k), y1 + (0.1 if odd else -0.1)), (x, y1)], W, F)
            bd.via('GND', x, y1, VIA, HOLE)
    for f, to in ((12, 13), (14, 13)):                   # the pairs pass below these: across to the other row
        bd.track('GND', [(fx(f), J2Y + 1.275), (fx(f), J2Y + 0.7), (fx(to), J2Y + 0.7 - abs(fx(f) - fx(to))), (fx(to), J2Y - 1.35)], W, F)
    # -- right of the pairs, between the rows: neighbours of one net joined across, logic down to the bottom
    for n, f, to, w in (('GND', 54, 53, W), (net_at(52), 52, 51, W), (net_at(56), 56, 55, 0.2)):
        bd.track(n, [(fx(f), J2Y + 1.275), (fx(f), J2Y + 0.55), (fx(to), J2Y - 0.75), (fx(to), J2Y - 1.35)], w, F)
    y = J2Y + 1.275                                      # two core supplies, side by side round the last lane
    bd.track(net_at(50), [(fx(50), y), (fx(50), -0.625), (3.325, 0.9), (4.0, 0.9)], W, F)
    bd.track(net_at(52), [(fx(52), y), (fx(52), -0.65), (3.28, 0.43), (4.5, 0.43), (4.97, 0.9)], W, F)
    for f, x, y in ((60, 3.9, J2Y + 0.35), (62, 4.55, J2Y + 0.35), (66, 5.2, J2Y + 0.35)):
        bd.track(net_at(f), [(fx(f), J2Y + 1.275), (fx(f), y + abs(x - fx(f)) + 0.05), (x, y)], W, F)
        bd.via(net_at(f), x, y, VIA, HOLE)
    # -- ground: between the two ports, and J1's ground contacts
    for x, inner, outer in ((-4.6, -4.8, -4.4), (-2.6, -2.4, -2.8), (2.6, 2.4, 2.8)):       # to the shell on both sides
        bd.track('GND', [(inner, CONTACT - 0.825), (x, CONTACT - 0.6), (x, CONTACT + 0.6), (outer, CONTACT + 0.84)], W, F)
    for x in (-4.4, -2.8, -0.8, 0.8, 2.8):
        bd.track('GND', [(x, CONTACT + 0.84), (x, BACK)], W, F)
        bd.via('GND', x, BACK, VIA, HOLE)
    for x, y0, x1, y1 in ((4.8, CONTACT - 0.825, 4.8, INWARD), (4.4, CONTACT + 0.84, 4.36, OUTWARD)):    # out of the way of +5 V and SDA
        bd.track('GND', [(x, y0), (x, y1 - 0.04 if x != x1 else y1), (x1, y1)][:3 if x != x1 else 2], W, F)
        bd.via('GND', x1, y1, VIA, HOLE)
    x, y = bd.pad_at('J1.5')                             # the reset and the frame signal change sides here
    n = bd.pad('J1.5').GetNetname()
    bd.track(n, [(x, y), (x, INWARD - 0.3), (4.45, INWARD - 0.55)], W, F)
    bd.via(n, 4.45, INWARD - 0.55, VIA, HOLE)
    bd.track(n, [(4.45, INWARD - 0.55), (4.4, INWARD - 0.6), (4.4, INWARD - 2.1)], W, B)
    bd.via(n, 4.4, INWARD - 2.1, VIA, HOLE)
    for y in (3.4, 4.6, 5.8):
        bd.via('GND', -1.8, y, VIA, HOLE)


# ---------------------------------------------------------------- converters
def pour(bd, net, pts, name, layer=F):
    bd.zone(net, layer, pts, 2, name, clearance=0.15)


def converters(bd):
    at = bd.pad_at
    n = lambda k: bd.pad(k).GetNetname()                                                    # noqa: E731
    vias = lambda net, *pts: [bd.via(net, x, y, 0.5, 0.2) for x, y in pts]                  # noqa: E731
    # 5 V from the cable: J1's two contacts into C1 and down to the plane
    pour(bd, '+5V', [(4.5, 9.9), (5.1, 9.9), (5.1, 10.3), (5.6, 10.6), (5.6, 11.4), (8.0, 11.4), (8.0, 12.05), (6.4, 12.05), (6.4, 13.6),
                     (5.3, 13.6), (5.3, 11.9), (4.79, 11.4), (4.79, 10.5), (4.5, 10.3)], '5 V from the cable')
    vias('+5V', (6.9, 11.75), (7.6, 11.75))
    bd.track('+5V', [at('J1.4'), at('J1.3')], 0.3)
    # boost: L2 above U3, its switch end over pin 1 and its supply end over pin 6
    pour(bd, n('U3.1'), rect(10.95, 5.15, 12.0, 8.65), 'boost switch node')
    pour(bd, '+5V', [(12.85, 5.15), (14.1, 5.15), (16.2, 5.9), (16.2, 7.0), (14.65, 7.0), (14.65, 8.65), (13.4, 8.65), (12.85, 7.9)], 'boost supply')
    vias('+5V', (14.75, 5.85), (14.75, 6.5))
    pour(bd, 'VPOS', [(13.4, 9.05), (16.2, 9.05), (16.2, 9.95), (15.2, 9.95), (14.9, 9.65), (13.4, 9.65)], 'boost output')
    # buck: U2 with C10 across pins 3 and 1, L1 beyond
    bd.track(n('U2.2'), [at('U2.2'), (10.6, 13.5), at('L1.1')], 0.3)
    pour(bd, '+5V', [(8.3, 12.83), (9.0, 11.9), (10.42, 11.9), (10.42, 13.17), (8.3, 13.17)], 'buck supply')
    vias('+5V', (9.2, 11.75), (9.9, 11.75))
    pour(bd, 'GND', [(8.3, 13.83), (10.42, 13.83), (10.42, 14.8), (8.3, 14.8)], 'buck ground')
    vias('GND', (8.4, 14.55), (9.1, 14.55))
    pour(bd, '+1V8', [(12.5, 14.7), (12.5, 11.4), (13.5, 11.4), (13.5, 13.6), (13.1, 14.7)], 'buck output')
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
    bd.track('GND', [at('C12.2'), (-0.2, 13.96)], 0.3)
    vias('GND', (-0.2, 13.96), (-2.9, 13.96))                                                # the second in its test point
    bd.track('GND', [at('U4.5'), at('U4.7')], 0.3)


# right of the DSI pairs; it steps back beside J1, where the last lane runs furthest right
PLANE_5V = [(3.8, -9.5), (17, -9.5), (17, 14.0), (3.8, 14.0), (3.8, 12.4), (4.15, 12.4), (4.15, 3.0), (3.8, 3.0)]


def planes(bd, poly):
    bd.zone('GND', IN1, poly, 0, 'GND plane', min_w=0.15, clearance=0.2)
    bd.zone('GND', IN2, poly, 0, 'GND plane under the pairs', min_w=0.15, clearance=0.2)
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
    for ref in ('FID1', 'FID2', 'FID3'):
        x, y = PLACE[ref][:2]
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
        for k in range(8):
            a = math.pi / 8 + k * math.pi / 4
            o.Append(MM(L.X(x + 0.95 * math.cos(a))), MM(L.Y(y + 0.95 * math.sin(a))))
        bd.b.Add(z)


# ---------------------------------------------------------------- build
LIB3D = '${KIPRJMOD}/../lib/3d_models/'
MODELS = {'J2': LIB3D + 'JAE_FF0881SA1_standin.step', 'Q1': LIB3D + 'SOT-523_standin.step', 'Q2': LIB3D + 'SOT-523_standin.step',
          'U7': '${KICAD10_3DMODEL_DIR}/Package_SON.3dshapes/WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step'}
SUPPLY = ('VPOS', '+5V')                                 # routed 0.3 mm wide
RAILS = ('+1V8', 'AVDD', 'AVEE')                         # 0.2 A at most: 0.2 mm, to get out between J2's contacts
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
              and abs(pcbnew.ToMM(g.GetCenter().y) - ORIGIN[1] - J2Y - 1.5) < 0.5]:
        j2.Remove(g)
    for key in ('U4.3', 'C40.2', 'C51.2', 'D4.1', 'R11.2', 'U2.1', 'J1.3', 'J1.4'):          # too hemmed in for two thermal spokes
        bd.pad(key).SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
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
    write_route_input(bd, work, poly)
    planes(bd, poly)
    L.name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(L.PCB, board)
    print('%d footprints placed, %d vias to the planes added, board saved, route.in written' % (len(bd.fps), n))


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
    for ref in ('H1', 'H2', 'H3', 'H4'):                                                    # screw heads and posts
        x, y = PLACE[ref][:2]
        rows.append('seg GND 5 -1 %g %g %g %g 1.75' % (x, y, x, y))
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


def finish(work):
    board = pcbnew.LoadBoard(L.PCB)
    bd = L.Board(board)
    outline(bd, draw=False)
    left = []
    for ln in open(os.path.join(work, 'route.out'), encoding='utf-8'):
        k = [w.replace('~', ' ') for w in ln.split()]
        if k[0] == 'track':
            x0, y0, x1, y1 = map(float, k[4:8])
            bd.track(k[1], [(x0, y0), (x1, y1)], float(k[3]), LAYERS[int(k[2])], locked=False)
        elif k[0] == 'via':
            bd.via(k[1], float(k[2]), float(k[3]), float(k[4]), 0.2, locked=False)
        else:
            left.append(k[1])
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

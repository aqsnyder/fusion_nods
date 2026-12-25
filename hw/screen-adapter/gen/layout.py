#!/usr/bin/env python3
"""layout: build the screen adapter from its schematic, with KiCad's Python (pcbnew). The method is board D's
(hw/display-board/gen/layout.py), and so are the helper functions and the router.

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew; see README.md):
    python3 hw/screen-adapter/gen/layout.py build  WORK    # footprints, outline, the pairs, the supply; WORK/route.in
    g++ -O2 -o WORK/route hw/display-board/gen/route.cpp && WORK/route < WORK/route.in > WORK/route.out
    python3 hw/screen-adapter/gen/layout.py finish WORK    # read WORK/route.out, fill, save

Drawn here: the outline, every placement, the twenty DSI tracks, the slow lines to the cable and the supply of the screen. The router draws
the rest: switches, pull resistors, test points.
Change a table here and run all three steps again; do not move parts in the board editor, the next run would put them back.

Frame: millimetres, seen from above, x to the right, y down, origin in the middle of J1, which is below the board. Up (y negative) is
away from the kit: the board reaches out over its edge.
Layers: F parts, one port and the slow lines; In1 and In2 whole ground planes; B the kit's connector, the other port and slow lines.
"""
import importlib.util
import math
import os
import sys
import uuid

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


D = load('layout_d', '..', '..', 'display-board', 'gen', 'layout.py')            # board D's, and through it board F's
X = load('screen_adapter_design', 'design.py')
L = D.L
L.BOARD_DIR = os.path.normpath(os.path.join(HERE, '..'))
L.NAME = 'screen-adapter'
L.PCB = os.path.join(L.BOARD_DIR, L.NAME + '.kicad_pcb')
L.SCH = os.path.join(L.BOARD_DIR, L.NAME + '.kicad_sch')
L.TEMPLATE = os.path.join(HERE, 'board-template.kicad_pcb')
L.UUID_NS = uuid.UUID('b1f3a9d2-6c47-4e0f-8a55-2d9b7c10e3f6')
# nominal 4 layer, 1.6 mm, 1 oz. Confirm the fab's own stack at order.
L.STACKUP = [('F.Cu', 'copper', 0.035), ('dielectric 1', 'prepreg', 0.12), ('In1.Cu', 'copper', 0.035),
             ('dielectric 2', 'core', 1.22), ('In2.Cu', 'copper', 0.035), ('dielectric 3', 'prepreg', 0.12), ('B.Cu', 'copper', 0.035)]
F, B, IN1, IN2, MM, V, ORIGIN, rect = L.F, L.B, L.IN1, L.IN2, L.MM, L.V, L.ORIGIN, L.rect

XL, XR, YT, YB = -21.0, 21.0, -17.3, 5.8
L.XL, L.XR, L.YT, L.YB, L.RADIUS = XL, XR, YT, YB, 1.0
D.EDGE[:] = rect(XL, YT, XR, YB)
J2Y = -13.5
CONTACT = J2Y + 2.35                                     # the row of J2's contacts; the cable leaves upwards, away from the kit
# ref: (x, y, rotation, side). Rotation is KiCad's (counter-clockwise on screen)
PLACE = {
    'J1': (0, 0, 0, 'B'), 'J2': (0, J2Y, 0, 'F'), 'H1': (-14.825, 0, 0, 'F'), 'H2': (14.825, 0, 0, 'F'),
    'FID1': (-19.6, -5.4, 0, 'F'), 'FID2': (19.6, 4.4, 0, 'F'), 'FID3': (-19.6, 4.4, 0, 'F'),
    # left: where the 5.3 V comes from, the electronic fuse beside the cable's supply contacts, the lamp
    'J3': (-19.2, -15.0, 0, 'F'), 'JP1': (-14.5, -15.0, 0, 'F'),
    'U1': (-10.0, -6.6, 180, 'F'), 'C1': (-12.4, -5.0, 90, 'F'), 'R1': (-8.0, -7.2, 90, 'F'), 'R2': (-7.4, -8.6, 0, 'F'), 'C2': (-7.05, -4.7, 0, 'F'),
    'R5': (-8.9, -3.35, 0, 'F'), 'D1': (-7.0, -2.0, 90, 'F'), 'JP3': (-7.0, 0.85, 0, 'F'),
    # right: on and off, the slow lines by wire, 1.8 V, the pull resistors
    'JP2': (13.9, -15.0, 0, 'F'), 'J4': (19.4, -15.0, 0, 'F'), 'J5': (13.4, -5.0, 90, 'F'), 'R3': (11.0, -13.5, 0, 'F'), 'R4': (11.0, -12.2, 0, 'F'),
    'U2': (7.9, -0.6, 90, 'F'), 'C3': (7.3, 2.0, 0, 'F'), 'C4': (7.9, -3.2, 0, 'F'),
    'R6': (9.6, -6.0, 90, 'F'), 'R7': (8.6, -6.0, 90, 'F'), 'R8': (6.6, -6.0, 90, 'F'), 'R9': (7.6, -6.0, 90, 'F'),
}
L.PLACE = D.PLACE = PLACE
L.FACE = D.FACE = {'C1': ('1', 'n'), 'R1': ('1', 's'), 'R2': ('1', 'e'), 'C2': ('1', 'w'), 'R5': ('1', 'w'), 'D1': ('2', 'n'),
                   'C3': ('1', 'w'), 'C4': ('1', 'e'), 'R3': ('2', 'e'), 'R4': ('1', 'e'), 'R6': ('1', 's'), 'R7': ('1', 's'), 'R8': ('1', 's'),
                   'R9': ('1', 's')}
L.TESTPOINTS = D.TESTPOINTS = {
    '1V8': (9.95, -3.2), 'VPOD': (-9.4, -0.6), 'FAULT': (-15.0, -4.9), 'GND': None}
GROUNDS = [(-16.6, 4.6), (13.0, 4.6)]                    # the two test points called GND

W, GAP = 0.15, 0.2                                       # the pairs: 100 ohm over 0.12 mm
VIA, HOLE = 0.45, 0.2
HALF = (W + GAP) / 2
NECK = 0.127                                             # four tracks side by side between two pads of J2's shell


# ---------------------------------------------------------------- the pairs
def beside(path, d):
    """The line that runs d to the right of a path, seen along it, with its corners mitred."""
    out = []
    for i, p in enumerate(path):
        dirs = [(b[0] - a[0], b[1] - a[1]) for a, b in ((path[i - 1], p), (p, path[(i + 1) % len(path)])) if a != b]
        if i == 0:
            dirs = dirs[-1:]
        elif i == len(path) - 1:
            dirs = dirs[:1]
        n = [(-dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)) for dx, dy in dirs]
        m = (sum(q[0] for q in n), sum(q[1] for q in n))
        s = d * len(n) / (m[0] ** 2 + m[1] ** 2) if len(n) > 1 else d
        k = s * (2 if len(n) > 1 else 1) / len(n) if len(n) > 1 else d
        out.append((p[0] + m[0] * k, p[1] + m[1] * k))
    return out


ROW_A, ROW_B = 1.45, -7.2                                # where each port changes layer
A_X = (1.45, 2.35, 3.25, 4.1, 5.2)                       # port A on its way up, lane by lane
B_X = (-4.67, -3.39, -2.11, -0.83, 0.45)                 # port B's vias
# contact: (where its track passes between the pads of the shell, where it enters the contact, its width there, how far before the row of
# contacts it turns). The turns are staggered so that the slanted pieces keep 0.1 mm from each other and from the pads' corners.
INTO = {13: (1.275, 1.0, W, 0.55), 12: (1.625, 1.4, W, 0.54), 11: (1.975, 1.8, W, 0.53), 10: (2.325, 2.2, W, 0.52),
        8: (3.2165, 3.05, NECK, 0.5), 7: (3.4722, 3.4, NECK, 0.43), 6: (3.7278, 3.8, NECK, 0.43), 5: (3.9835, 4.15, NECK, 0.5),
        3: (5.025, 5.0, W, 0.45), 2: (5.375, 5.4, W, 0.45),
        24: (-3.6, -3.4, W, 0.51), 23: (-3.25, -3.0, W, 0.52),
        21: (-2.325, -2.2, W, 0.52), 20: (-1.975, -1.8, W, 0.53), 19: (-1.625, -1.4, W, 0.54), 18: (-1.275, -1.0, W, 0.55),
        17: (-0.3835, -0.55, NECK, 0.5), 16: (-0.1278, -0.2, NECK, 0.43), 15: (0.1278, 0.2, NECK, 0.43), 14: (0.3835, 0.55, NECK, 0.5)}


def into(bd, net, contact, x, turn):
    """The last piece of a track: from (x, turn), heading up, between the shell's pads and into its contact."""
    n, e, w, before = INTO[contact]
    y = CONTACT + before
    pts = [(x, turn), (n, turn - abs(n - x)), (n, y), (e, y - abs(e - n)), (e, CONTACT + 0.15)]
    bd.track(net, [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > 1e-6], w, F)


def pairs(bd):
    contact = {net: n for n, net in X.POD.items()}
    for port in 'AB':
        for lane, first in enumerate(X.FIRST[port]):
            nets = [X.KIT[first], X.KIT[first + 2]]                  # left and right, seen from above
            pads = [bd.pad_at('J1.%d' % n) for n in (first, first + 2)]
            xc = (pads[0][0] + pads[1][0]) / 2
            ends = [INTO[contact[n]][0] for n in nets]
            if port == 'A':
                for net, (x, y) in zip(nets, pads):
                    bd.track(net, [(x, y), (x, ROW_A)], W, B)
                    bd.via(net, x, ROW_A, VIA, HOLE)
                xs, y0, spread, layer = A_X[lane], 0.5, 0.4, F
                path = [(xc, 0.95), (xc, y0), (xs, y0 - abs(xs - xc)), (xs, -9.4)]
                start = ROW_A
            else:
                xv = B_X[lane]
                path = [(xc, -4.05), (xc, -4.1), (xv, -4.1 - abs(xv - xc)), (xv, ROW_B + 0.45)]
                for side, (net, (x, y)) in enumerate(zip(nets, pads)):
                    s = 2 * side - 1
                    line = beside(path, s * HALF)
                    bd.track(net, [(x, y), (x, -4.05 + 0.4 - HALF), line[0]] + line[1:] + [(xv + s * 0.325, ROW_B + 0.45 - 0.325 + HALF), (xv + s * 0.325, ROW_B)], W, B)
                    bd.via(net, xv + s * 0.325, ROW_B, VIA, HOLE)
                xs = {0: -3.4, 1: -2.15, 2: -1.45, 3: -0.2557, 4: 0.45}[lane]
                start, spread, layer = ROW_B, 0.325, F
                path = [(xv, ROW_B - 0.45), (xv, -8.05), (xs, -8.05 - abs(xs - xv)), (xs, -9.4)]
                if xs == xv:
                    path = [path[0], path[-1]]
            left = ends[0] + ends[1] < 2 * xs - 1e-3                    # the way into the shell bends to the left
            right = ends[0] + ends[1] > 2 * xs + 1e-3
            turn = -9.05 if port == 'B' and lane > 2 else -9.55
            for side, net in enumerate(nets):
                s = 2 * side - 1
                line = beside(path[:-1] + [(path[-1][0], turn)], s * HALF)
                late = 0.06 if (left and side == 1) or (right and side == 0) else 0
                line[-1] = (line[-1][0], turn - late)
                bd.track(net, [(path[0][0] + s * spread, start), (path[0][0] + s * spread, path[0][1] + spread - HALF)] + line, W, layer)
                into(bd, net, contact[net], line[-1][0], turn - late)


def grounds(bd):
    """J1's ground pins, the vias beside the pairs' own, and the shell of J2."""
    for n in X.KIT_GND:
        x, y = bd.pad_at('J1.%d' % n)
        to = [(x, ROW_A)] if y > 0 else [(x, -1.7)] if n != 30 else [(x, -2.2), (x - 0.3, -1.7)]      # pin 30's makes room for a pair on the front
        bd.track('GND', [(x, y)] + to, 0.25, B)
        bd.via('GND', *to[-1], VIA, HOLE)
    for x in [B_X[0] - 0.64] + [q + 0.64 for q in B_X[:-1]]:
        for y in (ROW_B - 0.55, ROW_B + 0.55):
            if y < ROW_B or x > B_X[0]:                      # below the first one the pair itself comes in
                bd.via('GND', x, y, VIA, HOLE)
    row = lambda n: 5.8 - 0.4 * (n - 1)                                                     # noqa: E731
    back, front = CONTACT + 0.84, CONTACT - 0.825
    for n, xb, xf in ((4, 4.5, 4.75), (9, 2.68, 2.5), (22, -2.68, -2.5)):                      # a ground contact joins two pads of the shell
        bd.track('GND', [(xb, back), (row(n), CONTACT + 0.35), (row(n), CONTACT - 0.4), (xf, front)], 0.2, F)
    for x in (0.0, 2.4, 4.8, -2.4, -4.8):
        bd.track('GND', [(x, front), (x, front - 0.65)], 0.3, F)
        bd.via('GND', x, front - 0.65, VIA, HOLE)
    for x, v in ((0.8, 0.85), (-0.8, -0.85), (-4.4, -4.4)):
        bd.track('GND', [(x, back), (v, back + 0.65)], 0.2, F)
        bd.via('GND', v, back + 0.65, VIA, HOLE)
    for s in (-1, 1):
        bd.track('GND', [(s * 6.0, back), (s * 6.55, back)], 0.3, F)
        bd.track('GND', [(s * 6.55, back), (s * 6.7, CONTACT)], 0.3, F)
        bd.via('GND', s * 6.55, back, VIA, HOLE)
        for y in (J2Y + 1.65, J2Y - 0.675):
            for dy in (-0.35, 0.35):
                bd.track('GND', [(s * 8.445, y + dy), (s * 9.15, y + dy)], 0.3, F)
                bd.via('GND', s * 9.15, y + dy, VIA, HOLE)


# ---------------------------------------------------------------- the supply
def supply(bd):
    at = bd.pad_at
    pour = lambda net, pts, name: bd.zone(net, F, pts, 2, name, clearance=0.2)              # noqa: E731
    # the kit's 5 V: from pin 3 round J1's end and past the standoff to the source jumper
    x3, y3 = at('J1.3')
    jx, jy = at('JP1.3')
    bd.track('+5V_KIT', [(x3, y3), (x3, 4.55), (x3 - 0.25, 4.8), (-9.7, 4.8), (-10.25, 4.25), (-10.25, -3.6), (-12.9, -6.25), (-12.9, jy + 1.6), (jx, jy)], 0.5, B)
    x1, y1 = at('J1.1')
    bd.track('+3V3', [(x1, y1), (x1, 2.65), (x1 - 0.55, 2.1)], 0.3, B)
    bd.via('+3V3', x1 - 0.55, 2.1, VIA, HOLE)
    bd.track('+3V3', [(x1 - 0.55, 2.1), (at('C3.1')[0] - 0.1, 2.1), at('C3.1'), (at('U2.1')[0], at('C3.1')[1] - 0.2), at('U2.1')], 0.3, F)
    bd.track('/Screen supply/VEXT', [at('J3.2'), (-17.6, at('J3.2')[1] - 1.6), (-17.6, -14.4), (-17.0, -15.0), at('JP1.1')], 0.8, F)
    pour('VIN', [(-15.1, -13.1), (-12.0, -13.1), (-11.7, -12.8), (-11.7, -6.6), (-11.4, -6.3), (-10.7, -6.3), (-10.7, -5.55), (-11.7, -5.55), (-11.9, -5.2),
                 (-12.9, -5.2), (-12.9, -11.6), (-13.2, -11.9), (-15.1, -11.9)], 'VIN')
    pour('VPOD', [(-9.4, -6.25), (-6.95, -6.25), (-6.95, -9.0), (-5.7, -10.3), (-5.7, -11.0), (-5.15, -11.0), (-5.15, -10.85), (-4.75, -10.85), (-4.75, -9.6), (-5.6, -8.5),
                  (-5.6, -5.6), (-7.0, -5.5), (-7.0, -4.0), (-9.1, -4.0), (-9.1, -0.3), (-9.75, -0.3), (-9.75, -4.6), (-9.4, -5.0)], 'VPOD')
    bd.track('VPOD', [at('J2.26'), at('J2.28')], 0.3, F)
    (x1, y1), (x2, _) = at('U2.1'), at('U2.3')                                                # its input and its enable, under its body
    bd.track('+3V3', [(x1, y1), (x1, -0.2), (x1 + 0.27, -0.47), (x2 - 0.27, -0.47), (x2, -0.2), (x2, y1)], 0.3, F)
    ex, ey = at('U1.7')
    for dx, dy in ((-0.3, -0.45), (0.3, -0.45), (-0.3, 0.45), (0.3, 0.45)):
        bd.via('GND', ex + dx, ey + dy, 0.5, 0.2)


def slow(bd):
    """The four slow lines of the screen, on the back around the end of J2 to its contacts."""
    at = bd.pad_at
    for net, pin, path, end in (
            ('POD_EN', 32, [(4.4, -10.65), (5.8, -12.05)], [(5.8, CONTACT - 0.15)]),
            ('POD_RST_N', 34, [(5.2, -9.8), (5.9, -10.5), (5.9, -10.9), (6.3, -11.3), (6.3, -12.7), (5.9, -13.1), (-2.85, -13.1), (-3.8, -12.15)], [(-3.8, CONTACT - 0.15)]),
            ('POD_SDA', 38, [(6.8, -9.3), (7.0, -9.5), (7.0, -12.95), (6.5, -13.45), (-4.65, -13.45), (-5.45, -12.65)],
             [(-5.4, -12.6), (-5.4, CONTACT - 0.15)]),
            ('POD_SCL', 40, [(7.6, -9.0), (7.35, -9.25), (7.35, -13.3), (6.85, -13.8), (-5.5, -13.8), (-6.0, -13.3), (-6.0, -12.4)],
             [(-5.8, -12.2), (-5.8, CONTACT - 0.15)])):
        bd.track(net, [at('J1.%d' % pin)] + path, W, B)
        bd.via(net, path[-1][0], path[-1][1], VIA, HOLE)
        bd.track(net, [path[-1]] + end, W, F)


def planes(bd):
    whole = rect(XL, YT, XR, YB)
    bd.zone('GND', IN1, whole, 0, 'GND plane under the front', min_w=0.15, clearance=0.2)
    bd.zone('GND', IN2, whole, 0, 'GND plane under the back', min_w=0.15, clearance=0.2)
    bd.zone('GND', F, whole, 0, 'GND fill, top', solid=False, clearance=0.2)
    bd.zone('GND', B, whole, 0, 'GND fill, bottom', solid=False, clearance=0.2)


def silkscreen(bd):
    front = lambda s, x, y: bd.text(s, x, y, pcbnew.F_SilkS, size=1.0)                       # noqa: E731
    back = lambda s, x, y: bd.text(s, x, y, pcbnew.B_SilkS, size=1.0)                        # noqa: E731
    for s, x, y in (('EXT', -11.3, -15.0), ('KIT', -11.3, -9.9), ('-', -16.85, -15.0), ('+', -16.85, -12.46), ('-', -16.85, -9.92), ('5.3 V', -18.2, -7.4),
                    ('ON', 11.0, -15.2), ('OFF', 11.1, -10.2), ('EN', 16.65, -15.0), ('-', 16.65, -12.46), ('RST', 16.65, -9.92),
                    ('SDA', 13.4, -7.3), ('-', 15.94, -7.3), ('SCL', 18.48, -7.3),
                    ('FAULT', -15.3, -6.15), ('VPOD', -9.9, -2.2), ('1V8', 9.8, -4.45), ('GND', -14.0, 4.6), ('GND', 15.6, 4.6),
                    ('${BOARD_NAME} REV ${REVISION}', 0, 4.5)):
        front(s, x, y)
    back('${BOARD_NAME} REV ${REVISION}', 0, -16.2)
    back('${RELEASE_DATE}', 0, -14.8)
    back('TO P3 OR P4', 0, 5.0)


# ---------------------------------------------------------------- build
def build(work):
    comps = L.read_netlist()
    libs = L.lib_table()
    L.fresh_board()
    board = pcbnew.LoadBoard(L.PCB)
    bd = L.Board(board)
    spots = list(GROUNDS)
    for ref, c in sorted(comps.items()):
        if not c['board'] or not c['footprint']:
            continue
        fp = L.make_footprint(bd, c, libs)
        board.Add(fp)
        bd.fps[ref] = fp
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)                     # on the assembler's drawing (F.Fab) the values would cover the names
        if ref.startswith('TP') or ref == 'JP3':         # these footprints have no reference on F.Fab, so move their own there
            fp.SetExcludedFromPosFiles(False)            # as its symbol says; kicad-fab-package lists it as not placed
            t = fp.Reference()
            t.SetLayer(pcbnew.F_Fab)
            t.SetPosition(fp.GetPosition())
            t.SetTextSize(pcbnew.VECTOR2I_MM(0.5, 0.5))
            t.SetTextThickness(pcbnew.FromMM(0.08))
            t.SetVisible(True)
        if ref.startswith('TP'):
            x, y = L.TESTPOINTS[c['value']] or spots.pop(0)
            L.place(fp, x, y, 0, 'F')
    missing = [r for r in bd.fps if r not in PLACE and not r.startswith('TP')]
    assert not missing, 'no place for %s' % ' '.join(missing)
    for ref, (x, y, rot, side) in PLACE.items():
        L.place(bd.fps[ref], x, y, rot, side)
    for ref in ('J1', 'J2'):                                  # grounds and shells: all the copper they can get
        for p in bd.fps[ref].Pads():
            if p.GetNetname() == 'GND':
                p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    bd.pad('U2.2').SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)            # too hemmed in for two thermal spokes
    L.outline(bd)
    D.keepouts(bd)
    pairs(bd)
    grounds(bd)
    supply(bd)
    slow(bd)
    silkscreen(bd)
    os.makedirs(work, exist_ok=True)
    n = L.plane_vias(board, {'GND': None})
    write_route_input(bd, work)
    planes(bd)
    L.name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(L.PCB, board)
    print('%d footprints placed, %d vias to the planes added, board saved, route.in written' % (len(bd.fps), n))


MASK = {F: 1, B: 2}
WIDE = {'VPOD': 0.3}


def write_route_input(bd, work):
    """What route.cpp needs: every net that is not finished, as groups of pads already joined, and all fixed copper."""
    board, cu = bd.b, L.Copper(bd.b)
    pours = D.pours_of(board)
    out = ['area %g %g %g %g 0.05' % (XL, YT, XR, YB), 'layers 2 1 1.15']
    rows, by_net = [], {}
    for layers, box, net, _ in cu.pads:
        by_net.setdefault(net, []).append((layers, box))
    mask = lambda ls: sum(MASK.get(x, 0) for x in ls)                                       # noqa: E731
    name = lambda n: n.replace(' ', '~') or '-'                                             # noqa: E731
    for net, pads in sorted(by_net.items()):
        if not net or net == 'GND' or net.startswith('DSI_') or len(pads) < 2:
            continue
        group = {(kind, i): g for g, items in enumerate(L._groups(cu, net, pads)) for kind, i in items}
        mid = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for _, b in pads]
        for poly in [q for n, _, q in pours if n == net]:
            old = {group['pad', i] for i, p in enumerate(mid) if L._inside(p[0], p[1], poly)}
            group = {k: min(old) if g in old else g for k, g in group.items()}
        names = sorted({group['pad', i] for i in range(len(pads))})
        if len(names) < 2:
            continue
        out.append('net %s %g 0.5 0.15' % (name(net), WIDE.get(net, 0.15)))
        term = lambda g, m, *b: rows.append('term %s %d %d %.4f %.4f %.4f %.4f' % ((name(net), names.index(g), m) + b))       # noqa: B023,E731
        for i, (layers, b) in enumerate(pads):
            m = 0.07 if len(layers) < 3 else 0.3           # end well inside the pad's rounded corners; the headers' pads are round
            term(group['pad', i], mask(layers), b[0] + m, b[1] + m, b[2] - m, b[3] - m)
        for i, (Ly, ax, ay, bx, by, _, _) in enumerate([t for t in cu.tracks if t[6] == net]):
            if ax == bx and abs(ay - by) > 2 and group['track', i] in names:             # or from a straight piece drawn by hand
                term(group['track', i], MASK[Ly], ax - 0.03, min(ay, by) + 0.3, ax + 0.03, max(ay, by) - 0.3)
    for layers, box, net, _ in cu.pads:
        rows.append('block %s %d %g %.4f %.4f %.4f %.4f' % ((name(net), mask(layers), 0.15 if net else 0.25) + box))    # 0.25 from a bare hole
        rows.append('block - 0 0 %.4f %.4f %.4f %.4f' % box)                                 # no via in a pad, its own net's neither
    for Ly, ax, ay, bx, by, hw, net in cu.tracks:
        rows.append('seg %s %d %g %.4f %.4f %.4f %.4f %.4f' % (name(net), MASK[Ly], 0.3 if net.startswith('DSI_') else 0.15, ax, ay, bx, by, hw))
    for vx, vy, vr, net in cu.vias:
        rows.append('seg %s 3 0.15 %.4f %.4f %.4f %.4f %.4f' % (name(net), vx, vy, vx, vy, vr))
    for box in cu.keepouts:
        rows.append('block - 1 -1 %.4f %.4f %.4f %.4f' % box)
    for net, Ly, q in pours:
        rows += ['block %s %d 0.2 %.4f %.4f %.4f %.4f' % ((name(net), MASK[Ly]) + b) for b in D.strips(q, True)]
    for e in ((XL - 1, YT - 1, XR + 1, YT), (XL - 1, YB, XR + 1, YB + 1), (XL - 1, YT, XL, YB), (XR, YT, XR + 1, YB)):
        rows.append('block - 3 0.3 %g %g %g %g' % e)
    for pin in ('JP2.3', 'J4.2', 'J5.2'):                                                   # room for the spokes of a header's ground pin
        x, y = bd.pad_at(pin)
        rows.append('block - 1 0 %g %g %g %g' % (x - 1.3, y - 1.3, x + 1.3, y + 1.3))
    for ref in ('H1', 'H2'):                                                                # screw heads and standoffs, wherever in the slot
        x, y = PLACE[ref][:2]
        rows.append('seg - 3 -1 %g %g %g %g 3.2' % (x - 1, y, x + 1, y))
    with open(os.path.join(work, 'route.in'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out + rows) + '\n')


def finish(work):
    board = pcbnew.LoadBoard(L.PCB)
    bd = L.Board(board)
    left = []
    for k in D.one_hole([[w.replace('~', ' ') for w in ln.split()] for ln in open(os.path.join(work, 'route.out'), encoding='utf-8')]):
        if k[0] == 'track':
            x0, y0, x1, y1 = map(float, k[4:8])
            bd.track(k[1], [(x0, y0), (x1, y1)], float(k[3]), (F, B)[int(k[2])], locked=False)
        elif k[0] == 'via':
            bd.via(k[1], float(k[2]), float(k[3]), float(k[4]), 0.2, locked=False)
        else:
            left.append(k[1])
    n = L.plane_vias(board, {'GND': None})
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    more, bare = D.island_vias(board, bd)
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

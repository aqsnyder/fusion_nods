#!/usr/bin/env python3
"""layout: build main-board.kicad_pcb from the netlist: outline, parts, copper planes, fan-out; then read the router.

usage (from the repository root, KiCad 10):
    python3 hw/main-board/gen/layout.py place           find a place for every small part (90 s), write placed.json
    python3 hw/main-board/gen/layout.py build WORK      place from placed.json, fan out, write WORK/route.in
    hw/main-board/gen/route < WORK/route.in > WORK/route.out          (g++ -O3 -o route route.cpp)
    python3 hw/main-board/gen/layout.py finish WORK     tracks and vias in, zones filled, board saved
    python3 hw/main-board/gen/layout.py names           only the print of the finished board, its copper untouched

Coordinates: millimetres from the board's centre, x to the wearer's right, y to the rear, seen from the top.
"""
import json
import math
import os
import re
import sys
import tempfile
import uuid

import pcbnew

import design
import place as P
import shared

HERE = shared.HERE
L = shared.layout()
MM, mm = pcbnew.FromMM, pcbnew.ToMM
F, B = pcbnew.F_Cu, pcbnew.B_Cu
IN = [pcbnew.In1_Cu + 2 * i for i in range(10)]             # In1.Cu .. In10.Cu
# copper from the top: S1 G2 S3 G4 S5 P6 P7 S8 G9 S10 G11 S12
CU = [F] + IN + [B]
SIG = [F, IN[1], IN[3], IN[6], IN[8], B]
GNDS = [IN[0], IN[2], IN[7], IN[9]]
P6, P7 = IN[4], IN[5]
L.FACE = {}
L.ORIGIN = (150.0, 100.0)
VIA, DRILL = 0.33, 0.15

# ---------------------------------------------------------------- places: ref -> x, y, rotation, side
PLACE = {
    'U1': P.FPGA + (270, 'F'), 'U2': P.DRAM + (180, 'F'),
    'U3': (13.4, 5.75, 180, 'B'), 'U4': (-26.5, 2.6, 0, 'F'), 'U5': (-34.0, -6.3, 0, 'F'),
    'J1': (34.0, 0.6, 0, 'F'), 'J2': (27.4, -9.33, 0, 'B'), 'J3': (-35.6, 3.8, 270, 'F'),
    'J4': P.POD_L + (0, 'B'), 'J5': P.POD_R + (0, 'B'),
    'J6': P.CAM_L + (90, 'B'), 'J7': P.CAM_R + (90, 'B'), 'J8': P.CORE + (90, 'B'),
    'H1': (-27.0, -7.8, 0, 'F'), 'H2': (-19.4, 9.6, 0, 'F'), 'H3': (-19.4, -9.6, 0, 'F'), 'H4': (19.4, 9.6, 0, 'F'),
    'H5': (19.4, -9.6, 0, 'F'), 'H6': (42.8, -1.4, 0, 'F'),
    'H7': (-43.4, -5.0, 0, 'F'),                                # holds the free end, which would bend far in a fall (D-117)
    # the four that feed the FPGA and the memory: outputs towards them, both capacitors at the pins
    'C30': (15.9, 1.2, -90, 'F'), 'C31': (11.4, 2.5, -90, 'F'), 'C32': (13.7, 2.5, -90, 'F'), 'R30': (15.3, -2.5, 90, 'F'),
    'C33': (16.4, -2.5, 90, 'F'), 'R31': (10.7, -1.2, 90, 'F'), 'R32': (10.7, -3.25, 90, 'F'),
    'C40': (15.2, -8.9, 90, 'F'), 'C41': (12.7, -5.3, 0, 'F'), 'R40': (13.5, -6.5, -90, 'B'), 'R41': (10.8, -7.8, 180, 'B'),
    'C52': (19.2, 2.45, -90, 'F'), 'R51': (18.3, -1.2, 90, 'F'), 'C60': (29.7, -10.0, 90, 'F'), 'C61': (23.45, -8.45, 180, 'F'),
    'R61': (26.8, -11.25, 180, 'F'), 'R62': (24.6, -10.6, 90, 'F'), 'TP5': (22.6, 3.9, 0, 'B'), 'U16': (18.8, 4.3, 180, 'B'), 'C93': (-32.7, 3.6, 0, 'B'), 'C110': (8.7, 8.2, 90, 'B'), 'C112': (15.65, -6.4, 0, 'B'), 'C147': (18.85, -6.4, 0, 'B'),
    'U13': (27.4, -1.2, 90, 'F'), 'U17': (12.6, 9.6, 0, 'F'), 'U22': (-11.6, 9.7, 0, 'F'),
    # at the inputs of the load switches U14, U15 and U16, and at the flash
    'C87': (2.05, 9.38, 270, 'F'), 'C88': (-36.78, -7.3, 0, 'B'), 'C89': (20.9, 4.0, 270, 'B'), 'C17': (9.5, 4.5, 270, 'B'),
}
# the converters: centre, turned half round or not
CELLS = {'U7': (13.0, -1.2, 180), 'U8': (12.4, -8.3, 180), 'U9': (20.6, -1.2, 180), 'U10': (26.9, -8.8, 180),
         'U11': (35.4, -4.9, 0), 'U12': (31.8, 7.7, 0), 'U6': (37.0, 7.7, 0)}
for _r, (_x, _y, _a) in CELLS.items():
    PLACE[_r] = (_x, _y, _a, 'F')


def cells():
    """The order in which the converters' parts look for a place, and where each wants to be: the input capacitor over
    the VIN and GND pads, the output capacitors beside VOUT, the setting parts at their pins."""
    out = []
    for k, rail in sorted(enumerate(design.RAILS), key=lambda q: q[1][0] != 'U8'):     # U8 has the least room
        n = 20 + 10 * k
        low = rail[1] in ('+0V95', '+0V85', '+1V8', '+1V1')
        u = rail[0]
        out.append(('C%d' % n, {'1': u + '.1', '2': (u + '.11', 0, -1.4)}, 'F'))
        out.append(('C%d' % (n + 1), {'1': u + '.10', '2': (u + '.11', 0, 1.0 if not low else 0)}, 'F'))
        out.append(('C%d' % (n + 2), {'1': u + '.9'}, 'FB'))
    for k, rail in enumerate(design.RAILS):
        n, u = 20 + 10 * k, rail[0]
        out.append(('R%d' % (n + 1), {'1': u + '.7'}, 'FB'))
        if rail[5]:
            out.append(('R%d' % (n + 2), {'2': u + '.7'}, 'FB'))
        out.append(('R%d' % n, {'1': u + '.4'}, 'FB'))
        out.append(('C%d' % (n + 3), {'1': u + '.5'}, 'FB'))
    return out


# the 0.85 V bulk capacitor stays on the converter's side of the FPGA, so that the rail need not cross the battery's
NORTH = {'C125': (-3.0, -8.0)}


def order(left):
    """ref, {pad: where it wants to be}, sides. A pad that is not named goes to the nearest pad of its net, unless
    that net is a plane."""
    usb = [('U21', {'1': 'J2.B6', '3': 'J2.B7'}, 'BF'), ('U20', {'3': 'U21.6', '5': 'U21.4'}, 'BF')]
    out = usb + cells()
    out += [('C5', {'1': 'U13.1'}, 'F'), ('C6', {'1': 'U13.8'}, 'FB'), ('C3', {'1': 'U13.7'}, 'FB'), ('C4', {'1': 'U13.2'}, 'FB'),
            ('X1', {'3': 'U22.1'}, 'BF'), ('C19', {'1': 'U22.6'}, 'F'), ('C18', {'1': 'X1.4'}, 'BF'),
            ('C17', {'1': 'U3.8'}, 'B'), ('D1', {'1': 'J1.1'}, 'B'),
            ('U23', {'3': 'J1.5', '5': 'J1.6'}, 'FB'), ('R127', {'1': 'U23.3'}, 'FB'), ('R128', {'1': 'U23.5'}, 'FB'),
            ('C90', {'1': 'U4.23'}, 'FB'), ('C91', {'1': 'U4.35'}, 'FB'), ('C92', {'1': 'U4.48'}, 'FB'), ('C94', {'1': 'U4.21'}, 'FB'),
            ('C95', {'1': 'U4.20'}, 'FB'), ('C93', {'1': 'U4.1'}, 'FB'), ('C97', {'1': 'U5.8'}, 'FB'), ('C98', {'1': 'U5.5'}, 'FB'),
            ('FB2', {'2': (4.0, 5.0)}, 'FB'), ('FB3', {'2': (-6.0, -8.5)}, 'FB'), ('FB4', {'2': (-2.0, 8.0)}, 'F')]
    for ref, owner, net in left:
        out.append((ref, {'1': NORTH.get(ref, (owner, net))}, 'FB'))
    out += [('U14', {'6': (5.0, 9.0)}, 'F'), ('U19', {'4': 'U1.B22'}, 'FB'), ('C8', {}, 'FB'), ('C13', {'1': 'U19.5'}, 'FB'), ('C9', {}, 'FB'),
            ('FB1', {}, 'F'), ('C10', {'1': (5.0, 9.0)}, 'FB'), ('U16', {'6': P.pod_pin(P.POD_R, 27)}, 'BF'), ('U15', {'6': P.pod_pin(P.POD_L, 27)}, 'BF'),
            ('C12', {'1': P.pod_pin(P.POD_R, 27)}, 'B'), ('C11', {'1': P.pod_pin(P.POD_L, 27)}, 'B'), ('C15', {'1': 'J6.10'}, 'B'), ('C16', {'1': 'J7.10'}, 'B'),
            ('U18', {'1': 'J2.A4'}, 'BF'), ('C14', {'1': 'J8.11'}, 'FB'), ('C1', {'1': 'U20.9'}, 'FB')]
    out += [(r, {}, 'FB') for r in ('R105', 'R106', 'R107', 'R108', 'R100', 'R101', 'R102', 'R103', 'R104', 'R118', 'R119', 'R4', 'R5',
                                    'R6', 'C2', 'C96', 'R120', 'D2', 'R1', 'R2', 'R8', 'R9', 'C7', 'R10', 'R11', 'R121', 'R122', 'R109',
                                    'R110', 'R111', 'R112', 'R113', 'R114', 'R115', 'R116', 'R3', 'R7', 'R12', 'R13', 'R14', 'R15',
                                    'R16', 'R17', 'R18')]
    for r, side, k in (('R123', 'L', 30), ('R124', 'L', 29), ('R125', 'R', 30), ('R126', 'R', 29)):
        out.append((r, {'2': P.pod_pin(P.POD_L if side == 'L' else P.POD_R, k)}, 'FB'))
    for i, (x, y, s) in enumerate(((-44.5, 5.5, 'F'), (40.0, 10.5, 'F'), (31.0, -10.8, 'F'), (-44.5, 5.5, 'B'), (40.0, 10.5, 'B'), (-31.0, -10.8, 'B')), 1):
        out.append(('FID%d' % i, {'1': (x, y)}, s))
    for i in range(1, len(design.TESTPADS) + 1):
        here = (-42.5, 1.0) if i > 10 else (43.0, -5.5)
        if design.TESTPADS[i - 1] == '+3V3_CORE':               # beside its bead: a pad at the far end would keep copper that +3V3 needs
            here = (9.0, 9.5)
        out.append(('TP%d' % i, {'1': here}, 'B'))
    return out


# The FPGA's quiet supplies have no ground ball beside them, or only one at a corner. Their 1 uF parts stand on the bottom, each at a ball: towards
# the ground ball that is named, or with a ground via of their own in the middle of four balls, half a millimetre from the supply's. The number
# is that direction, 0 to the wearer's right and 90 to the rear. At which ball of a group and which way, is where least signals had to be
# laid anew when it was tried on the finished board (gen/README.md).
QUIET = {'C114': ('G14', 'F14'), 'C115': ('P7', 'P8'), 'C116': ('P15', 'R14'), 'C117': ('H10', 'J11'), 'C126': ('T11', 135),
         'C137': ('H9', 'J9'), 'C138': ('N8', 'M8'), 'C139': ('N15', 'M14'), 'C140': ('H14', 'J13'), 'C141': ('D11', 135),
         'C142': ('B4', 225), 'C143': ('F4', 315), 'C144': ('D15', 225), 'C145': ('D19', 315), 'C146': ('D21', 45),
         'C149': ('N16', 225), 'C150': ('R17', 135), 'C151': ('P4', 225), 'C152': ('N5', 135), 'C154': ('J5', 'J4'),
         'C155': ('G8', 225), 'C156': ('G16', 45), 'C157': ('J17', 45)}


PLANE_NETS = ('GND', '+1V8', '+3V3', '+1V1', '+0V95', '+0V85', '+3V3_FPGA', 'VIN_SYS', '+5V3', '+3V8', 'VBAT', 'VBUS')
GAP = 0.12


class Snug:
    """Finds the nearest free place for a part: courtyards apart, holes and posts free, inside the outline, nothing
    tall in the strip where the pod cables cross."""

    def __init__(self, bd):
        self.bd = bd
        self.boxes = {'F': [], 'B': []}
        self.pads = {}
        self.poly = outline_poly()

    def frame(self, bb):
        return (mm(bb.GetLeft()) - L.ORIGIN[0], mm(bb.GetTop()) - L.ORIGIN[1], mm(bb.GetRight()) - L.ORIGIN[0], mm(bb.GetBottom()) - L.ORIGIN[1])

    def court(self, fp):
        side = pcbnew.F_CrtYd if fp.GetLayer() == F else pcbnew.B_CrtYd
        return self.frame(fp.GetCourtyard(side).BBox())

    def add(self, fp):
        side = 'F' if fp.GetLayer() == F else 'B'
        ref = fp.GetReference()
        if ref.startswith('H'):
            x, y = PLACE[ref][:2]
            for s in 'FB':
                self.boxes[s].append((x - 2.2, y - 2.2, x + 2.2, y + 2.2))
            return
        self.boxes[side].append(self.court(fp))
        for p in fp.Pads():
            b = self.frame(p.GetBoundingBox())
            if p.HasHole():
                self.boxes['B' if side == 'F' else 'F'].append((b[0] - 0.2, b[1] - 0.2, b[2] + 0.2, b[3] + 0.2))
            c = p.GetPosition()
            if p.GetNetname():
                self.pads.setdefault(p.GetNetname(), []).append((mm(c.x) - L.ORIGIN[0], mm(c.y) - L.ORIGIN[1], ref, p.GetNumber()))

    def inside(self, b):
        n = len(self.poly)
        for px, py in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])):
            if not L._inside(px, py, self.poly):
                return False
        for i in range(n):
            (ax, ay), (bx, by) = self.poly[i], self.poly[(i + 1) % n]
            for px, py in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])):
                if L._seg_dist(px, py, ax, ay, bx, by) < 0.12:
                    return False
        return True

    def goals(self, fp, want):
        out = []
        for p in fp.Pads():
            num, net = p.GetNumber(), p.GetNetname()
            w = want.get(num)
            if w is None:
                if want or net in PLANE_NETS or net not in self.pads:
                    continue
                out.append((num, [q[:2] for q in self.pads[net]], 1.0))
            elif isinstance(w, str):
                out.append((num, [self.bd.pad_at(w)], 3.0))
            elif isinstance(w[0], str) and len(w) == 3:
                q = self.bd.pad_at(w[0])
                out.append((num, [(q[0] + w[1], q[1] + w[2])], 1.0))
            elif isinstance(w[0], str):
                out.append((num, [q[:2] for q in self.pads[w[1]] if q[2] == w[0]], 1.0))
            else:
                out.append((num, [w], 1.0))
        if not out:                                    # a fiducial: its bare pad
            out = [(p.GetNumber(), [want['1']], 1.0) for p in list(fp.Pads())[:1]]
        return out

    def stay(self, ref, at):
        """Leave a part where it was, if that still works."""
        if not at:
            return False
        fp = self.bd.fps[ref]
        L.place(fp, *at)
        bb = self.court(fp)
        if any(hits(bb, o, GAP - 0.02) for o in self.boxes[at[3]]) or not self.inside(bb):
            return False
        self.add(fp)
        return True

    def put(self, ref, want, sides, RING=14):
        fp = self.bd.fps[ref]
        goals = self.goals(fp, want)
        assert goals, 'no goal for ' + ref
        tall = ref.startswith(('U', 'X', 'D', 'C')) and '0402' not in fp.GetFPIDAsString() and '0603' not in fp.GetFPIDAsString() \
            and '0201' not in fp.GetFPIDAsString() and 'SC-70' not in fp.GetFPIDAsString()
        if len(goals) == 1 and len(goals[0][1]) == 1:
            c0 = goals[0][1][0]
        else:
            pts = [min(g[1], key=lambda q: math.hypot(q[0] - goals[0][1][0][0], q[1] - goals[0][1][0][1])) for g in goals]
            c0 = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
        cand = []
        for side in sides:
            for a in (0, 90, 180, 270):
                L.place(fp, 0, 0, a, side)
                box = self.court(fp)
                rel = {p.GetNumber(): self.bd.pad_at(ref + '.' + p.GetNumber()) for p in fp.Pads()}
                seen = set()
                for num, qs, w in goals:
                    for q in qs[:4]:
                        sx, sy = q[0] - rel[num][0], q[1] - rel[num][1]
                        for i in range(-RING, RING + 1):
                            for j in range(-RING, RING + 1):
                                seen.add((round(sx + 0.2 * i, 1), round(sy + 0.2 * j, 1)))
                extra = 0.0 if side == sides[0] else 0.3
                gs = [(rel[n][0], rel[n][1], qs, w) for n, qs, w in goals]
                for x, y in seen:
                    cost = extra + sum(w * min(math.hypot(x + rx - qx, y + ry - qy) for qx, qy in qs) for rx, ry, qs, w in gs)
                    cand.append((cost, x, y, a, side, box))
        cand.sort(key=lambda c: c[:4])
        best = None
        for c in cand:
            cost, x, y, a, side, box = c
            bb = (box[0] + x, box[1] + y, box[2] + x, box[3] + y)
            if any(hits(bb, o, GAP) for o in self.boxes[side]):
                continue
            if side == 'B' and tall and bb[1] < 6.5 and bb[3] > 1.5 and bb[0] < 29.0:
                continue
            if self.inside(bb):
                best = c
                break
        if best is None and RING < 80:
            return self.put(ref, want, sides, RING * 3 if RING < 40 else 90)
        if best is None:
            print('NO PLACE for', ref)
            return
        L.place(fp, best[1], best[2], best[3], best[4])
        self.add(fp)
        reach = best[0] / sum(g[2] for g in goals)
        if reach > 3.5 and not ref.startswith(('TP', 'FID')):
            print('  %s far from its pins: %.1f' % (ref, reach))


def put_at(fp, x, y, a, side):
    if (fp.GetLayer() == F) != (side == 'F'):
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetPosition(L.V(x, y))
    fp.SetOrientationDegrees(a)


L.place = put_at


def rot(v, a):
    a = math.radians(a)
    return v[0] * math.cos(a) + v[1] * math.sin(a), -v[0] * math.sin(a) + v[1] * math.cos(a)


def hits(a, b, gap=0.0):
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def quiet(bd):
    """The parts of QUIET in their places. Returns the room that each takes: middle, half its length and width, direction."""
    out = []
    for ref, (ball, way) in QUIET.items():
        x, y = bd.pad_at('U1.' + ball)
        start = -0.1                                              # from the ball to the middle of the supply pad
        if isinstance(way, str):
            gx, gy = bd.pad_at('U1.' + way)
            way, start = math.degrees(math.atan2(gy - y, gx - x)), math.hypot(gx - x, gy - y) / 2 - 0.32
        c, s = math.cos(math.radians(way)), math.sin(math.radians(way))
        mx, my, near = x + (start + 0.32) * c, y + (start + 0.32) * s, []
        for a in range(round(way) % 90, 360, 90):
            L.place(bd.fps[ref], mx, my, a, 'B')
            near.append((math.dist(bd.pad_at(ref + '.1'), (x + start * c, y + start * s)), a))
        L.place(bd.fps[ref], mx, my, min(near)[1], 'B')
        new = mx, my, 0.7, 0.35, way
        assert not any(over(new, t) for t in out), ref + ' stands on another part of QUIET'
        out.append(new)
    return out


def over(p, q):
    """Two rectangles, each as middle, half its length and width, and direction: do they lie over each other?"""
    axes = [(math.cos(math.radians(r[4] + t)), math.sin(math.radians(r[4] + t))) for r in (p, q) for t in (0, 90)]
    for ax, ay in axes:
        reach = sum(abs(h * (math.cos(math.radians(r[4] + t)) * ax + math.sin(math.radians(r[4] + t)) * ay))
                    for r in (p, q) for t, h in ((0, r[2]), (90, r[3])))
        if abs((p[0] - q[0]) * ax + (p[1] - q[1]) * ay) > reach - 1e-6:
            return False
    return True


def decouple(bd, comps):
    """Put the 1 uF 0201 parts on the bottom: those of QUIET first, the others between a supply ball and its ground neighbour. Returns
    the ones that found no such pair, for the free places round the chip."""
    n, left = 100, []
    turned = quiet(bd)
    own = [bd.pad_at(ref + '.2') for ref, (_, way) in QUIET.items() if not isinstance(way, str)]      # their ground vias
    taken = []
    for ref, fp in bd.fps.items():
        if fp.GetLayer() == B and ref in PLACE:
            bb = fp.GetCourtyard(pcbnew.B_CrtYd).BBox()
            taken.append((mm(bb.GetLeft()) - L.ORIGIN[0], mm(bb.GetTop()) - L.ORIGIN[1], mm(bb.GetRight()) - L.ORIGIN[0], mm(bb.GetBottom()) - L.ORIGIN[1]))
    balls = {}
    for chip in ('U1', 'U2'):
        for p in bd.fps[chip].Pads():
            x, y = bd.pad_at('%s.%s' % (chip, p.GetNumber()))
            balls.setdefault(chip, []).append((x, y, p.GetNetname()))
    wants = []
    for owner, net, small, big in design.DECOUPLE:
        wants.append((owner, net, ['C%d' % i for i in range(n, n + small)], ['C%d' % i for i in range(n + small, n + small + big)]))
        n += small + big
        DECOUPLED.update(wants[-1][2])
    wants.sort(key=lambda w: sum(1 for b in balls[w[0]] if b[2] == w[1]))          # rails with few balls choose first
    for owner, net, small, big in wants:
        pairs = []
        for x, y, nn in balls[owner]:
            if nn != net:
                continue
            for gx, gy, g in balls[owner]:
                if g == 'GND' and math.hypot(gx - x, gy - y) < 0.85:
                    pairs.append((x, y, gx, gy))
        chosen = []
        for ref in small:
            if ref in QUIET:
                continue
            best = None
            for x, y, gx, gy in pairs:
                cx, cy = (x + gx) / 2, (y + gy) / 2
                horiz = abs(gy - y) < 0.01
                hx, hy = (0.7, 0.35) if horiz else (0.35, 0.7)
                box = (cx - hx, cy - hy, cx + hx, cy + hy)
                if any(hits(box, t) for t in taken) or any(over((cx, cy, hx, hy, 0), t) for t in turned):
                    continue
                # its pads must clear every other ball's via
                ok = True
                for s_, pn in ((-1, net), (1, 'GND')):
                    ux, uy = (gx - x) / math.hypot(gx - x, gy - y), (gy - y) / math.hypot(gx - x, gy - y)
                    px, py = cx + s_ * 0.32 * ux, cy + s_ * 0.32 * uy
                    wx, wy = (0.23, 0.2) if horiz else (0.2, 0.23)
                    for bx, by, bn in balls[owner]:
                        if bn != pn and math.hypot(max(abs(bx - px) - wx, 0), max(abs(by - py) - wy, 0)) < 0.175 + 0.1:
                            ok = False
                    if pn != 'GND' and any(math.hypot(max(abs(bx - px) - wx, 0), max(abs(by - py) - wy, 0)) < 0.175 + 0.1 for bx, by in own):
                        ok = False
                if not ok:
                    continue
                spread = min([math.hypot(cx - a, cy - b) for a, b in chosen] or [9])
                if best is None or spread > best[0] + 1e-6:
                    best = (spread, cx, cy, box, x, y, gx, gy)
            if best is None:
                left.append((ref, owner, net))
                continue
            _, cx, cy, box, x, y, gx, gy = best
            taken.append(box)
            chosen.append((cx, cy))
            fp = bd.fps[ref]
            L.place(fp, cx, cy, 0 if abs(gy - y) < 0.01 else 90, 'B')
            q = bd.pad_at(ref + '.1')
            if math.hypot(q[0] - x, q[1] - y) > 0.3:
                fp.SetOrientationDegrees(fp.GetOrientationDegrees() + 180)
        left += [(r, owner, net) for r in big]
    return left


def outline_pieces():
    """The outline of mechanical/ecad/main-board_outline.dxf: lines as two points, arcs as three."""
    ecad = os.path.join(shared.HW, '..', 'mechanical', 'ecad', 'main-board_outline.dxf')
    t = [x.strip() for x in open(ecad).read().split('\n')]
    pairs = list(zip(t[0::2], t[1::2]))
    ents, cur = [], None
    for code, val in pairs:
        if code == '0':
            cur = {'t': val}
            ents.append(cur)
        elif cur is not None:
            cur.setdefault(code, val)
    out = []
    for e in ents:
        if e['t'] == 'LINE' and e.get('8', '').lower().startswith('edge'):
            a, b = (float(e['10']), -float(e['20'])), (float(e['11']), -float(e['21']))
            out.append([a, b])
        elif e['t'] == 'ARC':
            cx, cy, r, a0, a1 = (float(e[k]) for k in ('10', '20', '40', '50', '51'))
            if a1 < a0:
                a1 += 360
            out.append([(cx + r * math.cos(math.radians(a)), -(cy + r * math.sin(math.radians(a)))) for a in (a0, (a0 + a1) / 2, a1)])
    assert len(out) > 10, 'outline not read: %d pieces' % len(out)
    return out


def outline_poly():
    """The outline as one closed polygon, arcs as two chords."""
    left = [list(p) for p in outline_pieces()]
    path = left.pop(0)
    while left:
        for i, p in enumerate(left):
            for q in (p, p[::-1]):
                if math.hypot(q[0][0] - path[-1][0], q[0][1] - path[-1][1]) < 0.01:
                    path += q[1:]
                    left.pop(i)
                    break
            else:
                continue
            break
        else:
            raise SystemExit('the outline does not close')
    return path[:-1]


def outline(bd):
    for p in outline_pieces():
        if len(p) == 2:
            bd.line(p[0][0], p[0][1], p[1][0], p[1][1], pcbnew.Edge_Cuts, 0.05)
            continue
        s = pcbnew.PCB_SHAPE(bd.b)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(*[L.V(*q) for q in p])
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.05))
        bd.b.Add(s)


def fresh_board():
    lines = open(L.TEMPLATE, encoding='utf-8').read().split('\n')
    for head in ('gr_rect', 'gr_text'):
        lines = L.drop_block(lines, head)
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip() == '(0 "F.Cu" signal)':
            out.append(ln)
            for k in range(1, 11):
                kind = 'signal' if CU[k] in SIG else 'power'
                out.append('\t\t(%d "In%d.Cu" %s)' % (2 + 2 * k, k, kind))
        else:
            out.append(ln)
        i += 1
    with open(L.PCB, 'w', encoding='utf-8', newline='\n') as f:
        f.write(L.stackups.put('\n'.join(out), L.NAME))



def place_all(keep=None):
    comps = L.read_netlist()
    libs = L.lib_table()
    fresh_board()
    board = pcbnew.LoadBoard(L.PCB)
    assert board.GetCopperLayerCount() == 12
    bd = L.Board(board)
    for ref, c in sorted(comps.items()):
        if not c['board'] or not c['footprint']:
            continue
        lib, name = c['footprint'].split(':')
        if 'IPEX' in name and not os.path.exists(os.path.join(libs[lib], name + '.kicad_mod')):
            continue
        fp = L.make_footprint(bd, c, libs)
        board.Add(fp)
        bd.fps[ref] = fp
    for ref, (x, y, r, side) in PLACE.items():
        if ref in bd.fps:
            L.place(bd.fps[ref], x, y, r, side)
    left = decouple(bd, comps)
    snug = Snug(bd)
    late = {r for r, _, _ in left} - set(PLACE)
    for ref, fp in bd.fps.items():
        if ref in PLACE or (ref in DECOUPLED and ref not in late):
            snug.add(fp)
    for ref, at in (('J4', P.POD_L), ('J5', P.POD_R)):           # the space kept for the pod plugs
        snug.boxes['B'].append((at[0] - 9.8, at[1] - 4.37, at[0] + 9.8, at[1] + 3.13))
    for at in (P.CAM_L, P.CAM_R, P.CORE):                      # the flex bends behind its connector
        snug.boxes['B'].append((at[0] - 6.5, at[1] + 2.0, at[0] + 6.5, 12.0))
    # the fast pairs leave their connectors to the front and need room to change layer
    for at, lo, hi in ((P.CAM_L, 24, 39), (P.CAM_R, 24, 39), (P.CORE, 7, 38)):
        d = 2.2 if at != P.CORE else 0.9
        snug.boxes['B'].append((P.fh26_pin(at, hi)[0] - 0.3, at[1] - 1.8 - d, P.fh26_pin(at, lo)[0] + 0.3, at[1] - 1.8))
        if at != P.CORE:
            snug.boxes['F'].append((P.fh26_pin(at, hi)[0] - 0.3, at[1] - 3.3, P.fh26_pin(at, lo)[0] + 0.3, at[1] - 1.8))
    for at in (P.POD_L, P.POD_R):
        for s, near in (('B', 3.5), ('F', 4.2)):
            snug.boxes[s].append((P.pod_pin(at, 24)[0] - 0.3, at[1] - 5.3, P.pod_pin(at, 2)[0] + 0.3, at[1] - near))
    for key, far in (('U4.49', 'B'),):                              # no way through a big ground pad for the vias of a part behind it
        b = bd.pad_box(key)
        snug.boxes[far].append((b[0] + 0.2, b[1] + 0.2, b[2] - 0.2, b[3] - 0.2))
    # under the two BGAs only the parts that sit on a ball pair
    snug.boxes['B'] += [(-8.25, -10.85, 9.05, 6.45), (-18.95, -7.1, -9.65, 7.05)]
    todo = [t for t in order(left) if t[0] not in PLACE]
    missing = set(bd.fps) - set(PLACE) - DECOUPLED - {t[0] for t in todo}
    assert not missing, 'nothing places ' + ' '.join(sorted(missing))
    if keep:                                                    # after a small change: only what no longer fits looks again
        todo = [t for t in todo if not snug.stay(t[0], keep.get(t[0]))]
        print('looking for a place again:', ' '.join(t[0] for t in todo))
    for ref, want, sides in todo:
        snug.put(ref, want, sides)
    where = {}
    for ref, fp in sorted(bd.fps.items()):
        c = fp.GetPosition()
        where[ref] = [round(mm(c.x) - L.ORIGIN[0], 4), round(mm(c.y) - L.ORIGIN[1], 4), round(fp.GetOrientationDegrees(), 1),
                      'F' if fp.GetLayer() == F else 'B']
    with open(PLACED, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{\n' + ',\n'.join('"%s": %s' % (k, json.dumps(v)) for k, v in where.items()) + '\n}\n')
    outline(bd)
    return bd, comps


DECOUPLED = set()
PLACED = os.path.join(HERE, 'placed.json')


def print_again():
    """Does the finished board's print again. Only the lines of its words and of names that move change in the file: saved by KiCad
    as a whole, all its tracks would stand in another order."""
    import routing
    bd = L.Board(pcbnew.LoadBoard(L.PCB))
    routing.names(bd)
    for t in bd.b.GetDrawings():
        if t.GetClass() == 'PCB_TEXT':                          # the same names that L.name_uuids gives
            p = t.GetPosition()
            t.SetUuid(pcbnew.KIID(str(uuid.uuid5(L.UUID_NS, 'text|%s|%d,%d|%s#1' % (t.GetLayerName(), p.x, p.y, t.GetText())))))
    word, name = r'\n\t\(gr_text .*?\n\t\)', r'\n\t\t\(property "Reference" "%s".*?\n\t\t\)'
    with tempfile.TemporaryDirectory() as d:
        pcbnew.SaveBoard(os.path.join(d, 'new.kicad_pcb'), bd.b, True)
        new = open(os.path.join(d, 'new.kicad_pcb'), encoding='utf-8').read()
    text = re.sub(word, '', open(L.PCB, encoding='utf-8').read(), flags=re.S)
    i = min(text.index('\n\t(' + k) for k in ('segment', 'via', 'zone', 'arc') if '\n\t(' + k in text)
    text = text[:i] + ''.join(sorted(re.findall(word, new, re.S))) + text[i:]
    number = re.compile(r'-?\d+\.?\d*')
    moved = []
    for fp in bd.b.GetFootprints():
        a, b = (re.search(name % re.escape(fp.GetReference()), t, re.S) for t in (text, new))
        same = number.sub('#', a.group()) == number.sub('#', b.group())
        if not same or any(abs(float(p) - float(q)) > 0.002 for p, q in zip(number.findall(a.group()), number.findall(b.group()))):
            text = text[:a.start()] + b.group() + text[a.end():]
            moved.append(fp.GetReference())
    with open(L.PCB, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('names that moved: ' + (' '.join(moved) or 'none'))


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('place', 'build', 'power', 'finish', 'names'):
        raise SystemExit(__doc__)
    if sys.argv[1] == 'place':
        bd, comps = place_all(json.load(open(PLACED)) if sys.argv[2:] == ['keep'] else None)
        pcbnew.SaveBoard(L.PCB, bd.b)
    elif sys.argv[1] == 'names':
        print_again()
    else:
        import routing
        getattr(routing, sys.argv[1])(sys.argv[2])


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""layout: build the thermal flex's board from the schematic, with KiCad's Python (pcbnew).

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew):
    python3 hw/thermal-flex/gen/layout.py

Everything is placed and drawn here, no autorouter. Run it again after a change of the schematic or of a table below.

Frame: see flexlib.py. The origin is the centre of J1, the core's connector. The flex runs down (+y) to the tail, whose
tip is at y = TIP. Seen from this face the wearer's right is at the left.

The way through: the core's even pins lie next to the tail and go straight down on the front copper. Its odd pins lie
behind them: each drops to the back copper between the two rows, passes under the even row and comes up again on the
stiffened part, at its own column. Below that the front has all the conductors and the back is one ground plane.
"""
import math
import os
import subprocess
import sys

import pcbnew

import shared
import flexlib as Q
import pins as X

L = shared.layout('thermal-flex')
MM, F, B = pcbnew.FromMM, pcbnew.F_Cu, pcbnew.B_Cu
col = Q.col

# ---------------------------------------------------------------- lengths along the flex
# The path in the goggle (goggle.fs, FN-205): down behind the core, forward under it, down through the floor, forward into
# board A's connector. Heights and distances ahead of the eyes of the middle of the flex.
LEGS = (37.2 - 21.325, 53.525 - 42.13, 21.325 - 14.8, 58.2 - 53.525)
TIP, BENDS = Q.fold(LEGS)                   # from the core connector's centre to the tip of the tail
STIFF_END = 9.0                             # end of the FR4 stiffener
HEAD = 9.8                                  # half width at the connector
STITCH = (28.9, 29.6)                       # vias between bends 2 and 3
END = TIP - 2.6                             # where the tracks meet the contacts
W_USB = 0.12                                # the core's USB pair, 0.18 mm between the two: 90 ohm on the build in hw/tools/stackups.py
OUTLINE = [(-HEAD, -3.7, .5), (HEAD, -3.7, .5), (HEAD, 3.1, .5), (8.2, 3.1, 1), (6, 5.3, 1), (6, TIP, .2), (-6, TIP, .2),
           (-6, 5.3, 1), (-8.2, 3.1, 1), (-HEAD, 3.1, .5)]

PLACE = {                                   # ref: (x, y, rotation), all on the front
    'J1': (0, 0, 0), 'J2': (0, TIP - shared.TAIL_ORIGIN, 180),
    'C1': (-5.0, 5.75, 180), 'C2': (-5.0, 6.85, 180), 'C3': (-5.0, 7.95, 180),
    'R3': (-2.4, -3.15, 0), 'R4': (-0.4, -3.15, 0), 'R1': (2.0, -3.15, 0), 'R2': (4.0, -3.15, 0),
}


def core(n):
    """Pad n of J1: odd pins on the upper row."""
    return (-7.8 + 0.4 * X.column(n), -1.54 if n % 2 else 1.54)


def via_row(n):
    """Where column n's signal comes up from the back: four rows, so that vias in one row are 1.2 mm apart."""
    return 4.8 + 0.7 * (n % 4)


GROUND_VIAS = {7: 7.6, 21: 7.6, 31: 7.6, 10: 8.3, 33: 8.3}                 # ground columns, first row to the back
UP = {n: via_row(n) for n, s in X.TAIL.items() if s in X.CORE and X.CORE[s] % 2}
VIAS = ([(n, y) for n, y in UP.items()] + [(n, y) for n, y in GROUND_VIAS.items()]
        + [(7, STITCH[0]), (21, STITCH[0]), (31, STITCH[0]), (10, STITCH[1]), (33, STITCH[1])])


def slant(x0, y0, x1):
    """Down-and-across at 45 degrees from (x0, y0) to column x1: the points and the y where it arrives."""
    y1 = y0 + abs(x1 - x0)
    return [(x0, y0), (x1, y1)] if abs(x1 - x0) > 1e-6 else [(x0, y0)], y1


def usb(bd, net, pts, layer=F):
    """One line of the USB pair, columns 8 and 9. Where one of them makes way for a via, both are as narrow as the others: it comes
    within 0.2 mm of its neighbour there, from middle to middle."""
    necks = [(y - 0.3, y + 0.3) for n, y in VIAS if 7 <= n <= 10]
    runs = []
    for a, b in zip(pts, pts[1:]):
        t = sorted({(v - a[1]) / (b[1] - a[1]) for k in necks for v in k if min(a[1], b[1]) + 1e-6 < v < max(a[1], b[1]) - 1e-6})
        way = [a] + [(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q) for q in t] + [b]
        for p, q in zip(way, way[1:]):
            w = Q.W_SIG if any(y0 < (p[1] + q[1]) / 2 < y1 for y0, y1 in necks) else W_USB
            if runs and runs[-1][0] == w:
                runs[-1][1].append(q)
            else:
                runs.append((w, [p, q]))
    for w, way in runs:
        bd.track(net, way, w, layer)


def signals(bd):
    def line(net, pts, layer=F):
        if '/USB_D_' in '/' + net:
            usb(bd, net, pts, layer)
        else:
            bd.track(net, pts, Q.W_SIG, layer)

    for n, s in X.TAIL.items():
        if s not in X.CORE:
            continue
        pin = X.CORE[s]
        net = bd.pad('J2.%d' % n).GetNetname()
        assert net == bd.pad('J1.%d' % pin).GetNetname(), (n, s, net)
        x, y = core(pin)
        if pin % 2 == 0:                                                    # even row: on the front all the way
            pts, ya = slant(x, 2.0, col(n))
            line(net, [(x, y)] + pts + Q.column_track(n, ya, END, VIAS)[1:])
            continue
        yv = -0.55 if (pin // 2) % 2 else 0.10                              # odd row: down, under the even row, up
        line(net, [(x, y), (x, yv)])
        Q.via(bd, net, x, yv)
        pts, ya = slant(x, 1.0, col(n))
        line(net, [(x, yv)] + pts + Q.column_track(n, ya, UP[n], VIAS)[1:], B)
        Q.via(bd, net, col(n), UP[n])
        line(net, Q.column_track(n, UP[n], END, VIAS))


def ground(bd):
    # the core's ground pins: odd ones up to a via above the row, even ones in to a via between the rows
    for n in X.CORE_GND:
        x, y = core(n)
        if n % 2:
            bd.track('GND', [(x, y), (x, -2.35)], 0.2)
            if n not in (3, 7):                                             # too close to 1 and 5: the pour takes them
                Q.via(bd, 'GND', x, -2.35)
        elif n != 10:                                                       # pin 9's line is on the back there
            bd.track('GND', [(x, y), (x, 0.75)], 0.2)
            Q.via(bd, 'GND', x, 0.75)
    for pin, n in ((10, 7), (40, 21), (60, 33)):                            # and three go straight down as well
        pts, ya = slant(core(pin)[0], 2.0, col(n))
        bd.track('GND', [core(pin)] + pts, Q.W_SIG)
        Q.ground_track(bd, n, ya, END, VIAS)
    for n in (10, 31):
        Q.ground_track(bd, n, GROUND_VIAS[n], END, VIAS)
    for n, y in GROUND_VIAS.items():
        Q.via(bd, 'GND', col(n), y)
    for n, y in VIAS[-5:]:
        Q.via(bd, 'GND', col(n), y)
    for n in (1, 39):                                                       # the outer columns, from the pour at the head
        bd.track('GND', [(col(n), 8.0), (col(n), END)], 0.2)
    for x, y in ((-5.5, 6.3), (-5.5, 7.4), (-5.5, 5.2), (-6.9, 3.6), (-8.35, -1.2), (-8.35, 0), (-8.35, 1.2), (6.4, 4.3)):
        Q.via(bd, 'GND', x, y)
    # front: round the connector's three free sides and down both edges to columns 1 and 39
    z = bd.zone('GND', F, [(-9.55, -3.45), (9.55, -3.45), (9.55, 2.85), (8.1, 2.85), (5.85, 5.1), (5.85, 8.7), (5.5, 8.7),
                           (5.5, 4.4), (8.0, 1.9), (8.0, -2.05), (-8.0, -2.05), (-8.0, 1.9), (-5.15, 4.7), (-5.15, 8.7),
                           (-5.85, 8.7), (-5.85, 5.1), (-8.1, 2.85), (-9.55, 2.85)], 0, 'GND, head', 0.15, 0.15, solid=False)
    z.SetThermalReliefGap(MM(0.15))
    z.SetThermalReliefSpokeWidth(MM(0.25))
    # back: everything
    e = TIP - Q.GROUND_END
    bd.zone('GND', B, [(-9.55, -3.45), (9.55, -3.45), (9.55, 2.85), (8.1, 2.85), (5.8, 5.15), (5.8, e), (-5.8, e),
                       (-5.8, 5.15), (-8.1, 2.85), (-9.55, 2.85)], 0, 'GND plane', 0.12, 0.12)


def supply(bd):
    net = X.SUPPLY
    for n in X.CORE_3V3:
        x, y = core(n)
        bd.track(net, [(x, y), (x, 2.2)], 0.2)
    bd.zone(net, F, [(-7.95, 2.0), (-6.5, 2.0), (-6.5, 2.05), (-4.2, 4.35), (-4.2, TIP - 2.45), (-5.5, TIP - 2.45), (-5.5, 9.1),
                     (-4.95, 8.55), (-4.95, 5.15), (-5.5, 4.6), (-7.95, 2.15)], 1, '3V3 to the tail', 0.15, 0.15)
    # a thread of it round the connector's end on the back, to the two pull-ups at the top
    Q.via(bd, net, -7.2, 2.4)
    bd.track(net, [(-7.2, 2.4), (-8.6, 2.4), (-8.9, 2.1), (-8.9, -2.8), (-8.6, -3.1), (0.8, -3.1)], 0.15, B)
    for x, pad in ((-3.6, 'R3.1'), (0.8, 'R1.1')):
        Q.via(bd, net, x, -3.1)
        bd.track(net, [(x, -3.1), bd.pad_at(pad)], 0.15)


def pull_ups(bd):
    net = bd.pad('J1.33').GetNetname()                                      # UART_SIN: straight up from its pad
    x, y = core(33)
    bd.track(net, [(x, y), (x, -3.15)], Q.W_SIG)
    bd.track(net, [bd.pad_at('R3.2'), bd.pad_at('R4.1')], 0.15)
    net = bd.pad('J1.58').GetNetname()                                      # GPIO2: on the even row, so by the back
    x, y = core(58)
    bd.track(net, [(x, y), (x, 0.1)], Q.W_SIG)
    Q.via(bd, net, x, 0.1)
    bd.track(net, [(x, 0.1), (x, -1.9), (3.0, -2.3)], Q.W_SIG, B)
    Q.via(bd, net, 3.0, -2.3)
    bd.track(net, [(3.0, -2.3), (3.0, -3.15)], 0.15)
    bd.track(net, [bd.pad_at('R1.2'), bd.pad_at('R2.1')], 0.15)


def drawing(bd):
    Q.closed(bd, L, OUTLINE, pcbnew.Edge_Cuts)
    s = [p for p in OUTLINE if p[1] < 6]
    Q.closed(bd, L, s[:5] + [(6, STIFF_END, 0), (-6, STIFF_END, 0)] + s[5:], Q.STIFF)
    bd.text('STIFFENER ON THE BACK: FR4, 0.3 mm', 11.5, 0, Q.STIFF, size=0.8, thick=0.12, justify='left')
    Q.tail_stiffener(bd, L, TIP, up=False)
    Q.bends(bd, BENDS)
    Q.fab_notes(bd, 19.0)
    S = pcbnew.F_SilkS
    bd.text('${BOARD_NAME}', 0, 19.0, S, size=1.0)
    bd.text('REV ${REVISION}', 0, 20.8, S, size=1.0)
    bd.text('fusion_nods', 0, 22.6, S, size=1.0)
    bd.text('BOARD A', 0, 24.5, S, size=1.0)
    bd.text('CORE', 0, 12.0, S, size=1.0)
    bd.text('1', -5.2, 30.9, S, size=0.8)
    bd.text('39', 4.9, 30.9, S, size=0.8)


def main():
    comps = L.read_netlist()
    libs = L.lib_table()
    Q.project_settings(L)
    board = Q.fresh_board(L)
    bd = L.Board(board)
    for ref, c in sorted(comps.items()):
        fp = L.make_footprint(bd, c, libs)
        board.Add(fp)
        bd.fps[ref] = fp
        x, y, rot = PLACE[ref]
        L.place(fp, x, y, rot, 'F')
        L.in_position_file(fp)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
    signals(bd)
    ground(bd)
    supply(bd)
    pull_ups(bd)
    drawing(bd)
    L.name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    L.check_contacts(board, 'J1')
    pcbnew.SaveBoard(L.PCB, board)
    print('%d footprints, %d tracks and vias, board saved' % (len(bd.fps), len(list(board.GetTracks()))))


if __name__ == '__main__':
    main()

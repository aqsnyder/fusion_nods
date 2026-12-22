#!/usr/bin/env python3
"""layout: build the camera flex's board from the schematic, with KiCad's Python (pcbnew).

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew):
    python3 hw/camera-flex/gen/layout.py

Frame: see hw/thermal-flex/gen/flexlib.py. The tip that goes into board B is at y = 0 and points up, the tip that goes into
board A is at y = LENGTH and points down. Column n is contact n on board A and contact 40 - n on board B.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'thermal-flex', 'gen'))
import pcbnew                                                                                             # noqa: E402
import shared                                                                                             # noqa: E402
import flexlib as Q                                                                                       # noqa: E402

L = shared.layout('camera-flex')
F, B, S = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.F_SilkS

# The path in the goggle (goggle.fs, FN-207): down behind board B, forward under the camera, down through the floor, forward
# into board A's connector. Heights and distances ahead of the eyes of the middle of the flex.
LEGS = (25.8 - 21.325, 53.525 - 43.0, 21.325 - 14.8, 58.2 - 53.525)
LENGTH, BENDS = Q.fold(LEGS)
END = 2.6                                   # where the tracks meet the contacts, from a tip
STITCH = (6.3, 12.2, 17.2)                  # ground vias in the flat parts, every second ground 0.7 mm further on


def main():
    comps = L.read_netlist()
    libs = L.lib_table()
    Q.project_settings(L)
    board = Q.fresh_board(L)
    bd = L.Board(board)
    for ref, (y, rot) in (('J1', (shared.TAIL_ORIGIN, 0)), ('J2', (LENGTH - shared.TAIL_ORIGIN, 180))):
        fp = L.make_footprint(bd, comps[ref], libs)
        board.Add(fp)
        bd.fps[ref] = fp
        L.place(fp, 0, y, rot, 'F')
        L.in_position_file(fp)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)

    nets = {n: bd.pad('J2.%d' % n).GetNetname() for n in range(1, Q.WAYS + 1)}
    grounds = [n for n in nets if nets[n].endswith('GND')]
    assert all(nets[n] == bd.pad('J1.%d' % (40 - n)).GetNetname() for n in nets)
    supply = [n for n in nets if nets[n].endswith('VCAM')]
    beside = [supply[0] - 1, supply[-1] + 1]                                    # the supply is wide: no room for vias here
    vias = [(n, y + 0.7 * (i % 2)) for i, n in enumerate(grounds) if n not in beside for y in STITCH]
    for n, net in nets.items():
        if n in grounds:
            Q.ground_track(bd, n, END, LENGTH - END, vias, net, own=True)
        elif n in supply:
            bd.track(net, [(Q.col(n), END), (Q.col(n), LENGTH - END)], Q.W_WIDE)
        else:
            bd.track(net, Q.column_track(n, END, LENGTH - END, vias), Q.W_SIG)
    for y in STITCH:                                                            # and tie them to each other
        bd.track(nets[supply[0]], [(Q.col(supply[0]), y), (Q.col(supply[-1]), y)], Q.W_WIDE)
        for n, k in ((beside[0], -1), (beside[1], 1)):
            bd.track(nets[n], [(Q.col(n), y), (Q.col(n + k), y)], Q.W_WIDE)
    for n, y in vias:
        Q.via(bd, nets[n], max(-5.65, min(5.65, Q.col(n))), y)                 # the outer two keep 0.15 mm to the edge
    a, b, w = Q.GROUND_END, LENGTH - Q.GROUND_END, Q.WIDTH / 2 - 0.2
    bd.zone(nets[1], B, [(-w, a), (w, a), (w, b), (-w, b)], 0, 'GND plane', 0.12, 0.12)

    w = Q.WIDTH / 2
    Q.closed(bd, L, [(-w, 0, .2), (w, 0, .2), (w, LENGTH, .2), (-w, LENGTH, .2)], pcbnew.Edge_Cuts)
    Q.tail_stiffener(bd, L, 0, up=True)
    Q.tail_stiffener(bd, L, LENGTH, up=False)
    Q.bends(bd, BENDS)
    Q.fab_notes(bd, 7.0)
    for text, y in (('BOARD B', 6.2), ('${BOARD_NAME}', 8.4), ('REV ${REVISION}', 10.1), ('fusion_nods', 11.8), ('BOARD A', 17.7)):
        bd.text(text, 0, y, S, size=1.0)
    for text, x, y in (('39', -4.9, 6.2), ('1', 5.2, 6.2), ('1', -5.2, 18.0), ('39', 4.9, 18.0)):
        bd.text(text, x, y, S, size=0.8)
    L.name_uuids(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(L.PCB, board)
    print('%.1f mm long, %d tracks and vias, board saved' % (LENGTH, len(list(board.GetTracks()))))


if __name__ == '__main__':
    main()

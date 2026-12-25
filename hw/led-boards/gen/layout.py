#!/usr/bin/env python3
"""layout: build the infrared light boards from the schematic, with KiCad's Python (pcbnew).

usage (from the repository root, inside the KiCad 10 container or any machine with pcbnew):
    python3 hw/led-boards/gen/layout.py

Millimetres, x to the right and y down, seen on the copper side, which is the side the light leaves. Three outlines in one
file: flood left, flood right, spot. Each board is drawn round its own origin, the middle of its LED.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'thermal-flex', 'gen'))
import pcbnew                                                                                             # noqa: E402
import shared                                                                                             # noqa: E402
import flexlib as Q                                                                                       # noqa: E402

L = shared.layout('led-boards')
F, S = pcbnew.F_Cu, pcbnew.F_SilkS
# Flood (goggle.fs, FN-209): 7.4 wide, 7.9 high, the LED 2.35 mm below the top edge. Spot: 9 mm round, a notch for the wires.
FLOOD = (7.4, 7.9, 2.35)
SPOT_R, NOTCH_W, NOTCH_Y = 4.5, 2.0, 2.4
AT = {'left': (0, 0), 'right': (11, 0), 'spot': (22, 1.6)}
CORE = 1.0
GAP = (0.55, 0.8)               # the anode's copper ends and the cathode's begins, to the right of the LED's middle


def fresh_board():
    """The board file from new-board's: one insulated copper layer on an aluminium core, nothing drawn."""
    lines = open(L.TEMPLATE, encoding='utf-8').read().split('\n')
    for head in ('gr_rect', 'gr_text'):
        lines = L.drop_block(lines, head)
    text = '\n'.join(lines)
    # the stack-up: KiCad knows no insulation on a metal plate, so the plate is the only layer between the two coppers, and
    # led-boards.physics.toml gives the insulation. Both coppers and both masks count in the 1.0 mm
    fr4 = re.search(r'\(thickness 1\.51\)(\s*)\(material "FR4"\)', text)
    text = text[:fr4.start()] + '(thickness %.2f)%s(material "Aluminium")' % (CORE - 0.09, fr4.group(1)) + text[fr4.end():]
    with open(L.PCB, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    board = pcbnew.LoadBoard(L.PCB)
    board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(CORE))
    return board


def project_settings():
    path = os.path.join(L.BOARD_DIR, L.NAME + '.kicad_pro')
    d = json.load(open(path, encoding='utf-8'))
    for c in d['net_settings']['classes']:
        c.update({k: v for k, v in (('clearance', 0.2), ('track_width', 0.8)) if k in c})
    d['text_variables']['DESIGNER'] = 'Aaron Snyder'
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')


def put(bd, comps, libs, ref, x, y, rot=0):
    fp = L.make_footprint(bd, comps[ref], libs)
    bd.b.Add(fp)
    bd.fps[ref] = fp
    L.place(fp, x, y, rot, 'F')
    L.in_position_file(fp)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)


def copper(bd, net, pts, name):
    bd.zone(net, F, pts, 0, name, 0.25, 0.25)


def flood(bd, comps, libs, ox, oy, led, rt, j):
    w, h, up = FLOOD
    x0, x1, y0, y1 = ox - w / 2, ox + w / 2, oy - up, oy - up + h
    put(bd, comps, libs, led, ox, oy)
    put(bd, comps, libs, rt, ox, oy + 2.5, 0)
    for ref, dx in zip(j, (-2.7, 2.7, -0.9, 0.9)):
        put(bd, comps, libs, ref, ox + dx, oy + 4.25)
        for t in bd.fps[ref].GraphicalItems():                      # the names of two neighbours would run into one
            if isinstance(t, pcbnew.PCB_TEXT) and t.GetLayer() == pcbnew.F_Fab:
                t.SetTextSize(pcbnew.VECTOR2I_MM(0.6, 0.6))
                t.SetTextThickness(pcbnew.FromMM(0.1))
    e = 0.35                                                        # copper to the edge
    a, k, t1, t2 = (bd.pad(r + '.1').GetNetname() for r in j)
    copper(bd, a, [(x0 + e, y0 + e), (ox + GAP[0], y0 + e), (ox + GAP[0], oy + 1.95), (ox - 1.0, oy + 1.95), (ox - 1.9, oy + 2.5),
                   (ox - 1.9, y1 - e), (x0 + e, y1 - e)], led + ' anode')
    copper(bd, k, [(x1 - e, y0 + e), (ox + GAP[1], y0 + e), (ox + GAP[1], oy + 1.95), (ox + 1.0, oy + 1.95), (ox + 1.9, oy + 2.5),
                   (ox + 1.9, y1 - e), (x1 - e, y1 - e)], led + ' cathode')
    for net, s, pad in ((t1, -1, j[2]), (t2, 1, j[3])):
        end = next(p.GetPosition() for p in bd.fps[rt].Pads() if p.GetNetname() == net)
        end = (pcbnew.ToMM(end.x) - L.ORIGIN[0], pcbnew.ToMM(end.y) - L.ORIGIN[1])
        bd.track(net, [end, (ox + s * 0.9, oy + 2.92), (ox + s * 0.9, oy + 4.25)], 0.3)
    Q.closed(bd, L, [(x0, y0, .5), (x1, y0, .5), (x1, y1, .5), (x0, y1, .5)], pcbnew.Edge_Cuts)
    for text, dx in (('+', -2.7), ('-', 2.7), ('T', 0)):
        bd.text(text, ox + dx, y1 - 0.5 if text == 'T' else oy + 2.45, S, size=0.8)


def spot(bd, comps, libs, ox, oy, led, j):
    r, nw, ny = SPOT_R, NOTCH_W / 2, NOTCH_Y
    put(bd, comps, libs, led, ox, oy)
    ang = math.radians(50)
    for ref, s in zip(j, (-1, 1)):                                  # long side along the rim
        put(bd, comps, libs, ref, ox + s * 3.55 * math.sin(ang), oy + 3.55 * math.cos(ang), -s * 40)
    a, k = (bd.pad(x + '.1').GetNetname() for x in j)
    rc = r - 0.35

    def rim(a0, a1, n=24):
        """Points of the copper's edge from angle a0 to a1, 0 = straight down, positive to the right."""
        return [(ox + rc * math.sin(math.radians(a0 + (a1 - a0) * i / n)), oy + rc * math.cos(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(n + 1)]
    b = math.degrees(math.asin((nw + 0.35) / rc))
    ta, tk = (math.degrees(math.asin(x / rc)) for x in GAP)         # the anode's copper reaches past the top
    copper(bd, a, rim(-b, -(180 + ta)) + [(ox + GAP[0], oy + 1.8), (ox - 1.0, oy + 1.8), (ox - nw - 0.35, oy + 2.1)], led + ' anode')
    copper(bd, k, rim(b, 180 - tk) + [(ox + GAP[1], oy + 1.8), (ox + 1.0, oy + 1.8), (ox + nw + 0.35, oy + 2.1)], led + ' cathode')
    y = math.sqrt(r * r - nw * nw)
    s = pcbnew.PCB_SHAPE(bd.b)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(L.V(ox + nw, oy + y), L.V(ox, oy - r), L.V(ox - nw, oy + y))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(pcbnew.FromMM(0.1))
    bd.b.Add(s)
    top = oy + ny + nw
    bd.line(ox + nw, oy + y, ox + nw, top, pcbnew.Edge_Cuts, 0.1)
    bd.line(ox - nw, oy + y, ox - nw, top, pcbnew.Edge_Cuts, 0.1)
    s = pcbnew.PCB_SHAPE(bd.b)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(L.V(ox - nw, top), L.V(ox, oy + ny), L.V(ox + nw, top))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(pcbnew.FromMM(0.1))
    bd.b.Add(s)
    for text, dx in (('+', -3.25), ('-', 3.25)):
        bd.text(text, ox + dx, oy - 0.2, S, size=0.8)


def main():
    comps = L.read_netlist()
    libs = L.lib_table()
    project_settings()
    bd = L.Board(fresh_board())
    flood(bd, comps, libs, *AT['left'], 'D1', 'RT1', ('J1', 'J2', 'J3', 'J4'))
    flood(bd, comps, libs, *AT['right'], 'D2', 'RT2', ('J5', 'J6', 'J7', 'J8'))
    spot(bd, comps, libs, *AT['spot'], 'D3', ('J9', 'J10'))
    D = pcbnew.Dwgs_User
    for text, (x, y) in (('FLOOD LEFT', AT['left']), ('FLOOD RIGHT', AT['right']), ('SPOT', AT['spot'])):
        bd.text(text, x, -4.0, D, size=0.8, thick=0.12)
    for i, t in enumerate(('${BOARD_NAME}, REV ${REVISION}, fusion_nods', '1.0 mm ALUMINIUM CORE, 35 um COPPER ON ONE SIDE, BLACK MASK, LEAD-FREE HASL',
                           'LED: CATHODE ON THE RIGHT, THE TWO PACKAGE MARKS TOWARDS THE WIRES')):
        bd.text(t, 11, 9.0 + 1.5 * i, D, size=0.8, thick=0.12)
    L.name_uuids(bd.b)
    pcbnew.ZONE_FILLER(bd.b).Fill(bd.b.Zones())
    pcbnew.SaveBoard(L.PCB, bd.b)
    print('%d footprints, board saved' % len(bd.fps))


if __name__ == '__main__':
    main()

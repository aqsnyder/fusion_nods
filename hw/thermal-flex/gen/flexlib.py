"""flexlib: what the thermal flex and the camera flex have in common: stack-up, outline, tails, tracks past vias.

Frame: millimetres, x to the right and y down as in KiCad, seen on the contact face (front copper). A flex runs along y.
Its 39 columns lie 0.3 mm apart, column 1 at x = -5.7: that is contact 1 of a tail whose tip points down.
"""
import json
import math
import os

import pcbnew

WAYS, PITCH, WIDTH = 39, 0.3, 12.0
W_SIG, W_WIDE = 0.10, 0.20                  # signal tracks; ground tracks away from vias
VIA_D, VIA_H = 0.4, 0.2
JOG = 0.1                                   # how far a track moves aside to pass a via in the next column
STIFF, BENDS = pcbnew.User_1, pcbnew.User_2
F, B = pcbnew.F_Cu, pcbnew.B_Cu
CONTACT = 2.5                               # bare contacts, from the tip
TAIL_STIFF = 3.2                            # polyimide stiffener behind them (Hirose: 3.0 at least, 0.5 past the coverlay)
GROUND_END = 3.0                            # the ground on the back stops this far from the tip
BEND_R = 1.2                                # inside; 8.5 times the thickness, PCBWay asks for 7 to 10 on two layers
THICK = 0.141                               # copper, core and both coverlays
SLACK = 0.5                                 # longer than the path: +-0.2 in each connector, +-0.3 mm in a bend's radius


def col(n):
    return round(-(WAYS - 1) / 2 * PITCH + PITCH * (n - 1), 4)


def fold(legs, slack_leg=1):
    """A path of straight legs with a 90 degree bend at each corner, laid flat: (length, [(start, end) of each bend])."""
    r = BEND_R + THICK / 2
    y, zones = 0, []
    for i, leg in enumerate(legs):
        y += leg - r * (1 if i in (0, len(legs) - 1) else 2) + (SLACK if i == slack_leg else 0)
        if i < len(legs) - 1:
            zones.append((round(y, 2), round(y + math.pi / 2 * r, 2)))
            y += math.pi / 2 * r
    return round(y, 1), zones


# ---------------------------------------------------------------- the empty board
def fresh_board(L):
    """Write the board file anew from new-board's: flex stack-up, no drawing."""
    lines = open(L.TEMPLATE, encoding='utf-8').read().split('\n')
    for head in ('gr_rect', 'gr_text'):
        lines = L.drop_block(lines, head)
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s == '(layer "F.Mask"' and lines[i + 1].strip().startswith('(type'):
            out += [ln, '\t\t\t\t(type "Top Solder Mask")', '\t\t\t\t(color "Yellow")', '\t\t\t\t(thickness 0.0275)',
                    '\t\t\t\t(material "Polyimide coverlay")', '\t\t\t\t(epsilon_r 3.2)', '\t\t\t\t(loss_tangent 0.02)', '\t\t\t)']
            while lines[i].strip() != ')':
                i += 1
        elif s == '(layer "B.Mask"' and lines[i + 1].strip().startswith('(type'):
            out += [ln, '\t\t\t\t(type "Bottom Solder Mask")', '\t\t\t\t(color "Yellow")', '\t\t\t\t(thickness 0.0275)',
                    '\t\t\t\t(material "Polyimide coverlay")', '\t\t\t\t(epsilon_r 3.2)', '\t\t\t\t(loss_tangent 0.02)', '\t\t\t)']
            while lines[i].strip() != ')':
                i += 1
        elif s == '(layer "F.Cu"':
            while lines[i].strip() != '(layer "B.Mask"':
                i += 1
            for name, kind, t in (('F.Cu', 'copper', 0.018), ('dielectric 1', 'core', 0.05), ('B.Cu', 'copper', 0.018)):
                out += ['\t\t\t(layer "%s"' % name, '\t\t\t\t(type "%s")' % kind, '\t\t\t\t(thickness %s)' % t]
                if kind != 'copper':
                    out += ['\t\t\t\t(material "Polyimide")', '\t\t\t\t(epsilon_r 3.3)', '\t\t\t\t(loss_tangent 0.01)']
                out.append('\t\t\t)')
            continue
        else:
            out.append(ln)
        i += 1
    with open(L.PCB, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    board = pcbnew.LoadBoard(L.PCB)
    ls = board.GetEnabledLayers()
    for layer, name in ((STIFF, 'Stiffener.Back'), (BENDS, 'Bends')):
        ls.AddLayer(layer)
    board.SetEnabledLayers(ls)
    board.SetLayerName(STIFF, 'Stiffener.Back')
    board.SetLayerName(BENDS, 'Bends')
    board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(0.141))
    return board


def project_settings(L, designer='Aaron Snyder'):
    """Net classes for 0.1 mm work, and whose board it is. The limits themselves come from hw/fabs (hw/fab.py set)."""
    path = os.path.join(L.BOARD_DIR, L.NAME + '.kicad_pro')
    d = json.load(open(path, encoding='utf-8'))
    for c in d['net_settings']['classes']:
        for key, v in (('clearance', 0.1), ('track_width', W_SIG), ('via_diameter', VIA_D), ('via_drill', VIA_H),
                       ('diff_pair_width', W_SIG), ('diff_pair_gap', 0.2), ('diff_pair_via_gap', 0.2)):
            if key in c:
                c[key] = v
    d['text_variables']['DESIGNER'] = designer
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')


# ---------------------------------------------------------------- outline
def closed(bd, L, pts, layer, width=0.1):
    """A closed line through (x, y, radius) corners."""
    n = len(pts)
    ends = []
    for i in range(n):
        x, y, r = pts[i]
        px, py = pts[i - 1][:2]
        nx, ny = pts[(i + 1) % n][:2]
        a = (px - x, py - y)
        b = (nx - x, ny - y)
        la, lb = math.hypot(*a), math.hypot(*b)
        a, b = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
        if not r:
            ends.append(((x, y), (x, y), None))
            continue
        ang = math.acos(max(-1, min(1, a[0] * b[0] + a[1] * b[1])))
        t = r / math.tan(ang / 2)
        p, q = (x + a[0] * t, y + a[1] * t), (x + b[0] * t, y + b[1] * t)
        m = (a[0] + b[0], a[1] + b[1])
        lm = math.hypot(*m)
        d = r / math.sin(ang / 2) - r
        ends.append((p, q, (x + m[0] / lm * d, y + m[1] / lm * d)))
    for i in range(n):
        p, q, mid = ends[i]
        if mid:
            s = pcbnew.PCB_SHAPE(bd.b)
            s.SetShape(pcbnew.SHAPE_T_ARC)
            s.SetArcGeometry(L.V(*p), L.V(*mid), L.V(*q))
            s.SetLayer(layer)
            s.SetWidth(pcbnew.FromMM(width))
            bd.b.Add(s)
        nxt = ends[(i + 1) % n][0]
        if math.hypot(nxt[0] - q[0], nxt[1] - q[1]) > 1e-6:
            bd.line(q[0], q[1], nxt[0], nxt[1], layer, width)


def bends(bd, zones):
    """Where the flex is curved: two lines each, and what to do between them. Both flexes fold the same way three times."""
    for i, (y0, y1) in enumerate(zones):
        for y in (y0, y1):
            bd.line(-WIDTH / 2 - 1.5, y, WIDTH / 2 + 1.5, y, BENDS, 0.1)
        bd.text('BEND %d: 90 deg %s, R %.1f mm' % (i + 1, 'away from this face' if i % 2 else 'toward this face', BEND_R),
                WIDTH / 2 + 2.0, (y0 + y1) / 2, BENDS, size=0.8, thick=0.12, justify='left')


def fab_notes(bd, y):
    for i, t in enumerate(('2 LAYER FLEX: 18 um COPPER, 50 um POLYIMIDE CORE,', 'COVERLAY 12.5 + 15 um ON BOTH FACES, ENIG',
                           'TAIL 12.0 mm +-0.05 WIDE, LASER CUT', 'SEEN ON THE FACE WITH THE CONTACTS')):
        bd.text(t, 8.0, y + 1.4 * i, pcbnew.Dwgs_User, size=0.8, thick=0.12, justify='left')


def tail_stiffener(bd, L, tip, up):
    """Polyimide behind the contacts of a tail whose tip is at y = tip; up: the tip points up."""
    s = 1 if up else -1
    closed(bd, L, [(-WIDTH / 2, tip + s * TAIL_STIFF, 0), (WIDTH / 2, tip + s * TAIL_STIFF, 0), (WIDTH / 2, tip, .2),
                   (-WIDTH / 2, tip, .2)], STIFF)
    bd.text('STIFFENER ON THE BACK: POLYIMIDE, 0.20 mm +-0.03 WITH THE FLEX', 8.0, tip + s * 1.0, STIFF, size=0.8, thick=0.12,
            justify='left')


# ---------------------------------------------------------------- tracks
def column_track(n, y0, y1, vias):
    """The way down column n from y0 to y1 past vias {(column, y)} in the next columns: [(x, y)]."""
    x = col(n)
    pts = [(x, y0)]
    for c, y in sorted(vias, key=lambda v: v[1]):
        if abs(c - n) == 1 and y0 + 0.31 < y < y1 - 0.31:
            d = -JOG if c > n else JOG
            pts += [(x, y - 0.3), (x + d, y - 0.2), (x + d, y + 0.2), (x, y + 0.3)]
    pts.append((x, y1))
    return pts


def ground_track(bd, n, y0, y1, vias, net='GND', own=False):
    """A ground column: 0.2 mm wide, 0.1 mm beside vias, where the next track may have moved over to make room for one.
    own: the vias are ground themselves, so this column stays straight."""
    x = col(n)
    thin = []                                               # stretches beside vias, joined where they meet
    for y in sorted({y for c, y in vias if abs(c - n) <= 2 and y0 - 0.5 < y < y1 + 0.5}):
        if thin and y - 0.5 <= thin[-1][1]:
            thin[-1][1] = y + 0.5
        else:
            thin.append([y - 0.5, y + 0.5])
    y = y0
    for a, b in thin:
        a, b = max(y0, a), min(y1, b)
        if a > y + 1e-3:
            bd.track(net, [(x, y), (x, a)], W_WIDE)
        bd.track(net, column_track(n, a, b, () if own else vias), W_SIG)
        y = b
    if y < y1 - 1e-3:
        bd.track(net, [(x, y), (x, y1)], W_WIDE)


def via(bd, net, x, y):
    return bd.via(net, x, y, VIA_D, VIA_H)

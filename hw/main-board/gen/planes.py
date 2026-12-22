"""planes: ground on four layers, the supplies on the two middle ones, and local copper round the converters.

The router joins the vias of every supply on the middle layers with a thin track. Each track then grows until it meets
its neighbour, so that the layers are filled and every supply stays in one piece."""
import math
import os
import sys
from collections import deque

import pcbnew

Y = sys.modules['__main__']
L, F, B = Y.L, Y.F, Y.B
STEP = 0.1
X0, Y0, NX, NY = -46.6, -12.2, 932, 244
MM = Y.MM
LOCAL = 1.2                                                 # how far supply copper spreads on the outer layers


def cell(x, y):
    return int((x - X0) / STEP), int((y - Y0) / STEP)


def draw(lab, who, x0, y0, x1, y1, r):
    """Label the cells within r of a line, unless they are taken."""
    a, b = cell(min(x0, x1) - r, min(y0, y1) - r)
    c, d = cell(max(x0, x1) + r, max(y0, y1) + r)
    for j in range(max(b, 0), min(d + 1, NY)):
        for i in range(max(a, 0), min(c + 1, NX)):
            if lab[j][i] is None and L._seg_dist(X0 + (i + 0.5) * STEP, Y0 + (j + 0.5) * STEP, x0, y0, x1, y1) <= r:
                lab[j][i] = who


def grow(lab, blocked, limit):
    q = deque((i, j, 0) for j in range(NY) for i in range(NX) if lab[j][i] is not None and lab[j][i] not in blocked)
    while q:
        i, j, n = q.popleft()
        if n >= limit:
            continue
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < NX and 0 <= b < NY and lab[b][a] is None:
                lab[b][a] = lab[j][i]
                q.append((a, b, n + 1))


def zones(bd, lab, layer, nets, first, clearance):
    for k, net in enumerate(sorted(nets)):
        ps = pcbnew.SHAPE_POLY_SET()
        for j in range(NY):
            i = 0
            while i < NX:
                if lab[j][i] != net:
                    i += 1
                    continue
                e = i
                while e < NX and lab[j][e] == net:
                    e += 1
                ps.NewOutline()
                for cx, cy in ((i, j), (e, j), (e, j + 1), (i, j + 1)):
                    ps.Append(L.V(X0 + cx * STEP, Y0 + cy * STEP))
                i = e
        ps.Simplify()
        for o in range(ps.OutlineCount()):
            if abs(ps.Outline(o).Area()) < MM(1) * MM(1) * 0.3:
                continue
            z = pcbnew.ZONE(bd.b)
            z.SetLayer(layer)
            z.SetNet(bd.net(net))
            z.SetZoneName('%s %s %d' % (net, bd.b.GetLayerName(layer), o))
            z.SetAssignedPriority(first + k * 40 + min(o, 39))
            z.SetMinThickness(MM(0.15))
            z.SetLocalClearance(MM(clearance))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            one = z.Outline()
            one.NewOutline()
            line = ps.Outline(o)
            for p in range(line.PointCount()):
                one.Append(line.CPoint(p))
            for h in range(ps.HoleCount(o)):
                hole = ps.Hole(o, h)
                if abs(hole.Area()) < MM(1) * MM(1) * 0.2:
                    continue
                one.NewHole()
                for p in range(hole.PointCount()):
                    one.Append(hole.CPoint(p).x, hole.CPoint(p).y, -1, one.HoleCount(0) - 1)
            bd.b.Add(z)


def ground(bd, layer):
    poly = Y.outline_poly()
    z = bd.zone('GND', layer, poly, 0, 'ground ' + bd.b.GetLayerName(layer), 0.12, 0.1)
    z.SetLocalClearance(MM(0.12 if layer in (F, B) else 0.1))


def pour(bd, work, vias, tracks):
    import routing as R
    for layer in Y.GNDS + [F, B]:
        ground(bd, layer)
    middle = {0: Y.P6, 1: Y.P7}
    labs = {k: [[None] * NX for _ in range(NY)] for k in middle}
    left = []
    for ln in open(os.path.join(work, 'power.out')):
        f = ln.split()
        if f[0] == 'open':
            left.append(f[1])
        elif f[0] == 'track':
            k, v = int(f[2]), [float(q) for q in f[3:]]
            bd.track(f[1], [(v[0], v[1]), (v[2], v[3])], 0.198, middle[k])     # a hair under the router's 0.2, for its rounding
            draw(labs[k], f[1], *v, 0.1)
    if left:
        print('supplies in pieces: ' + ' '.join(left))
    for net, k, x0, y0, x1, y1 in R.BAND:
        (a, b), (c, d) = cell(x0, y0), cell(x1, y1)
        for j in range(b, d):
            for i in range(a, c):
                labs[k][j][i] = labs[k][j][i] or net
    for k, layer in middle.items():
        nets = {q for row in labs[k] for q in row if q}
        grow(labs[k], (), 10 ** 6)
        zones(bd, labs[k], layer, nets, 100, 0.12)
    # ---- the outer layers: supply pads outside the two BGAs spread a little; everything else stands in their way
    for layer, bit in ((F, R.TOP), (B, R.BOT)):
        lab = [[None] * NX for _ in range(NY)]
        nets = set()
        for ref, num, net, mask, box, rnd, hole in R.pad_list(bd):
            if not mask & bit:
                continue
            good = net in R.PLANES and net != 'GND' and not rnd and (box[2] - box[0]) * (box[3] - box[1]) > 0.15 and not ref.startswith(('J', 'TP'))
            if good:
                nets.add(net)
            x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            w, h = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
            for a in range(int(w * 2 / STEP) + 1):
                for b in range(int(h * 2 / STEP) + 1):
                    i, j = cell(x - w + a * STEP, y - h + b * STEP)
                    if 0 <= i < NX and 0 <= j < NY:
                        lab[j][i] = net if good else '#'
        for net, k, pts, w in tracks:
            if Y.SIG[k] == layer and net not in nets:
                for a, b in zip(pts, pts[1:]):
                    draw(lab, '#', a[0], a[1], b[0], b[1], w / 2 + 0.05)
        grow(lab, ('#',), int(LOCAL / STEP))
        zones(bd, lab, layer, nets, 1000, 0.12)

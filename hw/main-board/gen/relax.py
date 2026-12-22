"""Moves tracks by a few micrometres where the router's grid left them a little too near to something.

The router works on a 0.05 mm grid: two lines side by side at 45 degrees are 0.177 mm apart, where 0.18 mm is wanted. Each corner
that isn't in a via or pad may move by LIMIT at most, until every track has its distance.
"""
import math

LIMIT = 0.03
ROUNDS = 200
SLACK = 0.0006


def nearest(a, b, c, d):
    """Distance between segments a-b and c-d, with where on each the nearest points lie (0 to 1)."""
    def on(p, q, r):
        ux, uy = r[0] - q[0], r[1] - q[1]
        n = ux * ux + uy * uy
        t = 0.0 if n < 1e-12 else min(1.0, max(0.0, ((p[0] - q[0]) * ux + (p[1] - q[1]) * uy) / n))
        return math.hypot(q[0] + t * ux - p[0], q[1] + t * uy - p[1]), t
    got = []
    for p, s in ((a, 0.0), (b, 1.0)):
        e, t = on(p, c, d)
        got.append((e, s, t))
    for p, t in ((c, 0.0), (d, 1.0)):
        e, s = on(p, a, b)
        got.append((e, s, t))
    return min(got)


def relax(tracks, blocks, group):
    """tracks: [(net, layer, points, width)]. blocks: [(net, layers as bits, (x0, y0, x1, y1), radius and distance to keep)].
    group: net -> name of its pair. Returns the tracks with moved points, and how many places are still too near."""
    pos, start, index = [], [], {}
    lines = []
    for net, k, pts, w in tracks:
        ids = []
        for p in pts:
            key = (net, k, round(p[0], 3), round(p[1], 3))
            if key not in index:
                index[key] = len(pos)
                pos.append(list(p))
            ids.append(index[key])
        lines.append(ids)
    start = [tuple(p) for p in pos]
    held = [False] * len(pos)
    cells = {}
    for n, (net, bits, b, r) in enumerate(blocks):
        for i in range(int((b[0] - r + 99) // 1), int((b[2] + r + 101) // 1) + 1):
            for j in range(int((b[1] - r + 99) // 1), int((b[3] + r + 101) // 1) + 1):
                cells.setdefault((i, j), []).append(n)
    for (net, k, _, _), i in index.items():
        x, y = pos[i]
        for n in cells.get((int((x + 100) // 1), int((y + 100) // 1)), ()):
            bn, bits, b, r = blocks[n]
            if group.get(bn, bn) == group.get(net, net) and bits >> k & 1 and b[0] - 0.05 < x < b[2] + 0.05 and b[1] - 0.05 < y < b[3] + 0.05:
                held[i] = True
    segs = []
    for (net, k, _, w), ids in zip(tracks, lines):
        segs += [(group.get(net, net), k, a, b, w / 2) for a, b in zip(ids, ids[1:]) if a != b]
    grid = {}
    for n, (_, k, a, b, _) in enumerate(segs):
        (x0, y0), (x1, y1) = pos[a], pos[b]
        m = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.4) + 1)
        for q in {(k, int((x0 + (x1 - x0) * i / m + 100) // 0.5), int((y0 + (y1 - y0) * i / m + 100) // 0.5)) for i in range(m + 1)}:
            grid.setdefault(q, set()).add(n)
    close, walls = set(), set()
    for (k, i, j), here in grid.items():
        near = set()
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                near |= grid.get((k, i + di, j + dj), set())
        for n in here:
            close |= {(n, m) for m in near if n < m and segs[n][0] != segs[m][0]}
        x, y = (i + 0.5) * 0.5 - 100, (j + 0.5) * 0.5 - 100
        for b in cells.get((int((x + 100) // 1), int((y + 100) // 1)), ()):
            if blocks[b][1] >> k & 1:
                walls |= {(n, b) for n in here if group.get(blocks[b][0], blocks[b][0]) != segs[n][0]}

    def pair(n, m):
        _, _, a, b, ha = segs[n]
        _, _, c, d, hb = segs[m]
        e, s, t = nearest(pos[a], pos[b], pos[c], pos[d])
        return e - ha - hb - CLEAR, s, t, a, b, c, d

    def wall(n, m):
        _, _, a, b, h = segs[n]
        _, _, (x0, y0, x1, y1), r = blocks[m]
        best = None
        for c, d in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            e, s, t = nearest(pos[a], pos[b], c, d)
            if best is None or e < best[0]:
                best = (e, s, (c[0] + (d[0] - c[0]) * t, c[1] + (d[1] - c[1]) * t))
        return best[0] - h - r, best[1], best[2], a, b

    close = [q for q in close if pair(*q)[0] < 2 * LIMIT]
    walls = [q for q in walls if wall(*q)[0] < 2 * LIMIT]

    def push(i, dx, dy):
        x, y = pos[i][0] + dx, pos[i][1] + dy
        ox, oy = x - start[i][0], y - start[i][1]
        q = math.hypot(ox, oy)
        f = LIMIT / q if q > LIMIT else 1
        pos[i][:] = [start[i][0] + ox * f, start[i][1] + oy * f]

    for turn in range(ROUNDS):
        worst = 0
        for q in walls:
            g, s, at, a, b = wall(*q)
            if g < 0:
                worst = min(worst, g)
                px, py = pos[a][0] + (pos[b][0] - pos[a][0]) * s, pos[a][1] + (pos[b][1] - pos[a][1]) * s
                e = math.hypot(px - at[0], py - at[1])
                free = [(i, w) for i, w in ((a, 1 - s), (b, s)) if not held[i] and w > 0]
                if e < 1e-6 or not free:
                    continue
                f = (SLACK - g) / sum(w * w for _, w in free)
                for i, w in free:
                    push(i, (px - at[0]) / e * f * w, (py - at[1]) / e * f * w)
        for q in close:
            g, s, t, a, b, c, d = pair(*q)
            if g < 0:
                worst = min(worst, g)
                ux = pos[a][0] + (pos[b][0] - pos[a][0]) * s - pos[c][0] - (pos[d][0] - pos[c][0]) * t
                uy = pos[a][1] + (pos[b][1] - pos[a][1]) * s - pos[c][1] - (pos[d][1] - pos[c][1]) * t
                e = math.hypot(ux, uy)
                free = [(i, w) for i, w in ((a, 1 - s), (b, s), (c, -(1 - t)), (d, -t)) if not held[i] and w]
                if e < 1e-6 or not free:
                    continue
                f = (SLACK - g) / sum(w * w for _, w in free)
                for i, w in free:
                    push(i, ux / e * f * w, uy / e * f * w)
        if worst > -1e-4:
            break
    left = [(round(wall(*q)[0], 4), segs[q[0]][0], blocks[q[1]][0], [round(v, 2) for v in wall(*q)[2]]) for q in walls if wall(*q)[0] < -2e-4]
    left += [(round(pair(*q)[0], 4), segs[q[0]][0], segs[q[1]][0], [round(v, 2) for v in pos[segs[q[0]][2]]]) for q in close if pair(*q)[0] < -2e-4]
    done = [(net, k, [(round(pos[i][0], 4), round(pos[i][1], 4)) for i in ids], w) for (net, k, _, w), ids in zip(tracks, lines)]
    return done, sorted(left), turn + 1


CLEAR = 0.09

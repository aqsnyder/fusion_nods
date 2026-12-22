"""Moves tracks by a few micrometres where the router's grid left them a little too near to something.

The router works on a 0.05 mm grid: two lines side by side at 45 degrees are 0.177 mm apart, where 0.18 mm is wanted. Each corner
that isn't in a pad may move by LIMIT at most, and a via the router placed by VIA_LIMIT, until every track has its distance.
"""
import math

LIMIT = 0.045
VIA_LIMIT = 0.025
VIA_COPPER = 0.166
VIA_HOLE = 0.185                                                     # with a pad's own 0.09 mm: hole's radius and 0.2 mm to its copper
ROUNDS = 200
SLACK = 0.0001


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


def relax(tracks, blocks, loose=()):
    """Moves the corners; where that isn't enough, cuts the lines concerned into short pieces and tries again."""
    turns = 0
    loose, blocks = [list(v) for v in loose], list(blocks)            # vias that may move: [net, x, y, distance to keep]
    for again in range(4):
        tracks, near, stiff, n = ease(tracks, blocks, loose)
        turns += n
        if not near or again == 3:
            return tracks, loose, near, turns
        cut = []
        for i, (net, k, pts, w) in enumerate(tracks):
            out = pts[:1]
            for j, (a, b) in enumerate(zip(pts, pts[1:])):
                m = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.2)) if (i, j) in stiff else 1
                out += [(a[0] + (b[0] - a[0]) * q / m, a[1] + (b[1] - a[1]) * q / m) for q in range(1, m)] + [b]
            cut.append((net, k, out, w))
        tracks = cut


def ease(tracks, blocks, loose):
    """tracks: [(net, layer, points, width)]. blocks: [(net, layers as bits, (x0, y0, x1, y1), radius and distance to keep)].
    Returns the tracks with moved points, and how many places are still too near."""
    pos, start, index = [], [], {}
    lines, moving = [], {}
    blocks = blocks + [(n, -1, (x, y, x, y), r) for n, x, y, r in loose]
    for m, (n, x, y, _) in enumerate(loose):
        index[n, 'via', round(x, 3), round(y, 3)] = moving[len(blocks) - len(loose) + m] = len(pos)
        pos.append([x, y])
    for net, k, pts, w in tracks:
        ids = []
        for p in pts:
            key = (net, k, round(p[0], 3), round(p[1], 3))
            if (net, 'via') + key[2:] in index:
                key = (net, 'via') + key[2:]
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
            if n in moving or k == 'via':
                continue
            bn, bits, b, r = blocks[n]
            if bn == net and bits >> k & 1 and b[0] - 0.05 < x < b[2] + 0.05 and b[1] - 0.05 < y < b[3] + 0.05:
                held[i] = True
    segs, whose = [], []
    for i, ((net, k, _, w), ids) in enumerate(zip(tracks, lines)):
        for j, (a, b) in enumerate(zip(ids, ids[1:])):
            if a != b:
                segs.append((net, k, a, b, w / 2))
                whose.append((i, j))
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
                walls |= {(n, b) for n in here if blocks[b][0] != segs[n][0]}

    for m, i in moving.items():                                       # and the vias that may move: from the hole to other pads
        segs.append((loose[i][0], 0, i, i, VIA_HOLE))
        whose.append((-1, -1))
        x, y = pos[i]
        for b in cells.get((int((x + 100) // 1), int((y + 100) // 1)), ()):
            if b not in moving and blocks[b][0] != loose[i][0] and not (blocks[b][1] < 0 or blocks[b][3] == loose[i][3]):
                walls.add((len(segs) - 1, b))
        segs.append((loose[i][0], 0, i, i, VIA_COPPER))               # and from its copper to the other vias' holes
        whose.append((-1, -1))
        for b in cells.get((int((x + 100) // 1), int((y + 100) // 1)), ()):
            if moving.get(b, -1) != i and blocks[b][0] != loose[i][0] and blocks[b][3] == loose[i][3]:
                walls.add((len(segs) - 1, b))

    def pair(n, m):
        _, _, a, b, ha = segs[n]
        _, _, c, d, hb = segs[m]
        e, s, t = nearest(pos[a], pos[b], pos[c], pos[d])
        return e - ha - hb - CLEAR, s, t, a, b, c, d

    def wall(n, m):
        _, _, a, b, h = segs[n]
        _, _, (x0, y0, x1, y1), r = blocks[m]
        best = None
        if m in moving:
            x0, y0 = x1, y1 = pos[moving[m]]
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
        most = VIA_LIMIT if i < len(loose) else LIMIT
        f = most / q if q > most else 1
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
                if q[1] in moving:
                    free.append((moving[q[1]], -1))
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
    stiff = {whose[q[0]] for q in walls if wall(*q)[0] < -2e-4} | {whose[n] for q in close if pair(*q)[0] < -2e-4 for n in q}
    done = [(net, k, [(round(pos[i][0], 4), round(pos[i][1], 4)) for i in ids], w) for (net, k, _, w), ids in zip(tracks, lines)]
    for m, v in enumerate(loose):
        v[1:3] = [round(q, 4) for q in pos[m]]
    return done, sorted(left), stiff, turn + 1


CLEAR = 0.09

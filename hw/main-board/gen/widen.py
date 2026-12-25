"""Lines as wide as a fab wants them, and pairs of 100 ohm, outside the two BGAs.

The router lays a pair as two 0.08 mm lines 0.17 mm apart from middle to middle, which is what fits between two rows of balls.
JLCPCB makes such narrow lines only on the way out of a BGA; everywhere else 0.09 mm is its least
(https://jlcpcb.com/capabilities/pcb-capabilities). So outside the balls each of them becomes 0.09 mm wide (`wider`), and where there
is room, which is nearly everywhere, the two lines of a camera's or a screen's pair move apart (`spread`): on the layers of
hw/tools/stackups.py that brings them back to 100 ohm. The memory's pairs stay together, because Efinix asks for 80 ohm there.
"""
import math

NARROW, WIDTH = 0.08, 0.09                                  # mm: on the way out of a BGA, elsewhere
MARGIN = 0.4                                                # how far beyond the outermost balls the way out of a BGA goes
NEAR = 0.18                                                 # from middle to middle of the two lines, where there is no room for more
APART = {True: 0.22, False: 0.26}                           # and where there is: on an outer layer, on an inner one
CLEAR = 0.09                                                # the least between two lines
KEEP = 0.2                                                  # what a line that moves out leaves free to a line of another net
PAD, VIA, EDGE = 0.1, 0.275, 0.4                            # to a pad; from the middle of a via, its hole and 0.2 mm; to the board's edge
SCREW = {True: 2.2, False: 1.35}                            # from the middle of a screw's hole: on an outer layer under its head, on an inner one
PIECE, RAMP, MOST = 0.25, 0.2, 0.09                         # mm of line that moves as one; how steeply, and how far at most
TURNS = 3                                                   # where one line has no room, its partner makes up for it in the next turn


def partner(net):
    return net[:-1] + ('N' if net.endswith('P') else 'P')


def foot(p, a, b):
    """The point of the segment a-b nearest to p, and how far it is."""
    ux, uy = b[0] - a[0], b[1] - a[1]
    n = ux * ux + uy * uy
    t = 0.0 if n < 1e-12 else min(1.0, max(0.0, ((p[0] - a[0]) * ux + (p[1] - a[1]) * uy) / n))
    q = (a[0] + t * ux, a[1] + t * uy)
    return math.hypot(p[0] - q[0], p[1] - q[1]), q


def gap(a, b, c, d):
    """Distance between two segments that don't cross."""
    return min(foot(a, c, d)[0], foot(b, c, d)[0], foot(c, a, b)[0], foot(d, a, b)[0])


def nearest(p, segs):
    return min((foot(p, a, b) for a, b in segs), default=(9.0, p))


def outward(pts, segs):
    """For every point of a line the direction away from its partner: how far a step of 1 mm to the side takes a mitred corner."""
    turn = 0
    for a, b in zip(pts, pts[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        e, q = nearest(m, segs)
        if e < 0.3:
            turn += (b[0] - a[0]) * (q[1] - m[1]) - (b[1] - a[1]) * (q[0] - m[0])
    s = -1 if turn > 0 else 1                                   # +1: away is to the left of the way, as in routing.shifted()
    out = []
    for i in range(len(pts)):
        n = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < len(pts):
                dx, dy = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
                q = math.hypot(dx, dy)
                if q > 1e-6:
                    n.append((-dy / q, dx / q))
        k = max(1 + n[0][0] * n[-1][0] + n[0][1] * n[-1][1], 0.3)
        out.append((s * (n[0][0] + n[-1][0]) / k, s * (n[0][1] + n[-1][1]) / k))
    return out


def cut(pts, boxes):
    """A line in stretches inside and outside the boxes: [(inside, points)]."""
    marks = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        t = set()
        for x0, y0, x1, y1 in boxes:
            for v, p, q in ((x0, a[0], b[0]), (x1, a[0], b[0]), (y0, a[1], b[1]), (y1, a[1], b[1])):
                if abs(q - p) > 1e-9 and 1e-6 < (v - p) / (q - p) < 1 - 1e-6:
                    t.add((v - p) / (q - p))
        marks += [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for u in sorted(t)] + [b]
    out = []
    for a, b in zip(marks, marks[1:]):
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        inside = any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in boxes)
        if out and out[-1][0] == inside:
            out[-1][1].append(b)
        else:
            out.append((inside, [a, b]))
    return out


def narrow(pads, vias):
    """Where lines stay as narrow as the router laid them: the two ball fields, and beside the ground vias between the contacts of the
    cameras' sockets, where a line has 0.175 mm between the next contact and the via's hole."""
    out = []
    for u in ('U1', 'U2'):
        b = [q[4] for q in pads if q[0] == u]
        out.append((min(q[0] for q in b) - MARGIN, min(q[1] for q in b) - MARGIN, max(q[2] for q in b) + MARGIN, max(q[3] for q in b) + MARGIN))
    for ref, _, net, _, box, _, _ in pads:
        if ref in ('J6', 'J7') and net == 'GND' and box[2] - box[0] < 0.31:
            out += [(x - 0.35, y - 0.12, x + 0.35, y + 0.12) for n, x, y in vias if n == net and box[0] < x < box[2] and box[1] < y < box[3]]
    return out


def lines_of(tracks):
    by = {}
    for n, k, pts, w in tracks:
        by.setdefault((n, k), []).extend(zip(pts, pts[1:]))
    return by


def wider(tracks, pads, vias):
    """Every pair 0.09 mm wide outside the narrow places, its lines 0.18 mm apart."""
    boxes, by, out = narrow(pads, vias), lines_of(tracks), []
    for n, k, pts, w in tracks:
        if w != NARROW:
            out.append((n, k, pts, w))
            continue
        segs = by.get((partner(n), k), [])
        way = dict(zip(map(tuple, pts), outward(pts, segs))) if segs else {}
        for inside, part in cut([tuple(p) for p in pts], boxes):
            if inside:
                out.append((n, k, part, NARROW))
                continue
            moved = []
            for i, p in enumerate(part):
                e = nearest(p, segs)[0] if segs else 9
                m = way.get(p)
                d = max(0.0, (NEAR - e) / 2) if m and 0.15 < e and 0 < i < len(part) - 1 else 0.0
                moved.append((round(p[0] + d * m[0], 4), round(p[1] + d * m[1], 4)) if d else p)
            out.append((n, k, moved, WIDTH))
    return out


class Field:
    """What lies where, in cells of 0.5 mm."""

    def __init__(self):
        self.cells = {}

    @staticmethod
    def over(a, b, reach=0.0):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.4) + 1
        got = set()
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n + 200, a[1] + (b[1] - a[1]) * i / n + 200
            got |= {(p, q) for p in range(int((x - reach) // 0.5), int((x + reach) // 0.5) + 1)
                    for q in range(int((y - reach) // 0.5), int((y + reach) // 0.5) + 1)}
        return got

    def put(self, layer, a, b, reach, what):
        for q in self.over(a, b, reach):
            self.cells.setdefault((layer,) + q, []).append(what)

    def near(self, layer, a, b):
        return {w for q in self.over(a, b) for w in self.cells.get((layer,) + q, ())}


def still(tracks, vias, pads, edge, layers):
    """All that doesn't move: (net, whether it is a line, from, to, how far its own middle keeps the edge of a line away)."""
    f = Field()

    def put(k, net, line, a, b, r):
        f.put(k, a, b, r + 0.3, (net, line, a, b, r))

    for n, k, pts, w in tracks:
        for a, b in zip(pts, pts[1:]):
            put(k, n, True, a, b, w / 2)
    for k in range(layers):
        outer = k in (0, layers - 1)
        for n, x, y in vias:
            put(k, n, False, (x, y), (x, y), VIA)
        for ref, _, net, mask, (x0, y0, x1, y1), rnd, hole in pads:
            c, r = ((x0 + x1) / 2, (y0 + y1) / 2), 0.2 if hole else PAD
            if ref[0] == 'H' and ref[1:].isdigit():
                put(k, '', False, c, c, SCREW[outer])
            elif mask >> k & 1 and rnd:
                put(k, net, False, c, c, (x1 - x0) / 2 + r)
            elif mask >> k & 1:
                for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                    put(k, net, False, a, b, r)
        for a, b in zip(edge, edge[1:] + edge[:1]):
            put(k, '', False, a, b, EDGE)
    return f


def spread(tracks, vias, pads, edge, layers):
    """The two lines of each camera's and screen's pair moved apart outside the narrow places, as far as APART asks and as their
    neighbours let them. Each piece of a line moves straight away from its partner; the ends stay where they are."""
    ours = [i for i, (n, k, pts, w) in enumerate(tracks) if w == WIDTH and n.startswith(('CSI_', 'DSI_')) and n[-2:] in ('_P', '_N')]
    fixed = still([t for i, t in enumerate(tracks) if i not in set(ours)], vias, pads, edge, layers)
    segs, base, loose, together = lines_of(tracks), {}, Field(), {}
    for i in ours:
        n, k, pts, _ = tracks[i]
        base[i] = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            m = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / PIECE))
            base[i] += [(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m) for j in range(1, m)] + [b]
        for j, (a, b) in enumerate(zip(base[i], base[i][1:])):
            loose.put(k, a, b, 0.6, (i, j))
        together.setdefault((n, k), []).append(i)
    away = {i: outward(base[i], segs.get((partner(tracks[i][0]), tracks[i][1]), [])) for i in ours}
    out = {i: [0.0] * len(base[i]) for i in ours}

    def at(i, j):
        (x, y), (u, v), d = base[i][j], away[i][j], out[i][j]
        return x + u * d, y + v * d

    def lacks(i, j):
        """How much too near to anything the piece j of line i is."""
        n, k = tracks[i][:2]
        a, b, most = at(i, j), at(i, j + 1), 0.0
        for net, line, p, q, r in fixed.near(k, a, b):
            if net != n:
                free = 0 if not line else CLEAR if net == partner(n) else KEEP
                most = max(most, r + free + WIDTH / 2 - gap(a, b, p, q))
        for o, u in loose.near(k, a, b):
            if tracks[o][0] != n:
                free = CLEAR if tracks[o][0] == partner(n) else KEEP
                most = max(most, (free + WIDTH - gap(a, b, at(o, u), at(o, u + 1))) / 2)
        return most

    for turn in range(TURNS):
        want = {}
        for i in ours:                                          # half of what the two lines still lack
            n, k = tracks[i][:2]
            other, aim = Field(), APART[k in (0, layers - 1)]
            for o in together.get((partner(n), k), ()):
                for j in range(len(base[o]) - 1):
                    a, b = at(o, j), at(o, j + 1)
                    other.put(0, a, b, 0.45, (a, b))
            want[i] = [0.0] * len(base[i])
            for j in range(1, len(base[i]) - 1):
                p = at(i, j)
                e = nearest(p, other.near(0, p, p))[0]
                if 0.1 < e < 0.4:
                    want[i][j] = max(0.0, min(MOST, out[i][j] + (aim - e) / 2))
        out.update(want)
        for sweep in range(60):                                 # and back, until everything has its distance
            moved = False
            for i in ours:
                d = out[i]
                step = [RAMP * math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(base[i], base[i][1:])]
                for j in range(1, len(d)):
                    d[j] = min(d[j], d[j - 1] + step[j - 1])
                for j in range(len(d) - 2, -1, -1):
                    d[j] = min(d[j], d[j + 1] + step[j])
                for j in range(len(d) - 1):
                    if max(d[j], d[j + 1]) > 1e-4:
                        e = lacks(i, j)
                        if e > 1e-4:
                            d[j], d[j + 1], moved = max(0.0, d[j] - e - 5e-5), max(0.0, d[j + 1] - e - 5e-5), True
            if not moved:
                break
    return [(n, k, straight([at(i, j) for j in range(len(base[i]))]) if i in out else pts, w) for i, (n, k, pts, w) in enumerate(tracks)]


def straight(pts):
    """Without the points that lie on the line between their neighbours."""
    out, first = [pts[0]], 0
    for j in range(2, len(pts)):
        if any(foot(pts[m], pts[first], pts[j])[0] > 2e-4 for m in range(first + 1, j)):
            first = j - 1
            out.append(pts[first])
    return [(round(x, 4), round(y, 4)) for x, y in out + [pts[-1]]]

#!/usr/bin/env python3
"""Can drills and mills of real length cut every face of every metal part, and what do they leave standing?

    python3 mechanical/strength/cutters.py                      # writes cutters.json beside this file, four minutes
    python3 mechanical/strength/cutters.py "Mount bridge" ...   # these parts alone, the others stay in the record as they are; "threads" for the threads of all
    python3 mechanical/strength/cutters.py --before OLDER.glb ... # the same for the 3D file of the version before, and docs/assets/img/cutters.png with both

It takes the metal parts out of the 3D file, lays each into cells of 0.12 to 0.2 mm and lets the tools down on it from each of its six sides, layer by layer: an end mill
may stand wherever its cutter, its shank and its holder clear all metal above. What no such tool reaches it tries from the sides between, then with side cutters, which
move in sideways below an edge. Where all of them fail it says how much metal stays, and whether another part of the goggle would stand in it. Threads it tries with taps,
and the large ones with a side cutter that stands along their axis, as a thread mill does. What it leaves out stands in README.md.

A metal part that the 3D file doesn't show, because only the pod for the ready-made eyepiece has it, comes out of its STEP file in mechanical/parts.

Needs manifold3d, numpy, scipy, matplotlib for the picture, and OCP for that STEP file (pip install cadquery-ocp-novtk==7.9.3.1).
"""
import json
import math
import pathlib
import sys
from multiprocessing import get_context

import manifold3d
import numpy as np
from scipy import ndimage

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mechanical/helmet"))
import helmet  # noqa: E402
import rings   # noqa: E402
from layout import BEFORE, NOW  # noqa: E402

# The tools, mm. Shops call a pocket deep from 6 diameters on, and take special tools for it (https://www.hubs.com/knowledge-base/how-design-parts-cnc-machining/)
SIZES = 10, 6, 4, 3, 2, 1.5, 1, 0.8, 0.5                    # diameters of the end mills
FREE = 4, 8, 12                                             # so many diameters one stands out of its holder: usual, long, very long
SHANK = 3                                                   # a smaller mill has a shank this thick, which begins behind 4, 8 or 12 of its own diameters and is free over as many of its own
HOLDER = 10                                                 # radius of the holder or the chuck
LONGEST = 70                                                # no mill stands out farther
MILLS = [(d, d * n, max(d, SHANK) * n, n) for n in FREE for d in SIZES if max(d, SHANK) * n <= LONGEST]
TAPS = {1.25: (0.8, 8, 1.25, 22), 1.6: (1, 8, 1.4, 27), 2.05: (1.25, 9, 1.4, 32), 2.5: (1.5, 11, 1.75, 38)}      # M1.6 to M3 by their drills: a tap's radius, how long its thin front is, its shank's radius, how far it stands out (DIN 371)
DRILLED = 3.5                                               # round holes up to this radius are drilled, 12 diameters deep, then comes the shank
SIDE = (16, 8, 0.5, 40), (10, 5, 0.5, 30), (6, 3, 0.5, 18), (3, 1.5, 0.4, 9), (2, 1, 0.3, 5)       # side cutters: diameter, neck, width, how far they stand out

SIDES = {"left": (1, 0, 0), "right": (-1, 0, 0), "front": (0, 1, 0), "rear": (0, -1, 0), "top": (0, 0, 1), "bottom": (0, 0, -1)}       # as the wearer sees them; axes x, f, z
BETWEEN = [tuple(s * (k == i) + t * (k == j) for k in range(3)) for i, j in ((0, 1), (0, 2), (1, 2)) for s in (1, -1) for t in (1, -1)]
LEANS = {"Mount bridge": [(0, math.cos(math.radians(39.2)), math.sin(math.radians(39.2)))]}       # its arm, with the slot for the wires in it
OTHER_POD = {"FN-145": "Pod body for the ready-made eyepiece"}                               # not in the 3D file (D-152)
KINDS = "usual", "drill", "tilted", "long", "very_long", "groove", "nothing"
PAD = 6.0                                                   # mm of free space round the part
NONE = 99
G = {}                                                      # what the forked workers share


# ---------------------------------------------------------------- the part as cells
def frame(d):
    """Rows: a frame whose third axis is d."""
    d = np.array(d, float) / np.linalg.norm(d)
    a = np.eye(3)[int(abs(d).argmin())]
    b = np.cross(d, a)
    b /= np.linalg.norm(b)
    return np.array([np.cross(b, d), b, d])


def mesh(solid):
    """The part's corners and triangles, each corner once."""
    m = solid.to_mesh()
    v, back = np.unique(np.asarray(m.vert_properties)[:, :3].astype(float), axis=0, return_inverse=True)
    return v, back.ravel()[np.asarray(m.tri_verts)]


def crossed(a, b, axis):
    """Where lines from a to b cross the whole numbers of one axis: which line, which number, and the places."""
    a, b = np.where((a[:, axis] <= b[:, axis])[:, None], (a, b), (b, a))                      # neighbours come to the same place, to the last digit
    first, many = np.ceil(a[:, axis]).astype(int), (np.ceil(b[:, axis]) - np.ceil(a[:, axis])).astype(int)
    e = np.repeat(np.arange(len(a)), many)
    k = np.arange(len(e)) - np.repeat(np.cumsum(many) - many, many) + first[e]
    return e, k, a[e] + (b[e] - a[e]) * ((k - a[e, axis]) / (b[e, axis] - a[e, axis]))[:, None]


def cells(v, t, h):
    """The part as cells [z, y, x] of size h with free space all round, and the corner of the first. It is cut into layers, these into rows; in a row metal begins and ends in
    turns. (Not by manifold3d: it can hang in a forked worker.)"""
    a, b = v.min(0), v.max(0)
    n = np.ceil((b - a) / h).astype(int) + 1 + 2 * math.ceil(PAD / h)
    lo = (a + b) / 2 - n * h / 2
    p = (v - lo) / h - 0.5                                                                    # the cells' middles are the whole numbers
    e, z, q = crossed(p[t].reshape(-1, 3), p[np.roll(t, -1, 1)].reshape(-1, 3), 2)
    pairs = np.lexsort((z, e // 3)).reshape(-1, 2)                                            # a plane crosses two sides of a triangle or none
    e, y, r = crossed(q[pairs[:, 0]], q[pairs[:, 1]], 1)
    out = np.zeros(n[::-1], bool)
    np.logical_xor.at(out, (z[pairs[:, 0]][e], y, np.ceil(r[:, 0]).astype(int)), True)
    return np.logical_xor.accumulate(out, 2), lo


def seen_from(taken, at, side):
    """Cells and places as a tool sees them that comes from that side: the first index is the height, and grows towards it."""
    k = int(np.abs(side).argmax())
    S = np.moveaxis(taken, 2 - k, 0)
    y, x = (at[:, 2 - q] for q in (2, 1, 0) if q != k)
    z = at[:, 2 - k]
    return (S, z, y, x) if side[k] > 0 else (S[::-1], S.shape[0] - 1 - z, y, x)


def away(metal, h):
    """How far each cell is from the nearest one with metal, mm."""
    return ndimage.distance_transform_edt(~metal).astype(np.float32) * h if metal.any() else np.full(metal.shape, NONE, np.float32)


# ---------------------------------------------------------------- the tools
def mills(job):
    """For each place the first of MILLS that reaches it from that side."""
    which, side = job
    taken, at, h = G[which]
    S, z, y, x = seen_from(taken, at, side)
    best = np.full(len(z), NONE, np.int16)
    lab, k = groups(np.c_[z, y, x] * h, 4) if 0 < len(z) < 5e4 else (np.ones(len(z), int), 1)
    m = math.ceil((HOLDER + SIZES[0] / 2) / h) + 2                                            # metal farther away than that is in no tool's way
    for i in range(1, k + 1):
        here = np.flatnonzero(lab == i)
        if len(here):
            low, j, u = z[here].min(), max(0, y[here].min() - m), max(0, x[here].min() - m)
            best[here] = let_down(S[low:, j:y[here].max() + m + 1, u:x[here].max() + m + 1], z[here] - low, y[here] - j, x[here] - u, h)
    return best


def let_down(S, z, y, x, h):
    """The same for places that lie together, in cells [height, y, x], layer by layer from the top."""
    K, ny, nx = S.shape
    best = np.full(len(z), NONE, np.int16)
    order = np.argsort(z, kind="stable")
    starts = np.searchsorted(z[order], np.arange(K + 1))
    asked = np.zeros(K, bool)                                                                 # the layers that matter: with a place, or where a shank or a holder begins above one
    for up in {0} | {round(q / h) for d, neck, free, _ in MILLS for q in (neck, free)}:
        layers = np.unique(z) + up
        asked[layers[layers < K]] = True
    above, far, stale = np.zeros((ny, nx), bool), np.full((ny, nx), NONE, np.float32), False
    holder, shank = np.ones(S.shape, bool), np.ones(S.shape, bool)                          # does it clear all metal from that height on?
    disc = {}
    for d in SIZES:
        m = math.ceil(d / 2 / h) + 1
        v, u = np.mgrid[-m:m + 1, -m:m + 1]
        disc[d] = v[np.hypot(v, u) * h <= d / 2 + 0.5 * h], u[np.hypot(v, u) * h <= d / 2 + 0.5 * h]
    for level in range(K - 1, -1, -1):
        if (S[level] & ~above).any():
            above, stale = above | S[level], True
        if not asked[level]:
            continue
        if stale:
            far, stale = away(above, h), False
        holder[level], shank[level] = far > HOLDER, far > SHANK / 2 - 0.25 * h
        mine = order[starts[level]:starts[level + 1]]
        mine = mine[far[y[mine], x[mine]] > 0]
        for q, (d, neck, free, _) in enumerate(MILLS):
            if not len(mine):
                break
            ok = far > d / 2 - 0.25 * h
            up = level + round(free / h)
            if up < K:
                ok &= holder[up]
            up = level + round(neck / h)
            if d < SHANK and up < K:
                ok &= shank[up]
            v, u = disc[d]
            if len(mine) * len(v) < 3e5:                                                      # is there a place for its axis within its radius?
                j, i = y[mine][:, None] + v, x[mine][:, None] + u
                got = (ok[np.clip(j, 0, ny - 1), np.clip(i, 0, nx - 1)] & (j >= 0) & (j < ny) & (i >= 0) & (i < nx)).any(1)
            else:
                got = (away(ok, h) <= d / 2 + 0.5 * h)[y[mine], x[mine]]
            best[mine[got]] = q
            mine = mine[~got]
    return best


def leaning(job):
    """The same from a side between the axes, for which the part is laid into cells anew."""
    side, points = job
    v, t, h = G["part"]
    R = frame(side)
    taken, lo = cells(v @ R.T, t, h)
    G["leaning"] = taken, index(points @ R.T, lo, h), h
    return mills(("leaning", SIDES["top"]))


def index(points, lo, h):
    return np.floor((points - lo) / h).astype(int)[:, ::-1]


def side_cutters(which):
    """Is one place, which no end mill reaches, in reach of a side cutter? First from the sides that look along its short way."""
    taken, at, h = G["part's"]
    got = np.zeros(len(which), bool)
    high = {name: np.ptp(at[which][:, 2 - int(np.abs(side).argmax())]) * h for name, side in SIDES.items()}
    for name in sorted(high, key=high.get):
        if got.all():
            break
        got[~got] = sideways(taken, at[which[~got]], h, SIDES[name])
    return got


def sideways(taken, at, h, side):
    """A side cutter comes down beside the metal, then moves in at one height."""
    S, z, y, x = seen_from(taken, at, side)
    K, ny, nx = S.shape
    done = np.zeros(len(at), bool)
    for d, neck, wide, free in SIDE:
        m = int((d + HOLDER) / h) + 2
        j0, j1, i0, i1 = y.min() - m, y.max() + m + 1, x.min() - m, x.max() + m + 1
        cut = slice(max(0, j0), min(ny, j1)), slice(max(0, i0), min(nx, i1))
        more = (max(0, -j0), max(0, j1 - ny)), (max(0, -i0), max(0, i1 - nx))
        W, L = max(1, round(wide / h)), round(free / h)
        body = np.flatnonzero(S[(slice(None),) + cut].any((1, 2)))
        if not len(body):
            continue
        top, kept = body[-1] + 1, {}

        def over(level):                                                                    # how far the metal at that height and above it is
            if level not in kept:
                kept[level] = away(np.pad(S[(slice(min(level, top), top),) + cut].any(0), more), h)
            return kept[level]

        for tip in range(max(0, z.min() - W + 1), z.max() + 1):
            mine = np.flatnonzero((z >= tip) & (z < tip + W) & ~done)
            if not len(mine):
                continue
            ok = (away(np.pad(S[(slice(tip, min(K, tip + W)),) + cut].any(0), more), h) > d / 2 - 0.25 * h) & (over(tip + W) > neck / 2) & (over(tip + L) > HOLDER)
            ways = ndimage.label(ok)[0]
            down = np.unique(ways[ok & (over(tip) > d / 2 - 0.25 * h)])                      # here it can come down
            if len(down):
                done[mine] = (away(np.isin(ways, down), h) <= d / 2 + 0.5 * h)[y[mine] - j0, x[mine] - i0]
        if done.all():
            break
    return done


def round_holes(solid):
    """[(axis, middle in the plane across it, radius, from, to)] of the round holes that lie along one of the axes: circles in slices a quarter of a millimetre apart."""
    out = []
    for k in range(3):
        R = np.eye(3)[[(k + 1) % 3, (k + 2) % 3, k]]
        body = solid.transform(np.c_[R, np.zeros(3)])
        open_ = {}
        for t in np.arange(body.bounding_box()[2] + 0.02, body.bounding_box()[5], 0.25):
            here = {}
            for p in body.slice(float(t)).to_polygons():
                q = np.roll(p, -1, 0)
                if len(p) < 8 or (p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum() > 0:           # an outline round metal runs the other way
                    continue
                (a, b, c), *_ = np.linalg.lstsq(np.c_[2 * p, np.ones(len(p))], (p ** 2).sum(1), rcond=None)
                r = math.sqrt(max(0, c + a * a + b * b))
                if r <= DRILLED and abs(np.hypot(p[:, 0] - a, p[:, 1] - b) - r).max() < 0.02:
                    here[round(a, 1), round(b, 1), round(r, 1)] = a, b, r
            for key, (a, b, r) in here.items():
                last = open_.get(key)
                if last and t - last[4] < 0.3:
                    last[4] = t
                else:
                    open_[key] = [k, (a, b), r, t, t]
                    out.append(open_[key])
    return [q for q in out if q[4] > q[3]]


def drilled(solid, points):
    """Which of the points lie in a hole, or on its wall or bottom, that a drill reaches from one of its ends."""
    got = np.zeros(len(points), bool)
    for k, (a, b), r, low, high in round_holes(solid):
        R = np.eye(3)[[(k + 1) % 3, (k + 2) % 3, k]]
        q = points @ R.T
        on = (np.hypot(q[:, 0] - a, q[:, 1] - b) < r + 0.03) & (q[:, 2] > low - 0.3) & (q[:, 2] < high + 0.3)
        neck, free = 24 * r, max(24 * r, 12 * SHANK)
        tool = manifold3d.Manifold.cylinder(neck, r - 0.06, r - 0.06, 24) + manifold3d.Manifold.cylinder(80, HOLDER, HOLDER, 32).translate((0, 0, free))
        if free > neck:
            tool += manifold3d.Manifold.cylinder(free - neck, SHANK / 2, SHANK / 2, 24).translate((0, 0, neck))
        for up in (1, -1):                                                                    # from the hole's own middle on, because it cuts the rest itself
            M = np.zeros((3, 4))
            M[:, :3], M[:, 3] = R.T @ np.diag([1, up, up]), R.T @ [a, b, (low + high) / 2 + 0.02 * up]
            if (solid ^ tool.transform(M)).volume() < 0.02:
                got |= on
    return got


def tapped(solid):
    """How many holes for screws have a thread, and where those are that no tap of usual length gets into."""
    many, shut = 0, []
    for k, (a, b), r, low, high in round_holes(solid):
        tap = next((t for d, t in TAPS.items() if abs(2 * r - d) < 0.02), None)
        if not tap:
            continue
        wide, front, shank, free = tap
        R, deep, meets = np.eye(3)[[(k + 1) % 3, (k + 2) % 3, k]], high - low, []
        tool = manifold3d.Manifold.cylinder(front - 0.1, r - 0.06, r - 0.06, 32).translate((0, 0, 0.1))
        if front > deep + 0.3:                                                                # before the hole it is as wide as its thread
            tool += manifold3d.Manifold.cylinder(front - deep - 0.3, wide, wide, 32).translate((0, 0, deep + 0.3))
        tool += manifold3d.Manifold.cylinder(free - front, shank, shank, 32).translate((0, 0, front)) + manifold3d.Manifold.cylinder(80, HOLDER, HOLDER, 32).translate((0, 0, free))
        for up in (1, -1):
            M = np.zeros((3, 4))
            M[:, :3], M[:, 3] = R.T @ np.diag([1, up, up]), R.T @ [a, b, low if up > 0 else high]
            meets.append((solid ^ tool.transform(M)).volume())
        many += 1
        if min(meets) > 0.02:
            shut.append(np.round(R.T @ [a, b, (low + high) / 2], 1).tolist())
    return many, shut


def large_threads(path, when, h=0.15):
    """Of each thread of rings, nuts, caps and eyepieces the share, in %, that a side cutter gets to which stands along its axis."""
    parts, out = rings.read(path), {}
    for (_, stays, turned, _, names, _), k, at, wide, pitch, *ends in rings.threads(parts, when == NOW):
        for name, (low, high, _) in zip((stays, turned), ends):
            r = max((q for q in rings.rounds(parts[name], k, at) if abs(q[0] - wide / 2) < 0.65 * pitch and q[1] < (low + high) / 2 < q[2]), key=lambda q: q[2] - q[1])[0]
            taken, lo = cells(*mesh(parts[name]), h)
            turn, along = (q.ravel() for q in np.meshgrid(np.arange(0, 2 * math.pi, 0.02), np.arange(low + 0.2, high - 0.15, 0.1)))
            ring = [np.insert(np.c_[at[0] + (r + s * 1.1 * h) * np.cos(turn), at[1] + (r + s * 1.1 * h) * np.sin(turn)], k, along, 1) for s in (1, -1)]
            here = index(ring[int(taken[tuple(index(ring[0], lo, h).T)].mean() > 0.5)], lo, h)                # beside the metal, in the free
            ways = [side for side in SIDES.values() if side[k]]
            out[f"{names[when == NOW]}, {name}"] = round(100 * float(np.any([sideways(taken, here, h, side) for side in ways], 0).mean()), 1)
    return out


# ---------------------------------------------------------------- one part
def groups(p, gap=0.6):
    """Which of the points lie together: a number for each, from 1 on, and how many there are."""
    g = np.floor((p - p.min(0)) / gap).astype(int) + 1
    box = np.zeros(g.max(0) + 2, bool)
    box[tuple(g.T)] = True
    lab, k = ndimage.label(box, np.ones((3, 3, 3)))
    return lab[tuple(g.T)], k


def reach(solid, h, leans=()):
    """The part's surface in small triangles, and what cuts each."""
    m = solid.refine_to_length(0.5).to_mesh()
    v, t = np.asarray(m.vert_properties)[:, :3].astype(float), np.asarray(m.tri_verts)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    normal = np.cross(b - a, c - a)
    area = np.linalg.norm(normal, axis=1) / 2
    real = area > 1e-7
    a, b, c, area, normal = a[real], b[real], c[real], area[real], normal[real] / (2 * area[real])[:, None]
    middle = (a + b + c) / 3
    beside = middle + normal * 1.1 * h                                                        # in the free cell on it
    taken, lo = cells(*mesh(solid), h)
    G.clear()
    G["part"], G["part's"] = (*mesh(solid), h), (taken, index(beside, lo, h), h)
    fork = get_context("fork")
    with fork.Pool() as pool:
        best = np.array(pool.map(mills, [("part's", side) for side in SIDES.values()], 1))
    drill = drilled(solid, middle)
    length = np.array([n for *_, n in MILLS] + [NONE] * (NONE + 1 - len(MILLS)))
    n = length[best.min(0)]
    tilted, groove = np.full(len(area), NONE), np.zeros(len(area), bool)
    hard = np.flatnonzero((n > FREE[0]) & ~drill)
    if len(hard):
        lab, k = groups(middle[hard])
        hard = hard[np.isin(lab, [q for q in range(1, k + 1) if area[hard[lab == q]].sum() > 1])]
        ways = [w for q in leans for w in (np.array(q), -np.array(q))] + BETWEEN
        with fork.Pool() as pool:
            tilted[hard] = length[np.array(pool.map(leaning, [(w, beside[hard]) for w in ways], 1)).min(0)]
        left = np.flatnonzero((np.minimum(n, tilted) == NONE) & ~drill)
        if len(left):
            lab, k = groups(middle[left])
            work = [left[lab == q] for q in range(1, k + 1) if area[left[lab == q]].sum() > 0.3]
            with fork.Pool() as pool:
                for which, got in zip(work, pool.map(side_cutters, work, 1)):
                    groove[which] = got
    least = np.minimum(n, tilted)
    kind = np.select([n == FREE[0], drill, tilted == FREE[0], least == FREE[1], least == FREE[2], groove], range(6), 6)
    return dict(corners=np.stack([a, b, c], 1), middle=middle, normal=normal, area=area, kind=kind, taken=taken, lo=lo, h=h, leans=leans)


def stays(solid, q, others):
    """The metal that no tool reaches: where, how much, and which other part would stand in it."""
    out = []
    left = q["kind"] == len(KINDS) - 1
    if not left.any():
        return out
    h, lo, taken = q["h"], q["lo"], q["taken"]
    at = index(q["middle"][left] + q["normal"][left] * 1.1 * h, lo, h)
    lab, k = groups(q["middle"][left])
    near = np.zeros_like(taken)
    m = round(1.5 / h)
    for i in range(1, k + 1):
        if q["area"][left][lab == i].sum() > 0.3:
            a, b = np.maximum(at[lab == i].min(0) - m, 0), at[lab == i].max(0) + m + 1
            near[tuple(slice(*s) for s in zip(a, b))] = True
    free = np.argwhere(near & ~taken)
    if not len(free):
        return out
    fork = get_context("fork")
    G["part's"] = taken, free, h
    with fork.Pool() as pool:
        got = (np.array(pool.map(mills, [("part's", side) for side in SIDES.values()], 1)).min(0) < NONE)
        rest = free[~got]
        points = lo + (rest[:, ::-1] + 0.5) * h
        ways = [w for s in q["leans"] for w in (np.array(s), -np.array(s))] + BETWEEN
        if len(rest):
            rest = rest[(np.array(pool.map(leaning, [(w, points) for w in ways], 1)).min(0) == NONE)]
    if len(rest):
        rest = rest[~drilled(solid, lo + (rest[:, ::-1] + 0.5) * h)]
    if len(rest):
        lab, k = groups(rest * h)
        work = [np.flatnonzero(lab == i) for i in range(1, k + 1)]
        G["part's"] = taken, rest, h
        with fork.Pool() as pool:
            cut = np.concatenate([which[got] for which, got in zip(work, pool.map(side_cutters, work, 1))])
        rest = np.delete(rest, cut, 0)
    metal = np.zeros_like(taken)
    metal[tuple(rest.T)] = True
    lab, k = ndimage.label(metal, np.ones((3, 3, 3)))
    for i, where in enumerate(ndimage.find_objects(lab), 1):
        c = np.argwhere(lab[where] == i) + [s.start for s in where]
        points = lo + (c[:, ::-1] + 0.5) * h
        if len(c) * h ** 3 < 0.05:
            continue
        a, b = points.min(0) - h, points.max(0) + h
        touched = [name for name, box, body in others if (box[0] < b).all() and (box[1] > a).all() and inside(body, points).any()]
        out.append({"at": np.round(points.mean(0), 1).tolist(), "mm3": round(float(len(c) * h ** 3), 2), "touches": sorted(set(touched))})
    return sorted(out, key=lambda s: -s["mm3"])


def inside(body, points):
    """Which of the points lie in that body."""
    got = np.zeros(len(points), bool)
    for z in np.unique(points[:, 2].round(4)):
        here = np.flatnonzero(points[:, 2].round(4) == z)
        polys = body.slice(float(z)).to_polygons()
        if polys:
            a, b = np.concatenate(polys), np.concatenate([np.roll(p, -1, 0) for p in polys])
            x, y = points[here, 0][:, None], points[here, 1][:, None]
            over = (a[:, 1] > y) != (b[:, 1] > y)
            with np.errstate(divide="ignore", invalid="ignore"):
                got[here] = (over & (x < a[:, 0] + (y - a[:, 1]) / (b[:, 1] - a[:, 1]) * (b[:, 0] - a[:, 0]))).sum(1) % 2 == 1
    return got


# ---------------------------------------------------------------- the picture
SHOWN = {"Mount bridge": (0.5, 0.75, -0.25), "Sensor housing": (0.8, 0.5, 0.25)}            # from where it is seen: x, f, z
INKS = {"usual": "#c9ccd0", "drill": "#c9ccd0", "tilted": "#c9ccd0", "long": "#257de0", "very_long": "#257de0", "groove": "#00b894", "nothing": "#f47230"}
WORDS = ("#c9ccd0", "a usual mill or drill"), ("#257de0", "a long one, 8 to 12 diameters"), ("#00b894", "a side cutter or a lathe's groove tool"), ("#f47230", "nothing")


def seen(q, look, wide):
    """The part from that side, each small triangle of its surface in the colour of the tool that cuts it: pixels as red, green and blue."""
    flip = np.array([1, -1, 1])                                                               # the goggle's axes are left-handed, a picture's are not
    d = np.array(look) * flip / np.linalg.norm(look)
    r = np.cross([0, 0, 1], d)
    r /= np.linalg.norm(r)
    u = np.cross(d, r)
    n = q["normal"] * flip
    ahead = n @ d > 0
    p, n, kind = q["corners"][ahead] * flip, n[ahead], q["kind"][ahead]
    x, y = p @ r, p @ u
    px = 2 * wide / (np.ptp(x) + 2)                                                           # twice as fine as the picture
    x, y = (x - x.min() + 1) * px, (y.max() - y + 1) * px
    light = d + 0.5 * u - 0.4 * r
    shade = (0.5 + 0.5 * np.clip(n @ (light / np.linalg.norm(light)), 0, 1))[:, None]
    inks = np.array([[int(INKS[k][i:i + 2], 16) for i in (1, 3, 5)] for k in KINDS])
    colour = (inks[kind] * shade).astype(np.uint8)
    high = 2 * math.ceil(y.max() / 2 + px)
    out, front = np.full((high, 2 * wide, 3), 255, np.uint8), np.full((high, 2 * wide), -1, np.int32)
    rank = np.argsort(np.argsort((p @ d).mean(1), kind="stable"))                             # the triangles are small: the nearer one hides the other
    i, j = np.floor(x.min(1)).astype(int), np.floor(y.min(1)).astype(int)
    for a in range(math.ceil((y.max(1) - j).max())):
        for b in range(math.ceil((x.max(1) - i).max())):
            side = [(x[:, k - 1] - x[:, k]) * (j + a + 0.5 - y[:, k]) - (y[:, k - 1] - y[:, k]) * (i + b + 0.5 - x[:, k]) for k in range(3)]
            hit = np.flatnonzero((np.min(side, 0) >= 0) | (np.max(side, 0) <= 0))
            np.maximum.at(front, (j[hit] + a, i[hit] + b), rank[hit])
    on = front >= 0
    out[on] = colour[np.argsort(rank)][front[on]]
    return out.reshape(high // 2, 2, wide, 2, 3).mean((1, 3)).astype(np.uint8)


def draw(rows):
    """rows: [(title, {name: what reach() found})]"""
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot, patches
    fig = pyplot.figure(figsize=(12, 9.75), dpi=400 / 3)
    for i, (title, found) in enumerate(rows):
        for k, (name, look) in enumerate(SHOWN.items()):
            axes = fig.add_axes([0.02 + 0.44 * k, 0.5 - 0.48 * i, 0.38 + 0.14 * k, 0.42])
            axes.imshow(seen(found[name], look, 700))
            axes.set_title(f"{name}, {title}", fontsize=16, color="#191919", loc="left")
            axes.axis("off")
    fig.legend(handles=[patches.Patch(color=ink, label=words) for ink, words in WORDS], loc="upper center", ncol=4, frameon=False, fontsize=14, columnspacing=1.2, handlelength=1.4)
    fig.savefig(ROOT / "docs/assets/img/cutters.png")


# ---------------------------------------------------------------- all parts
def metal_parts(path):
    """[(number, name, solid, all others that lie round it)] of the parts that a shop cuts from metal, one of each."""
    raw = path.read_bytes()
    doc = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    says = {n["name"]: n["extras"] for n in doc["nodes"] if "material" in n.get("extras", {})}
    all_ = [(name, np.array(body.bounding_box()).reshape(2, 3), body) for _, name, body in helmet.read_glb(path, pack=True)[1]]
    out = {}
    for i, (name, _, body) in enumerate(all_):
        if name in says and says[name]["material"].startswith("Aluminium") and says[name]["number"].startswith("FN-1"):
            out.setdefault(says[name]["number"], (says[name]["number"], name, body, all_[:i] + all_[i + 1:]))
    return [out[n] for n in sorted(out)]


def from_step(number):
    """The same of a part that the 3D file doesn't show, out of its STEP file: turned as there, x to the wearer's left, f ahead, z up. Nothing is known to lie round it."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    reader = STEPControl_Reader()
    reader.ReadFile(str(ROOT / f"mechanical/parts/{number}.step"))
    reader.TransferRoots()
    shape, points, corners = reader.OneShape(), [], []
    BRepMesh_IncrementalMesh(shape, 0.01, False, 0.15, True)
    faces = TopExp_Explorer(shape, TopAbs_FACE)
    while faces.More():
        face, at, n = TopoDS.Face_s(faces.Current()), TopLoc_Location(), len(points)
        net = BRep_Tool.Triangulation_s(face, at)
        for i in range(1, net.NbNodes() + 1):
            p = net.Node(i).Transformed(at.Transformation())
            points.append((p.X(), -p.Y(), p.Z()))
        for i in range(1, net.NbTriangles() + 1):
            a, b, c = (k + n - 1 for k in net.Triangle(i).Get())
            corners.append((a, b, c) if face.Orientation() == TopAbs_REVERSED else (a, c, b))       # the y axis turned round turns them round too
        faces.Next()
    _, first, same = np.unique(np.round(points, 4), axis=0, return_index=True, return_inverse=True)
    corners = same.reshape(-1)[np.array(corners)]
    corners = corners[(corners != np.roll(corners, 1, 1)).all(1)]
    body = manifold3d.Manifold(manifold3d.Mesh(np.array(points)[first].astype(np.float32), corners.astype(np.uint32)))
    if body.volume() <= 0:
        sys.exit(f"{number}.step gives no closed body")
    return number, OTHER_POD[number], body, []


def fine(solid):
    """The size of its cells, mm."""
    return min(0.2, max(0.12, round(np.ptp(np.array(solid.bounding_box()).reshape(2, 3), axis=0).max() / 300, 2)))


def main(*args):
    record = HERE / "cutters.json"
    found = json.loads(record.read_text()) if record.exists() else {}
    when, path = (BEFORE, pathlib.Path(args[1])) if args[:1] == ("--before",) else (NOW, ROOT / "docs/viewer/goggle.glb")
    asked, all_ = args[2:] if when == BEFORE else args, metal_parts(path)
    parts = [q for q in all_ if not asked or q[1] in asked or q[0] in asked]
    parts += [from_step(n) for n in OTHER_POD if when == NOW and (not asked or n in asked)]
    unknown = set(asked) - {w for q in parts for w in q[:2]} - {"threads"}
    if unknown:
        sys.exit("The 3D file has no such metal part: " + ", ".join(unknown))
    if not asked or "threads" in asked:
        holes, large = {number: tapped(solid) for number, _, solid, _ in all_}, large_threads(path, when)
        found.setdefault("threads", {})[when] = {"tapped": sum(n for n, _ in holes.values()), "no_tap": {n: shut for n, (_, shut) in holes.items() if shut}, "large": large}
        print("threads:", found["threads"][when], flush=True)
    kept, rows = {}, {} if not asked else found.get(when, {})
    for number, name, solid, others in parts:
        q = reach(solid, fine(solid), LEANS.get(name, ()))
        share = {k: round(100 * q["area"][q["kind"] == i].sum() / q["area"].sum(), 2) for i, k in enumerate(KINDS)}
        rows[number] = {"name": name, "cm2": round(q["area"].sum() / 100, 1)} | share | {"stays": stays(solid, q, others)}
        if number in OTHER_POD:
            rows[number]["tapped"], rows[number]["no_tap"] = tapped(solid)
        print(number, f"{name:28}", ", ".join(f"{k} {v:.2f}" for k, v in share.items()), "| stays", rows[number]["stays"], flush=True)
        if name in SHOWN:
            kept[name] = q
    found[when] = dict(sorted(rows.items()))
    record.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    if when == BEFORE and len(kept) == len(SHOWN):
        newer = {name: reach(solid, fine(solid), LEANS.get(name, ())) for _, name, solid, _ in metal_parts(ROOT / "docs/viewer/goggle.glb") if name in SHOWN}
        draw([(BEFORE, kept), (NOW, newer)])


if __name__ == "__main__":
    main(*sys.argv[1:])

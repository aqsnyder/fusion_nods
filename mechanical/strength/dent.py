#!/usr/bin/env python3
"""The goggle falls on concrete and lands on a corner of its chin: how deep is the dent, does the bottom cover stay tight, does the metal tear?

    python3 mechanical/strength/dent.py                      # the version in this repository: dent.json and docs/assets/img/dent.png, ten minutes
    python3 mechanical/strength/dent.py --before OLDER.glb   # the version before from its own 3D file, into the same record
    python3 mechanical/strength/dent.py --test               # held against sums by hand, two minutes

Of all the ways in which the goggle can fall, the bottom cover touches the floor first in one of five, mostly with a front corner. Nothing soft is there, and the
ring of the cover lies two millimetres behind the edge. So this corner is cut out of docs/viewer/goggle.glb and followed through the landing: cells of 0.3 mm
that yield, harden and move far (one point each, central differences), housing and cover apart from each other, a stiff floor that rubs. The rest of the goggle
stands behind it in one piece with its centre of mass right above the corner, the worst way to land. Only the pods hang on their carrier, which bends.

Needs numpy, scipy, numba, manifold3d and Pillow. README.md, "The dent", says what goes in and what is left out.
"""
import collections
import json
import pathlib
import sys
import time

import numba as nb
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "mechanical/helmet"), str(ROOT / "mechanical/onshape")]
import helmet                                               # noqa: E402
from case import PODS, WEIGHS                               # noqa: E402
from layout import BEFORE, NOW                              # noqa: E402

RECORD = HERE / "dent.json"
# everything in mm, ms, g and N, so stresses are MPa and work is mJ
E, NU, RHO = 69000.0, 0.33, 2.70e-3
FIRST, LAST, STRETCH, LATER = 276.0, 310.0, 0.12, 100.0     # 6061-T6 as in bend.py: yields, breaks (on its first section), stretched by so much; beyond that it hardens by LATER MPa for each doubling
TEAR = -0.77, 1.45, -0.47                                   # Johnson and Cook: it tears once stretched by the first + the second x exp(the third x how far it is pulled on all sides, over its stress)
CARRIER = 580.0, 1650.0                                     # N/mm and N: how far the pods' carrier bends ahead and down, and when it gives way: strength.py, bend.py
RUBS = 0.3                                                  # aluminium on concrete
HEIGHT = 1.5                                                # m, ENV-9
HEAVY = 4.0                                                 # the cells are four times as heavy as they are, so that a step may be twice as long. What stands behind them is lighter by that
CELL, SIZE, TOP = 0.3, 24.0, -14.0                          # mm: the cells, how much of the corner is followed along both sides, and up to where
LOW, HALF, FRONT = -25.6, 48.0, 96.1                        # the chin's outer faces
RING, DEEP = -23.4, 0.70                                    # the height of the ring, and its room between wall and rim
SIDES = {"left": 1, "right": -1}

G2, LAM = E / (1 + NU), E * NU / (1 + NU) / (1 - 2 * NU)
HARD = (LAST * (1 + STRETCH) - FIRST) / STRETCH
SX, SY, SZ = np.array([[-1, 1, 1, -1, -1, 1, 1, -1], [-1, -1, 1, 1, -1, -1, 1, 1], [-1, -1, -1, -1, 1, 1, 1, 1]], float)
TWIST = np.array([SX * SY, SY * SZ, SX * SZ, SX * SY * SZ])
AT = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]


# ---------------------------------------------------------------- the corner in cells
@nb.njit(cache=True)
def fill(ring, x, y, inside):
    for a in range(len(ring)):
        (x1, y1), (x2, y2) = ring[a], ring[(a + 1) % len(ring)]
        for j in range(np.searchsorted(y, min(y1, y2)), np.searchsorted(y, max(y1, y2))):
            for i in range(np.searchsorted(x, x1 + (y[j] - y1) * (x2 - x1) / (y2 - y1)), len(x)):
                inside[i, j] = not inside[i, j]


def cells(solid, x, y, z):
    out = np.zeros((len(x), len(y), len(z)), bool)
    for k, height in enumerate(z):
        layer = np.zeros((len(x), len(y)), bool)
        for ring in solid.slice(float(height)).to_polygons():
            fill(np.asarray(ring, float), x, y, layer)
        out[:, :, k] = layer
    return out


def two(path):
    """Housing and bottom cover of a 3D file."""
    solids = {name: solid for unit, name, solid in helmet.read_glb(pathlib.Path(path))[1] if unit == "head"}
    return solids["Sensor housing"], solids["Bottom cover"]


def joined(x, y, z, housing, cover):
    """Corners of the cells, the cells by their corners, which part each belongs to, what moves with the rest of the goggle, and where the wall's end stands on the cover."""
    edge = [np.append(a - (a[1] - a[0]) / 2, a[-1] + (a[1] - a[0]) / 2) for a in (x, y, z)]
    shape, grid = tuple(len(a) for a in edge), np.stack(np.meshgrid(*edge, indexing="ij"), -1).reshape(-1, 3)
    number = lambda i, j, k: np.ravel_multi_index((np.clip(i, 0, shape[0] - 1), np.clip(j, 0, shape[1] - 1), k), shape)
    of = lambda mask: np.stack([number(*(a + b for a, b in zip(np.nonzero(mask), one))) for one in AT], 1)
    wall, plate, many = of(housing), of(cover), len(grid)
    el, part = np.vstack([wall, plate + many]), np.r_[np.zeros(len(wall), int), np.ones(len(plate), int)]
    stands = np.zeros(shape, bool)
    for a in (0, 1):
        for b in (0, 1):
            i, j, k = np.nonzero(cover[:, :, :-1] & housing[:, :, 1:])
            stands[i + a, j + b, k + 1] = True
    i, j, k = np.nonzero(stands)
    here, there = number(i, j, k), np.isin(np.arange(many), plate)
    beside = [number(i - 1, j, k), number(i + 1, j, k), number(i, j - 1, k), number(i, j + 1, k)]                        # the cover's slope there, from the corners round it
    touch = np.stack([here, here + many] + [np.where(there[a], a, here) + many for a in beside], 1)
    links = sp.coo_matrix((np.ones(7 * len(el)), (np.repeat(el[:, 0], 7), el[:, 1:].ravel())), shape=(2 * many, 2 * many))
    piece = connected_components(links, False)[1][el[:, 0]]
    keep = np.isin(piece, [np.bincount(piece[part == p]).argmax() for p in (0, 1)])                                       # shavings that hang on nothing
    el, part = el[keep], part[keep]
    used = np.unique(el)
    new = np.full(2 * many, -1)
    new[used] = np.arange(len(used))
    X, touch = np.vstack([grid, grid])[used], new[touch]
    return X, new[el], part, touch[(touch >= 0).all(1)]


def corner(path, side="left", cell=CELL, size=SIZE):
    housing, cover = two(path)
    n, way = round(size / cell), SIDES[side]
    x = np.sort(way * (HALF - (np.arange(n) + 0.5) * cell))
    y, z = FRONT - (np.arange(n)[::-1] + 0.5) * cell, LOW + (np.arange(round((TOP + 1.2 - LOW) / cell)) + 0.5) * cell
    a, b = cells(housing, x, y, z), cells(cover, x, y, z)
    X, el, part, touch = joined(x, y, z, a, b & ~a)
    held = (abs(X[:, 0] - way * (HALF - n * cell)) < 1e-6) | (abs(X[:, 1] - FRONT + n * cell) < 1e-6) | (X[:, 2] > X[:, 2].max() - 1e-6)
    return X, el, part, touch, held


# ---------------------------------------------------------------- one step
@nb.njit(parallel=True, fastmath=True, cache=True)
def metal(X, V, el, S, ep, Q, F, dt, torn, work):
    """What every cell pushes its eight corners with: its stress S from how they move, with yielding; ep is how far it was stretched, torn what it has used up of what it bears."""
    for e in nb.prange(len(el)):
        x, v, J, I, B, L, g = np.empty((8, 3)), np.empty((8, 3)), np.zeros((3, 3)), np.empty((3, 3)), np.empty((8, 3)), np.zeros((3, 3)), np.empty((4, 8))
        for a in range(8):
            for c in range(3):
                x[a, c], v[a, c] = X[el[e, a], c], V[el[e, a], c]
                J[0, c] += SX[a] * x[a, c] / 8
                J[1, c] += SY[a] * x[a, c] / 8
                J[2, c] += SZ[a] * x[a, c] / 8
        for i in range(3):
            p, q = (i + 1) % 3, (i + 2) % 3
            for j in range(3):
                r, s = (j + 1) % 3, (j + 2) % 3
                I[j, i] = J[p, r] * J[q, s] - J[p, s] * J[q, r]
        det = J[0, 0] * I[0, 0] + J[0, 1] * I[1, 0] + J[0, 2] * I[2, 0]
        vol, long = 8 * det, 0.0
        for a in range(8):
            for c in range(3):
                B[a, c] = (I[c, 0] * SX[a] + I[c, 1] * SY[a] + I[c, 2] * SZ[a]) / 8 / det
                long += B[a, c] * B[a, c]
        for a in range(8):
            for i in range(3):
                for j in range(3):
                    L[i, j] += v[a, i] * B[a, j] * dt
        # the stress turns with the metal, grows with what it is stretched by, and is brought back to what the metal bears
        xy, yz, xz = (L[0, 1] - L[1, 0]) / 2, (L[1, 2] - L[2, 1]) / 2, (L[0, 2] - L[2, 0]) / 2
        a1, a2, a3, b1, b2, b3 = S[e]
        grow = LAM * (L[0, 0] + L[1, 1] + L[2, 2])
        s1 = a1 + 2 * (xy * b1 + xz * b3) + grow + G2 * L[0, 0]
        s2 = a2 + 2 * (yz * b2 - xy * b1) + grow + G2 * L[1, 1]
        s3 = a3 - 2 * (xz * b3 + yz * b2) + grow + G2 * L[2, 2]
        t1 = b1 + xy * (a2 - a1) + xz * b2 + yz * b3 + G2 * (L[0, 1] + L[1, 0]) / 2
        t2 = b2 + yz * (a3 - a2) - xy * b3 - xz * b1 + G2 * (L[1, 2] + L[2, 1]) / 2
        t3 = b3 + xz * (a3 - a1) + xy * b2 - yz * b1 + G2 * (L[0, 2] + L[2, 0]) / 2
        mean = (s1 + s2 + s3) / 3
        s1, s2, s3 = s1 - mean, s2 - mean, s3 - mean
        mises = np.sqrt(1.5 * (s1 * s1 + s2 * s2 + s3 * s3 + 2 * (t1 * t1 + t2 * t2 + t3 * t3)))
        bears = FIRST + HARD * min(ep[e], STRETCH) + LATER * max(ep[e] - STRETCH, 0.0)
        if mises > bears:
            slope = HARD if ep[e] < STRETCH else LATER
            more = (mises - bears) / (1.5 * G2 + slope)
            k = (bears + slope * more) / mises
            ep[e] += more
            work[e] += more * bears * vol
            torn[e] += more / max(0.05, TEAR[0] + TEAR[1] * np.exp(TEAR[2] * max(-1.0, min(2.0, mean / (k * mises)))))
            s1, s2, s3, t1, t2, t3 = k * s1, k * s2, k * s3, k * t1, k * t2, k * t3
        s1, s2, s3 = s1 + mean, s2 + mean, s3 + mean
        S[e, 0], S[e, 1], S[e, 2], S[e, 3], S[e, 4], S[e, 5] = s1, s2, s3, t1, t2, t3
        for a in range(8):
            F[e, a, 0] = -vol * (s1 * B[a, 0] + t1 * B[a, 1] + t3 * B[a, 2])
            F[e, a, 1] = -vol * (t1 * B[a, 0] + s2 * B[a, 1] + t2 * B[a, 2])
            F[e, a, 2] = -vol * (t3 * B[a, 0] + t2 * B[a, 1] + s3 * B[a, 2])
        # a cell with one point doesn't feel when it is twisted: weak springs do, which give way like the metal
        stiff, most = 0.04 * (LAM + G2) * vol * long / 8 * dt, 0.02 * bears * vol * np.sqrt(long / 8)
        for m in range(4):
            h0 = h1 = h2 = 0.0
            for a in range(8):
                h0, h1, h2 = h0 + TWIST[m, a] * x[a, 0], h1 + TWIST[m, a] * x[a, 1], h2 + TWIST[m, a] * x[a, 2]
            for a in range(8):
                g[m, a] = TWIST[m, a] - (h0 * B[a, 0] + h1 * B[a, 1] + h2 * B[a, 2])
            for c in range(3):
                rate = 0.0
                for a in range(8):
                    rate += g[m, a] * v[a, c]
                Q[e, m, c] = min(most, max(-most, Q[e, m, c] + stiff * rate))
                work[e] += Q[e, m, c] * rate * dt
                for a in range(8):
                    F[e, a, c] -= Q[e, m, c] * g[m, a]


@nb.njit(fastmath=True, cache=True)
def lean(X, el, one, two, cell, stiff, F):
    """Cells of housing and cover, or of one part that folds, push each other off when their middles come closer than a cell."""
    for q in range(len(one)):
        i, j, d0, d1, d2 = one[q], two[q], 0.0, 0.0, 0.0
        for a in range(8):
            d0, d1, d2 = d0 + X[el[i, a], 0] - X[el[j, a], 0], d1 + X[el[i, a], 1] - X[el[j, a], 1], d2 + X[el[i, a], 2] - X[el[j, a], 2]
        d = np.sqrt(d0 * d0 + d1 * d1 + d2 * d2) / 8
        if d < cell:
            f = stiff * (cell - d) / (64 * d)
            for a in range(8):
                F[i, a, 0], F[i, a, 1], F[i, a, 2] = F[i, a, 0] + f * d0, F[i, a, 1] + f * d1, F[i, a, 2] + f * d2
                F[j, a, 0], F[j, a, 1], F[j, a, 2] = F[j, a, 0] - f * d0, F[j, a, 1] - f * d1, F[j, a, 2] - f * d2


@nb.njit(fastmath=True, cache=True)
def across(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


@nb.njit(fastmath=True, cache=True)
def rest(X, touch, stiff, R):
    """The wall's end stands on the cover and may slide there, but not sink in, square to the cover as it lies just then."""
    for k in range(len(touch)):
        w, c, a0, a1, b0, b1 = touch[k, 0], touch[k, 1], touch[k, 2], touch[k, 3], touch[k, 4], touch[k, 5]
        a = X[a1, 0] - X[a0, 0], X[a1, 1] - X[a0, 1], X[a1, 2] - X[a0, 2]
        b = X[b1, 0] - X[b0, 0], X[b1, 1] - X[b0, 1], X[b1, 2] - X[b0, 2]
        r = X[w, 0] - X[c, 0], X[w, 1] - X[c, 1], X[w, 2] - X[c, 2]
        n = across(a, b)
        size = np.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
        gap = (r[0] * n[0] + r[1] * n[1] + r[2] * n[2]) / size
        if gap < 0:
            f = -stiff * gap / size
            r = r[0] - gap * n[0] / size, r[1] - gap * n[1] / size, r[2] - gap * n[2] / size
            p, q = across(b, r), across(r, a)
            for i in range(3):
                R[w, i] += f * n[i]
                R[c, i] -= f * n[i]
                R[a1, i] += f * p[i]
                R[a0, i] -= f * p[i]
                R[b1, i] += f * q[i]
                R[b0, i] -= f * q[i]


@nb.njit(parallel=True, fastmath=True, cache=True)
def move(X, V, F, R, first, where, m, held, n, rubs, dt, body, mass, pulls, calm):
    """Every corner goes on by a step. What is held goes with the goggle, which slows down by what pushes there. Gives the floor's push in N."""
    A = np.empty_like(X)
    for i in nb.prange(len(X)):
        for c in range(3):
            A[i, c], R[i, c] = R[i, c], 0.0
        for k in range(first[i], first[i + 1]):
            for c in range(3):
                A[i, c] += F[where[k, 0], where[k, 1], c]
    for c in range(3):
        push, heavy = pulls[c], mass
        for i in range(len(X)):
            if held[i]:
                push, heavy = push + A[i, c], heavy + m[i]
        body[c] += dt * push / heavy
    floor = 0.0
    for i in nb.prange(len(X)):
        if held[i]:
            for c in range(3):
                V[i, c] = body[c]
        else:
            for c in range(3):
                V[i, c] = body[c] + (V[i, c] - body[c]) * calm + dt * A[i, c] / m[i]
            deep = (X[i, 0] + dt * V[i, 0]) * n[0] + (X[i, 1] + dt * V[i, 1]) * n[1] + (X[i, 2] + dt * V[i, 2]) * n[2]
            if deep > 0:
                down, back = V[i, 0] * n[0] + V[i, 1] * n[1] + V[i, 2] * n[2], deep / dt
                t0, t1, t2 = V[i, 0] - down * n[0], V[i, 1] - down * n[1], V[i, 2] - down * n[2]
                k = max(0.0, 1 - rubs * back / (np.sqrt(t0 * t0 + t1 * t1 + t2 * t2) + 1e-12))
                V[i, 0], V[i, 1], V[i, 2] = (down - back) * n[0] + k * t0, (down - back) * n[1] + k * t1, (down - back) * n[2] + k * t2
                floor += back * m[i] / dt
        for c in range(3):
            X[i, c] += dt * V[i, c]
    return floor


# ---------------------------------------------------------------- the landing
def outside(el):
    """The faces of cells that no second cell has: whose, and their four corners."""
    faces = el[:, [[0, 3, 7, 4], [1, 2, 6, 5], [0, 1, 5, 4], [3, 2, 6, 7], [0, 1, 2, 3], [4, 5, 6, 7]]].reshape(-1, 4)
    _, back, often = np.unique(np.sort(faces, 1), axis=0, return_inverse=True, return_counts=True)
    alone = np.nonzero(often[back.ravel()] == 1)[0]
    return alone // 6, faces[alone]


def land(X, el, part, touch, held, way, cell=CELL, mass=300.0, hangs=None, speed=None, rubs=RUBS, press=None, longest=3.0, say=lambda *a: None):
    """From the first touch until it has left the floor again. way: where the floor is; mass: g that stop at once; hangs: g of the pods, N/mm until their carrier bends, and the N at which
    it does. press: mm/ms with which it is pushed on for that long, whatever the floor says. Gives the corner's shape afterwards, as seen from the goggle."""
    many, rho = len(X), RHO * HEAVY
    m = np.bincount(el.ravel(), minlength=many) * rho * cell ** 3 / 8
    order = np.argsort(el.ravel(), kind="stable")
    where, first = np.stack([order // 8, order % 8], 1), np.append(0, np.cumsum(np.bincount(el.ravel(), minlength=many)))
    n = np.asarray(way, float) / np.linalg.norm(way)
    speed = press or speed or np.sqrt(2 * 9.81 * HEIGHT)
    drawn, X = X, X - (X @ n).max() * n
    start, V, body = X.copy(), np.tile(n * speed, (many, 1)), n * speed
    S, Q, F, R = np.zeros((len(el), 6)), np.zeros((len(el), 4, 3)), np.zeros((len(el), 8, 3)), np.zeros((many, 3))
    ep, torn, work = np.zeros(len(el)), np.zeros(len(el)), np.zeros(len(el))
    dt, stiff, skin = 0.55 * cell / np.sqrt((LAM + G2) / rho), 0.5 * E * cell, np.unique(outside(el)[0])
    behind = 1e12 if press else max(mass - m.sum(), 1.0)
    pod, far, bent, pulls = body.copy(), np.zeros(3), np.zeros(3), np.zeros(3)
    one = two = np.zeros(0, int)
    rows, gone, t, step, left, given, begin = [], np.zeros(3), 0.0, 0, None, 0.0, time.time()
    say(f"{len(el)} cells, a step is {1e6 * dt:.0f} ns, the corner weighs {m.sum() / HEAVY:.1f} g, the floor lies along {n.round(2)}")
    while t < longest:
        if step % 100 == 0:                                 # which cells may lean on each other during the next hundred steps
            if not np.isfinite(gone).all():
                raise ArithmeticError("a cell has turned inside out")
            pairs = skin[cKDTree(X[el[skin]].mean(1)).query_pairs(cell + 0.12, output_type="ndarray")]
            apart = np.linalg.norm(drawn[el[pairs[:, 0]]].mean(1) - drawn[el[pairs[:, 1]]].mean(1), axis=1)
            pairs = pairs[(apart > 2.5 * cell) | ((part[pairs[:, 0]] != part[pairs[:, 1]]) & (apart > 1.9 * cell))]
            one, two = pairs[:, 0].copy(), pairs[:, 1].copy()
        metal(X, V, el, S, ep, Q, F, dt, torn, work)
        lean(X, el, one, two, cell, stiff, F)
        rest(X, touch, stiff, R)
        if hangs:
            far += (pod - body) * dt
            pulls = hangs[1] * (far - bent)
            size = np.linalg.norm(pulls)
            if size > hangs[2]:
                bent, pulls = bent + pulls * (1 - hangs[2] / size) / hangs[1], pulls * hangs[2] / size
            pod = pod - pulls / hangs[0] * dt
        given += dt * move(X, V, F, R, first, where, m, held, n, rubs, dt, body, behind, pulls, 1.0 if left is None else 0.999)
        t, step, gone = t + dt, step + 1, gone + body * dt
        if step % 50 == 0:
            s, moves = S.T, 0.5 * (m[~held, None] * V[~held] ** 2).sum() + 0.5 * (behind + m[held].sum()) * body @ body if not press else 0.0
            springs = ((s[:3] ** 2).sum() + 2 * (s[3:] ** 2).sum()) / (2 * G2) - NU / (2 * E) * (s[:3].sum(0) ** 2).sum()
            pods = 0.5 * hangs[0] * pod @ pod + 0.5 * hangs[1] * ((far - bent) ** 2).sum() + hangs[2] * np.linalg.norm(bent) if hangs else 0.0
            rows.append((t, gone @ n, given / 50 / dt, body @ n, moves + springs * cell ** 3 + pods + work.sum()))
            given = 0.0
            if step % 4000 == 0:
                say(f"  {t:.2f} ms: {gone @ n:.2f} mm, {np.mean([r[2] for r in rows[-20:]]):.0f} N, {body @ n:.2f} m/s, stretched {ep.max():.2f}, {time.time() - begin:.0f} s")
            if left is None and not press and body @ n < 0 and max(r[2] for r in rows[-10:]) < 1:
                left = t
            if left is not None and t > left + 0.1:
                break
    return {"drawn": drawn, "shape": drawn + X - start - gone, "el": el, "part": part, "stretched": ep, "torn": torn, "rows": np.array(rows), "way": n, "cell": cell}


# ---------------------------------------------------------------- what it did
def groove(found, path, side="left"):
    """How much wider the ring's room became, every quarter of a millimetre along the corner: where the wall stands now, and the bottom of the groove in the cover's rim."""
    way, move = SIDES[side], found["shape"] - found["drawn"]
    loop = max((p for p in two(path)[0].slice(RING).to_polygons() if p[:, 1].max() > 90 and np.ptp(p[:, 0]) < 2 * HALF - 1), key=lambda p: np.ptp(p[:, 0]))     # the wall's inside
    ring = np.vstack([loop, loop[:1]])
    along = np.append(0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1)))
    s = np.arange(0, along[-1], 0.25)
    at = np.stack([np.interp(s, along, ring[:, c]) for c in (0, 1)], 1)
    ahead = np.stack([np.interp((s + 0.1) % along[-1], along, ring[:, c]) - np.interp((s - 0.1) % along[-1], along, ring[:, c]) for c in (0, 1)], 1)
    square = np.stack([ahead[:, 1], -ahead[:, 0]], 1) / np.linalg.norm(ahead, axis=1)[:, None]
    middle = (loop.max(0) + loop.min(0)) / 2
    square *= np.sign((square * (at - middle)).sum(1))[:, None]                                # out of the chin
    near = (way * at[:, 0] > HALF - SIZE + 7) & (at[:, 1] > FRONT - SIZE + 7)
    at, square = at[near], square[near]

    def moved(which, spots):
        mine = np.unique(found["el"][found["part"] == which])
        far, i = cKDTree(found["drawn"][mine]).query(spots, k=12)
        weight = np.where(far < 1.6 * found["cell"], 1 / (far + 0.1 * found["cell"]) ** 2, 0)
        return (move[mine[i]] * weight[:, :, None]).sum(1) / weight.sum(1)[:, None]
    wider = []
    for z in (RING - 0.3, RING, RING + 0.3):
        wall, rim = np.c_[at, np.full(len(at), z)], np.c_[at - DEEP * square, np.full(len(at), z)]
        wall, rim = wall + moved(0, wall), rim + moved(1, rim)
        wider.append(((wall - rim)[:, :2] * square).sum(1) - DEEP)
        if z == RING:
            stands = wall[:, :2], rim[:, :2]
    return at, np.array(wider), stands


def lands(path, many=20000):
    """Which part touches a flat floor first: its share in % of all the ways in which the goggle can fall."""
    points, whose = [], []
    for unit, name, solid in helmet.read_glb(pathlib.Path(path))[1]:
        if unit != "pack" and not solid.is_empty() and "flex" not in name.lower():
            hull = np.asarray(solid.hull().to_mesh().vert_properties)[:, :3]
            points.append(hull)
            whose += [name.split(",")[0]] * len(hull)
    points, whose = np.vstack(points), np.array(whose)
    k = np.arange(many) + 0.5
    z, turn = 1 - 2 * k / many, np.pi * (1 + 5 ** 0.5) * k
    down = np.c_[np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z]
    hit = np.concatenate([(d @ points.T).argmax(1) for d in np.array_split(down, 40)])
    return {name: round(100 * n / many, 1) for name, n in collections.Counter(whose[hit]).most_common(8)}


def draw(found, path, side="left", scale=44):
    """Two cuts through the corner after the landing, its cells coloured by how far they stretched, thin lines where the metal stood before, the ring in its room."""
    from PIL import Image, ImageDraw, ImageFont
    way, el, before, after = SIDES[side], found["el"], found["drawn"], found["shape"]
    sheet = Image.new("RGB", (1840, 860), "white")
    pen = ImageDraw.Draw(sheet)
    pen.fontmode = "L"
    big, small = ImageFont.load_default(27), ImageFont.load_default(22)
    hot = lambda s: tuple(int(a + (b - a) * min(s / 0.3, 1)) for a, b in zip((222, 222, 222), (196, 40, 20))) if s > 0.002 else (226, 226, 226)
    middle = before[el].mean(1)

    def cut(chosen, four, flat, left, foot, low):
        put = lambda p: [(left + scale * (a - low[0]), foot - scale * (b - low[1])) for a, b in p]
        chosen, seen = chosen & (flat(middle) > low).all(1), collections.Counter()
        for e in np.nonzero(chosen)[0]:
            pen.polygon(put(flat(after[el[e][four]])), fill=hot(found["stretched"][e]))
        for e in np.nonzero(chosen)[0]:
            corners = [tuple(q) for q in flat(before[el[e][four]]).round(3)]
            for a, b in zip(corners, corners[1:] + corners[:1]):
                seen[min(a, b), max(a, b)] += 1
        return put, [line for line, often in seen.items() if often == 1]

    at, _, (wall, rim) = groove(found, path, side)
    level = middle[np.abs(middle[:, 2] - RING).argmin(), 2]
    put, lines = cut(np.abs(middle[:, 2] - level) < 1e-6, [0, 1, 2, 3], lambda p: np.c_[way * p[:, 0], p[:, 1]], 60, 820, (HALF - 17, FRONT - 16.6))
    there = ((np.stack([wall, rim]) * (way, 1)) > (HALF - 17, FRONT - 16.6)).all((0, 2))
    pen.polygon(put(np.vstack([wall[there], rim[there][::-1]]) * (way, 1)), fill=(0, 184, 148))
    for a, b in lines:
        pen.line(put([a, b]), fill=(60, 60, 60), width=1)
    four, slant = ([0, 2, 6, 4] if way > 0 else [1, 3, 7, 5]), np.array([way, 1]) / np.sqrt(2)
    end = (HALF + FRONT) / np.sqrt(2)
    put, lines = cut(np.abs((HALF - way * middle[:, 0]) - (FRONT - middle[:, 1])) < found["cell"] / 2, four, lambda p: np.c_[p[:, :2] @ slant, p[:, 2]], 960, 700, (end - 18, LOW - 0.9))
    k = np.abs((HALF - way * at[:, 0]) - (FRONT - at[:, 1])).argmin()
    a, b = wall[k] @ slant, rim[k] @ slant
    pen.polygon(put([(b, RING - 0.6), (a, RING - 0.6), (a, RING + 0.6), (b, RING + 0.6)]), fill=(0, 184, 148))
    for p, q in lines:
        pen.line(put([p, q]), fill=(60, 60, 60), width=1)
    pen.text((60, 24), "Cut at the height of the ring, seen from above", fill=(25, 25, 25), font=big)
    pen.text((960, 24), "Cut along the diagonal, the floor at the lower right", fill=(25, 25, 25), font=big)
    for k in range(7):
        pen.rectangle((960 + 62 * k, 772, 960 + 62 * (k + 1), 796), fill=hot(0.05 * k + 1e-6))
        pen.text((960 + 62 * k + 31, 802), f"{5 * k} %" if k < 6 else "30 % or more", fill=(90, 90, 90), font=small, anchor="ma" if k < 6 else "la")
    pen.text((960, 738), "The metal was stretched by", fill=(90, 90, 90), font=small)
    sheet.save(ROOT / "docs/assets/img/dent.png", optimize=True)


# ---------------------------------------------------------------- does it calculate right?
def test():
    """A bar that is pressed, a plate that is bent, a block that lands on its corner: against sums by hand."""
    good, none = [], np.zeros((0, 6), int)

    def row(what, got, right, within):
        good.append(abs(got - right) <= within * abs(right))
        print(f"{'ok ' if good[-1] else 'NO '} {what}: {got:.4g}, by hand {right:.4g}")

    def block(nx, ny, nz, cell, full=lambda i, j, k: np.ones(len(i), bool)):
        i, j, k = (a.ravel() for a in np.meshgrid(np.arange(nx), np.arange(ny), np.arange(nz), indexing="ij"))
        there = full(i, j, k)
        i, j, k = i[there], j[there], k[there]
        el = np.stack([np.ravel_multi_index((i + a, j + b, k + c), (nx + 1, ny + 1, nz + 1)) for a, b, c in AT], 1)
        used, new = np.unique(el, return_inverse=True)
        return cell * np.stack(np.unravel_index(used, (nx + 1, ny + 1, nz + 1)), 1), new.reshape(-1, 8)

    X, el = block(4, 4, 12, 0.3)
    found = land(X, el, np.zeros(len(el), int), none, X[:, 2] > 3.6 - 1e-6, (0, 0, -1), 0.3, press=0.5, rubs=0, longest=0.75)
    gone, push = found["rows"][:, 1], found["rows"][:, 2]
    for share in (0.03, 0.06, 0.10):
        true = -np.log(1 - share)
        row(f"MPa on the first section of a bar pressed by {100 * share:.0f} %", push[np.abs(gone - 3.6 * share) < 0.03].mean() / 1.44, (FIRST + HARD * (true - FIRST / E)) / (1 + HARD / E) / (1 - share), 0.03)
    for n in (2, 4):                                        # 1.2 mm thick, 2.4 wide, held at one end, with a foot at the other that stands on the floor
        cell = 1.2 / n
        X, el = block(10 * n, 2 * n, 4 * n, cell, lambda i, j, k: (k >= 3 * n) | (i >= 9 * n))
        found = land(X, el, np.zeros(len(el), int), none, X[:, 0] < 1.2 + 1e-6, (0, 0, -1), cell, press=1.0, rubs=0, longest=2.2)
        gone, push, arm = found["rows"][:, 1], found["rows"][:, 2], 10.2
        row(f"N/mm of a plate of {n} cells, as long as it springs", push[np.abs(gone - 0.2) < 0.1].mean() / 0.2, 3 * E * 2.4 * 1.2 ** 3 / 12 / arm ** 3, 0.2)
        row("N at which it folds, wide as it is", push[gone > 1.5].mean(), 2 / np.sqrt(3) * FIRST * 2.4 * 1.2 ** 2 / 4 / arm, 0.15)
    X, el = block(6, 6, 12, 0.5)                            # a bar of 3 x 3 x 6 mm stops 100 g: all of it goes into pressing the bar together
    found, brings = land(X, el, np.zeros(len(el), int), none, X[:, 2] > 5.99, (0, 0, -1), 0.5, mass=100, rubs=0, longest=1.0), 100 * 9.81 * HEIGHT
    true = (np.sqrt(FIRST ** 2 + 2 * HARD * brings / 54) - FIRST) / HARD
    row("mm by which a bar is shorter that stopped 100 g", (found["drawn"] - found["shape"])[:, 2].min() * -1, 6 * (1 - np.exp(-true)), 0.05)
    row("mJ there are afterwards, of those the 100 g brought", found["rows"][-1, 4], brings, 0.03)
    print("all within their limits" if all(good) else f"{len(good) - sum(good)} are off")
    return 0 if all(good) else 1


def main(*args):
    if "--test" in args:
        return test()
    when, path = (BEFORE, pathlib.Path(args[1])) if args[:1] == ("--before",) else (NOW, ROOT / "docs/viewer/goggle.glb")
    grams, centre = WEIGHS[when]["goggle"]
    X, el, part, touch, held = corner(path)
    spot = X[(X @ (np.array([HALF - 2, FRONT - 2, LOW]) - centre)).argmax()]
    found = land(X, el, part, touch, held, spot - centre, mass=grams - PODS, hangs=(PODS, CARRIER[0], CARRIER[1]), say=print)
    _, wider, _ = groove(found, path)
    volume, rows = CELL ** 3, found["rows"]
    ring = json.loads((HERE / "squeeze.json").read_text())[when]["Bottom cover"]                 # at the tightest, the usual and the loosest sizes: its room, and how hard it is squeezed
    still = [round(100 - (100 - s) * (1 + wider[1].max() / room)) for room, s in zip(ring["room_mm"], ring["squeezed_percent"])]
    here = {"lands first, %": lands(path), "dent, mm": round(float(rows[:, 1].max()), 2), "of it stays, mm": round(float(((found["drawn"] - found["shape"]) @ found["way"]).max()), 2),
            "N, most": round(float(np.convolve(rows[:, 2], np.ones(8) / 8, "valid").max()), -2), "ms until it stands still": round(float(rows[rows[:, 1].argmax(), 0]), 2),
            "room of the ring, mm wider": [round(float(v), 2) for v in (wider.min(), wider[1].max(), wider.max())],
            "ring squeezed, %": ring["squeezed_percent"], "where its room is widest": still}
    for which, name in enumerate(("housing", "bottom cover")):
        mine = part == which
        here[name] = {"stretched by more than 12 %, mm3": round(float((found["stretched"][mine] > STRETCH).sum() * volume), 1), "used up of what it bears": round(float(found["torn"][mine].max()), 2)}
    record = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    record[when] = here
    RECORD.write_text(json.dumps({k: record[k] for k in (BEFORE, NOW) if k in record}, indent=1) + "\n")
    print(json.dumps(here, indent=1))
    if when == NOW:
        draw(found, path)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))

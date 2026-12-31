#!/usr/bin/env python3
"""One of the battery's four cells fails, in a closed case at the back of the head: does the case burst, and do the other three go as well?

    python3 mechanical/heat/cell.py                     # cell.json beside this file; two minutes
    python3 mechanical/heat/cell.py --before OLDER.glb    # the same for the 3D file of the version before. Each draws docs/assets/img/cell-fails.svg with both
    python3 mechanical/heat/cell.py --test              # what the program makes of cells and packs that others have measured

A lithium-ion cell that fails lets its gas out within a fraction of a second, throws out half of what is in it, burns and stays hot. So there are two calculations. The first
follows the gas: how high does the pressure get in the room that the pack has, through the ways and the openings that it has? The second follows the heat through a cut across
the pack: how hot do the cells beside it get, when the hot gas and dust get out and when they stay in? What goes in stands in README.md, with its sources.

Needs manifold3d, numpy, scipy and pypardiso, and 1 GB of memory.
"""
import concurrent.futures
import json
import multiprocessing
import pathlib
import sys

import numpy as np
from scipy import ndimage, sparse
from scipy.integrate import solve_ivp

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mechanical/onshape"))
from layout import BEFORE, NOW  # noqa: E402

# ---------------------------------------------------------------- a cell that fails
ENERGY = 18.0                           # Wh in one of ours, full
# What the US mine safety institute measured with one cell of 11.7 Wh in closed cans of so many ml free space: highest pressure, bar, and its fastest rise, bar/s; three tests each
TESTED = 11.7
CANS = {92.5: ((192, 231), (1450, 2530)), 168: ((140, 165), (1170, 1730)), 267: ((70.9, 110), (366, 704)), 685: ((43.4, 46.2), (172, 337)), 1278: ((24.1, 25.9), (138, 185))}
MOLES = 0.42 / TESTED                   # of gas for each Wh, from the same tests
GAMMA, MOL, HOT = 1.25, 0.030, 900      # of that gas: ratio of its specific heats, kg/mol with the electrolyte's vapour, K. Hotter or lighter gas would leave faster
RISES = 0.010                           # s until it comes out at full strength: those tests were recorded a hundred times a second, and no two readings show it beginning faster
LEAVES = 0.6                            # of what would flow through an opening without edge and friction. The dust that flies along makes the gas heavier
HEAT = 98.0, 0.33                       # kJ for each cell, and the share of it that stays in its body. The highest that was measured with cells of 5 Ah; the lowest is 82 and 0.17
SETS_OFF = 172                          # degrees C at which cells of this kind go by themselves within minutes, the lowest of two kinds
DEEP = 1.0                              # mm under its can, where a cell is judged: a skin that gets hot for a moment doesn't set it off, some windings of what is in it do
BORNE = 133                             # degrees C that good cells beside a failing one have borne in NASA's test
CASES = {"likely": (22, 3, 25), "worst": (32, 7, 60), "kept in": (32, 66, 25)}      # kJ left in its body, kJ of gas and dust that settle inside, degrees C before: usual, the hottest day, no opening

# ---------------------------------------------------------------- our pack
CELL = 0.2                              # mm
VALVE = 6 * np.pi / 4 * 1.8 ** 2        # mm2: the holes under the small valve
BOARD = 2.0                             # ml that board E and its parts take, which the 3D file's reader leaves out
PLATE, MICA, PAPER = "Blow-out plate", "Mica paper", "Fibre paper"         # names in the model
STICKS = 2.0, 6.0                       # bar at which a plate lets go: its O-ring's friction after a long rest and two drops of silicone; and if years without grease have tripled that
SLIDES = 2.3                            # mm that a plate moves before gas gets past it, and the lid
BENDS = {BEFORE: 3.5, NOW: 3.7}         # bar from within at which metal begins to stay bent (../strength/, "In an aircraft's hold")
# The lid: mm2, mm round it, g, bar at which its M2 screws tear: eight of ordinary stainless steel, now seven of titanium
LID = {BEFORE: (8024, 358, 45, 8 * 500 * 2.07 / 8024 * 10), NOW: (8171, 362, 42, 7 * 895 * 2.07 / 8171 * 10)}
SLEEVE = 0.1                            # mm of mica paper round each cell, since v0.15
AIR = 1.013                             # bar
RESISTS, NECK = 0.0128, 0.5 * 0.2       # ohm of a cell, from its data sheet, and mm2 of the neck in the strip to each cell, since v0.15


def strength(energy=ENERGY):
    """How strongly a cell of so many Wh lets its gas out: the weakest, middle and strongest test, in kW. One kW raises the pressure in a closed litre by 10 bar a second."""
    each = sorted(ml * 1e-6 * rise * 1e5 / 1e3 for ml, (_, rises) in CANS.items() for rise in (*rises, sum(rises) / 2))
    return [q * energy / TESTED for q in (each[0], float(np.median(each)), each[-1])]


def whole(energy=ENERGY):
    """What it raises the pressure by in all, in kJ, a mean of the same tests: pressure times free space."""
    return float(np.mean([ml * 1e-6 * (sum(peak) / 2 - AIR) * 1e5 / 1e3 for ml, (peak, _) in CANS.items()])) * energy / TESTED


def through(area, p, rho, behind):
    """kg/s of gas of this pressure (Pa) and density through so many mm2 against the pressure behind."""
    if p <= behind:
        return 0.0
    g, soft = GAMMA, min(1.0, (p - behind) / 1000)                                  # below 0.01 bar in step with the difference, not with its root, which no solver likes
    r = max(min(behind, p - 1000) / p, (2 / (g + 1)) ** (g / (g - 1)))
    return soft * LEAVES * area * 1e-6 * np.sqrt(max(2 * g / (g - 1) * p * rho * (r ** (2 / g) - r ** ((g + 1) / g)), 0))


def burst(size, plates, kw, below=False, valve=VALVE):
    """The highest pressure above the air, in bar, in the pack's upper and lower room, and what became of the plates over the upper one: each is mm2 of its opening, mm round it, g and
    the bar at which it lets go. The valve sits in the lower room. The cell lets go into the upper room, or from its bottom into the lower one."""
    g, a = GAMMA, AIR * 1e5
    V = np.array([size["upper"], size["lower"]]) * 1e-6
    heat = g / (g - 1) * 8.314 * HOT / MOL                                          # J/kg of what comes out of the cell
    comes = kw * 1e3 / (g - 1) / heat                                               # kg/s

    def flows(t, y):
        m, E, x, v = y[:2], y[2:4], y[4::2], y[5::2]
        p, rho = (g - 1) * E / V, m / V
        dm, dE, moves = np.zeros(2), np.zeros(2), np.zeros(2 * len(plates))

        def flow(i, j, area):
            n = through(area, p[i], rho[i], a if j is None else p[j])
            q = n * g / (g - 1) * p[i] / rho[i]
            dm[i] -= n
            dE[i] -= q
            if j is not None:
                dm[j] += n
                dE[j] += q
        flow(0, 1, size["way"])
        flow(1, 0, size["way"])
        flow(1, None, valve)
        for k, (area, round_, grams, holds) in enumerate(plates):
            gone = x[k] * 1e3 - SLIDES
            flow(0, None, min(area, round_ * max(0.0, gone)))
            force = (p[0] - a - (holds * 1e5 if gone < 0 else 0)) * area * 1e-6
            moves[2 * k:2 * k + 2] = max(v[k], 0.0), force / (grams * 1e-3) if (x[k] > 0 or force > 0) and x[k] < 0.05 else 0.0
        dm[int(below)] += comes * min(1.0, t / RISES)
        dE[int(below)] += comes * min(1.0, t / RISES) * heat
        return np.concatenate([dm, dE, moves])

    lasts = whole() / kw + RISES / 2 if not plates else 0.04                        # with an opening the highest pressure comes within the first hundredths of a second
    start = np.concatenate([V * 1.18, a * V / (g - 1), np.zeros(2 * len(plates))])
    got = solve_ivp(flows, (0, lasts), start, method="LSODA", rtol=1e-6, atol=np.concatenate([V * 1e-6, a * V * 1e-6, [1e-9, 1e-6] * len(plates)]),
                    max_step=1e-5 if plates else lasts / 200, first_step=1e-9)
    p = (g - 1) * got.y[2:4] / V[:, None] / 1e5 - AIR
    found = {"upper": round(float(p[0].max()), 1), "lower": round(float(p[1].max()), 1)}
    for k in range(len(plates)):
        open_ = got.y[4 + 2 * k] * 1e3 > SLIDES
        found |= {"opens after, ms": round(float(got.t[np.argmax(open_)]) * 1e3, 1) if open_.any() else None, "flies at, m/s": round(float(got.y[5 + 2 * k, -1]))}
    return found


def feeds():
    """A failed cell is a short circuit for its neighbour in the pair, which has about as much resistance outside as within. A that flow, s until the neighbour is so hot by itself that it
    goes too, and ms until the neck in a strip has melted: 0.5 x 0.2 mm of nickel take 2.6e4 A2s for each mm4, molten."""
    amps = 4.2 / (2 * RESISTS)
    warms_ = amps ** 2 * RESISTS / (INNER[1] * np.pi / 4 * 21.55 ** 2 * 70 * 1e-3)  # K/s
    return {"A": round(amps), "K/s": round(warms_, 1), "s": round((SETS_OFF - 40) / warms_), "neck melts after, ms": round(2.6e4 * NECK ** 2 / amps ** 2 * 1e3)}


# ---------------------------------------------------------------- the pack in the 3D file
def pack(path):
    """The pack in cells of 0.2 mm, [z, f, x], its corner, the names of its parts, and each part's name, box and ml. The mica paper is left out, it is thinner than such a cell."""
    sys.path[:0] = [str(HERE.parent / "strength"), str(HERE.parent / "helmet")]
    import helmet
    import water
    water.CELL = CELL
    parts = [q for q in helmet.read_glb(path, pack=True)[1] if not q[2].is_empty() and q[0] == "pack" and not q[1].startswith(MICA)]
    parts.sort(key=lambda q: q[1].startswith("O-ring"))
    cells, low = water.fill([(name, s) for _, name, s in parts])
    return cells, low, ["air"] + [name for _, name, _ in parts], [(name, np.array(s.bounding_box()), s.volume() / 1000) for _, name, s in parts]


def inner(cells):
    """The cells of air inside. What is narrower than 0.6 mm doesn't count as a way out: threads and seals are only drawn plain."""
    air = cells == 0
    rooms = ndimage.label(ndimage.binary_erosion(air))[0]
    size = np.bincount(rooms.ravel())
    size[[0, rooms[2, 2, 2]]] = 0
    return ndimage.binary_dilation(rooms == size.argmax()) & air


def room(cells, low, names, parts):
    """The pack's free room above and below the cells, in ml, each with half of what is beside them; the narrowest way along them, in mm2; and its plates: opening, mm2, round it, mm, g."""
    cell = next(box for name, box, _ in parts if name.startswith("Cell"))
    z0, z1 = (round((cell[k] - low[2]) / CELL) for k in (2, 5))
    each = inner(cells).sum((1, 2)) * CELL ** 2                                     # mm2 at each height
    above, beside, below = (each[q].sum() * CELL / 1000 for q in (slice(z1, None), slice(z0, z1), slice(None, z0)))
    found = {"upper": round(float(above + beside / 2), 1), "lower": round(float(below + beside / 2 - BOARD), 1), "way": round(float(np.sort(each[z0 + 5:z1 - 5])[7]))}
    metal = np.array([n in ("Battery tray", "Battery lid") for n in names])
    for name, box, ml in parts:
        if name == PLATE:
            u, v = (((box[k:k + 3] - low) / CELL).round().astype(int) for k in (0, 3))
            opening = min((~metal[cells[k, u[1]:v[1], u[0]:v[0]]]).sum() for k in range(u[2] - round(1.4 / CELL), u[2])) * CELL ** 2
            found.setdefault("plates", []).append((round(float(opening)), round(float(2 * (box[3] - box[0] + box[4] - box[1]) * 0.92)), round(float(ml * 2.7), 2)))
    return found


# ---------------------------------------------------------------- the heat, in a cut across the cells
METAL, OTHER, INNER, CAN = (167, 2.43), (0.3, 1.5), (1.0, 2.65), (45, 3.6)          # W/mK and J/cm3K of 6061, of board, rubber and wires, of what is wound up in a cell, and of its steel can
GAS, SHINES = (0.045, 0.0008), 0.6      # of what is between them, cold: a quarter of that gas is hydrogen, which makes it conduct better than air. And how much of what a black face shines, theirs do
FIBRES = 0.2, 7.2e-11                   # J/cm3K of fibre paper, and W/mK for each K3 by what shines through it: with the air in its pores that gives its maker's 0.05 at 200 degrees C to 0.16 at 800
NARROW = 3.0                            # mm: across a narrower gap the two faces shine at each other, across a wider one at all others
LEFT = 0.5                              # of its mass is left in a cell that has failed
OUTSIDE = 10.0                          # W/m2K by the air outside, and the radiation on top of it


def cut(cells, low, names, z):
    """The cut across the pack at this height: 0 outside, 1 air inside, 2 metal, 3 other things, 4 fibre paper, 10 to 13 the cells, from the wearer's right to the left."""
    flat = cells[int((z - low[2]) / CELL)]
    kind = np.zeros(flat.shape, int)
    rooms = ndimage.label(flat == 0)[0]
    kind[(flat == 0) & (rooms != rooms[0, 0])] = 1
    for i, n in enumerate(names):
        if i and not n.startswith(("Cell", "Battery plug", "Battery cable")):
            kind[flat == i] = 2 if n in ("Battery tray", "Battery lid") else 4 if n.startswith(PAPER) else 3
    who = [i for i, n in enumerate(names) if n.startswith("Cell") and (flat == i).any()]
    for m, i in enumerate(sorted(who, key=lambda i: np.where(flat == i)[1].mean())):
        kind[flat == i] = 10 + m
    return kind


def warms(kind, fails, body, stays=0.0, starts=25.0, lasts=900.0, size=CELL, long=70.0, sleeve=None, deep=DEEP):
    """One cell of a cut has just failed: `body` kJ are left in it, and `stays` kJ of its gas and dust have settled on every face inside. The course of time in s; and at each moment, in
    degrees C, the hottest place so `deep` in each cell and its mean, and the mean of the metal. `long` mm is the length that shares the heat; `sleeve` mm of mica paper round each cell."""
    from pypardiso import PyPardisoSolver
    act = kind > 0
    N = int(act.sum())
    index = np.full(kind.shape, -1)
    index[act] = np.arange(N)
    k, rc = (np.zeros(kind.shape) for _ in range(2))
    for what, (a, b) in ((1, GAS), (2, METAL), (3, OTHER), (4, (GAS[0], FIBRES[0]))):
        k[kind == what], rc[kind == what] = a, b
    can = np.zeros(kind.shape, bool)
    here = [m for m in range(10, kind.max() + 1) if (kind == m).any()]
    for m in here:
        mine = kind == m
        rim = mine & ~ndimage.binary_erosion(mine)
        k[mine], rc[mine] = INNER[0], INNER[1] * (LEFT if m == 10 + fails else 1)
        k[rim], rc[rim] = CAN[0], CAN[1] * 0.2 / size                               # the can is 0.2 mm thick
        can |= rim
    holds = (rc * size ** 2 * 1e-3)[act]                                            # J/K for each mm of the cells' length
    T = np.full(N, float(starts))
    mine = index[kind == 10 + fails]
    T[mine] += body * 1e3 / long / holds[mine].sum()
    air = kind == 1
    gap = 2 * size * ndimage.grey_dilation(ndimage.distance_transform_edt(air), size=2 * round(1 / size) + 1)                                                    # mm: how wide it is, near there
    solid = (kind == 2) | (kind >= 10)
    faces = index[solid & ndimage.binary_dilation(air)]
    if stays:
        T[faces] += stays * 1e3 / long / holds[faces].sum()
    faces = index[solid & ndimage.binary_dilation(air & (gap >= NARROW))]
    across = np.where(kind == 4, FIBRES[1], 4 / (2 / SHINES - 1) * 5.67e-8 * np.where(air & (gap < NARROW), gap, 0) * 1e-3)[act]                                 # times K3, W/mK
    pairs = []                                                                      # neighbours in the cut, and what holds back between them besides their own stuff, m2K/W
    for axis in (0, 1):
        a, b = (tuple(slice(*s) if q == axis else slice(None) for q in (0, 1)) for s in ((None, -1), (1, None)))
        both = act[a] & act[b]
        i, j = index[a][both], index[b][both]
        edge = (can[a] & (kind[b] < 10) | can[b] & (kind[a] < 10))[both]
        pairs.append((i, j, edge * (sleeve or 0) * 1e-3 / 0.25))
        pairs[-1] += (tuple((index[p][act[p] & (kind[q] == 0)]) for p, q in ((a, b), (b, a))),)
    solver, flat, gas = PyPardisoSolver(mtype=2), k[act], (air | (kind == 4))[act]
    t, step, course, inside = 0.0, 0.05, [], [index[ndimage.binary_erosion(kind == m, iterations=max(1, round(deep / size)))] for m in here]
    while True:
        course.append([t] + [T[q].max() for q in inside] + [T[index[kind == m]].mean() for m in here] + [T[index[kind == 2]].mean()])
        if t >= lasts:
            return np.array(course)
        K = T + 273
        conducts = flat * np.where(gas, (K / 298) ** 0.8, 1) + across * K ** 3
        diagonal, right, rows, columns, values = holds / step, holds / step * T, [], [], []
        diagonal = diagonal.copy()
        for i, j, holds_back, bare in pairs:
            g = 1e-3 / (size * 1e-3 * (0.5 / conducts[i] + 0.5 / conducts[j]) + holds_back) * size * 1e-3
            rows += [i, j]
            columns += [j, i]
            values += [-g, -g]
            np.add.at(diagonal, i, g)
            np.add.at(diagonal, j, g)
            for q in bare:
                out = (OUTSIDE + 0.85 * 5.67e-8 * (K[q] ** 2 + (starts + 273) ** 2) * (K[q] + starts + 273)) * size * 1e-6
                np.add.at(diagonal, q, out)
                np.add.at(right, q, out * starts)
        if len(faces):                                                              # the faces inside shine at each other: each at the mean of all
            mean = (K[faces] ** 4).mean() ** 0.25
            shine = SHINES * 5.67e-8 * (K[faces] ** 2 + mean ** 2) * (K[faces] + mean) * size * 1e-6
            np.add.at(diagonal, faces, shine)
            np.add.at(right, faces, shine * (mean - 273))
        A = sparse.coo_matrix((np.concatenate(values + [diagonal]), (np.concatenate(rows + [np.arange(N)]), np.concatenate(columns + [np.arange(N)]))), shape=(N, N)).tocsr()
        T = solver.solve(sparse.triu(A).tocsr(), right)
        t += step
        step = min(step * 1.15, 8.0)


def worst(course, fails):
    """Of the cells beside it: the hottest place and when, from when on it is hot enough to go too, the highest mean, and how warm the case gets."""
    n = (course.shape[1] - 2) // 2
    others = [m for m in range(n) if m != fails]
    top = max(others, key=lambda m: course[2:, 1 + m].max())                        # the first moments belong to dust that has just settled
    goes = course[2:, 1 + top] > SETS_OFF
    return {"hottest": round(float(course[2:, 1 + top].max())), "after": round(float(course[2 + course[2:, 1 + top].argmax(), 0])),
            "goes too after": round(float(course[2 + goes.argmax(), 0])) if goes.any() else None, "mean": round(max(float(course[:, 1 + n + m].max()) for m in others)),
            "case": round(float(course[2:, -1].max())), "case after 5, 10, 30, 60 s": [round(float(np.interp(s, course[:, 0], course[:, -1]))) for s in (5, 10, 30, 60)]}


# ---------------------------------------------------------------- what others have measured
def bricks(size=0.2):
    """NASA's trial: cells of 18.6 mm in bores of a 6061 block that leave 0.5 mm of metal between them, each in a sleeve of mica paper. A cut with the failing cell and six round it."""
    pitch, r, bore = 19.1, 9.3, 9.5
    wide = int(3.2 * pitch / size)
    y, x = (np.mgrid[:wide, :wide] - wide / 2 + 0.5) * size
    kind = np.where(np.hypot(x, y) < 1.55 * pitch, 2, 0)
    for m, (a, b) in enumerate([(0, 0)] + [(pitch * np.cos(q), pitch * np.sin(q)) for q in np.arange(6) * np.pi / 3]):
        d = np.hypot(x - a, y - b)
        kind[d < bore], kind[d < r] = 1, 10 + m
    return kind


def test():
    weak, middle, strong = strength()
    print(f"One of our cells lets its gas out with {weak:.0f}, {middle:.0f}, {strong:.0f} kW (weakest, middle, strongest of 15 tests), {whole():.1f} kJ in all, so within {whole() / middle:.2f} s")
    gas = middle * 1e3 / (GAMMA * 8.314 * HOT / MOL)
    print(f"  that is {1e3 * gas:.0f} g of gas a second. Measured with two other cells, gas and dust: 30 to 300 on the mean")
    for area in (12.3, 40.0):
        print(f"  a cell with {area} mm2 of openings of its own and 20 bar in it gives {GAMMA / (GAMMA - 1) * 0.25 * through(area, 21e5, 21e5 * MOL / 8.314 / HOT, 1e5) * 8.314 * HOT / MOL / 1e3 / LEAVES:.0f} kW")
    kind = bricks()
    for body in (16, 23):
        course = warms(kind, 0, body, starts=40, long=65, sleeve=0.1, deep=0.2)
        print(f"  NASA's block, {body} kJ left in a cell of 12.6 Wh: the cells round it get {course[:, 2:8].max() - 40:.0f} K warmer at their hottest place, their means {course[:, 9:15].max() - 40:.0f} K. Measured: 77 to 94 on the can")


def one(job):
    import os
    os.environ["MKL_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
    name, what, *more = job
    return name, globals()[what](*more)


def likely(area):
    """Plates of the next version's kind over an opening of so many mm2: what they measure round it, and their weight."""
    return [(area, 5.4 * area ** 0.5, 1.6 * area / 240, STICKS[0])]


def draw(both):
    INK, SOFTER, HAIR, GREY, BLUE = "#191919", "#666666", "#dddddd", "#9a9a9a", "#257de0"
    top, high, left, wide, right, out = 60, 300, 48, 330, 560, []
    x = lambda area: left + np.log10(area / 10) / 2 * wide
    y = lambda bar: top + high - np.log10(bar) / np.log10(200) * high
    u, v = lambda s: right + s / 900 * wide, lambda c: top + high - c / 300 * high

    def text(at, up, words, ink=INK, more=""):
        out.append(f'<text x="{at:.0f}" y="{up:.0f}" fill="{ink}"{more}>{words}</text>')

    def grid(x0, up, words):
        out.append(f'<path d="M{x0} {up:.1f}h{wide}" stroke="{HAIR}"/>')
        text(x0 - 8, up + 5, words, SOFTER, ' text-anchor="end"')

    def limit(x0, up, words):
        out.append(f'<path d="M{x0} {up:.1f}h{wide}" stroke="{SOFTER}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        for k, line in enumerate(words):
            text(x0 + wide + 8, up + 5 + 17 * (k - (len(words) - 1) / 2), line, SOFTER)

    def line(points, colour, more=""):
        out.append(f'<path d="M{"L".join(f"{a:.1f} {b:.1f}" for a, b in points)}" fill="none" stroke="{colour}" stroke-width="2.5" stroke-linejoin="round"{more}/>')

    def dot(a, b, colour):
        out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5" fill="{colour}" stroke="#ffffff" stroke-width="2"/>')
    later = both[NOW]
    text(12, 20, "The highest pressure in the case, bar", more=' font-weight="bold"')
    for bar in (1, 3, 10, 30, 100):
        grid(left, y(bar), f"{bar}")
    for area in (10, 30, 100, 300, 1000):
        text(x(area), top + high + 20, f"{area}", SOFTER, ' text-anchor="middle"')
    text(left, top + high + 42, "Opening above the cells, mm\u00b2", SOFTER)
    limit(left, y(LID[BEFORE][3]), (f"{BEFORE}: the lid's", "screws tear"))
    limit(left, y(BENDS[NOW]), ("the lid stays", "bent"))
    sweep = [(float(a), q) for a, q in later["by opening"].items()]
    out.append(f'<path d="M{"L".join(f"{x(a):.1f} {y(q[0]):.1f}" for a, q in sweep)}L{"L".join(f"{x(a):.1f} {y(q[2]):.1f}" for a, q in reversed(sweep))}Z" fill="{BLUE}" fill-opacity="0.16"/>')
    line([(x(a), y(q[1])) for a, q in sweep], BLUE)
    dot(x(VALVE), y(both[BEFORE]["gas"]["closed"][1]["upper"]), GREY)
    text(x(VALVE) - 6, y(both[BEFORE]["gas"]["closed"][2]["upper"]) - 9, f"{BEFORE}'s small valve")
    dot(x(later["room"]["opening"]), y(later["gas"]["both plates"][1]["upper"]), BLUE)
    text(left + wide, y(later["gas"]["both plates"][1]["upper"]) + 26, f"{NOW}'s plates", more=' text-anchor="end"')
    text(right - 36, 20, "The hottest place of the cell beside it, \u00b0C", more=' font-weight="bold"')
    for c in (0, 100, 200, 300):
        grid(right, v(c), f"{c}")
    for s in (0, 300, 600, 900):
        text(u(s), top + high + 20, f"{s // 60} min", SOFTER, ' text-anchor="middle"')
    text(right, top + high + 42, "After a cell has failed", SOFTER)
    limit(right, v(SETS_OFF), ("cells of this kind", "go by themselves"))
    limit(right, v(BORNE), ("good cells have", "borne this"))
    for case in ("worst", "likely"):
        for when, colour in ((BEFORE, GREY), (NOW, BLUE)):
            line([(u(s), v(c)) for s, c in both[when]["heat"][case]["course"]], colour)
    text(u(250), v(np.interp(250, *zip(*both[BEFORE]["heat"]["worst"]["course"]))) - 8, "on the hottest day, at the worst")
    text(u(330), v(np.interp(330, *zip(*later["heat"]["likely"]["course"]))) + 32, "as a rule")
    for k, (colour, words) in enumerate(((GREY, BEFORE), (BLUE, NOW))):
        line([(right + 90 * k, 34), (right + 90 * k + 22, 34)], colour)
        text(right + 90 * k + 28, 39, words)
    (ROOT / "docs/assets/img/cell-fails.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {right + wide + 126} {top + high + 56}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def main(*args):
    if "--test" in args:
        return test()
    when = BEFORE if args[:1] == ("--before",) else NOW
    record = HERE / "cell.json"
    both = json.loads(record.read_text()) if record.exists() else {}
    cells, low, names, parts = pack(pathlib.Path(args[1]) if when == BEFORE else ROOT / "docs/viewer/goggle.glb")
    size = room(cells, low, names, parts)
    plates, stuck = ([(*q, bar) for q in size.get("plates", [])] for bar in STICKS)
    size["opening"] = sum(q[0] for q in plates) or round(VALVE)
    kind = cut(cells, low, names, next(box for name, box, _ in parts if name.startswith("Cell"))[[2, 5]].mean())
    gas = {"closed": ([], False), "lid": ([LID[when]], False)}
    if plates:
        gas |= {"both plates": (plates, False), "both plates, from its bottom": (plates, True), f"both hold up to {STICKS[1]:.0f} bar": (stuck, False), "one plate stuck": (plates[:1], False), "one plate stuck, from its bottom": (plates[:1], True)}
    jobs = [((name, k), "burst", size, *how[:1], kw, *how[1:]) for name, how in gas.items() for k, kw in enumerate(strength())]
    if plates:
        jobs += [((area, k), "burst", size, likely(area) if area > 20 else [], kw) for area in (15.3, 30, 60, 100, 150, 200, 300, 400, 600, 1000) for k, kw in enumerate(strength())]
    jobs = [((case, fails), "warms", kind, fails, body, stays, starts, 900.0, CELL, 70.0, SLEEVE if plates else None) for case, (body, stays, starts) in CASES.items() for fails in (0, 1)] + jobs
    found = {"room": size, "gas": {name: [None] * 3 for name in gas}, "heat": {}} | ({"by opening": {}} if plates else {})
    with concurrent.futures.ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("spawn")) as pool:
        for (name, k), got in pool.map(one, jobs):
            if name in gas:
                found["gas"][name][k] = got
            elif name in CASES:
                n = (got.shape[1] - 2) // 2
                q = worst(got, k)
                if q["hottest"] > found["heat"].get(name, {"hottest": 0})["hottest"]:
                    beside = got[:, [1 + m for m in range(n) if m != k]].max(1)
                    beside[:2] = got[0, 1 + n + (k + 1) % n]                        # the first moments belong to dust that has just settled
                    found["heat"][name] = q | {"fails": ("an outer cell", "an inner cell")[k], "course": [[round(float(got[i, 0])), round(float(beside[i]))] for i in range(0, len(got), 3)]}
            else:
                found["by opening"].setdefault(str(name), [None] * 3)[k] = got["upper"]
    both |= {when: found, "a neighbour feeds it": feeds()}
    for what, q in found.items():
        for name, w in q.items():
            print(f"{when} {what:10} {name}: {({k: r for k, r in w.items() if k != 'course'} if isinstance(w, dict) else w)}")
    print(both["a neighbour feeds it"])
    record.write_text(json.dumps({k: both[k] for k in (BEFORE, NOW, "a neighbour feeds it") if k in both}, indent=1) + "\n", encoding="utf-8")
    if BEFORE in both and NOW in both:
        draw(both)


if __name__ == "__main__":
    main(*sys.argv[1:])

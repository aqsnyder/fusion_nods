#!/usr/bin/env python3
"""How much damp goes through the goggle's rubber, and how long does a bag of drying agent keep it from fogging inside?

    python3 mechanical/strength/damp.py                    # damp.json beside this file; two minutes
    python3 mechanical/strength/damp.py --next OTHER.glb   # the same for the 3D file of the model's next version, and docs/assets/img/damp.svg
    python3 mechanical/strength/damp.py --test             # against sums that can be done by hand

A seal that holds water back still lets its vapour through: rubber takes it up on the damp side and gives it off on the dry one. How much depends on the rubber, on how wide the
way through it is and on how long. The program fills the goggle with cells of 0.15 mm as water.py does, and works out how vapour spreads in every key, boot, valve and bead of
silicone between the air outside and the room where the electronics are. The O-rings it calculates by their length and their squeezed section. What this counts on stands in README.md.

Needs manifold3d, numpy, scipy and pypardiso, and 4 GB of memory.
"""
import concurrent.futures
import json
import multiprocessing
import pathlib
import re
import sys

import numpy as np
from pypardiso import spsolve
from scipy import ndimage, sparse

import water

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]

# ---------------------------------------------------------------- what lets how much through
# cm3 of vapour (as a gas at 0 degrees C and 1 bar) that a second drives through a cube of 1 cm, for each cm of mercury between its sides, at 25 degrees C; and kcal/mol for other temperatures
LETS = {"fluorosilicone": (1.37e-6, 0.0), "silicone": (1.79e-6, -0.3), "sealant": (2.1e-6, 0.0), "EPDM": (3.83e-8, 5.0), "polycarbonate": (1.4e-7, 0.0), "still air": (3.0e-3, 0.0)}
GRAMS = 18.015 / 22414                  # in one such cm3
SQUEEZE = 0.28                          # of a ring's height
# What the soft parts are made of: the first that fits a part's name. The ring behind the thermal window lies between two rooms of the goggle, not between inside and outside
SAME = (("Key", "silicone"), ("Pod cable boot", "silicone"), ("Umbrella valve", "silicone"), ("Spot lens", "polycarbonate"), ("", "sealant"))
MADE = {"today": (("O-ring", "fluorosilicone"), ("Sealing screw", "silicone"), ("Silicone bead", "still air")) + SAME,     # as if the bead weren't there
        "next": (("O-ring 20 x 1.5", "fluorosilicone"), ("O-ring", "EPDM"), ("Sealing screw", "EPDM")) + SAME}
CELL = water.CELL                       # mm
RUBBER = water.RUBBER + ("Light wires",)                                                 # silicone lies between these six, too, where the bead of the buttons' chamber closes round them
# They are no seals, or cables that the 3D file only shows coarsely. The two in the bead of the buttons' chamber stay in, or it would have holes there
LEFT_OUT = tuple(q for q in water.COARSE if q not in ("Light wires", "Flat cable")) + ("Eyecup", "Thermal pad", "Silicone foam", "Silicone strip", "Drying bag")
SCREW = 0.91                            # cm: the ring under a sealing screw's head, round its middle. A guess, its maker gives no size
# Glue as in water.py. Round an eyepiece's glass it fills the whole pocket, 0.85 mm wide
GLUED = {"today": water.GLUED + (("Cover glass", "Lens cell", 0.9),),
         "next": water.GLUED + water.GLUED_NEXT + (("Cover glass", "Lens cell", 0.9), ("Eyepiece front ring", "Lens cell"))}

# ---------------------------------------------------------------- the air outside and the drying agent
# hours of a day, degrees C at their start and at their end, share of saturation
CLIMATES = {"a room": ((24, 22, 22, 0.50),),
            "a jungle": ((24, 29.8, 29.8, 0.88),),                                          # the mean of MIL-STD-810H's cycle B2
            "ENV-7": ((2, 30, 60, 0.95), (6, 60, 60, 0.95), (8, 60, 30, 0.95), (8, 30, 30, 0.95))}      # its method 507.6
BAG = 0.08                              # g of water that each gram of molecular sieve takes before the goggle could fog: 11 %, less 3 that a bag has already taken when it goes in
BAGS = {"Sensor head": 1.0, "Eyepiece": 0.3, "Battery pack": 0.8}                                # g in each


def presses(celsius, share=1.0):
    """Vapour's pressure over water in cm of mercury."""
    return 0.0750062 * 6.112 * np.exp(17.62 * celsius / (243.12 + celsius)) * share


def sieve(celsius, pascal):
    """g of water in each gram of molecular sieve 3A, at rest at this temperature with vapour of this pressure over it (formula and figures: README)."""
    kelvin, x = celsius + 273.15, pascal / 1e5
    each = [np.exp(s / 8.314 - h * 1000 / 8.314 / kelvin) * x ** n for n, (h, s) in enumerate(((-46.60, -53.70), (-125.02, -221.07), (-193.62, -356.73), (-272.23, -567.46)), 1)]
    return 0.21 / 4 * sum(n * q for n, q in enumerate(each, 1)) / (1 + sum(each))


def warmer(made, celsius):
    """How much better a rubber lets vapour through than at 25 degrees C."""
    return np.exp(-LETS[made][1] / 1.987e-3 * (1 / (celsius + 273.15) - 1 / 298.15))


def a_day(ways, climate):
    """mg of water that gets in on a mean day of this climate, by way: (made of, cm3 a second for each cm of mercury at 25 degrees C)."""
    mg = {}
    for name, (made, flow) in ways.items():
        steps = [(hours, a + (b - a) * (np.arange(20) + 0.5) / 20, share) for hours, a, b, share in CLIMATES[climate]]
        mg[name] = flow * GRAMS * 1000 * sum(hours * 3600 * np.mean(warmer(made, t) * presses(t, share)) for hours, t, share in steps)
    return mg


# ---------------------------------------------------------------- the ways through the rubber
def squeezed(share=SQUEEZE, rows=120):
    """What a ring's section is worth: the way through it, its width over its length, for each cm round the ring. A round cord, pressed flat by this share of its height
    between two walls that let nothing through, with air on both sides of it. Its area stays, and its sides stay half circles."""
    high = 1 - share
    step = high / rows
    y = (np.arange(rows) + 0.5) * step - high / 2
    half = np.pi / 8 * (1 - high ** 2) / high + np.sqrt(high ** 2 / 4 - y ** 2)
    columns = int(half.max() / step) + 2
    x = (np.arange(-columns, columns) + 0.5) * step
    inside = np.abs(x) < half[:, None]
    number = np.full((rows, 2 * columns + 2), -1)
    number[:, 1:-1][inside] = np.arange(inside.sum())
    sideways = np.stack([number[:, :-1].ravel(), number[:, 1:].ravel()], 1)
    upwards = np.stack([number[:-1].ravel(), number[1:].ravel()], 1)
    pairs = np.concatenate([sideways, upwards])
    touch = pairs[(pairs >= 0).all(1)]
    centre = np.tile(np.concatenate([[x[0]], x, [x[-1]]]), (rows, 1))[number >= 0]       # by number
    edge = pairs[(pairs >= 0).any(1) & (pairs < 0).any(1)].max(1)
    damp = edge[centre[edge] < 0]
    n = inside.sum()
    diagonal = np.bincount(touch.ravel(), minlength=n) + 2.0 * np.bincount(edge, minlength=n)
    matrix = sparse.diags(diagonal) - sparse.coo_matrix((np.ones(len(touch)), touch.T), (n, n)) - sparse.coo_matrix((np.ones(len(touch)), touch[:, ::-1].T), (n, n))
    p = spsolve(matrix.tocsr(), 2.0 * np.bincount(damp, minlength=n))
    return float((2 * (1 - p[damp])).sum())


def beside(cells, rooms, solid, low, i):
    """The two rooms that a ring or a sealing screw parts from one another: those that touch it most."""
    box = np.array(solid.bounding_box()).reshape(2, 3)[:, ::-1] - low[::-1]
    part = tuple(slice(max(int(a / CELL) - 8, 0), int(b / CELL) + 9) for a, b in box.T)
    near = ndimage.binary_dilation((cells[part] == i) | (cells[part] == BLOCKED), iterations=3)
    count = np.bincount(rooms[part][near])
    count[0] = 0
    first, second = np.argsort(count)[:-3:-1]
    return int(first), int(second) if count[second] else int(first)


BLOCKED = 255


def net(names, cells, rooms, soft, rings, outside, dry):
    """What vapour can go through: the soft cells, which of them touch one another and which of them a room. With them the rings, the rooms and their size in cm3."""
    size = np.bincount(rooms[cells == 0], minlength=int(rooms.max()) + 1) * CELL ** 3 / 1000
    flat = cells.reshape(-1)
    at = np.flatnonzero(soft[flat])
    node = np.where(rooms > 0, -1 - rooms, -1).reshape(-1)
    node[at] = np.arange(len(at))
    touch, borders = [], []
    for step in (cells.shape[1] * cells.shape[2], cells.shape[2], 1):
        ahead = node[at + step]
        touch.append(np.stack([np.flatnonzero(ahead >= 0), ahead[ahead >= 0]], 1))
        for next_to in (ahead, node[at - step]):
            m = next_to < -1
            borders.append(np.stack([np.flatnonzero(m), -1 - next_to[m]], 1))
    return {"names": names, "of": flat[at], "touch": np.concatenate(touch), "borders": np.concatenate(borders), "rings": rings, "size": size, "outside": outside, "dry": dry}


def ways(path, unit, glued):
    """A unit as vapour finds it. None when its electronics aren't shut off from the air outside."""
    parts, names, cells, low, holds, _, wet = water.flood(path, unit, glued, CELL, LEFT_OUT, False, RUBBER)
    rooms = ndimage.label(wet)[0]
    outside = int(rooms[0, 0, 0])
    u, v = (((np.array(q)[::-1] - low[::-1]) / CELL).astype(int) for q in zip(*water.UNITS[unit][1]))
    here = tuple(slice(a, b) for a, b in zip(u, v))
    dry = int(np.bincount(rooms[here][cells[here] == 0]).argmax())
    if dry == outside:
        return None
    for _, name, solid in parts:                                                        # what the model shows of a sealing screw has no ring: nothing goes through the filling round it
        if name.startswith("Sealing screw"):
            box = np.array(solid.bounding_box()).reshape(2, 3)[:, ::-1] - low[::-1]
            part = cells[tuple(slice(max(int((a - 1) / CELL), 0), int((b + 1) / CELL)) for a, b in box.T)]
            part[part == len(names) - 1] = BLOCKED
    soft = np.zeros(256, bool)
    soft[:len(names)] = holds | np.array([made_of(name, SAME) == "polycarbonate" for name in names])
    rings = []
    for i, (_, name, solid) in enumerate(parts, 1):
        ring = re.match(r"O-ring ([\d.]+) x ([\d.]+)", name)
        if ring or name.startswith("Sealing screw"):
            soft[i] = False
            rings.append((i, *beside(cells, rooms, solid, low, i), np.pi * (float(ring[1]) + float(ring[2])) / 10 if ring else SCREW))
    del wet
    return net(names, cells, rooms, soft, rings, outside, dry)


def spread(w, made, section):
    """With 1 cm of mercury of vapour outside and none in the dry room: how much gets into the dry room by each part, cm3 a second, and how much of the pressure each room between has."""
    P, h = np.array([LETS[made_of(name, made)][0] for name in w["names"]]), CELL / 10
    links = [(i, p, q, P[i] * length * section) for i, p, q, length in w["rings"] if p != q]
    cell, room = w["borders"].T
    between = sorted((set(room.tolist()) | {r for _, p, q, _ in links for r in (p, q)}) - {w["outside"], w["dry"]})
    n = len(w["of"])
    N = n + len(between)                                                                # the unknown: soft cells, then rooms. After them the outside, then the dry room
    at = np.zeros(len(w["size"]), int)
    at[between], at[w["outside"]], at[w["dry"]] = np.arange(n, N), N, N + 1
    a, b = w["touch"].T
    one, other = P[w["of"][a]], P[w["of"][b]]
    ends = np.concatenate([w["touch"], np.stack([cell, at[room]], 1), at[np.array([(p, q) for _, p, q, _ in links], int).reshape(-1, 2)]])
    g = np.concatenate([2 * one * other / (one + other) * h, 2 * P[w["of"][cell]] * h, [flow for *_, flow in links]])
    by = np.concatenate([np.zeros(len(a), int), w["of"][cell], np.array([i for i, *_ in links], int)])
    matrix = (sparse.diags(np.bincount(ends.ravel(), np.repeat(g, 2), N + 2)) - sparse.coo_matrix((np.tile(g, 2), (np.concatenate(ends.T), np.concatenate(ends[:, ::-1].T))), (N + 2, N + 2))).tocsr()
    dry = sparse.identity(N, format="csr") * (matrix.diagonal()[:N].max() * 1e-9)       # soft cells that touch no room at all
    p = np.append(spsolve((matrix[:N, :N] + dry).tocsr(), -matrix[:N, N].toarray().ravel()), (1.0, 0.0))
    last = (ends == N + 1).any(1)
    into = np.bincount(by[last], g[last] * p[ends[last]].sum(1), len(P))
    return into, [(float(w["size"][r]), float(p[at[r]])) for r in between]


def made_of(name, made):
    return next(stuff for start, stuff in made if name.startswith(start))


# ---------------------------------------------------------------- against sums that can be done by hand
def test():
    def say(what, by_hand, ours, within):
        print(f"{what:92} by hand {by_hand:.3g}, here {ours:.3g}, {100 * (ours / by_hand - 1):+.1f} %")
        assert abs(ours / by_hand - 1) < within, what

    def through(plugs, reach=None):
        """What gets through a metal wall 3 mm thick with these plugs in it: [(what, first layer, layer after the last)] fill a bore of 6 mm, or what lies between it and a pin."""
        cells = np.ones((44, 60, 60), np.uint8)
        cells[:12], cells[32:] = 0, 0
        y, x = np.mgrid[:60, :60] - 29.5
        hole = (x ** 2 + y ** 2 < 20 ** 2) & (x ** 2 + y ** 2 > (reach or 0) ** 2)
        cells[12:32][:, hole] = 0
        for i, (_, a, b) in enumerate(plugs, 2):
            cells[12 + a:12 + b][:, hole] = i
        rooms = ndimage.label(cells == 0)[0]
        soft = np.zeros(256, bool)
        soft[2:2 + len(plugs)] = True
        w = net(["air", "metal"] + [what for what, *_ in plugs], cells, rooms, soft, [], int(rooms[0, 0, 0]), int(rooms[-1, 0, 0]))
        return spread(w, tuple((stuff, stuff) for stuff in LETS) + (("", "still air"),), 1.0)[0].sum(), hole.sum() * CELL / 10

    # flow = what the stuff lets through x area / thickness; several plugs one behind the other add up their resistances, the air between them has hardly any
    flow, area = through([("silicone", 0, 20)])
    say("a plug of silicone, 6 mm across and 3 thick", LETS["silicone"][0] * area / 20, flow, 0.01)
    flow, area = through([("silicone", 0, 8), ("sealant", 12, 20)], 12)
    say("two plugs round a pin, of silicone and of sealant, with a room between", area / (8 / LETS["silicone"][0] + 8 / LETS["sealant"][0]), flow, 0.01)
    # a disc between a bore and a pin, closed above and below: from the bore to the pin
    cells = np.ones((14, 100, 100), np.uint8)
    y, x = np.mgrid[:100, :100] - 49.5
    far = np.hypot(x, y)
    cells[4:10][:, far < 40], cells[4:10][:, far < 32], cells[4:10][:, far < 16] = 0, 2, 0
    rooms = ndimage.label(cells == 0)[0]
    w = net(["air", "metal", "silicone"], cells, rooms, np.arange(256) == 2, [], int(rooms[6, 50, 88]), int(rooms[6, 50, 50]))
    say("a flat ring of silicone, from its rim to its hole", LETS["silicone"][0] * 2 * np.pi * 6 * CELL / 10 / np.log(2), spread(w, (("silicone", "silicone"), ("", "still air")), 1.0)[0].sum(), 0.05)
    # Parker's rule of thumb for an O-ring, itself good to a half: 1.272 (1 - squeeze) ^ 2 for each cm of its length, times 1 for a greased and 1.2 for a dry ring at 20 %
    say("an O-ring squeezed by 20 %, after Parker's rule", 1.272 * 0.8 ** 2 * 1.2, squeezed(0.20), 0.5)
    say("molecular sieve at 30 degrees C under air of frost point -40, as measured", 0.146, float(sieve(30, 12.8)), 0.1)
    say("vapour over water at 25 degrees C, mm of mercury", 23.76, 10 * float(presses(25)), 0.01)
    say("a day in a room lets through 1 cm of silicone, mg", LETS["silicone"][0] * 86400 * GRAMS * 1000 * 0.99, sum(a_day({"way": ("silicone", LETS["silicone"][0])}, "a room").values()), 0.02)


# ---------------------------------------------------------------- the goggle
def one(path, unit, when):
    """A unit of this 3D file: what gets in by which way, how long the air in it stays dry by itself, and how long with its bag. The next version with either rubber."""
    w, found = ways(path, unit, GLUED[when]), {}
    if w is None:
        return "not tight"
    air, section = float(w["size"][w["dry"]]), squeezed()
    for rubber in ("today", "next") if when == "next" else ("today",):
        into, rooms = spread(w, MADE[rubber], section)
        by = {}
        for name, flow in zip(w["names"], into):
            if flow > 0:
                name = "Sealant round windows and sockets" if name == "glue" else name.split(",")[0]
                by[name] = made_of(name, MADE[rubber]), by.get(name, ("", 0.0))[1] + float(flow)
        mg = {climate: sum(a_day(by, climate).values()) for climate in CLIMATES}
        found[{"today": "fluorosilicone", "next": "EPDM"}[rubber]] = {
            "ways": {name: float(f"{flow:.3g}") for name, (_, flow) in sorted(by.items(), key=lambda q: -q[1][1]) if flow > 0.005 * into.sum()},
            "all": float(f"{into.sum():.3g}"),
            "rooms": [[round(size * 1000), round(share, 3)] for size, share in rooms if size > 0.01],
            "mg a day": {climate: round(q, 2) for climate, q in mg.items()},
            "hours without a bag": round(air / 76 / into.sum() / 3600, 1),
            "days with a bag": {climate: round(BAGS[unit] * BAG * 1000 / q) for climate, q in mg.items()}}
    return {"air, cm3": round(air, 1), "bag, g": BAGS[unit]} | found


def frost(pascal):
    """The temperature at which ice (above 0 degrees C water) forms out of vapour of this pressure."""
    q = np.log(np.asarray(pascal) / 611.2)
    return np.where(q < 0, 272.62 * q / (22.46 - q), 243.12 * q / (17.62 - q))


def fogs(flow, grams, days, warm=49.0):
    """Below which temperature it fogs inside, after so many days in a room: the goggle comes warm into the cold, and what its bag holds then stands in its air."""
    outside = presses(22, 0.50)
    loads = np.linspace(0.005, 0.209, 4000)
    here, there = (np.interp(loads, *(lambda p: (sieve(t, p), p))(np.geomspace(1e-4, 1e4, 4000))) for t in (22, warm))
    held, out, step = 0.03, [], days[0] / 4                                             # what a bag has already taken when it goes in
    now = 0.0
    for day in days:
        for _ in range(8):
            step = (day - now) / 8 if now < day else 0
            held += flow * GRAMS * 86400 * step * (outside - np.interp(held, loads, here) / 1333.22) / grams
            now += step
        out.append(np.interp(held, loads, there))
    return frost(np.array(out))


def draw(head):
    """Below which temperature the sensor head fogs inside, over the days that it lies in a room: dry nitrogen alone, a bag behind rings of either rubber."""
    INK, SOFTER, HAIR, GREY, BLUE = "#191919", "#666666", "#dddddd", "#9a9a9a", "#257de0"
    left, top, wide, high, first, last, warmest, coldest, out = 62, 52, 640, 320, 1 / 24, 365.0, 20, -60, []
    x = lambda day: left + wide * np.log(day / first) / np.log(last / first)
    y = lambda celsius: top + high * (warmest - celsius) / (warmest - coldest)
    days = np.geomspace(first, last, 400)
    old, new = head["fluorosilicone"], head["EPDM"]
    outside = float(presses(22, 0.50)) * 1333.22
    alone = frost(outside * -np.expm1(-days * 24 / old["hours without a bag"]) * 322.15 / 295.15)
    curves = [("dry nitrogen alone", alone, GREY, ' stroke-dasharray="7 5"'), ("1 g of drying agent,\nrings of fluorosilicone", fogs(old["all"], BAGS["Sensor head"], days), GREY, ""),
              ("1 g of it, rings of EPDM,\na bead at the buttons", fogs(new["all"], BAGS["Sensor head"], days), BLUE, "")]

    def text(at, to, words, ink=INK, more=""):
        out.append(f'<text x="{at:.0f}" y="{to:.0f}" fill="{ink}"{more}>{words}</text>')

    text(left - 46, 22, "Below this temperature the sensor head fogs inside, \u00b0C", more=' font-weight="bold"')
    for celsius in range(coldest, warmest + 1, 10):
        out.append(f'<path d="M{left} {y(celsius):.1f}H{left + wide}" stroke="{HAIR}"/>')
        text(left - 10, y(celsius) + 5, f"{celsius}".replace("-", "\u2212"), SOFTER, ' text-anchor="end"')
    for words, day in (("1 hour", 1 / 24), ("6 hours", 0.25), ("1 day", 1), ("1 week", 7), ("1 month", 30.4), ("6 months", 182.5)):
        out.append(f'<path d="M{x(day):.1f} {top + high}v6" stroke="{SOFTER}"/>')
        text(x(day), top + high + 22, words, SOFTER, ' text-anchor="middle"')
    text(left + wide / 2, top + high + 46, "in a room of 22 \u00b0C and 50 % humidity", SOFTER, ' text-anchor="middle"')
    out.append(f'<path d="M{left} {y(-40):.1f}H{left + wide}" stroke="{SOFTER}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    text(left + 8, y(-40) - 8, "asked for: clear at \u221240 \u00b0C (ENV-6)", SOFTER)
    for _, curve, ink, more in curves:
        inside = curve <= alone                                                         # a full bag dries no more
        path = "L".join(f"{x(d):.1f} {y(c):.1f}" for d, c in zip(days[inside], curve[inside]))
        out.append(f'<path d="M{path}" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round"{more}/>')
    for (words, curve, ink, _), (at, to, side) in zip(curves, PLACES):
        for row, line in enumerate(words.split("\n")):
            text(at, to + 18 * row, line, INK, f' text-anchor="{side}"')
    for _, curve, ink, _ in curves[1:]:
        day = float(np.interp(-40, curve, days))
        out.append(f'<circle cx="{x(day):.1f}" cy="{y(-40):.1f}" r="5" fill="{ink}" stroke="#ffffff" stroke-width="2"/>')
        text(x(day) + 9, y(-40) + 19, f"{day:.0f} days" if day < 45 else f"{day / 30.4:.0f} months", INK)
    (ROOT / "docs/assets/img/damp.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {left + wide + 30} {top + high + 60}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


PLACES = ((300, 73, "start"), (446, 188, "end"), (478, 188, "start"))                   # where the curves' names stand in the picture


def main(*args):
    if args == ("--test",):
        return test()
    when, path = ("next", pathlib.Path(args[1])) if args[:1] == ("--next",) else ("today", ROOT / "docs/viewer/goggle.glb")
    record = HERE / "damp.json"
    found = json.loads(record.read_text()) if record.exists() else {}
    with concurrent.futures.ProcessPoolExecutor(3, multiprocessing.get_context("spawn")) as pool:           # manifold3d hangs in a forked process
        units = {unit: pool.submit(one, path, unit, when) for unit in water.UNITS}
        found[when] = {unit: job.result() for unit, job in units.items()}
    for unit, q in found[when].items():
        if isinstance(q, str):
            print(f"{unit}: {q}, no ring to calculate with")
            continue
        print(f"{unit}: {q['air, cm3']} cm3 of air, a bag of {q['bag, g']} g")
        for rubber, r in list(q.items())[2:]:
            print(f"  outer rings of {rubber}: {r['all']:.2e} cm3 a second for each cm of mercury. Alone the air is damp again after {r['hours without a bag']} hours")
            for climate in CLIMATES:
                print(f"    in {climate:9} {r['mg a day'][climate]:6.2f} mg a day, the bag lasts {r['days with a bag'][climate]} days")
            print("    " + ", ".join(f"{name} {100 * flow / r['all']:.0f} %" for name, flow in r["ways"].items()))
            print("    rooms beside it, mm3 and share of the damp outside: " + ", ".join(f"{size} {share}" for size, share in r["rooms"]))
    record.write_text(json.dumps({version: found[version] for version in ("today", "next") if version in found}, indent=1) + "\n", encoding="utf-8")
    if when == "next":
        draw(found["next"]["Sensor head"])


if __name__ == "__main__":
    main(*sys.argv[1:])

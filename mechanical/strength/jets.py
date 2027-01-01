#!/usr/bin/env python3
"""What does a jet of hot water do to the goggle, 15 litres a minute at 80 to 100 bar and 80 °C (IPX9)? What can it hit, how hard, and does it get in?

    python3 mechanical/strength/jets.py                    # jets.json beside this file and docs/assets/img/jets.png; a minute
    python3 mechanical/strength/jets.py --test             # the search on two blocks, and the formulas beside each other

Deep water presses on everything alike. A jet presses on a narrow stripe, sideways too, and comes from every side. So the program looks at the 3D file from all round,
as the nozzle does, and finds for every part the longest piece of that stripe which can lie on it. Then it asks what this does to whatever seals, moves or is thin. How
the soft seals bear it stands in boots.json. Last, how warm it gets inside. What this counts on stands in README.md.

Needs numba, numpy, manifold3d and pillow.
"""
import json
import math
import os
import pathlib
import sys

os.environ.setdefault("OMP_NUM_THREADS", "4")
import numpy as np  # noqa: E402
from numba import njit, prange  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "mechanical/helmet"), str(ROOT / "mechanical/onshape")]
import helmet  # noqa: E402
from layout import NOW  # noqa: E402
from squeeze import SOFT  # noqa: E402

# The test, IEC 60529 as amended in 2013: https://cdn.standards.iteh.ai/samples/15713/811423a7681f4b22bf176a4e6435e5d0/IEC-60529-1989-AMD2-2013.pdf
PLATE = (0.9, 1.2), 2.0                 # N on a plate, and how many mm of the jet's width it takes up: so the jet is set before the test
LONG = 60.0                             # mm: the stripe at 150 mm from the nozzle. It has to have that force on 50 of them
NOZZLE = 1.33                           # mm: the narrow way of the nozzle's hole. The stripe isn't thinner
THICK = 4.0, 5.0                        # mm: the stripe as we take it for usual: a guess
LITRES, BAR = 15.0, (80.0, 100.0)       # a minute, and before the nozzle
WATER, AIR = 80.0, 20.0                 # °C, of the water and of the goggle before the test
SECONDS = 4 * 30                        # at 0, 30, 60 and 90 degrees, on a table that turns five times a minute
HARDEST = PLATE[0][1] / PLATE[1]        # N on each mm of the stripe
DEEP = 20 * 9.81e-3                     # N/mm2 of 20 m of water (ENV-2)
WAYS, TURNS, PIXEL = 400, 12, NOZZLE / 6                                                # directions from which the program looks, angles of the stripe in each, mm

# Radius of its seat and thickness, mm; MPa it may carry for good (strength.py); modulus, MPa, Poisson's ratio, growth for each degree, MPa up to which its maker calls it elastic
WINDOWS = {
    "Thermal window": ("germanium", 11.4, 3.0, 25, 102700, 0.28, 6.1e-6, 89.6),
    "Camera window": ("sapphire", 9.4, 1.0, 100, 335000, 0.25, 5.6e-6, 300),
    "Flood light window": ("sapphire", 2.8, 1.0, 100, 335000, 0.25, 5.6e-6, 300),
}
PACK, INSIDE = 415.0, (0.3, 1.0)        # J/K of the battery pack (../heat/cold.py), and W/K from its case to its cells: *estimate*


# ---------------------------------------------------------------- what the jet can hit
@njit(cache=True)
def picture(u, v, w, owner, nu, nv):
    """Which part a parallel look sees in every pixel: the nearest one. u, v: the triangles' corners in pixels, w: how far away."""
    deep, seen = np.full((nu, nv), np.inf), np.full((nu, nv), -1)
    for t in range(len(u)):
        a, b, c = u[t]
        p, q, r = v[t]
        whole = (b - a) * (r - p) - (c - a) * (q - p)
        if abs(whole) < 1e-9:
            continue
        for i in range(max(0, math.ceil(min(a, b, c))), min(nu - 1, math.floor(max(a, b, c))) + 1):
            for j in range(max(0, math.ceil(min(p, q, r))), min(nv - 1, math.floor(max(p, q, r))) + 1):
                k = ((i - a) * (r - p) - (c - a) * (j - p)) / whole
                m = ((b - a) * (j - p) - (i - a) * (q - p)) / whole
                if k >= 0 and m >= 0 and k + m <= 1:
                    far = w[t, 0] + k * (w[t, 1] - w[t, 0]) + m * (w[t, 2] - w[t, 0])
                    if far < deep[i, j]:
                        deep[i, j], seen[i, j] = far, owner[t]
    return seen


@njit(cache=True)
def longest(seen, parts, turns, thick, px):
    """For every part the most of its face, mm2, that a stripe of this thickness can cover, at any angle, and how much of it is seen at all."""
    nu, nv = seen.shape
    half, most, all_ = thick / 2, np.zeros(parts), np.zeros(parts)
    bins = int(2 * (nu + nv) * px / half) + 4
    for k in range(turns):
        c, s = math.cos(math.pi * k / turns), math.sin(math.pi * k / turns)
        got = np.zeros((parts, bins))
        for i in range(nu):
            for j in range(nv):
                if seen[i, j] >= 0:
                    got[seen[i, j], int((i * c + j * s) * px / half + bins / 2)] += px * px
        for p in range(parts):
            if k == 0:
                all_[p] = got[p].sum()
            for b in range(bins - 1):
                most[p] = max(most[p], got[p, b] + got[p, b + 1])
    return most, all_


def sphere(n):
    """Directions spread evenly all round."""
    k = np.arange(n) + 0.5
    z, turn = 1 - 2 * k / n, math.pi * (1 + 5 ** 0.5) * k
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(turn), r * np.sin(turn), z], 1)


@njit(parallel=True, cache=True)
def looks(ways, corners, owner, parts, n, px, turns, thick):
    """The two answers of longest() for every direction."""
    most, seen = np.zeros((len(ways), parts)), np.zeros((len(ways), parts))
    for k in prange(len(ways)):
        d = ways[k]
        u = np.array([d[1], -d[0], 0.0]) if abs(d[2]) < 0.9 else np.array([0.0, d[2], -d[1]])
        u /= np.sqrt((u ** 2).sum())
        v = np.array([d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]])
        flat = np.empty((3, *corners.shape[:2]))
        for t in range(len(corners)):
            for c in range(3):
                x, y, z = corners[t, c]
                flat[0, t, c] = (x * u[0] + y * u[1] + z * u[2]) / px + n / 2
                flat[1, t, c] = (x * v[0] + y * v[1] + z * v[2]) / px + n / 2
                flat[2, t, c] = x * d[0] + y * d[1] + z * d[2]
        most[k], seen[k] = longest(picture(flat[0], flat[1], flat[2], owner, n, n), parts, turns, thick, px)
    return most, seen


def reach(parts, thick=NOZZLE, ways=WAYS, px=PIXEL):
    """[mm of the stripe that lie on it at most, mm2 of it that are seen at most, the nozzle's place then] for each of these solids."""
    corners, owner = [], []
    for i, solid in enumerate(parts):
        mesh = solid.to_mesh()
        corners.append(np.array(mesh.vert_properties)[:, :3][np.array(mesh.tri_verts)])
        owner.append(np.full(len(corners[-1]), i))
    corners, owner = np.concatenate(corners).astype(float), np.concatenate(owner)
    corners -= (corners.min((0, 1)) + corners.max((0, 1))) / 2
    n = int(2 * np.linalg.norm(corners, axis=2).max() / px) + 4
    from_ = sphere(ways)
    most, seen = looks(-from_, corners, owner, len(parts), n, px, TURNS, thick)
    best = most.argmax(0)
    return [[float(most[b, i] / thick), float(seen[:, i].max()), [round(float(q), 2) for q in from_[b]]] for i, b in enumerate(best)]


def what(units):
    """For each name the longest piece of the stripe on one such part, mm, how much of it a jet can see, mm2, and the nozzle's place."""
    found = {}
    for pack in (False, True):
        mine = [(name, solid) for unit, name, solid in units if (unit == "pack") == pack and not solid.is_empty() and "flex" not in name]      # the flexes' meshes aren't closed
        for (name, _), (long, seen, place) in zip(mine, reach([solid for _, solid in mine])):
            key = ("pack: " if pack else "") + name
            if seen > 0.3 and long > found.get(key, [0])[0]:
                found[key] = [min(long, LONG), seen, place]
    return dict(sorted(found.items(), key=lambda q: -q[1][0]))


# ---------------------------------------------------------------- what it does, by formula
def force():
    """N on each mm of the stripe three ways: as the test sets it, by the rule of a maker of nozzles, and by the water that is stopped."""
    fast = math.sqrt(2 * sum(BAR) / 2 * 1e5 / 972)                                      # m/s, of water of 80 °C
    return {"set by the test, N/mm": [q / PLATE[1] for q in PLATE[0]], "by a maker's rule, N/mm": 0.24 * LITRES * math.sqrt(sum(BAR) / 2) / LONG,
            "by the water that is stopped, N/mm": 972 * LITRES / 6e4 * fast / LONG, "the water's speed, m/s": fast,
            "N/mm2 if the stripe is no thicker than the nozzle": HARDEST / NOZZLE, "N/mm2 as usual": [HARDEST / q for q in THICK[::-1]], "N/mm2 at 20 m": DEEP}


def windows():
    """The stripe across the middle of a window, as on a beam that only its two ends hold: more than a disc feels that is held all round. And water of 80 °C on a window of 20, if its face got warm at once."""
    out = {}
    for name, (stuff, r, thick, may, modulus, poisson, grows, elastic) in WINDOWS.items():
        bends, shock = 6 * HARDEST * 2 * r / 4 / thick ** 2, modulus * grows * (WATER - AIR) / (1 - poisson)
        out[name] = {"stuff": stuff, "MPa under the jet": bends, "MPa at 20 m": 3 * (3 + poisson) / 8 * DEEP * (r / thick) ** 2, "may carry, MPa": may, "MPa from the hot water, at most": shock, "elastic up to, MPa": elastic}
    return out


def rings():
    """N/mm2 by which every O-ring presses on its wall before any water helps it, squeezed as little as its sizes allow and as usual, by Hertz's formula for a cylinder on a flat."""
    found = {}
    for name, q in json.loads((HERE / "squeeze.json").read_text(encoding="utf-8"))[NOW].items():
        if "push_N_mm" in q:
            thick = q.get("thick_mm", 1.0)
            usual, least = (math.sqrt(q["push_N_mm"][k] * SOFT / (1 - 0.49 ** 2) / math.pi / (thick / 2)) for k in (1, 2))
            found[name] = [least, usual]
    return found


def warms():
    """Nothing in it gets warmer than the water. What is made for less: the screens and the cells of the pack."""
    cells = [(WATER - AIR) * (1 - math.exp(-SECONDS * w / PACK)) for w in INSIDE]
    return {"inside at most, \u00b0C": [WATER - 5, WATER + 5], "cells of the pack, \u00b0C warmer after the test": cells,
            "air inside, bar above before": (273 + WATER) / (273 + AIR) - 1}


# ---------------------------------------------------------------- what comes out
VIEWS = (0, "level"), (30, "30\u00b0 from above"), (60, "60\u00b0"), (90, "straight from above")                                              # the nozzle in the four parts of the test
LIKE = {"glass": ((0.15, 0.49, 0.88), ("window", "lens", "glass")), "soft": ((0.0, 0.72, 0.58), ("eyecup", "key", "boot", "o-ring")), "metal": ((0.62, 0.63, 0.65), ("",))}


def draw(units, scale=9):
    """The head unit as the nozzle sees it in the four parts of the test, with the stripe to scale."""
    from PIL import Image, ImageDraw, ImageFont
    corners, colours = [], []
    for unit, name, solid in units:
        if unit != "pack" and not solid.is_empty() and "flex" not in name:
            mesh = solid.to_mesh()
            corners.append(np.array(mesh.vert_properties)[:, :3][np.array(mesh.tri_verts)].astype(float))
            part = name.lower()
            soft = not any(q in part for q in ("plate", "ring of", "cap", "flap", "cell", "frame")) or "eyecup" in part
            colours.append(np.tile(next(c for kind, (c, words) in LIKE.items() if any(w in part for w in words) and (kind == "metal" or soft)), (len(corners[-1]), 1)))
    corners, colours = np.concatenate(corners), np.concatenate(colours)
    middle = (corners.min((0, 1)) + corners.max((0, 1))) / 2
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    turn, views = math.radians(28), []                                                  # how far to the side of straight ahead the nozzle stands
    for rises, words in VIEWS:
        up = math.radians(rises)
        to = np.array([math.sin(turn) * math.cos(up), math.cos(turn) * math.cos(up), math.sin(up)])                                         # from the goggle to the nozzle
        right = np.array([-math.cos(turn), math.sin(turn), 0])
        above = np.array([-math.sin(turn) * math.sin(up), -math.cos(turn) * math.sin(up), math.cos(up)])
        flat = (corners - middle) @ np.stack([right, -above, -to], 1)
        views.append((words, to, right, above, flat - [*(flat[..., :2].min((0, 1)) + flat[..., :2].max((0, 1))) / 2, 0]))
    wide, high = (int(max(np.ptp(flat[..., k]) for *_, flat in views)) + 8 for k in (0, 1))
    sheet = Image.new("RGB", (len(VIEWS) * wide * scale, (high + 12) * scale), "white")
    for k, (words, to, right, above, flat) in enumerate(views):
        seen = picture(flat[..., 0] * scale + wide * scale / 2, flat[..., 1] * scale + high * scale / 2, flat[..., 2], np.arange(len(corners)), wide * scale, high * scale).T
        light = 0.45 * to + 0.75 * above - 0.35 * right
        shade = 0.45 + 0.55 * np.abs(normal @ (light / np.linalg.norm(light)))
        view = np.where(seen[..., None] >= 0, colours[seen] * shade[seen][..., None], 1.0)
        view = Image.fromarray((np.clip(view, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        stripe = Image.new("RGBA", view.size, (0, 0, 0, 0))
        x, y = wide * scale / 2, high * scale * 0.5
        for thick, strength in ((sum(THICK) / 2, 120), (NOZZLE, 255)):
            ImageDraw.Draw(stripe).rounded_rectangle((x - LONG * scale / 2, y - thick * scale / 2, x + LONG * scale / 2, y + thick * scale / 2), thick * scale / 2, fill=(244, 114, 48, strength))
        sheet.paste(Image.alpha_composite(view, stripe).convert("RGB"), (k * wide * scale, 12 * scale))
        ImageDraw.Draw(sheet).text((k * wide * scale + wide * scale / 2, 6 * scale), words, fill=(25, 25, 25), font=ImageFont.load_default(5.2 * scale), anchor="mm")
    sheet.resize((2144, round(2144 * sheet.height / sheet.width)), Image.LANCZOS).quantize(200, dither=Image.Dither.NONE).save(ROOT / "docs/assets/img/jets.png", optimize=True)


def test():
    """The search on a block whose longest line is known, and on one that is shut in."""
    from manifold3d import Manifold
    block, room = Manifold.cube((40, 30, 10), True), Manifold.cube((60, 60, 60), True) - Manifold.cube((50, 50, 50), True)
    (long, seen, _), = reach([block])
    known, side = math.sqrt(40 ** 2 + 30 ** 2 + 10 ** 2), 40 * 30
    print(f"a block of 40 x 30 x 10 mm: {long:.1f} mm of the stripe, its longest line is {known:.1f}; {seen:.0f} mm2 seen, one side alone has {side}")
    hidden = reach([room, Manifold.cube((20, 20, 20), True)], ways=60)
    print(f"a block in a closed box: {hidden[1][1]:.1f} mm2 seen, {hidden[0][1]:.0f} of the box")
    return 0.96 < long / known < 1.04 and seen >= side and hidden[1][1] == 0


def main(*args):
    if args[:1] == ("--test",):
        sys.exit(int(not test()))
    units = helmet.read_glb(ROOT / "docs/viewer/goggle.glb", pack=True)[1]
    if args[:1] != ("--picture",):
        found = {"force": force(), "hit, mm of the stripe, mm2 seen, from where": what(units), "windows": windows(), "rings, N/mm2 at the least and as usual": rings(), "warmth": warms()}
        found = json.loads(json.dumps(found), parse_float=lambda v: round(float(v), 3))
        (HERE / "jets.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        for name, q in found.items():
            print(name)
            for key, row in list(q.items())[:40]:
                print(f"  {key}: {row if not name.startswith('hit') else f'{row[0]:.0f} mm, {HARDEST * row[0]:.1f} N, {row[1]:.0f} mm2 seen'}")
    draw(units)


if __name__ == "__main__":
    main(*sys.argv[1:])

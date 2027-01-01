#!/usr/bin/env python3
"""Do the eyepieces fog from outside, before a warm and sweating face? And the windows, when the goggle comes out of a cold car into a warm damp night?

    python3 mechanical/heat/fog.py             # fog.json beside this file and docs/assets/img/fog.svg; thirteen minutes on four cores
    python3 mechanical/heat/fog.py --air       # the same with the warmth of the glass as fog.json has it: half a minute
    python3 mechanical/heat/fog.py --test      # the air behind an eyecup against a handbook's formula, and against what others measured behind spectacles

Glass fogs when it is colder than the dew point of the air before it. So two things are wanted. How warm the glass stands, heat.py's cells of the whole head unit tell: once for the goggle's
own heat, once for a degree more before the face, once for a degree more outside, and everything else is a sum of the three. How damp the air before it is, a small sum tells: the air in
the eyecup is one room. Skin and eye warm it and give water to it, and it changes through the gap between the cup's rim and the face, which is measured on the two 3D files. README.md says
where the numbers come from.

The cells need what heat.py does. The gap needs manifold3d.
"""
import concurrent.futures as cf
import json
import multiprocessing
import pathlib
import sys

import numpy as np
from scipy.optimize import brentq

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KEPT, PICTURE = HERE / "fog.json", ROOT / "docs/assets/img/fog.svg"

# ---------------------------------------------------------------- what skin, eye and breath give off
DRY = 1 / 5000                                              # m/s: skin at rest lets through 5 to 27 g/m2h in a room, by whom one asks
TEARS = 4e-4                                                # m/s: 22 to 39 g/m2h from an open eye in a room, held back by the film of oil on it
SIZES = 10.5e-4, 2.0e-4, np.pi * 0.0181 ** 2, 12e-4        # m2 within one eyecup: skin, open eye, glass, rubber
BREATH = 33.0, 0.95                                         # °C, and how full of water
SKINS = (-40, 18.0), (-10, 25.5), (25, 33.5), (35, 35.0)    # °C of brow and lids in air of so many: the second is Gavhed's, in still air
WIND = {"still air": 0.0, "walking, 1 m/s": 1.0, "running, 3 m/s": 3.0}
WATTS = 9.3, 6.2                                            # the most and the least that the head unit takes at night: docs/power.md, and heat.py's case with 9.3
NEAR, STEPS = 10.0, [10.0] * 12 + [60.0] * 18 + [300.0] * 4               # W/m2K between the face and what looks at it, air and radiation; and the steps of the start, s
FILMS = 10.6, 17.5, 28.0                                    # W/m2K from the goggle to the air in the three, air and radiation: heat.py's, and the third by the same law
OUTSIDE = 5.0                                               # W/m2K of it by still air alone, which also carries the water
AIR, HEAT, MELTS = 353.0, 1006.0, 2.5e6                     # kg/m3 times K, J/kgK, J/kg that water gives off when it settles
FREEZES, SHINES = 3.34e5, 4.6                               # J/kg of ice, W/m2K by radiation at 0 °C
HAZE = 0.05                                                 # g/m2: a faint haze


def full(celsius, over=None):
    """g of water in 1 m3 of air that can't hold more, over water, and over ice when it freezes (the WMO's formula)."""
    t = np.asarray(celsius, float)
    ice = (t < 0) & (over != "water")
    return 1000 * 611.2 * np.where(ice, np.exp(22.46 * t / (272.62 + t)), np.exp(17.62 * t / (243.12 + t))) / (461.5 * (t + 273.15))


def dew(grams, celsius):
    """°C at which air of `celsius` with so much water in 1 m3 begins to lose it, as water or as frost. On its way there it shrinks."""
    return brentq(lambda t: float(full(t)) * (t + 273.15) - grams * (celsius + 273.15), -70, 70)


def over(grams, celsius, glass):
    """g/m3 by which such air is too damp for a glass of that warmth."""
    return grams * (celsius + 273.15) / (glass + 273.15) - float(full(glass))


def skin(air):
    return float(np.interp(air, *zip(*SKINS)))


# ---------------------------------------------------------------- the air behind the cup
def gaps(count=72):
    """Between the rim of the left eyecup and the model's face, all round, from outward over up: how wide in m; and the rim's radius."""
    sys.path.insert(0, str(HERE.parents[0] / "helmet"))
    import helmet
    parts = helmet.read_glb(ROOT / "docs/viewer/goggle.glb")[1]
    cup = next(s for unit, n, s in parts if unit == "left pod" and n.startswith("Eyecup"))
    head = next(s for _, n, s in helmet.read_glb(ROOT / "docs/viewer/helmet.glb")[1] if n == "Head").to_mesh()
    p = np.array(cup.to_mesh().vert_properties)[:, :3]
    middle, mouth = (p.min(0) + p.max(0)) / 2, p[:, 1].min()
    rim = p[p[:, 1] < mouth + 0.3]
    radius = np.hypot(rim[:, 0] - middle[0], rim[:, 2] - middle[2]).mean()
    a, b, c = (np.array(head.vert_properties)[:, :3][np.array(head.tri_verts)[:, i]] for i in range(3))
    wide = []
    for angle in np.linspace(0, 2 * np.pi, count, endpoint=False):
        x, z = middle[0] + radius * np.cos(angle), middle[2] + radius * np.sin(angle)
        area = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (b[:, 2] - a[:, 2])
        flat = np.abs(area) < 1e-6
        area = np.where(flat, 1, area)
        u = ((x - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (z - a[:, 2])) / area
        v = ((b[:, 0] - a[:, 0]) * (z - a[:, 2]) - (x - a[:, 0]) * (b[:, 2] - a[:, 2])) / area
        hit = ~flat & (u >= 0) & (v >= 0) & (u + v <= 1)
        wide.append(mouth - (a[hit, 1] + u[hit] * (b[hit, 1] - a[hit, 1]) + v[hit] * (c[hit, 1] - a[hit, 1])).max())
    return np.maximum(wide, 0.3) * 1e-3, radius * 1e-3      # where it touches, hairs and folds of the skin still leave a little


def exchange(inside, outside, wide, radius, wind=0.0, lip=3e-3, holds=0.6):
    """m3/s that go out of the cup and into it: what is warmer inside leaves above, and the air follows from below."""
    a = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    gap = np.interp(a, np.linspace(0, 2 * np.pi, len(wide) + 1), np.r_[wide, wide[0]])
    up, across = radius * np.sin(a), radius * 2 * np.pi / 720
    lift = AIR / (273.15 + outside) - AIR / (273.15 + inside)
    k2, k1 = AIR / (273.15 + 0.5 * (inside + outside)) / (2 * holds ** 2), 12 * 1.8e-5 * lip / gap ** 2         # Pa for m2/s2, and for m/s: what rubs in a narrow gap

    def through(level):
        push = level + lift * 9.81 * up
        return np.sign(push) * (np.sqrt(k1 ** 2 + 4 * k2 * np.abs(push)) - k1) / (2 * k2) * gap * across
    span = abs(lift) * 9.81 * radius * 2 + 1e-9
    q = through(brentq(lambda p: through(p).sum(), -span, span))
    return float(np.hypot(q[q > 0].sum(), 0.025 * (gap * across).sum() * wind))      # and what gusts push through an opening on one side


def cup(air, damp, wet, glass, hold, wide, radius, wind=0.0, breath=0.0, before=None, sizes=SIZES, flows=None):
    """The air in the eyecup and the glass before it. wet: how much of the skin sweat covers. glass: °C at which the glass would stand if nothing were before it, and hold, W/m2K, how
    fast it holds on to that. breath: that share of the air that comes in. before: °C of the glass, where it is known. flows: m3/s, where the gap isn't."""
    face, (lids, open_, pane, rubber) = skin(air), sizes
    eye, water = min(34.5, face + 4), damp * float(full(air, "water"))
    come, water = air + breath * (BREATH[0] - air), water + breath * (BREATH[1] * float(full(BREATH[0])) - water)
    h = 4 + 6 * wind ** 0.6 * 0.5                           # W/m2K in the cup; the wind outside brings half of what it would on a bare face
    shine = 4 * 5.67e-8 * 0.85 * (273.15 + 0.5 * (air + face)) ** 3
    t = np.array([0.5 * (air + face)] * 3)                  # air in the cup, glass, rubber
    for _ in range(300):
        q = exchange(t[0], air, wide, radius, wind) if flows is None else flows
        k = q * AIR / (273.15 + t[0]) * HEAT
        A = np.array([[k + h * sum(sizes), -h * pane, -h * rubber], [-h, hold + h + shine, -0.3 * shine], [-h, -0.5 * shine, h + shine + 10]])
        b = np.array([k * come + h * (lids * face + open_ * eye), hold * glass + 0.7 * shine * face, 0.5 * shine * face + 10 * air])
        if before is not None:
            A[1], b[1] = (0, 1, 0), before
        new = np.linalg.solve(A, b)
        if np.abs(new - t).max() < 1e-4:
            break
        t = 0.5 * (t + new)
    moves = h / (AIR / (273.15 + t[0]) * HEAT) * 1.11       # m/s at which a wet face gives its water to the air, by Lewis
    gives = lids * (wet * moves + (1 - wet) / (1 / DRY + 1 / moves)), open_ * TEARS
    grams = (q * water + gives[0] * float(full(face, "water")) + gives[1] * float(full(eye, "water"))) / (q + sum(gives))
    return {"air": t[0], "glass": t[1], "g/m3": grams, "dew point": dew(grams, t[0]), "l/min": q * 6e4, "moves": moves, "around": (h * t[0] + 0.7 * shine * face + 0.3 * shine * t[2]) / (h + shine)}


# ---------------------------------------------------------------- how warm the glass stands
def units():
    """The answers of eyepiece and windows to the goggle's own 9.3 W, and to a degree more before the face or outside: for good, and from the first moment on."""
    global GOGGLE, LOOK
    import heat
    c = GOGGLE = heat.Cells(heat.goggle())
    x, z = (c.lo[i] + (np.arange(c.cells.shape[2 - i]) + 0.5) * heat.CELL for i in (0, 2))
    LOOK = {}
    for i, name in enumerate(c.names):
        on = np.nonzero((c.cells == i + 1) & ((c.face if name.startswith("Cover glass") else c.skin) > 0))
        if name.startswith("Cover glass"):                  # its middle, through which one looks
            near = np.hypot(np.abs(x[on[2]]) - heat.layout.evaluate()["ipd"] / 2, z[on[0]]) < 6
            LOOK["eyepiece"] = tuple(q[near] for q in on)
        elif " window, " in name and on[0].size:
            LOOK[name.split(",")[0].lower()] = on
    jobs = [("start", what, 10.6) for what in ("own", "face", "outside")] + [("for good", what, h) for h in FILMS for what in ("own", "face")]
    with cf.ProcessPoolExecutor(4, multiprocessing.get_context("fork")) as pool:        # each takes up to 3 GB
        return dict(zip((", ".join(map(str, j)) for j in jobs), pool.map(unit, jobs)))


def unit(job):
    import heat
    import pyamg
    import scipy.sparse as sp
    (kind, what, h), c = job, GOGGLE
    out, face = h * c.skin[c.inside] * 1e-6, NEAR * c.face[c.inside] * 1e-6
    rhs = {"own": c.watts(heat.INSIDE | heat.NIGHT), "face": face, "outside": out}[what]
    store, t, last, now, found = c.c[c.inside].astype(float) * heat.CELL ** 3 * 1e-3, np.zeros(len(rhs)), None, 0.0, {"seconds": []}
    for step in STEPS if kind == "start" else [np.inf]:
        if step != last:
            A = (c.pairs + sp.diags(out + face + store / step)).tocsr()
            help_, last = pyamg.smoothed_aggregation_solver(A, max_coarse=500).aspreconditioner(), step
        t = c.cg(A, rhs + store * t / step, t, help_)
        now += step
        found["seconds"].append(now if np.isfinite(now) else None)
        whole = c.full(t)
        for name, where in LOOK.items():
            found.setdefault(name, []).append(round(float(whole[where].mean()), 4))
    print(job, {n: q[-1] for n, q in found.items()}, flush=True)
    return found


def holds(warm, h):
    """Of the glass: how much warmer than the air the goggle's own heat alone would keep it, were nothing before it; and W/m2K with which it holds on to that."""
    bare, near = (warm[f"for good, own, {h}"]["eyepiece"][-1], warm[f"for good, face, {h}"]["eyepiece"][-1])
    return bare / (1 - near), NEAR * (1 - near) / near      # of the heat that flows in at the rim and from behind, and of one more degree before it, the same way is known


def steadily(warm, wide, radius):
    """K between the glass and the dew point of the air before it, in air from -40 to +35 °C. Below zero it fogs."""
    out, airs = {"air": [*range(-40, 36)]}, range(-40, 36)
    for (wind, speed), h in zip(WIND.items(), FILMS):
        own, hold = holds(warm, h)
        for heat, share in (("9.3 W", 1), ("6.2 W", WATTS[1] / WATTS[0]), ("off", 0)):
            for state, wet in (("at rest", 0), ("dripping wet", 1)):
                found = [cup(air, 0.8, wet, air + share * own, hold, wide, radius, speed) for air in airs]
                out[f"{wind}, {heat}, {state}"] = [round(q["glass"] - q["dew point"], 2) for q in found]
                if wind == "still air":
                    out[f"{wind}, {heat}, {state}, glass and dew point"] = [[round(q["glass"], 2), round(q["dew point"], 2)] for q in found]
    return out


def coldest(airs, room):
    """°C above which the glass stays clear all the way up to 35."""
    bad = [i for i, q in enumerate(room) if q < 0]
    if not bad:
        return None
    i = bad[-1]
    return airs[i] + room[i] / (room[i] - room[i + 1]) if i + 1 < len(room) else float("inf")


def breathes(air, warmer, hold, wide, radius):
    """Share of the air coming into the cup, %, that has to be breath before a resting wearer's eyepiece fogs."""
    def clear(breath):
        q = cup(air, 0.8, 0, air + warmer, hold, wide, radius, breath=breath)
        return q["glass"] - q["dew point"]
    return round(100 * brentq(clear, 0, 1)) if clear(1) < 0 < clear(0) else None


def begins(warm, wide, radius, air, damp, wet, on, was, minutes=40):
    """The goggle, as cold or warm as `was`, is put on in such air, and switched on or not. How long is there water or frost on the glass before the eye, s, and how much at most, g/m2?"""
    own, face, outside = ({k: np.r_[0, q[k]] for k in ("seconds", "eyepiece")} for q in (warm[f"start, {n}, 10.6"] for n in ("own", "face", "outside")))
    step, glass, film, most, clear = 5.0, [], 0.0, 0.0, 0.0
    times = np.arange(0, minutes * 60 + step, step)
    own, face, outside = (np.interp(times, q["seconds"], q["eyepiece"]) for q in (own, face, outside))
    before, last = np.zeros(len(times)), float(was)         # what stands before the glass, as so many °C at NEAR W/m2K
    for i, now in enumerate(times):
        here = cup(air, damp, wet, air, NEAR, wide, radius, before=last)
        settles = here["moves"] * over(here["g/m3"], here["air"], last)                 # g/m2s, and what has settled goes again when the glass has become warmer
        settles = max(settles, -film / step)
        before[i] = here["around"] + settles * 1e-3 * MELTS / NEAR - was
        film += settles * step
        most = max(most, film)
        if film > HAZE:
            clear = now + step
        grown = np.diff(before[:i + 1], prepend=0.0) @ face[i::-1]
        last = was + on * own[i] + grown + (air - was) * outside[i]
        glass.append(last)
    return {"s": clear if clear < times[-1] else None, "g/m2": round(most, 1)}


def windows(warm, air, damp, was, on, minutes=180):
    """From a cooled car into a damp warm night: how long the windows before cameras, light and core are wet, s."""
    wet, water, step = {}, damp * float(full(air, "water")), 5.0
    seconds = np.r_[0, warm["start, own, 10.6"]["seconds"]]
    times = np.arange(0, minutes * 60, step)
    for name in (n for n in warm["start, own, 10.6"] if " window" in n):
        answers = []
        for what, end in (("own", warm["for good, own, 10.6"][name][-1]), ("outside", 1 - warm["for good, face, 10.6"][name][-1])):
            q = np.r_[0, warm[f"start, {what}, 10.6"][name]]
            slow = (seconds[-1] - seconds[-4]) / np.log((end - q[-4]) / (end - q[-1]))  # after the time that was calculated it goes on as it ended
            answers.append(np.where(times <= seconds[-1], np.interp(times, seconds, q), end - (end - q[-1]) * np.exp(-(times - seconds[-1]) / slow)))
        film = clear = 0.0
        for now, warms, follows in zip(times, *answers):
            settles = max(OUTSIDE / (AIR / (273.15 + air) * HEAT) * 1.11 * over(water, air, was + on * warms + (air - was) * follows), -film / step)
            film += settles * step
            if film > HAZE:
                clear = now + step
        wet[name] = clear
    return wet


def slow(warm):
    """s in which the whole goggle gets two thirds of its way to being warm, in still air."""
    own = warm["start, own, 10.6"]
    return -own["seconds"][-1] / np.log(1 - own["camera window"][-1] / warm["for good, own, 10.6"]["camera window"][-1])


def halts(warm, wide, radius):
    """Flipped up and dark the goggle cools. After how many minutes would its glass fog, were it put before a dripping wet face again?"""
    out = {}
    for (wind, speed), h in list(zip(WIND.items(), FILMS))[:2]:
        own, hold = holds(warm, h)
        for air in (0, -10):
            def clear(share):
                q = cup(air, 0.8, 1, air + share * own, hold, wide, radius, speed)
                return q["glass"] - q["dew point"]
            out[f"{air} \u00b0C, {wind}"] = round(slow(warm) * FILMS[0] / h * -np.log(brentq(clear, 0, 1)) / 60) if clear(1) > 0 else 0
    return out


# ---------------------------------------------------------------- freezing rain
def melts(air, film, damp=0.95, rain=2.5):
    """W/m2 that a wet surface of 0 °C loses in such rain, mm/h, that is as cold as the air: that much keeps ice from settling on it."""
    moves = (film - SHINES) / (AIR / (273.15 + air) * HEAT) * 1.11
    return film * -air + moves * max(float(full(0)) - damp * float(full(air, "water")), 0) * 1e-3 * (MELTS + FREEZES) + rain / 3600 * 4190 * -air


def ice(warm):
    """How cold freezing rain may be for a goggle that runs, how fast ice grows on one that is off, and how long 6 mm of it hold on once it is switched on."""
    sizes = json.loads((HERE / "results.json").read_text())["air reaches, cm2"] * 1e-4
    out = {"a crust of 6 mm on the head unit, g": round(sizes * 6e-3 * 917e3), "stays free of ice down to, \u00b0C": {}, "ice on one that is off, mm in an hour at -10 \u00b0C, with water of 0 \u00b0C": {}, "a crust of 6 mm loosens after, min": {}}
    holds_ = slow(warm) * FILMS[0] * sizes + 6e-3 * 917 * 2050 * sizes                        # J/K of the goggle and of the ice on it
    for (wind, _), film in zip(WIND.items(), FILMS):
        for watts in WATTS:
            out["stays free of ice down to, \u00b0C"][f"{wind}, {watts} W"] = round(brentq(lambda air: melts(air, film) - watts / sizes, -40, -0.01), 1)
            for air in (-5, -10):
                under = watts / (film * sizes * 1.25) + watts / sizes * 6e-3 / 2.2      # the crust makes the goggle a quarter larger, and holds some warmth back
                left = 1 + air / under
                out["a crust of 6 mm loosens after, min"][f"{air} \u00b0C, {wind}, {watts} W"] = round(-holds_ / (film * sizes * 1.25) * np.log(left) / 60) if left > 0 else None
        out["ice on one that is off, mm in an hour at -10 \u00b0C, with water of 0 \u00b0C"][wind] = round(melts(-10, film, rain=0) / (FREEZES * 917) * 3600 * 1000, 1)
    return out


# ---------------------------------------------------------------- what comes of it
def main():
    if "--test" in sys.argv:
        return test()
    out = json.loads(KEPT.read_text()) if "--air" in sys.argv else {}
    wide, radius = gaps()
    warm = out["answers"] if "--air" in sys.argv else units()
    out = {"gap between eyecup and face, mm": {"outward": wide[0], "up": wide[18], "to the nose": wide[36], "down": wide[54]}, "open, cm2": wide.mean() * 2 * np.pi * radius * 10}
    out = {k: ({n: round(float(q) * 1e3, 1) for n, q in v.items()} if isinstance(v, dict) else round(float(v) * 1e3, 1)) for k, v in out.items()}
    out["by its own 9.3 W, K above the air"] = {w: {n: q[-1] for n, q in warm[f"for good, own, {h}"].items() if n != "seconds"} for w, h in zip(WIND, FILMS)}
    room = steadily(warm, wide, radius)
    tight = steadily(warm, np.full(4, 0.3e-3), radius)
    out["clear above, \u00b0C"] = {k: q if q is None else round(q) for k, q in ((k, coldest(room["air"], room[k])) for k in room if k != "air" and "glass" not in k)}
    out["clear above, \u00b0C, with the cups pressed on all round"] = {k: q if q is None or np.isinf(q) else round(q) for k, q in ((k, coldest(tight["air"], tight[k])) for k in tight if "still" in k and "glass" not in k)}
    own, hold = holds(warm, 10.6)
    out["air in the cup at 0 \u00b0C, dripping wet"] = {k: round(float(q), 2) for k, q in cup(0, 0.8, 1, own, hold, wide, radius).items() if k in ("air", "glass", "g/m3", "dew point", "l/min")}
    out["it fogs when so much of the air in the cup is breath, %"] = {f"{air} \u00b0C, {heat}": breathes(air, share * own, hold, wide, radius)
                                                                     for air in (-20, 0, 10) for heat, share in (("9.3 W", 1), ("6.2 W", WATTS[1] / WATTS[0]), ("off", 0))}
    out["put on as cold as the air, s until clear, and g/m2 at most"] = {
        f"{air} \u00b0C, {heat}, {state}": begins(warm, wide, radius, air, 0.8, wet, on, air) for air in (-20, -10, 0, 10) for heat, on in (("switched on then", 9.3 / 9.3), ("left off", 0)) for state, wet in (("at rest", 0), ("dripping wet", 1))}
    out["from a cooled car of 20 \u00b0C into 30 \u00b0C and 88 %, s until clear"] = {
        heat: windows(warm, 30, 0.88, 20, on) | {"eyepiece, worn": begins(warm, wide, radius, 30, 0.88, 0, on, 20)["s"]} for heat, on in (("switched on then", 1), ("left off", 0))}
    out["out of -10 \u00b0C into a room of 21 \u00b0C and 95 %, as method 524.1 asks, s until clear"] = {heat: windows(warm, 21, 0.95, -10, on) for heat, on in (("switched on then", 1), ("left off", 0))}
    out["flipped up and dark for so many min it would still not fog before a dripping wet face"] = halts(warm, wide, radius)
    out["in freezing rain"] = ice(warm)
    out["answers"] = warm
    KEPT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "answers"}, indent=1, ensure_ascii=False))
    draw(room)


def draw(room):
    """K between the glass and the dew point of the air before it, over the air's temperature."""
    INK, SOFTER, HAIR, GREY, BLUE, WASH = "#191919", "#666666", "#dddddd", "#9a9a9a", "#257de0", "#dbe8fa"
    left, top, across, high, first, last, most, least, out = 62, 44, 640, 300, -40, 35, 20, -25, []
    x, y = (lambda air: left + across * (air - first) / (last - first)), (lambda k: top + high * (most - k) / (most - least))

    def text(at, to, words, ink=INK, more=""):
        out.append(f'<text x="{at:.0f}" y="{to:.0f}" fill="{ink}"{more}>{words}</text>')

    def points(key):
        return [(x(a), y(min(max(k, least), most))) for a, k in zip(room["air"], room[key]) if least <= k <= most]
    text(left - 46, 22, "How much warmer than the dew point of the air before it the eyepiece's glass is, K", more=' font-weight="bold"')
    for k in range(-20, most + 1, 10):
        out.append(f'<path d="M{left} {y(k):.1f}H{left + across}" stroke="{HAIR}"/>')
        if k:
            text(left - 10, y(k) + 5, f"{k:+d}".replace("-", "\u2212"), SOFTER, ' text-anchor="end"')
    for air in range(first, last + 1, 10):
        out.append(f'<path d="M{x(air):.1f} {top + high}v6" stroke="{SOFTER}"/>')
        text(x(air), top + high + 22, f"{air}".replace("-", "\u2212"), SOFTER, ' text-anchor="middle"')
    text(left + across / 2, top + high + 46, "air outside, \u00b0C, still", SOFTER, ' text-anchor="middle"')
    wide = points("still air, 9.3 W, dripping wet") + points("still air, 6.2 W, dripping wet")[::-1]
    out.append(f'<path d="M{"L".join(f"{a:.1f} {b:.1f}" for a, b in wide)}Z" fill="{WASH}" fill-opacity="0.75"/>')
    out.append(f'<path d="M{left} {y(0):.1f}H{left + across}" stroke="{SOFTER}" stroke-width="1.5"/>')
    text(left - 10, y(0) + 5, "0", SOFTER, ' text-anchor="end"')
    text(left + across, y(0) + 18, "below this line it fogs", SOFTER, ' text-anchor="end"')
    for state, ink, more in (("9.3 W, dripping wet", BLUE, ""), ("6.2 W, dripping wet", BLUE, ""), ("off, dripping wet", GREY, ""), ("off, at rest", GREY, ' stroke-dasharray="7 5"')):
        path = "L".join(f"{a:.1f} {b:.1f}" for a, b in points(f"still air, {state}"))
        out.append(f'<path d="M{path}" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round"{more}/>')
    for words, at, to, side in NAMES:
        for row, line in enumerate(words.split("\n")):
            text(x(at), y(to) + 18 * row, line, INK, f' text-anchor="{side}"')
    PICTURE.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {left + across + 30} {top + high + 60}" font-family="sans-serif" font-size="14">\n'
                       '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


NAMES = (("switched on, face dripping wet", -39, 12, "start"), ("switched off, face at rest", 6, 2.4, "start"), ("switched off, face dripping wet", -12, -13, "start"))


def test():
    def say(what, ours, theirs, within):
        good = abs(ours - theirs) <= within
        print(f"{what}: {ours:.3g}, where {theirs:.3g} is right{'' if good else ': WRONG'}")
        return good
    wide, lift = np.full(8, 0.02), AIR / 293.15 - AIR / 303.15
    good = [say("a ring open 20 mm wide, 10 K, l/min", exchange(30, 20, wide, 0.017, lip=0) * 6e4,
                6e4 * 0.6 * 0.02 * 0.017 * np.sqrt(2 * lift / (AIR / 298.15) * 9.81 * 0.017) * 2.39628, 0.1),        # the integral of sqrt(sin) over half a turn
            say("the same 0.5 mm wide, where only friction counts", exchange(30, 20, np.full(8, 0.5e-3), 0.017) * 6e4, 6e4 * 2 * lift * 9.81 * 0.017 ** 2 * 0.5e-3 ** 3 / (12 * 1.8e-5 * 3e-3), 0.001),
            say("air is full of water at 20 \u00b0C with, g/m3", float(full(20)), 17.3, 0.1), say("and at -20, over ice", float(full(-20)), 0.88, 0.02),
            say("the dew point of a room of 20 \u00b0C and 50 %", dew(0.5 * float(full(20)), 20), 9.3, 0.1)]
    # Behind spectacles with closed sides, in a room of 22.6 degrees and 16 %, Moon and others measured these, worn as usual and pressed on. One number is free in each: the air that gets in
    global SKINS
    kept, SKINS = SKINS, ((0, 34.0), (40, 34.0))
    for how, celsius, percent, off in (("as usual", 28.55, 37.67, 8.96), ("pressed on", 30.98, 72.58, 4.42)):
        def behind(q):
            r = cup(22.55, 0.1576, 0, 22.55, 9.0, None, None, sizes=(15e-4, 2e-4, 15e-4, 8e-4), flows=q)
            return float(r["air"]), 100 * float(r["g/m3"] / full(r["air"]))
        q = brentq(lambda q: behind(q)[1] - percent, 1e-8, 1e-4)
        good.append(say(f"behind spectacles {how} {percent:.0f} % was measured, which {q * 6e4:.2f} l/min of fresh air explain; then it is so warm there, \u00b0C", behind(q)[0], celsius, 1.5))
    SKINS = kept
    sys.exit(not all(good))


if __name__ == "__main__":
    main()

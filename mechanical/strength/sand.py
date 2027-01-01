#!/usr/bin/env python3
"""What do dust and sand do outside the seals? Which gaps does a grain get into, which of them close on it, and how much sand hits each window?

    python3 mechanical/strength/sand.py                    # sand.json beside this file; ten seconds
    python3 mechanical/strength/sand.py --before OLDER.glb   # the same for the 3D file of the version before, and docs/assets/img/sand.svg with both
    python3 mechanical/strength/sand.py --test             # the search for a grain's way on gaps made up for it, and the sums beside sums by hand

What keeps water out keeps dust out too (water.py). This looks at everything that moves on the wet side of the seals. A gap that stays narrower than a grain of sand never sees one.
A gap that is always wider lets it fall out again. What jams is a gap that opens, takes a grain in and closes. So the program moves each part along its way in the 3D file and
looks for the thickest grain that gets in. Then it counts the sand that method 510.7 blows at each window, and holds it against what others have measured.
What this counts on stands in README.md.

Needs manifold3d and numpy.
"""
import json
import math
import pathlib
import sys

import manifold3d
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mechanical/helmet"))
import helmet  # noqa: E402
from layout import BEFORE, NOW  # noqa: E402

# The test, MIL-STD-810H method 510.7: https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-510.7-Sand-and-Dust.pdf
SAND = 0.15, 0.6, 0.85                  # mm: the finest grain, the size that 90 of 100 g stay below, the coarsest
WIND = 18, 29                           # m/s: at least, and in gusts
CLOUDS = {"nature": 0.18, "beside vehicles": 1.1, "under a helicopter": 2.2}     # g of sand in a cubic metre
MINUTES = 90                            # on each side that could suffer
QUARTZ = 2650                           # kg/m3
# How far the eyepiece moves for its settings, mm towards the screen (docs/display-optics.md)
FOCUS = {-4: 0.71, -3: 0.47, -2: 0.23, -1: 0.0, 0: -0.23, 1: -0.45, 2: -0.66}
TURNS = ("Lens cell", "Cover glass", "Eyepiece front ring", "Eyecup", "Lens 1", "Lens 2", "Lens 3", "Front films", "Rear films", "Field lens")        # what turns with it
# Windows that the wind reaches, and what they are made of
WINDOWS = {"Camera window, ": "sapphire", "Thermal window, ": "germanium", "Flood light window, ": "sapphire", "Spot lens": "plastic", "Cover glass": "glass"}
# Measured. Glass mirrors in a wind channel, 20 m/s: 0.073 g/cm2 of this sand took 0.6 % of the light that goes through their face twice:
# https://elib.dlr.de/136735/1/2020%20Wiesinger%20Sandstorm%20erosion%20on%20solar%20reflectors.pdf . The chip that a grain knocks out grows with its speed to the power 2.37
# (equation 1, after Feng and Ball: https://elib.dlr.de/120298/1/Assessment%20of%20Sandstorms%20final.pdf), so the face of it with two thirds of that
GLASS = 0.073, 0.006 / 2, 20, 2.37 * 2 / 3
# Sapphire, quartz grains of 0.125 to 0.177 mm at 168 m/s, 0.01 and 0.03 g/cm2: to the eye undamaged, under the microscope single marks:
# https://telaztec.com/wp-content/uploads/2023/04/SPIE_7302-0J_Sapph-ARMs_WD2009a.pdf
SAPPHIRE = 0.125, 168, (0.01, 0.03)
# Hard anodise on hard anodise, mm3 for each N and m, with grains of 0.19 mm between them and without (worked out from the weights lost: https://etd.auburn.edu/handle/10415/4390)
WEARS = {"coarse sand": (2.0e-3, 5.8e-3), "no sand": (2.6e-5, 3.6e-4)}
COAT = 0.025                            # mm
SLIDE = 8.0, 22.0, 9.0, 1.5, 0.0125     # N on a pod's rear pin (slide.py), m in ten years (3 mm out and back every day), mm of bore, the pin's radius, the play to one side
CLOTH = 0.10                            # mm between the wires of 150 mesh: https://www.twpinc.com/150-mesh-t316-stainless-0026-wire-dia
RUBBER = 2.5                            # MPa: silicone of 50 Shore A, stretched a little (Gent's formula, squeeze.py)
MUD = 0.05, 0.10                        # MPa that it takes to shear dried mud
# A grain between two faces: it breaks at 41.7 MPa on its thickness squared if it is 2 mm thick, a smaller one later: https://nottingham-repository.worktribe.com/OutputFile/982424
BREAKS = 41.7, 2.0, 3 / 3.3
KNOB = 3.3, 20.0                        # N at the edge that a knob may ask for at most (https://hfcc.dot.gov/publications/docs/GeneralGuidance/zz_FAA_GeneralGuidanceDoc_Chapter_06_Section_04.html), its radius here, mm
FOCUS_THREAD = 36.5, 0.75, 0.2          # mm across the middle of its flanks, mm a turn, friction
# A piece of a polyethylene bag before the thermal window: mm, MPa at which it tears, how far it stretches until then when pulled fast (our guess) and slowly. It lets 79 % of the
# light from 7 to 14 micrometres through: https://www.mdpi.com/1996-1073/15/22/8340
FILM = 0.059, 24.0, (3.0, 7.6)


# ---------------------------------------------------------------- a grain's way
def cut(solid, x=0.0, z=0.0, turn=0.0):
    """A part cut by the upright plane through this axis that points ahead, or by one turned about it: a flat shape in (-z, ahead)."""
    return solid.translate((-x, 0, -z)).rotate((0, turn, 0)).rotate((0, -90, 0)).slice(0)


def box(low, high):
    return manifold3d.CrossSection.square(tuple(np.subtract(high, low))).translate(tuple(low))


def grain(stands, room, outside, inside, most=2.0, fine=0.005):
    """The thickest grain, mm, that gets from one place to the other between these shapes. Its middle stays half its thickness away from all of them."""
    def gets_in(d):
        free = (room - stands.offset(d / 2, manifold3d.JoinType.Round, 2.0, 48)).decompose()
        return any(not (p ^ outside).is_empty() and not (p ^ inside).is_empty() for p in free)

    low, high = 0.0, most
    if gets_in(most):
        return most
    while high - low > fine:
        d = (low + high) / 2
        low, high = (d, high) if gets_in(d) else (low, d)
    return round((low + high) / 2, 2) if low else 0.0


def focus(parts):
    """The slit behind the ring that one turns to focus, at each setting: the thickest grain that gets to the thread, at whatever bearing it comes in."""
    pod = [(name, s) for unit, name, s in parts if unit == "left pod" and not s.is_empty()]
    cell = next(s for name, s in pod if name == "Lens cell")
    low, high = np.array(cell.bounding_box()).reshape(2, 3)
    x, z = (low[0] + high[0]) / 2, (low[2] + high[2]) / 2
    add, union = manifold3d.OpType.Add, manifold3d.CrossSection.batch_boolean
    body, cup = next(s for name, s in pod if name == "Pod body"), next(s for name, s in pod if name == "Eyecup")
    front = min(p[1] for ring in (cut(body, x, z, 180) ^ box((-24, 20), (-18, 40))).to_polygons() for p in ring)            # of the collar that the thread is cut in
    behind = max(p[1] for ring in (cut(cell, x, z, 180) ^ box((-19.6, 20), (-19.3, 40))).to_polygons() for p in ring)       # the ring that one turns
    room, out = box((-31, 8), (-15, 46)), {}
    for setting, moved in FOCUS.items():
        there = []
        for turn in range(0, 360, 15):
            stands = union([cut(s, x, z, turn).translate((0, moved)) if name.startswith(TURNS) else cut(s, x, z, turn) for name, s in pod], add)
            there.append(grain(stands ^ room, room, box((-31, 24), (-30, 26)), box((-19.4, behind + moved), (-18.1, front + 0.8))))
        out[setting] = max(there)
    found = {"grain_mm": out}
    if max(out.values()) > 0.05:                                    # where one single grain of this size stops it
        found["stopped_at"] = {d: round(float(np.interp(d, list(out.values()), list(out))), 1) for d in (0.3, SAND[1], SAND[2])}
    else:                                                           # a lip closes it: how far it reaches over the collar, and how hard it lies on it
        lip = cut(cup, x, z, 180) ^ box((-24, front + 0.3), (-15, front + 5))
        ends = np.concatenate([np.asarray(q) for q in lip.to_polygons()])
        inner, outer = -ends[:, 0].max(), -ends[:, 0].min()
        collar = -min(p[0] for ring in (cut(body, x, z, 180) ^ box((-24, front), (-15, front + 0.5))).to_polygons() for p in ring)
        tight = (collar - inner) / inner
        found["lip"] = {"reaches_mm": {k: round(float(ends[:, 1].max() - front + FOCUS[k]), 2) for k in FOCUS}, "narrower_mm": round(float(collar - inner), 2),
                        "presses_kPa": round(1000 * RUBBER * tight * (outer - inner) / collar, 1), "wind_kPa": round(0.6 * WIND[1] ** 2 / 1000, 1)}
    return found


def near(moving, standing, ways, most=1.0):
    """The narrowest place between things that move and things that stand, along the way: [[what moves, beside what, mm]], up to 1 mm."""
    out = {}
    for name, s in moving:
        for other, q in standing:
            gap = min(way(s).min_gap(q, most) for way in ways)
            if gap < most:
                key = name.split(",")[0], other.split(",")[0]
                out[key] = min(out.get(key, most), gap)
    return [[*key, round(float(gap), 2)] for key, gap in sorted(out.items(), key=lambda q: q[1])]


def slide(parts):
    """Beside what an eyepiece passes when it is set to the wearer's eyes, 58 to 72 mm apart."""
    pod = [(name, s) for unit, name, s in parts if unit == "left pod" and name in ("Pod body", "Pod cover")]
    x = np.array(pod[0][1].bounding_box()).reshape(2, 3).mean(0)[0]
    head = [(name, s) for unit, name, s in parts if unit == "head" and name.startswith(("Pod carrier", "Sensor housing", "Rear cover", "Eye-spacing pin")) and not s.is_empty()]
    return near(pod, head, [lambda s, d=half - x: s.translate((d, 0, 0)) for half in (29, 32, 36)])


def flaps(parts):
    """Beside what a lens flap passes when it is swung over, but for its closed end, where it lies on the window's cap."""
    head = [(name, s) for unit, name, s in parts if unit != "pack" and not s.is_empty()]
    hinge = np.array(next(s for name, s in head if name.startswith("Shoulder screw")).bounding_box()).reshape(2, 3).mean(0)
    moving = [q for q in head if q[0].startswith(("Lens flap", "Near lens"))]
    standing = [q for q in head if q[0].startswith(("Sensor housing", "Spot light barrel", "Camera window cap", "Shoulder screw", "Pod carrier", "Mount bridge"))]
    ways = [lambda s, a=a: s.translate((0, -hinge[1], -hinge[2])).rotate((-a, 0, 0)).translate((0, hinge[1], hinge[2])) for a in range(0, 260, 10)]
    return near(moving, standing, ways)


def keys(parts):
    """The ring of air round each button's cap in the lid: how wide, how deep, and what dried mud in it would hold back."""
    lid = next(s for unit, name, s in parts if name == "Button lid")
    out = []
    for key in (s for unit, name, s in parts if name == "Key"):
        low, high = np.array(key.bounding_box()).reshape(2, 3)
        y, z = (low[1:] + high[1:]) / 2

        def radii(solid, x):
            """How far a part's outlines lie from the key's middle, across the button: the nearest and the farthest point of each."""
            return [(np.hypot(p[:, 0], p[:, 1]).min(), np.hypot(p[:, 0], p[:, 1]).max()) for p in map(np.asarray, solid.translate((0, -y, -z)).rotate((0, -90, 0)).slice(x).to_polygons())]

        cap = max(b for _, b in radii(key, high[0] - 1.0))
        face = np.array(lid.bounding_box()).reshape(2, 3)[1, 0]
        deep = next((face - x for x in np.arange(face - 0.1, low[0], -0.05) if max(b for _, b in radii(key, x)) > cap + 0.3), face - low[0])
        hole = min(a for x in np.arange(face - deep + 0.1, face - 0.1, 0.2) for a, _ in radii(lid, x))
        side = 2 * math.pi * cap * deep
        out.append({"wide_mm": round(float(hole - cap), 2), "deep_mm": round(float(deep), 1), "mud_N": [round(float(side * t), 1) for t in MUD]})
    return out


def vent(parts):
    """The thickest grain that gets through the slots over the battery's valve to its rubber lip."""
    pack = [(name, s) for unit, name, s in parts if unit == "pack" and not s.is_empty()]
    cover, lip = (np.array(next(s for name, s in pack if name.startswith(start)).bounding_box()).reshape(2, 3) for start in ("Vent cover", "Umbrella valve"))
    x = cover[:, 0].mean()
    stands = manifold3d.CrossSection.batch_boolean([cut(s, x) for name, s in pack if not name.startswith("Wire cloth")], manifold3d.OpType.Add)
    room = box((-cover[1, 2] - 2, cover[0, 1] - 4), (-cover[0, 2] + 2, lip[1, 1] + 1))
    found = grain(stands ^ room, room, box((-cover[1, 2], cover[0, 1] - 3), (-cover[0, 2], cover[0, 1] - 2)), box((-lip[1, 2], cover[1, 1]), (-lip[0, 2], lip[1, 1])))
    return min(CLOTH, found) if any(name.startswith("Wire cloth") for name, _ in pack) else found


# ---------------------------------------------------------------- the windows and the wear
def dose(cloud, speed):
    """g of sand on a square centimetre in the test."""
    return cloud * speed * MINUTES * 60 / 1e4


def frosts(cloud, speed):
    """What share of the light glass loses to the test's sand, as the power of e."""
    weight, lost, at, power = GLASS
    return dose(cloud, speed) / weight * lost * (speed / at) ** power


def harsh(size, speed):
    """How hard a round grain hits, beside what starts a crack under a ball of its size: the blow grows with size squared and speed to the power 1.2, the crack's load with size (README.md)."""
    return size * speed ** 1.2


def windows(parts):
    """Each window that the wind reaches: what it is made of, how wide it is, and what the sand would do to it by what was measured on glass and on sapphire."""
    out = {}
    for unit, name, s in parts:
        start = next((w for w in WINDOWS if name.startswith(w)), None)
        if start and not s.is_empty() and name.split(",")[0] not in out:
            low, high = np.array(s.bounding_box()).reshape(2, 3)
            out[name.split(",")[0]] = {"of": WINDOWS[start], "wide_mm": round(float(high[0] - low[0]), 1), "looks": "back" if start == "Cover glass" else "ahead"}
    return out


def doses():
    """The three clouds of the test: sand on each square centimetre at the least wind and in gusts, and the light that glass still lets through straight, if its loss goes on as it began."""
    out = {}
    for name, cloud in CLOUDS.items():
        out[name] = {"g_cm2": [round(dose(cloud, v), 1) for v in WIND], "glass_passes_percent": [round(100 * math.exp(-frosts(cloud, v))) for v in WIND],
                     "a_minute_takes_percent": [round(100 * (1 - math.exp(-frosts(cloud, v) / MINUTES)), 1) for v in WIND]}
    weighs = lambda d: QUARTZ * 1e3 * math.pi / 6 * (d / 1e3) ** 3                                                                  # g
    sapphire = {"harsh": round(harsh(*SAPPHIRE[:2])), "ours_at_most": round(harsh(SAND[2], WIND[1])), "ours_usually": round(harsh(sum(SAND[:2]) / 2, sum(WIND) / 2)),
                "grains_cm2": [round(q / weighs(0.15)) for q in SAPPHIRE[2]]}
    return {"clouds": out, "sapphire": sapphire}


def wear():
    """What ten years of sliding take off the bores of a pod's rear pin, micrometres: the pin beds itself in, and the bed gets wider as it gets deeper."""
    force, way, long, radius, play = SLIDE
    round_ = radius * (radius + play) / play
    out = {}
    for what, factors in WEARS.items():
        out[what] = []
        for k in factors:
            deep = 1e-4
            for _ in range(200):
                deep = (deep + k * force * way / (long * min(2 * radius, 2 * math.sqrt(2 * round_ * deep)))) / 2
            out[what].append(round(1000 * deep, 1))
    return out


def bears(d):
    """What a grain of quartz bears between two faces before it breaks, N."""
    strong, at, power = BREAKS
    return strong * (d / at) ** -power * d ** 2


def presses(edge=KNOB[0]):
    """How hard the focus ring closes on a grain when one turns it with so many N at its edge."""
    across, pitch, rub = FOCUS_THREAD
    return edge * KNOB[1] / (across / 2 * math.tan(math.atan(pitch / math.pi / across) + math.atan(rub / math.cos(math.radians(30)))))


def tears(d, stretch):
    """What a grain at the wind's fastest brings to such a film, beside the work that tears the piece under it. Its pull grows on the way, so on the average it is two thirds of the last."""
    thick, strong, _ = FILM
    return QUARTZ * math.pi / 6 * (d / 1e3) ** 3 * WIND[1] ** 2 / 2 / (math.pi / 4 * d ** 2 * thick * 1e-9 * strong * 1e6 * 2 / 3 * stretch)


def grains():
    """Does one grain hold the eyepiece against a hand?"""
    sizes = (SAND[0], 0.3, *SAND[1:])
    return {"hand_presses_N": round(presses()), "bears_N": {d: round(bears(d)) for d in sizes}, "crushed_from_N_at_the_edge": {d: round(KNOB[0] * bears(d) / presses(), 1) for d in sizes}}


# ---------------------------------------------------------------- the picture
def fall(shapes, view, drops):
    """Grains that fall into a cut one after the other, each from above, and roll on until something holds them: [(where, thickness)]."""
    stands, lying = manifold3d.CrossSection.batch_boolean(list(shapes.values()), manifold3d.OpType.Add), []
    (low, _), (_, _) = np.array(view.bounds()).reshape(2, 2)
    edges = {}
    for d in {d for _, d in drops}:                                 # outlines of where a grain's middle can't go
        rings = [np.asarray(ring) for ring in stands.offset(d / 2, manifold3d.JoinType.Round, 2.0, 48).to_polygons()]
        edges[d] = np.concatenate(rings), np.concatenate([np.roll(ring, -1, 0) for ring in rings])

    def free(q, d):
        a, b = edges[d]
        over = (a[:, 1] > q[1]) != (b[:, 1] > q[1])
        crossed = a[over, 0] + (q[1] - a[over, 1]) * (b[over, 0] - a[over, 0]) / (b[over, 1] - a[over, 1]) > q[0]
        return crossed.sum() % 2 == 0 and all(np.hypot(*(q - at)) >= (d + e) / 2 for at, e in lying)

    for ahead, d in drops:
        q = np.array([low + 0.3, ahead])
        while free(q, d):
            step = next((s for s in ((0.03, 0), (0.021, 0.021), (0.021, -0.021), (0.008, 0.029), (0.008, -0.029)) if free(q + s, d)), None)
            if step is None or q[0] > -17.2:
                lying.append((q, d))
                break
            q = q + step
    return lying


def draw(both, stops):
    """The slit behind an eyepiece's focus ring, cut above the axis: wide open, and where one grain stops it, in the version before and today. The test's sand falls on it, in its true size."""
    INK, SOFTER, BODY, CELL, SOFT, REST, SANDY = "#191919", "#666666", "#c7ccd3", "#a9cbf3", "#5c5c5c", "#eeeeee", "#f47230"
    px, wide, high, top, out = 44, 400, 236, 62, []
    f0, r1, shut = 25.6, 22.0, stops[str(SAND[1])]
    text = lambda x, y, words, ink=INK, more="": out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}"{more}>{words}</text>')
    drops = [(29.245, 0.56), (30.3, 0.85), (28.6, 0.3), (29.2, 0.2), (31.6, 0.45), (28.9, 0.2), (31.0, 0.3), (28.4, 0.45), (32.3, 0.6), (29.4, 0.3), (30.0, 0.2), (28.8, 0.2), (31.2, 0.2), (32.9, 0.3), (29.1, 0.3)]
    for column, (title, parts, words) in enumerate(both):
        pod = [(name, s) for unit, name, s in parts if unit == "left pod" and not s.is_empty()]
        low, end = np.array(next(s for name, s in pod if name == "Lens cell").bounding_box()).reshape(2, 3)
        x, z = (low[0] + end[0]) / 2, (low[2] + end[2]) / 2
        left = 14 + column * (wide + 28)
        text(left, 24, title, more=' font-weight="bold"')
        for row, setting in enumerate((2, shut)):
            y0, moved = top + row * (high + 44), float(np.interp(setting, list(FOCUS), list(FOCUS.values())))
            at = lambda f, r: (left + (f - f0) * px, y0 + (r1 - r) * px)
            view = box((-r1, f0), (-r1 + high / px, f0 + wide / px))
            text(left, y0 - 10, ("set for a far-sighted eye, +2 dioptres", f"turned towards a near-sighted eye, {shut:.1f} dioptres".replace("-", "\u2212", 2).replace("near\u2212", "near-", 1))[row], SOFTER)
            shapes = {name: cut(s, x, z, 275).translate((0, moved)) if name.startswith(TURNS) else cut(s, x, z, 275) for name, s in pod}
            shapes["Eyecup"] = shapes["Eyecup"] - shapes["Pod body"] - shapes["Lens cell"]                                          # rubber gives way where it lies on metal
            for name in sorted(shapes, key=lambda n: (n == "Lens cell") + 2 * (n == "Pod body") + 3 * n.startswith(("Eyecup", "O-ring"))):
                polygons = [[at(q[1], -q[0]) for q in ring] for ring in (shapes[name] ^ view).to_polygons()]
                if polygons:
                    fill = BODY if name == "Pod body" else CELL if name == "Lens cell" else SOFT if name.startswith(("Eyecup", "O-ring")) else REST
                    path = "".join("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in ring) + "Z" for ring in polygons)
                    out.append(f'<path d="{path}" fill="{fill}" fill-rule="evenodd" stroke="#ffffff" stroke-width="0.8"/>')
            for q, d in fall(shapes, view, drops):
                a, b = at(q[1], -q[0])
                out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{d / 2 * px:.1f}" fill="{SANDY}" stroke="#ffffff" stroke-width="0.8"/>')
            text(*at(25.8, 19.2), "lens cell")
            text(*at(30.4, 18.7), "pod body")
            if column:
                text(*at(25.7, 20.4), "eyecup", "#ffffff")
            out.append(f'<rect x="{left}" y="{y0}" width="{wide}" height="{high}" fill="none" stroke="#dddddd"/>')
        for k, line in enumerate(words):
            text(left, top + 2 * high + 44 + 24 + 19 * k, line, SOFTER)
    (ROOT / "docs/assets/img/sand.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * wide + 56} {top + 2 * high + 44 + 74}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


# ---------------------------------------------------------------- the whole
def look(parts):
    return {"focus": focus(parts), "slide": slide(parts), "flaps": flaps(parts), "keys": keys(parts), "vent_mm": vent(parts), "windows": windows(parts)}


def main(*args):
    record = HERE / "sand.json"
    found = json.loads(record.read_text()) if record.exists() else {}
    when, path = (BEFORE, pathlib.Path(args[1])) if args[:1] == ("--before",) else (NOW, ROOT / "docs/viewer/goggle.glb")
    parts = helmet.read_glb(path, pack=True)[1]
    found[when] = json.loads(json.dumps(look(parts)))
    found["test"] = {**doses(), "wear_um": wear(), "grains": json.loads(json.dumps(grains())), "film_torn_by": {str(d): [round(tears(d, s), 2) for s in reversed(FILM[2])] for d in SAND[1:]}}
    q = found[when]
    print(when)
    print("  focus, thickest grain that gets to the thread at each setting, mm:", q["focus"]["grain_mm"], q["focus"].get("stopped_at", ""), q["focus"].get("lip", ""))
    for what in ("slide", "flaps"):
        print(f"  {what}, narrowest places: " + "; ".join(f"{a} beside {b} {gap} mm" for a, b, gap in q[what]))
    print("  keys:", q["keys"][0], "all three alike" if all(k == q["keys"][0] for k in q["keys"]) else q["keys"][1:])
    print("  battery's vent, thickest grain that gets to the valve:", q["vent_mm"], "mm")
    print("  windows:", "; ".join(f"{name}, {w['of']}, {w['wide_mm']} mm, looks {w['looks']}" for name, w in q["windows"].items()))
    for name, w in found["test"]["clouds"].items():
        print(f"  {name}: {w['g_cm2']} g/cm2, glass would still pass {w['glass_passes_percent']} %, one minute takes {w['a_minute_takes_percent']} %")
    print("  sapphire:", found["test"]["sapphire"])
    print("  ten years of sliding take, micrometres:", found["test"]["wear_um"])
    print("  a grain in the focus ring's way:", found["test"]["grains"])
    print("  a grain on the film, share of the work that tears it:", found["test"]["film_torn_by"])
    record.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    if when == BEFORE:
        draw(((BEFORE, parts, ("Behind the ring that one turns to focus is a slit. It opens and", f"closes. One grain of {SAND[1]} mm in it stops the eyepiece here.")),
              (NOW, helmet.read_glb(ROOT / "docs/viewer/goggle.glb")[1], ("The eyecup is the ring that one turns, and its lip lies on the", "pod body at every setting. No grain gets in."))), found[BEFORE]["focus"]["stopped_at"])


def test():
    ok = True

    def beside(what, got, want, off):
        nonlocal ok
        good = abs(got - want) <= off
        ok &= good
        print(f"  {'ok ' if good else 'NO '} {what}: {got:.3g}, by hand {want:.3g}")

    room, outside, inside = box((0, 0), (10, 10)), box((0, 9), (10, 10)), box((4, 0.5), (6, 1.5))
    add = manifold3d.OpType.Add
    walls = lambda *b: manifold3d.CrossSection.batch_boolean([box(*q) for q in b], add)
    beside("a straight slit of 0.40 mm", grain(walls(((0, 3), (4.8, 6)), ((5.2, 3), (10, 6))), room, outside, inside), 0.40, 0.01)
    beside("the same behind one of 1 mm that stands aside", grain(walls(((0, 3), (4.8, 6)), ((5.2, 3), (10, 6)), ((0, 7), (7, 8)), ((8, 7), (10, 8))), room, outside, inside), 0.40, 0.01)
    beside("a bend: from a slit of 0.8 mm into one of 0.3 that lies across it", grain(walls(((0, 3), (4, 6)), ((4.8, 3.3), (10, 6)), ((0, 2.5), (6, 3.0)), ((8, 2.5), (10, 3.3))), room, outside, inside), 0.30, 0.01)
    beside("no slit at all", grain(walls(((0, 3), (10, 6)),), room, outside, inside), 0.0, 0.0)
    beside("sand on a square centimetre: 0.18 g/m3 at 18 m/s for 5,400 s", dose(0.18, 18), 1.75, 0.01)
    beside("what glass loses to 0.073 g/cm2 at 20 m/s, %", 100 * frosts(0.073 * 1e4 / (20 * 5400), 20), 0.3, 0.001)
    beside("a grain of 2 mm bears 41.7 MPa on 4 mm2, N", bears(2.0), 166.8, 0.1)
    beside("3.3 N at 20 mm on a thread that rises 0.37 degrees and rubs with 13, N", presses(), 66 / 18.25 / math.tan(math.radians(0.3747 + 13.0)), 0.1)
    beside("a grain of 1 mm at 29 m/s, 0.583 mJ, on a film that takes 2.22 mJ under it", tears(1.0, 3.0), 0.583 / 2.224, 0.002)
    beside("a bed of 0.02 mm3 worn into the bore by a pin, micrometres deep", 1000 * (0.02 / (9 * 2 * math.sqrt(2 * 1.5 * 1.5125 / 0.0125))) ** (2 / 3), 1.5, 0.1)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    test() if sys.argv[1:] == ["--test"] else main(*sys.argv[1:])

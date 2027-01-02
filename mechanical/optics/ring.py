"""The focus ring's way for each dioptre, and what an eye sees that turns to look aside: with the cover glass before the lens and the screen's own glass in the way.

    python3 ring.py [--check] [other designs]

Backwards, like everything here, from a pupil of 5 mm. Blur counts as in tolerance.py, in pixels: red and green each about its own middle, because the FPGA lays them onto
each other, blue left out, because the eye sees little shape in it. Writes results/ring.json.
"""
import copy
import json
import os
import sys

import numpy as np

import designs
import trace as T

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = "pancake-20", "pancake-21"
FRONT, OWN, GAP = 1.31, 0.7, 0.05                               # mm: cover glass, gel and films before the lens; the screen's own glass, and the glue under it (taken to be so)
GREEN, RED = ((0.512, 0.22), (0.533, 0.30), (0.556, 0.22)), ((0.618, 0.26),)
K = np.arange(61) + 0.5                                         # 61 rays, evenly over the pupil
PX, PY = np.sqrt(K / 61) * 2.5 * np.cos(K * 2.399963), np.sqrt(K / 61) * 2.5 * np.sin(K * 2.399963)
TURNS = 10.0                                                    # mm: the eye turns about a point so far behind its pupil
SET = -1.0                                                      # dioptres: the middle of the ring's way
MM = 0.2333                                                     # of the ring for a dioptre


def goggle(name):
    """The lens as designed, with both glasses. pancake-21 holds the screen's own already, and counts those before the lens in its eye relief."""
    d = copy.deepcopy(designs.load(name))
    plate = lambda thick, material: dict(radius=None, conic=0.0, a4=0.0, a6=0.0, a8=0.0, a10=0.0, thickness=thick, material=material, semi=19.0)
    s = d["surfaces"]
    if not any("part" in q for q in s):
        s[-1]["thickness"] -= OWN + GAP
        s += [plate(OWN, "ohara:S-BSL7"), plate(GAP, None)]
        d["eye_relief"] += FRONT / T.index("PMMA", 0.533)[0] - FRONT
    return d


def rays(d, gaze, angle, dioptre, colours):
    """Where the rays of a point at so many degrees land, and their slopes there, for an eye that looks at gaze."""
    path, media, mirror = designs.arrays(d)
    c = TURNS * np.sin(np.radians(gaze))
    y = PY * np.cos(np.radians(gaze)) + c
    tx, ty = PX * dioptre / 1000, np.tan(np.radians(angle)) + (y - c) * dioptre / 1000
    n = 1 / np.sqrt(1 + tx ** 2 + ty ** 2)
    out = [T.trace(path, PX, y, tx * n, ty * n, n, np.array([np.full(61, T.index(m, w)[0]) for m in media]), mirror)[:3] for w, _ in colours]
    return [np.concatenate(q) for q in zip(*((x[0], y[0], (l / n)[0], (m / n)[0], np.full(61, s)) for (x, y, (l, m, n)), (_, s) in zip(out, colours)))]


def blurs(d, gaze, angle, dioptre, ways):
    """Blur in pixels for each way of the screen, mm."""
    total, light = 0, 0
    for colours in (GREEN, RED):
        x, y, u, v, w = rays(d, gaze, angle, dioptre, colours)
        xx, yy = x + np.outer(ways, u), y + np.outer(ways, v)
        light += w.sum()
        total = total + ((xx - (xx @ w / w.sum())[:, None]) ** 2 + (yy - (yy @ w / w.sum())[:, None]) ** 2) @ w
    return np.sqrt(total / light) / d["pixel"]


def main(names=NAMES):
    out = {"about": "ring.py: mm, degrees and pixels of 7.2 um; the ring's way counts from -1 dioptre, towards the screen for short-sighted eyes"}
    for name in names:
        d, r = goggle(name), {}
        steps = np.linspace(-1.0, 1.0, 801)
        at = {}
        for dioptre in (-4, -2, -1, 0, 1, 2):
            q = blurs(d, 0, 0, dioptre, steps) ** 2 + 0.5 * blurs(d, 5, 5, dioptre, steps) ** 2
            at[dioptre] = float(steps[np.argmin(q)])
        r["ring_mm"] = {str(k): round(v - at[-1], 2) for k, v in at.items()}
        r["lens_to_screen_at_-1"] = round(sum(q["thickness"] for q in d["surfaces"]) + at[-1], 2)
        here, r["looking_at"] = steps + at[-1], {}
        for a in (0, 5, 10, 15, 20):
            q = blurs(d, a, a, SET, here)
            k = int(np.argmin(np.where(np.abs(steps) < 0.5 * MM, q, 9e9)))       # the eye refocuses by half a dioptre at most
            r["looking_at"][str(a)] = {"ring as set": round(float(q[400]), 2), "the eye refocused": round(float(q[k]), 2), "dioptres": round(float(steps[k] / MM), 2)}
        r["beside, looking ahead"] = {str(a): round(float(blurs(d, 0, a, SET, [at[-1]])[0]), 2) for a in (5, 10, 15, 20, 25, 30, 36)}
        place = lambda a, w: rays(d, 0, a, SET, ((w, 1.0),))
        r["red_to_blue_px"] = {str(a): round(float(place(a, 0.618)[1].mean() - place(a, 0.460)[1].mean()) / d["pixel"], 1) for a in (10, 20, 30, 36)}
        slant = lambda a: np.degrees(np.arctan(np.abs(place(a, 0.533)[3])))
        r["slant_at_the_screen"] = {str(a): [round(float(slant(a).mean())), round(float(slant(a).max()))] for a in (0, 10, 20, 30, 36)}
        out[name] = r
    return out


if __name__ == "__main__":
    np.seterr(all="ignore")
    others = [q for q in sys.argv[1:] if q != "--check"]
    new, path = main(others or NAMES), os.path.join(HERE, "results/ring.json")
    if "--check" in sys.argv:
        old = json.load(open(path))
        print("results/ring.json", "is up to date" if old == json.loads(json.dumps(new)) else "is OLDER than the lenses: run ring.py again")
        sys.exit(old != json.loads(json.dumps(new)))
    if not others:
        json.dump(new, open(path, "w"), indent=1)
    for name in others or NAMES:
        print(name, *(f"{k}: {v}" for k, v in new[name].items()), sep="\n  ")

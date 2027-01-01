"""Turn an eyepiece to make it sharp, and its picture wanders: its lenses never sit quite in the middle of the thread that they turn in. How far?
And what does a small camera see of it that stands a little beside its middle, when a goggle is measured by photographs (docs/calibration.md)?

    python3 turn.py [--check]

Traces the eyepiece with each of its lenses a little aside, and then puts together 100,000 goggles from the sizes on the drawings. Writes results/turn.json.
Backwards, like everything here: the eye looks straight ahead, and the question is which place of the screen it sees.
"""
import json
import os
import sys

import numpy as np

import designs
import ring
import tolerance
import trace as T

HERE = os.path.dirname(os.path.abspath(__file__))
PITCH, DIOPTRE = 0.75, 0.23                                     # mm: the focus thread M37 x 0.75, and the way of the lenses for one dioptre
# What puts a lens aside, by the drawing of the lens cell, FN-103. The cell turns about its O-ring, because that is far stiffer sideways than its thread is close
TURNS = 0.025, 0.025, 0.02                                      # mm on the radius: the lenses' bores to the thread, the thread to the lands beside the O-ring, these to the floor of its groove
SIZES = {"pair": ((37.90, 37.93), (37.75, 37.80)), "field lens": ((32.70, 32.73), (32.55, 32.60))}                    # mm: the bore by its drawing, and the lens's rim in it, with 0.05 left to whoever makes it
MIDDLE = tolerance.LIMITS["fine"]["centre"]                     # mm that a lens's own middle is off from that of its rim
DESIGN = "pancake-21"
PARTS = {"pair": [0, 1, 2, 3], "field lens": [4, 5]}            # the faces of each piece in designs/pancake-21.json. The films on the first and the half mirror on the second are met more than once
CENTRED = 0.01                                                  # mm: how far off a pair still sits that was pushed to its place by photographs (calibration/centre.py)


def seen(shift, angle=0.0, lean=0.0, name=DESIGN):
    """The place on the screen, mm, that an eye with a pupil of 5 mm sees at so many degrees, while each face sits aside by shift, mm, and leans by so many degrees. Green."""
    d = designs.load(name)
    order = [q[0] for q in designs.steps(d)]
    p = np.array([(a, b) for a in np.linspace(-2.5, 2.5, 11) for b in np.linspace(-2.5, 2.5, 11) if a * a + b * b <= 6.26])
    s, media, mirror, _ = tolerance.build(d, {k: 0.0 for k in tolerance.LIMITS["fine"]}, 1, np.random.default_rng(1))
    s["shift"], s["tilt"] = (np.stack([0 * shift, q + 0 * shift], -1)[None][:, order] for q in (shift, np.radians(lean)))
    a = np.full(len(p), np.radians(angle))
    index = np.array([T.index(m, (0.533,)) for m in media])[:, np.zeros(len(p), int)]
    return float(T.trace(s, p[:, 0], p[:, 1], 0 * a, np.sin(a), np.cos(a), index, mirror)[1].mean())


def beside(dioptre, name=DESIGN):
    """For a camera or an eye 1 mm beside the middle, with the ring set for so many dioptres: degrees by which the whole picture shifts, and by which places at 0, 4, 8 ... 36 degrees from its
    middle shift besides, those that lie in that direction and those across from it."""
    d, steps = ring.goggle(name), np.linspace(-1.2, 1.2, 961)
    way = steps[np.argmin(ring.blurs(d, 0, 0, dioptre, steps) ** 2 + 0.5 * ring.blurs(d, 5, 5, dioptre, steps) ** 2)]       # as ring.py sets it
    path, media, mirror = designs.arrays(d)

    def lands(start, angles, across=False):
        a = np.radians(angles)
        sides = (0 * a, np.sin(a)) if across else (np.sin(a), 0 * a)
        x, _, (l, _, n) = T.trace(path, 0 * a + start, 0 * a, *sides, np.cos(a), np.array([np.full(len(a), T.index(m, (0.533,))[0]) for m in media]), mirror)[:3]
        return x[0] + way * (l / n)[0]

    fine, a = np.linspace(-1, 38, 3901), np.maximum(np.arange(0, 37, 4.0), 0.01)
    there, sign = lands(0, a), np.sign(lands(0, np.ones(1)))
    along = np.interp(sign * there, sign * lands(1, fine), fine) - a                                # which direction from there meets the same place of the screen
    across = -sign * (lands(1, a, True) - lands(0, a, True)) * a / np.abs(there)
    return {"all of it": round(float(along[0]), 3), "along": [round(float(q), 3) for q in along - along[0]], "across": [round(float(q), 3) for q in across - across[0]]}


def disc(rng, radius, n):
    """n places anywhere in a circle, as complex numbers."""
    return radius * np.sqrt(rng.random(n)) * np.exp(2j * np.pi * rng.random(n))


def main():
    faces = len(designs.load(DESIGN)["surfaces"])
    focal = (seen(np.zeros(faces), 1) - seen(np.zeros(faces), -1)) / 2 / np.tan(np.radians(1))
    moves = {k: seen(np.where(np.isin(np.arange(faces), v), 0.05, 0.0)) / 0.05 for k, v in PARTS.items()}
    degrees = np.degrees(1 / focal)                             # for each mm on the screen
    depth = np.cumsum([0.0] + [q["thickness"] for q in designs.load(DESIGN)["surfaces"]])[:-1]
    leans = {}
    for k, v in PARTS.items():                                  # 0.1 degree about the middle of its first face
        this = np.isin(np.arange(faces), v)
        leans[k] = seen(np.where(this, np.radians(0.1) * (depth - depth[v[0]]), 0.0), lean=np.where(this, 0.1, 0.0)) * degrees
    rng, n = np.random.default_rng(1), 200_000                  # eyepieces
    axis = sum(disc(rng, r, n) for r in TURNS)
    aside = {k: axis + disc(rng, (rng.uniform(*hole, n) - rng.uniform(*rim, n)) / 2, n) + disc(rng, MIDDLE, n) for k, (hole, rim) in SIZES.items()}
    most = {k: sum(TURNS) + (hole[1] - rim[0]) / 2 + MIDDLE for k, (hole, rim) in SIZES.items()}
    out = {"focal": round(focal, 2), "moves": {k: round(v, 2) for k, v in moves.items()}, "degrees for 0.01 mm of the pair": round(0.01 * moves["pair"] * degrees, 3),
           "degrees when leaning by 0.1": {k: round(v, 3) for k, v in leans.items()}, "turn": {},
           "a camera 1 mm beside the middle": {f"{k} dioptres": beside(k) for k in (-4, -1, 0)}}
    for name, pair, field in (("as drawn", aside["pair"], aside["field lens"]), ("pushed to its place", disc(rng, CENTRED, n), aside["field lens"] * 0)):
        off = degrees * (moves["pair"] * pair + moves["field lens"] * field)
        limit = degrees * sum(moves[k] * most[k] for k in SIZES) if name == "as drawn" else degrees * moves["pair"] * CENTRED
        rows = {"circle, degrees": [round(float(np.quantile(abs(off), q)), 3) for q in (0.5, 0.9)] + [round(limit, 3)]}
        for dioptres in (1, 2, 3):
            left, right = ((np.exp(2j * np.pi * dioptres * DIOPTRE / PITCH) - 1) * o for o in (off[::2], off[1::2]))
            rows[f"{dioptres} dioptres, up and down between the eyes"] = [round(float(np.quantile(abs((left - right).imag), q)), 3) for q in (0.5, 0.9)] + [round(4 * limit * abs(np.sin(np.pi * dioptres * DIOPTRE / PITCH)), 3)]
        out["turn"][name] = rows
    return out


if __name__ == "__main__":
    np.seterr(all="ignore")
    where, now = os.path.join(HERE, "results", "turn.json"), main()
    if "--check" in sys.argv:
        sys.exit(json.load(open(where)) != now)
    json.dump(now, open(where, "w"), indent=1)
    print(json.dumps(now, indent=1))

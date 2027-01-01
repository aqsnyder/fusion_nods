"""Store a design found by search.py as a readable prescription, and read it back.

designs/<name>.json lists the surfaces in the order they stand, from the eye to the display. Radii, thicknesses and
semi-diameters are in mm; a4 to a10 are the usual aspheric terms: sag = conic + a4 r^4 + a6 r^6 + a8 r^8 + a10 r^10.
A design with "fold": [r, h] is a pancake lens: light passes surface r, reflects at h, reflects at r and leaves through h.
"""
import csv
import json
import math
import os

import numpy as np

import trace as T

HERE = os.path.dirname(os.path.abspath(__file__))


def path(name):
    return os.path.join(HERE, "designs", name + ".json")


def load(name):
    return json.load(open(path(name)))


def save(case, v, name, note=""):
    import search
    p = search.Problem(search.CASES[case])
    _, d = p.residuals(v, full=True)
    s, c = {k: w[0] for k, w in d["s"].items()}, p.case
    if p.focus:                                                 # what is kept is the place of the screen for 0 dioptres
        s["t"][p.rest] += 5 * v[len(v) - len(p.ring) + [q[0] for q in p.ring].index(0)]
    surfaces = []
    for i in range(p.n):
        a = s["a"][i]
        surfaces.append(dict(
            radius=round(1 / s["c"][i], 4) if abs(s["c"][i]) > 1e-7 else None, conic=float(s["k"][i]),
            **{"a%d" % (4 + 2 * j): float("%.6g" % (a[j] / T.R0 ** (4 + 2 * j))) for j in range(4)},
            thickness=round(float(s["t"][i]), 4), material=None if p.media[i + 1] == "AIR" else p.media[i + 1],
            semi=c.get("ends", {}).get(i, round(min(float(d["semi"][0][i]) + 0.4, c["rmax"]), 2)), **({"part": "screen"} if i in c.get("screen", ()) else {})))
    out = dict(name=name, note=note, efl=c["efl"], eye_relief=c["relief"], pupil=c["pupil"],
               display=[2 * c["half"][0], 2 * c["half"][1]], picture_radius=round(float(p.h[p.ahead[-1]]), 3),
               edge_deg=round(float(np.degrees(p.angle[p.ahead[-1]])), 3), pixel=p.pixel, fold=c.get("fold"), made_for_dioptres=p.focus, surfaces=surfaces)
    os.makedirs(os.path.join(HERE, "designs"), exist_ok=True)
    json.dump(out, open(path(name), "w"), indent=1)
    return out


def steps(d):
    """The surfaces in the order a ray meets them: (surface number, signed distance to the next, material after, mirror)."""
    s = d["surfaces"]
    after = [q["material"] or "AIR" for q in s]
    if not d.get("fold"):
        return [(i, q["thickness"], after[i], False) for i, q in enumerate(s)]
    r, h = d["fold"]
    out = [(i, s[i]["thickness"], after[i], False) for i in range(h)]
    out.append((h, -s[h - 1]["thickness"], after[h - 1], True))
    out += [(i, -s[i - 1]["thickness"], after[i - 1], False) for i in range(h - 1, r, -1)]
    out.append((r, s[r]["thickness"], after[r], True))
    out += [(i, s[i]["thickness"], after[i], False) for i in range(r + 1, len(s))]
    return out


def arrays(d):
    """The design as the arrays trace.py wants, the material before and after every step, and which steps are mirrors."""
    st = steps(d)
    s = [d["surfaces"][i] for i, *_ in st]
    c = np.array([[0.0 if q["radius"] is None else 1 / q["radius"] for q in s]])
    k = np.array([[q["conic"] for q in s]])
    a = np.array([[[q["a%d" % (4 + 2 * j)] * T.R0 ** (4 + 2 * j) for j in range(4)] for q in s]])
    t = np.array([[x[1] for x in st]])
    media = ["AIR"] + [x[2] for x in st]
    return dict(c=c, k=k, a=a, t=t, t0=np.array([d["eye_relief"]])), media, tuple(i for i, x in enumerate(st) if x[3])


def shape(q, r):
    """Sag of one stored surface at radius r."""
    a = [q["a%d" % (4 + 2 * j)] * T.R0 ** (4 + 2 * j) for j in range(4)]
    return T.sag(np.asarray(r, float) ** 2, 0.0 if q["radius"] is None else 1 / q["radius"], q["conic"], a)[0]


def face(q, r):
    """Sag of a real lens face: the optical shape out to its clear radius, then a flat rim."""
    return shape(q, np.minimum(np.abs(r), q["semi"]))


def mass(d):
    """Mass of the lens elements in grams, as full discs with flat rims outside the clear radius of each face."""
    import optiland.database as db
    glass = {(r["catalog"].lower(), r["name"].upper()): r["density"]
             for r in csv.DictReader(open(os.path.join(os.path.dirname(db.__file__), "glass_properties.csv")))}
    total, parts = 0.0, []
    for q, nxt in zip(d["surfaces"], d["surfaces"][1:]):
        if not q["material"] or "part" in q:                    # the screen's own glass is no part of the lens
            continue
        rr = np.linspace(0, max(q["semi"], nxt["semi"]), 300)
        cm3 = np.trapezoid(2 * math.pi * rr * (q["thickness"] + face(nxt, rr) - face(q, rr)), rr) / 1000
        name = q["material"]
        rho = T.DENSITY[name] if name in T.DENSITY else float(glass[tuple(f(x) for f, x in
                                                                          zip((str.lower, str.upper), name.split(":")))])
        parts.append([name, round(float(cm3 * rho), 1)])
        total += cm3 * rho
    return round(float(total), 1), parts


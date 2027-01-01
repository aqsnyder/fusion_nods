"""What a lens maker needs for the folded eyepiece, FN-104: four sheets in mechanical/parts/FN-104.pdf, and its three lenses as STEP files beside it.

    python3 drawings.py [--check]

Each face comes from designs/pancake-21.json, so run it again after a change there; --check says whether that is due. Needs OCP besides requirements.txt
(pip install cadquery-ocp-novtk==7.9.3.1), and Chromium for the PDF (CHROMIUM=/path/to/it).
"""
import hashlib
import json
import math
import os
import pathlib
import shlex
import subprocess
import sys
import tempfile

import numpy as np

import designs
import trace as T

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "onshape"))
DESIGN, OUT = "pancake-21", HERE.parent / "parts"
DATE = "2027-01-01"
K = 5                                                           # the sections' scale
PAIR, FIELD = 37.80, 32.60                                      # mm: the rims, by the bores of the lens cell FN-103
D2 = 37.70                                                      # lens 2 a little smaller, so that the pair sits by the rim of lens 1, which carries the mirror
GLASS, GEL, FRONT, REAR = 0.70, 0.25, 0.36, 0.35                # mm: cover glass, gel, and the two stacks of films with their glue
LENSES = {1: (0, 1, PAIR), 2: (1, 2, D2), 3: (4, 5, FIELD)}     # the faces of each lens, and its rim
MIRROR, PLAIN, DROWNED, FILM = ("0.1 (0.05 wished)", "3 nm"), ("0.4", "7 nm"), ("shape within 5 \u00b5m", "20 nm"), ("0.1 (0.05 wished)", "20 nm")


def sag(q, r):
    return float(designs.shape(q, abs(r)))


def rim(q, r):
    """A real face: the optical shape as far as it goes, then flat."""
    return sag(q, min(abs(r), q["semi"]))


class Drawing:
    """A section on a sheet: z to the right, towards the screen, and the radius up."""

    def __init__(self, sheet, x, y, z0, scale=K):
        self.s, self.x0, self.y0, self.z0, self.k = sheet, x, y, z0, scale

    def at(self, z, r):
        return self.x0 + (z - self.z0) * self.k, self.y0 - r * self.k

    def solid(self, za, a, zb, b, rim_, kind="hatch", pitch=2.4, flat=False):
        """What stands between two faces, out to its rim. a, b: faces of the design, or None for a flat one."""
        r = np.linspace(-rim_, rim_, 161)
        left, right = [self.at(za + (rim(a, v) if a else 0), v) for v in r], [self.at(zb + (rim(b, v) if b else 0), v) for v in r[::-1]]
        path = "M" + "L".join(f"{x:.3f} {y:.3f}" for x, y in left + right) + "Z"
        if kind == "hatch":
            name = f"c{id(self.s) % 99991}n{len(self.s.body)}"
            (x1, y1), (x2, y2) = self.at(za - 5, rim_), self.at(zb + 5, -rim_)
            lines = "".join(f"M{x1 + v:.2f} {y2:.2f}L{x1 + v + (y2 - y1):.2f} {y1:.2f}" for v in np.arange(-(y2 - y1), x2 - x1, pitch))
            self.s.add(f'<clipPath id="{name}"><path d="{path}"/></clipPath><path class="hatch" clip-path="url(#{name})" d="{lines}"/>')
        elif kind:
            self.s.add(f'<path d="{path}" style="fill:{kind}"/>')
        self.s.add(f'<path class="vis" d="{path}"/>')

    def along(self, za, zb, r, off, text):
        """A length along the axis, its line so far under (or above) the point."""
        from drawing import View
        (x1, y1), (x2, _) = self.at(za, r), self.at(zb, r)
        y, s = y1 + off, 1 if off > 0 else -1
        self.s.top(f'<path class="lead" d="M{x1:.2f} {y1 + 0.8 * s:.2f}V{y + 1.2 * s:.2f}M{x2:.2f} {y1 + 0.8 * s:.2f}V{y + 1.2 * s:.2f}M{x1:.2f} {y:.2f}H{x2:.2f}"/>' + View.arrows((x1, y), (x2, y)))
        wide = abs(x2 - x1) > len(text) * 1.45
        self.s.text((x1 + x2) / 2 if wide else max(x1, x2) + 3.5, y - 0.9 if wide else y + 0.9, text, 2.6, "middle" if wide else "start", over=True, halo=True)

    def across(self, z, r, off, text):
        """A diameter, its line so far left (or right) of the point."""
        from drawing import View
        (x1, y1), (_, y2) = self.at(z, r), self.at(z, -r)
        x, s = x1 + off, 1 if off > 0 else -1
        self.s.top(f'<path class="lead" d="M{x1 + 0.8 * s:.2f} {y1:.2f}H{x + 1.2 * s:.2f}M{x1 + 0.8 * s:.2f} {y2:.2f}H{x + 1.2 * s:.2f}M{x:.2f} {y1:.2f}V{y2:.2f}"/>' + View.arrows((x, y1), (x, y2)))
        self.s.text(x - 0.9, (y1 + y2) / 2, text, 2.6, "middle", over=True, halo=True, turn=-90)

    def mark(self, number, z, r, to, size=2.9):
        """A number in a circle, with a line to the point."""
        (x, y), (u, v) = self.at(z, r), to
        n = math.dist((x, y), (u, v))
        self.s.top(f'<path class="lead" d="M{x:.2f} {y:.2f}L{u + (x - u) * size / n:.2f} {v + (y - v) * size / n:.2f}"/><circle cx="{x:.2f}" cy="{y:.2f}" r=".45"/><circle class="ball" cx="{u}" cy="{v}" r="{size}"/>')
        self.s.text(u, v + 1, number, 2.8, "middle", bold=True, over=True)

    def axis(self, za, zb):
        (x1, y), (x2, _) = self.at(za, 0), self.at(zb, 0)
        self.s.top(f'<path d="M{x1:.2f} {y:.2f}H{x2:.2f}" style="stroke:#000;stroke-width:.14;stroke-dasharray:6 1.2 1.2 1.2"/>')


def paths(d, degrees, heights):
    """The right way of some rays through the eyepiece: corners as (z, r), z from the lens's flat face."""
    system, media, mirror = designs.arrays(d)
    t = math.tan(math.radians(degrees))
    n = 1 / math.sqrt(1 + t * t)
    y = np.array(heights, float)
    index = np.array([np.full(len(y), T.index(m, 0.533)[0]) for m in media])
    _, last, _, _, places = T.trace(system, 0 * y, y, 0 * y, 0 * y + t * n, 0 * y + n, index, mirror, keep="places")
    vertex = np.cumsum([0.0] + [q["thickness"] for q in d["surfaces"]])
    met = [(j, p[1][0]) for (j, *_), p in zip(designs.steps(d), places)]
    return [[(-d["eye_relief"], y[k]), *((vertex[j] + sag(d["surfaces"][j], r[k]), float(r[k])) for j, r in met), (vertex[-1], float(last[0][k]))] for k in range(len(y))]


def sheet(name, number, page, of, **more):
    from drawing import Sheet
    s = Sheet("A3")
    s.title_block(dict({"number": number, "name": name, "rev": "A", "date": DATE, "sheet": f"{page} of {of}", "scale": f"{K} : 1", "tolerance": "0.1 mm, 0.5\u00b0", "edges": "0.1 to 0.2 x 45\u00b0",
                        "model": f"optics/designs/{DESIGN}.json", "threads": "none", "mass": ""}, **more))
    return s


def number(v, digits=6):
    return f"{v:.{digits - 1}e}".replace("e-0", "e-").replace("e+0", "e+") if v else "0"


def formula(s, x, y):
    s.text(x, y, "z(r) = (r\u00b2/R) / (1 + \u221a(1 - (1 + k) r\u00b2/R\u00b2)) + A4 r\u2074 + A6 r\u2076 + A8 r\u2078 + A10 r\u00b9\u2070", 3, bold=True)
    s.text(x, y + 4.6, "z along the axis, from the eye towards the screen, counted from the middle of each face; r from the axis; millimetres.", 2.6)
    s.text(x, y + 8.4, "The equation is the shape. The STEP files follow it within 0.02 \u00b5m.", 2.6)


def faces(s, x, y, rows):
    """One column for each face. rows: (title, face, clear diameter, (slope, roughness), what comes on it)"""
    lines = [("Radius R", lambda q: f"{q['radius']:.4f}" if q["radius"] else "flat"), ("Conic k", lambda q: f"{q['conic']:g}" if q["radius"] else "")]
    lines += [(f"A{n}", lambda q, n=n: number(q[f"a{n}"]) if q["radius"] else "") for n in (4, 6, 8, 10)]
    table = [["Face"] + [r[0] for r in rows]] + [[name] + [f(r[1]) for r in rows] for name, f in lines]
    table += [["Optical shape out to"] + [f"\u2300 {r[2]:.1f}" for r in rows], ["Slope error, mrad rms in any \u2300 5"] + [r[3][0] for r in rows], ["Roughness, rms at most"] + [r[3][1] for r in rows],
              ["Scratch and dig"] + [r[5] for r in rows], ["What comes on it"] + [r[4] for r in rows]]
    return s.table(x, y, [46] + [66] * len(rows), table, "Faces")


def sags(s, x, y, rows, step=2.0):
    """Sag and slope at some radii, to check what was typed into the machine."""
    most = max(r[1]["semi"] for r in rows)
    radii = [*np.arange(0, most - 0.5, step), *sorted({r[1]["semi"] for r in rows})]
    head = ["r"] + [f"{t}" for r in rows for t in (f"z, {r[0]}", "slope")]
    table = [head]
    for r in radii:
        row = [f"{r:.2f}"]
        for _, q, *_ in rows:
            ok = r <= q["semi"] + 1e-9
            row += [f"{sag(q, r):.5f}" if ok else "", f"{math.degrees(math.atan((sag(q, r + 1e-4) - sag(q, abs(r - 1e-4))) / (2e-4 if r else 1e9))):.2f}\u00b0" if ok else ""]
        table.append(row)
    return s.table(x, y, [14] + [34, 18] * len(rows), table, "To check what was typed in", row=4.1, size=2.5)


MATERIAL = "COP, ZEONEX E48R (nd 1.531, V 56) or the like"
COMMON = ["Cut from annealed stock: between crossed polarisers no piece may turn light by more than 10 nm (5 wished), edge to edge within the clear diameter.",
          "Another COP is welcome, if its index is known: the shapes are then made to suit it.", "Rims turned and blackened. No mould marks, no gate. Packed so that nothing touches a face."]


def notes(s, x, y, rows, wide=118, size=2.6):
    import machining
    s.text(x, y, "Notes", 3, bold=True)
    y += 4.4
    for k, text in enumerate(rows, 1):
        for i, line in enumerate(machining.fold(text, wide)):
            s.text(x + (0 if i == 0 else 4), y, (f"{k}. " if i == 0 else "") + line, size)
            y += 3.7
    return y


def weight(d, n):
    a, b, r = LENSES[n]
    q, w = d["surfaces"][a], d["surfaces"][b]
    thick = sum(v["thickness"] for v in d["surfaces"][a:b])
    rr = np.linspace(0, r / 2, 400)
    return float(np.trapezoid(2 * math.pi * rr * (thick + np.array([rim(w, v) - rim(q, v) for v in rr])), rr)) / 1000 * T.DENSITY["COP"]


def whole(d, planned):
    import machining
    f = d["surfaces"]
    s = sheet("Folded eyepiece lens, complete", "FN-104", 1, 4, material="see the layers", finish="see the layers", mass=f"{sum(weight(d, n) for n in LENSES) + 2.9:.0f} g")
    z = np.cumsum([0.0] + [q["thickness"] for q in f])
    z[6:] += 1.0 * (18.75 - z[8])                               # the screen where the focus ring stands in the middle of its way, at -1 dioptre
    w = Drawing(s, 62, 128, -FRONT - GEL - GLASS)
    front = -FRONT
    for v in paths(d, 0, (-2.4, 0, 2.4)) + paths(d, 30, (-2.4, 0, 2.4)):
        a, b = v[0], v[1]                                       # the first stretch only from a little before the glass
        k = (front - GEL - GLASS - 5 - a[0]) / (b[0] - a[0])
        v[0] = (a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1]))
        v[-1] = (z[8], v[-2][1] + (v[-1][1] - v[-2][1]) * (z[8] - v[-2][0]) / (v[-1][0] - v[-2][0]))
        s.top('<path d="M' + "L".join("%.2f %.2f" % w.at(*p) for p in v) + '" style="stroke:#c0392b;stroke-width:.16"/>')
    w.solid(front - GEL - GLASS, None, front - GEL, None, 18.75, "#dbe7f3")
    w.solid(front - GEL, None, front, None, 18.4, "#f4f6f8")
    w.solid(front, None, 0, None, 18.4, "#f2b27c")
    w.solid(z[0], f[0], z[1], f[1], PAIR / 2)
    w.solid(z[1], f[1], z[2], f[2], D2 / 2, pitch=3.4)
    w.solid(z[2], None, z[3], None, 17.45, "#f2b27c")
    w.solid(z[4], f[4], z[5], f[5], FIELD / 2)
    w.solid(z[6], None, z[7], None, 13.1, "#eceff2")
    mirror = [w.at(z[1] + sag(f[1], v), v) for v in np.linspace(-18.9, 18.9, 121)]
    s.top('<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in mirror) + '" style="stroke:#257de0;stroke-width:.7"/>')
    w.axis(front - GEL - GLASS - 9, z[8] + 1.6)
    left, right = w.at(front - GEL - GLASS, 0)[0], w.at(z[8], 0)[0]
    for k, (at, r) in enumerate([(front - GEL - GLASS / 2, 18.0), (front - GEL / 2, 17.6), (front / 2, 17.2), (1.6, 17.6), (z[1] + sag(f[1], 16.4), 16.4), (z[2] - 1.4, 17.6),
                                 ((z[2] + z[3]) / 2, 16.6), ((z[4] + z[5]) / 2 + 0.5, 15.2), ((z[6] + z[7]) / 2, 12.3)]):
        w.mark("12345678S"[k], at, r, (left - 12 + 14 * k, 24))
    s.text(left - 27, 128 + 62, "the eye is 18.99 mm", 2.6)
    s.text(left - 27, 128 + 65.6, "before the glass", 2.6)
    w.along(front - GEL - GLASS, z[2], -18.9, 8, "%.2f \u00b10.10" % (z[2] + FRONT + GEL + GLASS))
    w.along(z[2], z[4], -17.45, 23, f"{z[4] - z[2]:.2f}: made by the lens cell")
    w.along(z[4], z[5], -FIELD / 2, 17, "%.3f \u00b10.030" % (z[5] - z[4]))
    w.across(front - GEL - GLASS, 18.75, -31, "\u2300 37.5 0 / -0.1")
    s.text(16, 15, "Section through the axis. Red: the way of the light, straight ahead and 30\u00b0 aside. Blue: the half mirror", 2.6)
    top, x = 24, 176
    wrap = lambda text: "\n".join(line for part in text.split("\n") for line in machining.fold(part, 96))
    layers = [
        ["No.", "From the eye", "What it is", "Thickness", "Diameter"],
        ["1", "Cover glass", "Chemically strengthened glass. Outside an anti-reflection coat: at most 0.5 % at 450 to 650 nm, 0 to 36\u00b0", f"{GLASS:.2f} \u00b10.05", "37.5 0 / -0.1"],
        ["2", "Optical gel", "Soft silicone gel, index 1.40 to 1.50: it lets the plastic grow in the heat, three times as far as the glass", f"{GEL:.2f} \u00b10.05", "36.8"],
        ["3", "Front films, in this order\nfrom the eye", "Linear polariser, 42 % or more of plain light, 1000 : 1 or better (XP42HE type)\nReflecting polariser (3M IQP-E or DBEF type)\nQuarter-wave film, 140 \u00b15 nm at 560 nm", f"{FRONT:.2f} \u00b10.05\nwith their glue", "36.8 \u00b10.2"],
        ["4", "Lens 1", "Sheet 2", f"{z[1]:.3f} \u00b10.030", f"{PAIR:.2f} 0 / -0.05"],
        ["5", "Half mirror, and cement", "On lens 1's curved face. Half back, half through, \u00b15 %, 450 to 650 nm, met at 0 to 9\u00b0 in reflection and 0 to 26\u00b0 in passing, both inside the plastic. Takes up less than 2 %. s and p no more than 5\u00b0 apart. Cement of index 1.50 to 1.56, cured cold", "cement 0.02\nat most", "37.4"],
        ["6", "Lens 2", "Sheet 3", f"{z[2] - z[1]:.3f} \u00b10.030", f"{D2:.2f} 0 / -0.05"],
        ["7", "Rear films, in this order\nfrom the eye", "Quarter-wave film, of the same roll as in no. 3\nLinear polariser, as in no. 3\nQuarter-wave film, as above; its outer face with an anti-reflection coat, if it can be had", f"{REAR:.2f} \u00b10.05\nwith their glue", "34.9 \u00b10.1"],
        ["8", "Lens 3, the field lens", "Sheet 4. Comes loose: it gets a seat of its own in the lens cell", f"{z[5] - z[4]:.3f} \u00b10.030", f"{FIELD:.2f} 0 / -0.05"],
        ["S", "Not yours: the screen", "1.03 inch, 2560 x 2560 pixels of 7.2 \u00b5m. Its cover glass is taken to be 0.7 mm thick, the lit layer 0.05 mm behind it", "", ""]]
    y = s.table(x, top, [8, 41, 127, 28, 28], [[*r[:2], wrap(r[2]), *r[3:]] for r in layers], "The layers")
    y = s.table(x, y + 9, [64, 20, 64, 20], [
        ["Axes, seen from the eye, counter-clockwise", "", "", ""],
        ["No. 3: linear polariser lets through", "0\u00b0", "No. 7: quarter-wave film, slow axis", "135\u00b0"],
        ["No. 3: reflecting polariser lets through", "0\u00b0", "No. 7: linear polariser lets through", "90\u00b0"],
        ["No. 3: quarter-wave film, slow axis", "45\u00b0", "No. 7: last quarter-wave film, slow axis", "45\u00b0"]], "How the films stand to each other: each within 0.5\u00b0")
    s.table(x, y + 9, [64, 26, 68, 26], [
        ["Plain light from the screen, on the axis", "", "", ""],
        ["Reaches the eye the right way", "at least 8 %", "White against black, checkerboard of 4.6 x 3 mm fields", "at least 30 : 1"],
        ["Goes straight through, as part of that", "at most 0.5 %", "Blur at 0, 10 and 20\u00b0 aside, 5 mm pupil, in pixels", planned]], "What the whole should do: wishes, to be measured on the first one")
    y = notes(s, 16, 246, ["Nos. 1 to 7 come as one bonded piece, no. 8 beside it. Both film stacks sit on one solid piece of plastic, so their axes are set once, at the maker's.",
                           "All plastic between the two stacks has to be COP: polycarbonate under stress spoils the polarisation.",
                           "It has to work from -40 to +49 \u00b0C and to lie from -40 to +71 \u00b0C, and hang in the sun. Nothing may fog, lift or crack.",
                           "Lens 1 and lens 2 centred to each other within 0.03 mm, the flat faces of the pair parallel within 0.05\u00b0."], 128)
    return s


def one(d, n, planned=None):
    f = d["surfaces"]
    a, b, r = LENSES[n]
    thick = sum(v["thickness"] for v in f[a:b])
    name = {1: "Lens 1, with the half mirror", 2: "Lens 2, behind the half mirror", 3: "Lens 3, the field lens"}[n]
    s = sheet(name, f"FN-104-{n}", n + 1, 4, material=MATERIAL, finish="diamond turned; coats as listed", mass=f"{weight(d, n):.1f} g", tolerance="0.05 mm, 0.1\u00b0")
    w = Drawing(s, 84 if n < 3 else 72, 118, 0)
    w.solid(0, f[a], thick, f[b], r / 2)
    w.axis(-6, thick + 6.4)
    ends = (rim(f[a], r / 2), thick + rim(f[b], r / 2))
    w.along(0, thick, 0, r / 2 * K + 22, f"{thick:.3f} \u00b10.030")
    w.along(*ends, -r / 2, 10, f"({ends[1] - ends[0]:.3f})")
    w.across(ends[1], r / 2, 26 if n < 3 else 30, f"\u2300 {r:.2f} 0 / -0.05")
    s.text(w.at(min(0, ends[0]), 0)[0] - 34, 118 + 0.9, "to the eye", 2.6, "end")
    s.text(w.at(max(thick, ends[1]), 0)[0] + 36, 118 + 0.9, "to the screen", 2.6)
    w.mark("A", rim(f[a], r * 0.33), r * 0.33, (w.at(min(0, ends[0]), 0)[0] - 16, 118 - r * 0.33 * K - 8))
    w.mark("B", thick + rim(f[b], r * 0.3), r * 0.3, (w.at(max(thick, ends[1]), 0)[0] + 13, 118 - r * 0.3 * K - 12))
    if n == 3:                                                  # where the shapes end and the flat rims begin
        w.across(ends[0], f[a]["semi"], -26, f"\u2300 {2 * f[a]['semi']:.1f}: the shape ends")
        w.across(ends[1], f[b]["semi"], 14, f"\u2300 {2 * f[b]['semi']:.1f}: the shape ends")
    s.text(16, 15, "Section through the axis, 5 : 1", 2.6)
    x = 196
    coats = "Anti-reflection coat: at most 0.5 % on average\nat 450 to 650 nm, 0 to 40\u00b0 in air"
    kinds = {1: [("A, towards the eye", f[0], 36.8, FILM, "The front films (sheet 1, no. 3)", "60-40"), ("B, towards the screen", f[1], 37.4, MIRROR, "The half mirror (sheet 1, no. 5)", "40-20")],
             2: [("A, towards the eye", f[1], 37.4, DROWNED, "Cement", "80-50"), ("B, towards the screen", f[2], 36.8, FILM, "The rear films (sheet 1, no. 7)", "60-40")],
             3: [("A, towards the eye", f[4], 2 * f[4]["semi"], PLAIN, coats, "60-40"), ("B, towards the screen", f[5], 2 * f[5]["semi"], PLAIN, coats, "40-10")]}[n]
    formula(s, x, 24)
    y = faces(s, x, 44, kinds)
    y = sags(s, x, y + 10, [k for k in kinds if k[1]["radius"]])
    own = {1: ["Face B carries the mirror, which throws the light back from inside the plastic: an error of its slope counts three times. So it is the one face that has to be smooth and true.",
               "At 3 nm face B scatters 1 % of the light, at 7 nm 6 %, and the picture turns hazy. If turning alone stops short of 3 nm, polish it, or level the marks with a clear coat before the mirror goes on (index 1.50 to 1.56, 10 \u00b5m at most, cured cold). Please say what you would do.",
               "Face A is as good as the film that lies on it: the slope counts after laminating."],
           2: ["Face A has the same shape as face B of lens 1 and disappears in the cement, whose index is nearly that of the plastic: only the film on face B sees what is left.",
               "Lens 2 is 0.1 mm smaller than lens 1, so that the pair sits in its bore by the rim of lens 1."],
           3: ["Face B stands 1.1 mm before the screen, 0.36 mm at the nearest. A speck of 0.1 mm takes 3 % of the light of the points behind it: hence 40-10.",
               "The flat rims outside the two shapes are seats: run-out to the axis 0.02 mm. The lens may be 0.05 mm off centre and lean by 0.1\u00b0."]}[n]
    notes(s, 16, 246, own + COMMON + ["Radius within 0.1 %; wedge between the faces at most 0.05\u00b0; faces centred to the rim within 0.03 mm."], 128)
    return s


def solid(d, n):
    """The lens as a solid, its faces as splines through 400 points of the equation."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
    from OCP.GeomAPI import GeomAPI_Interpolate
    from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Vec
    from OCP.TColgp import TColgp_HArray1OfPnt
    f = d["surfaces"]
    a, b, r = LENSES[n]
    r /= 2
    thick = sum(v["thickness"] for v in f[a:b])
    wire, last = BRepBuilderAPI_MakeWire(), []
    point = lambda z, v: gp_Pnt(z, v, 0)

    def face(q, z0):
        """Edges from the axis out to the rim."""
        end = min(q["semi"], r)
        if not q["radius"]:
            return [BRepBuilderAPI_MakeEdge(point(z0, 0), point(z0, r)).Edge()], z0, 0.0
        m = 400
        v = np.linspace(0, end, m)
        pts = TColgp_HArray1OfPnt(1, m)
        for i, u in enumerate(v):
            pts.SetValue(i + 1, point(z0 + sag(q, u), float(u)))
        line = GeomAPI_Interpolate(pts, False, 1e-9)
        slope = (sag(q, end) - sag(q, end - 1e-5)) / 1e-5
        line.Load(gp_Vec(0, 1, 0), gp_Vec(slope, 1, 0), True)
        line.Perform()
        curve = line.Curve()
        off = 0.0                                               # between the points: how far from the equation
        for u in np.linspace(curve.FirstParameter(), curve.LastParameter(), 5001):
            p = curve.Value(float(u))
            off = max(off, abs(p.X() - z0 - sag(q, p.Y())))
        edges = [BRepBuilderAPI_MakeEdge(curve).Edge()]
        if r > end + 1e-6:
            edges.append(BRepBuilderAPI_MakeEdge(point(z0 + sag(q, end), end), point(z0 + sag(q, end), r)).Edge())
        return edges, z0 + sag(q, end), off

    left, za, e1 = face(f[a], 0.0)
    right, zb, e2 = face(f[b], thick)
    for e in left + [BRepBuilderAPI_MakeEdge(point(za, r), point(zb, r)).Edge()] + right[::-1] + [BRepBuilderAPI_MakeEdge(point(thick, 0), point(0, 0)).Edge()]:
        wire.Add(e)
    shape = BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(wire.Wire()).Face(), gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(1, 0, 0))).Shape()
    return shape, max(e1, e2)


def step(shape, path, name):
    from OCP.APIHeaderSection import APIHeaderSection_MakeHeader
    from OCP.Interface import Interface_Static
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
    from OCP.TCollection import TCollection_HAsciiString
    Interface_Static.SetCVal_s("write.step.product.name", name)
    w = STEPControl_Writer()
    w.Transfer(shape, STEPControl_AsIs)
    head = APIHeaderSection_MakeHeader(w.Model())
    head.SetName(TCollection_HAsciiString(name))
    head.SetTimeStamp(TCollection_HAsciiString(DATE + "T00:00:00"))         # so that the same lens gives the same file
    w.Write(str(path))


def stamp():
    return hashlib.sha256((HERE / f"designs/{DESIGN}.json").read_bytes() + pathlib.Path(__file__).read_bytes()).hexdigest()[:16]


def main():
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    d = designs.load(DESIGN)
    sharp = json.loads((HERE / f"results/tolerance-{DESIGN}.json").read_text())["results"]["standard"]
    made = {"of": stamp(), "lenses": {}}
    for n in LENSES:
        shape, off = solid(d, n)
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape, g)
        made["lenses"][str(n)] = {"grams": round(g.Mass() / 1000 * T.DENSITY["COP"], 2), "off_the_equation_um": round(off * 1000, 4)}
        if off > 2e-5:
            sys.exit(f"lens {n}: its STEP file is {off * 1000:.3f} um off the equation")
        step(shape, OUT / f"FN-104-{n}.step", f"FN-104-{n}")
    sheets = [whole(d, ", ".join(f"{sharp[k]['nine_in_ten']:.1f}" for k in ("centre", "ten", "twenty")))] + [one(d, n) for n in LENSES]
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "sheet.html"
        page.write_text("<!doctype html><meta charset=utf-8><title>FN-104 Folded eyepiece lens</title><style>@page{size:420mm 297mm;margin:0}body{margin:0}svg{display:block;break-after:page}svg:last-child{break-after:auto}</style>"
                        + "".join(s.svg() for s in sheets), encoding="utf-8")
        subprocess.run([*shlex.split(os.environ.get("CHROMIUM", "chromium")), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={OUT / 'FN-104.pdf'}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    (HERE / "results/drawings.json").write_text(json.dumps(made, indent=1) + "\n")
    print(json.dumps(made))


if __name__ == "__main__":
    np.seterr(all="ignore")
    if "--check" in sys.argv:
        same = json.loads((HERE / "results/drawings.json").read_text())["of"] == stamp()
        print("mechanical/parts/FN-104.pdf", "is up to date" if same else "is OLDER than the lens or drawings.py: run drawings.py again")
        sys.exit(not same)
    main()

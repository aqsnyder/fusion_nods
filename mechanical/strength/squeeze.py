#!/usr/bin/env python3
"""How hard is every seal of the goggle squeezed, also when ring, groove and wall all come out at the worst that their drawings allow?

    python3 mechanical/strength/squeeze.py            # squeeze.json beside this file, and docs/assets/img/squeeze.svg; a second
    python3 mechanical/strength/squeeze.py --walls    # first how far the thin walls give way to a ring's push, by finite elements; two minutes

The sizes are written as they stand on the shop drawings in mechanical/parts, and looked up there each time, so that nothing here can drift from them. Every seal is
taken three times: at its tightest, as usual, and at its widest, with the cover pushed to one side as far as it goes. Then the widest once more, in the cold and
after years; and many goggles are made up by chance. What it leaves out stands in README.md.

Needs numpy and pdftotext (poppler-utils), and for --walls what strength.py needs.
"""
import functools
import json
import math
import pathlib
import re
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mechanical/onshape"))
from layout import BEFORE, NOW  # noqa: E402

SECTION = 0.08              # mm: how much thicker or thinner an O-ring of 0.8 to 2.25 mm may be, ISO 3601 part 1
MIDDLES = 0.02              # mm: how far apart the middles of a groove's floor and of the metal beside it may lie, both cut in one setup
SOFT = 5.5                  # MPa, Young's modulus of a rubber of 70 Shore A: *Gent's formula*
COLD = 2.0e-4 * 3 / 2 * 66  # the part by which a ring gets thinner from 20 to -46 C: fluorosilicone shrinks by 2.0e-4 a degree, and held lengthwise by its metal it can only do so across
YEARS = 0.3                 # guess: the part of its squeeze that a ring no longer springs back from after some years
ASKED = 10, 35              # %: what the makers of rings ask for between two walls that don't move
MEASURED = 0.95             # mm: a ring that is thinner is put aside when the goggle is put together
GOGGLES = 200_000           # made up by chance, every size evenly spread between its limits

# A ring round a cover's rim or a round nose: its number, how many a goggle has, its inside diameter and thickness; the wall that it seals on, the floor of its groove
# and the metal beside that, each with the drawing it stands on; the groove's width
PLUGS = {
    "Pod cover": ("FN-344", 2, 41, 1.0, "FN-101: 34.50 x 36.35, R3.30, +0.04 / 0", "FN-102: 33.10 x 34.95, R2.60, 0 / -0.04", "FN-102: 34.44 x 36.29, R3.27, 0 / -0.03", "1.40 +0.1 / 0"),
    "Rear cover": ("FN-348", 1, 66, 1.0, "FN-111: 86.60 x 25.20, R3.20, +0.04 / 0", "FN-112: 85.20 x 23.80, R2.50, 0 / -0.04", "FN-112: 86.54 x 25.14, R3.17, 0 / -0.03", "1.40 +0.1 / 0"),
    "Bottom cover": ("FN-349", 1, 72, 1.0, "FN-111: 93.60 x 28.90, R6.35, +0.04 / 0", "FN-113: 92.20 x 27.50, R5.65, 0 / -0.04", "FN-113: 93.54 x 28.84, R6.32, 0 / -0.03", "1.40 +0.1 / 0"),
    "Button lid": ("FN-350", 1, 29, 1.0, "FN-111: 27.20 x 25.50, R3.60, +0.04 / 0", "FN-118: 25.80 x 24.10, R2.90, 0 / -0.04", "FN-118: 27.14 x 25.44, R3.57, 0 / -0.03", "1.40 +0.1 / 0"),
    "Battery lid": ("FN-360", 1, 108, 1.0, "FN-131: 89.20 x 91.60, R3.80, +0.04 / 0", "FN-132: 87.80 x 90.20, R3.10, 0 / -0.04", "FN-132: 89.14 x 91.54, R3.77, 0 / -0.03", "1.40 +0.1 / 0"),
    "Blow-out plate": ("FN-373", 2, 26, 1.0, "FN-131: 36.90 x 10.50, R4.20, +0.04 / 0", "FN-144: 35.50 x 9.10, R3.50, 0 / -0.04", "FN-144: 36.84 x 10.44, R4.17, 0 / -0.03", "1.40 +0.1 / 0"),
    "Lens cell": ("FN-345", 2, 33, 1.0, "FN-101: \u230035.30 +0.03 / 0", "FN-103: \u230033.90 0 / -0.04", "FN-103: \u230035.24 0 / -0.03", "1.40 +0.1 / 0"),
    "Camera cell": ("FN-351", 2, 21, 1.0, "FN-111: \u230023.44 +0.03 / 0", "FN-121: \u230022.04 0 / -0.04", "FN-121: \u230023.40 0 / -0.03", "1.35 +0.05 / 0"),
    "Battery socket's cap": ("FN-366", 2, 12, 1.0, "FN-126: \u230013.60 +0.04 / 0", "FN-136: \u230012.20 0 / -0.04", "FN-136: \u230013.54 0 / -0.03", "1.40 +0.1 / 0"),
    "Charging cap": ("FN-361", 1, 16, 1.0, "FN-135: \u230017.40 +0.04 / 0", "FN-131: \u230016.00 0 / -0.04", "FN-131: \u230017.34 0 / -0.03", "1.40 +0.1 / 0"),
}
# A ring between two faces, or a soft part's own rim: its number, how many, its thickness and by how much it may be more or less, mm; the words on a drawing that end with its room,
# and what else takes part in that room, mm at the least, as usual and at the most
FACES = {
    "Camera window": ("FN-318", 2, 1.0, SECTION, "FN-129: 0.79 \u00b10.03", (0, 0.01, 0.03)),
    "Thermal window": ("FN-351", 1, 1.0, SECTION, "FN-111: 0.72 \u00b10.03", (0, 0.02, 0.05)),
    "Mount bridge": ("FN-347", 1, 1.0, SECTION, "FN-126: 0.72 \u00b10.03", (0, 0.01, 0.03)),
    "Key": ("FN-114", 3, 0.80, 0.10, "FN-118: 0.60 \u00b10.03", (0, 0, 0)),                                                # a round bead on its flange, class M1
    "Cable boot": ("FN-109", 4, 0.90, (0.10, 0.05), "FN-128: 0.65 \u00b10.03", (0, 0.02, 0.05)),                             # thinner ones give way where the pod pulls them aside (boots.py)
}
# The version before, v0.14, whose drawings are no longer there to look it up on
BEFORE_PLUGS = {
    "Pod cover": ("FN-344", 2, 41, 1.0, "34.50 x 36.35, R3.30, +0.05 / 0", "32.98 x 34.83, R2.54, 0 / -0.06", "34.40 x 36.25, R3.25, 0 / -0.05", "1.30 +0.1 / 0"),
    "Rear cover": ("FN-348", 1, 66, 1.0, "86.60 x 25.20, R3.50, +0.05 / 0", "85.08 x 23.68, R2.74, 0 / -0.06", "86.50 x 25.10, R3.45, 0 / -0.05", "1.30 +0.1 / 0"),
    "Bottom cover": ("FN-349", 1, 72, 1.0, "93.00 x 28.30, R4.60, +0.05 / 0", "91.48 x 26.78, R3.84, 0 / -0.06", "92.90 x 28.20, R4.55, 0 / -0.05", "1.30 +0.1 / 0"),
    "Button lid": ("FN-350", 1, 29, 1.0, "27.20 x 25.50, R3.60, +0.05 / 0", "25.68 x 23.98, R2.84, 0 / -0.06", "27.10 x 25.40, R3.55, 0 / -0.05", "1.30 +0.1 / 0"),
    "Battery lid": ("FN-360", 1, 107, 1.0, "87.60 x 91.60, R3.80, +0.05 / 0", "86.08 x 90.08, R3.04, 0 / -0.06", "87.50 x 91.50, R3.75, 0 / -0.05", "1.30 +0.1 / 0"),
    "Lens cell": ("FN-345", 2, 33, 1.0, "\u230035.30 +0.04 / 0", "\u230033.80 0 / -0.05", "\u230035.14 0 / -0.04", "1.35 +0.1 / 0"),
    "Camera cell": ("FN-347", 2, 19, 1.0, "\u230021.44 +0.03 / 0", "\u230019.90 0 / -0.05", "\u230021.40 0 / -0.03", "1.20 +0.1 / 0"),
    "Battery socket's cap": ("FN-366", 2, 12, 1.0, "\u230013.60 +0.05 / 0", "\u230012.08 0 / -0.05", "\u230013.50 0 / -0.04", "1.30 +0.1 / 0"),
}
BEFORE_FACES = {
    "Camera window": ("FN-318", 2, 1.0, SECTION, "1.71 \u00b10.03", (-1.05, -1.00, -0.95)),                 # less the window's own thickness
    "Thermal window": ("FN-351", 1, 1.0, SECTION, "0.75 \u00b10.03", (0, 0.02, 0.05)),                    # and what window and seat lack in flatness
    "Mount bridge": ("FN-347", 1, 1.0, SECTION, "1.30 +0.1 / 0 x 0.76 \u00b10.03", (0, 0.01, 0.03)),
    "Key": ("FN-114", 3, 0.58, 0.15, "x 0.60 \u00b10.03", (0, 0, 0)),                                     # its flange, moulded to ISO 3302 part 1, class M2
}
ASIDE = "Lens cell"         # counts as lying to one side: it turns in its thread with play, and the face pushes on it through the eyecup

# Where the wall behind a ring is thin: part, size of an element in mm, the axis along which its opening goes in, the opening from and to across and up, its corners' radius,
# the face it opens in and the way in; and the middles of the cover's screws, where the wall is weak enough to need them
OPENINGS = {
    "Pod cover": ("FN-101", 1.6, "f", (-17.25, 17.25, -21.95, 14.4), 3.3, 49.5, -1, ()),
    "Rear cover": ("FN-111", 1.8, "f", (-43.3, 43.3, -12.9, 12.3), 3.2, 53.9, 1, ()),
    "Bottom cover": ("FN-111", 1.8, "z", (-46.8, 46.8, 66.0, 94.9), 6.35, -24.4, 1, ()),
    "Button lid": ("FN-111", 1.8, "x", (58.2, 85.4, -12.8, 12.7), 3.6, 51.6, -1, ()),
    "Battery lid": ("FN-131", 1.4, "f", (-44.6, 44.6, -45.8, 45.8), 3.8, 16.0, -1, ((48.2, -16), (-48.2, -16), (48.2, 38), (-48.2, 38), (22, -49.4), (-33, -49.4), (0, 49.4))),
}


# ---------------------------------------------------------------- the drawings
@functools.cache
def drawing(number):
    """All words on a shop drawing, in one line."""
    return " ".join(subprocess.run(["pdftotext", "-raw", ROOT / f"mechanical/parts/{number}.pdf", "-"], capture_output=True, text=True, check=True).stdout.split())


def read(words):
    """What a drawing's words say: the sizes, the corners' radius, and how far the part may be under and over them. Words with a drawing's number must stand on it."""
    number, _, said = words.rpartition(": ")
    if number and said not in drawing(number):
        sys.exit(f"{number} no longer says {said!r}: correct it here")
    plus, minus, both = re.search(r"\+([\d.]+) / 0$", said), re.search(r"0 / -([\d.]+)$", said), re.search(r"([\d.]+) \u00b1([\d.]+)$", said)
    if both:
        return [float(both[1])], 0, (-float(both[2]), float(both[2]))
    corner = re.search(r"R([\d.]+)", said)
    sizes = [float(q) for q in re.findall(r"\d+\.\d+", said.split(",")[0].split(" +")[0].split(" 0 /")[0])]
    return sizes, float(corner[1]) if corner else sizes[0] / 2, (0, float(plus[1])) if plus else (-float(minus[1]), 0)


# ---------------------------------------------------------------- a ring in its groove
def thinner(stretch):
    """The part by which a ring gets thinner when it is stretched by that part: a ring's maker's two formulas."""
    s = 100 * max(0.0, stretch)
    return (0.01 + 1.06 * s - 0.1 * s * s if s <= 3 else 0.56 + 0.59 * s - 0.0046 * s * s) / 100


def push(squeezed, thick):
    """N on each mm of a ring that is squeezed by so many mm between two flat walls: *Lindley's formula*."""
    c = max(0.0, squeezed) / thick
    return SOFT * thick * (1.25 * c ** 1.5 + 50 * c ** 6)


def after(squeezed, thick, give):
    """How far a ring is still squeezed when the wall behind it has given way to its push."""
    if squeezed <= 0:
        return squeezed
    s = squeezed
    for _ in range(60):
        s = (s + squeezed - give * push(s, thick)) / 2
    return s


def groove(name, row):
    """What stands on the drawings about a plug's seal: depth of the groove below the wall, room between metal and wall, and each part's tolerance; the ring's stretch."""
    _, _, inside, _, wall, floor, beside, _ = row
    (w, _, wide), (f, round_, low), (b, _, less) = read(wall), read(floor), read(beside)
    around = math.pi * f[0] if len(f) == 1 else 2 * sum(f) - (8 - 2 * math.pi) * round_
    return {"depth": (min(w) - min(f)) / 2, "play": (min(w) - min(b)) / 2, "wall": wide[1], "floor": -low[0], "beside": -less[0], "stretch": around / math.pi / inside - 1}


def plug(name, row, give):
    g, thick = groove(name, row), row[3]
    width, _, more = read(row[7])
    aside = g["play"] + g["beside"] / 2 + MIDDLES                       # as far as the cover can lie to one side, before its opening gets wider
    rooms = [g["depth"] - aside, g["depth"] + g["wall"] / 4 + g["floor"] / 4, g["depth"] + g["wall"] / 2 + g["floor"] / 2 + aside + g["wall"] / 2]
    if name == ASIDE:
        rooms[1] += g["play"] + g["wall"] / 4 + g["beside"] / 4
    rings = [d * (1 - thinner(g["stretch"])) for d in (thick + SECTION, thick, thick - SECTION)]
    squeezed = [after(d - room, d, give) for d, room in zip(rings, rooms)]
    good = MEASURED * (1 - thinner(g["stretch"]))
    filled = [math.pi / 4 * d * d / room / (width[0] + part * more[1]) for d, room, part in zip(rings, rooms, (0, 0.5, 1))]
    return {"ring": row[0], "count": row[1], "stretch_percent": round(100 * g["stretch"], 1), "room_mm": [round(q, 3) for q in rooms],
            "squeezed_percent": [round(100 * s / d, 1) for s, d in zip(squeezed, rings)], "push_N_mm": [round(push(s, d), 2) for s, d in zip(squeezed, rings)],
            "filled_percent": [round(100 * q) for q in filled], "later_mm": round((1 - YEARS) * squeezed[2] - COLD * rings[2], 3), "measured_percent": round(100 * after(good - rooms[2], good, give) / good, 1)}


def face(row):
    number, count, thick, varies, words, others = row
    more, less = varies if isinstance(varies, tuple) else (varies, varies)
    room, _, (under, over) = read(words)
    rooms = [room[0] + under + others[0], room[0] + others[1], room[0] + over + others[2]]
    rings = [thick + more, thick, thick - less]
    return {"ring": number, "count": count, "room_mm": [round(q, 3) for q in rooms], "squeezed_percent": [round(100 * (1 - room / d), 1) for d, room in zip(rings, rooms)],
            "later_mm": round((1 - YEARS) * (rings[2] - rooms[2]) - COLD * rings[2], 3)} | ({"measured_percent": round(100 * (1 - rooms[2] / MEASURED), 1)} if thick == 1 else {})


# ---------------------------------------------------------------- goggles made up by chance
def chance(plugs, gives):
    """Of so many goggles, the part in which some ring of a cover or nose nowhere touches at one side, or is squeezed there by less than 5 or 10 %."""
    rng = np.random.default_rng(1)
    least = np.ones(GOGGLES)
    for name, row in plugs.items():
        g = groove(name, row)
        d = (row[3] + rng.uniform(-SECTION, SECTION, GOGGLES)) * (1 - thinner(g["stretch"]))        # rings of one kind come out of one bag
        for _ in range(row[1]):
            wall, floor, beside = (rng.uniform(0, g[k], GOGGLES) / 2 for k in ("wall", "floor", "beside"))
            aside = (g["play"] + wall + beside) * (1 if name == ASIDE else rng.uniform(0, 1, GOGGLES)) + rng.uniform(0, MIDDLES, GOGGLES)
            least = np.minimum(least, 1 - (g["depth"] + wall + floor + aside) / d)
    return {"no_touch_percent": round(100 * float((least < 0).mean()), 2), "under_5_percent": round(100 * float((least < 0.05).mean()), 1),
            "under_10_percent": round(100 * float((least < 0.10).mean()), 1), "median_percent": round(100 * float(np.median(least)), 1)}


# ---------------------------------------------------------------- the walls behind the rings
def walls():
    """How far the wall of each opening gives way where it gives way most, in mm for 1 N on each mm of the ring."""
    import strength
    out, cut = {}, None
    for name, (number, size, axis, (a0, a1, b0, b1), corner, mouth, way, screws) in OPENINGS.items():
        if number != cut:
            part, cut = strength.Part(number, "6061-T6", size), number
        x, f, z = part.middle[:, 0], -part.middle[:, 1], part.middle[:, 2]
        across, up, along = {"f": (x, z, f), "z": (x, f, z), "x": (f, z, x)}[axis]
        q, r = abs(across - (a0 + a1) / 2) - (a1 - a0) / 2 + corner, abs(up - (b0 + b1) / 2) - (b1 - b0) / 2 + corner
        away = np.hypot(np.maximum(q, 0), np.maximum(r, 0)) + np.minimum(np.maximum(q, r), 0) - corner      # distance from the opening's wall
        deep = (along - mouth) * way
        on = np.flatnonzero((abs(away) < 0.06) & (deep > 0) & (deep < 2.4) & (abs(part.normal[:, "xfz".index(axis)]) < 0.1))
        length = 2 * (a1 - a0 + b1 - b0) - (8 - 2 * math.pi) * corner
        pressed = np.zeros((len(part.area), 3))
        pressed[on] = -part.normal[on] * length / part.area[on].sum()
        if screws:                                          # the cover's screws hold the rim round their holes
            near = np.min([np.hypot(across - a, up - b) for a, b in screws], axis=0)
            moved = part.solve(part.load(pressed), hold=np.flatnonzero((near < 2.9) & (abs(along - mouth) < 0.02)))
        else:
            moved = part.solve(part.load(pressed), free=True)
        out[name] = round(float((-np.einsum("cef,fc->f", moved[part.dofs], part.normal) / 3)[on].max()), 3)
        print(f"{name}: gives way by {out[name]:.3f} mm for 1 N/mm", flush=True)
    return out


# ---------------------------------------------------------------- the picture
def draw(found):
    """One row for each seal, the older version over today's: from the widest on the left to the tightest on the right, a dot as usual."""
    INK, SOFTER, LINE, AIR, GOOD, GREY, BLUE = "#191919", "#666666", "#dddddd", "#fdeee6", "#eef4fd", "#9a9a9a", "#257de0"
    zero, px, top, high = 330, 9.0, 64, 44                  # px for one percent
    rows = list(dict.fromkeys([*found[BEFORE], *found[NOW]]))
    bottom, out = top + high * len(rows), []

    def text(x, y, words, ink=INK, anchor="start"):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}" text-anchor="{anchor}">{words}</text>')

    def bar(x0, x1, y, ink):
        out.append(f'<path d="M{x0:.1f} {y:.1f}H{x1:.1f}" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>')

    def dot(x, y, ink):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{ink}" stroke="#ffffff" stroke-width="2"/>')

    out.append(f'<rect x="{zero - 14 * px:.0f}" y="{top}" width="{14 * px:.0f}" height="{bottom - top}" fill="{AIR}"/>')
    out.append(f'<rect x="{zero + ASKED[0] * px:.0f}" y="{top}" width="{(ASKED[1] - ASKED[0]) * px:.0f}" height="{bottom - top}" fill="{GOOD}"/>')
    for e in range(0, 41, 10):
        out.append(f'<path d="M{zero + e * px:.0f} {top}V{bottom}" stroke="{LINE if e else SOFTER}"/>')
        text(zero + e * px, bottom + 19, f"{e} %" if e else "0", SOFTER, "middle")
    text(zero - 7 * px, bottom + 19, "doesn't touch", SOFTER, "middle")
    text(zero + sum(ASKED) / 2 * px, bottom + 40, "squeezed by; tinted: what the rings' makers ask for", SOFTER, "middle")
    for x, ink, words in ((zero, GREY, BEFORE), (zero + 100, BLUE, NOW)):
        bar(x, x + 26, 22, ink)
        dot(x + 13, 22, ink)
        text(x + 38, 27, words, SOFTER)
    text(zero + 45 * px, top - 10, "left at -46 \u00b0C, after years", SOFTER)
    for i, name in enumerate(rows):
        y = top + high * (i + 0.5)
        if i:
            out.append(f'<path d="M12 {y - high / 2:.0f}H{zero + 66 * px:.0f}" stroke="{LINE}"/>')
        text(12, y + 5, name)
        both = [(found[k][name], ink) for k, ink in ((BEFORE, GREY), (NOW, BLUE)) if name in found[k]]
        for k, (q, ink) in enumerate(both):
            at = y + (k - (len(both) - 1) / 2) * 18
            tight, usual, wide = (zero + max(-13.3, e) * px for e in q["squeezed_percent"])
            bar(wide, tight, at, ink)
            dot(usual, at, ink)
            text(zero + 45 * px, at + 5, f"{q['later_mm']:.2f} mm" if q["later_mm"] >= 0.005 else "nothing", INK if k == len(both) - 1 else SOFTER)
    (ROOT / "docs/assets/img/squeeze.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {zero + 67 * px:.0f} {bottom + 52}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def main(*args):
    record = HERE / "squeeze.json"
    gives = walls() if "--walls" in args else json.loads(record.read_text())["wall_mm_for_1_N_mm"]
    found = {}
    for when, plugs, faces in ((BEFORE, BEFORE_PLUGS, BEFORE_FACES), (NOW, PLUGS, FACES)):
        found[when] = {name: plug(name, row, gives.get(name, 0)) for name, row in plugs.items()} | {name: face(row) for name, row in faces.items()}
        found[when + "_by_chance"] = chance(plugs, gives)
        print(when)
        for name, q in found[when].items():
            print(f"  {name:21} {q['count']} x {q['ring']}  room {' '.join(f'{r:.2f}' for r in q['room_mm'])}  squeezed {' '.join(f'{s:4.0f}' for s in q['squeezed_percent'])} %"
                  + (f"  pushes {' '.join(f'{r:.1f}' for r in q['push_N_mm'])} N/mm  fills {' '.join(f'{r:3d}' for r in q['filled_percent'])} %  stretched {q['stretch_percent']:.1f} %" if "push_N_mm" in q else "")
                  + f"  later {q['later_mm']:.3f} mm")
        print(f"  with rings of {MEASURED} mm and more squeezed by {min(q['measured_percent'] for q in found[when].values() if 'measured_percent' in q):.0f} % at the least")
        print("  by chance:", found[when + "_by_chance"])
    record.write_text(json.dumps(found | {"wall_mm_for_1_N_mm": gives}, indent=1) + "\n", encoding="utf-8")
    draw(found)


if __name__ == "__main__":
    main(*sys.argv[1:])

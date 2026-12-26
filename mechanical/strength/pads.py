#!/usr/bin/env python3
"""Does every soft heat pad touch its chip, how hard does it press on it, and how far does that bend the board?

    python3 mechanical/strength/pads.py       # pads.json beside this file, and docs/assets/img/pads.svg; ten seconds

The model draws a chip as high as its maker allows, and a pad as the room that is then left to the goggle's metal. A real chip is lower, a sheet is thicker or
thinner than it is called, and what makes the room is milled to 0.05 mm. So each pad is taken three times: with all of that at its tightest, as usual, and at
its widest. The thermal core has nothing but its pads behind it, so it also says how far a knock drives the core into them. What it leaves out stands in README.md.

Needs what strength.py needs.
"""
import json
import math
import sys
import tomllib

import numpy as np

import fall
from strength import HERE, ROOT

sys.path.insert(0, str(ROOT / "mechanical/helmet"))
import helmet  # noqa: E402

PSI = 6.895e-3              # MPa
SHEETS = {                  # t-Global: W/mK, and two points of its curve: psi, and the part by which a sheet is squeezed then
    "TG-A6200": (6.2, (10, 0.21), (30, 0.38)),
    "TG-A3500": (3.5, (10, 0.30), (30, 0.42)),
}
SHEET = 0.10                # guess: the part by which a sheet may be thicker or thinner than it is called, as Parker gives it for its own
BEARS = {0.8: 12.0, 0.65: 9.5}      # g on one solder ball for years, by the balls' distance in mm: Intel for tin-silver-copper; the second lies between its 7 g at 0.5 mm and 12
# How much lower than drawn a chip may stand: highest, usual, lowest. The FPGA is 1.193 to 1.4 mm high, 1.268 as a rule (Efinix, packaging guide 6.5, figure 50), and
# sinks by *0.05* as its balls melt. ISSI and TI give only the greatest height. Micron's memory of the same size is 1.0 +-0.1 mm high, the converters are a guess.
# "off": how far the room may be off, mm: posts and bosses 0.05, the board between its screws *0.05*, the thermal core's own length *0.1*
PLACES = {                  # today's model
    "FPGA": {"board": "main-board", "refs": ["U1"], "size": (18, 18), "sheet": "TG-A6200", "thick": 1.0, "room": 0.7, "lower": (0.05, 0.18, 0.26), "off": 0.07, "W": 1.5, "balls": 484, "apart": 0.8},
    "Memory": {"board": "main-board", "refs": ["U2"], "size": (9.6, 10), "sheet": "TG-A6200", "thick": 1.0, "room": 0.7, "lower": (0.04, 0.14, 0.24), "off": 0.07, "W": 0.5, "balls": 200, "apart": 0.65},
    "Converters": {"board": "main-board", "refs": ["U7", "U9", "U11"], "size": (3, 2.8), "sheet": "TG-A6200", "thick": 1.0, "room": 0.75, "lower": (0, 0.08, 0.15), "off": 0.07, "W": 0.3},
    "Light drivers": {"board": "ui-board", "refs": ["U1", "U2"], "size": (2.9, 2.8), "sheet": "TG-A3500", "thick": 2.5, "room": 1.3, "lower": (0, 0.1, 0.2), "off": 0.07, "W": 0.15},
    "Screen boards": {"board": "display-board", "sheet": "TG-A6200", "thick": 1.0, "room": 0.8, "lower": (0, 0, 0), "off": 0.05, "W": 0.1},
    "Battery charger": {"board": "battery-board", "sheet": "TG-A6200", "thick": 1.0, "room": 0.8, "lower": (0, 0, 0), "off": 0.05, "W": 0.7},
    "Thermal core": {"area": 26.5, "sheet": "TG-A6200", "thick": 0.5, "room": 0.5, "lower": (0, 0, 0), "off": 0.12, "W": 0.55},
}
NEXT = {                    # what the model's next version changes (D-119)
    "FPGA": {"sheet": "TG-A3500", "thick": 2.5, "room": 1.7},
    "Memory": {"sheet": "TG-A3500", "thick": 2.5, "room": 1.7},
    "Converters": {"refs": ["U6", "U7", "U9", "U10", "U11", "U12"], "room": 0.6},
    "Thermal core": {"thick": 1.0, "room": 0.7},
}
MASS = 0.036                # kg, the thermal core with its lens (its maker)
KNOCKS = (40, 11), (75, 6)  # g and ms, half sines: ENV-8
DRAWN = {"FPGA": "0.7 mm", "Memory": "0.7 mm, memory", "Converters": "0.75 mm", "Screen boards": "0.8 mm", "Battery charger": "0.8 mm, charger", "Thermal core": "0.5 mm"}      # in the 3D file


# ---------------------------------------------------------------- one pad
def law(sheet):
    """c and k of the pressure c (exp(k e) - 1) in MPa that squeezes a sheet by the part e: through its maker's two points."""
    _, (p1, e1), (p2, e2) = SHEETS[sheet]
    low, high = 0.1, 40.0
    while high - low > 1e-9:
        k = (low + high) / 2
        low, high = (low, k) if math.expm1(k * e2) / math.expm1(k * e1) > p2 / p1 else (k, high)
    return p1 * PSI / math.expm1(low * e1), low


def pressure(sheet, squeezed):
    c, k = law(sheet)
    return c * np.expm1(k * np.clip(squeezed, 0, 0.8))


def rooms(q):
    """(thickness of the sheet, room it has) at the tightest, as usual, and at the widest."""
    high, usual, low = q["lower"]
    return (q["thick"] * (1 + SHEET), q["room"] + high - q["off"]), (q["thick"], q["room"] + usual), (q["thick"] * (1 - SHEET), q["room"] + low + q["off"])


def boxes(q, parts):
    """Where the pads of one place lie on their board: mm from its middle, y up."""
    if "refs" in q:
        middle = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        w, d = q["size"]
        return [(x - w / 2, y - d / 2, x + w / 2, y + d / 2) for x, y in (middle(parts[r][0]) for r in q["refs"])]
    case = tomllib.loads((ROOT / f"hw/{q['board']}/{q['board']}.pads.toml").read_text(encoding="utf-8"))["case"][0]
    return [(x0, -y1, x1, -y0) for x0, y0, x1, y1 in (p["box"] for p in case["pads"])]


def pad(q, area):
    """What one pad does at its three states."""
    squeezed = [1 - room / thick for thick, room in rooms(q)]
    force = [float(pressure(q["sheet"], e)) * area for e in squeezed]
    out = {"sheet": q["sheet"], "thick_mm": q["thick"], "room_mm": q["room"], "area_mm2": round(area, 1), "squeezed_percent": [round(100 * e) for e in squeezed], "N": [round(f, 1) for f in force],
           "air_mm": round(max(0.0, rooms(q)[2][1] - rooms(q)[2][0]), 2)}
    if "balls" in q:
        out |= {"g_a_ball": [round(f / 9.81e-3 / q["balls"], 1) for f in force], "bears_g": BEARS[q["apart"]]}
    return out | {"K": round(q["W"] * rooms(q)[1][1] / SHEETS[q["sheet"]][0] / area * 1000, 1)}


def knocked(q):
    """The thermal core between its seat in front and the two pads behind it, at the three states: how many g lift it off the seat, and how many mm the knocks of
    ENV-8 drive it into the pads. Nothing brakes it here, so a real one moves less."""
    holds, moves = [], []
    for thick, room in rooms(q):
        def back(x):
            return 2 * q["area"] * float(pressure(q["sheet"], 1 - (room - x) / thick)) / MASS

        far = []
        for g, ms in KNOCKS:
            x = v = most = 0.0                      # mm and m/s; a thousandth of the knock is one step
            for i in range(2000):
                v += ((g * 9.81 * math.sin(math.pi * i / 1000) if i < 1000 else 0) - back(x)) * ms * 1e-6
                x += v * ms * 1e-3
                if x <= 0:
                    x, v = 0.0, max(v, 0.0)
                most = max(most, x)
            far.append(round(most, 2))
        holds.append(round(back(0) / 9.81, 1))
        moves.append(far)
    return {"holds_g": holds, "moves_mm": moves}


# ---------------------------------------------------------------- a board under its pads
def pressed(p, parts, places, state):
    """How far the pads of a board bend it, all of them at the same of the three states. They give way with it: turn by turn, until it rests."""
    import skfem
    from scipy.sparse.linalg import splu
    pads = []
    for q in places:
        thick, room = rooms(q)[state]
        for box in boxes(q, parts):
            under = fall.inside(p["middle"], box)
            basis = skfem.Basis(p["mesh"], skfem.ElementTriMorley(), intorder=4, elements=under)
            pads.append((under, q["sheet"], thick, room, skfem.LinearForm(lambda v, w: v).assemble(basis)))
    solve = splu(p["K"][p["free"]][:, p["free"]].tocsc()).solve
    down, last = np.zeros((p["basis"].N, 1)), 1.0
    for _ in range(80):
        if last < 1e-6:
            break
        moves = fall.bent(p, down)["moves"][:, 0]
        load = sum(float(pressure(sheet, 1 - (room + np.average(moves[under], weights=p["area"][under])) / thick)) * push for under, sheet, thick, room, push in pads)
        new = np.zeros_like(down)
        new[p["free"], 0] = solve(load[p["free"]])
        last, down = abs(new - down).max(), (down + new) / 2
    swing = fall.bent(p, down)
    found = fall.each(p | swing, np.ones((1, 1)), parts)
    worst = max(found, key=found.get)
    return {"gives_mm": round(float(abs(swing["moves"]).max()), 2), "stretch": int(round(found[worst], -1)), "at": worst}


def drawn():
    """The pads in the 3D file, by name: the room they fill and the face of one of them, or of all of a kind on a board."""
    out = {}
    for _, name, body in helmet.read_glb(ROOT / "docs/viewer/goggle.glb", pack=True)[1]:
        if name.startswith("Thermal pad, "):
            for one in body.decompose():
                b = one.bounding_box()
                out.setdefault(name[13:], set()).add(round(min(b[i + 3] - b[i] for i in range(3)), 2))
    return out


# ---------------------------------------------------------------- the picture
def draw(found):
    """One row for each place, today's pads over the next version's: from the widest room on the left to the tightest on the right, a dot where it usually is."""
    INK, SOFT, LINE, AIR, TODAY, LATER = "#191919", "#666666", "#dddddd", "#fdeee6", "#9a9a9a", "#257de0"
    zero, px, top, high = 440, 7.0, 64, 54           # px for one percent
    rows = list(found["today"])
    bottom, out = top + high * len(rows), []

    def text(x, y, words, ink=INK, anchor="start"):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}" text-anchor="{anchor}">{words}</text>')

    def bar(x0, x1, y, ink):
        out.append(f'<path d="M{x0:.1f} {y:.1f}H{x1:.1f}" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>')

    def dot(x, y, ink):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{ink}" stroke="#ffffff" stroke-width="2"/>')

    out.append(f'<rect x="{zero - 40 * px:.0f}" y="{top}" width="{40 * px:.0f}" height="{bottom - top}" fill="{AIR}"/>')
    for e in range(0, 61, 10):
        out.append(f'<path d="M{zero + e * px:.0f} {top}V{bottom}" stroke="{LINE if e else SOFT}"/>')
        text(zero + e * px, bottom + 19, f"{e} %" if e else "0", SOFT, "middle")
    text(zero - 20 * px, bottom + 19, "air between pad and chip", SOFT, "middle")
    text(zero + 30 * px, bottom + 40, "squeezed by", SOFT, "middle")
    for x, ink, words in ((zero, TODAY, "today"), (zero + 100, LATER, "the model's next version")):
        bar(x, x + 26, 22, ink)
        dot(x + 13, 22, ink)
        text(x + 38, 27, words, SOFT)
    text(zero + 63 * px, top - 10, "presses with", SOFT)
    for i, name in enumerate(rows):
        y = top + high * (i + 0.5)
        if i:
            out.append(f'<path d="M12 {y - high / 2:.0f}H{zero + 84 * px:.0f}" stroke="{LINE}"/>')
        text(12, y + 5, name)
        both = [(found["today"][name], TODAY)] + ([(found["next"][name], LATER)] if name in found["next"] else [])
        for k, (q, ink) in enumerate(both):
            at = y + (k - (len(both) - 1) / 2) * 20
            tight, usual, wide = (zero + max(-38, e) * px for e in q["squeezed_percent"])
            bar(wide, tight, at, ink)
            dot(usual, at, ink)
            text(zero + 63 * px, at + 5, f"{q['N'][2]:.0f} to {q['N'][0]:.0f} N" if q["N"][0] >= 9.5 else f"{q['N'][2]:.1f} to {q['N'][0]:.1f} N", INK if k == len(both) - 1 else SOFT)
    (ROOT / "docs/assets/img/pads.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {zero + 86 * px:.0f} {bottom + 52}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def main():
    in_file = drawn()
    for name, called in DRAWN.items():
        if in_file.get(called) != {PLACES[name]["room"]}:
            raise SystemExit(f"{name}: the 3D file draws {in_file.get(called)} for the pad '{called}', this script goes by {PLACES[name]['room']} mm. Bring PLACES and NEXT up to date.")
    out = {"about": "Written by pads.py. Three numbers: at the tightest, as usual, at the widest. All of it is calculated, none of it measured.", "today": {}, "next": {}, "boards": {}, "core": {}}
    for key, change in (("today", {}), ("next", NEXT)):
        for name, q in PLACES.items():
            if key == "next" and name not in NEXT:
                continue
            q = q | change.get(name, {})
            box = boxes(q, {r: ((0, 0, 0, 0), None) for r in q.get("refs", [])}) if "board" in q else None
            out[key][name] = pad(q, q["area"] if box is None else (box[0][2] - box[0][0]) * (box[0][3] - box[0][1]))
            print(f"{key:5} {name:16}", out[key][name])
        out["core"][key] = knocked(PLACES["Thermal core"] | change.get("Thermal core", {}))
        print(f"{key:5} the core in a knock", out["core"][key])
    for board, key, more in (("main-board", "today", {}), ("main-board", "next", fall.MORE["main-board"]), ("display-board", "today", {})):
        p, parts = fall.board(board, more)
        places = [q | (NEXT.get(name, {}) if key == "next" else {}) for name, q in PLACES.items() if q.get("board") == board]
        out["boards"].setdefault(board, {})[key] = {what: pressed(p, parts, places, state) for state, what in enumerate(("tightest", "usual"))}
        print(board, key, out["boards"][board][key])
    (HERE / "pads.json").write_text(json.dumps(out, indent=1) + "\n")
    draw(out)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""How far do the circuit boards bend when the goggle falls on concrete, what would hold them better, and what reaches the thermal core?

    python3 mechanical/strength/fall.py       # fall.json beside this file, and docs/assets/img/fall.png; a quarter of a minute

The housing stands still within a fraction of a millisecond, and each board swings on between its screws. It is a plate as in vibration.py, with the
outline and the screws of mechanical/ecad, its real stack-up, and the parts of its KiCad file. The plate is followed through the stop in the 20 slowest
shapes in which it can ring. What counts is how far its face stretches at a part, in millionths: solder joints and capacitors have to follow it.

Nobody knows how the goggle will land, so there are three stops, from a flat face to a corner. Two boards that others have dropped and measured
go through the same sum. What it leaves out stands in README.md.
Needs what strength.py needs.
"""
import json
import math
import re
import sys

import numpy as np

import vibration
from strength import HERE, ROOT

sys.path.insert(0, str(ROOT / "hw/tools"))
import stackups  # noqa: E402
import tabs  # noqa: E402
from layout import BEFORE, NOW  # noqa: E402

FALL, BACK = 1.5, 0.3       # m, ENV-9; guess: it bounces back with this part of its speed
SPEED = math.sqrt(2 * 9.81 * FALL) * (1 + BACK)                 # m/s that the stop takes away
STOPS = 0.3, 0.5, 0.8       # guess: ms that the stop lasts, half a sine wave. A face or an edge, in between, a corner, which gives way by 2 mm
DAMP, SHAPES = 0.03, 20     # guess: part of the critical damping; ways to ring that are followed
CORE = (250, 1.5), (500, 0.8), (1500, 0.5)                      # g and ms, half sines: what the thermal core's maker tests it with
NEW = {                     # what holds the boards since v0.15 (D-117): one more screw, which is in the interface files too, or a strip on the connectors in the middle
    "main-board": {"screws": [(-43.4, 5.0)]},
    "battery-board": {"screws": [(4.6, 6.0)]},
    "display-board": {"strips": [(-9.0, -11.0, 9.0, -6.0), (-9.0, 1.0, 9.0, 4.0)]},
}
STRIP = 5.0                 # guess: N/mm3, a millimetre of silicone rubber that can't get out of the way in so short a time
DROPPED = {                 # boards of others: mm; the screws' distances; t/mm2 of components; g and ms of the jolt; Hz and millionths that were measured
    "standard": {"size": (132, 77, 1.0), "screws": (105, 71), "parts": 0.3e-9, "jolt": (1500, 0.5), "Hz": 230},       # JESD22-B111, and Fan 2009
    "phone": {"size": (100, 48, 1.65), "screws": (90, 38), "parts": 0.1e-9, "jolt": (4200, 0.4), "Hz": 450, "stretch": 4000},             # Pek 2004
}


# ---------------------------------------------------------------- a plate and how it swings
def plate(edges, thick, screws, strips=(), size=0.6):
    """A plate that its screws hold flat: its triangles, how hard it is to bend, and what is free to move."""
    import skfem
    from skfem.helpers import dd, ddot, eye, trace
    b = vibration.BOARD
    mesh = vibration.plate(edges, size)
    basis = skfem.Basis(mesh, skfem.ElementTriMorley(), intorder=4)
    corner = mesh.p[:, mesh.t]
    middle = corner.mean(1)
    stiff = b["E"] * thick ** 3 / 12 / (1 - b["nu"] ** 2)
    K = skfem.BilinearForm(lambda u, v, w: stiff * ddot((1 - b["nu"]) * dd(u) + b["nu"] * eye(trace(dd(u)), 2), dd(v))).assemble(basis)
    for box in strips:
        under = skfem.Basis(mesh, skfem.ElementTriMorley(), intorder=4, elements=inside(middle, box))
        K = K + skfem.BilinearForm(lambda u, v, w: STRIP * u * v).assemble(under)
    x, y = basis.doflocs
    a, c = corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]
    return {"mesh": mesh, "basis": basis, "middle": middle, "area": abs(a[0] * c[1] - a[1] * c[0]) / 2, "K": K, "thick": thick,
            "free": np.flatnonzero(np.all([np.hypot(x - q[0], y - q[1]) >= b["held"] for q in screws], 0))}


def rings(p, parts=vibration.BOARD["parts"]):
    """The slowest shapes of a plate: their frequencies, what a jolt gives each, and how each moves and bends every triangle."""
    import skfem
    from scipy.sparse.linalg import eigsh
    basis, free, heavy = p["basis"], p["free"], vibration.BOARD["plate"] * p["thick"] + parts
    M = skfem.BilinearForm(lambda u, v, w: heavy * u * v).assemble(basis)
    w2, found = eigsh(p["K"][free][:, free], k=SHAPES, M=M[free][:, free], sigma=0)
    shape = np.zeros((basis.N, SHAPES))
    shape[free] = found
    return p | {"w": np.sqrt(w2), "push": skfem.LinearForm(lambda v, w: heavy * v).assemble(basis) @ shape} | bent(p, shape)


def bent(p, shapes):
    """How each of these shapes moves the triangles of a plate, and how it stretches their faces."""
    field = [p["basis"].interpolate(shape) for shape in shapes.T]
    return {"moves": np.stack([np.asarray(f).mean(-1) for f in field], -1), "bends": p["thick"] / 2 * np.stack([np.asarray(f.hess).mean(-1) for f in field], -1)}


def inside(middle, box, reach=0.0):
    """The triangles whose middle lies in a box, or this much outside of it."""
    return np.flatnonzero((middle[0] > box[0] - reach) & (middle[1] > box[1] - reach) & (middle[0] < box[2] + reach) & (middle[1] < box[3] + reach))


def follow(w, push, ms, speed, steps=1600):
    """How far each shape swings, over time, in a stop of so many ms that takes this speed away, mm/s. Exact for a jolt that runs straight from step to step."""
    T = ms / 1000
    t = np.linspace(0, T + 8 * math.pi / w.min(), steps)
    dt, jolt = t[1], np.where(t < T, math.pi * speed / 2 / T * np.sin(math.pi * t / T), 0)
    od = w * math.sqrt(1 - DAMP ** 2)
    c, s, e, r = np.cos(od * dt), np.sin(od * dt), np.exp(-DAMP * w * dt), 2 * DAMP / (w * dt)
    z, k = DAMP / math.sqrt(1 - DAMP ** 2), w * w
    now, after = (r + e * (((1 - 2 * DAMP ** 2) / (od * dt) - z) * s - (1 + r) * c)) / k, (1 - r + e * ((2 * DAMP ** 2 - 1) / (od * dt) * s + r * c)) / k
    now_v, after_v = (-1 / dt + e * ((k / od + DAMP * w / (od * dt)) * s + c / dt)) / k, (1 - e * (z * s + c)) / k / dt
    u, v, out = np.zeros_like(w), np.zeros_like(w), [np.zeros_like(w)]
    for a, b in zip(jolt, jolt[1:]):
        u, v = e * (c + z * s) * u + e * s / od * v + push * (now * a + after * b), -k * e * s / od * u + e * (c - z * s) * v + push * (now_v * a + after_v * b)
        out.append(u)
    return np.array(out).T


def stretch(p, swing, where, along=None):
    """The most that the plate's face stretches over these triangles taken together, in any direction or along one, in millionths."""
    k = np.einsum("ijts,t->ijs", p["bends"][:, :, where], p["area"][where] / p["area"][where].sum()) @ swing
    if along is not None:
        return 1e6 * abs(k[along, along]).max()
    return 1e6 * (abs(k[0, 0] + k[1, 1]) / 2 + np.hypot((k[0, 0] - k[1, 1]) / 2, k[0, 1])).max()


# ---------------------------------------------------------------- our boards
def board(name, now=True):
    """A board of the goggle as a plate, held as it is now or as in the version before, and what sits on it: {reference: (box, size of a ceramic capacitor or None)}."""
    here = json.loads((ROOT / f"mechanical/ecad/{name}_interface.json").read_text(encoding="utf-8"))
    edges = vibration.outline(ROOT / "mechanical/ecad" / here["outline"]["file"])
    ends = np.array([q[:2] for e in edges for q in e[:2]])
    left, top = ends[:, 0].min(), ends[:, 1].max()
    text = (ROOT / f"hw/{name}/{name}.kicad_pcb").read_text(encoding="utf-8")
    size = {ref: lib for lib, ref in re.findall(r'\n\t\(footprint "[^"]*:C_(\d{4})_[^"]*"[\s\S]*?\(property "Reference" "([^"]+)"', text)}
    parts = {ref: ((left + b[0], top - b[3], left + b[2], top - b[1]), size.get(ref) if ceramic else None) for ref, _, b, ceramic, _ in tabs.read(name)[2]}
    more = NEW.get(name, {}) if now else {}
    screws = [(q["x"], q["y"]) for q in here["holes"]]
    old = [q for q in screws if q not in NEW.get(name, {}).get("screws", [])]
    p = plate(edges, sum(layer[2] for layer in stackups.layers(name)), screws if now else old, more.get("strips", ()))
    return p | {"edges": edges, "screws": old, "more": more}, parts


def each(p, swing, parts):
    """Each part's stretch. A large chip counts by the worst of its corners, a ceramic capacitor by the stretch along its length."""
    out = {}
    for ref, (box, ceramic) in parts.items():
        x0, y0, x1, y1 = box
        large = max(x1 - x0, y1 - y0) > 7
        places = [(x, y, x + 2, y + 2) for x in (x0, x1 - 2) for y in (y0, y1 - 2)] if large else [box]
        along = int(y1 - y0 > x1 - x0) if ceramic else None
        out[ref] = max(stretch(p, swing, w, along) for q in places if len(w := inside(p["middle"], q, 0.2)))
    return out


def fall(p, parts):
    """Each part's stretch in every stop, and how far the board swings."""
    out, moved = {}, []
    for ms in STOPS:
        swing = follow(p["w"], p["push"], ms, 1000 * SPEED)
        moved.append(round(float(abs(p["moves"] @ swing).max()), 2))
        for ref, most in each(p, swing, parts).items():
            out.setdefault(ref, []).append(most)
    return out, moved


def worst(found, parts, chips=4):
    """What goes into fall.json: the chips and connectors that have to follow most, and the worst ceramic capacitor of each size."""
    tens = lambda v: [int(round(x, -1)) for x in v]
    order = sorted(found, key=lambda ref: -found[ref][1])
    caps = {}
    for ref in order:
        caps.setdefault(parts[ref][1], (ref, tens(found[ref])))
    return {"parts": {ref: tens(found[ref]) for ref in [r for r in order if r[0] in "UQXLJ"][:chips]}, "capacitors": {k: dict([caps[k]]) for k in sorted(k for k in caps if k)}}


# ---------------------------------------------------------------- what it is held against
def dropped():
    """The same sum for boards that others have dropped: how fast they ring, and how far their middle stretches."""
    out = {}
    for name, d in DROPPED.items():
        (w, h, thick), (a, b), (g, ms) = d["size"], d["screws"], d["jolt"]
        c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        p = rings(plate([(*pair, None) for pair in zip(c, c[1:] + c[:1])], thick, [(x * a / 2, y * b / 2) for x in (1, -1) for y in (1, -1)], size=2.0), d["parts"])
        swing = follow(p["w"], p["push"], ms, 2 * g * 9810 * ms / 1000 / math.pi)
        out[name] = {"Hz": round(float(p["w"][0]) / 2 / math.pi), "measured_Hz": d["Hz"], "stretch": int(round(stretch(p, swing, inside(p["middle"], (-3, -3, 3, 3))), -1))}
        out[name] |= {"measured": d["stretch"]} if "stretch" in d else {}
    return out


def core():
    """What a fall does to anything inside the thermal core, against its maker's own three jolts."""
    w = 2 * math.pi * np.geomspace(100, 5000, 60)
    hit = lambda ms, speed: (w ** 2 * abs(follow(w, np.ones_like(w), ms, speed)).T).max(0) / 9810
    limit = np.max([hit(ms, 2 * g * 9810 * ms / 1000 / math.pi) for g, ms in CORE], 0)
    speed = max(2 * g * 9.81 * ms / 1000 / math.pi for g, ms in CORE)
    return {"tested_with": [{"g": g, "ms": ms} for g, ms in CORE], "speed_m_s": round(speed, 2), "same_as_a_fall_of_m": round((speed / (1 + BACK)) ** 2 / 2 / 9.81, 2),
            "times": [[round(float(f(hit(ms, 1000 * SPEED) / limit)), 1) for f in (np.min, np.max)] for ms in STOPS]}


# ---------------------------------------------------------------- the picture
def chart(maps, out):
    """Where the faces of three boards stretch in the middle stop: on the left as the version before held them, on the right as they are held now."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patheffects import withStroke
    ink, soft, orange = "#191919", "#666666", "#f47230"
    plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11, "text.color": ink})
    shades = LinearSegmentedColormap.from_list("one", ["#f4f8fd", "#a9ccf3", "#257de0", "#123e70", "#0a2340"])
    halo, most = [withStroke(linewidth=4, foreground="white")], 5000
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=170)
    place = {"main-board": (47, 0), "battery-board": (29, -31), "display-board": (77, -40)}
    names = {"main-board": "Main board", "battery-board": "Battery board", "display-board": "Screen board"}
    for column, title in enumerate((BEFORE, f"{NOW}: one more screw, or two soft strips (orange)")):
        ax.text(105 * column + 0.8, 18, title, fontsize=13, fontweight="bold", va="bottom")
        for name, (dx, dy) in place.items():
            p, value, found, parts = maps[name][column]
            dx += 105 * column
            mesh, of = p["mesh"], np.zeros(p["mesh"].p.shape[1])
            for k in range(3):
                np.add.at(of, mesh.t[k], p["area"])
            at = np.zeros_like(of)
            for k in range(3):
                np.add.at(at, mesh.t[k], p["area"] * value)
            shown = ax.tripcolor(mesh.p[0] + dx, mesh.p[1] + dy, mesh.t.T, np.minimum(at / of, most), shading="gouraud", cmap=shades, vmin=0, vmax=most, rasterized=True)
            for a, b, c in p["edges"]:
                way = np.array([a, b])
                if c is not None:
                    first, last = (math.atan2(q[1] - c[1], q[0] - c[0]) for q in (a, b))
                    turn = np.linspace(first, last if last > first else last + 2 * math.pi, 12)
                    way = np.array(c) + math.dist(a, c) * np.stack([np.cos(turn), np.sin(turn)], -1)
                ax.plot(way[:, 0] + dx, way[:, 1] + dy, color=soft, lw=0.8)
            for screws, colour, wide in ((p["screws"], ink, 1), (p["more"].get("screws", []), orange, 2.6)):
                for x, y in screws:
                    ax.add_patch(plt.Circle((x + dx, y + dy), 1.5, fc="white", ec=colour, lw=wide, zorder=4))
            for x0, y0, x1, y1 in p["more"].get("strips", ()):
                ax.add_patch(plt.Rectangle((x0 + dx, y0 + dy), x1 - x0, y1 - y0, fill=False, ec=orange, lw=2.2, zorder=4))
            ref = max((r for r in found if r[0] in "UQXLJ"), key=lambda r: found[r][1])
            x0, y0, x1, y1 = parts[ref][0]
            ax.add_patch(plt.Rectangle((x0 + dx, y0 + dy), x1 - x0, y1 - y0, fill=False, ec=ink, lw=1.4, zorder=5, path_effects=halo))
            ax.text(dx, min(q[1] for e in p["edges"] for q in e[:2]) + dy - 1.2, f"{names[name]}: {round(found[ref][1], -1):,.0f} at {ref}", ha="center", va="top")
    ax.set(xlim=(0, 199), ylim=(-65, 24))
    ax.set_aspect("equal")
    ax.axis("off")
    bar = fig.colorbar(shown, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, aspect=52, ticks=range(0, most + 1, 1000), extend="max")
    bar.ax.set_xticklabels([f"{v:,}" for v in range(0, most + 1, 1000)])
    bar.outline.set_visible(False)
    bar.ax.tick_params(colors=soft, length=3)
    bar.set_label("Most that the board's face stretches, in millionths. 1.5 m onto concrete, a stop of 0.5 ms", color=soft)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def main():
    out = {"about": f"Written by fall.py. Stretch of the boards' faces in millionths, one number for each stop. All of it is calculated, none of it measured but what says so. {BEFORE}: today's boards on the screws of that version.",
           "fall_m": FALL, "speed_m_s": round(SPEED, 2), "stops": [{"ms": ms, "g": int(round(math.pi * 1000 * SPEED / 2 / (ms / 1000) / 9810, -1))} for ms in STOPS],
           "dropped": dropped(), "core": core(), BEFORE: {}, NOW: {}}
    print("speed", out["speed_m_s"], "m/s, stops", out["stops"], "\nboards of others", out["dropped"], "\ncore", out["core"])
    maps = {}
    for name in ("main-board", "sensor-board", "display-board", "battery-board", "ui-board"):
        for key in (BEFORE, NOW) if name in NEW else (NOW,):
            p, parts = board(name, key == NOW)
            p = rings(p)
            found, moved = fall(p, parts)
            out[key][name] = {"Hz": int(round(float(p["w"][0]) / 2 / math.pi, -1)), "moves_mm": moved} | worst(found, parts)
            print(name, key, out[key][name])
            if name in NEW:
                k = p["bends"] @ follow(p["w"], p["push"], STOPS[1], 1000 * SPEED)
                maps.setdefault(name, []).append((p, 1e6 * (abs(k[0, 0] + k[1, 1]) / 2 + np.hypot((k[0, 0] - k[1, 1]) / 2, k[0, 1])).max(-1), found, parts))
    (HERE / "fall.json").write_text(json.dumps(out, indent=1) + "\n")
    chart(maps, ROOT / "docs/assets/img/fall.png")


if __name__ == "__main__":
    main()

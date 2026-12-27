#!/usr/bin/env python3
"""Does every screw clamp its part before it stands on the bottom of its hole, and in how much thread does it hold?

    python3 mechanical/strength/reach.py                    # reach.json beside this file, and docs/assets/img/reach.svg; ten seconds
    python3 mechanical/strength/reach.py --next OTHER.glb   # the same for the 3D file of the model's next version, which the picture shows beside today's

It finds every screw in the 3D file, looks ahead from its tip along its own axis until it meets metal, and counts how much of it stands in threads. The model
draws screws as long as they are called, with their heads just below the face. Real ones vary, a countersunk head sits lower, and no tap cuts to the bottom of a
hole. What it leaves out stands in README.md.

Needs manifold3d and numpy.
"""
import fnmatch
import json
import math
import pathlib
import re
import sys

import manifold3d
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "mechanical/helmet"), str(ROOT / "hw/tools")]
import helmet  # noqa: E402
import stackups  # noqa: E402

PITCH = {1.6: 0.35, 2.0: 0.4, 2.5: 0.45, 3.0: 0.5}
CORE = {1.6: 1.27, 2.0: 2.07, 2.5: 3.39, 3.0: 5.03}         # mm2: what tears when a screw breaks (ISO 898-1)
HEAD = {1.6: (3.5, 2.7, 3.0), 2.5: (5.4, 4.4, 4.7)}         # countersunk: the countersink on our drawings, and the head at least and at most (ISO 7046-1), diameters
LONG = (3, 0.20), (6, 0.24), (10, 0.29)                     # up to this nominal length a screw may be so much longer or shorter (ISO 7045 and 7046-1)
DRILL, PLATE = 0.1, 0.05                                    # how much shallower a hole, and how much thinner the clamped part may be: our drawings
BOARDS = {"Main board": "main-board", "Screens and their boards": "display-board", "Button board": "ui-board", "Battery board": "battery-board", "Camera boards": "sensor-board"}
STEEL, TITANIUM, SHEAR = 500, 895, 207                      # MPa: stainless steel of class 50 and titanium of grade 5 tear, aluminium 6061-T6 shears off
STRONG = "Pod carrier", "Pod carrier, rear screws", "Mount bridge", "Battery lid"       # of titanium in the model's next version (tight.py)
AHEAD = 6.0                                                 # mm: farther than this a tip is in the open
FAR = 3.0                                                   # mm: with more room than this a row isn't worth its place in the picture

# The screws of one place: their name in the 3D file, the part they hold in, and what the page calls the place. The first that fits counts
PLACES = (
    ("Pod cable frame screw*", "*", "Frames of the cable boots"),
    ("Sealing screw*, rear cover", "*", "Rear cover, sealing screws"),
    ("Sealing screw*, purge port", "*", "Purge port"),
    ("Sealing screw*", "*", "Bottom cover, sealing screws"),
    ("*, rear cover", "*", "Rear cover"),
    ("*, button lid", "*", "Button lid"),
    ("*, pod cover", "*", "Pod covers"),
    ("Screw M1.6 x 3, countersunk*", "Button lid", "Key plate"),
    ("Screw M2.5 x 8, countersunk", "*", "Pod carrier"),
    ("Screw M3 x 8, cylinder head", "*", "Pod carrier, rear screws"),
    ("Screw M2.5 x 6, *", "*", "Mount bridge"),
    ("Screw M1.6 x 8, pan head", "Pod body", "Screens and their boards"),
    ("Screw M1.6 x 3, pan head", "Sensor housing", "Button board"),
    ("Screw M2 x ?, *", "Sensor housing", "Main board"),
    ("Screw M1.6 x 4, pan head", "Camera cell", "Camera boards"),
    ("Screw M2 x [68], *", "Battery tray", "Battery lid"),
    ("Screw M* x [45], *", "Battery tray", "Battery board"),
)


# ---------------------------------------------------------------- what the 3D file shows
def middle(name):
    """(thread, length, countersunk?) from a screw's name in the 3D file."""
    m = re.search(r"M([\d.]+) x ([\d.]+)", name)
    return (float(m[1]), float(m[2]), "countersunk" in name) if m else None


def along(body):
    """The screw's axis (0, 1, 2), the way it points along it, and its tip."""
    lo, hi = np.array(body.bounding_box()).reshape(2, 3)
    size = hi - lo
    k = min(range(3), key=lambda a: abs(np.subtract(*np.delete(size, a))))

    def wide(at):
        a, b = lo.copy(), hi.copy()
        a[k], b[k] = at - 0.02, at + 0.02
        return (body ^ manifold3d.Manifold.cube((b - a).tolist()).translate(a.tolist())).volume()

    way = 1 if wide(lo[k] + 0.25) > wide(hi[k] - 0.25) else -1      # its head is the wider end
    tip = (lo + hi) / 2
    tip[k] = hi[k] if way > 0 else lo[k]
    return k, way, tip


def meets(parts, start, end, own):
    """(distance, name, how thick it is there) of the first metal between two points."""
    lo, hi = np.minimum(start, end) - 0.05, np.maximum(start, end) + 0.05
    best = None
    for box, name, body in parts:
        if body is own or (box[0] > hi).any() or (box[1] < lo).any():
            continue
        found = body.ray_cast(start.tolist(), end.tolist())
        if found and (best is None or found[0].distance < best[0]):
            first = found[0].distance                       # a ray through the edge of two triangles meets both, so the way out is the next one that lies farther
            best = first, name, next((q.distance for q in found if q.distance > first + 1e-3), 1) - first
    far = float(np.linalg.norm(end - start))
    return best and (best[0] * far, best[1], best[2] * far)


def look(path):
    """Every screw: its place, the part it holds in, the room before its tip, the metal behind the bottom of its hole, and how much of it stands in threads, mm."""
    parts = [(np.array(body.bounding_box()).reshape(2, 3), name, body) for _, name, body in helmet.read_glb(path, pack=True)[1]]
    screws = []
    for _, name, whole in parts:
        if "crew" not in name or not middle(name) or name.startswith(("Set screw", "Shoulder screw")):
            continue
        d, length, _ = middle(name)
        for body in whole.decompose():
            if body.volume() < 0.5:
                continue
            k, way, tip = along(body)
            step = np.zeros(3)
            step[k] = way
            ahead = meets(parts, tip + 0.005 * step, tip + AHEAD * step, whole)
            grip, holds = 0, {}
            for i in range(int(length / 0.1)):              # every tenth of a millimetre backwards from the tip: is there metal all round, within the thread's radius?
                at, beside = tip - (0.05 + 0.1 * i) * step, []
                for a in np.arange(8) * math.pi / 4 + 0.2:
                    out = np.zeros(3)
                    out[(k + 1) % 3], out[(k + 2) % 3] = math.cos(a) * d * 0.48, math.sin(a) * d * 0.48
                    beside.append(meets(parts, at, at + out, whole))
                if sum(q is not None for q in beside) >= 5:
                    grip += 1
                    for q in filter(None, beside):
                        holds[q[1]] = holds.get(q[1], 0) + 1
            holder = max(holds, key=holds.get)
            where = next((what for screw, part, what in PLACES if fnmatch.fnmatch(name, screw) and fnmatch.fnmatch(holder, part)), None) or sys.exit(f"{name} in {holder}: which place is that? PLACES")
            screws.append({"place": where, "screw": name, "holds_in": holder, "drawn": round(ahead[0], 2) if ahead else None,
                           "behind": round(ahead[2], 2) if ahead and ahead[1] == holder else None, "grip": round(grip * 0.1, 1)})
    return screws


# ---------------------------------------------------------------- what that means with real screws
def off(place):
    """How much thinner or thicker than drawn the clamped part of a place may be: a circuit board by a tenth, at least 0.1 mm (jlcpcb.com/capabilities/pcb-capabilities)."""
    return max(0.1, stackups.nominal(BOARDS[place]) / 10) if place in BOARDS else PLATE


def judge(one, later):
    """Room left before the bottom when the part is clamped, as usual and at the worst; below nothing the screw stands there first. The thread that then holds it at the
    least, and what thread and screw carry. later: the next version, whose sealing screws are cut to length and never longer, and some of whose screws are titanium."""
    d, length, sunk = middle(one["screw"])
    lower = (0, 0, 0)                                       # how much farther in than drawn a countersunk head sits: a large one, a usual one, a small one
    if sunk:
        sink, least, most = HEAD[d]
        lower = (sink - most) / 2, (sink - (least + most) / 2) / 2, (sink - least) / 2
    shorter = next(more for n, more in LONG if length <= n)
    longer = 0 if later and one["screw"].startswith("Sealing") else shorter
    usual = worst = None
    if one["drawn"] is not None:                            # and the last thread of a blind hole isn't cut
        usual = round(one["drawn"] - lower[1] - PITCH[d], 2)
        worst = round(one["drawn"] - lower[2] - longer - DRILL - off(one["place"]) - PITCH[d], 2)
    least = one["grip"] + lower[0] - shorter - off(one["place"])
    return one | {"usual": usual, "worst": worst, "least_grip": round(least, 1), "thread_N": round(0.7 * math.pi * d * least * SHEAR, -1), "screw_N": round(CORE[d] * (TITANIUM if later and one["place"] in STRONG else STEEL), -1)}


def place(screws):
    """{place: its tightest screw, how many there are, and the least that a thread there holds}, the tightest place first."""
    far = lambda q: (q["worst"] is None, q["worst"] or 0)
    out = {}
    for name in dict.fromkeys(q["place"] for q in screws):
        here = [q for q in screws if q["place"] == name]
        weak = min(here, key=lambda q: q["thread_N"] / q["screw_N"])
        out[name] = {k: v for k, v in min(here, key=far).items() if k != "place"} | {
            "count": len(here), "behind": min((q["behind"] for q in here if q["behind"]), default=None), "least_grip": weak["least_grip"], "thread_N": weak["thread_N"], "screw_N": weak["screw_N"]}
    return dict(sorted(out.items(), key=lambda q: far(q[1])))


def count(rows):
    usual = [q for q in rows.values() if q["usual"] is not None and q["usual"] <= 0]
    worst = [q for q in rows.values() if q["worst"] is not None and q["worst"] < 0 and q not in usual]
    return {"places": len(rows), "screws": sum(q["count"] for q in rows.values()), "on_the_bottom_as_usual": len(usual), "and_at_the_worst": len(worst),
            "worst_mm": min(q["worst"] for q in rows.values() if q["worst"] is not None)}


# ---------------------------------------------------------------- the picture
def draw(found):
    """One row for each place, today's over the next version's: from the worst on the left to what the model draws on the right, a dot as usual."""
    INK, SOFTER, LINE, METAL, TODAY, LATER = "#191919", "#666666", "#dddddd", "#fdeee6", "#9a9a9a", "#257de0"
    zero, px, top, high = 385, 150, 64, 44                  # px for one millimetre
    here = lambda name: [found[k][name] for k in ("today", "next") if name in found[k]]
    rows = [name for name in found["today"] | found["next"] if any(q["worst"] is not None and q["drawn"] < FAR for q in here(name))]
    rows.sort(key=lambda name: here(name)[0]["worst"])
    bottom, right, out = top + high * len(rows), zero + FAR * px, []

    def text(x, y, words, ink=INK, anchor="start"):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}" text-anchor="{anchor}">{words}</text>')

    def bar(x0, x1, y, ink):
        out.append(f'<path d="M{x0:.1f} {y:.1f}H{x1:.1f}" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>')

    def dot(x, y, ink):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{ink}" stroke="#ffffff" stroke-width="2"/>')

    out.append(f'<rect x="{zero - 1.1 * px:.0f}" y="{top}" width="{1.1 * px:.0f}" height="{bottom - top}" fill="{METAL}"/>')
    for e in range(0, 2 * math.ceil(FAR), 1):
        at = zero + e / 2 * px
        out.append(f'<path d="M{at:.0f} {top}V{bottom}" stroke="{LINE if e else SOFTER}"/>')
        text(at, bottom + 19, f"{e / 2:g} mm" if e else "0", SOFTER, "middle")
    text(zero - 0.55 * px, bottom + 19, "stands on the bottom", SOFTER, "middle")
    text(zero + 1.25 * px, bottom + 40, "room left before the screw's tip when it clamps its part", SOFTER, "middle")
    for x, ink, words in ((zero, TODAY, "today"), (zero + 100, LATER, "the model's next version")):
        bar(x, x + 26, 22, ink)
        dot(x + 13, 22, ink)
        text(x + 38, 27, words, SOFTER)
    text(right, top - 10, "in thread, at least", SOFTER)
    for i, name in enumerate(rows):
        y = top + high * (i + 0.5)
        if i:
            out.append(f'<path d="M12 {y - high / 2:.0f}H{right + 130:.0f}" stroke="{LINE}"/>')
        text(12, y + 5, name)
        both = [(found[k][name], ink) for k, ink in (("today", TODAY), ("next", LATER)) if name in found[k]]
        for k, (q, ink) in enumerate(both):
            at = y + (k - (len(both) - 1) / 2) * 18
            bar(zero + max(-1.05, q["worst"]) * px, zero + q["drawn"] * px, at, ink)
            dot(zero + q["usual"] * px, at, ink)
            text(right, at + 5, f"{q['least_grip']:.1f} mm", INK if k == len(both) - 1 else SOFTER)
    (ROOT / "docs/assets/img/reach.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {right + 142:.0f} {bottom + 52}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def main(*args):
    record = HERE / "reach.json"
    found = json.loads(record.read_text()) if record.exists() else {}
    when, path = ("next", pathlib.Path(args[1])) if args[:1] == ("--next",) else ("today", ROOT / "docs/viewer/goggle.glb")
    found[when] = place([judge(one, when == "next") for one in look(path)])
    found[when + "_in_all"] = count(found[when])
    for name, q in found[when].items():
        room = "open" if q["drawn"] is None else f"drawn {q['drawn']:5.2f}  usual {q['usual']:5.2f}  worst {q['worst']:5.2f}  behind " + (f"{q['behind']:.2f}" if q["behind"] else "-")
        print(f"{name:28} {q['count']} x {q['screw'][:46]:46} {room:58} thread {q['grip']:.1f}, least {q['least_grip']:.1f} mm: {q['thread_N']:.0f} of {q['screw_N']:.0f} N")
    print(found[when + "_in_all"])
    record.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    if "today" in found and "next" in found:
        draw(found)


if __name__ == "__main__":
    main(*sys.argv[1:])

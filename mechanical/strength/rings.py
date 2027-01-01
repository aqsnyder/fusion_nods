#!/usr/bin/env python3
"""Does every threaded ring, nut and cap come to its stop before its thread runs out? And what stops an eyepiece that is turned too far?

    python3 mechanical/strength/rings.py                    # rings.json beside this file; a second
    python3 mechanical/strength/rings.py --before OLDER.glb   # the same for the 3D file of the version before, and docs/assets/img/eyepiece-stop.svg with both

No tool cuts a full thread right up to a shoulder: the last turns get shallower and shallower, and what is screwed on jams there. A free groove between the thread
and the shoulder cures that. The program measures in the 3D file where each of these threads ends, whether metal stands in the tool's way there, and how near the
other part comes to that place when it is home. What it counts on stands in README.md.

Needs manifold3d and numpy.
"""
import json
import pathlib
import sys

import manifold3d
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mechanical/helmet"))
import helmet  # noqa: E402
from layout import BEFORE, NOW  # noqa: E402

RUNOUT = (1.25, 2.5)                    # pitches that a thread takes to run out beside a shoulder: kept short, and as usual (ISO 3508)
CHAMFER = 0.6                           # pitches that the other part's first full turn stands back: its edge is broken as deep as the thread
FAR = -0.66, 0.71                       # mm that the eyepiece moves from its middle for +2 and for -4 dioptres (docs/display-optics.md)
THEN = -0.70, 0.68                      # the same with the lens that stood in the version before
BORE, WIRE = 17.65, 0.5                 # radii of the bore that the eyepiece's O-ring seals in, and of the O-ring's section
# What the page calls it; the part that stays and the part that is turned; the axis; the thread in the version before and today; how far the wearer turns the second part
PLACES = (
    ("Camera nuts", "Camera cell", "Camera nut", "f", ("M21 x 0.5", "M23 x 0.5"), (0,)),
    ("Caps over the camera windows", "Camera cell", "Camera window cap", "f", ("M21 x 0.5", "M23 x 0.5"), (0,)),
    ("Ring over the thermal window", "Sensor housing", "Thermal window ring", "f", ("M26 x 0.5", "M26 x 0.5"), (0,)),
    ("Caps of the battery sockets", "Mount bridge", "Socket chamber cap", "f", ("M15 x 0.5", "M15 x 0.5"), (0,)),
    ("Cap over the charging socket", "Battery tray", "Charging cap, battery pack", "z", ("M16 x 1", "M16 x 1"), (0,)),
    ("Eyepieces, turned to focus", "Pod body", "Lens cell", "f", ("M37 x 0.75", "M37 x 0.75"), FAR),
    ("Rings before the eyepieces", "Lens cell", "Eyepiece front ring", "f", (None, "M39 x 0.5"), (0,)),
)


# ---------------------------------------------------------------- what the 3D file shows
def read(path):
    parts = {}
    for _, name, solid in helmet.read_glb(path, pack=True)[1]:
        parts.setdefault(name, solid)                                                   # of twins the first: the other is its copy
    return parts


def rounds(solid, k, at):
    """A part's round faces about the axis along k that goes through at: [(radius, from, to)]."""
    mesh = solid.to_mesh()
    v, t = np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts)
    r, along = np.hypot(*(np.delete(v, k, 1) - at).T), v[:, k]
    on = (np.ptp(r[t], axis=1) < 0.006) & (np.ptp(along[t], axis=1) > 0.004)            # all three corners as far from the axis, and not all in one plane across it
    spans = {}
    for radius, lo, hi in sorted((round(float(r[q].mean()), 2), float(along[q].min()), float(along[q].max())) for q in t[on]):
        mine = spans.setdefault(radius, [])
        if mine and lo < mine[-1][1] + 0.01:
            mine[-1] = mine[-1][0], max(mine[-1][1], hi)
        else:
            mine.append((lo, hi))
    return [(radius, lo, hi) for radius, mine in spans.items() for lo, hi in mine]


def meets(solid, k, at, radius, start, end):
    """Where a thin sleeve of that radius, pushed from start towards end, first meets the part and where it leaves it for good; None if it never does."""
    lo, hi = min(start, end), max(start, end)
    sleeve = manifold3d.Manifold.cylinder(hi - lo, radius + 0.01, radius + 0.01, 180) - manifold3d.Manifold.cylinder(hi - lo, radius - 0.01, radius - 0.01, 180)
    where = np.insert(at, k, lo)
    hit = solid ^ (sleeve if k == 2 else sleeve.rotate((-90, 0, 0))).translate(where.tolist())
    if hit.volume() < 1e-5:
        return None
    box = np.array(hit.bounding_box()).reshape(2, 3)[:, k]
    return (float(box[0] - start), float(box[1] - start)) if end > start else (float(start - box[1]), float(start - box[0]))


def thread(solid, k, at, wide, pitch, near):
    """The thread of one part, which the model draws plain, where the other part's face near it is: from, to, and what comes behind each end.

    0 is metal in the tool's way, None the end of the part, a number the width of the free groove.
    """
    r, lo, hi = max((q for q in rounds(solid, k, at) if -0.65 * pitch < q[0] - wide / 2 < 0.04), key=lambda q: min(q[2], near[1]) - max(q[1], near[0]))
    middle = (max(lo, near[0]) + min(hi, near[1])) / 2
    inside = meets(solid, k, at, r + 0.1, middle, middle + 0.05) is not None
    clear, cut = (r - 0.1, max(r, wide / 2 - 0.1 * pitch) + 0.02) if inside else (r + 0.1, min(r, wide / 2 - 0.3 * pitch) - 0.02)
    ends, behind = [], []
    for end, way in ((lo, -1), (hi, 1)):
        wall = meets(solid, k, at, clear, middle, end + way * 0.05)
        if wall is not None:                                                            # a shoulder, a floor or a wall: here at the latest
            ends.append(middle + way * wall[0])
            behind.append(0.0)
        else:
            free = meets(solid, k, at, cut, end + way * 0.02, end + way * 3)
            ends.append(end)
            behind.append(None if free is None or free[1] < 0.6 * pitch else 0.0 if free[0] < 0.05 else round(free[0] + 0.02, 2))      # None too where only a broken edge follows
    return *ends, behind


def threads(parts, which):
    """Every place with its axis, its width and pitch, and where the threads of the part that stays and of the part that is turned end."""
    for place in PLACES:
        _, stays, turned, axis, names, _ = place
        if names[which]:
            (wide, pitch), k = (float(q) for q in names[which][1:].split(" x ")), "xfz".index(axis)
            box = np.array(parts[turned].bounding_box()).reshape(2, 3)
            at = np.delete(box.mean(0), k).round(2)
            a = thread(parts[stays], k, at, wide, pitch, box[:, k])
            yield place, k, at, wide, pitch, a, thread(parts[turned], k, at, wide, pitch, a[:2])


def look(parts, which):
    rows = {}
    for (what, _, _, _, names, travel), _, _, _, pitch, (a0, a1, a), (b0, b1, b) in threads(parts, which):
        travel = THEN if travel is FAR and not which else travel
        rooms = [room for move in travel for free, room in ((a[0], b0 + move - a0), (a[1], a1 - b1 - move), (b[0], a0 - b0 - move), (b[1], b1 + move - a1)) if free == 0]
        rows[what] = {"thread": names[which], "turns": round(min(min(a1, b1 + move) - max(a0, b0 + move) for move in travel) / pitch, 1),
                      "room": round(min(rooms), 2) if rooms else None, "groove": min((q for q in a + b if q), default=None),
                      "short": [round(max(0, (x - CHAMFER) * pitch - min(rooms)), 2) for x in RUNOUT] if rooms else None}
    return rows


def too_far(parts, far):
    """The eyepiece turned out past +2 dioptres: turns until its O-ring has left its bore, turns until it comes off, and how far behind its middle a line stops it."""
    body, cell = parts["Pod body"], parts["Lens cell"]
    at = np.delete(np.array(cell.bounding_box()).reshape(2, 3).mean(0), 1).round(2)
    pitch, k = 0.75, 1
    held, _, _ = thread(body, k, at, 37, pitch, (28, 34))
    _, last, _ = thread(cell, k, at, 37, pitch, (28, 34))
    bore = next(lo for r, lo, hi in rounds(body, k, at) if r == BORE)
    lands = sorted((lo, hi, r) for r, lo, hi in rounds(cell, k, at) if BORE - 0.12 < r < BORE)                             # before and behind the O-ring's groove
    line = [solid for name, solid in parts.items() if name.startswith("Stop line")]
    stop = None
    if line:                                                                            # it lies between the end of the body's thread and the cell's first land, at their edges
        thick = np.ptp(np.array(line[0].bounding_box()).reshape(2, 3)[:, k])
        r, _, edge = next(q for q in rounds(body, k, at) if -0.65 * pitch < q[0] - 18.5 < 0 and q[1] < 31)
        stop = round(float(lands[0][0] - edge - np.sqrt(thick ** 2 - (r - lands[0][2]) ** 2)), 2)
    return {"seal_out": round((lands[0][1] + WIRE + far[0] - bore) / pitch, 1), "off": round((last + far[0] - held) / pitch, 1), "stop": stop}


# ---------------------------------------------------------------- the picture
def draw(both):
    """The upper edge of an eyepiece cut through, in the version before and today, as the 3D files show it. The eye is on the left."""
    INK, SOFTER, BODY, CELL, REST, LINE, NONE = "#191919", "#666666", "#c7ccd3", "#a9cbf3", "#eeeeee", "#f47230", "#ffffff"
    scale, wide, high, top = 40, 470, 236, 40                                           # px for one millimetre, then one panel's size
    f0, z1, tooth, out = 28.2, 20.1, 0.75, []

    def text(at, words, ink=INK, more=""):
        out.append(f'<text x="{at[0]:.0f}" y="{at[1]:.0f}" fill="{ink}"{more}>{words}</text>')

    def shape(points, ink, edge=NONE):
        out.append(f'<path d="{"".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ring) + "Z" for ring in points)}" fill="{ink}" fill-rule="evenodd" stroke="{edge}" stroke-width="0.8"/>')

    for n, (title, parts, words) in enumerate(both):
        left = 12 + n * (wide + 26)

        def at(f, z, left=left):
            return left + (f - f0) * scale, top + (z1 - z) * scale

        cell, body = parts["Lens cell"], parts["Pod body"]
        middle = np.delete(np.array(cell.bounding_box()).reshape(2, 3).mean(0), 1).round(2)
        region = manifold3d.Manifold.cube((1, wide / scale, high / scale)).translate((middle[0] - 0.5, f0, z1 - high / scale))
        text((left, top - 14), title, more=' font-weight="bold"')
        for name in sorted(parts, key=lambda name: (name == "Lens cell") + 2 * (name == "Pod body") + 3 * name.startswith(("O-ring", "Stop line"))):
            cut = [[at(q[1], -q[0]) for q in ring] for ring in (parts[name] ^ region).translate((-middle[0], 0, 0)).rotate((0, -90, 0)).slice(0).to_polygons()]
            if cut and name.startswith("O-ring"):
                (x0, y0), (x1, y1) = np.min(cut[0], 0), np.max(cut[0], 0)
                out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="{0.42 * (y1 - y0):.1f}" fill="{INK}"/>')
            elif cut:
                shape(cut, {"Pod body": BODY, "Lens cell": CELL}.get(name, LINE if name.startswith("Stop line") else REST))
        a0, a1, behind = thread(body, 1, middle, 37, tooth, (28, 34))
        b0, b1, _ = thread(cell, 1, middle, 37, tooth, (28, 34))
        turns = np.arange(max(a0, b0), min(a1, b1) - tooth / 2, tooth)
        shape([[at(max(a0, b0), 18.05)] + [at(f, 18.12 if k % 2 == 0 else 18.44) for k, f in enumerate(np.repeat(turns, 2) + np.tile((0, tooth / 2), len(turns)))] + [at(min(a1, b1), 18.12), at(min(a1, b1), 18.05)]], CELL, CELL)
        text(at(29.7, 18.75), "thread")
        text(at(35.3, 19.55), "pod body")
        text(at(30.0, 17.35), "lens cell")
        text(at(34.65, 16.4), "O-ring")
        if behind[1] == 0:
            (x0, y0), (x1, y1) = at(a1 - RUNOUT[1] * tooth, 18.5), at(a1, 18.1)
            out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{LINE}" fill-opacity="0.75"/>')
            text(at(31.45, 18.75), "runs out")
        else:
            text(at(32.98, 18.8), "nylon line")
        out.append(f'<rect x="{left}" y="{top}" width="{wide}" height="{high}" fill="none" stroke="#dddddd"/>')
        for k, line in enumerate(words):
            text((left, top + high + 22 + 19 * k), line, SOFTER)
    (ROOT / "docs/assets/img/eyepiece-stop.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * wide + 50} {top + high + 54}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def main(*args):
    record = HERE / "rings.json"
    found = json.loads(record.read_text()) if record.exists() else {}
    when, path = (BEFORE, pathlib.Path(args[1])) if args[:1] == ("--before",) else (NOW, ROOT / "docs/viewer/goggle.glb")
    parts = read(path)
    found[when], found[when + "_eyepiece"] = look(parts, when == NOW), too_far(parts, FAR if when == NOW else THEN)
    for name, q in found[when].items():
        end = f"metal beside the thread, {q['room']:.2f} mm room: stops {q['short'][0]:.2f} to {q['short'][1]:.2f} mm too early" if q["short"] else f"runs out into a free groove, {q['groove']} mm wide"
        print(f"{name:30} {q['thread']:11} {end}, {q['turns']} turns hold")
    print("eyepiece past +2 dioptres:", found[when + "_eyepiece"])
    record.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    if when == BEFORE:
        draw(((BEFORE, parts, ("Turned in, to the screen's side, the cell jams before -4 dioptres.", "Turned out, nothing stops it: seal and thread come to their ends.")),
              (NOW, read(ROOT / "docs/viewer/goggle.glb"), ("A free groove lets the thread run out: it is full to its end.", "Turned out, the cell's edge meets the line behind +2 dioptres."))))


if __name__ == "__main__":
    main(*sys.argv[1:])

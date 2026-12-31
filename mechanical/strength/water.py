#!/usr/bin/env python3
"""Does every O-ring touch metal all the way round? And which joints and which bare metal does water creep to, past everything that is no seal?

    python3 mechanical/strength/water.py                    # water.json beside this file; a minute
    python3 mechanical/strength/water.py --before OLDER.glb   # the same for the 3D file of the version before, and docs/assets/img/rings-all-round.svg with both
    python3 mechanical/strength/water.py --rings [OTHER.glb]    # only the rings, printed; ten seconds

Two parts that are only screwed together are no seal: salt water creeps along the thread, under the screw's head and between the faces. What holds it is rubber and glue, and
rubber only where it is pressed on something. So the program measures first, all the way round each O-ring, how far the metal stands from it. Then it fills the goggle with
cells of 0.15 mm and lets the water go through air and along every joint, but not through rubber or glue. Where it ends, and which parts and joints it has reached, is written down.
What this counts on stands in README.md.

Needs manifold3d, numpy and scipy, and 3 GB of memory.
"""
import concurrent.futures
import json
import multiprocessing
import pathlib
import re
import sys

import manifold3d
import numpy as np
from scipy import ndimage

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mechanical/helmet"))
import helmet  # noqa: E402
from layout import BEFORE, NOW  # noqa: E402

CELL = 0.15                             # mm
NEAR = 0.06                             # mm: an O-ring is drawn squeezed, a hair off what it is pressed on. Farther away it doesn't touch
SWELLS = 0.3                            # mm that rubber gives way into the room beside it: the model draws it squeezed and with square corners
GLUE = 0.45                             # mm: what lies this near to both of two glued parts is full of glue
RUBBER = ("O-ring", "Pod cable boot", "Pod cable seal", "Umbrella valve", "Key", "Silicone", "Thermal pad")               # the eyecup is no seal: its lip only keeps sand out
NOT_RUBBER = ("Key plate",)
# Pairs of parts with glue or sealant between them; "" stands for whatever is beside the first. A sealing screw brings its own ring under its head
GLUED = (("Cover glass", "Lens cell"), ("Cover glass", "Eyepiece front ring"), ("Flood light window", "Sensor housing"), ("Spot lens", "Spot light barrel"), ("Spot lens", "Sensor housing"),
         ("Spot light barrel", "Sensor housing"), ("Battery socket", "Mount bridge"), ("Battery socket", "Battery tray"), ("Sealing screw", ""),
         ("Camera window, ", "Camera window cap"), ("Thermal window, ", "Thermal window ring"))
LOOSE = GLUED[-2:]                      # not glued in the version before
# Left out: wires and flat cables, which the 3D file only shows coarsely, and a wire cloth, which it shows as a closed sheet
COARSE = ("Screen, lit", "Battery cable", "Light wires", "Battery wire", "Camera flex", "Flat cable", "Board C", "Wire cloth")
# What is filled at one time, and a box in it where the electronics are: does the water get there?
UNITS = {
    "Sensor head": (lambda unit, name, box: unit in ("head", "left camera", "right camera"), ((-40, 40), (72, 88), (-21, -19))),
    "Eyepiece": (lambda unit, name, box: unit == "left pod" or unit == "head" and name.startswith(("Pod cable", "Eye-spacing pin", "Pod carrier")) and box[3] > 0, ((18, 46), (43, 48), (-14, 12))),
    "Battery pack": (lambda unit, name, box: unit == "pack", ((-15, 15), (-219, -213), (17, 27))),
}


# ---------------------------------------------------------------- does each ring touch all the way round?
def outlines(solid, k, at):
    """A part's outlines where the plane across axis k cuts it at this place, as points of the two other axes. Holes run the other way round."""
    flat = solid if k == 2 else solid.rotate((90, 0, 0) if k == 1 else (0, -90, 0))
    turn = {0: lambda p: np.stack([p[:, 1], -p[:, 0]], 1), 1: lambda p: p[::-1] * (1, -1), 2: lambda p: p}[k]
    return [turn(np.asarray(p, float)) for p in flat.slice(at).to_polygons()]


def steps(loop, step=0.1):
    """Points along a closed outline, no farther apart than this."""
    return np.concatenate([a + (b - a) * (np.arange(n) / n)[:, None] for a, b, n in ((a, b, int(np.hypot(*(b - a)) / step) + 1) for a, b in zip(loop, np.roll(loop, -1, 0)))])


def away(points, loops):
    """How far each point is from the nearest of these outlines; beyond 2 mm it says only that."""
    a, b = np.concatenate(loops), np.concatenate([np.roll(p, -1, 0) for p in loops])
    near = (np.minimum(a, b) < points.max(0) + 2).all(1) & (np.maximum(a, b) > points.min(0) - 2).all(1)
    if not near.any():
        return np.full(len(points), 2.0)
    a, b = a[near], b[near]
    d = b - a
    t = np.clip(((points[:, None] - a) * d).sum(2) / np.maximum((d ** 2).sum(1), 1e-12), 0, 1)
    return np.minimum(np.sqrt(((a + t[..., None] * d - points[:, None]) ** 2).sum(2)).min(1), 2.0)


def within(points, loops):
    """Which points lie inside the part that has these outlines."""
    a, b = np.concatenate(loops), np.concatenate([np.roll(p, -1, 0) for p in loops])
    x, y = points[:, :1], points[:, 1:]
    level = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (level & (x < a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1]))).sum(1) % 2 == 1


def rings(solids):
    """For each O-ring: between what it is squeezed, how much of its length touches one part on one side and another part on the other, and where it stands farthest from metal."""
    found = []
    for unit, name, ring in solids:
        if not name.startswith("O-ring"):
            continue
        box = np.array(ring.bounding_box())
        k = int(np.argmin(box[3:] - box[:3]))
        middle = (box[k] + box[k + 3]) / 2
        beside = [(n, s) for _, n, s in solids if s is not ring and not n.startswith("O-ring") and not s.is_empty()
                  and (np.array(s.bounding_box())[:3] < box[3:] + 0.2).all() and (np.array(s.bounding_box())[3:] > box[:3] - 0.2).all()]
        loops = sorted(outlines(ring, k, middle), key=lambda p: np.ptp(p[:, 0]))
        inner, outer = steps(loops[0]), steps(loops[-1])
        inner = inner[np.argmin(((outer[:, None] - inner) ** 2).sum(2), 1)]             # to each point outside the one opposite
        # between two walls: how far each part is from the ring, in the ring's middle plane
        cuts = [outlines(s, k, middle) for _, s in beside]
        far = np.array([[away(p, cut) if cut else np.full(len(p), 2.0) for cut in cuts] for p in (outer, inner)])
        walls = (far.min(1) < NEAR).all(0) & (far[0].argmin(0) != far[1].argmin(0))
        # between two faces: which part has metal before and behind the ring's middle line?
        there = np.array([[within((outer + inner) / 2, cut) if cut else np.zeros(len(outer), bool) for cut in (outlines(s, k, at) for _, s in beside)] for at in (box[k] - NEAR, box[k + 3] + NEAR)])
        faces = there.any(1).all(0) & (there[0].argmax(0) != there[1].argmax(0))
        row = {"unit": unit, "ring": name, "between": "walls" if walls.mean() >= faces.mean() else "faces", "touches": round(float(max(walls.mean(), faces.mean())), 3)}
        if row["between"] == "walls":
            side, worst = np.unravel_index(far.min(1).argmax(), far.shape[::2])
            row |= {"gap": round(float(far.min(1)[side, worst]), 2), "at": [round(float(c), 1) for c in np.insert((outer, inner)[side][worst], k, middle)]}
        found.append(row)
    return found


# ---------------------------------------------------------------- where does water creep to?
def middles(loops, wide, high):
    """Which cells of a layer have their middle inside these outlines, given in cells."""
    ends = np.zeros((high, wide + 1), np.int32)
    for p in loops:
        p = p - 0.5
        q = np.roll(p, -1, 0)
        up = (p[:, 1] < q[:, 1])[:, None]
        a, b = np.where(up, p, q), np.where(up, q, p)
        first = np.ceil(a[:, 1]).astype(int)
        n = np.ceil(b[:, 1]).astype(int) - first                                        # rows whose middle line each edge crosses
        edge = np.repeat(np.arange(len(p)), n)
        row = first[edge] + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
        x = a[edge, 0] + (row - a[edge, 1]) * (b[edge, 0] - a[edge, 0]) / (b[edge, 1] - a[edge, 1])
        np.add.at(ends, (row, np.clip(np.ceil(x).astype(int), 0, wide)), 1)
    return np.cumsum(ends, 1)[:, :-1] % 2 == 1


def fill(solids, round_it=4):
    """The box round these parts in cells [z, f, x], and some of them round it: each has the number of the part that its middle lies in, 0 for air. Of two the later one counts. And the box's corner."""
    box = np.array([s.bounding_box() for _, s in solids])
    low = box[:, :3].min(0) - round_it * CELL
    wide, deep, high = np.ceil((box[:, 3:].max(0) + round_it * CELL - low) / CELL).astype(int)
    cells = np.zeros((high, deep, wide), np.uint8)
    for i, (_, s) in enumerate(solids):
        for k in range(int((box[i, 2] - low[2]) / CELL), int((box[i, 5] - low[2]) / CELL) + 1):
            loops = [(np.asarray(p) - low[:2]) / CELL for p in s.slice(low[2] + (k + 0.5) * CELL).to_polygons()]
            if loops:
                cells[k][middles(loops, wide, deep)] = i + 1
    return cells, low


def pairs(glued, solids):
    """The numbers of the parts that have glue between them, and how far from both of them it reaches."""
    return [(i, j, reach[0] if reach else GLUE) for a, b, *reach in glued for i, (p, _) in enumerate(solids, 1) for j, (q, _) in enumerate(solids, 1) if i != j and p.startswith(a) and q.startswith(b)]


def halves(axis):
    """What of a volume lies before, and what behind, the borders between cells along this axis."""
    return tuple(slice(None, -1) if k == axis else slice(None) for k in range(3)), tuple(slice(1, None) if k == axis else slice(None) for k in range(3))


def way_in(wet, start):
    """The cells of a shortest way through wet ones from this one to the edge of the box."""
    ok = np.zeros_like(wet)
    ok[1:-1, 1:-1, 1:-1] = wet[1:-1, 1:-1, 1:-1]
    high, deep, wide = ok.shape
    move = np.array([deep * wide, -deep * wide, wide, -wide, 1, -1])
    flat, came = ok.reshape(-1), np.zeros(ok.size, np.uint8)
    first = int(np.ravel_multi_index(start, ok.shape))
    came[first], front = 9, np.array([first])
    while len(front):
        new = []
        for i, d in enumerate(move):
            q = front + d
            q = q[flat[q] & (came[q] == 0)]
            came[q] = i + 1
            new.append(q)
        front = np.concatenate(new)
        at = np.array(np.unravel_index(front, ok.shape))
        out = front[((at == 1) | (at == np.array(ok.shape)[:, None] - 2)).any(0)]
        if len(out):
            way = [int(out[0])]
            while way[-1] != first:
                way.append(int(way[-1] - move[came[way[-1]] - 1]))
            return np.array(np.unravel_index(way, ok.shape)).T
    return []


def flood(path, unit, glued, swells=SWELLS, without=COARSE, sides=True, rubber=RUBBER):
    """One unit in cells, and where in it water gets on by itself: through air and along every joint without rubber or glue. Its parts, the names by number, the cells and
    their corner, which numbers are rubber or glue, between which parts water gets, and where it does. Without sides, rubber only swells to fill what lies between it and a wall."""
    mine, _ = UNITS[unit]
    parts = [q for q in helmet.read_glb(path, pack=True)[1] if not q[2].is_empty() and mine(q[0], q[1], q[2].bounding_box()) and not q[1].startswith(without)]
    parts.sort(key=lambda q: q[1].startswith(rubber) and not q[1].startswith(NOT_RUBBER))                     # rubber last: where it overlaps metal it gives way, and touches
    solids = [(name, s) for _, name, s in parts]
    names = ["air"] + [name for name, _ in solids] + ["glue"]
    N = len(names)
    assert N < 256
    cells, low = fill(solids, max([4] + [round(q[2] / CELL) + 3 for q in glued if len(q) > 2]))        # glue may not close the box itself
    for i, j, reach in pairs(glued, solids):                                            # glue in the air between two parts
        a, b = (np.array(solids[k - 1][1].bounding_box()) for k in (i, j))
        lo, hi = np.maximum(a[:3], b[:3]) - 2 * reach, np.minimum(a[3:], b[3:]) + 2 * reach
        if (hi > lo).all():
            u, v = np.maximum((lo - low) / CELL, 0).astype(int), ((hi - low) / CELL).astype(int)
            part = cells[u[2]:v[2], u[1]:v[1], u[0]:v[0]]
            if (part == i).any() and (part == j).any():
                part[(part == 0) & (ndimage.distance_transform_edt(part != i) * CELL < reach) & (ndimage.distance_transform_edt(part != j) * CELL < reach)] = N - 1
    holds = np.array([n.startswith(rubber + ("glue",)) and not n.startswith(NOT_RUBBER) for n in names])
    near = round(swells / CELL)
    for i in np.flatnonzero(holds[1:-1]) + 1:                                           # rubber gives way into the room beside it
        box = np.array(solids[i - 1][1].bounding_box()).reshape(2, 3)[:, ::-1] - low[::-1]
        part = cells[tuple(slice(max(int(a / CELL) - near - 1, 0), int(b / CELL) + near + 2) for a, b in box.T)]
        more = ndimage.binary_dilation(part == i, iterations=near) & (part == 0)
        part[more if sides else more & ndimage.binary_dilation((part != 0) & (part != i), iterations=near)] = i
    if sides:
        cells[ndimage.binary_dilation(cells == N - 1, iterations=near) & (cells == 0)] = N - 1
    leaks = ~np.eye(N, dtype=bool)                                                      # between which parts water gets
    leaks[holds], leaks[:, holds] = False, False
    for i, j, _ in pairs(glued, solids):
        leaks[i, j] = leaks[j, i] = False
    joint = leaks.copy()
    joint[0], joint[:, 0] = False, False
    wet = cells == 0
    for axis in range(3):
        a, b = halves(axis)
        m = joint[cells[a], cells[b]]
        wet[a] |= m
        wet[b] |= m
    return parts, names, cells, low, holds, leaks, wet


def creep(path, unit, glued):
    """Lets water into one unit. Says whether the electronics stay dry, else the way in, and which parts and joints it has reached, in mm2."""
    parts, names, cells, low, holds, leaks, wet = flood(path, unit, glued)
    N, inside = len(names), UNITS[unit][1]
    rooms = ndimage.label(wet)[0]
    outside = rooms[0, 0, 0]
    u, v = (((np.array(q)[::-1] - low[::-1]) / CELL).astype(int) for q in zip(*inside))
    here = tuple(slice(p, q) for p, q in zip(u, v))
    room = np.bincount(rooms[here][cells[here] == 0]).argmax()                          # the electronics' own
    found = {"dry": bool(room != outside)}
    if room == outside:
        at = np.argwhere((rooms[here] == room) & (cells[here] == 0))
        said = []
        for q in way_in(wet, tuple(at[len(at) // 2] + u)):
            near = np.unique(cells[tuple(slice(c - 1, c + 2) for c in q)])
            words = "air" if cells[tuple(q)] == 0 else " | ".join(names[i] for i in near if i)
            if not said or said[-1][0] != words:
                said.append((words, [round(float(c), 1) for c in (q[::-1] + 0.5) * CELL + low]))
        found["way in"] = said
    out = rooms == outside
    del rooms, wet
    area = np.zeros(N * N, np.int64)
    for axis in range(3):
        a, b = halves(axis)
        p, q = cells[a], cells[b]
        m = leaks[p, q] & np.where(p == 0, out[a], np.where(q == 0, out[b], out[a] & out[b]))
        area += np.bincount(np.minimum(p[m], q[m]).astype(int) * N + np.maximum(p[m], q[m]), minlength=N * N)
    area = (area.reshape(N, N) * CELL ** 2).round(0).astype(int)
    found["washes"] = {}                                                               # the largest first; equal ones by name, so that the record stays the same
    for size, name in sorted((-int(size), name) for size, name in zip(area[0], names) if size):
        found["washes"][name] = found["washes"].get(name, 0) - size
    found["creeps between"] = [[a, b, -size] for size, a, b in sorted((-int(area[i, j]), names[i], names[j]) for i, j in np.argwhere(area) if i)]
    # screws and pins, those of the head that hold the pods only once
    found["screws and pins"] = sum(bool(re.search(r"screw\b|pin\b", name, re.I)) and (unit != "Eyepiece" or u != "head") and bool(area[1:, i].any() or area[i, 1:].any())
                                   for i, (u, name, _) in enumerate(parts, 1))
    return found


# ---------------------------------------------------------------- the picture
def draw(both):
    """The two rings that didn't touch all the way round, cut through along the ring: in the version before, and the same places today."""
    INK, SOFTER, METAL, OTHER, REST, MISSED = "#191919", "#666666", "#c7ccd3", "#a9cbf3", "#eeeeee", "#f47230"
    wide, high, gap, out = 470, 236, 100, []
    # the ring, what it seals against, what carries it; the place; the middle of the view and px for one millimetre; the names in the picture and where they stand
    views = (("O-ring 66 x 1, rear cover", "Sensor housing", "Rear cover", "Rear cover, a corner of the opening", (-39.6, -10.9), 47,
              (("housing", -44.3, -13.3, INK), ("cover", -36.6, -11.85, INK), ("O-ring", -36.6, -12.62, "#ffffff"))),
             ("O-ring 12 x 1, socket chamber", "Mount bridge", "Socket chamber cap", "Mount bridge, the battery socket's chamber", (0, 36.6), 25,
              (("bridge", -0.75, 32.9, INK), ("cap", -0.5, 35.35, INK), ("O-ring", -0.8, 34.37, "#ffffff"))))

    def text(x, y, words, ink=INK, more=""):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}"{more}>{words}</text>')

    for column, (when, solids, words) in enumerate(both):
        parts = {}
        for unit, name, solid in solids:
            if unit == "head":
                parts.setdefault(name, solid)
        for row, (ring, wall, cover, title, (cx, cz), scale, names) in enumerate(views):
            left, top = 12 + column * (wide + 26), 40 + row * (high + gap)
            box = parts[ring].bounding_box()
            at = (box[1] + box[4]) / 2
            frame = manifold3d.CrossSection.square((wide / scale, high / scale), True).translate((cx, cz))

            def shape(section, ink):
                path = "".join("M" + "L".join(f"{left + wide / 2 + (x - cx) * scale:.1f} {top + high / 2 - (z - cz) * scale:.1f}" for x, z in p) + "Z" for p in (section ^ frame).to_polygons())
                if path:
                    out.append(f'<path d="{path}" fill="{ink}" fill-rule="evenodd" stroke="#ffffff" stroke-width="0.8"/>')

            text(left, top - 14, f"{title}: {when}", more=' font-weight="bold"')
            cuts = {name: outlines(solid, 1, at) for name, solid in parts.items() if not solid.is_empty() and solid.bounding_box()[1] < at < solid.bounding_box()[4]}
            for name in sorted(cuts, key=lambda name: (name == cover) + 2 * (name == wall)):
                if cuts[name] and name != ring:
                    shape(manifold3d.CrossSection(cuts[name]), {wall: METAL, cover: OTHER}.get(name, REST))
            around = max(cuts[ring], key=lambda p: np.ptp(p[:, 0]))
            hole = min((p for p in cuts[wall] if (p.min(0) < around.min(0)).all() and (p.max(0) > around.max(0)).all()), key=lambda p: np.ptp(p[:, 0]))
            shape((manifold3d.CrossSection([hole[::-1]]) - manifold3d.CrossSection([around])).offset(-0.04).offset(0.04), MISSED)
            shape(manifold3d.CrossSection(cuts[ring]), INK)
            for name, x, z, ink in names:
                text(left + wide / 2 + (x - cx) * scale, top + high / 2 - (z - cz) * scale, name, ink)
            out.append(f'<rect x="{left}" y="{top}" width="{wide}" height="{high}" fill="none" stroke="#dddddd"/>')
            for k, line in enumerate(words[row]):
                text(left, top + high + 22 + 19 * k, line, SOFTER)
    (ROOT / "docs/assets/img/rings-all-round.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * wide + 50} {40 + 2 * high + gap + 50}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def main(*args):
    path = pathlib.Path(args[-1]) if args and args[-1].endswith(".glb") else ROOT / "docs/viewer/goggle.glb"
    when = BEFORE if args[:1] == ("--before",) else NOW
    record = HERE / "water.json"
    found = json.loads(record.read_text()) if record.exists() else {}
    with concurrent.futures.ProcessPoolExecutor(3, multiprocessing.get_context("spawn")) as pool:           # manifold3d hangs in a forked process
        units = {} if "--rings" in args else {unit: pool.submit(creep, path, unit, GLUED if when == NOW else GLUED[:-len(LOOSE)]) for unit in UNITS}
        found[when] = {"rings": rings(helmet.read_glb(path, pack=True)[1])}
        for row in found[when]["rings"]:
            print(f"{row['unit']:12} {row['ring']:34} between two {row['between']}, touches on {100 * row['touches']:5.1f} % of its length"
                  + (f", {row['gap']} mm from metal at {row['at']}" if row["touches"] < 0.995 else ""), flush=True)
        for unit, job in units.items():
            q = found[when][unit] = job.result()
            print(f"{unit}: {'the electronics stay dry' if q['dry'] else 'WATER GETS TO THE ELECTRONICS'}")
            for words, at in q.get("way in", []):
                print(f"    x {at[0]:.1f} f {at[1]:.1f} z {at[2]:.1f}  {words}")
            print(f"    and to {q['screws and pins']} screws and pins")
            for a, b, size in q["creeps between"]:
                print(f"    {size:5d} mm2 between {a} and {b}")
    if units:
        record.write_text(json.dumps({version: found[version] for version in (BEFORE, NOW) if version in found}, indent=1) + "\n", encoding="utf-8")
    if when == BEFORE:
        draw(((BEFORE, helmet.read_glb(path)[1],
               (("Orange: the camera bays' sharper corners cut 0.4 mm into the wall,", "and the ring has nothing to press on. All four corners are like this."),
                ("Orange: the slot for the battery's wires comes up under the ring.", "It has no wall there on a fifth of its length."))),
              (NOW, helmet.read_glb(ROOT / "docs/viewer/goggle.glb")[1],
               (("One corner for the bay and for the seal.", "The ring touches all the way round."),
                ("The slot ends before the ring.", "The ring touches all the way round.")))))


if __name__ == "__main__":
    main(*sys.argv[1:])

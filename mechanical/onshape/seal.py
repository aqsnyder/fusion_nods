#!/usr/bin/env python3
"""Look for ways water can get into the goggle's housings (MEC-5): openings wider than a limit, from outside to the electronics.

    python3 mechanical/onshape/seal.py head 0.6        # or pod, pack; the limit is in mm, not below 0.5

Every part is drawn into 0.2 mm cells. A ball of the limit's size then tries to roll from outside to a point next to
the boards. Each way in that it finds is listed at its narrowest place and plugged, until there are none left.
The joints between machined parts are thinner than this can see: an O-ring closes each of them.
Needs manifold3d, numpy, scipy and Pillow.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import calls
import layout
import model

CELL = 0.2
V = layout.evaluate()
# where the electronics are, in the unit's own frame: x, f (ahead of the eyes; from the helmet for the pack), z, each from and to
INSIDE = {"head": ((-40, 40), (V["rear"] + 20, V["rear"] + 38), (V["chin_z"] + 3.6, V["chin_z"] + 5.6)), "pod": ((-14, 14), (43, 48), (-14, 12)), "pack": ((-15, 15), (11, 17), (-24, -14))}


def parts(key):
    """The unit's solids in its own frame, with the parts of other units that close its openings."""
    call = calls.session()
    els, v = model.elements(call), layout.evaluate()
    out = model.solids(call, els, key)
    if key == "head":
        out += [(n, s.translate((side * v["cam_x"], 0, v["cam_z"]))) for side in (1, -1) for n, s in model.solids(call, els, "camera")]
    if key == "pod":            # the left pod's cable seal and plug are drawn with the sensor head
        out += [(n, s.translate((-v["ipd"] / 2, 0, 0))) for n, s in model.solids(call, els, "head")
                if n.startswith(("Pod cable", "Pod plug", "Eye-spacing pin")) and s.bounding_box()[0] > 0]
    return out


def middles(loops, lo, nx, ny):
    """Which cells of a layer have their middle inside the loops."""
    ends = np.zeros((ny, nx + 1), np.int32)
    for p in loops:
        p = (p - lo[:2]) / CELL - 0.5                       # now the middles are whole numbers
        q = np.roll(p, -1, 0)
        up = (p[:, 1] < q[:, 1])[:, None]
        a, b = np.where(up, p, q), np.where(up, q, p)       # each edge, its lower end first
        first = np.ceil(a[:, 1]).astype(int)
        n = np.ceil(b[:, 1]).astype(int) - first            # the rows of middles that it crosses
        e = np.repeat(np.arange(len(p)), n)
        row = first[e] + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
        x = a[e, 0] + (row - a[e, 1]) * (b[e, 0] - a[e, 0]) / (b[e, 1] - a[e, 1])
        np.add.at(ends, (row, np.ceil(x).astype(int)), 1)
    return np.cumsum(ends, 1)[:, :-1] % 2 == 1


def fill(solids, numbers=None, exact=False):
    """Number of the part in each cell, 0 for air, with a margin of air; and the place of cell 0. The numbers count from 1, if they aren't given.
    Cells that a part's edge only crosses are filled too, and where two parts touch the later one gets them. With exact a cell belongs to the
    part that its middle is in, so the order of the parts doesn't matter."""
    box = np.array([s.bounding_box() for _, s in solids])
    lo, hi = box[:, :3].min(0) - 1.5, box[:, 3:].max(0) + 1.5
    nx, ny, nz = np.ceil((hi - lo) / CELL).astype(int)
    cells = np.zeros((nz, ny, nx), np.uint8)
    for i, (_, s) in enumerate(solids):
        b = s.bounding_box()
        for k in range(max(0, int((b[2] - lo[2]) / CELL)), min(nz, int((b[5] - lo[2]) / CELL) + 1)):
            loops = [np.asarray(p) for p in s.slice(lo[2] + (k + 0.5) * CELL).to_polygons()]
            if exact:
                cells[k][middles(loops, lo, nx, ny)] = numbers[i] if numbers else i % 255 + 1
                continue
            picture = Image.new("1", (nx, ny), 0)
            draw = ImageDraw.Draw(picture)
            area = [np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) for p in loops]
            for j in sorted(range(len(loops)), key=lambda j: -abs(area[j])):
                if len(loops[j]) > 2:
                    draw.polygon([tuple(q) for q in (loops[j] - lo[:2]) / CELL - 0.5], fill=int(area[j] > 0))
            cells[k][np.asarray(picture)] = numbers[i] if numbers else i % 255 + 1
    return cells, lo


def path(ok, start):
    """Cells of a shortest way through ok from start to the edge of the volume."""
    step = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])
    came = np.zeros(ok.shape, np.uint8)
    came[start] = 9
    front = np.array([start])
    while len(front):
        new = []
        for i, d in enumerate(step):
            q = front + d
            q = q[((q >= 0) & (q < ok.shape)).all(1)]
            q = np.unique(q[ok[tuple(q.T)] & (came[tuple(q.T)] == 0)], axis=0)
            came[tuple(q.T)] = i + 1
            new.append(q)
        front = np.concatenate(new)
        edge = front[(front == 0).any(1)]
        if len(edge):
            way = [tuple(edge[0])]
            while way[-1] != start:
                way.append(tuple(np.array(way[-1]) - step[came[way[-1]] - 1]))
            return way[::-1]
    return []


def main(key="head", limit=0.6):
    solids = parts(key)
    cells, lo = fill(solids)
    air = ndimage.distance_transform_edt(cells == 0).astype(np.float32) * CELL       # distance to the nearest part
    air[0] = air[:, 0] = air[:, :, 0] = 9
    place = lambda q: (np.array(q[::-1]) + 0.5) * CELL + lo
    (x0, x1), (f0, f1), (z0, z1) = INSIDE[key]
    a = ((np.array([z0, -f1, x0]) - lo[::-1]) / CELL).astype(int)
    b = ((np.array([z1, -f0, x1]) - lo[::-1]) / CELL).astype(int)
    room = air[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
    start = tuple(int(c) for c in np.array(np.unravel_index(room.argmax(), room.shape)) + a)
    print("inside point: x {:.1f}, {:.1f} ahead, z {:.1f}, {:.1f} mm from the nearest part".format(*(place(start) * (1, -1, 1)), air[start]))

    def sides(r):
        """The regions a ball of radius r can reach from inside and from outside."""
        region, _ = ndimage.label(air >= r)
        return region, region[start], region[0, 0, 0]

    low, found = float(limit) / 2, 0
    while found < 30:
        region, inner, outer = sides(low)
        if inner != outer:
            break
        r, top = low, 3.0
        while top - r > 0.06:
            mid = (r + top) / 2
            region, inner, outer = sides(mid)
            r, top = (mid, top) if inner == outer and inner else (r, mid)
        region, inner, outer = sides(top)
        way = path(air >= r, start)
        last = max((i for i, q in enumerate(way) if region[q] == inner and inner), default=0)
        first = next((i for i, q in enumerate(way) if i > last and region[q] == outer), len(way) - 1)
        neck = way[(last + first) // 2]
        near = cells[tuple(slice(max(0, c - 8), c + 9) for c in neck)]
        names = {solids[i - 1][0] for i in np.unique(near) if i}
        found += 1
        print("{:.1f} mm wide at x {:.1f}, {:.1f} ahead, z {:.1f}: beside {}".format(2 * r, *(place(neck) * (1, -1, 1)), ", ".join(sorted(names))), flush=True)
        z, y, x = np.ogrid[:air.shape[0], :air.shape[1], :air.shape[2]]
        air[(z - neck[0]) ** 2 + (y - neck[1]) ** 2 + (x - neck[2]) ** 2 < ((r + 0.8) / CELL) ** 2] = 0
    print(f"{found} ways in wider than {limit} mm")
    return found


if __name__ == "__main__":
    sys.exit(1 if main(*sys.argv[1:]) else 0)

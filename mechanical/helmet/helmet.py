#!/usr/bin/env python3
"""The head, the helmet and the mount that the goggle is worn on: docs/viewer/helmet.glb. For looking at, and for checking the room there.

    python3 mechanical/helmet/helmet.py head.stl     # write the file; head.stl: see README.md
    python3 mechanical/helmet/helmet.py --check      # does goggle.glb fit, worn and flipped up, and can the cameras see past the mount?

The head is a measured one. The helmet is not: no maker publishes a drawing of a FAST SF, so its shell is laid over the head with the
maker's thickness and area, and its brim where the manuals tell the wearer to put it. The mount (mount.py) is measured on photographs.
README.md says which number comes from where.

Needs numpy and manifold3d; to write the file also fast-simplification.
"""
import json
import pathlib
import struct
import sys

import numpy as np

import mount

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mechanical/onshape"))
import layout                                               # noqa: E402
OUT, GOGGLE = ROOT / "docs/viewer/helmet.glb", ROOT / "docs/viewer/goggle.glb"

# ---------------------------------------------------------------- numbers, mm. [M] measured on the head model, [V] maker or manual, [E] estimate
PUPIL = (9.0, 85.5)          # height and place of the eyes' pupils in head.stl [M]: 3 mm behind the front of the cornea
EYEBROW = 36.0               # top of the eyebrow in head.stl [M]
BRIM = 13.0                  # brim above the eyebrow [V: half an inch, Army TM 10-8470-204-10; Ops-Core allows 13 to 25 mm]
STANDOFF = 19.0              # head to shell: a 3/4 inch pad [V, the same manual]
SHELL = 5.58                 # thickness of the FAST SF's shell [V]
AREA = 955.0                 # cm2 that a size L shell covers [V]: decides how far down it reaches at the back
FLARE = 2.5                  # the brim turns out by this much [E, from the maker's photo]
CABLE, BEND = 2.4, 20.0      # radius of the battery cable, as in goggle.fs, and the tightest that it may be bent: four times its thickness [E]
FOIL = 60.0, 3.5             # the strip of magnetic foil round it between its first two clips (D-139): how long, and its radius with the silicone tape over it
RUN = (-28, -132), 38, 45     # its way on the shell, on the wearer's right: from and to, in degrees from ahead, and its height above the brim at both
SHROUD = 24.0, 5.7           # the front plate: its lower edge above the brim, and its thickness where it is thinnest [E, from photos of a G24 on a FAST]


# ---------------------------------------------------------------- a smooth skull, and surfaces at a distance from it
class Skull:
    """The head without ears and face, as one smooth function of the direction from its middle."""
    MIDDLE, DEGREE = np.array([0, 35.0, 3.0]), 10

    def __init__(self, points):
        x, y, z = np.abs(points[:, 0]), points[:, 1], points[:, 2]
        ears = (x > 66) & (np.abs(z) < 38) & (y < 33)
        p = points[((y > 30) | (z < -20) & (y > -45)) & ~ears] - self.MIDDLE
        r = np.linalg.norm(p, axis=1)
        a = self.basis(p / r[:, None])
        self.k = np.linalg.solve(a.T @ a + 1e-6 * len(r) * np.eye(a.shape[1]), a.T @ r)
        self.error = float(np.sqrt(np.mean((a @ self.k - r) ** 2)))

    def basis(self, d):
        x, y, z = d.T
        ups = [np.ones_like(y)]
        for _ in range(self.DEGREE):
            ups.append(ups[-1] * y)
        out, ahead = [], np.ones_like(x)
        for a in range(0, self.DEGREE + 1, 2):                   # even in x: both sides alike
            out += [ahead * ups[b] * s for c, s in ((0, 1), (1, z)) for b in range(self.DEGREE + 1 - a - c)]
            ahead = ahead * x * x
        return np.stack(out, 1)

    def skin(self, down, round_):
        """Points on the skull. down: angle from the crown; round_: angle from straight ahead to the wearer's left."""
        d = np.stack([np.sin(down) * np.sin(round_), np.cos(down), np.sin(down) * np.cos(round_)], -1)
        flat = d.reshape(-1, 3)
        return (self.MIDDLE + (self.basis(flat) @ self.k)[:, None] * flat).reshape(d.shape)

    def at(self, down, round_, off):
        """Points at a distance from the skull."""
        h, p = 1e-3, self.skin(down, round_)
        n = np.cross(self.skin(down + h, round_) - self.skin(np.maximum(down - h, 1e-6), round_), self.skin(down, round_ + h) - self.skin(down, round_ - h))
        size = np.linalg.norm(n, axis=-1, keepdims=True)
        n = np.where(size < 1e-9, [0.0, 1.0, 0.0], n / np.maximum(size, 1e-12))
        n = n * np.sign((n * (p - self.MIDDLE)).sum(-1, keepdims=True))
        return p + n * np.asarray(off)[..., None] if np.ndim(off) else p + n * off

    def down_to(self, height, round_, off):
        """The angle from the crown at which the surface at that distance has come down to a height."""
        low, high = np.full(np.shape(round_), 0.02), np.full(np.shape(round_), 2.4)
        for _ in range(40):
            mid = (low + high) / 2
            above = self.at(mid, round_, off)[..., 1] > height
            low, high = np.where(above, mid, low), np.where(above, high, mid)
        return low


def smooth(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def degrees_from_front(round_):
    return np.abs((np.degrees(round_) + 180) % 360 - 180)


class Shell:
    """The helmet's shell between two surfaces at a distance from the skull, down to its rim."""

    def __init__(self, skull, brim, nape):
        self.skull, self.brim, self.nape = skull, brim, nape

    def rim(self, round_):
        """Height of the rim: level from the brim over the ears, then down to the nape (a high cut)."""
        return self.brim + (self.nape - self.brim) * smooth((degrees_from_front(round_) - 104) / 24)

    def edge(self, round_):
        """The rim as an angle from the crown, and the mm along the shell for each radian there."""
        edge = self.skull.down_to(self.rim(round_), round_, STANDOFF)
        return edge, np.linalg.norm(self.skull.at(edge, round_, STANDOFF) - self.skull.at(edge - 0.01, round_, STANDOFF), axis=-1) / 0.01

    def surface(self, round_, above, off):
        """Points at a distance off outside the shell's inner face, that many mm (along the shell) above its rim."""
        ways, back = np.unique(round_, return_inverse=True)
        edge, per = (v[back].reshape(np.shape(round_)) for v in self.edge(ways))
        front = smooth((85 - degrees_from_front(round_)) / 25) * FLARE * smooth(1 - np.asarray(above) / 14) ** 1.5
        return self.skull.at(np.maximum(edge - above / per, 1e-3), round_, STANDOFF + off + front)

    def sheet(self, off, rows=44, round_=np.radians(np.arange(0, 360, 2.0))):
        """The whole surface as a grid, from the crown to the rim."""
        edge, per = self.edge(round_)
        left = np.linspace(1, 0, rows)[:, None]                 # 1 at the crown, 0 at the rim
        return self.surface(np.broadcast_to(round_, (rows, len(round_))), left * 0.9995 * edge * per, off)

    def by_height(self, round_, height, off):
        """The same by height over the ground instead of the distance from the rim."""
        round_, height = np.broadcast_arrays(round_, height)
        return self.skull.at(self.skull.down_to(height, round_, STANDOFF + off), round_, STANDOFF + off)


def area(grid):
    g = np.concatenate([grid, grid[:, :1]], 1)
    return np.linalg.norm(np.cross(g[1:, 1:] - g[:-1, :-1], g[1:, :-1] - g[:-1, 1:]), axis=-1).sum() / 2 / 100


# ---------------------------------------------------------------- meshes
def closed(rings):
    """A solid from rings of points, each joined to the next and the last to the first (rings: n x m x 3; both directions closed)."""
    n, m = len(rings), len(rings[0])
    p = np.concatenate(rings)
    i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij")
    a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j
    return p, np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])


def slab(front, back):
    """A solid between two equal grids of points, with its four edges closed."""
    n, m = front.shape[:2]
    p = np.concatenate([front.reshape(-1, 3), back.reshape(-1, 3)])
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a, b, c, d = (i * m + j).ravel(), (i * m + j + 1).ravel(), ((i + 1) * m + j + 1).ravel(), ((i + 1) * m + j).ravel()
    t = [np.stack([a, b, c], 1), np.stack([a, c, d], 1), np.stack([a, c, b], 1) + n * m, np.stack([a, d, c], 1) + n * m]
    edge = [k for k in range(m)] + [k * m + m - 1 for k in range(1, n)] + [(n - 1) * m + k for k in range(m - 2, -1, -1)] + [k * m for k in range(n - 2, 0, -1)]
    e, f = np.array(edge), np.roll(edge, -1)
    t += [np.stack([e, e + n * m, f + n * m], 1), np.stack([e, f + n * m, f], 1)]
    return p, np.concatenate(t)


def outward(p, t):
    """Triangles turned so that the solid's volume is positive."""
    v = np.einsum("ij,ij->", p[t[:, 0]], np.cross(p[t[:, 1]], p[t[:, 2]]))
    return p, t if v > 0 else t[:, ::-1]


def normals(p, t, crease=35):
    """Three corners for each triangle, rounded over edges that bend less than crease degrees: (points, normals, triangles)."""
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    size = np.linalg.norm(n, axis=1, keepdims=True)
    keep = size[:, 0] > 1e-9
    t, n, size = t[keep], n[keep], size[keep]
    unit = n / size
    corner, tri = t.ravel(), np.repeat(np.arange(len(t)), 3)
    order = np.argsort(corner, kind="stable")
    start = np.searchsorted(corner[order], np.arange(len(p) + 1))
    out, limit = np.zeros((len(corner), 3)), np.cos(np.radians(crease))
    for v in range(len(p)):
        c = order[start[v]:start[v + 1]]
        near = unit[tri[c]] @ unit[tri[c]].T > limit
        s = near @ n[tri[c]]
        out[c] = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12)
    key = np.c_[corner, np.round(out * 100)].astype(np.int64)
    _, first, index = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return p[corner[first]], out[first], index.reshape(-1, 3)


# ---------------------------------------------------------------- the parts
def read_stl(path):
    raw = pathlib.Path(path).read_bytes()
    count = struct.unpack("<I", raw[80:84])[0]
    if len(raw) != 84 + 50 * count:
        sys.exit(f"{path} is not a binary STL file")
    return np.frombuffer(raw, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84)["v"].astype(float)


def ironed(p, t, rounds=12):
    """The scan's ripples taken out: every corner moved to and fro towards the middle of its neighbours, so that nothing shrinks."""
    e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0)
    many = np.bincount(e.ravel(), minlength=len(p))[:, None]
    for _ in range(rounds):
        for step in (0.5, -0.52):
            s = np.zeros_like(p)
            np.add.at(s, e[:, 0], p[e[:, 1]])
            np.add.at(s, e[:, 1], p[e[:, 0]])
            p = p + step * (s / many - p)
    return p


def head_mesh(corners, floor=-112.0, triangles=14000):
    """The measured head with fewer triangles, cut off at the neck."""
    import fast_simplification
    import manifold3d
    p, t = np.unique(np.round(corners.reshape(-1, 3), 4), axis=0, return_inverse=True)
    t = t.reshape(-1, 3)
    p, t = fast_simplification.simplify(ironed(p, t).astype(np.float32), t.astype(np.int32), target_reduction=1 - triangles / len(t), agg=5)
    m = manifold3d.Mesh(np.asarray(p, np.float32), np.asarray(t, np.uint32))
    m.merge()
    solid = manifold3d.Manifold(m)
    if solid.is_empty():
        sys.exit(f"the head is not a closed solid: {solid.status()}")
    cut = solid.trim_by_plane((0, 1, 0), floor).to_mesh()
    return np.asarray(cut.vert_properties, float)[:, :3], np.asarray(cut.tri_verts, int)


def eye(pupil, r=11.6):
    """An eyeball, its pupil at that place."""
    down, round_ = np.radians(np.linspace(1, 179, 40)), np.radians(np.arange(0, 360, 8.0))
    ball = np.stack([np.stack([np.sin(a) * np.sin(round_), np.full(len(round_), np.cos(a)), np.sin(a) * np.cos(round_)], 1) for a in down])
    return outward(*closed(np.array(pupil) + [0, 0, 3 - r] + r * ball))


def patch(shell, half, low, high, inner, outer, middle=0.0, columns=40, rows=16):
    """A plate that follows the shell. half(v): half its width in degrees, v from 0 at its lower to 1 at its upper edge."""
    v = np.linspace(0, 1, rows)[:, None]
    u = np.linspace(-1, 1, columns)[None]
    round_, height = np.radians(middle + u * half(v)), low + (high - low) * v
    return outward(*slab(shell.by_height(round_, height, outer), shell.by_height(round_, height, inner)))


def bezier(a, way_a, b, way_b, n=40):
    """Points on a smooth curve that leaves a along way_a and arrives at b along way_b; the ways' lengths are how far it holds them."""
    t = np.linspace(0, 1, n)[:, None]
    p = [np.asarray(q, float) for q in (a, np.add(a, way_a), np.subtract(b, way_b), b)]
    return (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]


def length(points):
    return float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum())


def tightest(points):
    """The smallest radius that a cable along these points is bent to."""
    a, b, c = points[:-2], points[1:-1], points[2:]
    sides = np.linalg.norm(b - a, axis=1) * np.linalg.norm(c - b, axis=1) * np.linalg.norm(c - a, axis=1)
    return float((sides / np.maximum(2 * np.linalg.norm(np.cross(b - a, c - a), axis=1), 1e-9)).min())


def springy(points, way_a, way_b, long, rounds=200):
    """The shape that a springy cable of that length takes between two clamps, from a first guess at it: the one with the least bending.

    Each round makes the bending least while every one of the equal steps keeps its length, as far as straight lines can say that. None if the
    cable is too short for it."""
    n, h, p = len(points) - 1, long / (len(points) - 1), points.copy()
    p[1], p[-2] = p[0] + h * np.asarray(way_a), p[-1] - h * np.asarray(way_b)
    second = np.diff(np.eye(n + 1), 2, axis=0)
    stiff, free, step = second.T @ second, np.arange(2, n - 1), np.arange(1, n - 1)
    row = np.arange(len(step))
    for _ in range(rounds):
        d = p[step + 1] - p[step]
        keep = np.zeros((len(step), n + 1, 3))
        keep[row, step + 1], keep[row, step] = d, -d
        keep = keep[:, free].reshape(len(step), -1)
        big = np.block([[np.kron(stiff[np.ix_(free, free)], np.eye(3)), keep.T], [keep, -1e-9 * np.eye(len(step))]])
        move = np.linalg.solve(big, -np.r_[(stiff @ p)[free].ravel(), ((d * d).sum(1) - h * h) / 2])[:3 * len(free)].reshape(-1, 3)
        most = np.abs(move).max()
        p[free] += 0.6 * move * min(1, 3 / most)
        if most < 0.01:
            return p
    return None


def evenly(points, n):
    """The same line with n equal steps."""
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, way[-1], n + 1), way, points[:, k]) for k in range(3)], 1)


def slack(ends, b, way_b):
    """A cable from each of the ends [(place, way)] to the clamp at b, just long enough that it is never bent tighter than BEND: one line for each end."""
    for long in np.arange(5 * np.ceil(max(np.linalg.norm(a - b) for a, _ in ends) / 5) + 5, 400, 5):
        lines, p = [], None
        for a, way_a in ends:
            p = evenly(bezier(a, way_a * 0.45 * long, b, np.multiply(way_b, 0.45 * long), 200), 40) if p is None else p.copy()
            p[0], p[-1] = a, b
            p = springy(p, way_a, way_b, long)
            if p is None or tightest(p) < BEND:
                break
            lines.append(p)
        else:
            return lines, float(long)
    sys.exit("no length of cable is gentle enough")


def tube(points, r, sides=12):
    """A round cable along points."""
    way = np.gradient(points, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side = [np.cross(way[0], [1.0, 0.3, 0.2])]
    for w in way[1:]:
        side.append(side[-1] - w * (side[-1] @ w))              # carried along without a twist
    side = np.array(side) / np.linalg.norm(side, axis=1, keepdims=True)
    turn = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = points[:, None] + r * (np.cos(turn)[None, :, None] * side[:, None] + np.sin(turn)[None, :, None] * np.cross(way, side)[:, None])
    n = len(points)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(sides), indexing="ij"))
    a, b, c, d = i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j
    k = np.arange(sides)
    ends = [np.stack([np.full(sides, n * sides), (k + 1) % sides, k], 1), np.stack([np.full(sides, n * sides + 1), (n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides], 1)]
    return outward(np.concatenate([rings.reshape(-1, 3), points[[0, -1]]]), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1), *ends]))


def solid(manifold):
    """Corners and triangles of a manifold3d solid."""
    m = manifold.to_mesh()
    return np.asarray(m.vert_properties, float)[:, :3], np.asarray(m.tri_verts, int)


class Stand:
    """Where the mount stands on the helmet to hold our goggle's shoe. Lengths along the plate (u) and away from it (n), and in the
    goggle's frame: f ahead of the eyes, z above them."""

    def __init__(self, shell, raised=0.0):
        """raised: the helmet sits that much higher on the head than drawn, the goggle stays at the eyes."""
        self.s, self.c = np.sin(np.radians(mount.LEAN)), np.cos(np.radians(mount.LEAN))
        v = layout.evaluate()
        ahead, up = np.meshgrid(np.radians(np.linspace(-14, 14, 15)), np.arange(shell.brim + 14, shell.brim + 84, 1.0))
        p = self.to_goggle(shell.by_height(ahead, up, SHELL)).reshape(-1, 3) + [0, 0, raised]
        self.front = (p[:, 1] * self.c + p[:, 2] * self.s).max() + SHROUD[1]                   # the flat face the mount's plate lies on
        self.low = (shell.brim - PUPIL[0] + raised + SHROUD[0] - self.front * self.s) / self.c           # lower edge of the front plate's inlay
        n, z = self.front + mount.BACK, v["shoe_z"] + mount.BASE[3] - mount.FACE
        u = (z - n * self.s) / self.c
        self.hinge = np.array([0, n * self.c - u * self.s, z])
        self.height = u - (self.low + 2.5)                  # of the slide, from the middle of its way
        self.slide = v["shoe_centre"] - self.hinge[1] - mount.REACH[0]

    @staticmethod
    def to_goggle(p):
        """From the head model's axes (x left, y up, z ahead) to (x, f, z)."""
        return np.stack([p[..., 0], p[..., 2] - PUPIL[1], p[..., 1] - PUPIL[0]], -1)

    @staticmethod
    def to_head(p):
        return np.stack([p[..., 0], p[..., 2] + PUPIL[0], p[..., 1] + PUPIL[1]], -1)

    def plate(self, p):
        """(x, n, u) to (x, f, z)."""
        return np.stack([p[..., 0], p[..., 1] * self.c - p[..., 2] * self.s, p[..., 1] * self.s + p[..., 2] * self.c], -1)

    def shroud(self, shell):
        """The helmet's front plate: flat in front, on the shell behind, with an ear above and one at each side."""
        import manifold3d as m
        ahead, up = np.meshgrid(np.radians(np.linspace(-70, 70, 57)), np.linspace(shell.brim, shell.brim + 92, 47))
        around = lambda off: m.Manifold.hull_points(self.to_goggle(shell.by_height(ahead, up, SHELL + off)).reshape(-1, 3))
        deep = lambda outline, thick: m.Manifold.extrude(m.CrossSection([outline]), thick).transform(((1, 0, 0, 0), (0, 0, 1, self.front - thick), (0, 1, 0, self.low)))
        stand = lambda q: m.Manifold(m.Mesh(*(lambda p, t: (self.plate(p).astype(np.float32), outward(self.plate(p), t)[1].astype(np.uint32)))(*solid(q))))
        body = stand(deep([(-24, -7), (24, -7), (24, 26), (21.5, 52), (-21.5, 52), (-24, 26)], 40))
        ears = [[(-13, 50), (13, 50), (6, 68), (-6, 68)], [(20, 6), (41, 21), (41, 31), (20, 40)], [(-20, 40), (-41, 31), (-41, 21), (-20, 6)]]
        flange = m.Manifold.batch_boolean([stand(deep(e, 60)) for e in ears], m.OpType.Add) ^ around(3.2)
        p, t = solid(body + flange - around(0.1))
        return outward(self.to_head(p), t)


def cable_end(body, side):
    """Where a cable that ends in the open is cut off, and the way it points there: that one of its two flat ends that lies farthest to a side (x, f, z)."""
    p, t = solid(body)
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) / 2
    size = np.linalg.norm(n, axis=1)
    n, at = n / size[:, None], p[t].mean(1)
    left, ends = np.ones(len(t), bool), []
    for i in np.argsort(-size):
        k = left & (n @ n[i] > 0.9995) & (np.abs((at - at[i]) @ n[i]) < 0.05)
        left[k] = False
        if abs(size[k].sum() / (np.pi * CABLE ** 2) - 1) < 0.08:
            ends.append((np.average(at[k], axis=0, weights=size[k]), np.average(n[k], axis=0, weights=size[k])))
    if len(ends) != 2:
        sys.exit(f"the battery cable has {len(ends)} flat ends, not two")
    at, way = max(ends, key=lambda q: q[0] @ side)
    return at, way / np.linalg.norm(way)


def battery_cable(shell, stand):
    """The cable from the goggle to the pack, on the wearer's right: loose as far as a clip beside the mount's plate, so that the goggle can be turned
    up, then on the shell above the rail, and behind that in a bow, down into the pack's plug, which stands between the pack and the shell."""
    _, goggle = read_glb(GOGGLE, pack=True)
    first, last = (next(b for _, n, b in goggle if n == f"Battery cable, {q} part") for q in ("first", "last"))
    (start, up), (end, out) = cable_end(first, [-1, 0, 0]), cable_end(last, [0, 0, 1])
    unit = lambda q: q / np.linalg.norm(q)
    round_ = np.radians(np.linspace(*RUN[0], 87))
    height = shell.brim + RUN[1] + (RUN[2] - RUN[1]) * smooth((RUN[0][0] - np.degrees(round_)) / 40)
    clips = 2, 43, 84
    way = stand.to_goggle(shell.by_height(round_, height, SHELL + CABLE + 0.2))
    along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]
    beyond = FOIL[0] / 2 - np.abs(along - along[list(clips[:2])].mean())            # how far each point lies inside the strip's ends
    way = stand.to_goggle(shell.by_height(round_, height, SHELL + CABLE + 0.2 + (FOIL[1] - CABLE) * smooth(1 + beyond / 13)))         # the strip lifts it off the shell
    (back,), _ = slack([(way[-1], unit(way[-1] - way[-2]))], end, -out)
    fixed = np.concatenate([way, back[1:]])
    turn = lambda q, d: mount.flipped((q - stand.hinge)[None], d)[0] + stand.hinge
    angles = list(range(0, int(mount.FLIP) + 1, 10))
    lines, long = slack([(turn(start, d), turn(start + up, d) - turn(start, d)) for d in angles], way[0], unit(way[1] - way[0]))
    inside = [b.volume() / (np.pi * CABLE ** 2) for b in (first, last)]
    total = inside[0] + long + length(fixed) + inside[1]
    print(f"battery cable: {total:.0f} mm from the plug to the pack, {long:.0f} mm of it loose at the hinge; bent to {min(map(tightest, [fixed, *lines])):.0f} mm at the tightest")
    return {"fixed": tube(stand.to_head(fixed), CABLE), "foil": tube(stand.to_head(way[beyond >= 0]), FOIL[1]), "loose": tube(stand.to_head(lines[0]), CABLE),
            "about": {"cable": {"pack": round(inside[1], 1), "over": round(length(fixed), 1), "loose": long, "goggle": round(inside[0], 1)}, "loose": {"length": long, "radius": CABLE, "angles": angles, "lines": [np.round(q, 2).ravel().tolist() for q in lines]}}}, \
        [(np.degrees(round_[i]), height[i]) for i in clips]


def parts(stl):
    """[(unit, name, what, points, triangles)] in the head model's own axes, x to the wearer's left, y up, z ahead; and where the mount stands."""
    corners = read_stl(stl)
    skull = Skull(np.unique(np.round(corners.reshape(-1, 3), 3), axis=0))
    brim = EYEBROW + BRIM
    low, high = -80.0, brim
    for _ in range(30):
        nape = (low + high) / 2
        low, high = (nape, high) if area(Shell(skull, brim, nape).sheet(SHELL, rows=40)) > AREA else (low, nape)
    shell = Shell(skull, brim, nape)
    print(f"skull fitted to {skull.error:.2f} mm; brim {brim - PUPIL[0]:.0f} mm above the eyes, nape {nape - PUPIL[0]:.0f} mm")
    round_ = np.radians(np.arange(0, 360, 2.0))
    out = [("wearer", "Head", "head", *head_mesh(corners))]
    for side in (1, -1):                                    # seen only where the head is cut open: they show where the goggle expects the eyes
        out.append(("wearer", "Eye", "eye", *eye([side * 32, *PUPIL])))
    helmet = lambda name, look, p, t: out.append(("helmet", name, look, p, t))
    helmet("Helmet shell", "shell", *outward(*closed(np.concatenate([shell.sheet(SHELL), shell.sheet(0.0)[::-1]]))))
    lip = [(8, SHELL + 1.3), (4, SHELL + 1.3), (0, SHELL + 1.3), (-1.0, SHELL + 0.6), (-1.4, SHELL / 2), (-1.0, -0.6), (0, -1.3), (4, -1.3), (8, -1.3)]
    helmet("Edge trim", "rubber", *outward(*closed(np.stack([shell.surface(round_, a, o) for a, o in lip]))))
    ends = lambda v: 38 - 5 * np.abs(2 * v - 1) ** 4
    for side, name in ((1, "left"), (-1, "right")):
        helmet(f"Accessory rail, {name}", "rail", *patch(shell, ends, brim + 7, brim + 33, SHELL + 0.3, SHELL + 7.5, middle=side * 98))
    helmet("Fit band", "liner", *outward(*closed(np.stack([shell.by_height(round_, np.full(len(round_), h), o) for h, o in
                                                          ((brim + 4, -STANDOFF + 0.4), (brim + 28, -STANDOFF + 0.4), (brim + 28, -STANDOFF + 3), (brim + 4, -STANDOFF + 3))]))))
    wide = lambda degrees: lambda v: degrees * (1 - 0.12 * np.abs(2 * v - 1) ** 3)
    helmet("Pad, front", "liner", *patch(shell, wide(34), brim + 6, brim + 46, -STANDOFF + 3.2, -0.4))
    helmet("Pad, rear", "liner", *patch(shell, wide(36), nape + 14, nape + 66, -STANDOFF + 0.8, -0.4, middle=180))
    crown = np.radians(np.linspace(0.1, 34, 12))
    helmet("Pad, crown", "liner", *outward(*closed(np.stack([skull.at(np.full(len(round_), a), round_, o) for a, o in
                                                            [(a, STANDOFF - 0.4) for a in crown] + [(a, 0.8) for a in crown[::-1]]]))))
    stand = Stand(shell)
    helmet("Front plate", "rail", *stand.shroud(shell))
    for name, body in mount.holder(stand.height):
        p, t = solid(body)
        out.append(("mount", name, "mount", *outward(stand.to_head(stand.hinge + stand.plate(p)), t)))
    for name, body in mount.arm(stand.slide):
        p, t = solid(body)
        out.append(("arm", name, "mount", *outward(stand.to_head(stand.hinge + p), t)))
    cable, clips = battery_cable(shell, stand)
    helmet("Battery cable, over the helmet", "rubber", *cable["fixed"])
    helmet("Magnetic foil on the battery cable", "rubber", *cable["foil"])
    for degrees, height in clips:
        helmet("Cable clip", "mount", *patch(shell, lambda v: 2.4 + 0 * v, height - 6, height + 6, SHELL + 0.1, SHELL + 2 * CABLE + 1.6, middle=degrees, columns=5, rows=5))
    out.append(("cable", "Battery cable, loose at the hinge", "rubber", *cable["loose"]))
    return out, stand, {"reach": {f"{BRIM + r:.0f}": [round(float(q), 1) for q in (s.height, s.slide)] for r in (0, 6, 12) for s in [Stand(shell, r)]}, **cable["about"]}


LOOK = {"head": ((0.84, 0.80, 0.76, 1), 0.0, 0.75), "eye": ((0.93, 0.93, 0.95, 1), 0.0, 0.3), "shell": ((0.60, 0.56, 0.46, 1), 0.0, 0.7), "rubber": ((0.16, 0.16, 0.15, 1), 0.0, 0.8), "rail": ((0.50, 0.47, 0.38, 1), 0.0, 0.6),
        "liner": ((0.22, 0.24, 0.22, 1), 0.0, 0.9), "shroud": ((0.30, 0.30, 0.29, 1), 0.4, 0.5), "mount": ((0.20, 0.21, 0.23, 1), 0.5, 0.45)}


UNITS = {"wearer": "Wearer", "helmet": "Helmet, Ops-Core FAST SF", "mount": "Mount on the helmet, Wilcox G24", "arm": "Mount arm, Wilcox G24", "cable": "Battery cable"}
# what the 3D viewer says about a part that is clicked: by its name, else by its unit
FROM = {"wearer": "NIOSH medium headform by tprestero, NIH 3D 3DPX-015142, CC BY 4.0. Scaled, smoothed and simplified", "Eye": "A ball where the goggle expects the eye",
        "helmet": "Drawn after the maker's data sheet and photographs", "mount": "Drawn after the maker's data sheet and photographs", "arm": "Drawn after the maker's data sheet and photographs",
        "Cable clip": "To choose: hook and loop, for example", "Battery cable, over the helmet": "To choose", "cable": "To choose",
        "Magnetic foil on the battery cable": "TDK Flexield IFF08, three turns, under self-fusing silicone tape"}


def write(stl):
    import export
    glb, nodes = export.Glb(), {}
    found, stand, about = parts(stl)
    glb.doc["scenes"][0]["extras"] = {"hinge": [round(float(v), 2) for v in stand.hinge], "flip": mount.FLIP, "brim": BRIM, **about}
    for unit, name, look, p, t in found:
        if unit not in nodes:
            nodes[unit] = glb.node(UNITS[unit], extras={"unit": unit, "name": UNITS[unit]})
        # from the head's axes to the goggle's: the origin between the pupils, x left, y back, z up
        q, n, k = normals(np.c_[p[:, 0], PUPIL[1] - p[:, 2], p[:, 1] - PUPIL[0]], t)
        about = {"name": name, "from": FROM.get(name, FROM[unit]), **({"number": "FN-314"} if name.startswith("Battery cable") else {"number": "FN-379"} if name.startswith("Magnetic foil") else {})}
        glb.node(name, nodes[unit], glb.mesh(name, [(q, n, k, glb.material(*LOOK[look]), None)]), about)
        print(f"  {name}: {len(k)} triangles")
    glb.save(OUT)
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1e6:.2f} MB")


# ---------------------------------------------------------------- does the goggle fit?
def read_glb(path, pack=False, boards=False):
    """What the file's scene says, and [(unit, name, manifold3d solid)] of its parts in the goggle's axes (x, f, z), without circuit boards.
    With `boards` each piece of a board comes too, as "Board D: J1". Of a unit there are two of, the name starts with the side: "left camera"."""
    import manifold3d as m
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + size]), raw[28 + size:]

    def array(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        wide = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        kind = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        return np.frombuffer(data, kind, a["count"] * wide, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide)

    def meshes(i, move, round_):
        n = doc["nodes"][i]
        move = move + round_ * n.get("translation", [0, 0, 0])
        out = []
        for part in doc["meshes"][n["mesh"]]["primitives"] if "mesh" in n else []:                  # corners joined before they are moved: rounding would join others
            q, index = np.unique(np.round(array(part["attributes"]["POSITION"]) * 1e6).astype(np.int64), axis=0, return_inverse=True)
            out.append((q / 1e6 * round_ + move, index.reshape(-1)[array(part["indices"]).reshape(-1, 3)]))
        return out + [q for c in n.get("children", []) for q in meshes(c, move, round_)]

    out, zero, one = [], np.zeros(3), np.ones(3)
    for i in doc["scenes"][0]["nodes"]:
        unit = doc["nodes"][i]
        for c in unit.get("children", []):
            part = doc["nodes"][c]
            board = part.get("extras", {}).get("board") and part["extras"]["letter"]
            if board and not boards or unit["extras"]["unit"] == "pack" and not pack:
                continue
            where, which = np.array(unit.get("translation", zero)), f"{unit['extras'].get('side') or ''} {unit['extras']['unit']}".strip()
            for piece in part["children"] if board else [c]:
                name = f"Board {board}: {doc['nodes'][piece]['name']}" if board else part.get("extras", {}).get("name", part["name"])
                for p, t in meshes(piece, where, one * ([-1, 1, -1] if "rotation" in unit else 1)):     # the pack looks backwards; nothing else is turned
                    q = p[:, [0, 2, 1]] * 1000                      # to (x, f, z), mm
                    mesh = m.Mesh(q.astype(np.float32), t[:, ::-1].astype(np.uint32))
                    mesh.merge()
                    try:
                        body = m.Manifold(mesh)
                    except m.ManifoldError:                 # not closed: its hull takes at least as much room
                        body = m.Manifold.hull_points(q)
                    out.append((which, name, body))
    return doc["scenes"][0].get("extras", {}), out


def view(x, f, z, across, up, circle, pupil, start, far=100.0):
    """What a camera sees, as a solid. Its pupil, a disc of that radius, stands at (x, f, z); the picture is across x up degrees, without the
    corners outside a circle of that many degrees. From start to far mm ahead of the pupil."""
    import manifold3d as m
    a, b, c = (np.tan(np.radians(q / 2)) for q in (across, up, circle))
    turn = np.radians(np.arange(0, 360, 5))
    reach = np.minimum(np.minimum(a / np.maximum(np.abs(np.cos(turn)), 1e-9), b / np.maximum(np.abs(np.sin(turn)), 1e-9)), c)
    corner = [(s * np.sqrt(max(c * c - b * b, 0)), t * b) for s in (1, -1) for t in (1, -1)] + [(s * a, t * np.sqrt(max(c * c - a * a, 0))) for s in (1, -1) for t in (1, -1)]
    ways = np.array([(r * np.cos(w), r * np.sin(w)) for w, r in zip(turn, reach)] + ([q for q in corner if abs(q[0]) <= a + 1e-9 and abs(q[1]) <= b + 1e-9] if c < np.hypot(a, b) else
                                                                                [(s * a, t * b) for s in (1, -1) for t in (1, -1)]))
    ring = pupil * np.stack([np.cos(turn), np.sin(turn)], 1)
    return m.Manifold.hull_points(np.concatenate([np.stack([x + d * ways[:, None, 0] + ring[None, :, 0], np.full((len(ways), len(ring)), f + d), z + d * ways[:, None, 1] + ring[None, :, 1]], -1).reshape(-1, 3)
                                                  for d in (start, far)]))


def check():
    import manifold3d as m
    v = layout.evaluate()
    about, worn = read_glb(OUT)
    _, goggle = read_glb(GOGGLE)
    goggle = [q for q in goggle if not q[1].startswith("Battery cable")]
    of = lambda unit: [(n, b) for u, n, b in worn if u == unit]
    helmet, head, holder, arm = (of(u) for u in ("helmet", "wearer", "mount", "arm"))
    helmet = [q for q in helmet if not q[0].startswith(("Battery cable", "Cable clip"))]
    shoe = [(n, b) for _, n, b in goggle if n in ("Dovetail mount shoe", "Shoe screw")]
    soft = [(n, b) for _, n, b in goggle if n == "Eyecup"]
    outside = [(n, b) for _, n, b in goggle if n not in ("Dovetail mount shoe", "Shoe screw")]
    bad = 0

    def least(some, others, reach=60.0):
        """The smallest distance between two groups: (mm, part, part); 0 where they meet."""
        best = (reach, "", "")
        for a, p in some:
            for b, q in others:
                d = p.min_gap(q, best[0])
                if d < best[0]:
                    best = (d, a, b)
        return best

    def say(what, got, wanted, note=""):
        nonlocal bad
        good = got[0] >= wanted
        bad += not good
        print(f"  {'ok ' if good else 'NO '} {what}: {got[0]:.1f} mm{note}" + (f" ({got[1]} to {got[2]})" if got[1] else ""))

    def shared(some, others):
        """The volume that two groups have in common, mm3."""
        return sum((p ^ q).volume() for _, p in some for _, q in others if p.min_gap(q, 1.0) == 0)

    def presses(some, others):
        """How far the wearer's face pushes a group forward, mm: so much further ahead it would only just touch."""
        low, high = 0.0, 30.0
        for _ in range(12):
            mid = (low + high) / 2
            low, high = (mid, high) if shared([(n, b.translate((0, mid, 0))) for n, b in some], others) > 0.05 else (low, mid)
        return high

    print("worn")
    say("goggle to helmet", least(outside, helmet), 5)
    say("goggle to head, but for the soft eyecups", least([g for g in outside if g[0] != "Eyecup"], head), 2)
    print(f"      the eyecups are pressed in by up to {presses(soft, head):.1f} mm, {shared(soft, head):.0f} mm3")
    say("goggle to mount, but for the shoe", least(outside, holder + arm), 1)
    stuck = shared(shoe, arm)
    bad += stuck > 1
    print(f"  {'ok ' if stuck <= 1 else 'NO '} shoe in the receiver: {stuck:.1f} mm3 in the way")
    # the longer of the two low-light lenses, 8.45 mm f/1.0 (mechanical/optics/lens.py), has a pupil of 8.4 mm, about 6.5 mm behind its front lens,
    # or the 16 mm wide front lens would cut the corners off [E]. In the corners its own barrel leaves 41 % of the light, by its data sheet: as much
    # as a pupil of 2.7 mm to each side would. That much the goggle's edges have to leave free. It is more than the whole pupil of the shorter lens,
    # which shows the higher picture, 72 x 50 degrees.
    low = lambda s, pupil: view(s * v["cam_x"], v["lens_front"] - 6.5, v["cam_z"], 72, 50.2, 72, pupil, 6.5)
    heat = lambda pupil: view(0, v["boson_rear"] + 40, v["th_z"], 50, 40, 90, pupil, 0.1)
    eyes = {"left low-light camera": (low, 1, 4.2, 2.7, "left camera"), "right low-light camera": (low, -1, 4.2, 2.7, "right camera"), "thermal camera": (None, 0, 7.9, 7.9, "Thermal")}
    print("in the picture")
    for name, (make, s, whole, most, own) in eyes.items():
        wide, near = (make(s, whole), make(s, most)) if make else (heat(whole), heat(most))
        rest = [(n, b) for u, n, b in goggle if u != own and not n.startswith("Thermal")]
        say(f"{name} past the mount", least([(name, wide)], holder + arm), 0.5)
        say(f"{name} past helmet and goggle", least([(name, near)], helmet + rest), 0.01)
    hinge = np.array(about["hinge"])

    def turned(body, degrees):
        """The other way round is the same: the helmet turned down instead of the goggle turned up."""
        c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
        move = lambda q: np.stack([q[:, 0], c * (q[:, 1] - hinge[1]) + s * (q[:, 2] - hinge[2]) + hinge[1], -s * (q[:, 1] - hinge[1]) + c * (q[:, 2] - hinge[2]) + hinge[2]], 1)
        return body.warp_batch(move)

    print(f"flipped up {about['flip']:.0f} degrees")
    worst = (60.0, "", "", 0)
    for degrees in np.arange(5, about["flip"] + 1, 5):
        got = min(least(outside, [(n, turned(b, degrees)) for n, b in helmet + holder]), least([g for g in outside if g[0] != "Eyecup"], [(n, turned(b, degrees)) for n, b in head]))
        worst = min(worst, (*got, degrees))
    say("goggle to helmet, mount and head on the way", worst, 2, f" at {worst[3]:.0f} degrees")
    say("goggle to helmet, mount and head there", least(outside, [(n, turned(b, about["flip"])) for n, b in helmet + holder + head]), 3)
    print("the battery cable's loose end, all the way up")
    loose, worst = about["loose"], (60.0, "", "", 0)
    wire = lambda q: [("Cable", m.Manifold(m.Mesh(*(lambda p, t: (p.astype(np.float32), t.astype(np.uint32)))(*tube(q[4:-4], loose["radius"])))))]
    for degrees, line in zip(loose["angles"], loose["lines"]):
        line = np.reshape(line, (-1, 3))
        worn_line = mount.flipped(line - hinge, -degrees) + hinge                      # as the goggle sees it
        worst = min(worst, (*min(least(wire(line), helmet + holder + head), least(wire(worn_line), outside + arm)), degrees))
    say("cable to everything else", worst, 1, f" at {worst[3]:.0f} degrees")
    first, last = (next(b for _, n, b in read_glb(GOGGLE, pack=True)[1] if n == f"Battery cable, {q} part") for q in ("first", "last"))
    slackened, over = (next(b for _, n, b in worn if n == f"Battery cable, {q}") for q in ("loose at the hinge", "over the helmet"))
    apart = max(slackened.min_gap(first, 60), slackened.min_gap(over, 60), over.min_gap(last, 60))
    bad += apart > 0.1
    print(f"  {'ok ' if apart <= 0.1 else 'NO '} its pieces meet each other, the goggle's end and the pack's: {apart:.2f} mm apart")
    say("cable over the helmet to rails, trim and pack", least([("Cable", over)], [q for q in helmet if q[0].startswith(("Accessory", "Edge"))]
                                                               + [(n, b) for u, n, b in read_glb(GOGGLE, pack=True)[1] if n in ("Battery tray", "Battery lid")]), 0.5)
    pack = [(n, b) for u, n, b in read_glb(GOGGLE, pack=True)[1] if n == "Battery tray"]
    say("battery pack to the shell, for hook and loop", least(pack, helmet), 1)
    print("can the mount hold it there?")
    for brim, (height, slide) in about["reach"].items():
        good = abs(height) <= mount.HEIGHT and -1 <= slide <= mount.REACH[1] - mount.REACH[0]                 # 1 mm short: the eyes are that much further away
        bad += not good
        print(f"  {'ok ' if good else 'NO '} brim {brim} mm above the eyebrow: slide {height:+.1f} mm from its middle (+-{mount.HEIGHT}), receiver {slide:.1f} mm ahead of its rear stop (0 to {mount.REACH[1] - mount.REACH[0]:.0f})")
    print(f"{bad} things don't fit")
    return bad


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--check":
        sys.exit(1 if check() else 0)
    write(sys.argv[1])

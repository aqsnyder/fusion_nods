#!/usr/bin/env python3
"""A goggle to print and try on, before any metal is cut: the STL files in mechanical/try-on/stl/, made from docs/viewer/goggle.glb.

    python3 mechanical/try-on/tryon.py             # write the files, their numbers and docs/viewer/try-on.glb
    python3 mechanical/try-on/tryon.py --check     # are they as old as the model, closed, printable, and the same outside as the goggle?

Few and solid pieces with the goggle's real outside. Two things differ. A hole runs along each low-light camera's line, so that the wearer sees
through it straight ahead. And slots take US nickels, 5.00 g each, until the goggle weighs what the real one will and balances where it will.
What to print, how it goes together and what to find out with it: docs/try-on.md.

Needs numpy and manifold3d, as mechanical/helmet/helmet.py does.
"""
import json
import pathlib
import struct
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "mechanical/helmet"), str(ROOT / "mechanical/onshape"), str(ROOT / "mechanical/aiming")]
import helmet                                               # noqa: E402

GOGGLE, SCENE = ROOT / "docs/viewer/goggle.glb", ROOT / "docs/viewer/try-on.glb"
STL, FACTS, PAGE = HERE / "stl", HERE / "pieces.json", ROOT / "docs/try-on.md"

# ---------------------------------------------------------------- numbers, mm and g. [V] from a maker, [E] estimate
COIN, THICK, GRAMS = 21.21, 1.95, 5.00      # a US nickel [V, usmint.gov]
LOOSE, SPARE = 0.6, 0.4                     # a slot is that much wider than a coin, and that much longer than its stack [E]
PLASTIC, SOFT, STEEL = 1.24e-3, 1.21e-3, 7.85e-3    # g/mm3: PLA, TPU and the rods [V, usual figures]
SPLIT = -14.05                              # head and chin part there: the underside of the camera block
EYES = 32.0                                 # the pods are drawn at 64 mm eye spacing
SEE = (19.0, 6.0), (50.7, 7.5), (92.4, 10.0)        # the hole to look through: its radius, that far ahead of the eye. The last is the window's
CORD = 4.8                                  # stands in for the battery cable, which is as thick
ROD = 3.0                                   # two of them, 100 mm long, take the place of the four eye-spacing pins
WALL = 0.8                                  # nothing is left thinner between two slots [E]: two lines of a 0.4 mm nozzle
SCOPE = 8.0                                 # a USB endoscope for a telephone [V, usual size]
BED = 180.0                                 # the smallest usual printer's bed [V]
LAYER, REACH = 0.2, 3.0                     # without supports no layer goes further beyond the one below [E]: a bridge twice as wide is still easy
HOLLOW = 63.0                               # g, the pack with 15% infill as a slicer has it [V, Bambu Studio: bambu.py]
EACH = 19, 19, 19, 18                       # nickels in its four tubes
HEADS = {(2.5, False): (5.0, 2.1), (3, False): (5.6, 2.4), (2.5, True): (4.7, 1.5)}       # {(thread, countersunk): how wide and high a screw's head is} [V, ISO 7045 and 7046]
RIM = 0.4                                   # the straight edge of a countersunk head
BITE = {2.5: 1.1, 3: 1.3}                   # a screw cuts its own thread into a hole of that radius
SLIP = 0.1                                  # the eyecup's bore is that much wider than what it goes on [E]
HOOKS, GAP, VENT = 0.4, 0.15, 0.7           # the day cap's bead reaches that far behind the eyecup's widest ring; it leaves that much round it, and more in four grooves for the air [E]

m = None                                    # manifold3d, once it is needed


# ---------------------------------------------------------------- shapes, in the goggle's axes: x to the wearer's left, f ahead of the eyes, z up
def fuse(solids):
    return m.Manifold.batch_boolean([s for s in solids if not s.is_empty()], m.OpType.Add)


def box(x0, x1, f0, f1, z0, z1):
    return m.Manifold.cube((x1 - x0, f1 - f0, z1 - z0)).translate((x0, f0, z0))


def upright(x, f, r, z0, z1, r1=None):
    return m.Manifold.cylinder(z1 - z0, r, r if r1 is None else r1, 64).translate((x, f, z0))


def ahead(x, z, r, f0, f1, r1=None):
    return m.Manifold.cylinder(f1 - f0, r, r if r1 is None else r1, 64).transform(((1, 0, 0, x), (0, 0, 1, f0), (0, -1, 0, z)))


def across(f, z, r, x0, x1):
    return m.Manifold.cylinder(x1 - x0, r, r, 64).transform(((0, 0, 1, x0), (1, 0, 0, f), (0, 1, 0, z)))


def along(cable, r, deep):
    """Room for the end of a straight piece of cable: r wide, from its far end that deep back."""
    points = np.asarray(cable.to_mesh().vert_properties)[:, :3].astype(float)
    way = np.linalg.eigh(np.cov(points.T))[1][:, 2]
    way *= np.sign(way[2])                                  # upwards
    end = points.mean(0) + way * ((points - points.mean(0)) @ way).max()
    side = np.cross(way, (0, 1, 0))
    side /= np.linalg.norm(side)
    return m.Manifold.cylinder(deep + 5, r, r, 48).transform(np.c_[side, np.cross(way, side), way, end - deep * way])


def grown(cells, r):
    """The cells of a grid within r cells of one that is set."""
    out, n = cells.copy(), int(r)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            left = r * r - i * i - j * j
            if left < 0:
                continue
            line = cells
            for k in range(1, int(np.sqrt(left)) + 1):
                line = line | np.roll(cells, k, 2) | np.roll(cells, -k, 2)
            out |= np.roll(line, (i, j), (0, 1))
    return out


def filled(solid, gap=5.0, under=1.0, step=0.5):
    """The solid with its inside filled: every hollow that the outside reaches only through openings narrower than gap."""
    low, high = np.array(solid.bounding_box()).reshape(2, 3)
    pad = gap + 2 * step
    axes = [np.arange(a - pad, b + pad + step, step) for a, b in zip(low, high)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    full = np.array(solid.winding_number(grid.reshape(-1, 3))).reshape(grid.shape[:3]) != 0
    room = ~grown(full, gap / 2 / step)                     # where the middle of a ball of that size can be
    out = np.zeros_like(room)
    out[0], out[-1], out[:, 0], out[:, -1], out[:, :, 0], out[:, :, -1] = (True,) * 6
    while True:                                             # as far as the ball gets from the outside
        more = out.copy()
        for axis in range(3):
            for way in (1, -1):
                more |= np.roll(more, way, axis)
        more &= room | out
        if (more == out).all():
            break
        out = more
    inside = ~grown(out, (gap / 2 + under) / step)
    # one slab for every layer of cells, made of the rows in it
    slabs, h = [], step / 2 + 1e-3
    for k in np.flatnonzero(inside.any((0, 1))):
        rows = []
        for i in np.flatnonzero(inside[:, :, k].any(1)):
            edge = np.flatnonzero(np.diff(np.r_[0, inside[i, :, k].astype(np.int8), 0]))
            rows += [[(axes[0][i] - h, axes[1][a] - h), (axes[0][i] + h, axes[1][a] - h), (axes[0][i] + h, axes[1][b - 1] + h), (axes[0][i] - h, axes[1][b - 1] + h)] for a, b in edge.reshape(-1, 2)]
        slabs.append(m.CrossSection(rows).extrude(2 * h).translate((0, 0, axes[2][k] - h)))
    return whole(fuse([solid, *slabs]))


def wider(solid, by=0.3):
    """A round part, that much wider all round. Its axis is the way in which it measures something else than in the two others."""
    low, high = np.array(solid.bounding_box()).reshape(2, 3)
    size, mid = high - low, (low + high) / 2
    more = 1 + 2 * by / size
    more[np.argmax(np.abs(size - np.median(size)))] = 1
    return solid.translate(-mid).scale(more).translate(mid)


def whole(solid):
    """In one, without crumbs and without the hollows that are closed all round."""
    x0, f0, z0, x1, f1, z1 = solid.bounding_box()
    holes = sorted((box(x0 - 1, x1 + 1, f0 - 1, f1 + 1, z0 - 1, z1 + 1) - solid).decompose(), key=lambda s: -s.volume())
    return max(fuse([solid, *holes[1:]]).decompose(), key=lambda s: s.volume())


# ---------------------------------------------------------------- the pieces
def ring_of(cup):
    """An eyecup's outline: where it begins, how wide its rim is there, and its widest ring: radius, from, to."""
    points = np.asarray(cup.to_mesh().vert_properties)[:, :3].astype(float)
    f, r = points[:, 1], np.hypot(points[:, 0] - EYES, points[:, 2])
    wide = f[r > r.max() - 0.01]
    return f.min(), r[f < f.min() + 0.01].max(), r.max(), wide.min(), wide.max()


def day_cap(cup):
    """By day it closes an eyepiece, whose lenses would draw the sun on the screen (D-133). Drawn round the eyecup's own outline: a bead snaps in behind its widest
    ring. Four grooves let the air out and in, else it would push the cap off again, or pull the eyecup off with it. The tab is for a gloved hand, its hole for a cord."""
    start, rim, ring, a, b = ring_of(cup)
    wall, bottom, inside, slope = 1.6, start - 2.1, start - 0.5, np.tan(np.radians(30))
    bead = b + 0.1 + (HOOKS + GAP) / slope                                       # as steep as that it comes off again, and it prints without supports
    end = bead + 0.4 + HOOKS + 0.4
    out = [ahead(EYES, 0, rim + 0.5 + wall / 2, bottom, a, ring + GAP + wall), ahead(EYES, 0, ring + GAP + wall, a, end)]
    low = -ring - 8
    tab = m.Manifold.batch_hull([ahead(EYES, z, 7, bottom, bottom + 1.8) for z in (-12, low)]) + fuse([across(bottom + 1.8, low + d, 0.8, EYES - 6, EYES + 6) for d in (-1, 2)])
    room = [ahead(EYES, 0, rim + 0.5, inside, a, ring + GAP), ahead(EYES, 0, ring + GAP, a - 0.01, b + 0.1), ahead(EYES, 0, ring + GAP, b + 0.09, bead, ring - HOOKS),
            ahead(EYES, 0, ring - HOOKS, bead - 0.01, bead + 0.4), ahead(EYES, 0, ring - HOOKS, bead + 0.39, end + 0.01, ring + 0.4)]
    air = [ahead(EYES + (ring + GAP - VENT) * np.cos(w), (ring + GAP - VENT) * np.sin(w), 2 * VENT, a - 2, end + 1) for w in np.radians((45, 135, 225, 315))]
    return fuse(out + [tab]) - fuse(room + air + [ahead(EYES, low - 4, 1.6, bottom - 1, bottom + 5)])


class Piece:
    """solid: in its place in the goggle. lie: how it lies on the printer's bed. coins: [(middle, axis)] of the nickels that go into it. rods: (f, z) of
    those through it. screws: those that hold it."""

    def __init__(self, solid, lie, copies=1, stuff=PLASTIC, coins=(), supports=False, rods=(), screws=()):
        self.solid, self.lie, self.copies, self.stuff, self.coins, self.supports = solid, np.array(LIE[lie] if isinstance(lie, str) else lie, float), copies, stuff, list(coins), supports
        self.rods, self.screws = rods, screws

    def printed(self):
        """The solid as it lies on the bed. The goggle's axes are left-handed (x left, f ahead, z up), a printer's aren't: so f is turned round first."""
        flat = self.lie @ np.diag([1, -1, 1])
        out = self.solid.transform(np.c_[flat, np.zeros(3)]).simplify(0.01)
        x0, y0, z0, x1, y1, _ = out.bounding_box()
        return out.translate((-(x0 + x1) / 2, -(y0 + y1) / 2, -z0))


class Screw:
    """face: the middle of its head, where the screwdriver goes. way: where it points, along one axis. long: as it is sold, so with the head if it is
    countersunk. into: the piece that it cuts its thread into."""

    def __init__(self, thread, long, face, way, into, sunk=False):
        self.thread, self.sunk, self.face, self.way, self.into = thread, sunk, np.array(face, float), np.array(way, float), into
        self.wide, self.high = HEADS[thread, sunk]
        self.tip = long if sunk else long + self.high
        self.name = f"Screw M{thread:g} x {long}, {'countersunk' if sunk else 'pan head'}"

    def bar(self, r, a, b, r1=None):
        """Round about its axis, from a to b mm below its face."""
        side = np.roll(self.way, 1)
        return m.Manifold.cylinder(b - a, r, r if r1 is None else r1, 48).transform(np.c_[side, np.cross(self.way, side), self.way, self.face + a * self.way])

    def solid(self):
        r = self.wide / 2
        return fuse([self.bar(self.thread / 2, 0, self.tip)] + ([self.bar(r, 0, RIM), self.bar(r, RIM, self.high, self.thread / 2)] if self.sunk else [self.bar(r, 0, self.high)]))


# rows: where the printer's x, y and z point, in x to the left, y back, z up
LIE = {"as worn": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "front down": ((1, 0, 0), (0, 0, -1), (0, 1, 0)), "rear down": ((1, 0, 0), (0, 0, 1), (0, -1, 0)), "right side down": ((0, 0, -1), (0, 1, 0), (1, 0, 0))}


def see(f):
    """Radius of the hole to look through, that far ahead of the eye."""
    return float(np.interp(f, *zip(*SEE)))


def stack(n, middle, axis):
    """n nickels lying on each other along an axis, about that middle."""
    step = np.eye(3)[axis] * THICK
    return [(tuple(np.array(middle, float) + (i - (n - 1) / 2) * step), axis) for i in range(n)]


def coin(middle, axis):
    disc = m.Manifold.cylinder(THICK, COIN / 2, COIN / 2, 48, True)
    return disc.transform(np.c_[np.eye(3)[:, [(axis + 1) % 3, (axis + 2) % 3, axis]], middle])


def pieces(parts=None):
    """{file name: Piece}, from the goggle's own parts."""
    parts = parts or helmet.read_glb(GOGGLE, pack=True)[1]

    def pick(unit, *starts):
        found = [b for u, n, b in parts if u == unit and n.startswith(starts) and not b.is_empty()]
        if not found:
            sys.exit(f"The model has no {unit}: {starts[0]}")
        return found

    def snug(unit, *starts):                                # small round parts, a little wider than they are: so the slits round them are gone
        return [wider(b) for b in pick(unit, *starts)]

    def places(name):                                       # (x, f, top) of screws that stand upright
        return [((q[0] + q[3]) / 2, (q[1] + q[4]) / 2, q[5]) for q in (b.bounding_box() for b in pick("head", name))]

    def sunk(x, f, top, deep, way=1):                       # room for an M2.5 screw with a countersunk head: way 1 comes from above, -1 from below
        hole = [upright(x, f, 1.45, -deep, 0), upright(x, f, 1.45, -1.6, 0, 2.75), upright(x, f, 2.75, -0.01, 12)]
        return [h.scale((1, 1, way)).translate((0, 0, top)) for h in hole] if way == 1 else [h.mirror((0, 0, 1)).translate((0, 0, top)) for h in hole]

    r, bite, out, up, down = (COIN + LOOSE) / 2, BITE[2.5], {}, (0, 0, 1), (0, 0, -1)

    # head and chin: the sensor housing with its covers, windows and keys, cut in two
    cable = [b for b in pick("head", "Pod cable seal") if b.bounding_box()[1] > 60]         # they close the cables' ways in
    x0, f0, _, x1, f1, _ = pick("head", "O-ring 19 x 1, mount bridge")[0].bounding_box()     # inside it the battery's wires go from the bridge into the housing
    seam = pick("head", "Mount bridge")[0].bounding_box()[2]
    block = filled(fuse([box(x0 - 0.5, x1 + 0.5, f0 - 0.5, f1 + 0.5, seam - 4, seam)] + pick("head", "Sensor housing", "Rear cover", "Bottom cover", "Button lid") + cable
                        + snug("head", "Key", "Thermal window", "Flood light window", "Sealing screw", "Screw M1.6")
                        + [b.hull() for b in pick("head", "Spot light barrel") + pick("left camera", "Camera window cap", "Camera nut") + pick("right camera", "Camera window cap", "Camera nut")]))
    spot = pick("head", "Spot light barrel")[0].bounding_box()
    block += m.Manifold.hull_points([((spot[0] + spot[3]) / 2 + s * w, f, spot[2] + z) for s in (1, -1) for w, f, z in ((4, 86, 1.6), (4, spot[4], 1.6), (1.5, spot[4], 0), (1.5, 86, 86 - spot[4]))])      # a rib under it, so that it prints without supports
    ends = [np.array([EYES + (31 - EYES) * f / SEE[2][0], f]) for f in (SEE[1][0], SEE[2][0] + 1)]
    look = [m.Manifold.batch_hull([ahead(s * x, 0, see(f), f, f + 0.01) for x, f in ends]) for s in (1, -1)]
    under = [(s * x, f) for s in (1, -1) for x, f in ((22.6, 70.5), (42.0, 68.5))]          # screws from the chin into the head
    long, middle, floor = 21 * THICK + SPARE, 70.0, -24.2
    over = [(q, z) for name, z in (("Screw M2.5 x 6", 8.6), ("Screw M2.5 x 8", 7.7)) for q in places(name)]       # and from bridge and carrier: down to that height
    big = [(x, f, top - 3) for x, f, top in places("Screw M3 x 8")]          # the carrier's two rear ones, by the seats of their heads: here with pan heads
    back = pick("head", "Mount bridge")[0].bounding_box()[1]       # of its foot. The ridge behind it stays 0.25 mm away, in metal 0.05, and gets no round where it grows out of the top
    head = block.trim_by_plane((0, 0, 1), SPLIT) - fuse(
        look + [box(-20, 20, back - 0.25, f1 + 0.5, seam, seam + 4), box(-long / 2, long / 2, middle - r, middle + r, SPLIT - 1, SPLIT + r), across(middle, SPLIT + r, r, -long / 2, long / 2)]
        + [upright(x, f, bite, SPLIT - 1, SPLIT + 8.6) for x, f in under] + [upright(x, f, bite, z, 15) for (x, f, _), z in over] + [upright(x, f, BITE[3], 7.6, 15) for x, f, _ in big])
    out["head"] = Piece(head, "as worn", coins=stack(21, (0, middle, SPLIT + COIN / 2), 0))
    pockets = [(s * x, 80.5) for x in (11.6, 35.2) for s in (1, -1)]
    chin = block.trim_by_plane((0, 0, -1), -SPLIT) ^ block.slice(SPLIT - 2).extrude(20).translate((0, 0, SPLIT - 18))       # without what the lens hangs down into it
    chin -= fuse([upright(x, f, r, floor, SPLIT + 1) for x, f in pockets] + [h for x, f in under for h in sunk(x, f, block.bounding_box()[2], 13, -1)])
    out["chin"] = Piece(chin, "as worn", coins=[c for x, f in pockets for c in stack(5, (x, f, floor + 2.5 * THICK), 2)],
                        screws=[Screw(2.5, 16, (x, f, block.bounding_box()[2]), up, "head", sunk=True) for x, f in under])

    # what holds it: carrier, bridge, a stand-in for the bought shoe
    rods = rear, front = sorted(((q[1] + q[4]) / 2, (q[2] + q[5]) / 2) for q in (b.bounding_box() for b in pick("head", "Eye-spacing pin")) if q[0] > 0)
    out["carrier"] = Piece(whole(fuse(pick("head", "Pod carrier")) - fuse([across(f, z, ROD / 2 + 0.1, -60, 60) for f, z in rods] + [h for x, f, top in places("Screw M2.5 x 8") for h in (upright(x, f, 1.45, 10, 18), upright(x, f, 3.2, top + 0.3, 30))]
                                                                            + [h for x, f, seat in big for h in (upright(x, f, 1.7, 10, 18), upright(x, f, 3.2, seat, 30))])), "as worn", supports=True,
                           screws=[Screw(2.5, 8, q, down, "head", sunk=True) for q in places("Screw M2.5 x 8")] + [Screw(3, 8, (x, f, seat + HEADS[3, False][1]), down, "head") for x, f, seat in big])
    shoe, plug, hinge = pick("head", "Dovetail mount shoe")[0], fuse(pick("head", "Battery plug")), pick("head", "Shoulder screw")[0].bounding_box()
    seat, axle = shoe.bounding_box()[2], ((hinge[1] + hinge[4]) / 2, (hinge[2] + hinge[5]) / 2)
    nose = (plug.bounding_box()[2] + 12 / 2, 2.95)          # the plug's axis stands 6 mm above its lowest point; its nose is 5.9 mm thick
    face = pick("head", "Battery socket")[0].bounding_box()[1]
    bridge = filled(fuse([box(x0 - 0.5, x1 + 0.5, f0 - 0.5, f1 + 0.5, seam, seam + 1), ahead(0, nose[0], 4.5, face, face + 8)] + pick("head", "Mount bridge", "Ring nut") + snug("head", "Battery socket", "Socket chamber cap")))
    bridge = bridge.trim_by_plane((-1, 0, 0), -15.4) + pick("head", "Mount bridge")[0]       # beyond that is only the eye for the lanyard, and it stays open
    bridge -= fuse([upright(x, f, 1.45, 10, 17) for x, f, _ in places("Screw M2.5 x 6")] + [upright(x, f, bite, seat - 6, seat + 1) for x, f, _ in places("Shoe screw")]
                   + [across(*axle, BITE[3], s, s + 8) for s in (-18, 10)] + [ahead(0, nose[0], nose[1] + 0.15, 80, 93)])
    out["bridge"] = Piece(bridge, "right side down", supports=True, screws=[Screw(2.5, 6, q, down, "head") for q in places("Screw M2.5 x 6")])
    base = shoe.trim_by_plane((0, 0, -1), -places("Shoe screw")[0][2]).hull()               # the bought shoe has flat rooms for its own low heads: here they are for countersunk ones
    shoe = fuse([shoe] + [upright(x, f, 3.0, seat + 1.5, top) ^ base for x, f, top in places("Shoe screw")]) - fuse([h for x, f, top in places("Shoe screw") for h in sunk(x, f, top, 8)])
    out["shoe"] = Piece(shoe, "as worn", supports=True, screws=[Screw(2.5, 8, q, down, "bridge", sunk=True) for q in places("Shoe screw")])
    out["plug"] = Piece(whole(plug + ahead(0, nose[0], 5, 72, 78)) - along(pick("head", "Battery cable, first part")[0], CORD / 2 + 0.15, 9), "rear down", supports=True)      # its two parts only touch

    # one pod, for both sides
    body, drag = pick("left pod", "Pod body")[0], pick("left pod", "Set screw")[0].bounding_box()
    ear = body ^ box(EYES - 9, EYES + 9, rear[0] - ROD, 60, front[1] - 1, 40)                # the lug that the pins go through, without the cuts in it
    boss = body ^ box(EYES - 3, EYES + 3, 0, rear[0], rear[1] - 2, 40)                       # and what holds the set screw
    pod = filled(fuse(pick("left pod", "Pod body", "Pod cover", "Lens cell") + snug("left pod", "Cover glass", "Eyepiece front ring", "Screw M1.6 x 3") + [ear.hull(), boss.hull()]))
    lug = 9.0
    rib = m.Manifold.hull_points([(EYES + s * lug, f, z) for s in (1, -1) for f, z in ((34, 15), (34, 25.9), (37, 25.9), (50.7, 15.6), (50.7, 15))])      # so that the lug prints without supports
    slots = [(z, (box(EYES - r, EYES + r, 39.4, 52, z, z + 3 * THICK + 0.35) + upright(EYES, 39.4, r, z, z + 3 * THICK + 0.35))) for z in (-15.0, 8.5)]
    hole = m.Manifold.batch_hull([ahead(EYES, 0, see(f), f, f + 0.01) for f in (17.0, 51.0)])
    out["pod"] = Piece(pod + rib - fuse([hole, ahead(EYES, (drag[2] + drag[5]) / 2, bite, drag[1] - 1, rear[0])] + [s for _, s in slots] + [across(f, z, ROD / 2 + 0.15, 0, 60) for f, z in rods]), "front down", 2,
                       coins=[c for z, _ in slots for c in stack(3, (EYES, 39.4, z + 0.15 + 1.5 * THICK), 2)], rods=rods,
                       screws=[Screw(2.5, 6, (EYES, rear[0] - ROD / 2 - 6 - HEADS[2.5, False][1], (drag[2] + drag[5]) / 2), (0, 1, 0), "pod")])       # its tip presses on the rod
    # the real eyecup is squeezed on the lens cell, and its soft lip slides on the pod behind it. This one has a straight bore as wide as that lip, and slips on
    cup, cell = pick("left pod", "Eyecup")[0], pick("left pod", "Lens cell")[0].bounding_box()[1]
    points = np.asarray(cup.to_mesh().vert_properties)[:, :3].astype(float)
    f, r = points[:, 1], np.hypot(points[:, 0] - EYES, points[:, 2])
    end, lip, sleeve = f.max(), r[f > f.max() - 1].min(), r[f > cell + 1].max()
    out["pod"].solid -= ahead(EYES, 0, sleeve + SLIP, cell - 1, end + SLIP) - ahead(EYES, 0, lip - SLIP, cell - 2, end + 1)
    out["eyecup"] = Piece(cup + (ahead(EYES, 0, lip + 1, cell, end - 1) - ahead(EYES, 0, lip, cell - 1, end)), "front down", 2, SOFT)
    out["day-cap"] = Piece(day_cap(out["eyecup"].solid), "rear down", 2, SOFT)

    # both flaps are printed parts of the real goggle too. Here their barrel reaches to the bridge, where the spring would be, and its bore is for an
    # M3 screw instead of a shoulder screw. They lie on the disc
    for name, start in (("flap-hole", "Lens flap with"), ("flap-near", "Lens flap for")):
        flap = pick("head", start)[0]
        mesh = flap.to_mesh()
        a, b, c = np.asarray(mesh.vert_properties)[:, :3][np.asarray(mesh.tri_verts)].transpose(1, 0, 2)
        n = np.cross(b - a, c - a)
        n = n[n[:, 2] < -0.97 * np.linalg.norm(n, axis=1)]
        s, c = np.array([n[:, 1].sum(), -n[:, 2].sum()]) / np.hypot(n[:, 1].sum(), n[:, 2].sum())         # it leans that much towards the front
        side = np.sign(sum(flap.bounding_box()[::3]))
        spring = next(q for q in (b.bounding_box() for b in pick("head", "Spring")) if q[0] * side > 0)
        near, far = min(map(abs, spring[::3])), max(map(abs, (flap ^ across(*axle, 2.9, -60, 60)).bounding_box()[::3]))
        flap = fuse([flap, across(*axle, (spring[5] - spring[2]) / 2, *sorted((side * near, side * far)))]) - across(*axle, 1.65, -60, 60)
        out[name] = Piece(flap, ((1, 0, 0), (0, c, -s), (0, s, c)), supports=True, screws=[Screw(3, 25, (side * (far + HEADS[3, False][1]), *axle), (-side, 0, 0), "bridge")])

    # the battery pack: tray and lid in one, with nickels where the cells are
    cells = sorted(((q[0] + q[3]) / 2, (q[1] + q[4]) / 2, q[2]) for q in (b.bounding_box() for b in pick("pack", "Cell")))
    case = filled(fuse(pick("pack", "Battery tray", "Battery lid", "Blow-out plate", "Ring nut") + snug("pack", "Charging cap", "Vent cover", "Umbrella", "Socket chamber cap", "Battery socket", "Screw M2")), step=0.8, under=1.2)
    full = case.slice(cells[0][2] - 5).area()
    case = case.trim_by_plane((0, 0, 1), next(z for z in np.arange(case.bounding_box()[2], cells[0][2], 0.25) if case.slice(z).area() > 0.75 * full))        # flat, to stand on: only a cap and two screws reach lower
    cord = pick("pack", "Ring nut")[0].bounding_box()
    tubes = [upright(x, f, 11.0, z, 100) for x, f, z in cells] + [m.Manifold.batch_hull([upright(x, f, 3, z, 100) for x, f, z in two]) for two in zip(cells, cells[1:])]
    out["pack"] = Piece(case - fuse(tubes + [upright((cord[0] + cord[3]) / 2, (cord[1] + cord[4]) / 2, CORD / 2 + 0.15, 6, 20)]), "as worn", supports=True,
                        coins=[c for n, (x, f, z) in zip(EACH, cells) for c in stack(n, (x, f, z + 35), 2)])      # in the middle of the tubes, where the cells' weight is

    # holds an endoscope in the right window, its lens where the camera's pupil will be
    pupil, x = 84.0, -EYES + (EYES - 31) * 79 / SEE[2][0]     # the hole leans a little: 31 mm from the middle at the window, 32 at the eye
    out["camera-ring"] = Piece(ahead(x, 0, see(pupil - 10) - 0.15, pupil - 10, pupil, see(pupil) - 0.15) - ahead(x, 0, SCOPE / 2 + 0.1, 60, 90) - box(x - 0.5, x + 0.5, 60, 90, 0, 20), "front down")
    return out


# ---------------------------------------------------------------- weight, balance and what one sees
REAL = {"g": 439, "ahead": 66, "up": 5, "pack": 437}        # the goggle with the plug in it: model.py mass, docs/mechanical.md
SCREWS = 10.0, (0.0, 80.0, 12.0)                            # all of them, and about where [E]
APART = "pack", "camera-ring", "day-cap"                    # they don't hang in front of the eyes


def corners(solid):
    mesh = solid.to_mesh()
    return np.asarray(mesh.vert_properties)[:, :3].astype(float)[np.asarray(mesh.tri_verts)].transpose(1, 0, 2)


def middle(solid):
    """Centre of mass."""
    a, b, c = corners(solid)
    v = np.einsum("ij,ij->i", a, np.cross(b, c))
    return ((a + b + c) * v[:, None]).sum(0) / 4 / v.sum()


def grams(piece):
    return piece.solid.volume() * piece.stuff


def rods(all_):
    """The two steel rods through carrier and pods."""
    return [across(f, z, ROD / 2, -50, 50) for f, z in all_["pod"].rods]


def balance(all_, coins, share=1.0):
    """Weight, and how far ahead of the eyes and above them it balances, with that many nickels: they go into the head, then the chin, then the pods.
    share: what part of its solid weight the plastic has."""
    things = [SCREWS] + [(r.volume() * STEEL, middle(r)) for r in rods(all_)] + [(p.copies * grams(p) * share, middle(p.solid)) for n, p in all_.items() if n not in APART]
    for name in ("head", "chin", "pod"):
        for at, _ in all_[name].coins:
            n = min(coins, all_[name].copies)
            coins -= n
            things.append((n * GRAMS, at))
    g = sum(w for w, _ in things)
    return g, *(sum(w * np.asarray(at)[1:] for w, at in things) / g)


def view(all_, spacing=2 * EYES):
    """What an eye sees through the hole on its side, in degrees: to the right, to the left, down and up."""
    eye, out = np.array([spacing / 2, 0, 0]), []
    way = [all_["head"].solid] + [all_[n].solid.translate((spacing / 2 - EYES, 0, 0)) for n in ("pod", "eyecup")]
    for x, z in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        angle = 0.0
        while angle < 30 and not any(p.ray_cast(tuple(eye), tuple(eye + 110 * np.array([x * np.tan(np.radians(angle)), 1, z * np.tan(np.radians(angle))]))) for p in way):
            angle += 0.1
        out.append(round(angle, 1))
    return out


def behind_a_sight():
    """{height of a red dot sight above the rail, in: how the head is held to have the dot in the hole: (nod, lean, turn) in degrees, or None}."""
    import aim
    goggle, _, head = aim.worn()
    gun, cam, edge = aim.rifle(), aim.camera()[0], np.degrees(np.arctan(SEE[2][1] / SEE[2][0]))
    low = [q for q in goggle if q[0].startswith(("Pod", "Eyecup", "Lens cell", "Bottom", "Battery"))]
    out = {}
    for inches in aim.MOUNTS:
        def fits(turn, shift):
            x, f, z = turn @ [0, 1, 0]
            return np.degrees(np.hypot(x, z) / f) < edge and aim.least(low, [(n, aim.moved(b, turn, shift)) for n, _, b in gun], 6)[0] > 2
        out[inches] = aim.easiest(cam, inches * aim.INCH, head, fits)
    return out


def thinnest(solid, few=6000):
    """The wall that all but one in two hundred places have, mm: measured straight through, between faces that are nearly parallel."""
    a, b, c = corners(solid)
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(2 * area, 1e-9)[:, None]
    some = np.random.default_rng(1)
    pick = some.choice(len(area), few, p=area / area.sum())
    u, v = np.sort(some.random((2, few)), 0)
    at = a[pick] * u[:, None] + b[pick] * (v - u)[:, None] + c[pick] * (1 - v)[:, None]
    out = []
    for p, q in zip(at, n[pick]):
        hit = next((h for h in solid.ray_cast(tuple(p - 0.002 * q), tuple(p - 60 * q)) if np.dot(h.normal, q) < -0.9), None)
        if hit:
            out.append(hit.distance * 59.998)
    return float(np.quantile(out, 0.005))


def reach(solid):
    """How far a layer goes at most beyond what the one below holds up, mm, and at which height. solid lies as it is printed."""
    far, at, below = 0.0, 0.0, solid.slice(LAYER / 2)
    for z in np.arange(1.5 * LAYER, solid.bounding_box()[5], LAYER):
        now, d = solid.slice(z), max(far, 2 * LAYER)
        while (now - below.offset(d, m.JoinType.Round)).area() > 0.05:
            d += 0.2
            far, at = d, z
        below = now
    return far, at


# ---------------------------------------------------------------- the files
NAMES = {"head": "Sensor head", "chin": "Chin, below the head", "carrier": "Pod carrier", "bridge": "Mount bridge", "shoe": "Mount shoe", "plug": "Battery plug", "pod": "Pod", "eyecup": "Eyecup", "day-cap": "Cap for an eyepiece by day",
         "flap-hole": "Flap with the 1.5 mm hole", "flap-near": "Flap of the near lens", "pack": "Battery pack", "camera-ring": "Ring for an endoscope"}


def facts(all_):
    """What the page and the master document say about the set."""
    rows = []
    for name, p in all_.items():
        x0, y0, _, x1, y1, z1 = p.printed().bounding_box()
        rows.append({"file": f"{name}.stl", "name": NAMES[name], "copies": p.copies, "of": "TPU" if p.stuff == SOFT else "PLA", "size": [round(v) for v in (x1 - x0, y1 - y0, z1)],
                     "cm3": round(p.solid.volume() / 1000, 1), "g": round(grams(p), 1), "nickels": len(p.coins), "supports": p.supports})
    bare = balance(all_, 0)
    coins = round((REAL["g"] - bare[0]) / GRAMS)
    g, ahead_, up = balance(all_, coins)
    return {"pieces": rows, "goggle": {"without": round(bare[0]), "nickels": coins, "g": round(g), "ahead": round(ahead_), "up": round(up)},
            "pack": {"nickels": len(all_["pack"].coins), "g": round(HOLLOW + len(all_["pack"].coins) * GRAMS), "room": sum(int(75 // THICK) for _ in range(4))},
            "sees": view(all_), "sight": {str(k): v for k, v in behind_a_sight().items()}}


def table(found):
    """The page's table of what to print."""
    out = ["| File | What it is | Copies | On the bed, mm | Solid, g | Supports |", "|---|---|---|---|---|---|"]
    for r in found["pieces"]:
        out.append(f"| `{r['file']}` | {r['name']}{', of TPU' if r['of'] == 'TPU' else ''} | {r['copies']} | {' x '.join(map(str, r['size']))} | {r['g']:.0f}{' each' if r['copies'] > 1 else ''} | {'yes' if r['supports'] else 'no'} |")
    return "\n".join(out)


def write_stl(path, solid, of="try-on set"):
    a, b, c = corners(solid)
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rows = np.zeros(len(a), np.dtype([("v", "<f4", (4, 3)), ("end", "<u2")]))
    rows["v"] = np.stack([n, a, b, c], 1)
    path.write_bytes(f"fusion_nods {of}, {path.stem}, mm".encode().ljust(80) + struct.pack("<I", len(a)) + rows.tobytes())


def read_stl(path):
    """The file as a solid; its status says whether it is closed."""
    rows = np.frombuffer(path.read_bytes()[84:], np.dtype([("v", "<f4", (4, 3)), ("end", "<u2")]))
    points, at = np.unique(rows["v"][:, 1:].reshape(-1, 3), axis=0, return_inverse=True)
    return m.Manifold(m.Mesh(vert_properties=points.astype(np.float32), tri_verts=at.reshape(-1, 3).astype(np.uint32)))


def in_place(all_):
    """(unit, name, look, solid) of the whole set as it is worn: pieces, nickels, rods and screws."""
    coins, out = facts(all_)["goggle"]["nickels"], []
    for name, p in all_.items():
        for k in range(p.copies):
            move = (-2 * EYES * k, 0, 0)
            unit = name if p.copies == 1 else f"{('left', 'right')[k]} {name}"
            out.append((unit, NAMES[name], "soft" if p.stuff == SOFT else "plastic", p.solid.translate(move)))
            out += [(f"{unit} screws", s.name, "steel", s.solid().translate(move)) for s in p.screws]
    for name in ("head", "chin"):
        for at, axis in all_[name].coins[:coins]:
            out.append((f"nickels, {name}", "US nickel", "coin", coin(at, axis)))
        coins -= min(coins, len(all_[name].coins))
    out += [("pack nickels", "US nickel", "coin", coin(at, axis)) for at, axis in all_["pack"].coins[:facts(all_)["pack"]["nickels"]]]
    return out + [("rods", "Steel rod 3 x 100", "steel", r) for r in rods(all_)]


LOOK = {"plastic": ((0.72, 0.75, 0.78, 1), 0.0, 0.7), "soft": ((0.16, 0.17, 0.18, 1), 0.0, 0.9), "coin": ((0.80, 0.78, 0.74, 1), 0.9, 0.35), "steel": ((0.62, 0.64, 0.66, 1), 0.9, 0.3)}


def write():
    import export
    all_ = pieces()
    STL.mkdir(exist_ok=True)
    for name, p in all_.items():
        write_stl(STL / f"{name}.stl", p.printed())
    found = facts(all_)
    FACTS.write_text(json.dumps(found, indent=1) + "\n")
    glb, units = export.Glb(), {}
    for unit, name, look, body in in_place(all_):
        if unit not in units:
            units[unit] = glb.node(unit, extras={"unit": unit, "name": unit})
        p, t = helmet.solid(body.simplify(0.01))
        q, n, k = helmet.normals(np.c_[p[:, 0], -p[:, 1], p[:, 2]], t[:, ::-1])
        lie = {"lie": np.round(all_[unit.split()[-1]].lie, 5).tolist()} if look in ("plastic", "soft") else {}
        glb.node(name, units[unit], glb.mesh(name, [(q, n, k, glb.material(*LOOK[look]), None)]), {"name": name, **lie})
    glb.save(SCENE)
    print(table(found))
    print(json.dumps({k: v for k, v in found.items() if k != "pieces"}, indent=1))
    print(f"{len(all_)} files, {sum(f.stat().st_size for f in STL.iterdir()) / 1e6:.1f} MB; {SCENE.relative_to(ROOT)}: {SCENE.stat().st_size / 1e6:.2f} MB")


# ---------------------------------------------------------------- is it the goggle, can it be printed, does it go together?
SPACINGS = 58.0, 64.0, 72.0
LEFT_OUT = "Battery cable", "Pod cable", "Camera flex", "Board C", "Near lens", "Screw", "Shoulder screw", "Shoe screw", "Eye-spacing pin"     # what one sees of the goggle and not of the set


def outline(solids, way):
    """What a lamp far away would throw on a wall: along x (0), f (1) or z (2)."""
    turn = [((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0)), ((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0)), ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0))][way]
    return m.CrossSection.batch_boolean([s.transform(turn).project() for s in solids], m.OpType.Add)


# in the order in which docs/try-on.md puts it together, and where each piece comes from
ORDER = {"head": None, "chin": (0, 0, -1), "carrier": (0, 0, 1), "pod": (0, -1, 0), "eyecup": (0, -1, 0), "bridge": (0, 0, 1), "flap-hole": (-1, 0, 0), "flap-near": (1, 0, 0), "shoe": (0, 0, 1), "plug": (0, -1, 0)}
DRIVER, HOLDS, SHORT = 4.0, 3.0, 0.5        # how thick a screwdriver is, how far a screw's thread has to hold and how far it has to stay short of its hole's end [E]


def check():
    bad = []

    def say(good, what):
        print(f"{'ok ' if good else 'NO '} {what}")
        if not good:
            bad.append(what)

    all_ = pieces()
    found = facts(all_)
    for name, p in all_.items():
        path, flat = STL / f"{name}.stl", p.printed()
        if not path.exists():
            say(False, f"{path.name} is missing")
            continue
        s, wall = read_stl(path), thinnest(p.solid)
        size = np.ptp(np.reshape(s.bounding_box(), (2, 3)), 0)
        same = abs(s.volume() / flat.volume() - 1) < 1e-3 and np.abs(np.subtract(s.bounding_box(), flat.bounding_box())).max() < 0.05
        say(s.status() == m.Error.NoError and len(s.decompose()) == 1 and same and size.max() < BED and wall > 0.45,
            f"{path.name}: {'closed' if s.status() == m.Error.NoError else 'NOT CLOSED'}, {'as in the model' if same else 'NOT AS IN THE MODEL'}, {size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} mm, walls from {wall:.2f} mm")
        if not p.supports:
            far, z = reach(s)
            say(far <= REACH, f"    prints without supports: no layer goes more than {far:.1f} mm beyond the one below, at {z:.1f} mm height")
    say(FACTS.exists() and json.loads(FACTS.read_text()) == json.loads(json.dumps(found)), f"{FACTS.name} has the numbers of this model")
    say(PAGE.exists() and table(found) in PAGE.read_text(), f"docs/{PAGE.name} has the table of these files")

    # together, for narrow and wide eyes
    still = [(n, all_[n].solid) for n in all_ if n not in ("pod", "eyecup", "day-cap", "pack")] + [("rods", fuse(rods(all_)))]
    for wide in SPACINGS:
        sides = [(f"{side} {n}", all_[n].solid.translate((s * wide / 2 - EYES, 0, 0))) for s, side in ((1, "left"), (-1, "right")) for n in ("pod", "eyecup", "day-cap")]
        crowd = still + sides
        hits = [(a, b, (p ^ q).volume()) for i, (a, p) in enumerate(crowd) for b, q in crowd[i + 1:]]
        hits = [f"{a} and {b} share {v:.1f} mm3" for a, b, v in hits if v > 0.5]
        say(not hits, f"eyes {wide:.0f} mm apart: " + ("; ".join(hits) or "no two pieces in one place"))
    # can it be put together: does each piece get to its place, does each screw hold, and does a screwdriver get to it?
    built = m.Manifold()
    for name, way in ORDER.items():
        p = all_[name]
        both = [p.solid.translate((-2 * EYES * k, 0, 0)) for k in range(p.copies)]
        if way:
            stuck = max((fuse(both).translate(tuple(s * np.array(way))) ^ built).volume() for s in range(1, 41, 3))
            say(stuck < 0.5, f"{name}.stl gets to its place" + (f", but {stuck:.1f} mm3 are in its way" if stuck >= 0.5 else ""))
        built = fuse([built, *both])
        if p.screws:
            free = [max((s.bar(max(s.wide, DRIVER) / 2, -80, 0) ^ built).volume(), (s.bar(0.4 * s.thread, s.high, s.tip + SHORT) ^ built).volume()) for s in p.screws]
            holds = [(s.bar(s.thread / 2, s.high, s.tip) ^ all_[s.into].solid).volume() / np.pi / ((s.thread / 2) ** 2 - BITE[s.thread] ** 2) for s in p.screws]
            say(max(free) < 0.1 and min(holds) >= HOLDS, f"    {len(p.screws) * p.copies} x {p.screws[0].name}: {'free' if max(free) < 0.1 else 'NO'} way for screw and screwdriver, held over {min(holds):.1f} mm in {p.screws[0].into}.stl")
    # does a day cap hold on its eyecup, and does the air get out while it goes on?
    _, _, ring, _, b = ring_of(all_["eyecup"].solid)
    over = all_["day-cap"].solid
    at = np.asarray(over.to_mesh().vert_properties)[:, :3].astype(float)
    r = np.where(at[:, 1] > b, np.hypot(at[:, 0] - EYES, at[:, 2]), np.inf)
    bead, f = r.min(), at[r < r.min() + 0.01, 1].mean()
    air = (ahead(EYES, 0, ring + 1.2, f, f + 0.1) - ahead(EYES, 0, ring, f - 1, f + 1) - over).volume() / 0.1
    say(ring - bead > HOOKS - 0.05 and air > 4, f"day-cap.stl snaps in {ring - bead:.2f} mm behind the eyecup's widest ring, and {air:.1f} mm2 stay open for the air")
    names = [s.name for p in all_.values() for s in p.screws * p.copies]
    lost = [n for n in sorted(set(names)) if f"| {n} | {names.count(n)} |" not in PAGE.read_text()]
    say(not lost, f"docs/{PAGE.name} names all {len(names)} screws" + "".join(f", but not {names.count(n)} x {n}" for n in lost))
    for name, p in all_.items():
        if p.coins:
            deep = (fuse([coin(*c) for c in p.coins]) ^ p.solid).volume()
            say(deep < 0.5, f"{len(p.coins)} nickels have room in {name}.stl")

    # its outline against the goggle's
    goggle = [(n, b) for u, n, b in helmet.read_glb(GOGGLE)[1] if not b.is_empty()]
    worn = [b for unit, _, look, b in in_place(all_) if look in ("plastic", "soft") and unit.split()[-1] not in APART] + [ahead(s * EYES, 0, SEE[2][1] + 1, 60, 61) for s in (1, -1)]       # the holes closed
    for way, name in enumerate(("the side", "the front", "above")):
        mine, real, shown = outline(worn, way), outline([b for _, b in goggle], way), outline([b for n, b in goggle if not n.startswith(LEFT_OUT)], way)
        more, less = mine - real.offset(0.5, m.JoinType.Round), shown - mine.offset(0.5, m.JoinType.Round)
        # the lens hangs 1.75 mm lower than the head's flat underside: that much of it is cut off
        say(more.area() < 3 and less.area() < 9, f"seen from {name} its outline is the goggle's to 0.5 mm, but for {more.area():.1f} mm2 that stand out and {less.area():.1f} that are missing")

    g = found["goggle"]
    say(abs(g["g"] - REAL["g"]) <= GRAMS and abs(g["ahead"] - REAL["ahead"]) <= 3, f"with {g['nickels']} nickels {g['g']} g, balancing {g['ahead']} mm ahead of the eyes and {g['up']} above them; the goggle: {REAL['g']} g, {REAL['ahead']} and {REAL['up']} mm")
    pack = found["pack"]
    say(pack["nickels"] < pack["room"] and abs(pack["g"] - REAL["pack"]) <= GRAMS, f"with {pack['nickels']} nickels the pack weighs {pack['g']} g if it is printed with 15% infill, the real one {REAL['pack']}, and it has room for {pack['room']}")
    say(min(found["sees"]) > 5, "through the hole one sees {} degrees to the right, {} to the left, {} down and {} up".format(*found["sees"]))
    print(f"{len(bad)} things are not right")
    return bad


if __name__ == "__main__":
    import manifold3d as m
    if sys.argv[1:] == ["--check"]:
        sys.exit(1 if check() else 0)
    if sys.argv[1:]:
        sys.exit(__doc__)
    write()

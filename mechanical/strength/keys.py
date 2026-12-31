#!/usr/bin/env python3
"""Do the three buttons click under one finger, and only then, whatever size their parts come in?

    python3 mechanical/strength/keys.py                    # keys.json beside this file; a good minute
    python3 mechanical/strength/keys.py --before OLDER.glb   # the same for the 3D file of the version before. Each draws docs/assets/img/keys.svg with both
    python3 mechanical/strength/keys.py --test             # the calculation against two cases with a known answer

A button is a silicone key in the lid: a cap on a thin web, and under it a plunger that pushes a switch on board F. The plate under the web stops the cap, so that
20 m of water don't crush the switch. Between plunger and switch stand five sizes, each a little larger or smaller than drawn. And the housing is closed for good:
in the cold the air outside pushes the keys in, high up the nitrogen inside pushes them out.

The key's shape and the plate's come from the 3D file. The program calculates the key as rubber that moves far, the same all round its axis, against a plate and a
switch's stem that don't give way. What it counts on stands in README.md.

Needs manifold3d, numpy, scipy and gmsh.
"""
import concurrent.futures
import json
import multiprocessing
import os
import pathlib
import sys

os.environ.setdefault("OMP_NUM_THREADS", "1")                                           # one key a core
import numpy as np  # noqa: E402
from scipy import sparse  # noqa: E402
from scipy.sparse import linalg  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "mechanical/onshape"))
from layout import BEFORE, NOW  # noqa: E402

FINGER = 2.8, 11.0                      # N for a button under one finger: MIL-STD-1472G, 5.1.4.2.1
STEM, WAY = 1.0, 0.25                   # mm: radius of the switch's stem, and how far it goes down (Alps Alpine SKQG)
SNAPS, AFTER = 0.15, 0.6                # mm that the stem is down when the dome under it gives way, and how much of its force is left when it touches: *estimates*
HELD = 4.25                             # mm from the key's axis: further out lid and plate clamp its flange
COLD = 1.4                              # times as stiff below about -35 °C, where silicone begins to crystallise
FILLED = 101.3, 293                     # kPa and K when the housing was closed
NIGHT = FILLED[0] * (1 - 233 / 293)     # kPa by which the air outside is stronger after a night at -40 °C (ENV-1)
WINTER = 104.0 - FILLED[0] * 227 / 293  # and at its goal, -46 °C, when the weather is as cold and clear as it gets
MOUNTAIN = FILLED[0] - 57.2             # kPa by which the nitrogen inside is stronger at 4,572 m (ENV-4)
HOLD = FILLED[0] - 18.8                 # and in an aircraft's hold at 12,192 m
DEEP = 20 * 9.81                        # kPa of 20 m of water (ENV-2)
HARD, GENTLE = 300.0, 0.01              # N/mm³ by which plate and stem push back, and mm in which they begin to
MOST = 1.1 * FINGER[1]                  # N at which a finger gives up
GOGGLES = 200_000                       # made up by chance, every size evenly spread between its limits

# What lies between the plate's upper face, which the key's flange rests on, and the switch's stem: mm as drawn, where the gap is tightest, where it is widest
FRAME = "The opening's frame above the posts of board F"
PARTS = {
    BEFORE: {
        FRAME: (4.70, 4.55, 4.85),
        "Board F": (-1.00, -1.10, -0.90),
        "Solder under the switch": (0.00, -0.05, 0.00),
        "Switch": (-1.50, -1.70, -1.40)},
    NOW: {
        FRAME: (4.70, 4.65, 4.75),
        "Board F": (-1.00, -1.10, -0.90),
        "Solder under the switch": (0.00, -0.05, 0.00),
        "Switch": (-1.50, -1.70, -1.40)},
}
PLUNGER = {BEFORE: 0.15, NOW: 0.10}     # mm that the key's plunger may be shorter or longer than in the 3D file
SWITCH = {BEFORE: ("SKQGAFE010", 0.98), NOW: ("SKQGADE010", 2.55)}      # its force in N; the maker gives no tolerance
SHORE = {BEFORE: 40, NOW: 50}           # A
OTHERS = {"softer rubber": (-5, 1), "harder rubber": (5, 1), "lighter switch": (0, 0.8), "heavier switch": (0, 1.2)}


def modulus(shore):
    """MPa of rubber of that hardness on scale A: *Gent's formula*."""
    return 0.0981 * (56 + 7.62336 * shore) / (0.137505 * (254 - 2.54 * shore))


# ---------------------------------------------------------------- the shapes in the 3D file
def section(solid, y, z, wide=30):
    """Half of a part, cut along the axis at (y, z) that runs across the goggle, as far as wide: (distance from the axis, place along it)."""
    import manifold3d
    half = manifold3d.CrossSection([[(-500, 0), (500, 0), (500, wide), (-500, wide)]])
    return [np.array(q)[:, ::-1] for q in (solid.translate((0, -y, -z)).slice(0.0) ^ half).to_polygons()]


def shapes(path):
    """The key's half section from the flange's lower face on, the plate's hole and recess, and how far the key stands out of the lid."""
    sys.path.insert(0, str(ROOT / "mechanical/helmet"))
    import helmet
    parts = {}
    for _, name, solid in helmet.read_glb(pathlib.Path(path))[1]:
        parts.setdefault(name, solid)                                                   # the first of the three keys
    lo, hi = np.array(parts["Key"].bounding_box()).reshape(2, 3)
    _, y, z = (lo + hi) / 2
    line = max(section(parts["Key"], y, z, HELD + 0.4), key=len)                         # the flange further out is clamped
    flange = line[line[:, 0] > HELD + 0.3][:, 1].min()
    plate = np.concatenate(section(parts["Key plate"], y, z))
    hole = plate[:, 0].min()
    recess = plate[:, 1].max() - plate[plate[:, 0] < hole + 0.01][:, 1].max()
    return {"line": tidy(line - (0, flange)).tolist(), "hole": round(float(hole), 2), "recess": round(float(recess), 2),
            "stands_out": round(float(line[:, 1].max() - np.array(parts["Button lid"].bounding_box())[3]), 2)}


def tidy(line, least=0.004):
    """An outline from the plunger's end round to the cap's top, without corners that turn by next to nothing."""
    line = np.roll(line, -int(np.argmin(line[:, 1] + 100 * (line[:, 0] > 1e-6))), 0)
    if line[1, 0] < 1e-6:
        line = np.roll(line[::-1], 1, 0)
    keep, stack = {0, len(line) - 1}, [(0, len(line) - 1)]
    while stack:
        a, b = stack.pop()
        way = line[b] - line[a]
        off = np.abs(way[0] * (line[a:b + 1, 1] - line[a, 1]) - way[1] * (line[a:b + 1, 0] - line[a, 0])) / (np.hypot(*way) or 1)
        k = a + int(np.argmax(off))
        if off[k - a] > least:
            keep.add(k)
            stack += [(a, k), (k, b)]
    return line[sorted(keep)]


# ---------------------------------------------------------------- rubber that moves far
def curved(s):
    """A triangle with six nodes at the places s: its six functions, and how they change along its two sides."""
    a, b = s.T
    c, o = 1 - a - b, 0 * a
    value = np.stack([c * (2 * c - 1), a * (2 * a - 1), b * (2 * b - 1), 4 * c * a, 4 * a * b, 4 * b * c], 1)
    return value, np.stack([np.stack([1 - 4 * c, 4 * a - 1, o, 4 * (c - a), 4 * b, -4 * b], 1), np.stack([1 - 4 * c, o, 4 * b - 1, -4 * a, 4 * a, 4 * (c - b)], 1)], 2)


def mesh(line, size):
    """Triangles in a half section, and the three nodes of every side of its outline. size(r, z) says how long a side may be there."""
    import gmsh
    gmsh.initialize(["", "-v", "0"], interruptible=False)
    geo = gmsh.model.geo
    points = [geo.addPoint(r, z, 0, size(r, z)) for r, z in line]
    geo.addPlaneSurface([geo.addCurveLoop([geo.addLine(p, q) for p, q in zip(points, points[1:] + points[:1])])])
    geo.synchronize()
    gmsh.model.mesh.generate(2)
    gmsh.model.mesh.setOrder(2)
    tags, places, _ = gmsh.model.mesh.getNodes()
    inner = np.concatenate(gmsh.model.mesh.getElements(2)[2]).reshape(-1, 6)
    outer = np.concatenate(gmsh.model.mesh.getElements(1)[2]).reshape(-1, 3)
    gmsh.finalize()
    used, inner = np.unique(inner, return_inverse=True)
    where = np.zeros(int(tags.max()) + 1, int)
    where[tags.astype(int)] = np.arange(len(tags))
    return places.reshape(-1, 3)[where[used.astype(int)]][:, :2], inner.reshape(-1, 6), np.searchsorted(used, outer)


class Rubber:
    """A body the same all round its axis, of rubber that keeps its volume nearly: *a neo-Hookean solid*. mm, N, MPa."""

    def __init__(self, line, stiffness, size, held):
        self.at, self.inner, self.outer = mesh(line, size)
        self.shear, self.bulk = stiffness / 2 / (1 + 0.49), stiffness / 3 / (1 - 2 * 0.49)
        n, value, change = len(self.inner), *curved(np.array([[1, 1], [4, 1], [1, 4]]) / 6)
        corners = self.at[self.inner]
        to = np.einsum("eni,qnj->eqij", corners, change)
        slope, r = np.einsum("qnj,eqji->eqni", change, np.linalg.inv(to)), np.einsum("qn,en->eq", value, corners[..., 0])
        self.volume = 2 * np.pi * r * np.linalg.det(to) / 6
        self.strain = np.zeros((n, 3, 5, 12))                                           # from the 12 movements to how much each place is stretched: rr rz zr zz, and round
        for k in (0, 1):
            self.strain[:, :, k, 0::2] = self.strain[:, :, 2 + k, 1::2] = slope[..., k]
        self.strain[:, :, 4, 0::2] = value[None] / r[..., None]
        self.moves = np.stack([2 * self.inner, 2 * self.inner + 1], 2).reshape(n, 12)
        self.rows, self.columns = np.repeat(self.moves, 12, 1).ravel(), np.tile(self.moves, (1, 12)).ravel()
        fast, axis = np.flatnonzero(held(*self.at.T)), np.flatnonzero(self.at[:, 0] < 1e-6)
        self.count = self.at.size
        self.free = np.setdiff1d(np.arange(self.count), np.concatenate([2 * fast, 2 * fast + 1, 2 * axis]))
        s, weight = np.array([-1, 0, 1]) * np.sqrt(0.6), np.array([5, 8, 5]) / 9
        self.side = np.stack([s * (s - 1) / 2, s * (s + 1) / 2, 1 - s * s], 1)
        ends, along = self.at[self.outer], np.stack([s - 0.5, s + 0.5, -2 * s], 1)
        self.face, tangent = np.einsum("qn,eni->eqi", self.side, ends), np.einsum("qn,eni->eqi", along, ends)
        self.area = 2 * np.pi * self.face[..., 0] * np.hypot(*np.moveaxis(tangent, 2, 0)) * weight
        out = np.stack([tangent[..., 1], -tangent[..., 0]], 2) / np.hypot(*np.moveaxis(tangent, 2, 0))[..., None]
        self.out = out * np.sign(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(line, np.roll(line, -1, 0))))     # gmsh follows the outline the way it was given

    def pressed(self, where, pressure):
        """The forces on the nodes of a pressure against part of the outline."""
        load = np.zeros(self.count)
        for i in (0, 1):
            np.add.at(load, 2 * self.outer + i, -np.einsum("eq,eq,eq,qn->en", np.where(where, pressure, 0), self.area, self.out[..., i], self.side))
        return load

    def stretched(self, moved):
        """How much every place is stretched, and by how much its half section grows."""
        f = np.einsum("eqij,ej->eqi", self.strain, moved[self.moves]) + (1, 0, 0, 1, 1)
        return f, f[..., 0] * f[..., 3] - f[..., 1] * f[..., 2]

    def into(self, moved, stop):
        """mm that the outline has gone into a stop, which begins to push gently."""
        height, where = stop
        return np.where(where, np.maximum(height - self.face[..., 1] - np.einsum("qn,en->eq", self.side, moved[2 * self.outer + 1]), 0), 0)

    def work(self, moved, load, stops):
        """What is stored in the rubber and in the stops, less what the load has done."""
        f, flat = self.stretched(moved)
        if min(flat.min(), f[..., 4].min()) < 0.2:
            return np.inf
        grown = flat * f[..., 4]
        kept = (self.volume * (self.shear / 2 * (grown ** (-2 / 3) * (f ** 2).sum(2) - 3) + self.bulk / 2 * (grown - 1) ** 2)).sum()
        for stop in stops:
            d = self.into(moved, stop)
            kept += (HARD * self.area * np.where(d < GENTLE, d ** 3 / 6 / GENTLE, d * d / 2 - GENTLE * d / 2 + GENTLE ** 2 / 6)).sum()
        return kept - load @ moved

    def pushes(self, moved, stops):
        """N that each stop pushes back with."""
        d = [self.into(moved, stop) for stop in stops]
        return [float((HARD * self.area * np.where(q < GENTLE, q * q / 2 / GENTLE, q - GENTLE / 2)).sum()) for q in d]

    def slope(self, moved, load, stops):
        """The forces that are still out of balance, and how they change with every movement."""
        f, flat = self.stretched(moved)
        a, b, c, d, round_ = np.moveaxis(f, 2, 0)
        grown = flat * round_
        inverse = np.stack([d / flat, -c / flat, -b / flat, a / flat, 1 / round_], 2)
        shear, square = self.shear * grown ** (-2 / 3), (f ** 2).sum(2)
        apart, push = f - (square / 3)[..., None] * inverse, self.bulk * (grown - 1) * grown
        stress = shear[..., None] * apart + push[..., None] * inverse
        bend = np.zeros((*f.shape, 5))                                                  # how the inverse changes with the stretch
        for i, (r, s) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
            for j, (v, w) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
                bend[..., i, j] = -inverse[..., 2 * r + w] * inverse[..., 2 * v + s]
        bend[..., 4, 4] = -inverse[..., 4] ** 2

        def times(x, y):
            return x[..., :, None] * y[..., None, :]
        stiff = shear[..., None, None] * (np.eye(5) - 2 / 3 * times(inverse, f) - 2 / 3 * times(apart, inverse)) + (self.bulk * (2 * grown - 1) * grown)[..., None, None] * times(inverse, inverse)
        stiff += (push - shear * square / 3)[..., None, None] * bend
        left = np.bincount(self.moves.ravel(), np.einsum("eqai,eqa,eq->ei", self.strain, stress, self.volume).ravel(), self.count) - load
        rows, columns, values = [self.rows], [self.columns], [np.einsum("eqai,eqab,eqbj,eq->eij", self.strain, stiff, self.strain, self.volume, optimize=True).ravel()]
        ups = 2 * self.outer + 1
        for stop in stops:
            d = self.into(moved, stop)
            np.subtract.at(left, ups, HARD * np.einsum("eq,eq,qn->en", np.where(d < GENTLE, d * d / 2 / GENTLE, d - GENTLE / 2), self.area, self.side))
            rows.append(np.repeat(ups, 3, 1).ravel())
            columns.append(np.tile(ups, (1, 3)).ravel())
            values.append(HARD * np.einsum("eq,eq,qn,qm->enm", np.minimum(d / GENTLE, 1), self.area, self.side, self.side).ravel())
        whole = sparse.csc_matrix((np.concatenate(values), (np.concatenate(rows), np.concatenate(columns))), (self.count, self.count))
        return left[self.free], whole[self.free][:, self.free]

    def settle(self, moved, load, stops):
        """Go downhill until every node is in balance: Newton's way, in shorter steps where a whole one leads uphill. None if it doesn't get there."""
        moved, held = moved.copy(), 0.0
        for _ in range(120):
            left, stiff = self.slope(moved, load, stops)
            if np.abs(left).max() < 1e-5:
                return moved
            step = np.zeros(self.count)
            while True:
                step[self.free] = linalg.spsolve(stiff + held * sparse.eye(len(left), format="csc") if held else stiff, -left)
                down = left @ step[self.free]
                if down < 0:
                    break
                held = max(4 * held, 0.01)                                              # N/mm on every node, where the rubber is about to jump and has no balance near
            held = held / 4 if held > 0.01 else 0.0
            part, here = min(1, 0.25 / max(1e-9, np.abs(step).max())), self.work(moved, load, stops)
            while self.work(moved + part * step, load, stops) > here + 1e-4 * part * down + 1e-10:
                part /= 2
                if part < 1e-6:
                    return None
            moved += part * step
        return None

    def go(self, moved, before, after, stops):
        """From the balance under one load to that under another, in several steps where one is too long."""
        done, step = 0.0, 1.0
        while done < 1:
            to = min(1, done + step)
            found = self.settle(moved, before + to * (after - before), stops)
            if found is None:
                step /= 2
                if step < 0.01:
                    raise ArithmeticError("the rubber finds no balance: it is squeezed too hard")
            else:
                moved, done, step = found, to, 1.5 * step
        return moved


# ---------------------------------------------------------------- one key above its switch
class Key(Rubber):
    def __init__(self, shape, stiffness):
        line = np.array(shape["line"])
        self.tip, top = line[:, 1].min(), line[:, 1].max()
        super().__init__(line, stiffness, lambda r, z: 0.1 if r > 2.4 and z < 1.2 or r < 2.2 and z < -1.5 else 0.35, lambda r, z: r > HELD - 1e-6)
        r, z = self.face[..., 0], self.face[..., 1]
        cap, under = z > top - 1e-6, self.out[..., 1] < -0.5
        self.finger = self.pressed(cap, 1 / self.area[cap].sum())                       # 1 N, evenly over the cap
        self.air = self.pressed((z > 0.3) & (r < HELD), 1e-3)                           # 1 kPa more outside than inside
        self.top = int(np.argmin(np.hypot(self.at[:, 0], self.at[:, 1] - top)))
        self.plate = -shape["recess"], under & (r > shape["hole"]) & (r < HELD + 0.05)
        self.under = under & (r < STEM)

    def stem(self, height):
        return [self.plate, (height, self.under)]

    def share(self, rest, force, load):
        """How far a load closes a switch of that force whose stem rests at that height. From 1 on it pushes the dome over, and then on until it touches."""
        got = []
        for way, part in ((SNAPS, 1), (WAY, AFTER)):
            stops = self.stem(rest - way)
            got.append(self.pushes(self.go(np.zeros(self.count), 0 * load, load, stops), stops)[1] / part / force)
        return min(got)

    def closes(self, rest, force, always, load, most):
        """How many times a load it takes for that, on top of one that is always there, and mm that the cap's middle then is in. None: more than most."""
        times, top = 0.0, 0.0
        for way, part in ((SNAPS, 1), (WAY, AFTER)):
            stops, step = self.stem(rest - way), 1.0
            moved = self.go(np.zeros(self.count), 0 * load, always + times * load, stops)
            have = self.pushes(moved, stops)[1]
            top = -moved[2 * self.top + 1]
            while have < part * force:
                if times > most:
                    return None, None
                try:
                    on = self.go(moved, always + times * load, always + (times + step) * load, stops)
                except ArithmeticError:
                    return None, None
                got = self.pushes(on, stops)[1]
                if got < part * force:
                    moved, times, have = on, times + step, got
                elif step < 0.1:
                    reach = (part * force - have) / (got - have)
                    times, have, top = times + reach * step, got, -(moved + reach * (on - moved))[2 * self.top + 1]
                else:
                    step *= max(0.05, min(0.9, (part * force - have) / (got - have) * 1.02))
        return float(times), float(top)


def out(job):
    """In an aircraft's hold: mm that the cap comes out, and how many times as long the rubber gets where it is stretched most."""
    shape, shore = job
    key = Key(shape, modulus(shore))
    moved = key.go(np.zeros(key.count), 0 * key.air, -HOLD * key.air, [key.plate])
    f = key.stretched(moved)[0]
    return float(moved[2 * key.top + 1]), float(max(np.linalg.svd(f[..., :4].reshape(*f.shape[:2], 2, 2), compute_uv=False).max(), f[..., 4].max()))


def one(job):
    """A key whose stem stands so many mm below its plunger, or above its end if the number is negative."""
    shape, shore, force, gap = job
    key, cold = Key(shape, modulus(shore)), Key(shape, COLD * modulus(shore))
    rest = key.tip - gap

    def pushed(body, air, height):
        """N on the plate and on the stem at that height, with the air outside stronger by that much."""
        stops = body.stem(height)
        return body.pushes(body.go(np.zeros(body.count), 0 * body.air, air * body.air, stops), stops)
    q = {"gap": round(float(gap), 3), "rest": pushed(key, 0, rest)[1] / force, "winter_at_rest": pushed(cold, WINTER, rest)[1] / force}
    for name, air in (("night", NIGHT), ("winter", WINTER)):                            # from 1 on the switch closes by itself
        q[name] = cold.share(rest, force, air * cold.air)
    for name, air in (("finger", 0), ("mountain", -MOUNTAIN)):
        q[name], q[name + "_in"] = key.closes(rest, force, air * key.air, key.finger, MOST)
    q["alone"] = key.closes(rest, force, 0 * key.air, 9.81 * key.air, DEEP / 9.81)[0]   # m of water in which it closes by itself
    q["deep_plate"], q["deep"] = pushed(key, DEEP, rest - WAY)
    return q


def look(path, which):
    shape, (name, force), shore = shapes(path), SWITCH[which], SHORE[which]
    long, more = -min(z for _, z in shape["line"]), PLUNGER[which]
    parts = {**PARTS[which], "The key's plunger": (-long, -long - more, more - long)}
    drawn, tight, wide = (round(sum(row[k] for row in parts.values()), 3) for k in range(3))
    gaps = sorted({tight, drawn, wide, *(round(0.1 * k, 1) for k in range(-9, 10) if tight + 0.03 < 0.1 * k < wide - 0.03 and abs(0.1 * k - drawn) > 0.03)})
    more = [(end, how, gap, shore + s, force * f) for how, (s, f) in OTHERS.items() for end, gap in (("tightest", tight), ("widest", wide))]
    with concurrent.futures.ProcessPoolExecutor(mp_context=multiprocessing.get_context("spawn")) as pool:
        away = pool.submit(out, (shape, shore))
        rows = list(pool.map(one, [(shape, shore, force, gap) for gap in gaps] + [(shape, s, f, gap) for _, _, gap, s, f in more]))
        away, stretch = away.result()
    keys = rows[:len(gaps)]
    rng = np.random.default_rng(1)
    made = sum(rng.uniform(row[1], row[2], (GOGGLES, 1 if part in ("Board F", FRAME) else 3)) for part, row in parts.items())

    def share(name, low, high):
        """Of the keys, and of the goggles with three of them, the part that lies between."""
        q = np.interp(made, gaps, [MOST if q[name] is None else q[name] for q in keys])
        there = (q > low) & (q < high)
        return [round(float(there.mean()), 4), round(float(there.any(1).mean()), 4)]
    chance = {"gap": [round(float(q), 2) for q in np.percentile(made, (5, 50, 95))], **{f"presses_itself_{what}": share(what, 1, 100) for what in ("night", "winter")}}
    for what in ("finger", "mountain"):
        chance[what + "_too_light"], chance[what + "_too_heavy"] = share(what, -1, FINGER[0]), share(what, FINGER[1], 100)
    return {"switch": name, "force": force, "shore": shore, "recess": shape["recess"], "stands_out": shape["stands_out"], "parts": parts,
            "drawn": drawn, "tightest": tight, "widest": wide, "keys": keys,
            "others": {f"{how}, {end}": q for (end, how, *_), q in zip(more, rows[len(gaps):])}, "chance": chance,
            "hold": {"out": away, "stretch": stretch}}


# ---------------------------------------------------------------- against answers that are known
def test():
    """A cylinder squeezed without friction, whose answer is exact, and a flat round stem pushed into a thick block, which every textbook has."""
    stiffness, off = 2.0, []

    def compare(what, found, known, unit):
        off.append(found / known - 1)
        print(f"{what}: {found:.3f} {unit}, known {known:.3f}, {100 * off[-1]:+.1f} %")
    body = Rubber([(0, 0), (3, 0), (3, 4), (0, 4)], stiffness, lambda r, z: 0.5, lambda r, z: r < 0)
    top, floor = body.pressed(body.face[..., 1] > 4 - 1e-6, 1.0), [(GENTLE / 10, body.out[..., 1] < -0.5)]
    for left in (0.9, 0.8, 0.7):
        moved = body.go(np.zeros(body.count), 0 * top, stiffness / 3 * (left ** -2 - left) * top, floor)[1::2]
        compare(f"cylinder of 4 mm that is to be squeezed to {4 * left:.1f}", float(np.mean([4 + (moved[abs(body.at[:, 1] - 4) < 1e-6]).mean() - moved[body.at[:, 1] < 1e-6].mean()])), 4 * left, "mm")
    block = Rubber([(0, 0), (STEM, 0), (40, 0), (40, 40), (0, 40)], stiffness, lambda r, z: 6 if r + z > 30 else 0.02 if r == STEM else 0.2, lambda r, z: z > 40 - 1e-6)
    stem = [(0.05, (block.out[..., 1] < -0.5) & (block.face[..., 0] < STEM))]
    moved = block.go(np.zeros(block.count), np.zeros(block.count), np.zeros(block.count), stem)
    given = (block.into(moved, stem[0]) * block.area).sum() / (block.area * stem[0][1]).sum()     # by which the stem itself gives way
    compare("stem 0.05 mm deep in a thick block", block.pushes(moved, stem)[0], 2 * STEM * stiffness * (0.05 - given) / (1 - 0.49 ** 2), "N")
    return max(map(abs, off))


# ---------------------------------------------------------------- what comes out
def draw(found):
    """A finger's force, and what a winter's night alone does, over the room between key and switch, in the version before and in this one."""
    INK, SOFTER, HAIR, BAD, COLOURS = "#191919", "#666666", "#dddddd", "#fdeee6", {BEFORE: "#9a9a9a", NOW: "#257de0"}
    wide, high, top, low, up, out = 410, 230, 44, -0.7, 0.6, []

    def text(x, y, words, ink=INK, more=""):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}"{more}>{words}</text>')

    def panel(left, title, name, most, ticks, limits, bad, times=1):
        def at(gap, value):
            return left + (gap - low) / (up - low) * wide, top + high - min(value, most) / most * high
        text(left - 34, 20, title, more=' font-weight="bold"')
        for lo, hi in bad:
            out.append(f'<rect x="{left}" y="{at(0, hi)[1]:.1f}" width="{wide}" height="{at(0, lo)[1] - at(0, hi)[1]:.1f}" fill="{BAD}"/>')
        for v in ticks:
            out.append(f'<path d="M{left} {at(0, v)[1]:.1f}h{wide}" stroke="{HAIR}"/>')
            text(left - 8, at(0, v)[1] + 5, v, SOFTER, ' text-anchor="end"')
        for v, words, x in limits:
            out.append(f'<path d="M{left} {at(0, v)[1]:.1f}h{wide}" stroke="{SOFTER}" stroke-width="1.5" stroke-dasharray="6 4"/>')
            text(at(x, v)[0], at(x, v)[1] + (14 if v < most / 2 else -6), words, SOFTER)
        for which, colour in COLOURS.items():
            rows = [(q["gap"], times * (99 if q[name] is None else q[name])) for q in found[which]["keys"]]
            end = next((k for k, (_, v) in enumerate(rows) if v > most), None)          # the line ends where it leaves the panel
            if end:
                (g, v), (h, w) = rows[end - 1], rows[end]
                rows[end:] = [(g + (h - g) * (most - v) / (w - v), most)] if w < 90 else []
            out.append(f'<path d="M{"L".join("%.1f %.1f" % at(*q) for q in rows)}" fill="none" stroke="{colour}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
            x, y = at(found[which]["drawn"], dict(rows)[found[which]["drawn"]])
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{colour}" stroke="#ffffff" stroke-width="2"/>')
        for k in range(-6, 7, 2):
            text(at(k / 10, 0)[0], top + high + 20, f"{k / 10:.1f}" if k else "0", SOFTER, ' text-anchor="middle"')
        for n, (which, colour) in enumerate(COLOURS.items()):                           # which gaps there are
            q, y = found[which], top + high + 38 + 20 * n
            (x0, _), (x1, _), (x2, _), (x3, _) = (at(g, 0) for g in (q["tightest"], q["chance"]["gap"][0], q["chance"]["gap"][2], q["widest"]))
            out.append(f'<path d="M{x0:.1f} {y}H{x3:.1f}" stroke="{colour}" stroke-width="2"/><path d="M{x1:.1f} {y}H{x2:.1f}" stroke="{colour}" stroke-width="8" stroke-linecap="round"/>')
        text(left - 34, top + high + 98, "mm between key and switch; below 0 the key stands on it", SOFTER)
        return at
    left = 46
    at = panel(left, "What a finger needs, N", "finger", 12, (0, 2, 4, 6, 8, 10, 12), ((2.8, "2.8 N, the least that is asked for", -0.68), (11, "11 N, the most", -0.68)), ((0, 2.8), (11, 12)))
    text(at(0.33, 8.2)[0], at(0, 8.2)[1], BEFORE, more=' text-anchor="end"')
    text(at(0.58, 3.2)[0], at(0, 3.2)[1], NOW, more=' text-anchor="end"')
    at = panel(left + wide + 76, "How far a night at -46 °C closes the switch by itself, %", "winter", 150, (0, 25, 50, 75, 100, 125, 150), ((100, "from here on the key presses itself", -0.24),), ((100, 150),), 100)
    text(at(-0.04, 82)[0], at(0, 82)[1], BEFORE)
    text(at(-0.36, 15)[0], at(0, 15)[1], NOW)
    text(12, top + high + 122, "The dot is the key as drawn. Under each scale: the room that keys can have, thick where nine of ten have it.", SOFTER)
    (ROOT / "docs/assets/img/keys.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * wide + 136} {top + high + 134}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def main(*args):
    if args[:1] == ("--test",):
        sys.exit(int(test() > 0.02))
    record = HERE / "keys.json"
    found = json.loads(record.read_text()) if record.exists() else {}
    which, path = (BEFORE, args[1]) if args[:1] == ("--before",) else (NOW, ROOT / "docs/viewer/goggle.glb")
    found[which] = json.loads(json.dumps(look(path, which)), parse_float=lambda v: round(float(v), 3))
    record.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    q = found[which]

    def newton(v):
        return "more than 12" if v is None else f"{v:.1f}"
    print(f"{q['switch']}, {q['force']} N; rubber of {q['shore']}A")
    print("  gap, mm   a finger needs   and the top is in   at 4,572 m   the switch pressed: at rest, -40 °C, -46 °C   closes by itself in water   at 20 m switch, plate")
    for r in q["keys"]:
        print(f"  {r['gap']:6.2f}   {newton(r['finger']):>12} N   {'' if r['finger_in'] is None else format(r['finger_in'], '.2f'):>10} mm   {newton(r['mountain']):>12} N   {r['rest']:5.0%} {r['night']:5.0%} {r['winter']:5.0%}"
              f"   {'never' if r['alone'] is None else format(r['alone'], '.1f') + ' m':>10}   {r['deep']:.1f} N, {r['deep_plate']:.1f} N")
    for what, r in q["others"].items():
        print(f"  {what}: {newton(r['finger'])} N, at 4,572 m {newton(r['mountain'])} N, -46 °C {r['winter']:.0%}")
    print("  shares of the keys and of the goggles:", q["chance"], " in an aircraft's hold:", q["hold"])
    if BEFORE in found and NOW in found:
        draw(found)


if __name__ == "__main__":
    main(*sys.argv[1:])

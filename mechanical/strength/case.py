#!/usr/bin/env python3
"""What do goggle and battery pack feel when their case falls 26 times from 1.22 m, and how is the foam in it cut?

    python3 mechanical/strength/case.py                    # case.json and case-foam.pdf beside this file, docs/assets/img/case.svg and docs/viewer/case-foam.glb; a minute
    python3 mechanical/strength/case.py --before OLDER.glb # the numbers alone, for the 3D file of the version before
    python3 mechanical/strength/case.py --test             # the foam and the fall against measured curves, and against sums that can be done by hand

case-foam.pdf is the pattern: every sheet of foam at its true size, to print on letter paper and to cut after. case-foam.glb is the foam in 3D: `node mechanical/views/draw.mjs --case` draws goggle and
pack in it.

ENV-8 asks for what Method 516.8 calls a transit drop: onto each face, edge and corner of the case. The case stops, goggle and pack go on into the foam. Each of the two is a
stiff body that can move and turn. From every 4 mm of its surface a column of foam reaches to the wall, or to the other body, and pushes the harder the more it is squeezed.
How hard, comes from the drop tests that the US Air Force did with this foam, warm and cold. What this counts on stands in README.md.

Needs manifold3d, numpy, scipy and matplotlib.
"""
import itertools
import json
import math
import multiprocessing
import pathlib
import sys
import types

import contourpy
import numpy as np
from matplotlib.path import Path
from scipy import ndimage, signal
from scipy.spatial import ConvexHull

import water
from layout import BEFORE, NOW  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
G = 9.81
FALL = 1.22                             # m, ENV-8
CELSIUS = (-40, 23, 60)
BACK = 0.3                              # guess: a stiff case springs back from the floor with this part of its speed, while what lies in it still goes down

# ---------------------------------------------------------------- the case, what lies in it, and the foam round it
CASE = {"name": "Nanuk T20", "inside": (274, 180, 229), "base": 184, "kg": 1.9}                  # mm across, front to back, up; the lid begins at "base". Its weight with the foam
SHEETS = (0, 25, 51, 76, 102, 127, 152, 178, 229)                                                # seven sheets of one inch in the base; two more, glued together, in the lid
# Grams, and the centre of mass: x to the wearer's left, ahead of the eye, up. From strength.weight()
WEIGHS = {BEFORE: {"goggle": (445.3, (1.6, 66.1, 4.6)), "pack": (419.0, (-2.9, -222.1, 44.3))},
          NOW: {"goggle": (439.7, (1.8, 66.0, 4.6)), "pack": (437.5, (-2.9, -222.1, 44.2))}}
PODS = 117                              # g of these are the two pods. Their carrier holds them to the rest
MOUNT = ("Mount bridge", "Dovetail", "Shoe screw", "Socket chamber", "Battery socket", "Battery plug", "Ring nut of the battery")                   # and these stand on the mount's foot
SOFT = ("Lens flap", "Near lens", "Key")                                                         # the foam doesn't press on these
PLUGS = ("Battery plug", "Battery cable")                                                        # and these are pulled out before the goggle goes in. The 3D file has them, which is a little worse
# The goggle stands on its eyepieces, the mount at the back and up. The pack stands to the right of it, its lid towards the goggle, 25 mm lower, so that its weight is level with what stops it.
# So where x, ahead and up of the worn goggle come to lie
LIES = {"goggle": ((0, 2, 1), (104.3, 88.6, 58.2)), "pack": ((1, 0, 2), (431.7, 90.0, 57.0))}
# What is cut out of each sheet of the base, counted from the floor: corners in mm from the left wall and the front one with the latches, or a round hole's middle and radius. Where foam is to
# touch, the cut lies up to 3 mm inside the outline, so that it holds. Everywhere else it stands 20 mm back and more: foam that is squeezed all round is too hard in the cold
EYECUPS = [("round", 72.3, 88.6, 19), ("round", 136.3, 88.6, 19)]                                # they stand in these. The edge carries the goggle, where metal lies under the rubber
FEET = [("round", 211, 98, 10), [(197, 64), (210, 64), (210, 72), (197, 72)], [(197, 119), (210, 119), (210, 127), (197, 127)]]      # the pack's charging spout and two eyes for screws
LOOSE = [(8, 8), (70, 8), (70, 34), (8, 34)]                                                     # the pocket: a spare carrier for the pods, a drying canister beside it, the cable on top of them
RIB = [(250, 58), (221, 58), (221, 84), (250, 84)]                                               # carries the pack on its right, from bottom to top
BENT = [(197, 104), (197, 76), (203, 44)]                                                        # the pack's lid is bent like the helmet
UPPER = [(77, 42), (77, 65), (112, 65), (112, 42), (156, 42), (156, 138), (130, 138), (130, 145), (90, 145), (90, 160), (62, 160), (62, 138), (35, 138)]


def round_the_pack(front, back):
    return [(220, front), (220, 20), (250, 20), *RIB, (250, 165), (215, 165), (215, back), (203, back), *BENT, (203, front)]


CUTS = {2: [*EYECUPS, *FEET, LOOSE],
        3: [*EYECUPS, round_the_pack(38, 136), LOOSE],
        4: [[(40, 42), (92, 42), (92, 138), (40, 138)], [(117, 42), (156, 42), (156, 138), (117, 138)], round_the_pack(41, 143), LOOSE],
        5: [[(51, 42), (156, 42), (156, 138), (113, 138), (113, 160), (80, 160), (80, 138), (30, 138), (30, 100), (51, 100)], round_the_pack(41, 143), LOOSE],
        6: [[(53, 42), *UPPER, (35, 104), (53, 104)], round_the_pack(41, 143), LOOSE],
        7: [[(35, 42), *UPPER], [(250, 12), *RIB, (250, 165), (203, 165), *BENT, (203, 12)], LOOSE]}
# Two pieces of the same sheets, glued under the lid's foam: one stops the housing in a fall on the lid. The other is what came out over the pack, 2 mm smaller all round. It holds the pack
# down and backs up the wall beside it, or goggle and mount would tip to the right
UNDER_LID = [[(77, 65), (132, 65), (132, 77), (77, 77)], [(248, 14), (248, 56), (219, 56), (219, 86), (248, 86), (248, 163), (205, 163), (199, 104), (199, 76), (205, 44), (205, 14)]]
PASSES = 4                                                                                       # mm: a body may be this much wider than a cut on its way down

# ---------------------------------------------------------------- the foam: closed-cell polyethylene of 32 kg/m3
# The stress in it (kPa) by the energy that each volume has taken up (kPa): its logarithm as a cubic of the other's, fitted to the drops on 2 and 4 inches of it, and from where to where they reach
FOAM = {-40: ((0.1141, -0.9488, 2.7375, 2.5359), 14, 105), 23: ((0.0252, 0.0172, -0.2128, 4.3299), 4, 186), 60: ((0.0253, -0.0482, 0.3814, 3.0512), 4, 105)}
SETTLES = 0.04                          # the first part of the squeeze, in which a cut face comes to bear
GOING_BACK = 0.35                       # guess: the foam pushes back with this part of its force
STEPS = 2000

# ---------------------------------------------------------------- what the two bear
CORE = (250, 1.5), (500, 0.8), (1500, 0.5)                                                       # g and ms: the thermal core's maker tests it with these
CELLS = ((150, 6),)                                                                              # and battery cells have to bear this by the UN's rule 38.3
METAL = {BEFORE: 802, NOW: 808}                                                                  # g on the pods: the metal of their carrier stretches for good, from strength.py
LOADS = {"Pod carrier": 500, "Mount bridge": 75}                                                 # g that the loads in tight.json stand for
SWINGS = np.geomspace(100, 5000, 40)


def bears(version):
    """From how many g on screws stretch for good, or metal: in the pods' carrier in its weakest direction, and under the mount for each way the goggle goes on."""
    kept = json.loads((HERE / "tight.json").read_text())[version]

    def g(name):
        by = next(g for joint, g in LOADS.items() if name.startswith(joint)) * kept["joints"][name]["stretches_N"]
        return {way: by / math.hypot(pull, math.sqrt(3) * across) for way, (pull, across) in kept["loads"][name].items()}

    mount = g("Mount bridge")
    return min([METAL[version]] + [min(g(name).values()) for name in kept["joints"] if name.startswith("Pod carrier")]), np.array([[mount["sideways"]] * 2, [mount["down"], mount["up"]], [mount["back"], mount["ahead"]]])


def foam(celsius):
    """N/mm2 in the foam when it is squeezed by 0 to 98 % at the speed of a fall."""
    law, low, high = FOAM[celsius]
    energy = np.geomspace(low / 200, 900, 6000)
    x, end = np.log(np.maximum(energy, low)), math.log(high)
    beyond = np.polyval(law, end) + max(np.polyval(np.polyder(law), end), 1) * (x - end)         # past the last measured drop it gets harder at least as fast
    stress = np.exp(np.where(energy > high, beyond, np.polyval(law, x)))
    squeeze = np.concatenate([[0], np.cumsum(np.diff(energy) * 2 / (stress[1:] + stress[:-1]))])
    at = np.linspace(0, 0.98, STEPS)
    out = np.interp(at, squeeze, stress) * np.minimum(1, at / SETTLES)
    return np.where(at > squeeze[-1], stress[-1] + 1e5 * (at - squeeze[-1]), out) / 1000


# ---------------------------------------------------------------- what lies in the case
class Body:
    """Goggle or pack in the case: where in it its cells of 1 mm are, which of them belong to pods or mount, its mass, how easily it turns, and its outermost points."""

    def __init__(self, path, name, version, without=()):
        parts = [(unit, n, solid) for unit, n, solid in water.helmet.read_glb(path, pack=name == "pack")[1]
                 if (unit == "pack") == (name == "pack") and solid.volume() > 0.2 and not n.startswith(SOFT + without)]
        water.CELL = 1.0
        cells, low = water.fill([(n, solid) for _, n, solid in parts], round_it=1)               # [up, ahead, x]
        order, place = LIES[name]
        cells = np.transpose(cells, [2 - k for k in order])
        self.name, (grams, centre) = name, WEIGHS[version][name]
        self.kg, self.centre = grams / 1000, np.array(place) + np.array(centre)[list(order)]
        self.at = np.floor(np.argwhere(cells) + 0.5 + low[list(order)] + place).astype(int)
        self.part = np.array([0] + [1 if unit.endswith("pod") else 2 if unit != "pack" and n.startswith(MOUNT) else 0 for unit, n, _ in parts])[cells[cells > 0]]         # 1: a pod, 2: the mount
        out = self.at + 0.5 - self.centre
        self.turns = np.linalg.inv(self.kg * ((out ** 2).sum(1).mean() * np.eye(3) - out.T @ out / len(out)))      # for each N mm of a push, in 1/s2 thousandths
        self.hull = out[ConvexHull(out).vertices]


def hole(cuts):
    """Where a sheet has no foam, in cells of 1 mm."""
    x, y = np.meshgrid(*(np.arange(n) + 0.5 for n in CASE["inside"][:2]), indexing="ij")
    at, out = np.stack([x.ravel(), y.ravel()], 1), np.zeros(x.shape, bool)
    for q in cuts:
        out |= np.hypot(x - q[1], y - q[2]) < q[3] if q[0] == "round" else Path(q).contains_points(at).reshape(x.shape)
    return out


def pack_up(bodies, wider=0, snug=False):
    """The case in cells of 1 mm: 1 where the goggle is and 2 where the pack is, which part of it, and where foam is. Stops when one of them can't get to its place.
    With every hole cut wider or narrower by some mm, or with foam all round."""
    at, part, foam_at = np.zeros(CASE["inside"], np.uint8), np.zeros(CASE["inside"], np.uint8), np.ones(CASE["inside"], bool)
    for i, b in enumerate(bodies, 1):
        at[tuple(b.at.T)], part[tuple(b.at.T)] = i, b.part
    if snug:
        return at, part, at == 0
    for n, cuts in CUTS.items():
        gone = hole(cuts)
        for i, b in enumerate(bodies, 1):
            tight = ndimage.distance_transform_edt(np.pad((at[:, :, :SHEETS[n]] == i).any(2) & ~gone, 1)).max()
            if tight > PASSES and n > 3:                                                         # nothing goes through the two lowest
                sys.exit(f"The {b.name} is {tight:.0f} mm wider than the cut in sheet {n} on its way down")
        if wider:
            gone = ndimage.distance_transform_edt(~gone) <= wider if wider > 0 else ndimage.distance_transform_edt(gone) > -wider
        foam_at[:, :, SHEETS[n - 1]:SHEETS[n]][gone] = False
    foam_at[:, :, SHEETS[-3]:SHEETS[-2]][hole(UNDER_LID)] = True
    return at, part, foam_at & (at == 0)


def columns(bodies, at, part, foam_at, step=4):
    """From every few mm of each body's surface, in the six directions of the case: how much air and how much foam lies between it and the wall or the other body."""
    out = []
    for i, body in enumerate(bodies, 1):
        for axis in range(3):
            for sign in (-1, 1):
                a, p, f = (np.moveaxis(q, axis, 0)[::sign] for q in (at, part, foam_at))
                grid = np.zeros(a.shape[1:], bool)
                grid[step // 2::step, step // 2::step] = True
                u, v = np.where(grid & (a == i).any(0))
                line, depth = a[:, u, v], np.arange(len(a))[:, None]
                last = len(a) - 1 - (line[::-1] == i).argmax(0)
                beyond = (line == 3 - i) & (depth > last)
                hits, end = beyond.any(0), np.where(beyond.any(0), beyond.argmax(0), len(a))
                full = (f[:, u, v] & (depth > last) & (depth < end)).sum(0)
                here = np.zeros((len(u), 3))
                here[:, [k for k in range(3) if k != axis]] = np.stack([u, v], 1) + 0.5
                there = here.copy()
                here[:, axis], there[:, axis] = (last + 1, end) if sign > 0 else (len(a) - last - 1, len(a) - end)
                for other in (False, True):
                    k = hits == other
                    if k.any() and not (other and i == 2):                                       # the foam between the two is counted once
                        out.append({"body": i - 1, "to": 2 - i if other else None, "axis": axis, "sign": sign, "from": here[k] - body.centre,
                                    "on": there[k] - bodies[2 - i].centre if other else None, "air": (end - last - 1 - full)[k].astype(float),
                                    "foam": np.maximum(full[k], 2.0), "mm2": step * step, "part": p[last, u, v][k]})
    return out


# ---------------------------------------------------------------- a fall
def side(way):
    """In words: what the case lands on."""
    names = ("left", "right"), ("front", "back"), ("floor", "lid")
    return " and ".join(names[k][(q + 1) // 2] for k, q in enumerate(way) if q)


def ways():
    """The 26 falls: which way the case lands, and the direction in which goggle and pack go on."""
    out = [(w, np.array(w) * CASE["inside"] / np.linalg.norm(np.array(w) * CASE["inside"])) for w in itertools.product((-1, 0, 1), repeat=3) if any(w)]
    return sorted(out, key=lambda q: np.count_nonzero(q[0]))


def fall(bodies, found, celsius, back=0.0, height=FALL, falls=None, hard=1.0, dt=1e-4, seconds=0.04):
    """Each body through each fall: its jolts in g at every step, the least room that is left to the wall, how hard the pods' carrier is pulled, and how the
    foam pushes on the mount at every step. Lengths in mm, forces in N."""
    law, falls = hard * foam(celsius), falls or ways()
    n = np.array([d for _, d in falls])
    many, two, speed = len(n), len(bodies), 1000 * math.sqrt(2 * G * height)
    kg = np.array([b.kg for b in bodies])
    moved, moves = np.zeros((many, two, 3)), np.repeat(n[:, None] * speed, two, 1)
    turned, turns = np.zeros((many, two, 3)), np.zeros((many, two, 3))
    case, case_moves = np.zeros(many), np.full(many, speed if back else 0.0)
    stiff, lost = CASE["kg"] * (math.pi / 0.003) ** 2, -math.log(back) / math.hypot(math.pi, math.log(back)) if back else 0           # guess: a case alone bounces within 3 ms
    jolts, mount, room, tilt, pulled = [], [], np.full((many, two), np.inf), np.zeros((many, two)), np.zeros(many)

    def way(q, turn, body, at, axis):
        """How far points of a body have gone along an axis, or how fast."""
        b, c = (axis + 1) % 3, (axis + 2) % 3
        return q[:, body, axis, None] + turn[:, body, b, None] * at[:, c] - turn[:, body, c, None] * at[:, b]

    for step in range(int(seconds / dt)):
        force, twist, on_case, on_part = np.zeros((many, two, 3)), np.zeros((many, two, 3)), np.zeros((many, 3)), np.zeros((3, many, 3))
        for q in found:
            i, other, axis, sign = q["body"], q["to"], q["axis"], q["sign"]
            b, c = (axis + 1) % 3, (axis + 2) % 3
            gone = way(moved, turned, i, q["from"], axis) - ((case * n[:, axis])[:, None] if other is None else way(moved, turned, other, q["on"], axis))
            squeeze = (sign * gone - q["air"]) / q["foam"]
            on = (squeeze > 0).any(0)
            if not on.any():
                continue
            at, squeeze = q["from"][on], np.clip(squeeze[:, on], 0, 0.979)
            fast = way(moves, turns, i, at, axis) - ((case_moves * n[:, axis])[:, None] if other is None else way(moves, turns, other, q["on"][on], axis))
            place = squeeze * (STEPS - 1) / 0.98
            whole = place.astype(int)
            push = (law[whole] + (law[whole + 1] - law[whole]) * (place - whole)) * q["mm2"] * (GOING_BACK + (1 - GOING_BACK) * (1 + np.tanh(sign * fast / 200)) / 2)
            whole = sign * push.sum(1)
            force[:, i, axis] -= whole
            twist[:, i, b] -= sign * (push * at[:, c]).sum(1)
            twist[:, i, c] += sign * (push * at[:, b]).sum(1)
            if other is None:
                on_case[:, axis] += whole
            else:
                force[:, other, axis] += whole
                twist[:, other, b] += sign * (push * q["on"][on][:, c]).sum(1)
                twist[:, other, c] -= sign * (push * q["on"][on][:, b]).sum(1)
            for k in (1, 2):
                on_part[k, :, axis] -= sign * push[:, q["part"][on] == k].sum(1)
        gains = force / kg[:, None] * 1000                                                       # mm/s2
        jolts.append(np.linalg.norm(gains, axis=2) / 1000 / G)
        mount.append(on_part[2])
        pulled = np.maximum(pulled, np.linalg.norm(on_part[1] - PODS / 1000 * gains[:, 0] / 1000, axis=1))
        moves, turns = moves + gains * dt, turns + 1000 * dt * np.einsum("bij,fbj->fbi", np.array([b.turns for b in bodies]), twist)
        moved, turned = moved + moves * dt, turned + turns * dt
        if back:
            floor = np.where(case > 0, np.maximum(stiff * case + 2 * lost * math.sqrt(stiff * CASE["kg"]) * case_moves, 0), 0) / 1000
            case_moves = case_moves + ((on_case * n).sum(1) - floor) / CASE["kg"] * 1000 * dt
            case = case + case_moves * dt
        if step % 8 == 0:
            tilt = np.maximum(tilt, np.degrees(np.linalg.norm(turned, axis=2)))
            for i, b in enumerate(bodies):
                out = b.centre + b.hull + moved[:, i, None] + np.cross(turned[:, i, None], b.hull) - (case[:, None] * n)[:, None]
                room[:, i] = np.minimum(room[:, i], np.minimum(out, CASE["inside"] - out).min((1, 2)))
    return {"falls": [w for w, _ in falls], "jolts": np.array(jolts), "room": room, "tilt": tilt, "carrier": pulled, "mount": np.array(mount), "dt": dt}


def hardest(job):
    """The hardest jolts of all falls, on the goggle and on the pack, and the least room, at every temperature and with both ways to stop."""
    bodies, found, hard = job
    all_of_them = [fall(bodies, found, celsius, back, hard=hard) for celsius in CELSIUS for back in (0.0, BACK)]
    return [round(float(max(r["jolts"][:, :, i].max() for r in all_of_them))) for i in range(2)] + [round(float(min(r["room"].min() for r in all_of_them)), 1)]


def felt(jolts, dt):
    """What a jolt does to parts that can swing, from 100 to 5,000 times a second: the most g that each of them gets."""
    out = []
    for hertz in SWINGS:
        w, loss = 2 * math.pi * hertz * dt, 0.03
        turn, fades = w * math.sqrt(1 - loss ** 2), math.exp(-loss * w)
        c, s = fades * math.cos(turn), fades * math.sin(turn) / turn
        out.append(np.abs(signal.lfilter([1 - s, 2 * (s - c), fades ** 2 - s], [1, -2 * c, fades ** 2], jolts, axis=0)).max(0))
    return np.array(out)


def pulse(g, ms, dt=1e-5):
    """Half a wave, as a shock test is written down, and as long again after it."""
    t = np.arange(0, 0.03, dt)
    return np.where(t < ms / 1000, g * np.sin(math.pi * t / (ms / 1000)), 0)


def against(jolts, dt, tests):
    """A fall against the shock tests that a maker does: the worst share of what they do to parts that swing at any speed."""
    fine = np.arange(0, len(jolts) * dt, 1e-5)
    slow = np.apply_along_axis(lambda q: np.interp(fine, np.arange(len(jolts)) * dt, q), 0, jolts)
    limit = np.max([felt(pulse(*q)[:, None], 1e-5)[:, 0] for q in tests], 0)
    return (felt(slow, 1e-5) / limit[:, None]).max(0)


# ---------------------------------------------------------------- against measured curves, and sums by hand
def block(grams, mm2, thick, aside=0.0, wide=60.0):
    """A cube on a flat pad of foam under its middle, or beside it."""
    kg, side = grams / 1000, math.sqrt(mm2)
    body = types.SimpleNamespace(kg=kg, centre=np.array(CASE["inside"]) / 2, turns=np.eye(3) * 6 / kg / wide ** 2, hull=np.zeros((1, 3)))
    a = (np.arange(20) + 0.5) / 20 * side - side / 2
    at = np.stack([q.ravel() for q in np.meshgrid(a + aside, a, [-wide / 2])], 1)
    pad = {"body": 0, "to": None, "axis": 2, "sign": -1, "from": at, "on": None, "air": np.zeros(len(at)), "foam": np.full(len(at), float(thick)), "mm2": mm2 / len(at), "part": np.zeros(len(at), int)}
    return [body], [pad]


DOWN = [((0, 0, -1), (0.0, 0.0, -1.0))]
# What the Air Force read on its drops from 36 inches (0.914 m): inches of foam: lb per square inch that lie on it, and g
MEASURED = {-40: {2: (0.65, 82.7), 4: (0.85, 47.0), 6: (1.65, 32.6)}, 23: {2: (0.37, 63.6), 4: (0.49, 35.7), 6: (0.73, 25.7)}, 60: {2: (0.29, 70.1), 4: (0.46, 36.4), 6: (0.56, 26.5)}}


def test():
    wrong = 0

    def say(what, found, wanted, within):
        nonlocal wrong
        good = abs(found / wanted - 1) <= within
        wrong += not good
        print(f"{'ok   ' if good else 'WRONG'} {what}: {found:.3g}, expected {wanted:.3g}")

    for celsius, drops in MEASURED.items():
        for inches, (psi, g) in drops.items():
            jolts = fall(*block(1000, G / (psi * 6.894757e-3), inches * 25.4), celsius, height=0.9144, falls=DOWN)["jolts"]
            say(f"{inches} in of foam at {celsius} C, {psi} psi, {'not used for the law' if inches == 6 else 'used for the law'}, g", jolts.max(), g, 0.12)
    one = fall(*block(449, 1200, 50), 23, falls=DOWN)["jolts"].max()
    light = fall(*block(449 / (1 + 6 * 20 ** 2 / 60 ** 2), 1200, 50), 23, falls=DOWN)["jolts"].max() * 449 / (1 + 6 * 20 ** 2 / 60 ** 2)
    beside = fall(*block(449, 1200, 50, aside=20.0), 23, falls=DOWN)["jolts"].max()
    print(f"      449 g on 12 cm2 of 50 mm: {one:.0f} g")
    say("the same cube hit 20 mm beside its middle pushes like a lighter one, g", beside, light / 449, 0.05)
    law = foam(23)
    taken, most = np.cumsum(law) * 0.98 / (STEPS - 1), law * 1200 / 0.449 / G
    deepest = np.searchsorted(taken * 1200 * 50 / 1000, 0.449 * G * FALL)
    say("and its jolt by the energy that the foam has to take up, g", one, most[:deepest + 1].max(), 0.05)
    say("a jolt of 100 g for 8.1 ms on a part that swings 100 times a second, g", felt(pulse(100, 8.1)[:, None], 1e-5)[0, 0], 171, 0.03)
    say("and on one that swings 5,000 times", felt(pulse(100, 8.1)[:, None], 1e-5)[-1, 0], 100, 0.03)
    return sys.exit(1 if wrong else 0)


# ---------------------------------------------------------------- the pattern, the foam in 3D, the picture and the record
def pattern():
    """A page for every sheet that something is cut out of, and one for the lid, at their true size on US letter paper."""
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot
    from matplotlib.backends.backend_pdf import PdfPages
    wide, deep, _ = CASE["inside"]
    what, last = f"{CASE['name']}, foam 1 inch thick, {wide} x {deep} mm.", len(SHEETS) - 2
    pages = [(f"Sheet {n} of {last}, counted from the floor. {what} The latches are below. What is inside the lines comes out."
              + ("\nDotted: where the two pieces under the lid come down." if n == last else ""), cuts, UNDER_LID if n == last else []) for n, cuts in CUTS.items()]
    pages.append((f"The lid, open and looked into, its hinges below. {what} Glue two pieces of the same sheets onto the lid's foam here.", [[(x, deep - y) for x, y in q] for q in UNDER_LID], []))
    with PdfPages(HERE / "case-foam.pdf", metadata={"Title": f"Foam for the {CASE['name']}, at its true size", "CreationDate": None}) as pdf:
        for title, cuts, dotted in pages:
            fig = pyplot.figure(figsize=(11, 8.5))
            ax = fig.add_axes([0, 0, 1, 1], xlim=(wide / 2 - 139.7, wide / 2 + 139.7), ylim=(deep / 2 - 107.95, deep / 2 + 107.95))
            ax.axis("off")
            ax.plot([0, wide, wide, 0, 0], [0, 0, deep, deep, 0], color="#666666", lw=0.8, ls="--")
            for y in (0, deep):
                ax.plot([wide / 2] * 2, [y - 5, y + 5], color="black", lw=1)
            for q in cuts:
                if q[0] == "round":
                    ax.add_patch(pyplot.Circle(q[1:3], q[3], fill=False, color="black", lw=1.2))
                    ax.plot(*q[1:3], "+", color="black", ms=8)
                    ax.text(q[1] + 2, q[2] + 2, f"{q[1]:.0f}, {q[2]:.0f}\ndiameter {2 * q[3]}", fontsize=6, color="#666666")
                    continue
                ax.plot(*zip(*q, q[0]), color="black", lw=1.2)
                for x, y in q:
                    ax.text(x + 1, y + 1, f"{x}, {y}", fontsize=5, color="#666666")
            for q in dotted:
                ax.plot(*zip(*q, q[0]), color="black", lw=0.8, ls=":")
            ax.text(wide / 2, deep + 8, title, fontsize=8, ha="center")
            ax.plot([wide / 2 - 50, wide / 2 + 50], [-9, -9], color="black", lw=1)
            ax.text(wide / 2, -14, "100 mm, when printed at 100 %. The marks show the middle of the long sides. The numbers are mm from the left and from the lower edge", fontsize=8, ha="center")
            pdf.savefig(fig)
            pyplot.close(fig)


def scene():
    """The foam in 3D, every sheet by itself, in the case's own axes: to the right, to the back, up. The cable in its pocket, and where goggle and pack lie."""
    import manifold3d as m
    sys.path.insert(0, str(ROOT / "mechanical/onshape"))
    import export

    def flat(q):
        if q[0] == "round":
            return m.CrossSection.circle(q[3], 64).translate(q[1:3])
        x, y = np.array(q).T
        return m.CrossSection([q if x @ np.roll(y, -1) > y @ np.roll(x, -1) else q[::-1]])          # it only fills what runs anticlockwise

    whole, last, glb = m.CrossSection.square(CASE["inside"][:2]), len(SHEETS) - 2, export.Glb()
    sheets = {f"Sheet {n}": (SHEETS[n - 1], SHEETS[n], m.CrossSection.batch_boolean([whole, *map(flat, CUTS.get(n, []))], m.OpType.Subtract)) for n in range(1, last + 1)}
    sheets |= {f"Under the lid {k}": (*SHEETS[-3:-1], flat(q)) for k, q in enumerate(UNDER_LID, 1)}
    middle = (SHEETS[-2] + SHEETS[-1]) / 2
    sheets |= {"Lid, lower sheet": (SHEETS[-2], middle, whole), "Lid, upper sheet": (middle, SHEETS[-1], whole)}
    ring, (x, y) = m.CrossSection.circle(2.4, 16).translate((23, 0)).revolve(64).rotate((90, 0, 0)), np.mean(LOOSE, 0)
    cable = m.Manifold.batch_boolean([ring.translate((x, y + 5 * k, SHEETS[-2] - 27)) for k in (-1, 0, 1)], m.OpType.Add)
    for unit, title, solids, look in (("foam", "Foam", {name: shape.extrude(high - low).translate((0, 0, low)) for name, (low, high, shape) in sheets.items()}, ((0.62, 0.67, 0.74, 1), 0.0, 0.95)),
                                      ("pocket", "In the pocket", {"Cable": cable}, ((0.05, 0.05, 0.05, 1), 0.0, 0.6))):
        node, look = glb.node(unit, extras={"unit": unit, "name": title}), glb.material(*look)
        for name, solid in solids.items():
            points, corners = water.helmet.solid(solid)
            glb.node(name, node, glb.mesh(name, [(*water.helmet.normals(points, corners), look, None)]), {"name": name})
    glb.doc["scenes"][0]["extras"] = {"inside": CASE["inside"], "sheets": SHEETS, "lies": {name: {"order": order, "place": place} for name, (order, place) in LIES.items()}}
    glb.save(ROOT / "docs/viewer/case-foam.glb")


def draw(found, at, foam_at):
    """The case cut open, from above and from the front, and what goggle and pack feel in each of the 26 falls."""
    INK, SOFTER, HAIR, FOAMY, METALLIC, PACK, STOPS, SPRINGS = "#191919", "#666666", "#dddddd", "#eeeeee", "#c7ccd3", "#a9cbf3", "#257de0", "#f47230"
    out, scale = [], 1.2
    wide, deep, high = CASE["inside"]

    def text(x, y, words, ink=INK, more=""):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}"{more}>{words}</text>')

    def edges(cells):
        grid = np.pad(ndimage.gaussian_filter(cells.astype(float), 0.8), 1)
        return [q - 0.5 for q in contourpy.contour_generator(z=grid.T).lines(0.5) if len(q) > 12]

    def cut(left, top, tall, layers, title):
        text(left, top - 12, title, more=' font-weight="bold"')
        for cells, ink in layers:
            path = "".join("M" + "L".join(f"{left + scale * x:.1f} {top + scale * (tall - y):.1f}" for x, y in line) + "Z" for line in edges(cells))
            out.append(f'<path d="{path}" fill="{ink}" fill-rule="evenodd" stroke="{SOFTER}" stroke-width="0.8"/>')
        out.append(f'<rect x="{left}" y="{top}" width="{scale * wide:.0f}" height="{scale * tall:.0f}" rx="6" fill="none" stroke="{INK}" stroke-width="2.5"/>')

    def solid(k, cells):
        return ndimage.binary_fill_holes(cells == k)

    z, y, left, right, top, middle = 140, 76, 20, 391, 40, ' text-anchor="middle"'
    cut(left, top, deep, [(foam_at[:, :, z], FOAMY), (solid(1, at[:, :, z]), METALLIC), (solid(2, at[:, :, z]), PACK)], "From above, cut through the sixth sheet")
    cut(right, top, high, [(foam_at[:, y], FOAMY), (solid(1, at[:, y]), METALLIC), (solid(2, at[:, y]), PACK)], "From the front, cut a little before the middle")
    for n in SHEETS[1:-1]:
        out.append(f'<path d="M{right} {top + scale * (high - n):.1f}h{scale * wide:.0f}" stroke="{SOFTER}" stroke-width="0.6" stroke-dasharray="3 3"/>')
    out.append(f'<path d="M{right - 6} {top + scale * (high - CASE["base"]):.1f}h{scale * wide + 12:.0f}" stroke="{INK}" stroke-width="1.5"/>')
    for x, y, words, turn in ((108, 80, "goggle", 0), (210, 90, "battery pack", -90), (39, 17, "cable", 0)):
        x, y = left + scale * x, top + scale * (deep - y)
        text(x, y, words, more=middle + (f' transform="rotate({turn} {x:.0f} {y:.0f})"' if turn else ""))
    text(right + scale * wide - 6, top + scale * (high - CASE["base"]) - 6, "lid", SOFTER, ' text-anchor="end"')
    base, row, apart, zero, unit = top + scale * high + 96, 34, 12, 150, 2.4
    text(left, base - 56, "The hardest jolt in each of the 26 falls, g", more=' font-weight="bold"')
    for k, (ink, words) in enumerate(((STOPS, "the case stops dead"), (SPRINGS, "the case springs back from the floor"))):
        out.append(f'<circle cx="{zero + 170 * k}" cy="{base - 35}" r="5" fill="{ink}"/>')
        text(zero + 10 + 170 * k, base - 30, words)
    for g in range(0, 226, 25):
        out.append(f'<path d="M{zero + unit * g:.0f} {base - 18}V{base + 6 * row + apart - 12}" stroke="{HAIR}"/>')
        text(zero + unit * g, base + 6 * row + apart + 6, f"{g}", SOFTER, middle)
    for i, (key, name) in enumerate((("goggle", "Goggle"), ("pack", "Battery pack"))):
        for j, celsius in enumerate(CELSIUS):
            y = base + (3 * i + j) * row + i * apart
            text(zero - 12, y + 5, (name + ", " if j == 0 else "") + f"{celsius} \u00b0C".replace("-", "\u2212"), more=' text-anchor="end"')
            for (stop, ink), off in zip((("stops dead", STOPS), ("springs back", SPRINGS)), (-7, 7)):
                each = found[stop][str(celsius)][key]["each"]
                out.extend(f'<circle cx="{zero + unit * g:.1f}" cy="{y + off:.1f}" r="4" fill="{ink}" fill-opacity="0.55" stroke="#ffffff" stroke-width="0.8"/>' for g in each)
                text(zero + unit * max(each) + 9, y + off + 5, f"{max(each)}")
    (ROOT / "docs/assets/img/case.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 {base + 6 * row + apart + 16:.0f}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def main(*args):
    if args == ("--test",):
        return test()
    when, path = (BEFORE, pathlib.Path(args[1])) if args[:1] == ("--before",) else (NOW, ROOT / "docs/viewer/goggle.glb")
    bodies, record, (carrier, mount) = [Body(path, name, when) for name in LIES], HERE / "case.json", bears(when)
    at, part, foam_at = pack_up(bodies)
    found, out = columns(bodies, at, part, foam_at), {"case": CASE["name"], "falls": len(ways()), "from m": FALL}
    for stop, back in (("stops dead", 0.0), ("springs back", BACK)):
        out[stop] = {}
        for celsius in CELSIUS:
            r = fall(bodies, found, celsius, back)
            most, goes_on = r["jolts"].max(0), -r["mount"] / bodies[0].kg / G
            row = {b.name: {"most g": round(float(most[:, i].max())), "half of the falls below": round(float(np.median(most[:, i]))), "worst on": side(r["falls"][most[:, i].argmax()]),
                            "room left mm": round(float(r["room"][:, i].min()), 1), "turns by, degrees": round(float(r["tilt"][:, i].max())), "each": [round(float(g)) for g in most[:, i]]} for i, b in enumerate(bodies)}
            row["pods' carrier, of what stretches it"] = round(float(r["carrier"].max()) / (carrier * PODS / 1000 * G), 2)
            row["mount's screws, of what stretches them"] = round(float((np.abs(goes_on) / np.where(goes_on > 0, mount[:, 1], mount[:, 0])).sum(2).max()), 2)
            row["thermal core, of its maker's tests"] = round(float(against(r["jolts"][:, :, 0], r["dt"], CORE).max()), 2)
            row["cells, of the UN's test"] = round(float(against(r["jolts"][:, :, 1], r["dt"], CELLS).max()), 2)
            out[stop][str(celsius)] = row
            print(f"The case {stop}, {celsius} C")
            for key, value in row.items():
                print(f"    {key}:", ", ".join(f"{k} {v}" for k, v in value.items() if k != "each") if isinstance(value, dict) else value)
    bare = [Body(path, name, when, without=PLUGS) for name in LIES]
    others = {"without the cable's plugs": (bare, pack_up(bare))} | {f"every hole cut {abs(k)} mm {'wider' if k > 0 else 'narrower'}": (bodies, pack_up(bodies, wider=k)) for k in (2, -2)}
    others["foam all round"] = bodies, pack_up(bodies, snug=True)
    jobs = {"as it should be": (bodies, found, 1), "foam 20 % harder": (bodies, found, 1.2), "foam 20 % softer": (bodies, found, 0.8),
            "2 mm of play all round": (bodies, [{**q, "air": q["air"] + 2} for q in found], 1)} | {name: (both, columns(both, *cells), 1) for name, (both, cells) in others.items()}
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        out["what it turns on"] = dict(zip(jobs, pool.map(hardest, jobs.values(), chunksize=1)))
    print("Hardest jolts of goggle and pack, g, and the least room, mm:", *(f"    {name}: {value}" for name, value in out["what it turns on"].items()), sep="\n")
    kept = json.loads(record.read_text()) if record.exists() else {}
    kept[when] = out
    record.write_text(json.dumps({v: kept[v] for v in (BEFORE, NOW) if v in kept}, indent=1) + "\n", encoding="utf-8")
    if when == NOW:
        draw(out, at, foam_at)
        pattern()
        scene()


if __name__ == "__main__":
    main(*sys.argv[1:])

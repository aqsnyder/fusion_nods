#!/usr/bin/env python3
"""Does every screw hold what pulls on it, and how tight is it turned?

    python3 mechanical/strength/tight.py             # tight.json beside this file; five minutes
    python3 mechanical/strength/tight.py --next      # the same for the model's next version: run it through ../onshape/local.py, with that version's own STEP files in ../parts

strength.py asks what the metal bears, and counts the screws as a part of what they stand in. Here each screw is a spring as stiff as its shank, which pulls at its head and
can't push. A dowel holds only across, and the part may lift off what it stands on. So every screw gets its own share: of the pods in a knock, of the whole goggle at its
mount, of the air that stays inside in an aircraft's hold. Beside it stands what a screw of its metal bears, and how hard it clamps when it is turned as tight as we ask.
How a fall goes on when the part under the screws has begun to bend is bend.py's. What this leaves out stands in README.md.

Needs what strength.py needs.
"""
import json
import math
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import strength
from strength import CRASH, HERE, HOLD, KNOCK, WRONG

METAL = {   # MPa: where a screw stretches for good and where it tears, at the least; its modulus
    "stainless steel, class 50": (210, 500, 193000),        # ISO 3506-1. Shops that sell "18-8" or "A4" and name no class don't promise more
    "titanium, grade 5": (828, 895, 114000),                # ASTM B348
    "A286 steel": (655, 1103, 200000),                      # AMS 5737, and 160 ksi for screws by NAS1352N
}
ORDINARY, TITANIUM, A286 = METAL
WEAK = 0.8                  # a countersunk or low head tears off before its thread does (ISO 10642)
THREAD = {  # mm: pitch, diameter at its flanks, the section that counts (mm2), half the mean diameter on which its head rubs
    "M1.6": (0.35, 1.373, 1.27, 1.2), "M2": (0.40, 1.740, 2.07, 1.5), "M2.5": (0.45, 2.208, 3.39, 1.85), "M3": (0.5, 2.675, 5.03, 2.175), "No. 4-40": (0.635, 2.433, 3.90, 2.0),
}
RUBS = 0.12, 0.30           # how much threads and heads rub, wet with thread locker: at the least and at the most
DRIVER = 0.06               # a torque screwdriver turns so much more or less than it says
FULL = 0.95                 # of what it takes to stretch it, tension and twist together, no screw gets more from the driver, however little it rubs
STIFF = 20000               # N/mm3: a face on its neighbour, as in strength.py
FREE = 2                    # a screw stretches over so many diameters
SIZE = 2.0                  # mm: the elements. The pulls change by 2 % with finer ones

# How tight: N m
TURN = {("M1.6", ORDINARY): 0.06, ("M2", ORDINARY): 0.12, ("M2.5", ORDINARY): 0.24, ("No. 4-40", ORDINARY): 0.3,
        ("M2", TITANIUM): 0.12, ("M2.5", TITANIUM): 0.45, ("M3", TITANIUM): 0.45, ("No. 4-40", A286): 0.45}

# What is held: thread, head, metal, how many screws. Today's parts list asks for ordinary screws everywhere
TODAY = {
    "Pod carrier": ("M2.5", "countersunk", ORDINARY, 4),
    "Mount bridge": ("M2.5", "pan", ORDINARY, 4),
    "Mount shoe": ("No. 4-40", "socket", ORDINARY, 4),
    "Rear cover": ("M1.6", "countersunk", ORDINARY, 4),
    "Rear cover, sealing screws": ("M2", "pan", ORDINARY, 2),
    "Bottom cover, sealing screws": ("M2", "pan", ORDINARY, 4),
    "Button lid": ("M1.6", "countersunk", ORDINARY, 4),
    "Pod covers": ("M1.6", "countersunk", ORDINARY, 8),
    "Battery lid": ("M2", "pan", ORDINARY, 8),
}
NEXT = {
    "Pod carrier, rear screws": ("M3", "socket", TITANIUM, 2),
    "Pod carrier, front screws": ("M2.5", "countersunk", TITANIUM, 2),
    "Mount bridge": ("M2.5", "low", TITANIUM, 4),
    "Mount shoe": ("No. 4-40", "socket", A286, 4),
    "Battery lid": ("M2", "socket", TITANIUM, 7),
}
GAS = {"next": 0.35}        # MPa in the battery's case while a cell fails, by ../heat/cell.py. Today's lid flies off whatever holds it
JOINTS = {"today": TODAY, "next": NEXT | {name: q for name, q in TODAY.items() if name not in NEXT and name != "Pod carrier"}}
COVERS = {"rear cover": (0, -1, 0), "bottom cover": (0, 0, 1), "button lid": (-1, 0, 0), "pod cover": (0, 1, 0), "battery lid": (0, 1, 0)}       # how their screws pull them: x left, back, up


# ---------------------------------------------------------------- a screw by itself
def bears(joint):
    """The pull at which one of its screws stretches for good and at which it tears, N."""
    thread, head, metal, _ = joint
    return THREAD[thread][2] * METAL[metal][0], THREAD[thread][2] * METAL[metal][1] * (WEAK if head in ("countersunk", "low") else 1)


def clamps(thread, head, torque, rubs):
    """How hard a torque makes it clamp, N; and what share of its strength that takes, tension and twist together, for 1 MPa. As VDI 2230 has it."""
    pitch, flank, section, under = THREAD[thread]
    under *= math.sqrt(2) if head == "countersunk" else 1   # the slope of its seat presses that much harder
    F = 1000 * torque / (pitch / 2 / math.pi + 1.155 / 2 * rubs * flank + rubs * under)
    across = math.sqrt(4 * section / math.pi)
    twist = 1.5 * flank / across * (pitch / math.pi / flank + 1.155 * rubs)
    return F, F / section * math.sqrt(1 + 3 * twist ** 2)


def shank(joint):
    """How stiff one of its screws is along itself, N/mm."""
    thread, _, metal, _ = joint
    return METAL[metal][2] * THREAD[thread][2] / FREE / math.sqrt(4 * THREAD[thread][2] / math.pi)


def together(pull, across):
    """The pull that is as hard on a screw as a pull and a push across at the same time."""
    return np.hypot(pull, math.sqrt(3) * np.asarray(across))


def worst(pull, across):
    """The screw that has most to bear: its pull and what goes across on it, N."""
    i = int(np.argmax(together(pull, across)))
    return [round(float(pull[i])), round(float(across[i]))]


# ---------------------------------------------------------------- a part on its screws
def along(part, faces, stiff, way):
    """Springs on faces that give only along one way, N/mm3: for each edge of a face its own, (3, faces), or one for all."""
    import scipy.sparse as sp
    d, k = part.dofs[:, :, faces], np.broadcast_to(stiff, (3, len(faces))) * part.area[faces] / 3
    rows, cols, vals = [], [], []
    for a, b in ((a, b) for a in range(3) for b in range(3) if way[a] * way[b]):
        rows.append(d[a].ravel()), cols.append(d[b].ravel()), vals.append((k * way[a] * way[b]).ravel())
    return sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=part.K.shape)


class Held:
    """What holds a part. stands: the faces that lean on its neighbour or can come to, and how far each has to go; they may lift off again. screws: for each the faces that it
    holds, way: how a screw pulls the part, stiff: how stiff each is, N/mm; they can't push. pins: the walls of dowel holes, which hold in every direction across. What the
    faces rub isn't counted."""

    def __init__(self, part, stands, screws=(), way=(0, 0, -1), stiff=(), pins=()):
        import scipy.sparse as sp
        self.part, (self.rest, self.gap), self.screws, self.way, self.stiff = part, stands, screws, np.array(way, float), np.array(stiff, float)
        self.area = [part.area[s].sum() for s in screws]
        self.touch, self.pulls = np.broadcast_to(self.gap[self.rest] == 0, (3, len(self.rest))), [np.ones((3, len(s)), bool) for s in screws]        # each edge of a face by itself
        self.fixed = sp.identity(part.K.shape[0], format="csr") * 1e-3
        if len(pins):
            self.fixed = self.fixed + part.springs(pins, np.full(len(part.area), STIFF))
        for s, a, k in zip(screws, self.area, self.stiff):  # sideways a short shank is about a third as stiff as along itself
            for side in np.eye(3)[self.way == 0]:
                self.fixed = self.fixed + along(part, s, k / 3 / a, side)

    def springs(self):
        """The springs that hold it now, and the push of those faces that have had a gap to cross."""
        part, k = self.part, np.zeros((3, len(self.part.area)))
        k[:, self.rest] = STIFF * self.touch
        K = self.fixed + part.springs(self.rest, k)
        for s, a, stiff, pulls in zip(self.screws, self.area, self.stiff, self.pulls):
            K = K + along(part, s, stiff / a * pulls, self.way)
        return K.tocsr(), part.load((k * np.where(k > 0, self.gap, 0))[..., None] * part.normal)

    def heads(self, u):
        """What each edge of the faces under each screw's head pulls with, N; below nothing where it would push."""
        return [-k / a * self.part.area[s] / 3 * np.einsum("cef,c->ef", u[self.part.dofs[:, :, s]], self.way) for s, a, k in zip(self.screws, self.area, self.stiff)]

    def settled(self, u):
        """Looks what touches now and which heads pull. True when hardly any force was counted wrongly by what touched and pulled until now."""
        deep = self.part.deep(u, self.rest, self.gap)
        force = [STIFF * self.part.area[self.rest] / 3 * deep, *self.heads(u)]
        now, before = [q > 0 for q in force], [self.touch, *self.pulls]
        self.touch, *self.pulls = now
        return sum(abs(q[a != b]).sum() for q, a, b in zip(force, now, before)) <= WRONG * sum(q[a].sum() for q, a in zip(force, now))

    def shares(self, u):
        """What each screw pulls with, and what goes across on it, N."""
        moves = [np.einsum("cef,f->c", u[self.part.dofs[:, :, s]], self.part.area[s]) / 3 / a for s, a in zip(self.screws, self.area)]
        return np.array([np.maximum(q, 0).sum() for q in self.heads(u)]), np.array([np.linalg.norm(k / 3 * m[self.way == 0]) for k, m in zip(self.stiff, moves)])


def carry(held, f):
    """What each screw pulls with, and what goes across on it, N, when the part takes the forces f and nothing in it yields."""
    from pypardiso import spsolve
    for _ in range(40):
        K, push = held.springs()
        u = spsolve((held.part.K + K).tocsr(), f + push)
        if held.settled(u):
            return held.shares(u)
    sys.exit("the faces that touch still change after 40 rounds")


def each(beside, *names):
    """The faces of every screw by itself, from left to right."""
    near = beside.near(*names)
    return [np.flatnonzero(near & (beside.number == n)) for n in np.unique(beside.number[near])]


# ---------------------------------------------------------------- the joints
def standing(when):
    """The pod carrier, what holds it, and to which joint each of its screws belongs."""
    part = strength.Part("FN-125", "7075-T6", SIZE)
    beside = strength.Beside(part, strength.cells_of(("Sensor housing", "Screw M2.5 x 8", "Screw M3 x 8", "Pod carrier", "Dowel pin")))
    screws = each(beside, "Screw M*")
    joints = [next(name for name, (thread, *_) in JOINTS[when].items() if name.startswith("Pod carrier") and beside.name[s[0]].startswith(f"Screw {thread} ")) for s in screws]
    return part, Held(part, beside.rest("Sensor housing"), screws, (0, 0, -1), [shank(JOINTS[when][j]) for j in joints], np.flatnonzero(beside.near("Dowel*", within=0.36))), joints


def by_joint(joints, pull, across):
    """{joint: the worst of its screws}"""
    return {name: worst(*(q[[j == name for j in joints]] for q in (pull, across))) for name in sorted(set(joints))}


def carrier(when, first):
    """Both pods in a knock, in every fourth of twelve directions."""
    part, held, joints = standing(when)
    out = {}
    for a, way in strength.ways()[first::4]:
        for name, q in by_joint(joints, *carry(held, part.load(strength.on_the_pins(part, a)[0]))).items():
            out.setdefault(name, {})[way] = q
            print(f"    {name}, {KNOCK} g on the pods, {way}: {q} N", flush=True)
    return out


def mount(when, *ways):
    """The whole goggle at its mount, stopped dead: the bridge on the housing, and the shoe on the bridge."""
    part = strength.Part("FN-126", "7075-T6", SIZE)
    beside = strength.Beside(part, strength.cells_of(("Sensor housing", "Screw M2.5 x 6", "Mount bridge", "Dovetail", "Shoe screw")))
    foot, seat = np.flatnonzero(beside.near("Sensor housing", "Screw M2.5*")), np.flatnonzero(beside.near("Dovetail*", "Shoe screw*"))
    out = {"Mount bridge": {}, "Mount shoe": {}}
    for name in ways:
        d = {"down": (0, 0, -1), "up": (0, 0, 1), "ahead": (0, 1, 0), "back": (0, -1, 0), "sideways": (1, 0, 0)}[name]
        for joint, faces, sign, under, screws, way in (("Mount bridge", seat, -1, "Sensor housing", "Screw M2.5*", (0, 0, -1)), ("Mount shoe", foot, 1, "Dovetail*", "Shoe screw*", (0, 0, 1))):
            screws = each(beside, screws)
            held = Held(part, beside.rest(under), screws, way, [shank(JOINTS[when][joint])] * len(screws))
            out[joint][name] = worst(*carry(held, sign * part.load(strength.handed_on(part, faces, d))))
            print(f"    {joint}, {CRASH} g on the goggle, {name}: {out[joint][name]} N", flush=True)
    return out


def covers(when, *names):
    """What the air inside does to the covers' screws in an aircraft's hold, and the gas of a failing cell to those of the battery's lid."""
    out = {}
    for name in names:
        space = strength.unit(strength.PARTS[name][1])
        part, beside, one = strength.under_water(name, space, SIZE)
        rests, reach = strength.PARTS[name][-1], strength.reaching(beside, space, strength.PARTS[name][-1][0])
        screws = [reach[beside.number[reach] == n] for n in np.unique(beside.number[reach])]
        joints = [next(k for k in JOINTS[when] if k.lower().startswith(name) and k.endswith("sealing screws") == beside.name[s[0]].startswith("Sealing")) for s in screws]
        for case, inside in [("aircraft hold", -HOLD)] + [("failing cell", GAS[when])] * (name == "battery lid" and when in GAS):
            pull, across = carry(Held(part, beside.rest(*rests), screws, COVERS[name], [shank(JOINTS[when][j]) for j in joints]), part.load(-inside * one))
            for joint in sorted(set(joints)):
                thread, head, metal, _ = JOINTS[when][joint]
                pick = [j == joint for j in joints]
                if head != "countersunk":       # what goes across comes from the cover's bending alone, so a flat head slides instead of passing on more than it rubs
                    across = np.minimum(across, RUBS[1] * np.maximum(pull, clamps(thread, head, TURN[thread, metal] * (1 - DRIVER), RUBS[1])[0]))
                out.setdefault(joint, {})[case] = worst(pull[pick], across[pick])
                print(f"    {joint}, {case}: {out[joint][case]} N", flush=True)
    return out


def one(job):
    import os
    os.environ["MKL_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
    return globals()[job[0]](*job[1:])


def judge(name, joint, loads):
    """A joint's row: its torque, what it clamps with at the least and at the most, the worst that one of its screws gets, and how many times that could grow until the screw
    stretches for good, or its head tears off before, and until it tears."""
    thread, head, metal, count = joint
    when, (pull, across) = max(loads.items(), key=lambda q: together(*q[1]))
    least, most = (clamps(thread, head, TURN[thread, metal] * (1 + s * DRIVER), r) for s, r in ((-1, RUBS[1]), (1, RUBS[0])))
    if most[1] > FULL * METAL[metal][0]:
        sys.exit(f"{name}: {TURN[thread, metal]} N m is too much for its screws: {most[1] / METAL[metal][0]:.2f} of what stretches them")
    stretches, tears = bears(joint)
    return {"screws": count, "thread": thread, "head": head, "metal": metal, "Nm": TURN[thread, metal], "clamps_N": [round(least[0]), round(most[0])], "full": round(most[1] / METAL[metal][0], 2),
            "when": when, "pull_N": pull, "across_N": across, "stretches_N": round(stretches), "tears_N": round(tears),
            "times": round(min(stretches, tears) / together(pull, across), 2), "torn_at": round(tears / together(pull, across), 2)}


def main(*args):
    record = HERE / "tight.json"
    found = json.loads(record.read_text()) if record.exists() else {}
    when = "next" if "--next" in args else "today"
    jobs = [("covers", when, "battery lid"), *(("carrier", when, k) for k in range(4)), ("mount", when, "down", "up"), ("mount", when, "ahead", "back", "sideways"),
            ("covers", when, "rear cover", "button lid"), ("covers", when, "bottom cover", "pod cover")]
    loads = {}
    with ProcessPoolExecutor(4, max_tasks_per_child=1, mp_context=multiprocessing.get_context("spawn")) as pool:
        for part in pool.map(one, jobs):
            for name, q in part.items():
                loads.setdefault(name, {}).update(q)
    found[when] = {"joints": {name: judge(name, joint, loads[name]) for name, joint in JOINTS[when].items()}, "loads": loads}
    for name, q in found[when]["joints"].items():
        print(f"{name:28} {q['screws']} x {q['thread']:8} {q['metal']:25} {q['Nm']} N m clamps with {q['clamps_N'][0]} to {q['clamps_N'][1]} N ({q['full']}); {q['when']}: {q['pull_N']} N, across"
              f" {q['across_N']}; stretches at {q['stretches_N']} N, tears at {q['tears_N']}: {q['times']} times that, torn at {q['torn_at']}")
    record.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])

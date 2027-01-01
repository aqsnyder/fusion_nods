#!/usr/bin/env python3
"""What gives when the goggle falls, and does a screw tear before? The chain that holds the eyepieces, followed until the fall is used up.

    python3 mechanical/strength/bend.py                 # bend.json beside this file, and docs/assets/img/bend.svg; half an hour
    python3 mechanical/strength/bend.py carrier 120     # one part of it (carrier, pod, housing, shoe), in some directions: its rows take the place of the old ones
    python3 mechanical/strength/bend.py --test          # a hollow ball under pressure, held against the formula

strength.py stops where a part begins to yield. A fall doesn't: out of 1.5 m the two eyepieces bring 1.7 J with them, and when the goggle is stopped dead, what holds them has
to take that up. So the pod carrier and the pods' own lugs are loaded here in steps past their yield stress, the carrier on its screws and its dowels and on a housing that it
can lift off, the pods on the pins that carry them. All of them feel the same knock at the same time. So for every knock their work adds up, and where it comes to that of the
fall, the fall is over. What a screw has to hold then, and how far the metal is stretched, is what we want to know. What this leaves out stands in README.md. bend.json also
keeps the rows of the version before, for the picture: those are calculated again only in a checkout of that version, for they take its STEP files.

One fall in four lands on the mount's shoe instead (dent.py). Then all of the goggle hangs on the mount bridge, and "shoe" asks from what knock on a screw under its two ends tears.

Needs what strength.py needs.
"""
import functools
import json
import math
import multiprocessing
import pathlib
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import strength
import tight
from layout import BEFORE, NOW
from strength import G, HERE, KNOCK, ROOT, calls, layout, seal

METAL = {"7075-T6": (503, 572, 0.11), "6061-T6": (276, 310, 0.12)}      # MPa: where it yields and where it tears; how far it stretches until then
PIN = 3.0, 200000, 1740                     # mm, MPa: an eye-spacing pin of 440C, hardened to 56 HRC: how thick, its modulus, where it bends for good
LUGS = (13.2, 17.0), (47.0, 50.0)           # the carrier's two lugs on each side, mm from the middle
POD = {BEFORE: ((9, 0), (9, 0)), NOW: ((9, 0.1375), (10, 0))}     # the pod's lugs on rear and front pin, mm: half their width, and how far their hole goes on to both sides along the line between the pins (D-137)
OLDER = "M2.5", "countersunk", tight.ORDINARY, 4      # what held the carrier in the version before
SPACING = 58, 60, 62, 64, 66, 68, 70, 72    # mm between the eyes: how far apart the pods stand
BED = 50000                                 # N/mm for each mm of a pin's length: aluminium round steel. Half or twice of it changes a pin's stress by a tenth
WAYS = 0, 60, 90, 120, 150, 180, 300        # degrees from ahead over up: where a rear or a front screw has most to hold, and straight ahead
STEPS = range(300, 3001, 300)               # g
FALL = 1.5                                  # m (ENV-9)
GAP = 2                                     # mm between a pod and the rear cover of the housing
CORNER = np.array([12.7, 125.1, 53])        # x, ahead, up, mm: the corner of the mount's shoe that meets the floor in most of the falls that land on the shoe
ENDS = {"Mount bridge": ("Sensor housing", "Screw M2.5*"), "Mount shoe": ("Dovetail*", "Shoe screw*")}       # the bridge's two joints: what it stands on, and its four screws
NONE = ", no ridge"                          # and the first of them as it was until v0.15.3


# ---------------------------------------------------------------- metal past its yield stress
class Yielding:
    """A part whose metal may yield: by von Mises, and from its yield stress on it hardens evenly up to its tensile strength."""

    def __init__(self, part, first, last, stretch):
        import scipy.sparse as sp
        self.part, self.first, self.harder = part, first, (last * (1 + stretch) - first) / stretch
        self.shear, self.bulk = part.E / 2 / (1 + part.nu), part.E / 3 / (1 - 2 * part.nu)
        basis = part.basis
        self.shape = basis.dx.shape
        at, rows, cols, vals = 6 * np.arange(basis.dx.size).reshape(self.shape), [], [], []
        for j, dofs in enumerate(basis.element_dofs):       # the strain in every point from the movements: xx, yy, zz, and the angles xy, yz, xz
            grad = np.broadcast_to(basis.basis[j][0].grad, (3, 3, *self.shape))
            for c, (a, b) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
                v = grad[a, b] if a == b else grad[a, b] + grad[b, a]
                if v.any():
                    rows.append((at + c).ravel()), cols.append(np.broadcast_to(dofs[:, None], self.shape).ravel()), vals.append(v.ravel())
        self.strain = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(6 * basis.dx.size, part.K.shape[0]))
        self.back, self.weigh = self.strain.T.tocsr(), np.repeat(basis.dx.ravel(), 6)
        self.stays, self.worked = np.zeros((basis.dx.size, 6)), np.zeros(basis.dx.size)          # the strain that stays, and how much of it there has been in all

    @staticmethod
    def split(e):
        """What changes the volume, and the rest."""
        middle = e[:, :3].sum(1)
        rest = e.copy()
        rest[:, :3] -= middle[:, None] / 3
        return middle, rest

    def stress(self, u):
        """Stress in every point after these movements, MPa; the strain that would stay and how much there would be in all; and what stiffness() needs."""
        middle, rest = self.split((self.strain @ u).reshape(-1, 6) * [1, 1, 1, 0.5, 0.5, 0.5] - self.stays)
        s = 2 * self.shear * rest
        size = np.sqrt((s[:, :3] ** 2).sum(1) + 2 * (s[:, 3:] ** 2).sum(1))
        mises = math.sqrt(1.5) * size
        more = np.maximum(0, mises - self.first - self.harder * self.worked) / (3 * self.shear + self.harder)
        way, left = s / np.maximum(size, 1e-12)[:, None], 1 - 3 * self.shear * more / np.maximum(mises, 1e-12)
        s *= left[:, None]
        s[:, :3] += (self.bulk * middle)[:, None]
        return s, self.stays + math.sqrt(1.5) * more[:, None] * way, self.worked + more, (way, left, more > 0)

    def stiffness(self, du, state):
        """The change of stress that a small further movement brings."""
        way, left, yields = state
        middle, rest = self.split((self.strain @ du).reshape(-1, 6) * [1, 1, 1, 0.5, 0.5, 0.5])
        along = (way[:, :3] * rest[:, :3]).sum(1) + 2 * (way[:, 3:] * rest[:, 3:]).sum(1)
        s = 2 * self.shear * (left[:, None] * rest - (np.where(yields, 1 / (1 + self.harder / 3 / self.shear) - (1 - left), 0) * along)[:, None] * way)
        s[:, :3] += (self.bulk * middle)[:, None]
        return s

    def balance(self, stress):
        return self.back @ (self.weigh * stress.ravel())

    def under(self, held, f, shares):
        """Loads it step by step with these shares of the forces f. After each step: the share, the movements, the work of the load so far, J, and whether it has come to rest."""
        from pypardiso import PyPardisoSolver
        from scipy.sparse.linalg import LinearOperator, gmres
        n, solver = len(f), PyPardisoSolver()
        u, work, before = np.zeros(n), 0.0, 0.0
        for share in shares:
            start, step, slope = u, np.zeros(n), 0.0
            for _ in range(60):                             # Newton's steps. What touches and which screws pull is looked at anew in each
                settled = u.any() and held.settled(u)
                springs, push = held.springs()
                stress, stays, worked, state = self.stress(u)
                r = share * f + push - self.balance(stress) - springs @ u
                rests = settled and np.linalg.norm(r) < 1e-4 * np.linalg.norm(share * f)
                if rests:
                    break
                if r @ step < -slope / 2:                   # gone too far: back to about where the work of the step has its least
                    part = slope / (slope - r @ step)
                    u, step, slope = u - (1 - part) * step, part * step, part * slope
                    continue
                K = (self.part.K + springs).tocsr()
                solver.factorize(K)
                now = LinearOperator((n, n), matvec=lambda x: self.balance(self.stiffness(x, state)) + springs @ x)
                step = gmres(now, r, M=LinearOperator((n, n), matvec=lambda x: solver.solve(K, x)), rtol=1e-2, restart=30, maxiter=2)[0]
                u, slope = u + step, r @ step
            work += (before + share) / 2 * f @ (u - start) / 1000
            self.stays, self.worked, before = stays, worked, share
            yield share, u, work, rests


def test():
    """A hollow ball, 10 and 20 mm wide, that yields up to seven tenths of its radius: how far its skin moves by the formula (Hill), and here."""
    import gmsh
    (first, _, _), (E, nu, _) = METAL["6061-T6"], strength.STUFF["6061-T6"]
    a, b, c = 5.0, 10.0, 7.0                                # inside, outside, and how far out it yields, radii
    with tempfile.TemporaryDirectory() as folder:
        (pathlib.Path(folder) / "mechanical/parts").mkdir(parents=True)
        gmsh.initialize(["-nopopup"], interruptible=False)
        gmsh.option.setNumber("General.Verbosity", 1)
        gmsh.model.occ.cut([(3, gmsh.model.occ.addSphere(0, 0, 0, b))], [(3, gmsh.model.occ.addSphere(0, 0, 0, a))])
        gmsh.model.occ.synchronize()
        gmsh.write(f"{folder}/mechanical/parts/ball.step")
        gmsh.finalize()
        strength.ROOT = pathlib.Path(folder)
        part = strength.Part("ball", "6061-T6", 1.3)
    inside = np.linalg.norm(part.middle, axis=1) < (a + b) / 2
    pressure = first * (2 * math.log(c / a) + 2 / 3 * (1 - (c / b) ** 3))
    f = part.load(np.where(inside[:, None], -part.normal, 0) * pressure)
    ball = Yielding(part, first, first / 1.12, 0.12)        # without hardening, as the formula has it
    none = np.array([], int)
    *_, (_, u, _, rests) = ball.under(tight.Held(part, (none, np.zeros(len(part.area)))), f, (0.6, 0.8, 1))
    out = np.linalg.norm(part.mesh.p, axis=0) > b - 0.01
    here = (u[part.basis.nodal_dofs][:, out] * part.mesh.p[:, out]).sum(0).mean() / b
    a, b = (abs((part.middle * part.normal).sum(1) * part.area)[q].sum() ** (1 / 3) / (4 * math.pi) ** (1 / 3) for q in (inside, ~inside))       # flat faces cut a little off a ball
    low, c = a, b
    for _ in range(50):
        low, c = ((low + c) / 2, c) if 2 * math.log((low + c) / 2 / a) + 2 / 3 * (1 - ((low + c) / 2 / b) ** 3) < pressure / first else (low, (low + c) / 2)
    want = first * c ** 3 * (1 - nu) / E / b ** 2
    print(f"a hollow ball that yields up to seven tenths of its radius: its skin moves {here:.5f} mm, by the formula {want:.5f}: {here / want - 1:+.1%}" + ("" if rests else ", BUT IT HAS NOT COME TO REST"))
    return abs(here / want - 1) if rests else 1


# ---------------------------------------------------------------- the chain, part by part
def rows(part, metal, held, f, more=lambda u: {}, most=2.4):
    """One row for each step until it has taken up more than a fall brings, or stretches farther than its metal can."""
    out = []
    for share, u, work, rests in metal.under(held, f, [g / KNOCK for g in STEPS]):
        i = int(np.argmax(metal.worked)) // metal.shape[1]
        at = part.mesh.p[:, part.mesh.t[:, i]].mean(1)
        far = np.linalg.norm(u[part.basis.nodal_dofs], axis=0).max()
        out.append({"g": round(share * KNOCK), "J": round(float(work), 3), "mm": round(float(far), 2), "stretched": round(float(metal.worked.max()), 4), "at": [round(float(q), 1) for q in at * [1, -1, 1]],
                    "yielded": round(float(((metal.worked > 1e-4) * metal.weigh[::6]).sum() / metal.weigh[::6].sum()), 3)} | more(u))
        print("   ", out[-1], flush=True)
        if not rests or work > most or metal.worked.max() > 0.12 or far > 6:
            break
    return out if rests else out[:-1]


def carrier(a):
    """The pod carrier with both pods on it."""
    part, held, joints = tight.standing()
    f = part.load(strength.on_the_pins(part, a)[0])
    return rows(part, Yielding(part, *METAL["7075-T6"]), held, f, lambda u: {"screws": tight.by_joint(joints, *held.shares(u))})


def pod(a):
    """A pod on its two pins: its lugs, and the wall under them."""
    from skfem import LinearForm
    part, v, call = strength.Part("FN-101", "6061-T6", 1.8), layout.evaluate(), calls.session()
    eid = seal.model.elements(call)[seal.model.STUDIOS["pod"][0]]
    names = {p["partId"]: p["name"] for p in call("GET", f"/parts{seal.model.BASE}/e/{eid}")}
    bodies = call("GET", f"/partstudios{seal.model.BASE}/e/{eid}/massproperties?massAsGroup=false")["bodies"]
    parts = [(names[k], 1000 * m["mass"][0], np.array(m["centroid"][:3]) * [1000, -1000, 1000]) for k, m in bodies.items() if k in names]
    solids = list(seal.model.solids(call, seal.model.elements(call), "pod"))
    seal.CELL = strength.CELL
    beside = strength.Beside(part, (*seal.fill(solids, exact=True), [n for n, _ in solids], [s for _, s in solids]))
    way = np.array([0, math.cos(math.radians(a)), math.sin(math.radians(a))])
    f = sum(LinearForm(lambda w, _, c=c: w[c]).assemble(part.basis) * way[c] * (1, -1, 1)[c] for c in range(3)) * next(g for n, g, _ in parts if n == "Pod body") / part.basis.dx.sum() * KNOCK * G
    box = np.median([c[1] for n, _, c in parts if n == "Display carrier"]) - 4                                # what lies ahead of there hangs on the box, the rest on the lens cell
    for ahead, faces in ((True, beside.near("Display carrier", "Pod cover", "Screw*", within=0.36)), (False, beside.near("Lens cell", within=0.36))):
        here = [(g, c) for n, g, c in parts if n != "Pod body" and (c[1] > box) == ahead]
        g = sum(q for q, _ in here)
        f = f + part.load(strength.handed(part, np.flatnonzero(faces), KNOCK * G * g * way, sum(q * c for q, c in here) / g))
    pins = [np.array([v[f"pin{k}_f"], v[f"pin{k}_z"]]) for k in (1, 2)]
    line, bores, gaps = (pins[1] - pins[0]) / np.linalg.norm(pins[1] - pins[0]), [], np.zeros(len(part.area))
    for at, (half, longer) in zip(pins, POD[NOW]):
        bores.append(np.flatnonzero((np.hypot(-part.middle[:, 1] - at[0], part.middle[:, 2] - at[1]) < 1.7) & (abs(part.middle[:, 0]) < half + 0.05) & (abs(part.normal[:, 0]) < 0.2)))
        gaps[bores[-1]] = longer * abs(part.normal[bores[-1]][:, 1:] * [-1, 1] @ line)      # so far a slot's ends stand from the pin
    return rows(part, Yielding(part, *METAL["6061-T6"]), tight.Held(part, (np.concatenate(bores), gaps)), f)


@functools.cache
def pin(spacing, half):
    """An eye-spacing pin as a beam in its two lugs and in the pod's, of that half width, for 1 N: its highest stress, MPa, and how far the pod moves, mm."""
    d, E, _ = PIN
    step = 0.25
    x = np.arange(LUGS[0][0], LUGS[1][1] + step / 2, step)
    n = len(x)
    I, K = math.pi * d ** 4 / 64, np.zeros((2 * n + 2, 2 * n + 2))                          # of every place its deflection and its slope; then those of the pod's lug
    bends = np.array([[-6, -4 * step, 6, -2 * step], [6, 2 * step, -6, 4 * step]]) / step ** 2
    k = E * I / step ** 3 * np.array([[12, 6 * step, -12, 6 * step], [6 * step, 4 * step ** 2, -6 * step, 2 * step ** 2], [-12, -6 * step, 12, -6 * step], [6 * step, 2 * step ** 2, -6 * step, 4 * step ** 2]])
    for i in range(n - 1):
        K[2 * i:2 * i + 4, 2 * i:2 * i + 4] += k
    for i, at in enumerate(x):
        share = BED * step * (0.5 if i in (0, n - 1) else 1)
        if any(low - 1e-9 <= at <= high + 1e-9 for low, high in LUGS):
            K[2 * i, 2 * i] += share
        if abs(at - spacing / 2) < half + 1e-9:
            v = np.zeros(2 * n + 2)
            v[[2 * i, -2, -1]] = 1, -1, spacing / 2 - at
            K += share * np.outer(v, v)
    f = np.zeros(2 * n + 2)
    f[-2] = 1
    u = np.linalg.solve(K, f)
    most = max(abs(E * I * bends @ u[2 * i:2 * i + 4]).max() for i in range(n - 1))
    return most / (math.pi * d ** 3 / 32), u[-2]


def housing(pull, a, g):
    """The housing when the carrier's rear screws pull at their threads with this, N, the carrier leans on it with the toes of its feet, and its dowels push: g on both pods, in that direction."""
    part = strength.Part("FN-111", "6061-T6", 1.6)
    beside = strength.Beside(part, strength.cells_of(("Sensor housing", "Screw M2.5 x 8", "Screw M3 x 8", "Pod carrier", "Dowel pin")))
    x, f, _ = (part.middle * [1, -1, 1]).T
    way = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * strength.weight("pod")[0] * g * G                          # both pods
    threads = tight.each(beside, "Screw M*")
    back = sorted(threads, key=lambda s: f[s].mean())[:2]
    lies = beside.near("Pod carrier") & (part.normal[:, 2] > 0.9)
    toes = lies & (f > f[lies].max() - 1.5)
    dowels = beside.near("Dowel*", within=0.36)
    t = np.zeros((len(x), 3))
    for s in back:
        t[s, 2] += pull / part.area[s].sum()
    t[toes, 2] -= (2 * pull - way[1]) / part.area[toes].sum()
    t[dowels, 1] -= way[0] / part.area[dowels].sum()
    u = part.solve(part.load(t), free=True)
    v, dx = part.stress(u)
    i = int(np.argmax((v * dx).sum(1) / dx.sum(1)))
    row = {"pull_N": round(pull), "g": round(g), "MPa": round(float((v[i] * dx[i]).sum() / dx[i].sum())), "at": [round(float(q), 1) for q in part.mesh.p[:, part.mesh.t[:, i]].mean(1) * [1, -1, 1]],
           "under_toes_MPa": round(float((2 * pull - way[1]) / part.area[toes].sum())), "limit": part.limit}
    print("   ", row, flush=True)
    return row


def shoe(end, ridge=True):
    """The goggle lands on a front corner of its mount's shoe: what one joint of the bridge has to bear, "Mount bridge" on the housing or "Mount shoe", and the metal beside it, while the
    bridge's other end stays stiff. On the housing its foot leans on the ridge behind it, against which it is pushed when it is screwed on. Or is there none?"""
    part = strength.Part("FN-126", "7075-T6", 1.6)
    beside = strength.Beside(part, strength.cells_of(("Sensor housing", "Screw M2.5 x 6", "Mount bridge", "Dovetail", "Shoe screw")))
    below, other = end == "Mount bridge", np.flatnonzero(beside.near(*ENDS[next(e for e in ENDS if e != end)]))
    rest, gap = beside.rest(ENDS[end][0])
    leans = below & (part.normal[rest][:, 1] > 0.95) & (gap[rest] < 0.1)
    gap[rest[leans]] = 0 if ridge else 9
    g, middle = strength.weight("pod", "camera", "head")
    way = (middle - CORNER) / np.linalg.norm(middle - CORNER)                               # so the floor pushes
    f = part.load(strength.handed(part, other, KNOCK * G * g * way, CORNER) if below else strength.handed(part, other, -KNOCK * G * g * way, middle))
    held = tight.Held(part, (rest, gap), tight.each(beside, ENDS[end][1]), (0, 0, -1 if below else 1), [tight.shank(tight.JOINTS[end])] * 4)
    metal, up = Yielding(part, *METAL["7075-T6"]), np.asarray(part.basis.global_coordinates())[2].ravel()
    metal.first = np.where(up > 36 if below else up < 18, 1e4, metal.first)                 # there the load is spread evenly, as no neighbour does it, and the metal would yield for no reason
    pushed = lambda u: (tight.STIFF * part.area[rest] / 3 * np.maximum(part.deep(u, rest, gap), 0))[:, leans].sum()
    return rows(part, metal, held, f, lambda u: {"screws": {end: tight.worst(*held.shares(u))}} | ({"ridge_N": round(float(pushed(u)))} if below and ridge else {}), most=9)


# ---------------------------------------------------------------- the fall
def chain(found, height, when):
    """{direction: what a fall from that height comes to}: the knock at which the work of carrier, pods and pins is that of the fall, and what each of them bears there."""
    out = {}
    for a, name in strength.ways():
        if str(a) not in found["carrier"] or str(a) not in found["pod"]:
            continue
        on = [float(np.linalg.norm(q)) for q in strength.pins_take(a, POD[when][0][1] > 0)[1]]
        table = [[{"g": 0, "J": 0, "mm": 0, "stretched": 0}, *found[p][str(a)]] for p in ("carrier", "pod")]
        stress, gives = zip(*([max(pin(s, half)[k] for s in SPACING) for k in (0, 1)] for half, _ in POD[when]))        # of the rear and of the front pin
        slack = sum(q * F ** 2 for q, F in zip(gives, on)) / KNOCK ** 2 / 2000                    # J for 1 g2, both pins of a pod

        def at(k, g, what):                                 # between two steps; work grows with the square of the knock at first
            power = 0.5 if what == "J" else 1
            return float(np.interp(g, [q["g"] for q in table[k]], [q[what] ** power for q in table[k]])) ** (1 / power)
        work = lambda g: at(0, g, "J") + 2 * at(1, g, "J") + 2 * slack * g ** 2
        want, most = found["pods_g"] / 1000 * 9.81 * height, min(q[-1]["g"] for q in table)
        if work(most) < want:
            out[name] = {"beyond": most}
            continue
        low, high = 0.0, float(most)
        for _ in range(40):
            low, high = ((low + high) / 2, high) if work((low + high) / 2) < want else (low, (low + high) / 2)
        screws = {j: [round(float(np.interp(high, [0, *(q["g"] for q in found["carrier"][str(a)])], [0, *(q["screws"][j][k] for q in found["carrier"][str(a)])]))) for k in (0, 1)]
                  for j in found["carrier"][str(a)][0]["screws"]}
        bent = max(q * F for q, F in zip(stress, on)) * high / KNOCK
        stays = sum(at(k, high, "mm") - table[k][1]["mm"] * high / table[k][1]["g"] for k in (0, 1))        # what is more than the first step, which is elastic, comes to by then
        out[name] = {"g": round(high), "carrier_J": round(at(0, high, "J"), 2), "pods_J": round(2 * at(1, high, "J"), 2), "pins_J": round(float(2 * slack * high ** 2), 2), "screws": screws,
                     "carrier_stretched": round(at(0, high, "stretched"), 3), "pod_stretched": round(at(1, high, "stretched"), 3), "mm": round(at(0, high, "mm") + at(1, high, "mm"), 1), "stays_mm": round(max(stays, 0), 1), "pin_MPa": round(bent)}
    return out


def straight(found):
    """{joint of the mount bridge: the knock, g, at which the worst of its screws tears, and from what height a fall comes to that, m, that goes straight into the shoe}. Bridge, carrier and
    pods take it up, those two in the harder of the directions beside it. What the parts of a joint rub on each other isn't counted, nor the shoe's own corner, which is crushed."""
    out, mass = {}, strength.weight("pod", "camera", "head")[0] / 1000
    work = lambda table, g: float(np.interp(g, [0, *(q["g"] for q in table)], [0, *(q["J"] ** 0.5 for q in table)])) ** 2
    for what, table in found["shoe"].items():
        joint = what.removesuffix(NONE)
        loads, bears = [float(tight.together(*q["screws"][joint])) for q in table], tight.bears(tight.JOINTS[joint])[1]
        g = float(np.interp(bears, [0, *loads], [0, *(q["g"] for q in table)]))
        taken = work(table, g) + min(work(found["carrier"][a], g) + 2 * work(found["pod"][a], g) for a in ("0", "60"))
        out[what] = {"g": round(g), "m": round(taken / mass / 9.81, 2), "more": loads[-1] < bears}       # more: it isn't torn yet where the steps end
    return out


def heights(found, when):
    """{direction: {what: from what height on, m}}: one of a joint's screws stretches for good, one tears, the metal has stretched as far as it can, a pod strikes the housing. What is missing doesn't come as far
    as the steps go, "followed". The housing is what lands. If the pods do, all the rest hangs on them, 2.8 times as much, and everything comes from that much lower down."""
    out = {}
    for h in np.arange(1, 251) / 50:
        for name, q in chain(found, h, when).items():
            if "g" not in q:
                continue
            mine = out.setdefault(name, {})
            mine["followed"] = round(float(h), 2)
            now = {"the metal tears": q["carrier_stretched"] > METAL["7075-T6"][2] or q["pod_stretched"] > METAL["6061-T6"][2], "a pod strikes the housing": name == "ahead" and q["mm"] > GAP}
            for joint, share in q["screws"].items():
                stretches, tears = tight.bears(tight.JOINTS[joint])
                now |= {f"{joint}: stretches": tight.together(*share) > min(stretches, tears), f"{joint}: tears": tight.together(*share) > tears}
            for what in (w for w, so in now.items() if so):
                mine.setdefault(what, round(float(h), 2))
    return out


def draw(both):
    """What a rear screw of the pod carrier has to hold, pull and push across taken together, by the height of the fall, in the worst direction; and what the screws bear."""
    INK, SOFTER, HAIR, GREY, BLUE = "#191919", "#666666", "#dddddd", "#9a9a9a", "#257de0"
    wide, high, left, top, most, far, out = 560, 330, 62, 42, 5000, 2.0, []
    x, y = lambda h: left + h / far * wide, lambda n: top + high - n / most * high

    def text(at, up, words, ink=INK, more=""):
        out.append(f'<text x="{at:.0f}" y="{up:.0f}" fill="{ink}"{more}>{words}</text>')
    text(12, 20, "What each of the two rear screws has to hold until the bracket has taken up the fall, N", more=' font-weight="bold"')
    for n in range(0, most + 1, 1000):
        out.append(f'<path d="M{left} {y(n):.1f}h{wide}" stroke="{HAIR}"/>')
        text(left - 8, y(n) + 5, f"{n:,}", SOFTER, ' text-anchor="end"')
    for h in (0, 0.5, 1, 1.5, 2):
        text(x(h), top + high + 20, f"{h:g} m", SOFTER, ' text-anchor="middle"')
    out.append(f'<path d="M{x(FALL):.1f} {top}v{high}" stroke="{SOFTER}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    text(x(FALL) + 6, top + high - 8, "ENV-9", SOFTER)
    for (thread, head, metal, _), gives, words in ((OLDER, 1, ("M2.5, countersunk, stainless:", "its head tears off")), (tight.JOINTS["Pod carrier, front screws"], 1, ("M2.5, countersunk, titanium:", "its head tears off")),
                                                   (tight.JOINTS["Pod carrier, rear screws"], 0, ("M3, cylinder head, titanium:", "stretches for good"))):
        n = tight.bears((thread, head, metal, 0))[gives]
        out.append(f'<path d="M{left} {y(n):.1f}h{wide}" stroke="{SOFTER}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        for k, line in enumerate(words):
            text(left + wide + 8, y(n) + 5 + 17 * (k - (len(words) - 1) / 2), line, SOFTER)
    for when, colour in ((BEFORE, GREY), (NOW, BLUE)):
        if when not in both:
            continue
        points = [(0, 0)]
        for h in np.arange(1, 41) * far / 40:
            now = [max(tight.together(*s) for s in q["screws"].values()) for q in chain(both[when], h, when).values() if "g" in q]
            if now:
                points.append((h, max(now)))
        out.append(f'<path d="M{"L".join(f"{x(h):.1f} {y(n):.1f}" for h, n in points)}" fill="none" stroke="{colour}" stroke-width="2.5" stroke-linejoin="round"/>')
        h, n = min(points, key=lambda q: abs(q[0] - FALL))
        out.append(f'<circle cx="{x(h):.1f}" cy="{y(n):.1f}" r="5" fill="{colour}" stroke="#ffffff" stroke-width="2"/>')
        text(*{BEFORE: (x(0.58), y(3110), f"{BEFORE}'s bracket"), NOW: (x(FALL) - 10, y(2130), f"{NOW}'s bracket", INK, ' text-anchor="end"')}[when])
    text(left, top + high + 44, "How far the goggle falls onto a floor that doesn't give. The worst of seven directions.", SOFTER)
    (ROOT / "docs/assets/img/bend.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {left + wide + 210} {top + high + 58}" font-family="sans-serif" font-size="14">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


def one(job):
    import os
    os.environ["MKL_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "2"
    name, *more = job
    print(" ".join(map(str, job)), flush=True)
    return job, globals()[name](*more)


def main(*args):
    if "--test" in args:
        sys.exit(int(test() > 0.02))
    asked = [q for q in args if not q.startswith("--")]
    ways = [int(q) for q in asked if q.isdigit()] or WAYS
    names = [q for q in asked if not q.isdigit()] or ["carrier", "pod", "housing", "shoe"]
    record = HERE / "bend.json"
    both = json.loads(record.read_text()) if record.exists() else {}
    found = both.setdefault(NOW, {"carrier": {}, "pod": {}})
    with ProcessPoolExecutor(2, max_tasks_per_child=1, mp_context=multiprocessing.get_context("spawn")) as pool:
        for (name, a), got in pool.map(one, [(name, a) for name in names if name not in ("housing", "shoe") for a in ways]):
            found[name][str(a)] = got
        found["pods_g"] = round(float(strength.weight("pod")[0]), 2)
        found["fall"], found["heights, m"] = chain(found, FALL, NOW), heights(found, NOW)
        if "shoe" in names:
            found["shoe"] = {}
            for (_, end, ridge), got in pool.map(one, [("shoe", "Mount bridge", True), ("shoe", "Mount shoe", True), ("shoe", "Mount bridge", False)]):
                found["shoe"][end if ridge else end + NONE] = got
            found["onto the shoe"] = straight(found)
            print(f"onto the shoe: a screw tears at {found['onto the shoe']}")
        if "housing" in names:
            hardest = max((q for q in found["fall"].items() if "g" in q[1]), key=lambda q: max(s[0] for s in q[1]["screws"].values()))
            a = next(a for a, name in strength.ways() if name == hardest[0])
            found["housing"] = next(pool.map(one, [("housing", max(s[0] for s in hardest[1]["screws"].values()), a, hardest[1]["g"])]))[1] | {"way": hardest[0]}
    for name, q in found["fall"].items():
        print(f"{name:32} {q}; from what height on, m: {found['heights, m'].get(name)}")
    record.write_text(json.dumps(both, indent=1) + "\n", encoding="utf-8")
    draw(both)


if __name__ == "__main__":
    main(*sys.argv[1:])

#!/usr/bin/env python3
"""Does the goggle hold 20 m under water, an aircraft's hold and a hard knock? Finite elements on every part that keeps water out or carries a load.

    python3 mechanical/strength/strength.py                    # all cases: results.json beside this file, and docs/assets/img/strength.png
    python3 mechanical/strength/strength.py housing "pod body"  # some of them: their rows take the place of the old ones

Each part is meshed from its STEP file in mechanical/parts with quadratic tetrahedra. Where water touches is not marked by hand: the whole
unit is drawn into small cells, a ball rolls round it from outside, and every face it reaches gets the pressure. What a neighbour catches it
hands on where the two touch, and a face that would lift off its neighbour is let go. The levels are ENV-2, ENV-4 and ENV-8 in docs/requirements.md.

Needs Onshape access as mechanical/onshape/seal.py does, and gmsh, scikit-fem, pypardiso, manifold3d, numpy, scipy, matplotlib and Pillow.
"""
import fnmatch
import itertools
import json
import multiprocessing
import pathlib
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "mechanical/onshape")]
import calls                                                # noqa: E402
import layout                                               # noqa: E402
import seal                                                 # noqa: E402

WATER, HOLD = 0.2, -0.0825  # MPa on the outside: 20 m of sea water; and 18.8 kPa in an aircraft's hold at 12,192 m, with 101.3 kPa left inside
G = 9.81e-3                 # N, the weight of a gram
KNOCK, CRASH = 500, 75      # g on a pod's own mass, or a battery cell's, in a fall; and on the whole goggle at the mount (MIL-STD-810H, 516.8, crash hazard)
SLOT = True                 # whether a pod's rear pin lies in a slot along the line to the front pin (D-137), and no longer in a round hole
CELL21700 = 71 * 1.02       # g of a battery cell with its share of the strips and boards
STUFF = {"6061-T6": (68900, 0.33, 276), "7075-T6": (71700, 0.33, 503)}      # modulus, Poisson's ratio, yield stress, MPa
BOLTED = "Pod carrier", "Dovetail", "Shoe screw", "Lens flap", "Near lens", "Shoulder screw", "Spring, holds"      # outside the seals: water gets between them and the housing
CELL, BALL = 0.3, 0.45      # mm: the cells the unit is drawn in, and the ball's radius
TOUCH = 0.02                # mm: what stands closer than this touches
WRONG = 0.005               # a calculation has settled when no more than this share of the force between two parts stands on faces that turn out not to touch
PARTS = {   # number, unit, name, material, size of the elements; neighbours that lean on it, in groups; neighbours it rests on
    "housing": ("FN-111", "head", "Sensor housing", "6061-T6", 1.8, [["Rear cover"], ["Bottom cover"], ["Button lid", "Key*"], ["Mount bridge", "Battery socket*", "Ring nut*", "Battery plug*", "Socket chamber cap"], ["Thermal window*", "O-ring 21*"],
                ["left camera"], ["right camera"], ["Spot*"], ["Flood light window*"], ["Pod cable*"]], []),
    "rear cover": ("FN-112", "head", "Rear cover", "6061-T6", 1.2, [], ["Sensor housing"]),
    "bottom cover": ("FN-113", "head", "Bottom cover", "6061-T6", 1.2, [["Sealing screw*"]], ["Sensor housing", "Board A, main"]),          # its four bosses clamp the board on the housing
    "button lid": ("FN-118", "head", "Button lid", "6061-T6", 1.0, [["Key*"]], ["Sensor housing"]),
    "mount bridge": ("FN-126", "head", "Mount bridge", "7075-T6", 1.3, [["Battery socket*", "Ring nut*", "Battery plug*"], ["Socket chamber cap"]], ["Sensor housing"]),      # hollow: the battery wires run through it
    "pod body": ("FN-101", "pod", "Pod body", "6061-T6", 1.3, [["Pod cover", "Pod cable*"], ["Lens*", "Cover glass*", "Field lens*", "Eyecup"]], []),
    "pod cover": ("FN-102", "pod", "Pod cover", "6061-T6", 1.0, [], ["Pod body"]),
    "battery tray": ("FN-131", "pack", "Battery tray", "6061-T6", 1.4, [["Battery lid", "Vent cover", "Umbrella*"], ["Battery socket*", "Ring nut*", "Battery plug*"], ["Socket chamber cap"], ["Charging cap*"], ["Blow-out plate"]], []),
    "battery lid": ("FN-132", "pack", "Battery lid", "6061-T6", 1.3, [["Umbrella*", "Vent cover"]], ["Battery tray", "Cell *"]),
}


# ---------------------------------------------------------------- the unit in cells
def unit(key):
    """Cells of a unit: the number of the part in each, its names, the distance of each cell from where the ball gets, and the solids."""
    from scipy import ndimage
    seal.CELL = CELL
    solids = seal.parts(key)
    if key == "head":                                       # seal.parts puts the cameras at the end, left first
        n = sum(1 for name, _ in solids if name == "Camera cell")
        call = calls.session()
        per = sum(1 for name, _ in seal.model.solids(call, seal.model.elements(call), "camera"))
        solids = solids[:-n * per] + [(f"{side} camera", s) for i, side in enumerate(("left", "right")) for _, s in solids[len(solids) - (2 - i) * per:len(solids) - (1 - i) * per]]
    solids = [(n, s) for n, s in solids if not n.startswith(BOLTED)]
    cells, lo = seal.fill(solids, exact=True)
    air = ndimage.distance_transform_edt(cells == 0).astype(np.float32) * CELL
    air[0] = air[:, 0] = air[:, :, 0] = 9
    region, _ = ndimage.label(air >= BALL)
    out = ndimage.distance_transform_edt(region != region[0, 0, 0]).astype(np.float32) * CELL
    return cells, lo, [n for n, _ in solids], out, [s for _, s in solids]


def look(grid, lo, points):
    """The grid's value at each point; 0 outside it."""
    i = np.floor((points - lo) / CELL).astype(int)[:, ::-1]
    good = ((i >= 0) & (i < grid.shape)).all(1)
    v = np.zeros(len(points), grid.dtype)
    v[good] = grid[tuple(i[good].T)]
    return v, good


def wet(space, points, normals):
    """Which faces the water reaches, from their middles and outward normals."""
    _, lo, _, out, _ = space
    v, good = look(out, lo, points + 0.3 * normals)
    return ~good | (v <= BALL + 0.35)


def force(space, group):
    """What the water does to a group of neighbours, N for 1 MPa: the sum over their wet faces."""
    total = np.zeros(3)
    for name, solid in zip(space[2], space[4]):
        if any(fnmatch.fnmatch(name, g) for g in group):
            m = solid.refine_to_length(1.0).to_mesh()
            p = np.asarray(m.vert_properties)[:, :3].astype(float)[np.asarray(m.tri_verts)]
            n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) / 2
            a = np.maximum(np.linalg.norm(n, axis=1), 1e-12)
            total -= n[wet(space, p.mean(1), n / a[:, None])].sum(0)
    return total


class Beside:
    """Who is on the other side of each face of a part, and how far away: mm along the face's normal, 0 where the two touch or share a thread."""
    def __init__(self, part, space):
        self.number, _ = look(space[0], space[1], part.middle + 0.35 * part.normal)
        self.name = np.array(["", *space[2]], dtype=object)[self.number]
        self.far = np.full(len(self.number), np.inf)
        for i in np.flatnonzero(self.number):               # from 0.3 mm inside the metal, because a screw's thread reaches in there
            hits = space[-1][self.number[i] - 1].ray_cast(part.middle[i] - 0.3 * part.normal[i], part.middle[i] + 0.45 * part.normal[i])
            if hits:
                self.far[i] = max(0, 0.75 * hits[0].distance - 0.3)

    def near(self, *group, within=TOUCH):
        return (self.far < within) & np.array([any(fnmatch.fnmatch(n, g) for g in group) for n in self.name])

    def rest(self, *group):
        """The faces that lean on a neighbour or can come to, and how far each has to move until then."""
        return np.flatnonzero(self.near(*group, within=0.36)), np.where(self.far < TOUCH, 0, self.far)


# ---------------------------------------------------------------- finite elements
class Part:
    def __init__(self, number, stuff, size, only=None):
        """only: from this height to that one, for a load that the rest of the part has no share in."""
        import gmsh
        import skfem
        from skfem.models.elasticity import lame_parameters, linear_elasticity
        gmsh.initialize(["-nopopup"], interruptible=False)
        for k, v in {"General.Verbosity": 1, "Mesh.MeshSizeMax": size, "Mesh.MeshSizeMin": size * 0.35, "Mesh.MeshSizeFromCurvature": 8, "Mesh.Algorithm": 6, "Mesh.Algorithm3D": 1, "Mesh.OptimizeNetgen": 1}.items():
            gmsh.option.setNumber(k, v)
        whole = gmsh.model.occ.importShapes(str(ROOT / f"mechanical/parts/{number}.step"))
        if only:
            gmsh.model.occ.intersect(whole, [(3, gmsh.model.occ.addBox(-200, -200, only[0], 400, 400, only[1] - only[0]))])
        gmsh.model.occ.synchronize()
        gmsh.model.mesh.generate(3)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        kinds, _, nodes = gmsh.model.mesh.getElements(3)
        gmsh.finalize()
        at = np.zeros(int(tags.max()) + 1, int)
        at[tags.astype(int)] = np.arange(len(tags))
        t = at[np.concatenate([n for k, n in zip(kinds, nodes) if k == 4]).astype(int)].reshape(-1, 4)
        used, t = np.unique(t, return_inverse=True)
        self.mesh = skfem.MeshTet(np.asarray(xyz).reshape(-1, 3)[used].T, t.reshape(-1, 4).T)
        self.E, self.nu, self.limit = STUFF[stuff]
        self.basis = skfem.Basis(self.mesh, skfem.ElementVector(skfem.ElementTetP2()), intorder=2)
        self.K = linear_elasticity(*lame_parameters(self.E, self.nu)).assemble(self.basis).tocsr()
        m, f = self.mesh, self.mesh.boundary_facets()
        p = m.p.T[m.facets[:, f].T]
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) / 2
        inner = m.p.T[m.t[:, m.f2t[0, f]].T].mean(1)
        n[np.einsum("ij,ij->i", n, p.mean(1) - inner) < 0] *= -1
        self.area = np.linalg.norm(n, axis=1)
        self.corners, self.middle, self.normal = p, p.mean(1), n / self.area[:, None]
        # the three edges of each face: a quadratic face hands a steady load on to the middles of its edges, a third each
        key = lambda a: np.sort(a, 0)[0].astype(np.int64) * m.p.shape[1] + np.sort(a, 0)[1]
        order = np.argsort(key(m.edges))
        v = m.facets[:, f]
        self.edges = np.array([order[np.searchsorted(key(m.edges)[order], key(v[[a, b]]))] for a, b in ((0, 1), (1, 2), (0, 2))])        # (3, faces)
        self.dofs = self.basis.edge_dofs[:, self.edges]     # (3 directions, 3 edges, faces)
        self.at = self.basis.doflocs

    def load(self, traction):
        """Nodal forces of a load on the faces, N/mm2 as (faces, 3), or of its own for each edge of a face, (3, faces, 3)."""
        f, each = np.zeros(self.K.shape[0]), np.broadcast_to(traction, (3, len(self.area), 3))
        for c in range(3):
            np.add.at(f, self.dofs[c].ravel(), (each[..., c] * self.area / 3).ravel())
        return f

    def springs(self, faces, stiff, normal=True):
        """Springs on faces, N/mm3: along their normals, or in every direction. stiff: of each face, or of its own for each of its edges, (3, faces)."""
        import scipy.sparse as sp
        d, k = self.dofs[:, :, faces], np.broadcast_to(stiff, (3, len(self.area)))[:, faces] * self.area[faces] / 3
        rows, cols, vals = [], [], []
        for a, b in ((a, b) for a in range(3) for b in range(3) if normal or a == b):
            w = self.normal[faces, a] * self.normal[faces, b] if normal else 1
            rows.append(d[a].ravel()), cols.append(d[b].ravel()), vals.append((k * w).ravel())
        return sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=self.K.shape)

    def deep(self, u, faces, gap):
        """How far these faces have been pushed into a neighbour that stands so far from each, mm: at the middle of each edge, (3, faces)."""
        return np.einsum("cef,fc->ef", u[self.dofs[:, :, faces]], self.normal[faces]) - gap[faces]

    def solve(self, f, support=None, gap=None, hold=None, free=False, lifts=True):
        """Displacements. support: faces that lean on a neighbour, each with its gap, and may lift off it if
        lifts; hold: faces bolted down; free: the loads are in balance."""
        import scipy.sparse as sp
        from pypardiso import spsolve
        n = self.K.shape[0]
        K = self.K + sp.identity(n, format="csr") * 1e-3
        if hold is not None:
            K = K + self.springs(hold, np.full(len(self.area), 2e4), normal=False)
        if free:                                            # what is left of the balance is spread over all of the part, as its own weight would be
            r = self.at.T
            comp = np.empty(n, int)
            for c in range(3):
                for d in (self.basis.nodal_dofs, self.basis.edge_dofs):
                    comp[d[c]] = c
            place = lambda c: (comp == c).astype(float)
            modes = [place(c) for c in range(3)] + [place(b) * r[:, c] - place(c) * r[:, b] for b, c in ((0, 1), (1, 2), (0, 2))]
            Q, _ = np.linalg.qr(np.array(modes).T)
            f = f - Q @ (Q.T @ f)
        if support is None:
            u = spsolve(K.tocsr(), f)
        else:
            gap = np.zeros(len(self.area)) if gap is None else gap
            touch, k = np.broadcast_to(gap[support] == 0, (3, len(support))), np.zeros((3, len(self.area)))
            for _ in range(40 if lifts else 1):                 # each edge of a face touches or doesn't
                k[:, support] = 2e4 * touch
                push = (k * np.where(k > 0, gap, 0))[..., None] * self.normal
                grip = self.springs(support, 0.02 * k, normal=False)           # a little friction, so that it doesn't slide away
                u = spsolve((K + grip + self.springs(support, k)).tocsr(), f + self.load(push))
                deep = self.deep(u, support, gap)
                force, before, touch = 2e4 * self.area[support] / 3 * abs(deep), touch, deep > 0
                if force[touch != before].sum() <= WRONG * force[touch].sum():
                    break
            else:
                if lifts:
                    print("    the faces that touch still change after 40 rounds", flush=True)
        if free:
            u = u - Q @ (Q.T @ u)
        return u

    def stress(self, u):
        """Von Mises stress in the elements, MPa; their volumes; the same on the faces."""
        w = self.basis.interpolate(u)
        e = (w.grad + np.swapaxes(w.grad, 0, 1)) / 2
        s = self.E / (1 + self.nu) * (e + self.nu / (1 - 2 * self.nu) * np.einsum("iikl->kl", e) * np.eye(3)[:, :, None, None])
        d = s - np.einsum("iikl->kl", s) / 3 * np.eye(3)[:, :, None, None]
        v = np.sqrt(1.5 * np.einsum("ijkl,ijkl->kl", d, d))
        dx = self.basis.dx
        mean = (v * dx).sum(1) / dx.sum(1)
        self.corner = np.zeros(self.mesh.p.shape[1])        # smoothed over the elements round each corner, for the picture
        total = np.zeros_like(self.corner)
        for c in range(4):
            np.add.at(self.corner, self.mesh.t[c], mean * dx.sum(1))
            np.add.at(total, self.mesh.t[c], dx.sum(1))
        self.corner /= total
        return v, dx


def summary(part, u, name, load):
    v, dx = part.stress(u)
    order = np.argsort(v.ravel())
    share = np.cumsum(dx.ravel()[order]) / dx.sum()
    top = v.ravel()[order][np.searchsorted(share, 0.999)]   # a sharp inner edge has no highest stress in this kind of sum: a thousandth of the metal is left out
    move = np.linalg.norm(u[part.basis.nodal_dofs], axis=0).max()
    i = np.unravel_index(np.abs(v - top).argmin(), v.shape)[0]
    place = part.mesh.p[:, part.mesh.t[:, i]].mean(1)
    print(f"    {name}, {load}: highest near x {place[0]:.1f}, {-place[1]:.1f} ahead, z {place[2]:.1f}")
    return {"case": name, "load": load, "stress": round(float(top), 1), "yield": part.limit, "times": round(part.limit / float(top), 1), "moves": round(float(move), 3)}


def under_water(name, space, size=None):
    """A part of PARTS, who is beside it, and what 1 MPa of water does to its faces, N/mm2: by itself, and by what its neighbours hand on."""
    number, _, _, stuff, usual, leans, _ = PARTS[name]
    part = Part(number, stuff, size or usual)
    water = wet(space, part.middle, part.normal)
    beside = Beside(part, space)
    one = np.where(water[:, None], -part.normal, 0.0)       # MPa on each face for 1 MPa of water
    for group in leans:
        F = force(space, group)
        size_ = np.linalg.norm(F)
        faces = beside.near(*group)
        if not faces.any():                                 # glued in, or a thread with play
            faces = beside.near(*group, within=0.36)
        if size_ < 0.5 or not faces.any():
            continue
        push = np.maximum(0, -part.normal @ (F / size_)) * faces                        # as a push on the faces that look against it
        if (push * part.area).sum() > 0.1 * size_ * 5 / 100 and (push > 0.7).any():
            push = np.where(push > 0.7, push, 0)
            one -= part.normal * (push * size_ / (push ** 2 * part.area).sum())[:, None] * 1.0
        else:                                               # a thread or a glued joint: along the faces
            one += np.outer(faces / part.area[faces].sum(), F)
    return part, beside, one


def reaching(beside, space, neighbour):
    """The faces under the heads of the screws that reach into a neighbour."""
    under = [s for n, s in zip(space[2], space[-1]) if n == neighbour]
    near = beside.near("Screw*", "Sealing screw*")
    screws = [j for j in np.unique(beside.number[near]) if any(space[-1][j - 1].min_gap(s, 0.1) < 0.05 for s in under)]        # drawn 0.025 mm thinner than their threads
    return np.flatnonzero(near & np.isin(beside.number, screws))


def pressed(name, space, save=None):
    number, _, called, stuff, _, _, rests = PARTS[name]
    part, beside, one = under_water(name, space)
    f = part.load(one)
    lost = np.array([f[part.basis.edge_dofs[c]].sum() for c in range(3)])
    support = gap = hold = None
    if rests:
        support, gap = beside.rest(*rests)
        hold = reaching(beside, space, rests[0])
    out = []
    for load, p in ((f"{WATER * 100:.0f} m under water", WATER), ("aircraft hold", HOLD)):
        u = part.solve(p * f, support=support, gap=gap, hold=hold if p < 0 else None, free=not rests)            # from inside: it hangs on its screws
        out.append(summary(part, u, called, load) | {"part": number, "stuff": stuff})
        if save and p > 0:
            picture(part, HERE / f"{save}.npz")
    print(f"{called}: {part.mesh.t.shape[1]} elements, the water pushes with {np.abs(WATER * lost).round(1)} N more than its neighbours do", flush=True)
    for o in out:
        print(f"    {o['load']:18} {o['stress']:6.1f} MPa, {o['times']} times below yield, moves {o['moves']} mm", flush=True)
    return out


def picture(part, path):
    f = part.mesh.boundary_facets()
    np.savez_compressed(path, corners=part.corners.astype(np.float32), normal=part.normal.astype(np.float32), stress=part.corner[part.mesh.facets[:, f].T].astype(np.float32))


# ---------------------------------------------------------------- knocks
def weight(*keys):
    """Grams and centre of mass (x, ahead, up) of a unit, or of the whole goggle at the mount."""
    call, v = calls.session(), layout.evaluate()
    els, total, first = seal.model.elements(call), 0, np.zeros(3)
    for key in keys:
        name, _ = seal.model.STUDIOS[key]
        m = call("GET", f"/partstudios{seal.model.BASE}/e/{els[name]}/massproperties?massAsGroup=true")["bodies"]["-all-"]
        g, c = m["mass"][0] * 1000, np.array(m["centroid"][:3]) * 1000 + [0, 0, v["cam_z"] if key == "camera" else 0]
        n = seal.model.COUNT[key]
        total, first = total + n * g, first + n * g * c * ([0 if n == 2 else 1, 1, 1])
    c = first / total
    return total, np.array([c[0], -c[1], c[2]])


def cells_of(names):
    """A few parts of the head unit in cells, for Beside."""
    seal.CELL = CELL
    call = calls.session()
    solids = [(n, s) for n, s in seal.model.solids(call, seal.model.elements(call), "head") if n.startswith(names)]
    cells, lo = seal.fill(solids, exact=True)
    return cells, lo, [n for n, _ in solids], [s for _, s in solids]


def ways():
    """Twelve directions in the goggle's plane of symmetry: degrees, and what to call them."""
    return [(a, {0: "ahead", 90: "up", 180: "back", 270: "down"}.get(a, f"{a} degrees from ahead over up")) for a in range(0, 360, 30)]


def pins_take(a, slot=SLOT):
    """The two pins of a pod when the goggle is stopped dead and both pods want to go on, a degrees from ahead over up, with KNOCK: where they are, and the force on each, N; ahead, up.
    Along the line between them they share it, but a pin in a slot takes nothing there."""
    v, (g, middle) = layout.evaluate(), weight("pod")
    pins = np.array([[v["pin1_f"], v["pin1_z"]], [v["pin2_f"], v["pin2_z"]]])
    c, e, span = pins.mean(0), (pins[1] - pins[0]) / np.linalg.norm(pins[1] - pins[0]), np.linalg.norm(pins[1] - pins[0])
    across = np.array([-e[1], e[0]])
    F = KNOCK * G * g / 2 * np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
    r = middle[1:] - c
    turn = (r[0] * F[1] - r[1] * F[0]) / span
    rear = 0 if slot else 0.5
    return pins, [rear * (F @ e) * e + (F @ across / 2 - turn) * across, (1 - rear) * (F @ e) * e + (F @ across / 2 + turn) * across]


def on_the_pins(part, a):
    """What the pins do to the faces of the pod carrier then, N/mm2, and the force on each."""
    pins, on = pins_take(a)
    at = np.stack([part.middle[:, 0], -part.middle[:, 1], part.middle[:, 2]], 1)                # x, ahead, up
    n = np.stack([part.normal[:, 0], -part.normal[:, 1], part.normal[:, 2]], 1)
    t = np.zeros((len(part.area), 3))
    for (pf, pz), force_ in zip(pins, on):
        size = np.linalg.norm(force_)
        for side in (1, -1):
            for low, high, share in ((12.5, 17.5, 0.49), (46.5, 50.5, 0.51)):                   # inner and outer lug, by their distance from the pod
                x = side * at[:, 0]
                bore = (np.hypot(at[:, 1] - pf, at[:, 2] - pz) < 1.56) & (x > low) & (x < high) & (abs(n[:, 0]) < 0.2)
                push = np.maximum(0, -n[:, 1:] @ (force_ / size)) * bore
                q = push * size * share / (push * np.maximum(0, -n[:, 1:] @ (force_ / size)) * part.area).sum()
                t += -n * q[:, None] * [1, -1, 1]
    return t, on


def bracket(stuff="7075-T6", save=None):
    """The pod carrier when the goggle is stopped dead and the pods want to go on."""
    part = Part("FN-125", stuff, 1.3)
    beside = Beside(part, cells_of(("Sensor housing", "Screw M2.5 x 8", "Screw M3 x 8", "Pod carrier")))
    hold, (support, gap) = np.flatnonzero(beside.near("Screw M*")), beside.rest("Sensor housing")
    out = []
    for a, way in ways():                                   # it isn't weakest straight down or ahead
        t, on = on_the_pins(part, a)
        f = part.load(t)
        u = part.solve(f, support=support, gap=gap, hold=hold)
        o = summary(part, u, "Pod carrier", f"{KNOCK} g on the pods, {way}") | {"part": "FN-125", "stuff": stuff, "on the pins": [round(float(np.linalg.norm(q))) for q in on]}
        o["holds"] = round(KNOCK * part.limit / o["stress"])
        o["takes up"] = round(float(f @ u) / 2 * (o["holds"] / KNOCK) ** 2 / 1000, 2)                       # J: the work that bends it until it yields
        out.append(o)
        print(f"    {way:31} {o['stress']:6.1f} MPa, yields at {o['holds']} g; pins {o['on the pins']} N, moves {o['moves']} mm; takes up {o['takes up']} J", flush=True)
        if save and o["stress"] == max(q["stress"] for q in out):
            picture(part, HERE / f"{save}.npz")
    return out


def handed(part, faces, F, middle):
    """What a force F in that place (both x, ahead, up) does to these faces of a part when a stiff neighbour hands it on, N/mm2."""
    at, a = part.middle[faces] * [1, -1, 1], part.area[faces]
    c = (at * a[:, None]).sum(0) / a.sum()
    r = at - c
    inertia = np.einsum("k,kij->ij", a, np.einsum("ki,ki->k", r, r)[:, None, None] * np.eye(3) - r[:, :, None] * r[:, None, :])
    t = np.zeros((len(part.area), 3))
    t[faces] = (F / a.sum() + np.cross(np.linalg.solve(inertia, np.cross(middle - c, F)), r)) * [1, -1, 1]
    return t


def handed_on(part, faces, way):
    """What the whole goggle does to these faces of the mount bridge when it goes on that way (x, ahead, up) with CRASH, N/mm2."""
    g, middle = weight("pod", "camera", "head")
    return handed(part, faces, CRASH * G * g * np.array(way, float), middle)


def bridge(stuff="7075-T6", save=None):
    """The mount bridge when helmet and mount stop and the whole goggle wants to go on."""
    part = Part("FN-126", stuff, 1.4)
    beside = Beside(part, cells_of(("Sensor housing", "Screw M2.5 x 6", "Mount bridge", "Dovetail", "Shoe screw")))
    hold, foot = np.flatnonzero(beside.near("Dovetail*", "Shoe screw*")), np.flatnonzero(beside.near("Sensor housing", "Screw M2.5*"))
    out = []
    for way, d in {"down": (0, 0, -1), "ahead": (0, 1, 0), "back": (0, -1, 0), "sideways": (1, 0, 0)}.items():
        u = part.solve(part.load(handed_on(part, foot, d)), hold=hold)
        o = summary(part, u, "Mount bridge", f"{CRASH} g on the goggle, {way}") | {"part": "FN-126", "stuff": stuff}
        o["holds"] = round(CRASH * part.limit / o["stress"])
        out.append(o)
        print(f"    {way:8} {o['stress']:6.1f} MPa, yields at {o['holds']} g, moves {o['moves']} mm", flush=True)
        if save and o["stress"] == max(q["stress"] for q in out):
            picture(part, HERE / f"{save}.npz")
    return out


def cells(stuff="6061-T6", save=None):
    """Tray and lid when the pack is stopped on one of its ends and its four cells want to go on: the ledges of both bear them there, half of each cell's load each."""
    axes = [(-33.6, 7.95), (-11.35, 12.15), (11.35, 12.15), (33.6, 7.95)]                                                     # of the cells: x, ahead
    screws = [(48.2, -16), (-48.2, -16), (48.2, 38), (-48.2, 38), (22, -49.4), (-33, -49.4), (0, 49.4)]                       # of the lid: x, up
    out = []
    for name in ("battery tray", "battery lid"):
        number, called = PARTS[name][0], PARTS[name][2]
        for end, way, ledge, only in (("lower", -1, -27.67, (-60, -6)), ("upper", 1, 43.82, (24, 60))):
            part = Part(number, stuff, 1.6, only)
            at, n = part.middle * [1, -1, 1], part.normal * [1, -1, 1]                  # x, ahead, up
            t = np.zeros((len(part.area), 3))
            for x, f in axes:
                on = (n[:, 2] * way < -0.95) & (abs(at[:, 2] - ledge) < 0.1) & (np.hypot(at[:, 0] - x, at[:, 1] - f) < 10.6)
                t[on, 2] = way * KNOCK * G * CELL21700 / 2 / part.area[on].sum()
            rest, hold = (n[:, 2] * way > 0.95) & (abs(at[:, 2] - (50 if way > 0 else -47)) < 0.03), None                     # the end that hits the ground, above the frame round the blow-out plates
            if name == "battery lid":                       # it rests with its flange on the tray, with its rim against the tray's opening, and is held by its screws
                rest |= (n[:, 1] < -0.95) & (abs(at[:, 1] - 16) < 0.03) | (n[:, 2] * way > 0.95) & (abs(at[:, 2] - way * 45.75) < 0.03)
                hold = np.flatnonzero((n[:, 1] > 0.9) & (abs(at[:, 1] - 18.4) < 0.05) & (np.min([np.hypot(at[:, 0] - x, at[:, 2] - z) for x, z in screws], 0) < 2.05))
            u = part.solve(part.load(t), support=np.flatnonzero(rest), hold=hold, lifts=False)
            o = summary(part, u, called, f"{KNOCK} g on the cells, {end} end") | {"part": number, "stuff": stuff}
            o["holds"] = int(round(KNOCK * part.limit / o["stress"], -2))
            out.append(o)
            print(f"    {end} end: {o['stress']:6.1f} MPa, yields at {o['holds']} g, moves {o['moves']} mm", flush=True)
    return out


# ---------------------------------------------------------------- windows: round plates on an O-ring or a ledge, by formula
WINDOWS = [  # name, part, material, radius of the support, thickness, mm; modulus, Poisson's ratio, stress it may carry for good (a third to a fifth of its breaking stress), MPa
    ("Thermal window", "FN-352", "germanium", 11.4, 3.0, 102700, 0.28, 25),
    ("Camera window", "FN-346", "sapphire", 9.4, 1.0, 335000, 0.27, 100),
    ("Flood light window", "FN-119", "sapphire", 2.8, 1.0, 335000, 0.27, 100),
]


def windows():
    out = []
    for name, number, stuff, r, t, E_, nu, may in WINDOWS:
        s = 3 * (3 + nu) / 8 * WATER * r * r / t / t
        w = 3 * (1 - nu) * (5 + nu) / 16 * WATER * r ** 4 / E_ / t ** 3
        out.append({"case": name, "load": f"{WATER * 100:.0f} m under water", "stress": round(s, 1), "yield": may, "times": round(may / s, 1), "moves": round(w, 4), "part": number, "stuff": stuff})
        print(f"{name}: {s:.1f} MPa, {may / s:.1f} times below what it may carry, bows {w * 1000:.1f} micrometres")
    return out


# ---------------------------------------------------------------- what the air inside pushes outwards in an aircraft's hold, and what keeps it in, by formula
SOFT = 7.1 / 10     # MPa that the silicone round a window may carry for hours: a tenth of what tears it


def held():
    push = lambda d: -HOLD * np.pi * d * d / 4
    # The front pair of each eyepiece leans on the ring before it. The push twists that ring all round, as if its thread were a hinge, and its two notches are the weakest places
    step = (HERE.parent / "parts/FN-142.step").read_text(encoding="utf-8")
    corners = set(re.findall(r"VERTEX_POINT\s*\('[^']*',\s*#(\d+)\)", step))
    ahead = [float(at.split(",")[1]) for n, at in re.findall(r"#(\d+)\s*=\s*CARTESIAN_POINT\s*\('[^']*',\s*\(([^)]*)\)", step) if n in corners]
    arm, width, thick = 19.3 - (18.1 + 18.75) / 2, 19.5 - 18.7, max(ahead) - min(ahead)
    rows = [("Eyepiece front ring", "FN-142", "7075-T6", push(37.8) * arm / (2 * np.pi) * 6 / (width * thick ** 2), 503)]
    # Windows bonded in from the front hang on the silicone round their rim; that on the ledge behind them isn't counted
    rows += [(name, part, "silicone", push(d) / (np.pi * d * t), SOFT) for name, part, d, t in (("Camera window", "FN-346", 20.0, 1.0), ("Flood light window", "FN-119", 6.35, 1.0))]
    out = []
    for name, part, stuff, s, may in rows:
        out.append({"case": name, "load": "aircraft hold", "stress": round(s, 2 if s < 10 else 1), "yield": may, "times": round(may / s, 1), "part": part, "stuff": stuff})
        print(f"{name}, held against the air inside: {s:.2f} MPa in the {stuff}, {may / s:.1f} times below what it may carry")
    return out


# ---------------------------------------------------------------- the picture
VIEWS = {   # case: [direction looked from (x left, back is +y, up), what to call it]
    "housing": ((-0.55, -0.75, -0.45), "Sensor housing, from below"), "rear cover": ((0.35, 0.85, 0.4), "Rear cover"), "bottom cover": ((-0.35, -0.55, -0.75), "Bottom cover"),
    "pod body": ((0.5, 0.75, -0.45), "Pod body"), "battery tray": ((0.45, -0.75, 0.5), "Battery tray, from inside"), "battery lid": ((0.4, 0.8, 0.5), "Battery lid, from inside"),
    "bracket": ((0.45, 0.7, -0.6), "Pod carrier, 500 g on the pods"), "bridge": ((0.5, 0.65, 0.6), "Mount bridge, 75 g on the goggle"),
}
LOW, HIGH = (0.93, 0.93, 0.91), [(0.98, 0.80, 0.55), (0.93, 0.47, 0.22), (0.68, 0.13, 0.13), (0.30, 0.03, 0.10)]      # light to dark, one way only


def shade(share):
    ramp = np.array([LOW, *HIGH])
    x = np.clip(share, 0, 1) * (len(ramp) - 1)
    i = np.minimum(x.astype(int), len(ramp) - 2)
    return ramp[i] + (x - i)[:, None] * (ramp[i + 1] - ramp[i])


def render(path, way, top, size=(900, 640)):
    """The part seen from a direction, each face in the colour of its stress as a share of top."""
    from PIL import Image, ImageDraw
    d = np.load(path)
    p, n, s = d["corners"].astype(float), d["normal"].astype(float), d["stress"].astype(float)
    m = (p[:, [0, 1, 2]] + p[:, [1, 2, 0]]) / 2             # each face in four, so the colours run smoothly
    q = (s[:, [0, 1, 2]] + s[:, [1, 2, 0]]) / 2
    p = np.concatenate([np.stack([p[:, 0], m[:, 0], m[:, 2]], 1), np.stack([m[:, 0], p[:, 1], m[:, 1]], 1), np.stack([m[:, 2], m[:, 1], p[:, 2]], 1), m])
    s = np.concatenate([np.stack([s[:, 0], q[:, 0], q[:, 2]], 1), np.stack([q[:, 0], s[:, 1], q[:, 1]], 1), np.stack([q[:, 2], q[:, 1], s[:, 2]], 1), q]).mean(1)
    n = np.tile(n, (4, 1))
    e = np.array(way, float) / np.linalg.norm(way)
    right = np.cross([0, 0, 1], e)
    right /= np.linalg.norm(right)
    up = np.cross(e, right)
    front = n @ e > 0
    p, n, s = p[front], n[front], s[front]
    x, y, z = p @ right, p @ up, (p @ e).mean(1)
    k = 3
    scale = min(size[0] * 0.92 / np.ptp(x), size[1] * 0.9 / np.ptp(y)) * k
    at = np.stack([(x - (x.max() + x.min()) / 2) * scale + size[0] * k / 2, size[1] * k / 2 - (y - (y.max() + y.min()) / 2) * scale], -1)
    light = 0.62 + 0.38 * np.clip(n @ (0.45 * right + 0.75 * up + 0.9 * e) / 1.25, 0, 1)
    colour = (np.clip(shade(s / top) * light[:, None], 0, 1) * 255).astype(int)
    im = Image.new("RGB", (size[0] * k, size[1] * k), "white")
    draw = ImageDraw.Draw(im)
    for i in np.argsort(z):
        c = tuple(colour[i])
        draw.polygon([tuple(v) for v in at[i]], fill=c, outline=c)
    return im.resize(size, Image.LANCZOS)


def sheet(folder, results, out):
    """All parts on one sheet: 20 m under water to one scale, the two brackets to another."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, Normalize
    worst = {}
    for r in results:
        if "hold" not in r["load"] and "cells" not in r["load"]:
            worst[r["part"]] = max(worst.get(r["part"], r), r, key=lambda q: q["stress"])
    fig, axes = plt.subplots(2, 4, figsize=(15.2, 7.0), dpi=130)
    number = {k: v[0] for k, v in PARTS.items()} | {"bracket": "FN-125", "bridge": "FN-126"}
    for ax, (name, (way, title)) in zip(axes.flat, VIEWS.items()):
        r = worst[number[name]]
        ax.imshow(render(folder / f"{name}.npz", way, 100 if r["stuff"] == "6061-T6" else 300))
        ax.axis("off")
        ax.set_title(title, fontsize=12.5, color="#1d1d1b", pad=3)
        ax.text(0.5, -0.03, f"{r['stress']:.0f} MPa at most, {r['times']:.1f} times below yield", transform=ax.transAxes, ha="center", va="top", fontsize=11, color="#4a4a46")
    ramp = ListedColormap(shade(np.linspace(0, 1, 256)))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.185, wspace=0.04, hspace=0.24)
    for x, top, text in ((0.06, 100, "20 m under water: stress, MPa"), (0.56, 300, "Pod carrier and mount bridge: stress, MPa")):
        bar = fig.colorbar(plt.cm.ScalarMappable(Normalize(0, top), ramp), cax=fig.add_axes([x, 0.095, 0.38, 0.017]), orientation="horizontal")
        bar.ax.tick_params(labelsize=10, colors="#4a4a46")
        bar.set_label(text, fontsize=11, color="#4a4a46")
        bar.outline.set_visible(False)
    fig.savefig(out, facecolor="white")
    plt.close(fig)


def one(job):
    """A case in a process of its own."""
    import os
    import pickle
    os.environ["MKL_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "2"
    name, folder = job
    global HERE
    HERE = pathlib.Path(folder)
    if name in ("bracket", "bridge", "cells"):
        return globals()[name](save=name)
    import manifold3d
    cells, lo, names, out, solids = pickle.loads((HERE / f"{PARTS[name][1]}.pkl").read_bytes())
    return pressed(name, (cells, lo, names, out, [manifold3d.Manifold(manifold3d.Mesh(vert_properties=v, tri_verts=t)) for v, t in solids]), save=name)


def draw_unit(job):
    import pickle
    key, folder = job
    cells, lo, names, out, solids = unit(key)
    meshes = [(np.asarray(m.vert_properties), np.asarray(m.tri_verts)) for m in (s.to_mesh() for s in solids)]
    (pathlib.Path(folder) / f"{key}.pkl").write_bytes(pickle.dumps((cells, lo, names, out, meshes)))
    return key


def main(*names):
    jobs, record, work = list(names) or ["housing", "battery lid", "battery tray", "bracket", "bottom cover", "rear cover", "bridge", "cells", "pod cover", "button lid", "mount bridge", "pod body"], HERE / "results.json", HERE / "work"
    work.mkdir(exist_ok=True)                               # git leaves it out: the stress in every part, for the picture
    mass = dict(zip(("goggle", "pods"), (round(weight("pod", "camera", "head")[0]), round(weight("pod")[0]))))
    cases, seen, key = json.loads(record.read_text())["cases"], set(), lambda r: (r["case"], r["load"])

    def write(cases):
        record.write_text(json.dumps({"about": "Written by strength.py. stress and yield in MPa, moves in mm, holds in g, takes up in J. For the windows, yield is the stress they may carry for good, for silicone a tenth of what tears it.",
                                      "mass": mass, "cases": cases}, indent=1) + "\n")
    with ProcessPoolExecutor(1, max_tasks_per_child=1, mp_context=multiprocessing.get_context("spawn")) as pool:             # two at a time can need more than 16 GB
        list(pool.map(draw_unit, [(k, str(work)) for k in sorted({PARTS[j][1] for j in jobs if j in PARTS})]))
        for rows in itertools.chain(pool.map(one, [(j, str(work)) for j in jobs]), [windows() + held()]):
            new = {key(r): r for r in rows}
            seen |= new.keys()
            cases = [new.pop(key(r), r) for r in cases] + list(new.values())
            write(cases)                                    # at once: a whole run takes half an hour
    if not names:
        write([r for r in cases if key(r) in seen])
    for old in work.glob("*.pkl"):
        old.unlink()
    if all((work / f"{name}.npz").exists() for name in VIEWS):
        sheet(work, cases, ROOT / "docs/assets/img/strength.png")
    else:
        print("the picture needs all parts, so a whole run first")


if __name__ == "__main__":
    main(*sys.argv[1:])

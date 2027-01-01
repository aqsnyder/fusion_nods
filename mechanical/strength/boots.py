#!/usr/bin/env python3
"""Do the silicone boots of the pods' cables stay tight wherever the eyepieces stand, deep in water and under a jet? And a key that the jet pushes from the side?

    python3 mechanical/strength/boots.py                   # boots.json beside this file and docs/assets/img/boots.png; in the background, an hour
    python3 mechanical/strength/boots.py --test            # the rubber beside answers that are known; half a minute

Between each pod and the housing the cable runs through a silicone tube with a flange at either end. A frame presses the flange on its wall, and a bead round the way in
is the seal. The eyepieces slide, so one end of the tube moves up to 4 mm aside, and water or a jet pushes on its side as well. Does the bead then still press harder
than the water, all the way round? And when the goggle is opened again its pods fold down about these boots, by 105 degrees: do rubber and glue bear that?

Boot, frames and key come from the 3D file, how hard they are squeezed from squeeze.py's record. The rubber is calculated in three dimensions, as rubber that moves far.
What this counts on stands in README.md.

Needs gmsh, pypardiso, manifold3d, numpy, scipy and matplotlib.
"""
import concurrent.futures
import json
import math
import multiprocessing
import os
import pathlib
import sys

os.environ.setdefault("OMP_NUM_THREADS", "2")                                           # two sums side by side
os.environ.setdefault("MKL_NUM_THREADS", os.environ["OMP_NUM_THREADS"])
import numpy as np  # noqa: E402
from scipy import sparse  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "mechanical/onshape"), str(ROOT / "mechanical/helmet"), str(HERE)]
from keys import Rubber, modulus, section, tidy  # noqa: E402
from layout import NOW  # noqa: E402
from squeeze import FACES  # noqa: E402
from together import FOLD, steps_between  # noqa: E402

DEEP = 20 * 9.81e-3                     # N/mm2 of 20 m of water (ENV-2)
JET, LEAST, THIN = 0.6, 0.45, 1.33      # N on each mm of the hardest and the softest jet that the test allows, and mm of its thickness where it is thinnest (jets.py)
EYES = 64, 72                           # mm between the eyes: as the boot is made, and where its ends stand furthest aside
SHORE = {"boot": 40, "key": 50}         # A
HARD, GENTLE = 60.0, 0.02               # N/mm3 by which metal pushes back, and mm in which it begins to
LIP, EDGE = 0.3, 0.2                    # mm: how round the edge of the lid's lip is, and that of a frame's hole (FN-128)
DOWN = 0.49 + 0.25                      # mm that a key goes down until the switch under it is at its end, with every size at its widest (keys.py)
# Friction of silicone on metal. Measured between silicone of 60A and bare aluminium: 0.45 at 0.07 N/mm2, 0.23 at 0.7, 0.16 at 1.4 (https://www.mdpi.com/2075-4442/5/4/45, figure 11).
# A bead presses with 0.5 to 1.5. Ours is softer, lies on hard anodise and gets wet on its outside, so we count on half of that. For the keys also what was measured, and a quarter of it, as grease may leave
RUBS = 0.05, 0.1, 0.2
GLUED = 1e3                             # N/mm2, in place of that: a rim that is glued to its seat doesn't slip
FILLING = 2.5                           # N/mm3 by which the silicone in a boot's ends pushes back: 2 N/mm2 stiff (45A), squeezed over the 1.7 mm to its middle by a strip 0.5 mm wide
GRIP = 30.0                             # N/mm3 by which friction pulls back before it slips
WIRES = 0.7, 2.2                        # mm: half the height and half the width of the 30 wires in a boot, where its walls squeeze them flat when a pod is folded down
STICKS = 300.0                          # N/mm by which each flange is kept in its place while it is being squeezed, or it would float
FOOT, NECK, ROOT_OF_KEY = 0.12, 0.17, 0.2   # mm: the radii in the mould where a bead stands on its flange, where the tube leaves it, and where a key's web meets cap and plunger. The 3D file leaves them out
FINE, FLANGE, COARSE = 0.3, 0.55, 1.1   # mm: how long a cell's edges are at the beads, in the rest of a flange and in the tube
LEAN = 0.03                             # mm by which everything is pressed from the start, so that nothing floats
EDGES = (0, 1), (1, 2), (0, 2), (0, 3), (2, 3), (1, 3)


# ---------------------------------------------------------------- rubber that moves far, in three dimensions
def curved(shares):
    """How the ten functions of a tetrahedron change along its three sides, at places given by the shares of its four corners."""
    along = np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1.0]])
    return np.stack([(4 * shares[:, [i]] - 1) * along[i] for i in range(4)] + [4 * (shares[:, [i]] * along[j] + shares[:, [j]] * along[i]) for i, j in EDGES], 1)


def mesh(build, size):
    """Tetrahedra with ten nodes in what build() draws, and the triangles with six on its outside. size: in gmsh's words how long an edge may be at x, y, z."""
    import gmsh
    gmsh.initialize(["", "-v", "0"], interruptible=False)
    build(gmsh.model)
    gmsh.model.occ.synchronize()
    field = gmsh.model.mesh.field.add("MathEval")
    gmsh.model.mesh.field.setString(field, "F", size)
    gmsh.model.mesh.field.setAsBackgroundMesh(field)
    for source in ("FromPoints", "FromCurvature", "ExtendFromBoundary"):
        gmsh.option.setNumber("Mesh.MeshSize" + source, 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.optimize("Netgen")
    gmsh.model.mesh.setOrder(2)
    tags, at, _ = gmsh.model.mesh.getNodes()
    cells, faces = (gmsh.model.mesh.getElementsByType(kind)[1].astype(int) for kind in (11, 9))
    gmsh.finalize()
    used, cells = np.unique(cells, return_inverse=True)
    where = np.zeros(int(tags.max()) + 1, int)
    where[tags.astype(int)] = np.arange(len(tags))
    at, cells, faces = at.reshape(-1, 3)[where[used]], cells.reshape(-1, 10), np.searchsorted(used, faces).reshape(-1, 6)
    turned = np.linalg.det(at[cells[:, 1:4]] - at[cells[:, :1]]) < 0
    cells[turned] = cells[turned][:, [1, 0, 2, 3, 4, 6, 5, 9, 8, 7]]
    to = curved(np.concatenate([np.eye(4), [(np.eye(4)[i] + np.eye(4)[j]) / 2 for i, j in EDGES]]))
    for _ in range(20):                                                                 # where a small radius folds a cell over, its edges are made straight
        bad = cells[np.linalg.det(np.einsum("eni,qnj->eqij", at[cells], to)).min(1) < 0.3 * np.linalg.det(at[cells[:, 1:4]] - at[cells[:, :1]])]
        if not len(bad):
            return at, cells, faces
        for k, (i, j) in enumerate(EDGES):
            at[bad[:, 4 + k]] = (at[bad[:, i]] + at[bad[:, j]]) / 2
    raise ArithmeticError("the mesh stays folded")


class Soft:
    """A piece of rubber that bears on metal which doesn't give way, and where it lies when its forces balance."""

    def __init__(self, at, cells, faces, stiffness):
        import pypardiso
        self.at, self.cells, self.faces, self.count = at, cells, faces, 3 * len(at)
        self.shear = stiffness / 2 / 1.49                                               # Poisson's ratio 0.49
        self.small = 2 * self.shear                                                     # how much every place resists a change of its volume by itself: enough that none of them folds over
        self.bulk = stiffness / 3 / (1 - 0.98) - self.small                             # and how much a whole cell does
        near, far = 0.5854101966249685, 0.1381966011250105                              # four places in a cell
        change = curved(np.full((4, 4), far) + np.eye(4) * (near - far))
        to = np.einsum("eni,qnj->eqij", at[cells], change)
        self.grad, self.volume = np.einsum("qnj,eqji->eqni", change, np.linalg.inv(to)), np.linalg.det(to) / 24
        self.whole = self.volume.sum(1)
        # six places on a face
        a, b, wa, wb = 0.445948490915965, 0.091576213509771, 0.223381589678011, 0.109951743655322
        part = np.concatenate([np.full((3, 3), q) + np.eye(3) * (1 - 3 * q) for q in (a, b)])
        along, pairs = np.array([[-1, -1], [1, 0], [0, 1.0]]), ((0, 1), (1, 2), (2, 0))
        self.side = np.stack([part[:, i] * (2 * part[:, i] - 1) for i in range(3)] + [4 * part[:, i] * part[:, j] for i, j in pairs], 1)
        bends = np.stack([(4 * part[:, [i]] - 1) * along[i] for i in range(3)] + [4 * (part[:, [i]] * along[j] + part[:, [j]] * along[i]) for i, j in pairs], 1)
        flat = np.einsum("fni,qnj->fqij", at[faces], bends)
        out = np.cross(flat[..., 0], flat[..., 1])
        size = np.linalg.norm(out, axis=2)
        self.area, self.out, self.face = size * np.repeat([wa, wb], 3) / 2, out / size[..., None], self.places(np.zeros(self.count))
        self.turn = 1.0 if (self.area[..., None] * self.out * self.face).sum() > 0 else -1.0     # the volume inside comes out positive when they look outwards
        self.out = self.turn * self.out
        self.bends, self.parts, self.wet, self.depth = bends, np.repeat([wa, wb], 3) / 2, np.zeros(len(faces), bool), 0.0
        self.ends = 0.0, 1.0                                                            # of the wet faces, along z
        # where each cell's and face's share goes in the large table
        self.dof, self.face_dof = ((3 * q[:, :, None] + np.arange(3)).reshape(len(q), -1) for q in (cells, faces))
        row, column = (np.concatenate([put(q, q.shape[1]).ravel() for q in (self.dof, self.face_dof)]).astype(np.int64)
                       for put in (lambda q, n: np.repeat(q, n, 1), lambda q, n: np.tile(q, (1, n))))
        key, self.where = np.unique(row * self.count + column, return_inverse=True)
        self.index, self.start = (key % self.count).astype(np.int32), np.searchsorted(key // self.count, np.arange(self.count + 1)).astype(np.int32)
        self.diagonal = np.searchsorted(key, np.arange(self.count, dtype=np.int64) * (self.count + 1))
        self.upper = key // self.count <= self.index                                    # the table is the same above and below its diagonal, and the solver wants one half of it
        self.upper_start = np.concatenate([[0], np.cumsum(np.add.reduceat(self.upper, self.start[:-1]))]).astype(np.int32)
        self.fixed, self.stops = np.zeros(self.count, bool), []                         # stops: which faces, and a function that says how deep a place is in the metal and which way is out
        self.springs = np.zeros(self.count)                                             # N/mm by which every node is kept where it is made
        self.firm = {}                                                                  # the stops that are softer than metal: by how many N/mm3 they push back
        self.rubbing, self.glued, self.rubs = {}, (), RUBS[1]                           # for the stops that hold by friction too: where each place stuck, x and y, and how much it bears, N/mm2
        self.solver, self.failed, self.sorted = pypardiso.PyPardisoSolver(mtype=2), pypardiso.pardiso_wrapper.PyPardisoError, False
        self.rows = (key // self.count).astype(np.int32)

    def places(self, moved):
        return np.einsum("qn,fni->fqi", self.side, (self.at + moved.reshape(-1, 3))[self.faces])

    def stretched(self, moved):
        return np.einsum("eni,eqnj->eqij", moved.reshape(-1, 3)[self.cells], self.grad) + np.eye(3)

    def longer(self, moved):
        """How many times as long the rubber is where it is pulled most, in each cell."""
        return np.linalg.svd(self.stretched(moved), compute_uv=False)[..., 0].mean(1)

    def presses(self, moved):
        """N/mm2 by which each stop pushes back at every place of its faces."""
        at, out = self.places(moved), []
        for k, (which, stop) in enumerate(self.stops):
            out.append(against(stop(at[which])[0], self.firm.get(k, HARD)))
        return out

    def slid(self, at, k):
        """How far the places of a stop have gone along it from where they stuck, which way, and by how many N/mm2 friction pulls them back."""
        home, most = self.rubbing[k]
        off = at[self.stops[k][0]] @ self.along(k).T - home - self.carried(k)
        far = np.hypot(off[..., 0], off[..., 1])
        return far, off / np.maximum(far, 1e-12)[..., None], np.minimum(GRIP * far, most)

    def along(self, k):
        """The two ways in which a rim can slip on a stop."""
        return np.eye(3)[:2]

    def carried(self, k):
        """How far the metal of a stop has moved since then."""
        return 0.0

    def sticks(self, moved):
        """From here on the rims are held by friction alone."""
        at, self.springs = self.places(moved), 0 * self.springs
        self.rubbing = {k: (at[self.stops[k][0]] @ self.along(k).T - self.carried(k), None) for k in self.rims}
        self.bears(moved)

    def bears(self, moved):
        """How much friction bears follows from how hard the metal presses."""
        presses = self.presses(moved)
        self.rubbing = {k: (home, GLUED + 0 * presses[k] if k in self.glued else self.rubs * presses[k]) for k, (home, _) in self.rubbing.items()}

    def grown(self, j):
        """How many times its size each cell has: mostly this pushes back, not each place of it by itself, or cells that hardly change their size would lock."""
        return (self.volume * j).sum(1) / self.whole

    def skin(self, moved):
        """Deep water takes as much work as the volume that it gains, and that is how much of a flow that springs up evenly everywhere goes through the wet faces. This one stands still
        at the two walls, self.ends, so that the edges of the wet faces there add nothing: it runs along z beside them, and away from the axis halfway between them.
        What comes back, for every place of the wet faces: the two ways along the face, the flow, how it changes with the place, and how that change changes along z."""
        at = (self.at + moved.reshape(-1, 3))[self.faces[self.wet]]
        here, (along, across) = np.einsum("qn,fni->fqi", self.side, at), np.einsum("qnk,fni->kfqi", self.bends, at)
        (x, y, z), (low, high) = here.transpose(2, 0, 1), self.ends
        half = 0.35 * (high - low)
        t, most = np.clip((z - (low + high) / 2) / half, -1, 1), (high - low) / half * 15 / 16 / 2
        out, more, still = most * (1 - t ** 2) ** 2, -4 * most * t * (1 - t ** 2) / half, most * (12 * t ** 2 - 4) / half ** 2 * (np.abs(t) < 1)
        flow = np.stack([x * out, y * out, z - low - 2 * most * half * (t - 2 * t ** 3 / 3 + t ** 5 / 5 + 8 / 15)], 2)
        none = np.zeros(z.shape)
        change = np.stack([np.stack([out, none, x * more], 2), np.stack([none, out, y * more], 2), np.stack([none, none, 1 - 2 * out], 2)], 2)
        return along, across, flow, change, np.stack([more, more, x * still, y * still, -2 * more], 2)

    def sunk(self, moved):
        """How that volume changes with every node."""
        along, across, flow, change, _ = self.skin(moved)
        return np.bincount(self.face_dof[self.wet].ravel(), sum(np.einsum("q,qn,fqi->fni", self.turn * self.parts, share, way) for share, way in (
            (self.side, np.einsum("fqk,fqki->fqi", np.cross(along, across), change)), (self.bends[..., 0], np.cross(across, flow)), (self.bends[..., 1], np.cross(flow, along)))).ravel(), self.count)

    def work(self, moved, load):
        """What has gone into it. Where this is least the forces balance."""
        f = self.stretched(moved)
        j = np.linalg.det(f)
        if not j.min() > 0.05:
            return np.inf
        kept = (self.volume * (self.shear / 2 * (j ** (-2 / 3) * (f ** 2).sum((2, 3)) - 3) + self.small / 2 * np.log(j) ** 2)).sum() + (self.whole * self.bulk / 2 * (self.grown(j) - 1) ** 2).sum()
        at = self.places(moved)
        for k, (which, stop) in enumerate(self.stops):
            deep = np.maximum(stop(at[which])[0], 0)
            kept += (self.firm.get(k, HARD) * self.area[which] * np.where(deep < GENTLE, deep ** 3 / 6 / GENTLE, deep ** 2 / 2 - GENTLE * deep / 2 + GENTLE ** 2 / 6)).sum()
        for k, (_, most) in self.rubbing.items():
            far = self.slid(at, k)[0]
            kept += (self.area[self.stops[k][0]] * np.where(GRIP * far < most, GRIP * far ** 2 / 2, most * far - most ** 2 / 2 / GRIP)).sum()
        if self.depth:
            along, across, flow = self.skin(moved)[:3]
            kept += self.depth * (self.turn * self.parts * (flow * np.cross(along, across)).sum(2)).sum()
        return kept + 0.5 * self.springs @ moved ** 2 - load @ moved

    def slope(self, moved, load):
        """The forces left over on every node, and how they change with each."""
        f = self.stretched(moved)
        j, inverse = np.linalg.det(f), np.linalg.inv(f).swapaxes(2, 3)
        g, square = self.shear * j ** (-2 / 3), (f ** 2).sum((2, 3))
        apart, squeeze, own = f - (square / 3)[..., None, None] * inverse, self.bulk * (self.grown(j) - 1)[:, None] * j, self.small * np.log(j)
        stress = g[..., None, None] * apart + (squeeze + own)[..., None, None] * inverse
        left = np.bincount(self.dof.ravel(), np.einsum("eqij,eqnj,eq->eni", stress, self.grad, self.volume).ravel(), self.count) - load
        e, q = j.shape
        f9, i9, a9 = (m.reshape(e, q, 9) for m in (f, inverse, apart))
        stiff = (-2 / 3 * g)[..., None, None] * (i9[..., :, None] * f9[..., None, :] + a9[..., :, None] * i9[..., None, :])
        stiff += (squeeze + self.small)[..., None, None] * i9[..., :, None] * i9[..., None, :]
        stiff -= (squeeze + own - g * square / 3)[..., None, None] * np.einsum("eqil,eqkj->eqijkl", inverse, inverse).reshape(e, q, 9, 9)
        stiff[..., np.arange(9), np.arange(9)] += g[..., None]
        stiff *= self.volume[..., None, None]
        grad = self.grad.swapaxes(2, 3)
        half = (stiff.reshape(e, q, 27, 3) @ grad).reshape(e, q, 3, 3, 3, 10).transpose(0, 1, 2, 4, 5, 3).reshape(e, q, 90, 3)
        cells = (half @ grad).sum(1).reshape(e, 3, 3, 10, 10).transpose(0, 4, 1, 3, 2).reshape(e, 900)
        swell = np.einsum("eq,eqij,eqnj->eni", self.volume * j, inverse, self.grad).reshape(e, 30)
        cells += ((self.bulk / self.whole)[:, None, None] * swell[:, :, None] * swell[:, None, :]).reshape(e, 900)
        at, faces = self.places(moved), np.zeros((len(self.faces), 18, 18))
        for k, (which, stop) in enumerate(self.stops):
            deep, way = stop(at[which])
            deep, hard = np.maximum(deep, 0), self.firm.get(k, HARD)
            force = against(deep, hard) * self.area[which]
            np.subtract.at(left, self.face_dof[which].ravel(), np.einsum("fq,fqi,qn->fni", force, way, self.side).ravel())
            much = hard * np.minimum(deep / GENTLE, 1) * self.area[which]
            on = much.any(1)
            b = np.einsum("fqi,qn->fqni", way[on], self.side).reshape(-1, 6, 18)
            faces[np.flatnonzero(which)[on]] += np.einsum("fqa,fq,fqb->fab", b, much[on], b)
        for k, (_, most) in self.rubbing.items():
            which = np.flatnonzero(self.stops[k][0])
            far, way, force = self.slid(at, k)
            on = most.any(1)
            which, far, way, force, sticks, along = which[on], far[on], way[on], force[on], (GRIP * far < most)[on], self.along(k)
            np.add.at(left, self.face_dof[which].ravel(), np.einsum("fq,fqi,qn->fni", force * self.area[which], way @ along, self.side).ravel())
            much = np.where(sticks, GRIP, force / np.maximum(far, 1e-9))[..., None, None] * (np.eye(2) - np.where(sticks, 0, 1)[..., None, None] * way[..., None] * way[..., None, :])
            faces[which] += np.einsum("fq,fqij,qn,qm->fnimj", self.area[which], along.T @ much @ along, self.side, self.side).reshape(-1, 18, 18)
        if self.depth:
            along, across, flow, change, (xz, yz, zx, zy, zz) = (*(q := self.skin(moved))[:4], q[4].transpose(2, 0, 1))
            much, out = self.depth * self.turn * self.parts, np.cross(along, across)
            left += self.depth * self.sunk(moved)
            back, same = change.swapaxes(2, 3), np.broadcast_to(np.eye(3), change.shape)
            twice = np.zeros(change.shape)                                              # and how the change of the flow changes with the place itself
            twice[..., 0, 2], twice[..., 1, 2], twice[..., 2, 2] = out[..., 0] * xz, out[..., 1] * yz, (out[..., 0] * zx + out[..., 1] * zy + out[..., 2] * zz) / 2
            half = np.einsum("q,qn,qm,fqij->fnimj", much, self.side, self.side, twice)
            for one, other, way, first in ((self.side, self.bends[..., 0], -across, back), (self.side, self.bends[..., 1], along, back), (self.bends[..., 0], self.bends[..., 1], -flow, same)):
                turned = np.cross(way[..., None, :], np.eye(3)).swapaxes(2, 3)          # way x, as a table
                half += np.einsum("q,qn,qm,fqij->fnimj", much, one, other, first @ turned)
            half = half.reshape(-1, 18, 18)
            faces[self.wet] += half + half.swapaxes(1, 2)
        table = np.bincount(self.where, np.concatenate([cells.ravel(), faces.ravel()]), len(self.index))
        table[self.diagonal] += self.springs
        return left + self.springs * moved, table

    def step(self, table, right, held):
        """Where the nodes go if the forces went on changing like that, and by how many N/mm every node had to be held for it: where the rubber would snap away by itself, more."""
        table, right = table.copy(), np.where(self.fixed, 0, right)
        table[self.fixed[self.rows] | self.fixed[self.index]] = 0
        table[self.diagonal[self.fixed]] = 1
        while held < 1e3:
            stiff = table.copy()
            stiff[self.diagonal] += held
            half = sparse.csr_matrix((stiff[self.upper], self.index[self.upper], self.upper_start), (self.count, self.count))
            try:
                for phase in (22, 33) if self.sorted else (11, 22, 33):                 # in which order to take the rows is found once and for all
                    self.solver.set_phase(phase)
                    found = self.solver._call_pardiso(half, right)
                self.sorted = True
                return found, held
            except self.failed:                                                         # a push would move it the other way: not a hollow but a ridge
                held = max(4 * held, 0.005)
        raise ArithmeticError("no way down found")

    fine = 3e-4                             # N that may be left over on a node

    def settle(self, moved, load):
        """Newton's way to the balance, never uphill: a step that promises too much is halved, and the nodes are held only where the rubber would snap away. Fixed nodes stay where they are in moved."""
        moved, held = moved.copy(), 0.0
        here, (left, table) = self.work(moved, load), self.slope(moved, load)
        for _ in range(400):                                                            # the walls of a tube that fold in take 50
            if np.abs(np.where(self.fixed, 0, left)).max() < self.fine:
                return moved
            step, held = self.step(table, -left, held)
            down, part = left @ step, min(1, 0.4 / max(1e-9, np.abs(step).max()))
            for _ in range(8):
                there = self.work(moved + part * step, load)
                if there <= here + 0.1 * part * down or -part * down < 1e-10:
                    moved, here, held = moved + part * step, there, held / 4 if held > 1e-3 else 0.0
                    left, table = self.slope(moved, load)
                    break
                part /= 2
            else:
                held = max(4 * held, 0.005)
        raise ArithmeticError("no balance found in so many steps")

    def go(self, stages, moved):
        """Through several stages, each (how far, a function that sets it and returns the load), every first guess drawn on from the last two, or as that function says."""
        past = []
        for far, put in stages:
            self.start = 0.0
            load, on = put(far), 0 if len(past) < 2 else (far - past[-1][0]) / (past[-1][0] - past[-2][0])
            plain = self.work(moved, load)
            while on > 0.05 and not self.work(moved + on * (moved - past[-2][1]), load) < plain:    # where walls already lie on each other, going on like that would push them through
                on /= 2
            moved = self.settle(moved + (on * (moved - past[-2][1]) if on > 0.05 else self.start), load)
            for again in range(25 if self.rubbing else 0):                              # friction goes by how hard it is pressed, and that by how it lies, so a few times over
                self.bears(moved)
                before, moved = moved, self.settle(moved, load)
                if again > 6 and np.abs(moved - before).max() > 0.1:
                    raise ArithmeticError("comes out of its seat")
                if np.abs(moved - before).max() < (3e-3 if far == stages[-1][0] else 0.02):
                    break
            past.append((far, moved))
        return moved

    def under(self, far, load):
        """Part of a load, or without one of the deep water."""
        if load is None:
            self.depth = far * DEEP
            return np.zeros(self.count)
        return far * load

    def pressed(self, where, per_area, along=None):
        """A pressure on the outside as it is made: against its faces, or in one direction on all that looks its way."""
        push = -self.out if along is None else np.maximum(-(self.out @ np.asarray(along, float)), 0)[..., None] * np.asarray(along, float)
        load = np.zeros(self.count)
        np.add.at(load, self.face_dof.ravel(), np.einsum("fq,fqi,qn->fni", np.where(where, per_area, 0) * self.area, push, self.side).ravel())
        return load


# ---------------------------------------------------------------- the shapes in the 3D file
def drawn(path):
    """Boot, its frames and a key with its plate and lid, in mm as they are made."""
    import helmet
    solids = {}
    for _, name, solid in helmet.read_glb(pathlib.Path(path))[1]:
        if name in ("Pod cable boot", "Pod cable frame", "Key", "Key plate", "Button lid"):
            solids.setdefault(name, []).append(solid)
    left = {name: sorted((q.rotate((90, 0, 0)) for q in solids[name] if q.bounding_box()[0] > 0), key=lambda q: q.bounding_box()[2]) for name in ("Pod cable boot", "Pod cable frame")}

    def boxes(solid, high):
        """Width, height and middle of every outline at this distance ahead of the eye, the largest first."""
        q = [np.array(line) for line in solid.slice(high).to_polygons()]
        return sorted(((*np.ptp(line, 0), *(line.max(0) + line.min(0)) / 2) for line in q), reverse=True)
    boot, (near, far) = left["Pod cable boot"][0], left["Pod cable frame"]
    low, wall, end, room = boot.bounding_box()[2], near.bounding_box()[2], far.bounding_box()[5], float(FACES["Cable boot"][4].split()[1])
    frame = near.bounding_box()[5] - wall - room
    tube, way = boxes(boot, wall + room + frame / 2)[:2]
    hole, other = boxes(near, wall + room + frame / 2)[1], boxes(boot, end - room - frame / 2)[0]
    steps = np.arange(0.02, 1.2, 0.01)
    wide = np.array([boxes(boot, low + q)[1][0] for q in steps])                        # of the inner outline: the ring of the bead, then the way through the flange
    bead = float(steps[wide < way[0] + 0.1][0])
    outer, inner = boxes(boot, low + bead - 0.02)[:2]
    feet = sorted(boxes(near, wall + room / 2)[:2], key=lambda q: q[2])                 # of the frame, on either side of the flange
    found = {"tube": tube[:2], "way": way[:2], "long": end - wall, "room": room, "frame": frame, "gap": (hole[0] - tube[0]) / 2, "bead": bead, "flange": FACES["Cable boot"][2] - bead,
             "beside": (feet[1][2] - feet[1][0] / 2 - feet[0][2] - feet[0][0] / 2 - boxes(boot, low + bead + 0.05)[0][0]) / 2, "bead_wide": (outer[0] - inner[0]) / 2, "bead_out": ((outer[0] + inner[0]) / 2 - tube[0]) / 2, "slant": (other[2] - tube[2], tube[3] - other[3])}

    key, plate, lid = (solids[name][0] for name in ("Key", "Key plate", "Button lid"))
    lo, hi = np.array(key.bounding_box()).reshape(2, 3)
    _, y, z = (lo + hi) / 2
    line = tidy(max(section(key, y, z), key=len))
    seat = line[line[:, 0] > line[:, 0].max() - 0.02][:, 1].min()                       # where its flange lies on the plate
    around = [np.array(q) for q in lid.rotate((0, -90, 0)).slice(seat + float(FACES["Key"][4].split()[1]) / 2).to_polygons()]
    pocket = min(float(np.ptp(q, 0).max()) / 2 for q in around if (q.min(0) < (-z, y)).all() and (q.max(0) > (-z, y)).all())        # round in the lid, and the key's flange lies in it
    plate, lid = (np.concatenate(section(q, y, z, 7)) for q in (plate, lid))
    face = plate[:, 1].max()
    found["key"] = {"line": (line - (0, seat)).round(3).tolist(), "room": float(FACES["Key"][4].split()[1]), "bead": round(FACES["Key"][2] - float(FACES["Key"][4].split()[1]), 2), "bead_at": line[line[:, 1].argsort()][(np.sort(line[:, 1]) > seat + 0.6) & (np.sort(line[:, 1]) < seat + 1)][:, 0].mean(), "opening": lid[:, 0].min(), "pocket": pocket, "lip": lid[lid[:, 0] < 5][:, 1].max() - seat,
                    "hole": plate[:, 0].min(), "recess": plate[plate[:, 1] > face - 0.02][:, 0].min(), "floor": face - plate[plate[:, 0] < plate[:, 0].min() + 0.02][:, 1].max()}
    return json.loads(json.dumps(found), parse_float=lambda v: round(float(v), 3))


def squeezed(name):
    """mm by which a soft part's rim is squeezed when all sizes come out tightest, as usual and widest: squeeze.py's record."""
    _, _, thick, varies, _, _ = FACES[name]
    more, less = varies if isinstance(varies, tuple) else (varies, varies)
    room = json.loads((HERE / "squeeze.json").read_text())[NOW][name]["room_mm"]
    return [round(t - r, 2) for t, r in zip((thick + more, thick, thick - less), room)]


def level(deep, way):
    """A level face for Soft.stops: how deep every place is in it, and the way out, up or down."""
    out = np.zeros((*deep.shape, 3))
    out[..., 2] = way
    return deep, out


def rounded(line, radius):
    """The outline of half a key with a radius where its web meets cap and plunger, and without the step of a few hundredths of a millimetre beside its bead."""
    out, n = [], len(line)
    for k, here in enumerate(line):
        before, after = line[k - 1], line[(k + 1) % n]
        a, b = before - here, after - here
        inward = a[0] * b[1] - a[1] * b[0] > 0                                          # the outline runs with the rubber on its left
        if inward and min(np.hypot(*a), np.hypot(*b)) > 2 * radius and abs(a @ b) < 1e-3:
            a, b = a / np.hypot(*a), b / np.hypot(*b)
            out += [here + radius * ((1 - math.sin(t)) * a + (1 - math.cos(t)) * b) for t in np.linspace(0, math.pi / 2, 5)]
        else:
            out.append(here)
    return np.array([p for k, p in enumerate(out) if k == 0 or np.hypot(*(p - out[k - 1])) > 0.045])


def slot(x, y, wide, high):
    """How far outside a slot with round ends a place is, and the way out of it."""
    a = np.clip(x, -(wide - high) / 2, (wide - high) / 2)
    r = np.maximum(np.hypot(x - a, y), 1e-9)
    return r - high / 2, (x - a) / r, y / r


def corner(inwards, over, round_):
    """How deep a place is in metal with a rounded edge, from how far it stands inside that edge's wall and over its top, and the way out: inwards, up."""
    inwards, over = inwards + round_, over + round_
    a, b = np.maximum(inwards, 0), np.maximum(over, 0)
    far, side = np.hypot(a, b), np.where(inwards > over, 1.0, 0.0)
    a, b = np.where(far > 0, a / np.maximum(far, 1e-9), side), np.where(far > 0, b / np.maximum(far, 1e-9), 1 - side)
    return round_ - far - np.minimum(np.maximum(inwards, over), 0), a, b


def against(deep, hard=HARD, gentle=GENTLE):
    """N/mm2 by which metal pushes back."""
    deep = np.maximum(deep, 0)
    return hard * np.where(deep < gentle, deep ** 2 / 2 / gentle, deep - gentle / 2)


def round_it(x, y, wide, high, many=30):
    """Into which of so many equal parts of a slot's outline each place falls, and how long one part is."""
    half, r = (wide - high) / 2, high / 2
    turn = np.arctan2(y, np.abs(x) - half) + math.pi / 2
    along = np.where(np.abs(x) <= half, np.where(y < 0, x, 2 * half + math.pi * r - x), np.where(x > 0, half + r * turn, -half - r * turn))
    whole = 4 * half + 2 * math.pi * r
    return (along % whole / whole * many).astype(int) % many, whole / many


# ---------------------------------------------------------------- the boot
class Boot(Soft):
    """A boot between the pod's cover, at z = 0, and the housing's chin: x is the way the eyepieces slide, y is up. Its rims are glued to both, or held by friction alone. full: with silicone in its ends."""
    small_to = 1.8                                                                      # mm from each end to where the cells get larger

    def __init__(self, s, glued=True, full=True, shore=SHORE["boot"]):
        self.s, self.squeeze, self.aside, (wide, high) = s, 0.0, 0.0, s["tube"]
        edge = (wide + 2 * s["bead_out"] + s["bead_wide"]) / 2 + 0.4, (high + 2 * s["bead_out"] + s["bead_wide"]) / 2 + 0.7     # the flange a little wider than drawn: beside the bead there would be no room for a cell
        ends = s["room"] - s["flange"], s["room"], s["long"] - s["room"], s["long"] - s["room"] + s["flange"]
        self.inner = s["room"] + s["frame"], s["long"] - s["room"] - s["frame"]         # between the frames

        def build(model):
            occ = model.occ

            def bar(w, h, z0, z1):
                half, r = (w - h) / 2, h / 2
                return occ.fuse([(3, occ.addBox(-half, -r, z0, 2 * half, h, z1 - z0))], [(3, occ.addCylinder(k * half, 0, z0, 0, 0, z1 - z0, r)) for k in (-1, 1)])[0]
            more, (near, far) = [], (ends[0], ends[3])
            for out, z in ((1, near), (-1, far)):
                more.append((3, occ.addBox(-edge[0], -edge[1], min(z, z + out * s["flange"]), 2 * edge[0], 2 * edge[1], s["flange"])))
                top, w, h = z - out * s["bead"], wide + 2 * s["bead_out"], high + 2 * s["bead_out"]
                z0, z1 = sorted((top, z + out * 0.05))
                ring, _ = occ.cut(bar(w + s["bead_wide"], h + s["bead_wide"], z0, z1), bar(w - s["bead_wide"], h - s["bead_wide"], z0 - 1, z1 + 1))
                occ.synchronize()
                flat = [f for f in model.getBoundary(ring, False, False, False) if abs(occ.getCenterOfMass(*f)[2] - top) < 1e-6]
                more += occ.fillet([ring[0][1]], sorted({abs(c[1]) for c in model.getBoundary(flat, False, False, False)}), [s["bead_wide"] / 2 - 0.06], True)
            whole, _ = occ.fuse(bar(wide, high, near, far), more)
            occ.synchronize()
            feet, necks = [], []                                                        # the radii of the mould: where the bead stands on the flange, and where the tube leaves it
            for c in model.getEntities(1):
                x0, y0, z0, x1, y1, z1 = model.getBoundingBox(*c)
                across, up = max(abs(x0), abs(x1)), max(abs(y0), abs(y1))
                if abs(z0 - z1) < 1e-4 and min(abs(z0 - near), abs(z0 - far)) < 1e-4 and across < edge[0] - 0.1 and up < edge[1] - 0.1:
                    feet.append(c[1])
                if abs(z0 - z1) < 1e-4 and min(abs(z0 - ends[1]), abs(z0 - ends[2])) < 1e-4 and across < wide / 2 + 0.01 and up < high / 2 + 0.01:
                    necks.append(c[1])
            if (len(feet), len(necks)) != (16, 8):
                raise SystemExit("the boot isn't drawn as it was: look at its edges again")
            whole = occ.fillet([whole[0][1]], feet + necks, [FOOT] * 16 + [NECK] * 8, True)
            occ.cut(whole, bar(*s["way"], -1, s["long"] + 1))
        half, r = (wide - high) / 2, high / 2 + s["bead_out"]                           # small cells at the beads alone: elsewhere they would only crease where the rubber folds
        beside = f"(0.5 + 0.5 * tanh(5 * (Fabs(Sqrt((x - Max({-half}, Min({half}, x)))^2 + y*y) - {r}) - {s['bead_wide'] / 2 + 0.25})))"
        at, cells, faces = mesh(build, f"{FINE} + {FLANGE - FINE} * {beside} + {COARSE - FLANGE} * (0.5 + 0.5 * tanh(3 * (z - {self.small_to}))) * (0.5 - 0.5 * tanh(3 * (z - {s['long'] - self.small_to})))")
        m = at[faces[:, :3]].mean(1)
        out, flat = slot(m[:, 0], m[:, 1], wide, high)[0], np.cross(at[faces[:, 1]] - at[faces[:, 0]], at[faces[:, 2]] - at[faces[:, 0]])
        self.bore = (np.abs(slot(m[:, 0], m[:, 1], *s["way"])[0]) < 0.3) & (np.abs(flat[:, 2]) < 0.5 * np.linalg.norm(flat, axis=1))
        self.tube = ~self.bore & (m[:, 2] > self.inner[0]) & (m[:, 2] < self.inner[1])
        crest = slot(m[:, 0], m[:, 1], wide + 2 * s["bead_out"], high + 2 * s["bead_out"])[0]
        wet = ~self.bore & ((crest > 0) | (m[:, 2] > ends[0] + 1e-3) & (m[:, 2] < ends[3] - 1e-3))                       # all that lies outside the two beads
        seats = (m[:, 2] < ends[0] + 1e-3) & ~self.bore, (m[:, 2] > ends[3] - 1e-3) & ~self.bore
        flanges = [(np.abs(m[:, 2] - z) < 0.01) & (out > s["gap"]) for z in ends[1:3]]  # only what lies under the frame. Its hole's edge would hold the tube as well: left out
        super().__init__(at + self.axis(at[:, 2]), cells, faces, modulus(shore))        # the mould's slant: the boot is made for 64 mm between the eyes
        self.wet, self.edge = wet, edge[0]
        high = at[faces[:, :3], 1]
        folds = self.bore & (np.abs(high).min(1) > 0.2) & (np.abs(np.sign(high).sum(1)) > 2)      # not the faces in its round ends that lie across the middle
        self.stops = [(seats[0], self.wall), (flanges[0], self.frame), (seats[1], self.chin), (flanges[1], self.other), (folds, self.meet),
                      (self.bore & ((m[:, 2] < ends[1]) | (m[:, 2] > ends[2])), self.filled), (np.abs(m[:, 0]) > edge[0] - 1e-3, self.feet)]
        self.above = np.where(m[folds, 1] > 0, 1.0, -1.0)[:, None]
        self.middle = self.axis(np.einsum("qn,fn->fq", self.side, at[faces[folds], 2]))[..., 1]
        self.rims, self.glued, self.firm = range(4), (0, 2) if glued else (), {5: FILLING * full}
        for seat in seats:
            nodes = np.unique(faces[seat])
            self.springs[3 * nodes] = self.springs[3 * nodes + 1] = STICKS / len(nodes)

    def axis(self, z):
        """Where the tube's middle runs, as it is made."""
        return np.clip((z - self.inner[0]) / (self.inner[1] - self.inner[0]), 0, 1)[..., None] * np.array([*self.s["slant"], 0])

    def wall(self, p):
        return level(self.squeeze - LEAN - (self.s["bead"] + self.s["flange"] - self.s["room"]) - p[..., 2], 1)

    def chin(self, p):
        return level(p[..., 2] - self.s["long"] - (self.s["bead"] + self.s["flange"] - self.s["room"]) + self.squeeze - LEAN, -1)

    def frame(self, p):
        return level(p[..., 2] - self.s["room"] + LEAN, -1)

    def other(self, p):
        return level(self.s["long"] - self.s["room"] - p[..., 2] + LEAN, 1)

    def meet(self, p):
        """Upper and lower wall of the tube fold in as far as the middle, where they lie on each other."""
        way = np.zeros(p.shape)
        way[..., 1] = self.above
        return (self.middle - p[..., 1]) * self.above, way

    def filled(self, p):
        """The silicone round the wires in both walls and in the boot's flanges, FN-139: a flange can't be pulled inwards past it. That it sticks there as well is left out."""
        far = p[..., 2] > self.s["long"] / 2
        out, a, b = slot(p[..., 0] - far * (self.s["slant"][0] + self.aside), p[..., 1] - far * self.s["slant"][1], *self.s["way"])
        return -out, np.stack([a, b, 0 * a], -1)

    def feet(self, p):
        """The frames' feet on either side of the flanges, in the way in which the eyepieces slide."""
        across, way = p[..., 0] - (p[..., 2] > self.s["long"] / 2) * (self.s["slant"][0] + self.aside), np.zeros(p.shape)
        way[..., 0] = -np.sign(across)
        return np.abs(across) - self.edge - self.s["beside"], way

    def press(self, squeeze):
        self.squeeze, over = squeeze, self.s["bead"] + self.s["flange"] - self.s["room"] - squeeze
        self.ends = -over - LEAN, self.s["long"] + over + LEAN                          # where the two walls stand
        return np.zeros(self.count)

    def slide(self, aside):
        """The housing's end moves, seen from the pod."""
        self.start = np.zeros(self.count)
        self.start[::3] = (aside - self.aside) * np.clip((self.at[:, 2] - self.inner[0]) / (self.inner[1] - self.inner[0]), 0, 1)
        self.aside = aside
        return np.zeros(self.count)

    def carried(self, k):
        return np.array([self.aside * (k > 1), 0])

    def jet(self, which, way, long):
        """A stripe of the jet on these places, as many N as it is long on the tube."""
        load = self.pressed(self.tube[:, None] & which, 1.0, way)
        return load * JET * long / (load.reshape(-1, 3).sum(0) @ np.array(way, float))

    def loads(self):
        """What may press on it: deep water on all that lies outside the beads, for it gets behind the frames too, and the jet's stripe on the tube between them."""
        (x, y, z), wide, long = (self.face - self.axis(self.face[..., 2])).transpose(2, 0, 1), self.s["tube"][0], self.inner[1] - self.inner[0]
        middle = sum(self.inner) / 2
        return {"20 m of water": None,
                "a jet from below, across": self.jet(abs(z - middle) < THIN / 2, (0, 1, 0), wide),
                "a jet from below, across, at the pod's frame": self.jet(abs(z - self.inner[0] - THIN / 2) < THIN / 2, (0, 1, 0), wide),
                "a jet from below, along": self.jet(abs(x) < THIN / 2, (0, 1, 0), long),
                "a jet from the side, along": LEAST / JET * self.jet(abs(y) < THIN / 2, (-1, 0, 0), long)}                # the hardest would push the narrow side onto the far one, which isn't a stop here

    def plane(self, how):
        """How far every node stands from a cut along the tube's middle, level or upright, and which two of its places a picture of that shows."""
        across = int(how == "above")
        return (self.at - self.axis(self.at[:, 2]))[:, across] + 1e-3, (2, 1 - across)

    def tells(self, moved):
        """How hard each bead presses on its wall all the way round, and what else is worth knowing."""
        found, s, presses, places = {}, self.s, self.presses(moved), self.places(moved)
        for end, where in enumerate(("pod", "housing")):
            which = self.stops[2 * end][0]
            at = (self.face[which] - end * np.array([*s["slant"], 0])).reshape(-1, 3)
            wide, high = (q + 2 * s["bead_out"] for q in s["tube"])
            on = np.abs(slot(at[:, 0], at[:, 1], wide, high)[0]) < s["bead_wide"] / 2 + 0.02
            part, long = round_it(at[on, 0], at[on, 1], wide, high)
            most, force = np.zeros(part.max() + 1), np.zeros(part.max() + 1)
            np.maximum.at(most, part, presses[2 * end].ravel()[on])
            np.add.at(force, part, (presses[2 * end] * self.area[which]).ravel()[on] / long)
            slips, holds, inside = 0.0, 0.0, self.face[self.stops[5][0]][..., 2].mean(1) > s["long"] / 2
            for k in (2 * end, 2 * end + 1) if self.rubbing else ():
                far, way, pull = self.slid(places, k)
                slips, holds = max(slips, far[presses[k] > DEEP].max(initial=0)), holds + ((pull * self.area[self.stops[k][0]])[..., None] * way).sum((0, 1))
            glue = np.zeros((len(force), 2))
            if 2 * end in self.glued and self.rubbing:                                  # N on each mm of the rim, along its seat
                far, way, pull = self.slid(places, 2 * end)
                np.add.at(glue, round_it(*at.reshape(*far.shape, 3).mean(1)[:, :2].T, wide, high)[0], ((pull * self.area[which])[..., None] * way).sum(1) / long)
            found[where] = {"bead_N_mm2": [most.min(), np.median(most)], "bead_N_mm": [force.min(), np.median(force)], "held_N": np.hypot(*(holds * np.ones(2))), "slips_mm": slips,
                            "glue_N_mm": np.hypot(*glue.T).max(),
                            "on_the_filling_N": (presses[5] * self.area[self.stops[5][0]])[inside == bool(end)].sum()}
        nodes = np.unique(self.faces[self.bore & (np.abs(self.at[self.faces[:, :3], 2].mean(1) - s["long"] / 2) < s["long"] / 2 - s["room"] - s["frame"])])
        now, before = (self.at + moved.reshape(-1, 3))[nodes], self.at[nodes] - self.axis(self.at[nodes, 2])
        slab, near = np.floor(before[:, 2]).astype(int), np.abs(before[:, 0]) < (s["way"][0] - s["way"][1]) / 2 + 0.01
        found["room_mm"] = min(now[near & (slab == k) & (before[:, 1] > 0), 1].min() - now[near & (slab == k) & (before[:, 1] < 0), 1].max() for k in np.unique(slab[near]))
        found["longer"] = float(np.percentile(self.longer(moved), 99.9))
        return found


class Folded(Boot):
    """A boot while its pod is folded down about it. Here the pod stands still, and the housing's end turns up and moves instead: what lies at p lies at tilt p + gone as seen from there.
    Its rims are glued, its ends full, the wires inside keep its walls apart, and the tube bends over the edges of the two frames' holes."""
    tilt, gone, small_to = np.eye(3), np.zeros(3), 3.5

    def __init__(self, s):
        super().__init__(s)
        m = (self.face - self.axis(self.face[..., 2])).mean(1)
        tube = ~self.bore & (slot(m[:, 0], m[:, 1], *s["tube"])[0] < s["gap"]) & (np.abs(m[:, 2] - s["long"] / 2) < s["long"] / 2 - s["room"] - 0.01)
        self.stops += [(tube & (m[:, 2] < s["long"] / 2), self.hole), (tube & (m[:, 2] > s["long"] / 2), self.other_hole)]
        self.ahead = {k: self.face[which][..., 2].mean(1)[:, None, None] > s["long"] / 2 for k, (which, _) in enumerate(self.stops)}        # which faces lie at the housing's end
        folds, nodes = self.face[self.stops[4][0]], np.unique(self.faces[self.bore])
        self.wires = WIRES[0] * np.maximum(1 - ((folds - self.axis(folds[..., 2]))[..., 0] / WIRES[1]) ** 2, 0)
        aside, along = np.abs((self.at - self.axis(self.at[:, 2]))[nodes, 0]), self.part(self.at[nodes, 2])
        self.narrow = nodes[(aside > (s["way"][0] - s["way"][1]) / 2 + 0.2) & (along > 0.03) & (along < 0.97)]
        self.follow(np.zeros(self.count))

    def part(self, z):
        """Where along the free part of the tube that is, from 0 to 1."""
        return np.clip((z - self.inner[0]) / (self.inner[1] - self.inner[0]), 0, 1)

    def fold(self, place, moved):
        """Degrees, and mm ahead and up (FOLD). Gives a first guess of where the nodes go: at the housing's end all the way with it."""
        at = self.at + moved.reshape(-1, 3)
        seen, a = at @ self.tilt.T + self.gone, math.radians(place[0])
        self.tilt, self.gone = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]), np.array([0, place[2], place[1]])
        t = self.part(self.at[:, 2])[:, None]
        return (t ** 2 * (3 - 2 * t) * ((seen - self.gone) @ self.tilt - at)).ravel()

    def curve(self, z):
        """The middle of the tube for places that were made at z: where it runs, in y and z, and the way out of it that was up. It leaves each end straight, and bends in between as self.bent says."""
        start, way, back = np.array([0, self.inner[0]]), np.array([0, 1]), self.tilt[2, 1:]
        end = ((np.array([0, self.s["slant"][1], self.inner[1]]) - self.gone) @ self.tilt)[1:]
        t, beyond, out = self.part(z)[..., None], (np.minimum(z - self.inner[0], 0) + np.maximum(z - self.inner[1], 0))[..., None], np.hypot(*(end - start)) * 1.1
        here, k = t * (1 - t), np.arange(len(self.bent))
        off, more = t ** k @ self.bent, k * t ** np.maximum(k - 1, 0) @ self.bent
        at = (1 + 2 * t) * (1 - t) ** 2 * start + t ** 2 * (3 - 2 * t) * end + out * here * ((1 - t) * way - t * back) + here ** 2 * off + beyond * np.where(beyond < 0, way, back)
        on = 6 * here * (end - start) + out * ((1 - t) * (1 - 3 * t) * way + t * (3 * t - 2) * back) + 2 * here * (1 - 2 * t) * off + here ** 2 * more
        return at, np.stack([on[..., 1], -on[..., 0]], -1) / np.linalg.norm(on, axis=-1)[..., None]

    def follow(self, moved):
        """The wires lie in the middle between the tube's narrow sides, wherever those have gone."""
        z, high = self.at[self.narrow, 2], (self.at - self.axis(self.at[:, 2]))[self.narrow, 1]
        t, self.bent = self.part(z), np.zeros((4, 2))
        rest = (self.at + moved.reshape(-1, 3))[self.narrow, 1:] - self.curve(z)[0]
        self.bent = np.linalg.lstsq(np.stack([(t * (1 - t)) ** 2 * t ** k for k in range(4)] + [high * t ** k for k in range(3)], 1), rest, rcond=None)[0][:4]
        self.middle, self.across = self.curve(self.face[self.stops[4][0]][..., 2])

    def along(self, k):
        return self.tilt[:2] if k > 1 else np.eye(3)[:2]

    def carried(self, k):
        return -self.gone[:2] * (k > 1)

    def there(self, k, stop, p):
        """What the metal at the housing's end does, asked as if it stood where it did."""
        deep, way = stop(np.where(self.ahead[k], p @ self.tilt.T + self.gone, p))
        return deep, np.where(self.ahead[k], way @ self.tilt, way)

    def chin(self, p):
        return self.there(2, super().chin, p)

    def other(self, p):
        return self.there(3, super().other, p)

    def filled(self, p):
        return self.there(5, super().filled, p)

    def feet(self, p):
        return self.there(6, super().feet, p)

    def hole(self, p):
        """The hole in the frame at the pod, 0.2 mm wider than the tube all round, and the frame's face beside it."""
        out, x, y = slot(p[..., 0], p[..., 1], *(q + 2 * self.s["gap"] for q in self.s["tube"]))
        deep, a, b = corner(-out, p[..., 2] - self.s["room"] - self.s["frame"], EDGE)
        return deep, np.stack([-a * x, -a * y, b], -1)

    def other_hole(self, p):
        def stop(q):
            deep, way = self.hole((q - np.array([*self.s["slant"], self.s["long"]])) * (1, 1, -1))
            return deep, way * (1, 1, -1)
        return self.there(8, stop, p)

    def meet(self, p):
        way = np.zeros(p.shape)
        way[..., 1:] = self.above[..., None] * self.across
        return ((self.middle - p[..., 1:]) * self.across).sum(-1) * self.above + self.wires, way


# ---------------------------------------------------------------- the key
class Button(Soft):
    """Half a key, cut in the plane of the jet, with its flange between plate and lid: z = 0 is the plate's face, x points towards the nozzle. Glued to the plate, or held by friction alone."""

    def __init__(self, s, glued=True, shore=SHORE["key"]):
        self.s, self.squeeze, line = s, 0.0, np.array(s["line"])
        self.top, thick = line[:, 1].max(), line[:, 1][(line[:, 0] > s["opening"]) & (line[:, 0] < s["opening"] + 1)].max()

        def build(model):
            occ = model.occ
            points = [occ.addPoint(r, 0, z) for r, z in rounded(line, ROOT_OF_KEY)]
            face = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(p, q) for p, q in zip(points, points[1:] + points[:1])])])
            occ.revolve([(2, face)], 0, 0, 0, 0, 0, 1, math.pi)
        below = f"(0.5 - 0.5 * tanh(3 * (z - {thick + 0.5})))"                          # the web in one layer of cells: smaller ones would only crease where it folds
        at, cells, faces = mesh(build, f"0.7 - {below} * (0.28 * (0.5 + 0.5 * tanh(3 * (Sqrt(x*x + y*y) - 2.7))) + 0.2 * (0.5 + 0.5 * tanh(6 * (Sqrt(x*x + y*y) - 4.2))))")
        super().__init__(at, cells, faces, modulus(shore))
        m, up = self.face.mean(1), self.out.mean(1)[:, 2]
        away, cut = np.hypot(m[:, 0], m[:, 1]), np.abs(m[:, 1]) < 1e-6
        self.fixed[3 * np.unique(faces[cut]) + 1] = True
        self.beaded = np.abs(away - s["bead_at"]) < 0.35
        self.stops = [(~cut & (up > 0.05) & (away > s["opening"]), self.lid), (~cut & (up < -0.5) & (away > s["recess"]), self.plate),
                      (~cut & (up < -0.5) & (away > s["hole"]) & (away < s["recess"]), self.floor), (~cut & (np.abs(up) < 0.5) & (m[:, 2] < -s["floor"] - 0.3), self.hole), (~cut & (away < s["opening"]) & (m[:, 2] > thick + 0.3), self.opening),
                      (~cut & (np.abs(up) < 0.5) & (m[:, 2] < thick) & (away > s["bead_at"] + 0.2), self.pocket)]
        self.rims, seat = range(2), np.unique(faces[self.stops[1][0]])
        self.glued = (1,) if glued else ()
        self.springs[3 * seat] = self.springs[3 * seat + 1] = STICKS / 2 / len(seat)
        self.cap = ~cut & (np.abs(up) < 0.5) & (m[:, 2] > s["lip"])

    def press(self, squeeze):
        self.squeeze = squeeze
        return np.zeros(self.count)

    def lid(self, p):
        return level(p[..., 2] - self.s["room"] - self.s["bead"] + self.squeeze - LEAN, -1)

    def plate(self, p):
        return level(LEAN - p[..., 2], 1)

    def floor(self, p):
        return level(-self.s["floor"] - p[..., 2], 1)

    def opening(self, p):
        """The lid's round opening and its lip, whose edge is taken as rounded: a cap that tips comes to lean on it."""
        r = np.maximum(np.hypot(p[..., 0], p[..., 1]), 1e-9)
        deep, a, b = corner(self.s["opening"] - r, p[..., 2] - self.s["lip"], LIP)
        return deep, np.stack([-a * p[..., 0] / r, -a * p[..., 1] / r, b], -1)

    def hole(self, p):
        """The plate's hole round the plunger."""
        r = np.maximum(np.hypot(p[..., 0], p[..., 1]), 1e-9)
        return r - self.s["hole"], np.stack([-p[..., 0] / r, -p[..., 1] / r, 0 * r], -1)

    def pocket(self, p):
        """The round wall in the lid beside the flange."""
        r = np.maximum(np.hypot(p[..., 0], p[..., 1]), 1e-9)
        return r - self.s["pocket"], np.stack([-p[..., 0] / r, -p[..., 1] / r, 0 * r], -1)

    def loads(self):
        """The jet's stripe across the cap's side, at its top, where it tips it most."""
        wide = 2 * np.array(self.s["line"])[np.array(self.s["line"])[:, 1] > self.s["lip"]][:, 0].max()
        jet = self.pressed(self.cap[:, None] & (self.face[..., 2] > self.top - THIN), 1.0, (-1, 0, 0))
        return {"a jet from the side": jet * JET * wide / 2 / -jet[::3].sum()}

    def plane(self, how):
        return self.at[:, 1] - 1e-3, (0, 2)

    def tells(self, moved):
        which, presses = self.stops[0][0], self.presses(moved)
        on, long, parts = self.beaded[which], math.pi * self.s["bead_at"] / 15, lambda at: np.minimum((np.arctan2(at[:, 1], at[:, 0]) / math.pi * 15).astype(int), 14)
        part, most, force, glue = parts(self.face[which].mean(1)[on]), np.zeros(15), np.zeros(15), np.zeros((15, 2))
        np.maximum.at(most, part, presses[0][on].max(1))
        np.add.at(force, part, (presses[0] * self.area[which])[on].sum(1) / long)
        slid = [(k, *self.slid(self.places(moved), k)) for k in self.rubbing]
        slips = max((far[presses[k] > DEEP].max(initial=0) for k, far, _, _ in slid), default=0)
        aside = abs(sum(2 * (pull * self.area[self.stops[k][0]] * way[..., 0]).sum() for k, _, way, pull in slid))
        for k, _, way, pull in slid:
            if k in self.glued:                                                         # N on each mm of the rim, along its seat
                np.add.at(glue, parts(self.face[self.stops[k][0]].mean(1)), ((pull * self.area[self.stops[k][0]])[..., None] * way).sum(1) / long)
        cap = np.unique(self.faces[self.cap])
        return {"bead_N_mm2": [most.min(), np.median(most)], "bead_N_mm": [force.min(), np.median(force)], "held_N": aside, "slips_mm": slips, "glue_N_mm": np.hypot(*glue.T).max(),
                "cap_aside_mm": -moved.reshape(-1, 3)[cap, 0].mean(), "on_the_lid_N": 2 * (presses[4] * self.area[self.stops[4][0]]).sum(), "longer": float(np.percentile(self.longer(moved), 99.9))}


class Rim(Rubber):
    """A key with its whole rim, cut along its axis: does deep water, which pushes its web down into the plate's recess, pull the rim out of its seat? Friction holds it, and the water on the bead."""
    hard, gentle, grip = 300.0, 0.01, 30.0                                              # as HARD and GENTLE, for smaller cells, and N/mm3 by which friction grips before it slips

    def __init__(self, s, squeeze, rubs, glued=False):
        super().__init__(rounded(np.array(s["line"]), ROOT_OF_KEY), modulus(SHORE["key"]), lambda r, z: 0.06 if r > 4.1 and z < 1 else 0.1 if r > 2.9 and z < 1 else 0.3, lambda r, z: r < -1)
        self.s, self.squeeze, self.rubs, self.glued, self.home, self.most = s, 0.0, rubs, glued, None, {}
        (r, z), up = np.moveaxis(self.face, 2, 0), self.out[..., 1]
        self.under, self.above, self.tip = (z < 0.3) & (r > 1.8) & (up < 0.5), (z > 0.42) & (r > s["opening"]), (z < s["line"][0][1] + 0.01) & (r < 1)
        self.wet = (z > 0.3) & (up > -0.2) & (r < s["bead_at"])
        self.seat = (np.abs(z) < 0.02) & (r > s["recess"]) & (up < -0.5)                # where the flange lies on the plate, and is glued to it
        places = np.array([-1, 0, 1]) * math.sqrt(0.6)
        self.along, self.weight = np.stack([places - 0.5, places + 0.5, -2 * places], 1), np.array([5, 8, 5]) / 9
        way = np.einsum("qn,eni->eqi", self.along, self.at[self.outer])
        self.turns = np.sign(way[..., 1] * self.out[..., 0] - way[..., 0] * self.out[..., 1])
        moved = np.zeros(self.count)
        for self.squeeze in (*np.arange(0.03, squeeze - 0.01, 0.03), squeeze):
            moved = self.found(moved, 0 * moved)
        self.pressed_on, self.home = moved, self.lies(moved)                            # from here on it sticks where it lies, as far as friction goes
        self.most = self.grips(moved)

    def found(self, moved, load):
        moved = self.settle(moved, load, ())
        if moved is None:
            raise ArithmeticError("a key's rim finds no balance")
        return moved

    def lies(self, moved):
        return self.face + np.einsum("qn,eni->eqi", self.side, moved.reshape(-1, 2)[self.outer])

    def stops(self, p):
        """Plate, its floor, the lid and the switch's stem when it is all the way down: how deep each place is in them, and the way out."""
        s, (r, z) = self.s, np.moveaxis(p, 2, 0)
        deep, a, b = corner(s["recess"] - r, z, 0.1)
        none, one = 0 * r, 0 * r + 1
        yield "plate", np.where(self.under, deep, -1), -a, b
        yield "floor", np.where(self.under & (self.face[..., 0] > s["hole"]) & (self.face[..., 0] < s["recess"]), -s["floor"] - z, -1), none, one
        yield "lid", np.where(self.above, z - s["room"] - s["bead"] + self.squeeze, -1), none, -one
        yield "stem", np.where(self.tip, s["line"][0][1] - DOWN - z, -1), none, one

    def grips(self, moved):
        """N/mm2 that friction holds at every place of plate and lid at the most."""
        return {name: np.where(self.seat, GLUED, 0) if name == "plate" and self.glued else self.rubs * against(deep, self.hard, self.gentle)
                for name, deep, _, _ in self.stops(self.lies(moved)) if name in ("plate", "lid")}

    def work(self, moved, load, _):
        kept, at = super().work(moved, load, ()), self.lies(moved)
        for _, deep, _, _ in self.stops(at):
            deep = np.maximum(deep, 0)
            kept += (self.hard * self.area * np.where(deep < self.gentle, deep ** 3 / 6 / self.gentle, deep ** 2 / 2 - self.gentle * deep / 2 + self.gentle ** 2 / 6)).sum()
        for most in self.most.values():
            slid = np.abs(at - self.home)[..., 0]
            kept += (self.area * np.where(slid < most / self.grip, self.grip * slid ** 2 / 2, most * slid - most ** 2 / 2 / self.grip)).sum()
        return kept

    def slope(self, moved, load, _):
        left, table = super().slope(moved, load, ())
        at, more, dof, parts = self.lies(moved), np.zeros(self.count), np.stack([2 * self.outer, 2 * self.outer + 1], 2).reshape(-1, 6), 0

        def add(force, much, r, z):
            nonlocal parts
            b = np.stack([r[..., None] * self.side, z[..., None] * self.side], -1).reshape(*r.shape, 6)
            np.add.at(more, dof.ravel(), np.einsum("eq,eqa->ea", force * self.area, b).ravel())
            parts = parts + np.einsum("eq,eqa,eqb->eab", much * self.area, b, b)
        for _, deep, r, z in self.stops(at):
            add(-against(deep, self.hard, self.gentle), self.hard * np.clip(deep / self.gentle, 0, 1), r, z)
        for most in self.most.values():
            slid = (at - self.home)[..., 0]
            sticks = np.abs(slid) < most / self.grip
            add(np.where(sticks, self.grip * slid, most * np.sign(slid)), np.where(sticks, self.grip, 1e-3 * (most > 0)), 0 * slid + 1, 0 * slid)
        extra = sparse.csc_matrix((parts.ravel(), (np.repeat(dof, 6, 1).ravel(), np.tile(dof, (1, 6)).ravel())), (self.count, self.count))
        return left + more[self.free], table + extra[self.free][:, self.free]

    def water(self, moved, much):
        """Water on the outside as it lies now, as far in as the place where the bead begins to press harder than the water."""
        at, lid = self.lies(moved), next(against(deep, self.hard, self.gentle) for name, deep, _, _ in self.stops(self.lies(moved)) if name == "lid")
        wet = self.wet & (self.face[..., 0] < self.face[..., 0][lid > much].min(initial=9))
        way = np.einsum("qn,eni->eqi", self.along, (self.at + moved.reshape(-1, 2))[self.outer])
        push = np.where(wet, much, 0) * self.weight * 2 * math.pi * at[..., 0] * self.turns
        load = np.zeros(self.count)
        np.add.at(load, 2 * self.outer, -np.einsum("eq,qn->en", push * way[..., 1], self.side))
        np.add.at(load, 2 * self.outer + 1, np.einsum("eq,qn->en", push * way[..., 0], self.side))
        return load

    def dive(self, moved):
        for deep in np.linspace(0.1, 1, 10) * DEEP:
            for _ in range(15):                                                         # water and friction go by how it lies, so a few times over
                try:
                    before, moved = moved, self.found(moved, self.water(moved, deep))
                except ArithmeticError:
                    raise ArithmeticError(f"comes out of its seat {deep / DEEP * 20:.0f} m deep") from None
                self.most = self.grips(moved)
                if np.abs(moved - before).max() < 2e-3:
                    break
        return moved

    def tells(self, moved):
        push = {name: against(deep, self.hard, self.gentle) for name, deep, _, _ in self.stops(self.lies(moved))}
        rim = np.argmax(self.at[:, 0])
        return {"bead_N_mm2": push["lid"].max(), "bead_N_mm": (push["lid"] * self.area).sum() / 2 / math.pi / self.s["bead_at"], "stem_N": (push["stem"] * self.area).sum(),
                "moves_mm": float(np.hypot(*(moved - self.pressed_on).reshape(-1, 2)[rim]))}


# ---------------------------------------------------------------- the cases
def say(*words):
    print(*(json.dumps(q, default=float) if isinstance(q, dict) else q for q in json.loads(json.dumps(words, default=float), parse_float=lambda v: round(float(v), 3))), flush=True)


def case(job):
    """One boot or key squeezed by so much: alone, then with each load on top of that. shots: of which of these states a cut is wanted, and which."""
    kind, shapes, squeeze, eyes, loads, shots = job
    body = Boot(shapes, kind != "boot, not glued", kind != "boot, its ends empty") if kind.startswith("boot") else Button(shapes["key"], kind == "key")
    states = {"alone": body.go([(q, body.press) for q in (0.03, 0.06, 0.1, 0.15, 0.2, 0.26, 0.32) if q < squeeze - 0.01] + [(squeeze, body.press)], np.zeros(body.count))}
    body.sticks(states["alone"])
    states["alone"] = body.go([(squeeze, body.press)], states["alone"])
    aside = (EYES[0] - (eyes or EYES[0])) / 2
    if aside:
        states["alone"] = body.go([(q * aside, body.slide) for q in (0.1, 0.25, 0.5, 0.75, 1)], states["alone"])
    found = {}
    for name, load in {"alone": None, **body.loads()}.items():
        if name != "alone":
            if name not in loads:
                continue
            try:
                states[name] = body.go([(q, lambda far, load=load: body.under(far, load)) for q in (0.15, 0.4, 0.7, 1)], states["alone"])
            except ArithmeticError as why:                                              # it comes out of its seat, or the sum does
                found[name] = str(why)
                say(kind, squeeze, eyes, name, found[name])
                continue
            finally:
                body.depth = 0.0
        found[name] = {**body.tells(states[name]), "moves_mm": float(np.linalg.norm((states[name] - states["alone"]).reshape(-1, 3), axis=1).max())}
        say(kind, squeeze, eyes, name, found[name])
    return found, {name: cut(body, states[name], *body.plane(how)) for name, how in shots.items()}


def fold_case(job):
    """One boot squeezed by so much, and its pod folded down about it, step by step: how it lies shortly before the end (90 degrees) and where pods, covers and thermal core come off (105)."""
    shapes, squeeze = job
    body, found, none = Folded(shapes), {}, lambda _: np.zeros(body.count)
    now = body.go([(q, body.press) for q in (0.03, 0.06, 0.1, 0.15, 0.2, 0.26, 0.32) if q < squeeze - 0.01] + [(squeeze, body.press)], np.zeros(body.count))
    body.sticks(now)
    for place in steps_between(FOLD, (5, 1, 1)):
        now = now + body.fold(place, now)
        for _ in range(2):
            body.follow(now)
            now = body.settle(now, none(0))
            body.bears(now)
        if place in (FOLD[0], *FOLD[-2:]):
            now = body.go([(1, none)], now)
            found[f"{place[0]:.0f} degrees"] = {k: v for k, v in body.tells(now).items() if k != "room_mm"}
            say("boot, folded down", squeeze, place, found[f"{place[0]:.0f} degrees"])
    return found


def rim_case(job):
    """The rim of a key squeezed by so much, with so much friction, glued to its plate or not: dry, and under 20 m of water."""
    shape, squeeze, rubs, glued = job
    key = Rim(shape, squeeze, rubs, glued)
    found = {"alone": key.tells(key.pressed_on)}
    try:
        found["20 m of water"] = key.tells(key.dive(key.pressed_on))
    except ArithmeticError as why:
        found["20 m of water"] = str(why)
    say("a key's rim", squeeze, rubs, "glued" if glued else "", found)
    return found


# ---------------------------------------------------------------- against answers that are known
def test():
    """A block that is pulled, whose answer is exact, a cord squeezed between two plates, by the formula that is used for O-rings, the slope beside small steps,
    and by how much the rims of boot and key are really squeezed."""
    off = []

    def compare(what, found, known, unit, allowed):
        off.append(abs(found / known - 1) / allowed)
        print(f"{what}: {found:.4g} {unit}, known {known:.4g}, {100 * (found / known - 1):+.1f} %")
    block = Soft(*mesh(lambda model: model.occ.addBox(0, 0, 0, 1, 1, 1), "0.35"), 2.0)
    low, high, free = block.at[:, 2] < 1e-6, block.at[:, 2] > 1 - 1e-6, block.fixed.reshape(-1, 3)
    free[low | high, 2] = free[block.at[:, 0] < 1e-6, 0] = free[block.at[:, 1] < 1e-6, 1] = True
    none, block.fine = np.zeros(block.count), 1e-6
    for long in (1.25, 1.5, 2.0):
        moved = block.settle((block.at * (long ** -0.5 - 1, long ** -0.5 - 1, long - 1)).ravel(), none)
        compare(f"a block of 1 mm pulled to {long} mm", block.slope(moved, none)[0].reshape(-1, 3)[high, 2].sum(), block.shear * (long - long ** -2), "N", 0.03)
    rng = np.random.default_rng(1)
    there, way = moved + 1e-3 * rng.normal(size=block.count), rng.normal(size=block.count)
    block.stops, block.wet, block.depth = [(np.ones(len(block.faces), bool), lambda p: level(0.05 - p[..., 2], 1))], block.face.mean(1)[:, 2] > 0.3, 0.5
    table = sparse.csr_matrix((block.slope(there, none)[1], block.index, block.start), (block.count, block.count))
    ahead, back = (block.slope(there + h * way, none)[0] for h in (1e-6, -1e-6))
    compare("how the forces change over a small step", float(np.linalg.norm(table @ way)), float(np.linalg.norm(ahead - back) / 2e-6), "N/mm", 1e-4)
    compare("the work over the same step", float(block.slope(there, none)[0] @ way), float((block.work(there + 1e-6 * way, none) - block.work(there - 1e-6 * way, none)) / 2e-6), "N", 1e-4)

    def cord(model):
        model.occ.intersect([(3, model.occ.addCylinder(0, 0, 0, 0, 0.5, 0, 0.5))], [(3, model.occ.addBox(-1, 0, 0, 2, 0.5, 1))])
    half = Soft(*mesh(cord, "0.11"), 2.0)                                               # the upper half of a cord of 1 mm, half a millimetre long, between two walls that it can't get past
    middle, walls, pin = half.at[:, 2] < 1e-6, (half.at[:, 1] < 1e-6) | (half.at[:, 1] > 0.5 - 1e-6), half.fixed.reshape(-1, 3)
    pin[middle, 2] = pin[walls, 1] = pin[np.abs(half.at[:, 0]) < 1e-6, 0] = True
    down, half.fine = [0.0], 1e-6
    half.stops = [(half.face.mean(1)[:, 2] > 0.05, lambda p: level(p[..., 2] - 0.5 + down[0], -1))]

    def press(by):
        down[0] = by / 2
        return np.zeros(half.count)
    moved = np.zeros(half.count)
    for part in (0.1, 0.2, 0.3):
        moved = half.go([(part - 0.07, press), (part - 0.03, press), (part, press)], moved)
        got = (half.presses(moved)[0] * half.area[half.stops[0][0]]).sum() / 0.5
        gives = 2 * np.max(half.presses(moved)[0]) / HARD                               # mm by which the plates themselves give way where they press hardest
        compare(f"a cord of 1 mm squeezed by {part}", got, 2.0 * (1.25 * (part - gives / 2) ** 1.5 + 50 * (part - gives / 2) ** 6), "N/mm", 0.15)
    shapes = drawn(ROOT / "docs/viewer/goggle.glb")
    for name, body, ends in (("boot", Boot(shapes), (0, 2)), ("key", Button(shapes["key"]), (0,))):
        body.press(0.2)
        for end in ends:                                                                # do the two faces really take away what they should?
            compare(f"the rim of a {name} squeezed by 0.2", sum(stop(body.face[which])[0].max() for which, stop in body.stops[end:end + 2]), 0.2, "mm", 0.08)
    return max(off)


# ---------------------------------------------------------------- what comes out
def cut(body, moved, off, show):
    """Triangles of a cut through the rubber, as it lies, and how long it is pulled there. off: how far each node stands from the cut as made; show: which two of its places the picture has."""
    eight = [(0, 4, 6, 7), (1, 4, 5, 9), (2, 5, 6, 8), (3, 7, 8, 9), (4, 5, 6, 7), (4, 5, 7, 9), (5, 6, 7, 8), (5, 7, 8, 9)]      # a cell with ten nodes in eight with four
    small, now = body.cells[:, eight].reshape(-1, 4), (body.at + moved.reshape(-1, 3))[:, show]
    there, longer = off[small], np.repeat(body.longer(moved), 8)
    shapes, values = [], []
    for k in np.flatnonzero((there.min(1) < 0) & (there.max(1) >= 0)):
        d, p = there[k], now[small[k]]
        ends = [p[i] + (p[j] - p[i]) * d[i] / (d[i] - d[j]) for i in range(4) for j in range(4) if d[i] < 0 <= d[j]]
        if len(ends) == 4:
            ends = [ends[0], ends[1], ends[3], ends[2]]
        shapes.append(ends)
        values.append(longer[k])
    return shapes, values


def draw(cuts, s):
    """Four cuts: a boot with its eyepiece slid as far aside as it goes, from above, the same under 20 m of water and under a jet, from the side, and a key that a jet hits."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    INK, SOFT, METAL, EDGE, WATER, FILLED = "#191919", "#666666", "#dddddd", "#9a9a9a", "#f47230", "#f3ead9"
    shade, much = LinearSegmentedColormap.from_list("longer", ["#dbe8fb", "#257de0", "#0b2f5c"]), Normalize(1, 1.8)
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 10.5, "text.color": INK})
    fig = plt.figure(figsize=(13.4, 3.9), dpi=160)
    long, room, frame, key = s["long"], s["room"], s["frame"], s["key"]
    flange = s["tube"][0] / 2 + s["bead_out"] + s["bead_wide"] / 2 + 0.4, s["tube"][1] / 2 + s["bead_out"] + s["bead_wide"] / 2 + 0.7

    def metal(panel, *boxes):
        for x0, x1, y0, y1 in boxes:
            panel.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=METAL, edgecolor=EDGE, linewidth=0.8, zorder=1))

    def push(panel, x, y, across, up):
        panel.annotate("", (x, y), (x - across, y - up), arrowprops={"arrowstyle": "-|>", "color": WATER, "lw": 1.7, "mutation_scale": 11}, zorder=5)
    for k, (title, name) in enumerate((("From above: 72 mm between the eyes", ("boot", "alone")), ("From the side: 20 m under water", ("boot", "20 m of water")),
                                       ("From the side: a jet from below", ("boot", "a jet from below, along")), ("A key: a jet from the side", ("key", "a jet from the side")))):
        panel = fig.add_axes((0.005 + 0.235 * k, 0.01, 0.225, 0.89))
        fig.text(0.012 + 0.235 * k, 0.95, title, fontsize=10.5, color=INK, va="center")
        panel.set_aspect("equal")
        panel.axis("off")
        shapes, longer = cuts[name]
        panel.add_collection(PolyCollection(shapes, array=np.array(longer), cmap=shade, norm=much, edgecolors="face", linewidths=0.3, zorder=3))
        if name[0] == "boot":
            side = int(k > 0)
            half, way = s["tube"][side] / 2 + s["gap"], s["way"][side] / 2
            aside = s["slant"][side] - (1 - side) * (EYES[-1] - EYES[0]) / 2
            for start, sign, here in ((0, 1, 0), (long, -1, aside)):                    # wall, then the room for the flange, then its frame
                def part(a, b, c, d):
                    metal(panel, (*sorted((start + sign * a, start + sign * b)), c, d))
                x0, x1 = sorted((start - sign * 1.2, start + sign * room))               # the silicone round the wires
                panel.add_patch(plt.Rectangle((x0, here - way), x1 - x0, 2 * way, facecolor=FILLED, edgecolor="none", zorder=0))
                if k == 0:
                    panel.text((x0 + x1) / 2, here, "silicone", rotation=90, ha="center", va="center", color=SOFT, fontsize=8, zorder=4)
                for up in (-1, 1):
                    part(-1.7, 0, *sorted((here + up * way, here + up * (flange[side] + 2.2))))
                    part(0, room, *sorted((here + up * flange[side], here + up * (flange[side] + 2.2))))
                    part(room, room + frame, *sorted((here + up * half, here + up * (flange[side] + 2.2))))
            for z in np.linspace(room + frame + 1.2, long - room - frame - 1.2, 4)[:None if k else 0]:
                push(panel, z, -s["tube"][1] / 2 + s["slant"][1] * (z / long) - 0.15, 0, 2.6)
                if k == 1:
                    push(panel, z, s["tube"][1] / 2 + s["slant"][1] * (z / long) + 0.15, 0, -2.6)
            for z, word in ((-0.85, "pod"), (long + 0.85, "housing")):
                panel.text(z, (aside if z > long else 0) - way - (flange[side] + 2.2 - way) / 2, word, rotation=90, ha="center", va="center", color=SOFT, fontsize=8.5, zorder=4)
            panel.set_xlim(-2.4, long + 2.4)
            panel.set_ylim(*((-12.6, 8.6) if k == 0 else (-10.6, 8.2)))
        else:
            for up in (-1, 1):
                for a, z0, z1 in ((key["opening"], key["room"], key["lip"]), (key["recess"], -key["floor"], 0), (key["hole"], -key["floor"] - 1.2, -key["floor"])):
                    metal(panel, (*sorted((up * a, up * 7.2)), z0, z1))
            top = max(z for _, z in key["line"])
            push(panel, 3.6, top - 0.2, -3.0, 0)
            panel.text(5.7, (key["room"] + key["lip"]) / 2, "lid", ha="center", va="center", color=SOFT, fontsize=8.5, zorder=4)
            panel.text(5.7, -key["floor"] / 2, "plate", ha="center", va="center", color=SOFT, fontsize=8.5, zorder=4)
            panel.set_xlim(-7.6, 7.6)
            panel.set_ylim(-4.6, 7.4)
    scale = fig.colorbar(plt.cm.ScalarMappable(much, shade), cax=fig.add_axes((0.955, 0.13, 0.008, 0.52)), ticks=(1, 1.2, 1.4, 1.6, 1.8))
    scale.outline.set_visible(False)
    scale.ax.set_title("times as\nlong as\nmade", fontsize=8.5, color=SOFT, pad=8)
    scale.ax.tick_params(labelsize=8.5, labelcolor=SOFT, length=0)
    fig.savefig(ROOT / "docs/assets/img/boots.png", facecolor="white")


def main(*args):
    if args[:1] == ("--test",):
        sys.exit(int(test() > 1))
    shapes = drawn(ROOT / "docs/viewer/goggle.glb")
    (tight, usual, wide), keys = squeezed("Cable boot"), squeezed("Key")
    water, along = "20 m of water", "a jet from below, along"
    jets = ("a jet from below, across", "a jet from below, across, at the pod's frame", along, "a jet from the side, along")
    jobs = [("boot", shapes, usual, 72, (water, *jets), {"alone": "above", water: "side", along: "side"}), ("boot", shapes, wide, 72, (water, *jets[1:3]), {}),
            ("boot", shapes, usual, 64, (water, along), {}), ("boot", shapes, tight, 72, (), {}), ("boot, not glued", shapes, wide, 72, (water,), {}),
            ("boot, its ends empty", shapes, wide, 72, (water, jets[1]), {})]
    jobs += [("key", shapes, q, None, ("a jet from the side",), {"a jet from the side": "side"} if q == keys[1] else {}) for q in keys] + [("key, not glued", shapes, keys[1], None, ("a jet from the side",), {})]
    rims = [(shapes["key"], q, rubs, glued) for q in keys[1:] for rubs, glued in ((RUBS[1], True), *((rubs, False) for rubs in RUBS))]
    with concurrent.futures.ProcessPoolExecutor(2, multiprocessing.get_context("spawn")) as pool:
        answers, folded, slid = pool.map(case, jobs), pool.map(fold_case, [(shapes, q) for q in (usual, wide)]), pool.map(rim_case, rims)
        answers, folded, slid = list(answers), list(folded), list(slid)
    draw({(job[0], name): shot for job, (_, shots) in zip(jobs, answers) for name, shot in shots.items()}, shapes)
    found = [{"part": job[0], "squeezed_mm": job[2], **({"eyes_mm": job[3]} if job[3] else {}), "cases": cases} for job, (cases, _) in zip(jobs, answers)]
    found += [{"part": "boot, folded down", "squeezed_mm": q, "eyes_mm": EYES[0], "cases": cases} for q, cases in zip((usual, wide), folded)]
    found += [{"part": "key's rim", "squeezed_mm": q, "friction": rubs, "glued": glued, "cases": cases} for (_, q, rubs, glued), cases in zip(rims, slid)]
    found = json.loads(json.dumps(found), parse_float=lambda v: round(float(v), 3))
    (HERE / "boots.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])

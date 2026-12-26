#!/usr/bin/env python3
"""At which frequencies does the goggle ring, and how hard are its thermal core and its metal then shaken in a truck or on a test shaker?

    python3 mechanical/strength/vibration.py       # vibration.json beside this file, and docs/assets/img/vibration.png; five minutes

The sensor housing with all that is in it counts as one stiff body, each pod as another. Two springs hold them: the mount bridge on the helmet
mount and the pod carrier on the housing. Their stiffness comes from the finite elements of strength.py, and so does the little that the housing
gives under the bridge. Three bodies have 18 ways to ring. Then the mount is shaken, one axis after the other, and every ring adds its share.
Each circuit board is a plate that its screws hold flat, with the outline and the screws of mechanical/ecad and the layers of hw/tools/stackups.py.

Not in it: the helmet mount and the helmet, which are far softer than the goggle, and any test. The damping is a guess, see Q.
Needs what strength.py needs.
"""
import json
import math
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import strength
from strength import HERE, ROOT, calls, layout, seal

sys.path.insert(0, str(ROOT / "hw/tools"))
import stackups  # noqa: E402

Q = 25, 10                  # guess: at its resonance a bolted metal part swings 25 to 10 times as far as it is shaken. The results are for the first
SPECTRA = {                 # (Hz, g2/Hz), straight lines between them on a log-log chart: MIL-STD-810H, method 514.8
    "truck": [(10, 0.015), (40, 0.015), (500, 0.00015)],                    # category 4, US highway truck, up and down: 1.04 g rms
    "shaker": [(20, 0.04), (1000, 0.04), (2000, 0.01)],                     # category 24, general minimum integrity: 7.7 g rms, one hour per axis
}
SWEEP = 5, 55, 0.381        # Hz, Hz, mm to each side: MIL-PRF-49064, the AN/TVS-5 night sight
AXES = "sideways", "ahead and back", "up and down"
HALF = 32                   # mm from the middle to a pod or camera, eyes 64 mm apart
CORE = 0, -75, 0            # middle of the thermal core, as in the STEP files: x left, y back, z up
BOARD = dict(E=22000.0, nu=0.15, plate=2.5e-9, parts=2.5e-9, held=2.0)      # guess: MPa; t/mm3 of board and copper; t/mm2 of components; mm round a screw that are held flat
FREQ = np.geomspace(5, 2000, 12000)


# ---------------------------------------------------------------- the springs
def spread(part, faces):
    """Loads of 1 N along and 1 N mm about each axis, as a stiff neighbour hands them to these faces; and the faces' centre."""
    at, a = part.middle[faces], part.area[faces]
    c = (at * a[:, None]).sum(0) / a.sum()
    r = at - c
    inertia = np.einsum("k,kij->ij", a, np.einsum("ki,ki->k", r, r)[:, None, None] * np.eye(3) - r[:, :, None] * r[:, None, :])
    out = []
    for k in range(6):
        t = np.zeros((len(part.area), 3))
        t[faces] = np.eye(3)[k] / a.sum() if k < 3 else np.cross(np.linalg.solve(inertia, np.eye(3)[k - 3]), r)
        out.append(part.load(t))
    return np.array(out).T, c


def give(part, loads, hold=None, rest=None):
    """Displacements under several loads at once. hold: faces bolted down; rest: faces pressed on a neighbour by the screws. Neither: the part floats."""
    import scipy.sparse as sp
    from pypardiso import spsolve
    n, stiff = part.K.shape[0], np.full(len(part.area), 2e4)
    K = part.K + sp.identity(n, format="csr") * 1e-3
    if rest is not None:
        K = K + part.springs(rest, stiff)
    if hold is not None:
        return spsolve((K + part.springs(hold, stiff, normal=False)).tocsr(), np.asfortranarray(loads))
    comp, r = np.empty(n, int), part.at.T
    for c in range(3):
        for d in (part.basis.nodal_dofs, part.basis.edge_dofs):
            comp[d[c]] = c
    place = lambda c: (comp == c).astype(float)
    still, _ = np.linalg.qr(np.array([place(c) for c in range(3)] + [place(b) * r[:, c] - place(c) * r[:, b] for b, c in ((0, 1), (1, 2), (0, 2))]).T)
    u = spsolve(K.tocsr(), np.asfortranarray(loads - still @ (still.T @ loads)))
    return u - still @ (still.T @ u)


def bridge():
    part = strength.Part("FN-126", "7075-T6", 1.4)
    beside = strength.Beside(part, strength.cells_of(("Sensor housing", "Screw M2.5 x 6", "Mount bridge", "Dovetail", "Shoe screw")))
    F, c = spread(part, np.flatnonzero(beside.near("Sensor housing", "Screw M2.5*")))
    U = give(part, F, hold=np.flatnonzero(beside.near("Dovetail*", "Shoe screw*")))
    return {"give": F.T @ U, "at": c, "stress": tensors(part, U)}


def under_bridge():
    part = strength.Part("FN-111", "6061-T6", 1.8)
    F, _ = spread(part, np.flatnonzero(strength.Beside(part, strength.cells_of(("Sensor housing", "Mount bridge"))).near("Mount bridge")))
    return {"give": F.T @ give(part, F)}


def carrier():
    """Three directions at each of the eight holes for the eye-spacing pins, which are short and stiff themselves."""
    part, v = strength.Part("FN-125", "7075-T6", 1.3), layout.evaluate()
    beside = strength.Beside(part, strength.cells_of(("Sensor housing", "Screw M2.5 x 8", "Screw M3 x 8", "Pod carrier")))
    loads, at = [], []
    for side in (1, -1):
        for f, z in ((v["pin1_f"], v["pin1_z"]), (v["pin2_f"], v["pin2_z"])):
            for low, high in ((12.5, 17.5), (46.5, 50.5)):
                x = side * part.middle[:, 0]
                bore = (np.hypot(part.middle[:, 1] + f, part.middle[:, 2] - z) < 1.56) & (x > low) & (x < high) & (abs(part.normal[:, 0]) < 0.2)
                at.append([side * (low + high) / 2, -f, z])
                for k in range(3):
                    t = np.zeros((len(part.area), 3))
                    t[bore, k] = 1 / part.area[bore].sum()
                    loads.append(part.load(t))
    F = np.array(loads).T
    U = give(part, F, hold=np.flatnonzero(beside.near("Screw M*")), rest=np.flatnonzero(beside.near("Sensor housing")))
    return {"give": F.T @ U, "at": np.array(at), "stress": tensors(part, U)}


def tensors(part, U):
    """Stress in the elements for each load, MPa as (load, element, xx yy zz xy yz zx), with the elements' volumes."""
    out = []
    for u in U.T:
        w = part.basis.interpolate(u)
        e = (w.grad + np.swapaxes(w.grad, 0, 1)) / 2
        s = part.E / (1 + part.nu) * (e + part.nu / (1 - 2 * part.nu) * np.einsum("iikl->kl", e) * np.eye(3)[:, :, None, None])
        s = (s * part.basis.dx).sum(-1) / part.basis.dx.sum(-1)
        out.append(np.stack([s[0, 0], s[1, 1], s[2, 2], s[0, 1], s[1, 2], s[2, 0]], -1))
    return np.array(out), part.basis.dx.sum(1)


# ---------------------------------------------------------------- the bodies
def bodies():
    """(mass in t, centre in mm, inertia in t mm2) of the sensor head with both cameras, and of the two pods."""
    call, out = calls.session(), []
    els, known = seal.model.elements(call), {}
    for units in ((("head", 0), ("camera", HALF), ("camera", -HALF)), (("pod", HALF),), (("pod", -HALF),)):
        rows = []
        for key, x in units:
            if key not in known:
                known[key] = call("GET", f"/partstudios{seal.model.BASE}/e/{els[seal.model.STUDIOS[key][0]]}/massproperties?massAsGroup=true")["bodies"]["-all-"]
            m = known[key]
            rows.append((m["mass"][0] * 1e-3, np.array(m["centroid"][:3]) * 1e3 + [x, 0, 0], np.array(m["inertia"][:9]).reshape(3, 3) * 1e3))
        mass = sum(m for m, _, _ in rows)
        c = sum(m * at for m, at, _ in rows) / mass
        out.append((mass, c, sum(i + m * ((at - c) @ (at - c) * np.eye(3) - np.outer(at - c, at - c)) for m, at, i in rows)))
    return out


def moves(at, body):
    """What a point of a body does for each of the body's six ways to move: three shifts, three turns about its centre."""
    x, y, z = np.array(at) - body[1]
    return np.hstack([np.eye(3), [[0, z, -y], [-z, 0, x], [y, -x, 0]]])


def ring(springs, body):
    """Frequencies in Hz, the shape of each, how strongly each axis drives it; and what the springs carry, per shape."""
    from scipy.linalg import block_diag, eigh
    foot = np.zeros((6, 18))
    foot[:3, :6], foot[3:, 3:6] = moves(springs["bridge"]["at"], body[0]), np.eye(3)
    pins = np.zeros((24, 18))
    for i, at in enumerate(springs["carrier"]["at"]):
        k = 1 if at[0] > 0 else 2
        pins[3 * i:3 * i + 3, :6], pins[3 * i:3 * i + 3, 6 * k:6 * k + 6] = -moves(at, body[0]), moves(at, body[k])
    at_foot, at_pins = np.linalg.solve(springs["bridge"]["give"] + springs["under_bridge"]["give"], foot), np.linalg.solve(springs["carrier"]["give"], pins)
    K = foot.T @ at_foot + pins.T @ at_pins
    M = block_diag(*[block_diag(np.eye(3) * m, i) for m, _, i in body])
    w2, shape = eigh((K + K.T) / 2, M)
    along = np.vstack([np.vstack([np.eye(3), np.zeros((3, 3))])] * 3)
    return np.sqrt(w2) / 2 / np.pi, shape, shape.T @ M @ along, at_foot @ shape, at_pins @ shape


def rms(density):
    return float(np.sqrt(np.trapezoid(density, FREQ)))


def level(points):
    x, y = np.log(np.array(points, float).T)
    return np.where((FREQ >= points[0][0]) & (FREQ <= points[-1][0]), np.exp(np.interp(np.log(FREQ), x, y)), 0)


def stress(spring, carried, swing):
    """The highest stress when each shape swings that far, rms: MPa. The shapes ring by themselves, so their squares add up. A thousandth of the metal is left out."""
    s, volume = spring["stress"]
    total = 0
    for i, amount in enumerate(swing):
        x = np.einsum("j,jek->ek", carried[:, i] * amount, s)
        a, b, c, d, e, f = x.T
        total = total + ((a - b) ** 2 + (b - c) ** 2 + (c - a) ** 2) / 2 + 3 * (d ** 2 + e ** 2 + f ** 2)
    order = np.argsort(total)
    return float(np.sqrt(total[order][np.searchsorted(np.cumsum(volume[order]) / volume.sum(), 0.999)]))


# ---------------------------------------------------------------- the circuit boards
def outline(path):
    """Lines and arcs of a DXF file, each (from, to, centre or None), mm."""
    lines, found = [t.strip() for t in open(path, encoding="utf-8")], []
    for code, value in zip(lines[::2], lines[1::2]):
        if code == "0":
            found.append((value, {}))
        elif found:
            found[-1][1].setdefault(int(code), value)
    out = []
    for kind, d in found:
        if kind == "LINE":
            out.append(((float(d[10]), float(d[20])), (float(d[11]), float(d[21])), None))
        elif kind == "ARC":
            c, r = (float(d[10]), float(d[20])), float(d[40])
            out.append((*[(c[0] + r * math.cos(math.radians(float(d[k]))), c[1] + r * math.sin(math.radians(float(d[k])))) for k in (50, 51)], c))
    return out


def plate(edges, size):
    """Triangles over an outline."""
    import gmsh
    import skfem
    gmsh.initialize(["-nopopup"], interruptible=False)
    gmsh.option.setNumber("General.Verbosity", 1)
    geo, points, left, loops = gmsh.model.geo, [], [], []

    def point(p):
        for tag, q in points:
            if math.dist(p, q) < 0.02:
                return tag
        points.append((geo.addPoint(*p, 0, size), p))
        return points[-1][0]
    for a, z, c in edges:
        i, j = point(a), point(z)
        if i != j:
            left.append((i, j, geo.addLine(i, j) if c is None else geo.addCircleArc(i, geo.addPoint(*c, 0, size), j)))
    while left:
        start, end, tag = left.pop(0)
        loop = [tag]
        while end != start:
            k = next(k for k, q in enumerate(left) if end in q[:2])
            a, z, tag = left.pop(k)
            loop.append(tag if a == end else -tag)
            end = z if a == end else a
        loops.append(geo.addCurveLoop(loop))
    geo.addPlaneSurface(loops)
    geo.synchronize()
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    kinds, _, nodes = gmsh.model.mesh.getElements(2)
    gmsh.finalize()
    at = np.zeros(int(tags.max()) + 1, int)
    at[tags.astype(int)] = np.arange(len(tags))
    used, t = np.unique(at[nodes[list(kinds).index(2)].astype(int)].reshape(-1, 3), return_inverse=True)
    return skfem.MeshTri(np.asarray(xyz).reshape(-1, 3)[used, :2].T, t.reshape(-1, 3).T)


def boards():
    """The first resonance of every board."""
    import skfem
    from scipy.sparse.linalg import eigsh
    from skfem.helpers import dd, ddot, eye, trace
    out, b = {}, BOARD
    for path in sorted((ROOT / "mechanical/ecad").glob("*_interface.json")):
        d, name = json.loads(path.read_text(encoding="utf-8")), path.name.removesuffix("_interface.json")
        h = sum(layer[2] for layer in stackups.layers(name))
        basis = skfem.Basis(plate(outline(path.parent / d["outline"]["file"]), 0.6), skfem.ElementTriMorley(), intorder=4)
        stiff, heavy = b["E"] * h ** 3 / 12 / (1 - b["nu"] ** 2), b["plate"] * h + b["parts"]
        K = skfem.BilinearForm(lambda u, v, w: stiff * ddot((1 - b["nu"]) * dd(u) + b["nu"] * eye(trace(dd(u)), 2), dd(v))).assemble(basis)
        M = skfem.BilinearForm(lambda u, v, w: heavy * u * v).assemble(basis)
        x, y = basis.doflocs
        free = np.flatnonzero(np.all([np.hypot(x - q["x"], y - q["y"]) >= b["held"] for q in d["holes"]], 0))
        w2 = eigsh(K[free][:, free], k=2, M=M[free][:, free], sigma=0, return_eigenvectors=False)
        out[name] = {"board": d["board"], "Hz": round(math.sqrt(min(w2)) / 2 / math.pi, -1)}
    return out


# ---------------------------------------------------------------- the picture
def chart(freq, share, rings, first, out):
    """How much harder the thermal core is shaken than the mount."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, soft, hair, colours = "#191919", "#666666", "#dddddd", ("#257de0", "#f47230", "#00b894")
    plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11, "text.color": ink, "axes.edgecolor": soft, "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": soft})
    fig, ax = plt.subplots(figsize=(9.6, 4.6), dpi=170)
    ax.axvspan(5, 55, color="#eeeeea", lw=0)
    ax.axvspan(first, 8000, color="#eeeeea", lw=0)
    for y, colour, name in zip(share, colours, AXES):
        ax.plot(freq, y, color=colour, lw=2, label=f"shaken {name}")
    ax.axhline(1, color=soft, lw=0.9)
    ax.set(xscale="log", yscale="log", xlim=(5, 8000), ylim=(0.02, 60), xlabel="Hz", ylabel="Thermal core, times what the mount does")
    ax.set_xticks([5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000], ["5", "10", "20", "50", "100", "200", "500", "1000", "2000", "5000"])
    ax.set_yticks([0.1, 1, 10], ["0.1", "1", "10"])
    ax.minorticks_off()
    ax.grid(color=hair, lw=0.7)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    top = np.max(share, 0)
    for hz, what, shift in zip(rings, ("nods", "tilts", "turns"), (-14, 0, 22)):
        y = top[np.abs(freq - hz).argmin()]
        ax.annotate(f"{what}\n{hz:.0f} Hz", (hz, y), xytext=(shift, 7), textcoords="offset points", ha="center", va="bottom", fontsize=9.5, linespacing=1.1)
    ax.text(16.5, 0.026, "Night sights are tested here", ha="center", va="bottom", fontsize=10, color=soft)
    ax.plot([SPECTRA["truck"][0][0], SPECTRA["truck"][-1][0]], [0.055, 0.055], color=soft, lw=3, solid_capstyle="butt")
    ax.text(120, 0.06, "A truck shakes here", ha="center", va="bottom", fontsize=10, color=soft)
    ax.text(math.sqrt(first * 8000), 0.026, "The circuit boards\nring only here", ha="center", va="bottom", fontsize=10, color=soft)
    ax.legend(loc="upper left", frameon=False, fontsize=10)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def one(name):
    """A calculation in a process of its own, which gives its memory back at the end."""
    import os
    os.environ["MKL_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "4"
    return globals()[name]()


def main():
    jobs = "bridge", "carrier", "under_bridge", "boards", "bodies"
    with ProcessPoolExecutor(1, max_tasks_per_child=1, mp_context=multiprocessing.get_context("spawn")) as pool:
        got = dict(zip(jobs, pool.map(one, jobs)))
    body, plates = got["bodies"], got["boards"]
    hz, shape, driven, at_foot, at_pins = ring(got, body)
    w, wn = 2 * np.pi * FREQ[:, None], 2 * np.pi * hz
    swings = [1 / (wn ** 2 - w ** 2 + 1j * wn * w / q) for q in Q]          # of each shape, for a mount that is shaken with 1
    places = {"core": moves(CORE, body[0]) @ shape[:6], "pod": shape[6:9]}
    felt = lambda place, axis, k=0: (w ** 2 * swings[k] * driven[:, axis]) @ places[place].T + np.eye(3)[axis]      # by frequency: x, back, up
    share = [np.linalg.norm(np.abs(felt("core", a)), axis=1) for a in range(3)]
    out = {"about": "Written by vibration.py. g is rms, over all three directions at the place named; MPa is three times the rms stress. A guess: every resonance rises to 25 times, or to 10 for core_g_at_least.",
           "rings_Hz": [round(float(f)) for f in hz[:9]], "boards_Hz": {k: v["Hz"] for k, v in plates.items()}, "shaken": []}
    for name, points in SPECTRA.items():
        s = level(points)
        for a, axis in enumerate(AXES):
            total = lambda place, k=0: round(math.sqrt(sum(rms(np.abs(x) ** 2 * s) ** 2 for x in felt(place, a, k).T)), 1)
            row = {"by": name, "g": round(rms(s), 2), "axis": axis, "core_g": total("core"), "pod_g": total("pod"), "core_g_at_least": total("core", 1)}
            far = [rms(np.abs(swings[0][:, i] * driven[i, a]) ** 2 * s * 9810 ** 2) for i in range(len(hz))]
            row |= {"bridge_MPa": round(3 * stress(got["bridge"], at_foot, far)), "carrier_MPa": round(3 * stress(got["carrier"], at_pins, far))}
            out["shaken"].append(row)
            print(row)
    low, high, far = SWEEP
    band = (FREQ >= low) & (FREQ <= high)
    peak = (2 * np.pi * FREQ[band]) ** 2 * far / 9810
    out["sweep"] = {"Hz": [low, high], "mm": far, "mount_g": round(float(peak.max()), 1), "core_g": round(float(max((peak * y[band]).max() for y in share)), 1), "times": round(float(max(y[band].max() for y in share)), 2)}
    print("rings at", out["rings_Hz"], "Hz; boards", out["boards_Hz"], "; sweep", out["sweep"])
    (HERE / "vibration.json").write_text(json.dumps(out, indent=1) + "\n")
    chart(FREQ, share, hz[:3], min(v["Hz"] for v in plates.values()), ROOT / "docs/assets/img/vibration.png")


if __name__ == "__main__":
    main()

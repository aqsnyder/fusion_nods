#!/usr/bin/env python3
"""How warm does the goggle get? The whole head unit in cells of 0.5 mm: heat where the parts make it, conduction through what is there, and air.

    python3 mechanical/heat/heat.py            # every case: results.json beside this file, and docs/assets/img/heat.png; about a quarter of an hour on four cores
    python3 mechanical/heat/heat.py --sun      # only the cases in the sun, four minutes

The parts come from Onshape as they are drawn. Each cell gets the conductivity of its part. Where a ball of 2.5 mm radius gets to from outside,
air and radiation carry the heat off; the narrow gaps between, such as the one between the pods and the housing, hold still air. JOINTS are the gaps that
are narrower than a cell.
README.md says which numbers are the makers' and which are estimates.

Needs Onshape access as mechanical/onshape/seal.py does, and manifold3d, numpy, scipy, pyamg, matplotlib and Pillow.
"""
import concurrent.futures as cf
import json
import multiprocessing
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[0] / "onshape")]
import calls                                                # noqa: E402
import layout                                               # noqa: E402
import seal                                                 # noqa: E402

CELL, BALL = 0.5, 2.5       # mm. With 0.8 mm some gaps close, and one pod came out 1 K warmer than the other
STILL = 0.05                # W/mK of still air in a gap of a few mm, with the radiation across it
BREEZE = {"still air": 5.0, "air at 1 m/s": 12.0}           # W/m2K by the air alone
SHINE = 0.9 * 4 * 5.67e-8   # W/m2K for each K^3: black anodised metal and rubber
SUN = 1120 * 0.9            # W/m2: the strongest sun in method 505.7 of MIL-STD-810H, and how much of it black takes up
# Where it stands: to the wearer's left, backwards, up. Of nine directions the first lights the largest face. In the second it stands overhead, and the goggle hangs flipped up by 130 degrees
WORN, FLIPPED = (0, 1, 1), (0, -0.766, -0.643)
# W/mK, in every direction or along x (left), ahead and up; and J/cm3K. By the beginning of a part's name
ALU, HARD, STEEL, BRASS = (167, 2.43), (130, 2.70), (16, 4.0), (110, 3.2)
RUBBER, PLASTIC, GLASS, WIRES = (0.2, 1.5), (0.2, 1.4), (1.0, 2.1), (5.0, 2.0)
STUFF = [
    (HARD, "Pod carrier", "Mount bridge", "Pod cable frame"),
    (((16, 1.3, 1.3), 4.0), "Eye-spacing pin"),             # a sliding fit: 0.03 mm of air round it
    (STEEL, "Screw", "Pod cable frame screw", "Sealing screw", "Shoe screw", "Shoulder", "Set screw", "Dowel", "Spring", "Dovetail"),
    (ALU, "Pod body", "Pod cover", "Lens cell", "Display carrier", "Field lens retaining", "Eyepiece front ring", "Camera cell", "Camera nut", "Camera window cap", "Sensor housing", "Rear cover", "Bottom cover", "Button lid",
     "Spot light barrel", "Key plate", "Thermal window ring"),
    (((50, 50, 1), 2.2), "Board A, "), (((1, 30, 30), 2.0), "Board F, "), (((30, 1, 30), 2.0), "Board B", "Board D"),
    ((6.2, 2.5), "Thermal pad"), ((3.5, 2.5), "Thermal pad, board A, FPGA", "Thermal pad, board A, memory", "Thermal pad, board F"), ((50, 1.9), "Thermal core"), ((58, 1.7), "Thermal lens", "Thermal window"), ((35, 3.0), "Camera window", "Flood light window"),
    ((100, 2.4), "Flood light board", "Spot light board", "Infrared LED"), ((20, 2.6), "Image sensor IMX585"), ((10, 2.2), "Low-light lens, 8"), ((0.6, 1.5), "Insulating thermal film"),
    (((60, 10, 60), 1.8), "Screen, 1.03"), (GLASS, "Screen, lit", "Image sensor, cover", "Low-light lens, front", "Cover glass"),
    ((60, 3.2), "Battery socket, ", "Battery plug"), (BRASS, "Ring nut"), ((0.1, 0.8), "Drying bag"), ((150, 1.7), "Copper braid"),
    (RUBBER, "O-ring", "Drag spring", "Magnetic foil", "Key", "Eyecup", "Pod cable boot", "Pod cable seal", "Silicone strip", "Silicone bead", "Battery plug, moulded"), (PLASTIC, "Lens", "Front films", "Rear films", "Near lens", "Spot lens", "Drag pellet", "Stop line"),
    (WIRES, "Pod cable, ", "Camera flex", "Board C", "Flat cable", "Battery wires", "Battery cable", "Light wires", "Screen tail"),
]
MIXED = 15.0, 2.2           # a chip or connector on its solder


def gap(mm):
    """m2K/W across still air, with the radiation."""
    return 1 / (0.026 / (mm * 1e-3) + 6)


# Between parts whose names start so, where cells of 0.5 mm would let them touch: the gaps as they are drawn, and a film that is clamped dry holds back on both faces, too
JOINTS = [("Image sensor", ("Camera cell", "Insulating thermal film"), gap(0.3)), ("Board B", "Sensor housing", gap(0.2)), ("Board D", "Pod body", gap(0.5)), ("Thermal core", "Sensor housing", gap(0.1)),
          ("Insulating thermal film", ("Board B", "Camera cell"), 0.5e-4), ("Board B", "Camera cell", 0.1e-3 / 0.6 + 1e-4)]
# W in the parts whose names start so, shared by their volume: the upper end of the budget in docs/power.md. For the cameras Sony's highest currents, for the thermal core what FLIR gives for a hot one
INSIDE = {"Thermal core": 1.3, "Image sensor IMX585": 1.8, "Sensor regulator": 0.3, "Ti180 FPGA": 1.9, "LPDDR4": 0.4, "Microcontroller": 0.15, "Converter": 1.05}
NIGHT, WHITE = {"Screen, 1.03": 2.0, "Screen supply converter": 0.24, "Supply inductor": 0.16}, {"Screen, 1.03": 3.2, "Screen supply converter": 0.6, "Supply inductor": 0.4}
LIGHTS = {"Infrared LED": 2.7, "Light driver": 0.35, "Driver inductor": 0.15}       # 4.2 W go in, a third leaves as light
CASES = {"night picture, still air": (INSIDE | NIGHT, "still air"), "night picture, 1 m/s": (INSIDE | NIGHT, "air at 1 m/s"), "all white, still air": (INSIDE | WHITE, "still air"), "night picture and both lights, still air": (INSIDE | NIGHT | LIGHTS, "still air")}


def goggle():
    """Every solid of the head unit, worn: x to the wearer's left, y backwards, z up."""
    call, v = calls.session(), layout.evaluate()
    out = seal.parts("head")
    pod = seal.model.solids(call, seal.model.elements(call), "pod")
    return out + [(n, s.translate((side * v["ipd"] / 2, 0, 0))) for side in (1, -1) for n, s in pod]


def stuff(name):
    """Of a part: W/mK along x, y and z, and J/cm3K. The longest beginning that fits its name counts."""
    k, c = max(((len(start), q[0]) for q in STUFF for start in q[1:] if name.startswith(start)), default=(0, MIXED), key=lambda q: q[0])[1]
    return (*(k if isinstance(k, tuple) else (k, k, k)), c)


class Cells:
    def __init__(self, solids):
        from scipy import ndimage
        seal.CELL = CELL
        self.names = sorted({n for n, _ in solids})
        kinds = {n: i + 1 for i, n in enumerate(self.names)}
        solids = sorted(solids, key=lambda q: (q[0], tuple(q[1].bounding_box())))       # the order in which Onshape lists them must not matter
        numbers = [kinds[n] for n, _ in solids]
        cells, self.lo = seal.fill(solids, numbers, exact=True)                     # [up][back][left]
        cells = np.where(cells > 0, cells, seal.fill(solids, numbers)[0])           # a cell that parts only reach into isn't air either: fits of a few hundredths of a mm stay closed
        for name, s in solids:                              # thinner than a cell: it gets one layer of them, and its W/mK is that of the layer
            if name.startswith("Insulating thermal film"):
                p, box = np.array(s.refine_to_length(CELL / 3).to_mesh().vert_properties)[:, :3], np.reshape(s.bounding_box(), (2, 3))
                thin = np.argmin(box[1] - box[0])
                p[:, thin] = box[:, thin].mean()
                cells[tuple(np.floor((p - self.lo) / CELL).astype(int)[:, ::-1].T)] = kinds[name]
        round_ = int(np.ceil(BALL / CELL))                  # room for the ball all round: from any nearer it would reach through a thin wall
        cells, self.lo = np.pad(cells, round_), self.lo - round_ * CELL
        self.cells = cells
        air = ndimage.distance_transform_edt(cells == 0).astype(np.float32) * CELL
        for side in (np.s_[0], np.s_[-1], np.s_[:, 0], np.s_[:, -1], np.s_[:, :, 0], np.s_[:, :, -1]):
            air[side] = 9
        region, _ = ndimage.label(air >= BALL)
        self.outside = ndimage.distance_transform_edt(region != region[0, 0, 0]).astype(np.float32) * CELL <= BALL
        self.outside &= cells == 0
        region, _ = ndimage.label(self.outside)
        self.outside = region == region[0, 0, 0]
        table = np.array([(STILL, STILL, STILL, 0.0012)] + [stuff(n) for n in self.names], np.float32)
        *self.k, self.c = [table[cells][..., i] for i in range(4)]              # along x, y, z; and what it stores
        self.inside, self.help = ~self.outside, None
        self.number = np.full(cells.shape, -1, np.int64)
        self.number[self.inside] = np.arange(self.inside.sum())
        # what air reaches: each face of a cell that looks outside. A slanting face is a flight of steps, whose area is too large: put right by its slope
        smooth = ndimage.gaussian_filter(self.inside.astype(np.float32), 1.5)
        slope = np.array(np.gradient(smooth))
        self.true = np.linalg.norm(slope, axis=0) / np.maximum(np.abs(slope).sum(0), 1e-6)
        self.skin = np.zeros(cells.shape, np.float32)       # mm2
        for axis in range(3):
            for way in (1, -1):
                self.skin += self.inside & np.roll(self.outside, way, axis)
        self.skin *= self.true * CELL ** 2
        # behind the eyecups sits the wearer's face, not air: fog.py looks at what is before it
        back = -(self.lo[1] + (np.arange(cells.shape[1]) + 0.5) * CELL)
        self.face = np.where((back < 24)[None, :, None], self.skin, 0)
        self.skin[:, back < 24] = 0
        self.pairs = self.between()

    def watts(self, heat):
        q = np.zeros(self.cells.shape)
        for start, w in heat.items():
            on = np.isin(self.cells, [i + 1 for i, name in enumerate(self.names) if name.startswith(start)])
            if not on.any():
                sys.exit(f"no part is called {start}")
            q[on] += w / on.sum()
        return q[self.inside]

    def lit(self, sun):
        """W of the sun in every cell: what a net of lines, 1 mm apart, meets first when it comes from there."""
        sun = np.array(sun, float) / np.linalg.norm(sun)
        across = np.cross(sun, (1, 0, 0) if abs(sun[0]) < 0.9 else (0, 1, 0))
        across /= np.linalg.norm(across)
        where = np.nonzero(self.inside & (self.skin > 0))
        p = np.stack(where[::-1], 1) * CELL
        u, v = (np.floor(p @ q).astype(int) for q in (across, np.cross(sun, across)))
        line = (u - u.min()) * (np.ptp(v) + 1) + v - v.min()
        order = np.lexsort((-(p @ sun), line))
        first = order[np.r_[True, np.diff(line[order]) > 0]]
        q = np.zeros(self.cells.shape)
        np.add.at(q, tuple(w[first] for w in where), 1e-6 * SUN)
        return q[self.inside]

    def between(self):
        """W/K from cell to cell."""
        import scipy.sparse as sp
        n, side = int(self.inside.sum()), CELL * 1e-3
        rows, cols, vals, diag = [], [], [], np.zeros(n)
        joints = [[[i + 1 for i, name in enumerate(self.names) if name.startswith(start)] for start in q[:2]] + [q[2]] for q in JOINTS]
        for axis, k in ((2, self.k[0]), (1, self.k[1]), (0, self.k[2])):
            a, b = [slice(None)] * 3, [slice(None)] * 3
            a[axis], b[axis] = slice(None, -1), slice(1, None)
            a, b = tuple(a), tuple(b)
            both = self.inside[a] & self.inside[b]
            g = 2 / (1 / k[a][both] + 1 / k[b][both]) * side
            one, other = self.cells[a][both], self.cells[b][both]
            for here, there, holds in joints:
                on = np.isin(one, here) & np.isin(other, there) | np.isin(one, there) & np.isin(other, here)
                g[on] = 1 / (1 / g[on] + holds / side ** 2)
            i, j = self.number[a][both], self.number[b][both]
            rows += [i, j]
            cols += [j, i]
            vals += [-g, -g]
            np.add.at(diag, i, g)
            np.add.at(diag, j, g)
        return (sp.csr_matrix((np.concatenate(vals).astype(float), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)) + sp.diags(diag)).tocsr()

    def full(self, t):
        out = np.zeros(self.cells.shape, np.float32)
        out[self.inside] = t
        return out

    def steady(self, heat, air, sun=None):
        """How much warmer than the air every cell gets, K, and what a square metre gives off, W/m2K."""
        import pyamg
        import scipy.sparse as sp
        q, skin = self.watts(heat) + (self.lit(sun) if sun else 0), self.skin[self.inside] * 1e-6
        t = np.full(len(q), 20.0)
        for _ in range(3):                                  # the warmer, the more the air and the radiation take
            mean = (t * skin).sum() / skin.sum()
            h = (BREEZE[air] * (mean / 25) ** 0.25 if air == "still air" else BREEZE[air]) + SHINE * (293 + mean / 2) ** 3
            A = (self.pairs + sp.diags(h * skin)).tocsr()
            if self.help is None:
                self.help = pyamg.smoothed_aggregation_solver(A, max_coarse=500).aspreconditioner()
            t = self.cg(A, q, t, self.help)
        return self.full(t), float(h)

    def start(self, heat, cold, seconds, step=30):
        """Switched on at rest: how much warmer than at first every cell is after each step, K."""
        import pyamg
        import scipy.sparse as sp
        q, skin = self.watts(heat), self.skin[self.inside] * 1e-6
        store = self.c[self.inside].astype(float) * CELL ** 3 * 1e-3 / step
        A = (self.pairs + sp.diags((4 + SHINE * (273 + cold) ** 3) * skin + store)).tocsr()
        help_ = pyamg.smoothed_aggregation_solver(A, max_coarse=500).aspreconditioner()
        t = np.zeros(len(q))
        for i in range(seconds // step):
            t = self.cg(A, q + store * t, t, help_)
            yield (i + 1) * step, self.full(t)

    @staticmethod
    def cg(A, q, t, help_):
        from scipy.sparse.linalg import cg
        t, bad = cg(A, q, x0=t, rtol=1e-5, maxiter=400, M=help_)
        if bad:
            sys.exit(f"not solved after {bad} rounds")
        return t

    def of(self, t, *starts, top=False):
        on = np.isin(self.cells, [i + 1 for i, name in enumerate(self.names) if name.startswith(starts)])
        return float(t[on].max() if top else t[on].mean())


def sheet(c, t, heat, out):
    """Two cuts through the goggle, each cell in the colour of its warmth above the air."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    ramp = LinearSegmentedColormap.from_list("warmth", ["#fdf1e4", "#f8bd85", "#e8772e", "#a5430c", "#4d1d03"])
    v, seen = layout.evaluate(), np.where(c.inside, t, np.nan)
    low, top = np.floor(np.nanpercentile(seen, 2)), np.ceil(np.nanpercentile(seen, 99.7))
    def at(axis, mm):
        return int((mm - c.lo[axis]) / CELL)
    left, back, up = [(c.lo[i], c.lo[i] + c.cells.shape[2 - i] * CELL) for i in range(3)]
    eye = v["ipd"] / 2
    # title, cut, its edges in mm, and what is shown of it: the battery cable's elbow would stand alone beside the goggle
    cuts = [("From above, cut at the height of the eyes", np.s_[at(2, 0)], (*left, -back[1], -back[0]), "upper", ((84, -80), (2, 112))),
            ("From the side, cut through the wearer's left eye", np.s_[:, :, at(0, eye)], (-back[0], -back[1], *up), "lower", ((112, 6), (-58, 52)))]
    fig, axes = plt.subplots(1, 2, figsize=(14.6, 7.0), dpi=130, gridspec_kw={"width_ratios": [abs(q[4][0][1] - q[4][0][0]) for q in cuts]})
    for ax, (title, cut, box, origin, (wide, high)) in zip(axes, cuts):
        kinds, edge = c.cells[cut], np.zeros(c.cells[cut].shape, bool)
        edge[1:] |= kinds[1:] != kinds[:-1]
        edge[:, 1:] |= kinds[:, 1:] != kinds[:, :-1]
        ax.imshow(seen[cut], cmap=ramp, norm=Normalize(low, top), extent=box, origin=origin, interpolation="nearest")
        ax.imshow(np.where(edge, 0.0, np.nan), cmap="gray", alpha=0.35, extent=box, origin=origin, interpolation="nearest")
        ax.set(xlim=wide, ylim=high)                        # the wearer's left on the left
        ax.axis("off")
        ax.set_title(title, fontsize=12.5, color="#1d1d1b", pad=2)

    def tell(ax, text, part, tip, place):
        ax.annotate(f"{text} {c.of(t, *([part] if isinstance(part, str) else part)):.0f} K", tip, place, fontsize=10.5, color="#1d1d1b", ha="center", va="center",
                    arrowprops={"arrowstyle": "-", "color": "#4a4a46", "lw": 0.8, "shrinkA": 2, "shrinkB": 0})
    tell(axes[0], "screen", "Screen, 1.03", (eye + 10, v["disp_plane"] + 1), (eye + 41, 26))
    tell(axes[0], "thermal\ncore", "Thermal core", (0, v["boson_rear"] + 8), (0, 32))
    tell(axes[0], "camera", "Image sensor IMX585", (eye - 1, v["rear"] + 12), (eye + 38, 96))
    tell(axes[0], "housing", "Sensor housing", (-44, v["rear"] + 20), (-66, 98))
    tell(axes[1], "screen", "Screen, 1.03", (v["disp_plane"] + 1, 8), (24, 40))
    tell(axes[1], "board A", "Board A", (76, v["main_z"]), (76, -40))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.13, wspace=0.02)
    bar = fig.colorbar(plt.cm.ScalarMappable(Normalize(low, top), ramp), cax=fig.add_axes([0.3, 0.085, 0.4, 0.02]), orientation="horizontal", extend="max")
    bar.ax.tick_params(labelsize=10, colors="#4a4a46")
    bar.set_label(f"Warmer than the air around, K: night picture, {heat:.1f} W, still air", fontsize=11, color="#4a4a46")
    bar.outline.set_visible(False)
    fig.savefig(out, facecolor="white")
    plt.close(fig)


SHOW = {"screens": "Screen, 1.03", "board D": "Board D", "pods": ("Pod body", "Pod cover"), "housing": "Sensor housing", "thermal core": "Thermal core", "image sensors": "Image sensor IMX585",
        "FPGA": "Ti180", "memory": "LPDDR4", "converters": "Converter"}


SUNNY = {"dark, still air": ({}, "still air", WORN), "dark, 1 m/s": ({}, "air at 1 m/s", WORN), "dark and flipped up, still air": ({}, "still air", FLIPPED),
         "night picture in the sun, still air": (INSIDE | NIGHT, "still air", WORN), "all white in the sun, still air": (INSIDE | WHITE, "still air", WORN),
         "all white in the sun, 1 m/s": (INSIDE | WHITE, "air at 1 m/s", WORN)}
COLD = {"screens, from the electronics alone": INSIDE, "screens, for each watt on each screen's carrier": {"Display carrier": 2.0}}      # any heater is a sum of the two


def case(name):
    c = GOGGLE
    if name in COLD:
        out = {f"{s} s": round(c.of(t, "Screen, 1.03"), 2) for s, t in c.start(COLD[name], -40, 300)}
    else:
        heat, air, *sun = (CASES | SUNNY)[name]
        t, h = c.steady(heat, air, *sun)
        out = {"heat, W": round(sum(heat.values()), 1)} | ({"from the sun, W": round(float(c.lit(*sun).sum()), 1)} if sun else {}) | {"given off, W/m2K": round(h, 1)} | {n: round(c.of(t, *([k] if isinstance(k, str) else k)), 1) for n, k in SHOW.items()}
        if name == next(iter(CASES)):
            sheet(c, t, sum(heat.values()), HERE.parents[1] / "docs/assets/img/heat.png")
    print(name, out, flush=True)
    return out


def main():
    global GOGGLE
    names, kept = [*SUNNY] if "--sun" in sys.argv else [*CASES, *COLD, *SUNNY], HERE / "results.json"
    c = GOGGLE = Cells(goggle())
    out = json.loads(kept.read_text()) if "--sun" in sys.argv else {}
    out |= {"cells, million": round(float(c.inside.sum()) / 1e6, 2), "air reaches, cm2": round(float(c.skin.sum()) / 100)}
    print(out, flush=True)
    with cf.ProcessPoolExecutor(4, multiprocessing.get_context("fork")) as pool:        # each takes up to 3 GB
        found = dict(zip(names, pool.map(case, names)))
    for title, cases in (("K above the air", CASES), ("cold start, K above the first moment", COLD), ("in the sun, K above the air", SUNNY)):
        if set(cases) <= set(found):
            out[title] = {n: found[n] for n in cases}
    kept.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()

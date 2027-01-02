#!/usr/bin/env python3
"""Tries align.py out on goggles that don't exist. All of their parts sit a little wrong, and so do the stand and the board. This draws the photographs that
two small cameras would take behind the eyepieces, has align.py correct the goggle's data by them, and takes them again.

    python3 calibration/sim.py              # writes results.json and the pictures for docs/calibration.md
    python3 calibration/sim.py --check      # is results.json about the programs as they are now?

The pictures on the screens are drawn as the FPGA draws them (gateware/model/path.py). How far things appear from where they are is worked out from
the made-up goggle itself, not from the photographs.
"""
import argparse
import concurrent.futures as cf
import contextlib
import hashlib
import io
import json
import pathlib
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial.transform import Rotation

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "gateware/model"), str(ROOT / "gateware/sim")]
import align  # noqa: E402
import calibration  # noqa: E402  (firmware/tools, where align.py finds it too)
import goggle as g  # noqa: E402
import path  # noqa: E402
import scene  # noqa: E402
import signs  # noqa: E402
import tables  # noqa: E402

WORK, RESULT = HERE / "work", HERE / "results.json"
PICTURES = ROOT / "docs/assets/img/calibration"
BOARD = align.SETUP["board"]
EYES = align.EYES
FULL, HALF = (4608, 2592), (2304, 1296)             # columns and rows of a photograph, Raspberry Pi Camera Module 3 Wide: it can also add 2 x 2 pixels
PER_MM = 1 / 0.0072                                 # screen pixels
# What a small camera sees that stands 1 mm beside an eyepiece's middle, by mechanical/optics/turn.py: the whole picture shifts by 0.057 degrees for every dioptre that the eyepiece isn't set to
# infinity, and places at 0, 4, 8 ... 36 degrees from its middle shift by so many degrees besides, in that direction and across from it
PER_DIOPTRE = np.degrees(1e-3)
SWIM = np.array([[0, 0.003, 0.011, 0.018, 0.015, 0, -0.016, 0.001, 0.05, 0.064], [0, 0, 0, -0.002, -0.006, -0.014, -0.026, -0.038, -0.036, -0.006]])


# ---- what stands before the camera ----
def grain(rng, shape):
    """Noise for a picture. A million numbers, over and over, are as good as fifty million, and quicker."""
    return np.resize(rng.standard_normal(1048573, np.float32), shape)


def noise(x, y, size, seed):
    """Smooth random numbers from 0 to 1 that change over `size`."""
    grid = np.random.default_rng(seed).random((256, 256), np.float32)
    return ndimage.map_coordinates(grid, [np.mod(y / size, 256), np.mod(x / size, 256)], order=1, mode="grid-wrap")


def smoothly(f, x, y, step=16):
    """f at all these columns and rows, worked out at every 16th and in proportion between them, as the FPGA does it: much quicker."""
    nodes = [q[0] + np.arange(0, len(q) + step, step, dtype=float) for q in (x, y)]
    out = []
    for v in f(*np.meshgrid(*nodes)):
        for n in (len(y), len(x)):                                              # first down, then across
            i, part = np.divmod(np.arange(n), step)
            part = (part / step).astype(np.float32)[:, None]
            v = np.asarray(v, np.float32)
            v = (v[i] * (1 - part) + v[i + 1] * part).T
        out.append(v)
    return out


class Board:
    """The board with its dots and the room behind it, seen at millimetres to the right and down from the middle dot. It isn't quite flat."""

    BOWS = 4                                        # mm by which its left and right edges stand further back than its middle

    def __init__(self, seed, warmer):
        self.seed, self.warmer, shape = seed, warmer, (BOARD["rows"], BOARD["columns"])
        rng = np.random.default_rng(seed)
        self.off = rng.normal(0, 1, (*shape, 2))                                # mm by which a dot sits beside its place: put there by hand
        self.shine = rng.uniform(0.75, 1.15, shape), rng.uniform(-0.3, 0.3, (*shape, 2)), rng.uniform(0.7, 1.2, shape)
        self.size = np.full(shape, BOARD["dot"] / 2)
        for i, j in ((0, 0), (1, 0), (0, -1)):
            self.size[shape[0] // 2 + j, shape[1] // 2 + i] = BOARD["big"] / 2

    def _dots(self, x, y):
        """Which share of each place is metal, on which dot it is, and where on it, from -1 to 1."""
        p, mid = BOARD["pitch"], np.array(self.size.shape) // 2
        j, i = (np.clip(np.rint(q / p).astype(int) + m, 0, 2 * m) for q, m in ((y, mid[0]), (x, mid[1])))
        dx, dy, r = x - (i - mid[1]) * p - self.off[j, i, 0], y - (j - mid[0]) * p - self.off[j, i, 1], self.size[j, i]
        return np.clip((r - np.hypot(dx, dy)) / 0.8 + 0.5, 0, 1), (j, i), dx / r, dy / r

    def _on(self, x, y):
        return (abs(x) < BOARD["columns"] * BOARD["pitch"] / 2) & (abs(y) < BOARD["rows"] * BOARD["pitch"] / 2)

    def light(self, x, y):
        metal, n, dx, dy = self._dots(x, y)
        base, slope, _ = self.shine
        metals = 0.5 * base[n] * (1 + slope[(*n, 0)] * dx + slope[(*n, 1)] * dy) * (0.85 + 0.3 * noise(x, y * 12, 9.0, self.seed + 1))         # brushed, and no two alike
        paint = 0.045 + 0.02 * noise(x, y, 60.0, self.seed + 2)
        out = (paint + (metals - paint) * metal) * (1 + 0.4 * x / 900 - 0.3 * y / 600)              # a lamp on the right
        room = 0.1 + 0.5 * noise(x, y, 170.0, self.seed + 3) ** 2 + 1.5 * (np.hypot(x + 1250, y + 420) < 60) + 0.9 * (np.hypot(x - 1150, y - 300) < 25)       # furniture, a lamp, a door knob
        return np.where(self._on(x, y), out, room).astype(np.float32)

    def warmth(self, x, y):
        """In counts of the thermal core, of about 1/30 K. Paint is as warm as the board, metal mirrors the room and who stands in it."""
        metal, n, dx, dy = self._dots(x, y)
        low, high = self.warmer
        board = 19920 + 30 * (low + (high - low) * noise(x, y, 500.0, self.seed + 4))
        mirrored = 19905 + 25 * self.shine[2][n] + 45 * np.exp(-((x - 300) / 200) ** 2 - ((y - 200) / 260) ** 2)
        room = 19850 + 60 * noise(x, y, 200.0, self.seed + 5) + 900 * (np.hypot(x + 1250, y + 420) < 60)
        return np.where(self._on(x, y), board + (mirrored - board) * 0.9 * metal, room).astype(np.float32)


# ---- the goggle and the stand ----
class Eyepiece:
    """A screen that doesn't sit in the middle, behind a lens that isn't quite as drawn. shift: pixels to the right and down. scale: how much larger the
    lens shows red, green and blue than by the design, in the middle, and what comes to it at 36 degrees."""

    def __init__(self, shift, turn, middle, edge, bright, kind="custom"):
        self.shift, self.turn, self.middle, self.edge, self.bright, self.kind = shift, turn, middle, edge, bright, kind

    def _larger(self, a, colour):
        c = g.COLOURS.index(colour)
        return 1 + self.middle[c] + self.edge[c] * (a / g.FIELD) ** 3

    def sees(self, x, y, colour="green"):
        """Direction in which a screen pixel appears."""
        dx, dy = g.Unit._turn(x - (g.SCR_COLS - 1) / 2, y - (g.SCR_ROWS - 1) / 2, self.turn)
        ax, ay = g.screen_sees(dx + self.shift[0] + (g.SCR_COLS - 1) / 2, dy + self.shift[1] + (g.SCR_ROWS - 1) / 2, colour, self.kind)
        k = self._larger(np.hypot(ax, ay), colour)
        return ax * k, ay * k

    def pixel(self, ax, ay, colour="green"):
        """Screen pixel that appears in a direction."""
        far = np.hypot(ax, ay)
        a = far
        for _ in range(4):
            a = far / self._larger(a, colour)
        k = g.radius_of(a, colour, self.kind) / np.maximum(far, 1e-6)
        x, y = g.Unit._turn(ax * k - self.shift[0], ay * k - self.shift[1], -self.turn)
        return x + (g.SCR_COLS - 1) / 2, y + (g.SCR_ROWS - 1) / 2


class Built:
    """A goggle as it was really built, in its stand before the board. Tolerances are those of docs/calibration.md, taken as one standard deviation.
    warmer: degrees by which the board is warmer than the room, at least and at most. size: columns and rows of the photographs. core: its thermal core. eyepiece: which of the two."""

    def __init__(self, seed, lens="long", warmer=(3, 4), size=FULL, core=g.CORE, eyepiece="custom"):
        self.size, (focal, square, fourth) = size, g.LENSES[lens]
        rng = np.random.default_rng(seed)
        n = lambda size, *shape: rng.normal(0, size, shape or None)
        focal, square = focal * (1 + n(0.015)), square + n(0.01)                # two lenses that are more alike than any two of their kind
        lens = lambda: g.lens(focal * (1 + n(0.007)), square + n(0.004), fourth) + self._off_centre(rng, 0.06)
        bent = np.eye(2, 10) * g.FIELD * n(0.01) + np.array([[*[0] * 5, 1, 0, 1, 0, 0], [*[0] * 6, 1, 0, 1, 0]]) * n(0.3) + self._off_centre(rng, 0.03)
        self.optics = g.Unit(n(0.3, 2), n(0.3, 2, 2), n(0.3), n(0.3, 2), 100.0, [lens(), lens()], bent, core=core, eyepiece=eyepiece)
        self.blur = focal ** 2 / (BOARD["distance"] - 74) / g.PITCH / 4         # pixels, as a standard deviation: at f/1.0 a point so near becomes a disc
        self.eyepieces = [Eyepiece(n(0.1, 2) * PER_MM, n(0.3), n(0.007) + n(0.0007, 3), n(0.003) + n(0.001, 3), b, eyepiece) for b in (1, rng.uniform(0.7, 1.4))]
        self.board, self.seed, self.alone = Board(seed + 1000, warmer), seed, {}
        self.lenses = {k: np.array(v) + [*n(0.2, 2), n(1.5)] for k, v in align.SETUP["goggle"].items()}         # where they really look from
        # The stand: where the small camera behind each eyepiece is and how it is turned, and the goggle in its cradle. Millimetres and radians, in the board's axes
        far = BOARD["distance"] + n(3)
        self.turned = [Rotation.from_rotvec(n(0.02, 3)) for _ in EYES]
        self.stood = [np.array([x, 0, -far]) + [15, -10, 0] + n(0.3, 3) for x in (-align.SETUP["stand"]["apart"] / 2, align.SETUP["stand"]["apart"] / 2)]
        self.sits, self.at = Rotation.from_rotvec(n(0.015, 3)), sum(self.stood) / 2 + n(0.7, 3)
        self.swims = [s + n(0.7, 2) for s in np.zeros((2, 2))]                  # mm by which a small camera stands beside the eyepiece's axis
        self.small = [(1 + n(0.01), n(20, 2) * size[0] / FULL[0], n(0.02), n(0.01), n(0.0007, 2)) for _ in EYES]                    # of each small camera: scale, middle, bends, askew
        self.sensitive = [1, 1 + n(0.05)]
        tilt = n(0.005)                                                         # the stand isn't quite level with the board
        self.stood = [p + [0, p[0] * tilt, 0] for p in self.stood]
        for q in self.eyepieces:
            q.focus = n(0.3)                                                    # dioptres from infinity, where the rings are set by counting turns from their stop

    @staticmethod
    def _off_centre(rng, size):
        a, b, c, d = rng.normal(0, size, 4)
        return np.array([[0, 0, a, b, c, 0, 0, 0, 0, 0], [0, 0, d, a, b, 0, 0, 0, 0, 0]])

    # -- how far everything appears from where it is --
    def errors(self, data, off):
        """With these data in it, degrees to the right and down on a grid of directions: each eye's picture, and the heat against it. And how far the
        right eye sees the cross and the line of signs from where the left one sees them. off: where they stand on the screens."""
        x, y = np.meshgrid(np.arange(-34, 35, 2.0), np.arange(-23, 24, 2.0))
        self.optics.read(data.whole, data.skip, blue=data.blue)
        seen = np.hypot(x, y) < 34.5                                            # and by both cameras: a long lens doesn't reach as far up and down
        for e in (0, 1):
            _, v = self.optics.camera(e, x, y)
            seen &= (v > 0) & (v < self.optics.rows - 1)
        x, y = x[seen], y[seen]
        light, heat = [], []
        for e in (0, 1):
            shown = lambda ax, ay: np.stack(self.eyepieces[e].sees(*self._design(ax, ay)), -1)
            light.append(shown(*data.camera_sees(e, *self.optics.camera(e, x, y))) - np.stack([x, y], -1))
            u, v = self.optics.thermal(e, x, y)
            ax, ay = data.thermal_sees(u, v, e)
            beside = shown(ax + data.near(e), ay) - np.stack([x, y], -1) - light[e]
            heat.append(beside[(u > 20) & (u < data.core.cols - 20) & (v > 20) & (v < data.core.rows - 20)])
        line = float(g.radius_of(signs.DOWN + 0.4, "green", data.eyepiece))
        seen = [[self.eyepieces[e].sees(g.SCR_COLS / 2 + x, g.SCR_ROWS / 2 + down + y) for e, (x, y) in enumerate(o)] for o, down in zip(off, (0, line))]
        return light, heat, np.array([np.subtract(right, left) for left, right in seen])

    def _design(self, ax, ay):
        a = np.hypot(ax, ay)
        k = g.radius_of(a, "green", self.optics.eyepiece) / np.maximum(a, 1e-6)
        return ax * k + (g.SCR_COLS - 1) / 2, ay * k + (g.SCR_ROWS - 1) / 2

    # -- photographs --
    def _before(self, at, directions):
        """Where on the board one looks from a place in these directions: millimetres."""
        behind = 0
        for _ in range(3):
            t = (behind - at[2]) / directions[..., 2]
            x, y = at[0] + directions[..., 0] * t, at[1] + directions[..., 1] * t
            behind = Board.BOWS * (np.clip(x, -1000, 1000) / 975) ** 2
        return x, y

    def _from(self, lens, ax, ay):
        """The same for one of the goggle's lenses. Directions are two angles against the goggle."""
        v = align.vectors(np.stack([ax, ay], -1))
        return self._before(self.at + self.sits.apply(self.lenses[lens]), self.sits.apply(v.reshape(-1, 3)).reshape(v.shape))

    def raw(self, eye, data, rng):
        """A picture of a low-light camera by day, black level 200."""
        self.optics.read(data.whole, data.skip, blue=data.blue)
        u, v = np.arange(-g.CAM_SIDE, g.CAM_COLS + g.CAM_SIDE), np.arange(-1, self.optics.rows + 1)
        light = self.board.light(*smoothly(lambda u, v: self._from(EYES[eye], *self.optics.camera_sees(eye, u, v)), u, v))
        light = ndimage.gaussian_filter(light, self.blur) * 3000
        return np.clip(np.rint(light + grain(rng, light.shape) * np.sqrt(light / 9 + 4) + 200), 0, 4095)

    def warm(self, rng):
        u, v = np.meshgrid(np.arange(self.optics.core.cols), np.arange(self.optics.core.rows))
        t = ndimage.gaussian_filter(self.board.warmth(*self._from("core", *self.optics.thermal_sees(u, v))), 1.3)
        return np.rint(t + rng.normal(0, 1.5, t.shape)).astype(np.uint16)

    def screen(self, eye, data, off, what, where, rng):
        """What the FPGA shows with these data. where: path.places."""
        camera = path.corrected(self.raw(eye, data, rng)) if what == "light" else None
        heat = self.warm(np.random.default_rng(self.seed))                      # the same picture for both eyes
        layer = path.heat_layer(data, eye, path.spread(heat, heat)) if what == "heat" else np.zeros((data.rows // 2, g.CAM_COLS // 2), np.float32)
        sign = signs.picture(), signs.registers(*off, cross=what == "cross", light=60, eyepiece=data.eyepiece)
        return path.draw(where, camera, layer, "heat-only" if what == "heat" else "low-light", eye, sign, data.bright[eye], data.skip, data.blue, data.eyepiece)

    def _looks(self, eye, x, y):
        """The direction of a photograph's pixels, in the board's axes."""
        scale, middle, bends, more, askew = self.small[eye]
        x, y = ((q - n / 2 - m) / align.per_radian(self.size[0]) / scale for q, n, m in zip((x, y), self.size, middle))
        r = x * x + y * y
        k = 1 + bends * r + more * r * r
        v = np.stack([x * k + 2 * askew[0] * x * y + askew[1] * (r + 2 * x * x), y * k + 2 * askew[1] * x * y + askew[0] * (r + 2 * y * y), np.ones_like(x)], -1)
        return self.turned[eye].apply((v / np.linalg.norm(v, axis=-1, keepdims=True)).reshape(-1, 3)).reshape(v.shape)

    def _through(self, eye, x, y, colour):
        """The pixel of the screen that a photograph's pixel shows. It isn't quite the one that an eye would see there, because the camera stands a little beside the eyepiece's middle."""
        v = self._looks(eye, x, y)
        a = align.angles(self.sits.inv().apply(v.reshape(-1, 3))).reshape(*v.shape[:2], 2)
        beside, far = self.swims[eye], np.hypot(a[..., 0], a[..., 1])
        out = a / np.maximum(far, 1e-6)[..., None]
        along, across = (np.interp(far, np.arange(len(q)) * 4, q) for q in SWIM)
        a = a - beside * (across + PER_DIOPTRE * self.eyepieces[eye].focus)[..., None] - out * ((out @ beside) * (along - across))[..., None]
        return self.eyepieces[eye].pixel(a[..., 0], a[..., 1], colour)

    def photograph(self, eye, what, data=None, off=None, where=None):
        """One photograph, 0 to 255. bare and after: without the goggle."""
        rng = np.random.default_rng([self.seed, eye, sum(map(ord, what))])
        cols, rows = (np.arange(n) for n in self.size)
        if what in ("bare", "after"):
            if eye not in self.alone:
                self.alone[eye] = self.board.light(*smoothly(lambda x, y: self._before(self.stood[eye], self._looks(eye, x, y)), cols, rows))
            light, full = np.stack([self.alone[eye] * k for k in (1.1, 1, 0.8)], -1), 0.6
        else:
            screen, lens = self.screen(eye, data, off, what, where, rng), self.eyepieces[eye]
            glows, wide = ((np.arange(4096) / 4080) ** 2.2 * lens.bright).astype(np.float32), float(g.radius_of(1.0, "green", lens.kind)) / np.radians(align.per_radian(self.size[0]))
            light = [ndimage.map_coordinates(ndimage.gaussian_filter(glows[(screen[..., c] * 16).astype(int)], wide / 12 ** 0.5),              # each pixel gathers light over its width
                                             smoothly(lambda x, y: self._through(eye, x, y, colour)[::-1], cols, rows), order=1, cval=0) for c, colour in enumerate(g.COLOURS)]
            veils = [ndimage.gaussian_filter(np.pad(q[::16, ::16], ((0, 1), (0, 1)), "edge"), 8) for q in light]          # light that goes astray in the lens
            light, full = np.stack(light, -1) + 0.03 * np.stack(smoothly(lambda x, y: veils, cols, rows), -1), {"light": 0.45, "heat": 1.0, "cross": 0.05}[what]
        far, = smoothly(lambda x, y: [np.hypot(x - self.size[0] / 2, y - self.size[1] / 2) / align.per_radian(self.size[0])], cols, rows)
        light *= ((1 + far * far) ** -1.5 / full)[..., None] * self.sensitive[eye]                  # the corners get less
        for c, soft in enumerate((1.2, 0.9, 1.2)):                              # it has more green pixels than red and blue ones
            light[..., c] = ndimage.gaussian_filter(light[..., c], soft)
        gain, added = 4 if what == "cross" else 1, FULL[0] / self.size[0]
        light += grain(rng, light.shape) * np.sqrt(np.maximum(light, 0) / 4000 * gain + 1e-6 * gain ** 2) / added
        return CODE[(np.clip(light, 0, 1) * 65535).astype(np.uint16)]

    def sees(self, data, eye, x, y, mode):
        """What the wearer sees with one eye of the boar and the deer in gateware/sim/scene.py, in directions x, y."""
        self.optics.read(data.whole, data.skip, blue=data.blue)
        u, v = np.arange(-g.CAM_SIDE, g.CAM_COLS + g.CAM_SIDE), np.arange(-1, data.rows + 1)
        light = scene.light(*smoothly(lambda u, v: self.optics.camera_sees(eye, u, v), u, v)) * 6
        raw = np.clip(np.rint(light + grain(np.random.default_rng(eye), light.shape) * np.sqrt(light + 20) + 200), 0, 4095)
        warm = scene.heat(*self.optics.thermal_sees(*np.meshgrid(np.arange(data.core.cols), np.arange(data.core.rows))))
        warm = np.round(warm + np.random.default_rng(1).normal(0, 1.5, warm.shape)).astype(np.uint16)
        screen = path.draw(path.places(data, eye), path.corrected(raw), path.heat_layer(data, eye, path.spread(warm, warm), mode == "outline"), mode, eye, None, data.bright[eye], data.skip, data.blue, data.eyepiece)
        px = [self.eyepieces[eye].pixel(x, y, c) for c in g.COLOURS]
        return np.stack([ndimage.map_coordinates(screen[..., c], [q, p], order=1) for c, (p, q) in enumerate(px)], -1) * self.eyepieces[eye].bright ** (1 / 2.2)


CODE = np.rint(255 * np.array([v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in np.arange(65536) / 65535])).astype(np.uint8)


def save(picture, folder, name):
    from PIL import Image
    Image.fromarray(picture).save(folder / f"{name}.jpg", quality=92)


def rms(v):
    return round(float(np.sqrt(np.mean(np.square(v)))), 3)


def two(v):
    return [rms(v), round(float(np.abs(v).max()), 3)]


def errors(built, data, off):
    """Degrees, root of the mean square and most: what the wearer has to live with."""
    light, heat, seen = built.errors(data, off)
    both = light[1] - light[0]
    return {"eyes_up_and_down": two(both[:, 1]), "eyes_sideways": two(both[:, 0]), "things": two(np.hypot(*np.concatenate(light).T)), "heat": two(np.hypot(*np.concatenate(heat).T)),
            "signs": two(seen)}


def unmeasured(folder, lens, *more):
    """The data files of a goggle that nobody has measured yet: all sits straight, both lenses are as this one's data sheet says, and the signs stand in the middle.
    more: names of files that hold what else is different."""
    folder.mkdir(parents=True, exist_ok=True)
    first, files = folder / "data-0.toml", [ROOT / "firmware/tools" / f for f in ("goggle.toml", *more)]
    straight = g.Unit(0, (0, 0), 0, (0, 0), 100.0, g.lens(*g.LENSES[lens]), eyepiece=calibration.read(files)["eyepieces"]["kind"])
    first.write_text(calibration.written(straight) + "\n[signs]\noff = [[0, 0], [0, 0]]\nline_off = [[0, 0], [0, 0]]\n")
    return [*files, first]


def in_it(files):
    """What firmware/tools/calibration.py makes of them: the goggle's data, and where the cross and the line stand."""
    t = calibration.read(files)
    return calibration.optics(t), (t["signs"]["off"], t["signs"]["line_off"])


def corrected(folder, files):
    """align.py as one would run it. The files with its own, what it says, and whether that is good."""
    out = folder / f"data-{len(files) - 1}.toml"
    with contextlib.redirect_stdout(io.StringIO()) as said:
        good = align.main([str(v) for v in (folder, "--goggle", *files, "--out", out)])
    return [*files, out], said.getvalue().splitlines()[:-1], good


def rounds(name, seed, lens, first, times, warmer, size, *more):
    """Photographs of one goggle, its data corrected by them, and again."""
    folder = WORK / name.replace(" ", "-")
    files = unmeasured(folder, first, *more)
    data, off = in_it(files)
    built = Built(seed, lens, warmer, size, data.core, data.eyepiece)
    rows = lambda data: {"read": data.rows, "shown": len(data.shown)}
    out, kept = {"lens": lens, "rows": [rows(data)], "off": [errors(built, data, off)], "photographs": []}, [data]
    for e in (0, 1):
        for what in ("bare", "after"):
            save(built.photograph(e, what), folder, f"{EYES[e]}-{what}")
    for _ in range(times):
        for e in (0, 1):
            where = path.places(data, e)
            for what in ("light", "heat", "cross"):
                save(built.photograph(e, what, data, off, where), folder, f"{EYES[e]}-{what}")
        files, said, good = corrected(folder, files)
        out["photographs"].append({"say": said, "good": good})
        data, off = in_it(files)
        out["memory"] = round(float(tables.choose(data)[data.whole, data.skip]), 2)
        out["off"].append(errors(built, data, off))
        out["rows"].append(rows(data))
        kept.append(data)
    out["signs_moved"] = off
    return out, kept


def one_eye(name):
    """A goggle for one eye, from the left eye's photographs of a goggle that was corrected once: how far things and heat are off then."""
    folder = WORK / "one-eye"
    seed, lens, first, _, warmer, size, *more = GOGGLES[name]
    files = unmeasured(folder, first, *more)
    for f in (WORK / name.replace(" ", "-")).glob("left-*.jpg"):
        (folder / f.name).unlink(missing_ok=True)
        (folder / f.name).symlink_to(f)
    data, _ = in_it(files)
    light, heat, _ = Built(seed, lens, warmer, size, data.core, data.eyepiece).errors(*in_it(corrected(folder, files)[0]))
    return {"things": two(np.hypot(*light[0].T)), "heat": two(np.hypot(*heat[0].T))}


WRONG = {"The goggle's lens turns its picture round, and nobody turned it back": ("left-light", lambda p: p[::-1, ::-1]),
         "The small camera stands on its head": ("left-bare", lambda p: p[::-1, ::-1]),
         "The small camera was knocked by a tenth of a degree": ("right-after", lambda p: np.roll(p, 2, 1)),
         "A hand before the goggle's lens": ("right-light", lambda p: p * (np.arange(p.shape[1]) < p.shape[1] / 3)[None, :, None]),
         "The cross wasn't switched on": ("left-cross", lambda p: np.random.default_rng(1).integers(0, 3, p.shape, np.uint8)),
         "Left and right were mixed up": (None, None)}


def refused(n, what):
    """What align.py says to the first goggle's photographs when one of them is wrong."""
    from PIL import Image
    first, folder, (name, change) = WORK / "1", WORK / f"wrong-{n}", WRONG[what]
    files = unmeasured(folder, GOGGLES["1"][2])
    for f in first.glob("*.jpg"):
        side, kind = f.name.split("-")
        to = folder / (f.name if name else f"{EYES[1 - EYES.index(side)]}-{kind}")
        to.unlink(missing_ok=True)
        if f.stem != name:
            to.symlink_to(f)
    if name:
        save(change(np.asarray(Image.open(first / f"{name}.jpg"))).astype(np.uint8), folder, name)
    try:
        corrected(folder, files)
        return "nothing"
    except SystemExit as e:
        return str(e)


def pictures(built, before, after):
    """The photographs of the first goggle's left eye; and a boar and a deer as the wearer of another one sees them, before and after."""
    from PIL import Image, ImageDraw, ImageFont
    PICTURES.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default(24)
    titles = {"bare": "The board alone", "light": "Through the goggle: low light", "heat": "Heat alone", "cross": "The cross, lenses covered"}
    sheet = Image.new("RGB", (1828, 1036), (255, 255, 255))
    for i, (what, title) in enumerate(titles.items()):
        part = Image.open(WORK / f"1/left-{what}.jpg").resize((1152, 648), Image.LANCZOS).crop((120, 68, 120 + 912, 68 + 512))
        ImageDraw.Draw(part).text((14, 500), title, font=font, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), anchor="ls")
        sheet.paste(part, (i % 2 * 916, i // 2 * 524))
    sheet.save(PICTURES / "photographs.jpg", quality=88)
    n = 36
    x, y = np.meshgrid((np.arange(24 * n) + 0.5) / n - 12.5, (np.arange(13 * n) + 0.5) / n - 4)
    sheet = Image.new("RGB", (2 * 24 * n + 4, 2 * 13 * n + 4), (255, 255, 255))
    for i, data in enumerate((before, after)):
        for e in (0, 1):
            part = Image.fromarray(np.clip(built.sees(data, e, x, y, "outline"), 0, 255).astype(np.uint8))
            d = ImageDraw.Draw(part)
            cx, cy = (scene.BOAR[0][0] + 12.5) * n, (scene.BOAR[0][1] + 4) * n
            d.line((cx, 0, cx, part.height), fill=(110, 190, 255))
            d.line((0, cy, part.width, cy), fill=(110, 190, 255))
            d.text((14, part.height - 14), f"{('Before', 'After')[i]}, {EYES[e]} eye", font=font, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), anchor="ls")
            sheet.paste(part, (e * (24 * n + 4), i * (13 * n + 4)))
    sheet.save(PICTURES / "before-after.jpg", quality=88)


def stamp():
    h = hashlib.sha256()
    for f in [HERE / "align.py", HERE / "sim.py", HERE / "board.toml", *sorted((ROOT / "gateware/model").glob("*.py")), *sorted((ROOT / "gateware/model").glob("lens*.json")), ROOT / "gateware/regs/registers.csv", ROOT / "gateware/sim/scene.py",
              ROOT / "firmware/tools/calibration.py"]:
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


# For each: its seed, its lenses, those that its first data are for, how often it is corrected, by how many degrees its board is warmer than the room
# (evenly, by a hair dryer, hardly, colder), how large its photographs are, and where it says what else is different
GOGGLES = {"1": (1, "long", "long", 2, (3, 4), HALF), "2": (2, "long", "long", 1, (3, 20), FULL), "3": (3, "long", "long", 1, (1, 1), HALF),
           "4": (4, "short", "short", 1, (-2, -2), HALF), "5": (5, "short", "short", 1, (3, 4), HALF), "6": (6, "long", "long", 1, (3, 4), HALF),
           "data for the other lens": (7, "short", "long", 2, (3, 4), HALF), "the bench's core": (8, "long", "long", 1, (3, 4), HALF, "bench.toml")}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.check:
        sys.exit(0 if json.loads(RESULT.read_text())["design"] == stamp() else "calibration/results.json is older than the programs: run calibration/sim.py")
    result = {"about": "Results of calibration/sim.py. Degrees, root of the mean square and the most", "design": stamp(), "goggles": {}}
    with cf.ProcessPoolExecutor(4) as pool:
        jobs = {k: pool.submit(rounds, k, *v) for k, v in sorted(GOGGLES.items(), key=lambda q: -q[1][3])}             # the long ones first
        jobs["1"].result()
        wrong = {k: pool.submit(refused, n, k) for n, k in enumerate(WRONG)}
        drawn = pool.submit(pictures, Built(*GOGGLES["3"][:2]), *jobs["3"].result()[1][:2])
        jobs["the bench's core"].result()
        alone = pool.submit(one_eye, "the bench's core")
        result["goggles"] = {k: jobs[k].result()[0] for k in GOGGLES}
        result["wrong_photographs"] = {k: j.result() for k, j in wrong.items()}
        result["goggle_for_one_eye"] = alone.result()
        drawn.result()
    first = [r["off"][:2] for k, r in result["goggles"].items() if k.isdigit()]
    result["all"] = {k: {when: [min(o[i][k][0] for o in first), max(o[i][k][0] for o in first), max(o[i][k][1] for o in first)] for i, when in enumerate(("before", "after"))} for k in first[0][0]}
    RESULT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=1, ensure_ascii=False))
    last = {k: r["off"][-1] for k, r in result["goggles"].items()}
    # In hundredths of a degree. For the signs align.py aims at 0.05, which disturbed nobody in the test that the page names, while 0.1 did. But it can't see by how much the stand itself is off
    aims = {"eyes_up_and_down": align.UPRIGHT, "eyes_sideways": align.SIDEWAYS, "heat": align.HEAT, "signs": 0.07}
    bad = [f"{k}: {what} {o[what][0]}° off" for k, o in last.items() for what, most in aims.items() if round(o[what][0], 2) > most]
    bad += [f"{k}: the program calls it {'good' if q['good'] else 'too much'}" for k, r in result["goggles"].items() for i, q in enumerate(r["photographs"]) if q["good"] != (r["off"][i]["eyes_up_and_down"][0] <= align.UPRIGHT)]
    bad += [f"{k}: not noticed" for k, v in result["wrong_photographs"].items() if v == "nothing"]
    bad += [f"one eye: {k} {v[0]}° off" for k, v in result["goggle_for_one_eye"].items() if v[0] > align.HEAT]
    sys.exit("\n".join(bad) or 0)


if __name__ == "__main__":
    main()

"""What a camera sees at night from a head that never holds still, picture after picture, and what the motion sensor makes of it.

Light is counted in electrons per pixel of the 2 x 2 picture and per picture, and arrives one by one: that is the noise. The camera reads
its rows one after the other, each at the end of its exposure, so a turning head bends the picture as well as blurring it. While the head
holds still it may expose for the time of two or four pictures: `plan` says for how many, picture by picture, and 0 where it sends nothing.
"""
import pathlib

import numpy as np

import calm
import goggle as g
import scene

WORK = pathlib.Path(__file__).resolve().parent / "work_run"
PICTURE = g.FRAME / g.CLOCK     # s
PAUSE = 0.04 * PICTURE          # between one exposure and the next
EXPOSURE = PICTURE - PAUSE
READ_NOISE = 1.4                # electrons: 0.7 in each of four pixels (ZWO's figure for a camera with this sensor)
STEPS = 16                      # of the camera's 12 bits for one electron
BLACK = 200
GROUND = 33.0                   # brightness of the ground in scene.light
HEADS = {                       # wobble in degrees per second (yaw, pitch, roll) with its frequencies, and a steady turn
    "standing": ((1.0, 1.0, 0.5), ((0.4, 1.1, 2.3), (0.5, 1.3, 2.9), (0.3, 0.9, 2.1)), 0.0),
    "turning": ((1.0, 1.0, 0.5), ((0.4, 1.1, 2.3), (0.5, 1.3, 2.9), (0.3, 0.9, 2.1)), 10.0),
    "walking": ((8.0, 8.0, 4.0), ((0.9, 1.8), (1.9, 3.8), (0.9, 1.9)), 0.0)}
WIDE, HIGH, FINE = 68.0, 33.0, 44            # the scene is drawn once, so many degrees each way and points per degree
BOAR = 3.0                                   # degrees per second that the boar walks to the right


class Head:
    """Where the head points at a time, in degrees: right, down and turned clockwise."""

    def __init__(self, kind, seed=5):
        rng = np.random.default_rng(seed)
        self.fine = np.arange(-1, 3, 1 / 2000)
        speeds, tones, self.turn = HEADS[kind]
        self.angle = []
        for rms, f in zip(speeds, tones):
            a = sum(np.sin(2 * np.pi * h * self.fine + p) / h for h, p in zip(f, rng.uniform(0, 2 * np.pi, len(f))))
            self.angle.append(a * rms / np.gradient(a, self.fine).std())

    def at(self, t, scale=1.0, drift=0.0):
        """scale and drift are the motion sensor's errors: a share, and degrees per second."""
        a = [np.interp(t, self.fine, a) * scale + drift * t for a in self.angle]
        return np.stack([a[0] + self.turn * t * scale, a[1], a[2]], -1)


def world(x, y, head):
    """Direction in the world of a direction seen from the head, both as two angles from straight ahead."""
    yaw, pitch, roll = np.moveaxis(np.radians(head), -1, 0)
    a = np.radians(np.hypot(x, y))
    s = np.sinc(a / np.pi)
    v = np.radians(x) * s, np.radians(y) * s, np.cos(a)
    v = np.cos(roll) * v[0] - np.sin(roll) * v[1], np.sin(roll) * v[0] + np.cos(roll) * v[1], v[2]
    v = v[0], np.cos(pitch) * v[1] + np.sin(pitch) * v[2], np.cos(pitch) * v[2] - np.sin(pitch) * v[1]
    v = np.cos(yaw) * v[0] + np.sin(yaw) * v[2], v[1], np.cos(yaw) * v[2] - np.sin(yaw) * v[0]
    r = np.hypot(v[0], v[1])
    k = np.degrees(np.where(r > 1e-9, np.arctan2(r, v[2]) / np.maximum(r, 1e-12), 1.0))
    return v[0] * k, v[1] * k


class Night:
    """`level` electrons from the ground in an ordinary exposure, for the camera of one eye."""

    def __init__(self, level, head, unit, eye=0, seed=3, plan=lambda n: 1):
        self.level, self.head, self.unit, self.eye, self.plan = level, Head(head), unit, eye, plan
        self.rng = np.random.default_rng([seed, eye])
        self.left_over = np.zeros((*calm.TILES, 2))
        self.rows, self.row = unit.rows // 2 + 2, 2 * unit.row / g.CLOCK        # of a night picture, and s from one to the next
        self.paint = [np.load(f, mmap_mode="r") for f in self.files()]

    @staticmethod
    def files():
        return [WORK / f"scene_{n}.npy" for n in ("still", "cover", "coat")]

    @classmethod
    def draw(cls):
        """Draws the scene once for all: without the boar, and the boar alone: how much it covers, and its own brightness."""
        x, y = np.meshgrid((np.arange(int(2 * WIDE * FINE)) + 0.5) / FINE - WIDE, (np.arange(int(2 * HIGH * FINE)) + 0.5) / FINE - HIGH)
        boar, scene.BOAR = scene.BOAR, [(200.0, 200.0, 0.1, 0.1)]
        still = np.concatenate([scene.light(x[i:i + 256], y[i:i + 256]) for i in range(0, len(x), 256)])
        scene.BOAR = boar
        for f, a in zip(cls.files(), (still, scene._soft(scene._animal(x, y, boar), 0.05), 9 + 7 * scene._noise(x, y, 0.12, 13))):
            np.save(f, (a if "cover" in f.name else a / GROUND).astype(np.float32))

    def directions(self, t, r, c):
        """Of the pixels in rows r and columns c, for heads at times t, in the world."""
        x, y = self.unit.camera_sees(self.eye, 2 * c + 0.5 - g.CAM_SIDE, 2 * r + 0.5 - 2)
        return world(x, y, self.head.at(t))

    def exposure(self, n):
        return max(self.plan(n), 1) * PICTURE - PAUSE

    def light(self, n, parts=4):
        """Electrons to be expected in every pixel of picture n, without the noise."""
        still, cover, coat = self.paint
        exposure = self.exposure(n)
        parts *= max(self.plan(n), 1)
        r, c = np.arange(0, self.rows + 32, 32), np.arange(0, calm.COLS + 32, 32)
        up = [np.maximum(1 - np.abs(np.arange(k)[:, None] - q) / 32, 0).astype(np.float32) for k, q in ((self.rows, r), (calm.COLS, c))]
        out = np.zeros((self.rows, calm.COLS), np.float32)
        for i in range(parts):
            t = n * PICTURE + r * self.row - exposure * (1 - (i + 0.5) / parts)
            u, v = (up[0] @ w.astype(np.float32) @ up[1].T for w in self.directions(t[:, None], r[:, None], c[None]))
            u, v = (u + WIDE) * FINE - 0.5, (v + HIGH) * FINE - 0.5
            assert min(u.min(), v.min()) >= 0 and u.max() < still.shape[1] - 1 and v.max() < still.shape[0] - 1, "the camera sees more than was drawn"
            part = _between(still, u, v)
            ahead = BOAR * (t[17] - EXPOSURE / 2) * FINE                    # near enough the same for every row of it
            x0, y0, wide, high = scene.BOAR[0]
            rows, cols = (np.nonzero(np.any(np.abs(w - at) < size * 1.8 * FINE, axis=a))[0] for w, at, size, a in
                          ((v, (y0 + HIGH) * FINE, high * 1.6, 1), (u, (x0 + WIDE) * FINE + ahead, wide, 0)))
            if len(rows) and len(cols):
                at = slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1)
                a = _between(cover, u[at] - ahead, v[at])
                part[at] += a * (_between(coat, u[at] - ahead, v[at]) - part[at])
            out += part / parts
        return out * self.level * (exposure / EXPOSURE)

    def picture(self, n, light=None):
        """The camera's 12 bits for picture n."""
        light = self.light(n) if light is None else light
        e = self.rng.poisson(light) + self.rng.standard_normal(light.shape, np.float32) * READ_NOISE
        return np.clip(np.rint(e * STEPS + BLACK), 0, 4095).astype(np.uint16)

    def shifts(self, n, scale=1.01, drift=0.1, late=0.0005):
        """What the microcontroller writes for picture n: where the middle of each tile stood in the picture before, by a motion sensor
        that measures 1 % too much, drifts by 0.1 degrees per second and is half a millisecond late. Whole pixels; what is left over
        counts for the next picture, so that nothing adds up. A picture stands for the middle of its exposure, and one that the camera
        doesn't send for the moment for which it would have, had it exposed as usual."""
        r = np.minimum(np.arange(calm.TILES[0]) * calm.TILE + calm.TILE / 2, self.rows - 1)[:, None]
        c = (np.arange(calm.TILES[1]) * calm.TILE + calm.TILE / 2 - 0.5)[None]
        here = 2 * c + 0.5 - g.CAM_SIDE, 2 * r + 0.5 - 2
        x, y = self.unit.camera_sees(self.eye, *here)
        now, then = (self.head.at(k * PICTURE + r * self.row - self.exposure(k) / 2 + late, scale, drift) for k in (n, n - 1))
        ax, ay = world(x, y, now)                                               # there the tile looks now ...
        u, v = x, y
        for _ in range(4):                                                      # ... and from where in the picture before did it come?
            bx, by = world(u, v, then)
            u, v = u + ax - bx, v + ay - by
        there = self.unit.camera(self.eye, u, v)
        move = np.stack(np.broadcast_arrays(there[1] - here[1], there[0] - here[0]), -1) / 2 + self.left_over
        whole = np.rint(move)
        self.left_over = move - whole
        whole[np.abs(whole).max(-1) > 127] = calm.NOWHERE
        return whole.astype(int)


def _between(a, u, v):
    """Between the four points of `a` round (u, v)."""
    iu, iv = np.clip(u.astype(np.int32), 0, a.shape[1] - 2), np.clip(v.astype(np.int32), 0, a.shape[0] - 2)
    fu, fv, at, a, w = u - iu, v - iv, iv * a.shape[1] + iu, a.ravel(), a.shape[1]
    above, below = (a.take(at + j) * (1 - fu) + a.take(at + j + 1) * fu for j in (0, w))
    return above * (1 - fv) + below * fv

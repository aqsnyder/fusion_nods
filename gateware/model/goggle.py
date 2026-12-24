"""The goggle's geometry in numbers: how a direction in front of the wearer lands in a camera, in the thermal core and on a screen.

Directions are two angles in degrees, right and down, measured from straight ahead: a point 30 degrees off in any direction is 30 away.
Pictures count from 0, columns to the right and rows downwards, whole numbers at the middle of a pixel.
"""
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent

CLOCK = 148.5e6                 # Hz, of the whole path
FRAME = 2_475_000               # clocks, 60 Hz
CAM_COLS, CAM_ROWS = 3200, 2160 # kept of the camera's 3840 x 2160
CAM_ALL = 3840
CAM_ROW = 1100                  # clocks: 2250 rows in a frame
CAM_FIRST = 24                  # rows from the sync to the row above the picture (assumed; the sensor's data sheet needs an agreement)
SCR_COLS, SCR_ROWS = 2560, 1760
THM_COLS, THM_ROWS = 640, 512
THM_LINE = 750 / 27e6           # s, a row of the thermal core: 750 clocks of 27 MHz (Boson+ data sheet, revision 114)
THM_BLANK = 88                  # rows between its pictures
PITCH, MM_PER_DEG = 0.0029, 0.1278      # the camera's pixels and its lens, mechanical/optics/figures.py
CAM_K = MM_PER_DEG / PITCH      # camera pixels per degree, 44.07
THM_K = 640 / 50                # thermal pixels per degree: 50 degrees across, catalogue figure of the lens
FIELD = 36.0                    # degrees from the axis that the eyepiece shows
STRAIGHT = np.zeros((2, 10))    # a lens that draws as the design says
COLOURS = ("red", "green", "blue")

_lens = np.array(json.loads((HERE / "lens.json").read_text())["rows"])
_fine = np.linspace(0, 52, 5201)


def _curve(column):
    """Screen pixels from the axis for each angle, smooth, and carried on beyond what was traced."""
    a, r = _lens[:, 0], _lens[:, column]
    fit = np.polynomial.Polynomial.fit(np.r_[-a[::-1], a], np.r_[-r[::-1], r], 11)
    inside = np.interp(_fine, a, r - fit(a)) * (_fine <= a[-1]) + fit(np.minimum(_fine, a[-1]))
    step = max(fit.deriv()(a[-1]), 24.0)
    return np.where(_fine <= a[-1], inside, inside[np.searchsorted(_fine, a[-1])] + (_fine - a[-1]) * step)


CURVE = {c: _curve(i + 1) for i, c in enumerate(COLOURS)}


def angle_of(radius, colour):
    """Degrees from the axis at which the eye sees a screen pixel so far from the middle."""
    return np.interp(radius, CURVE[colour], _fine)


def radius_of(angle, colour):
    return np.interp(angle, _fine, CURVE[colour])


def powers(x, y):
    """What a bend is made of, first for right, then for down: x, y, their squares and cubes, and x or y times the fourth power of the
    angle. The angles are counted in fields, and beyond 40 degrees they grow no more."""
    k = np.minimum(1, 40 / np.maximum(np.hypot(x, y), 1e-9)) / FIELD
    x, y = x * k, y * k
    same, far = [x, y, x * x, x * y, y * y, x**3, x * x * y, x * y * y, y**3], (x * x + y * y)**2
    return np.stack([*same, x * far]), np.stack([*same, y * far])


class Unit:
    """One goggle as it was built: how far each part is off. Angles in degrees, right, down and turned clockwise. What is given once for the
    thermal core holds for both eyes.

    cam_bend, thm_bend: for each eye what the lens draws differently from the design besides, in degrees: ten numbers for right and ten for
    down, for the powers above. fringe: for each eye how much further out than by the design red and then blue are seen, as shares: in the
    middle, and what comes to it at 36 degrees. bright: what each screen is dimmed to, so that the two are alike."""

    def __init__(self, cam_turn=(0.4, -0.3), cam_off=((0.15, -0.10), (-0.20, 0.12)), thm_turn=0.6, thm_off=(0.30, -0.25), distance=100.0,
                 cam_bend=STRAIGHT, thm_bend=STRAIGHT, fringe=((0, 0), (0, 0)), bright=(1, 1)):
        self.distance = distance
        self.cam_turn, self.thm_turn, self.bright = (np.broadcast_to(np.asarray(v, float), 2) for v in (cam_turn, thm_turn, bright))
        self.cam_off, self.thm_off = (np.broadcast_to(np.asarray(v, float), (2, 2)) for v in (cam_off, thm_off))
        self.cam_bend, self.thm_bend = (np.broadcast_to(np.asarray(v, float), (2, 2, 10)) for v in (cam_bend, thm_bend))
        self.fringe = np.broadcast_to(np.asarray(fringe, float), (2, 2, 2))

    @staticmethod
    def _turn(x, y, deg):
        c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
        return c * x - s * y, s * x + c * y

    def _drawn(self, x, y, off, turn, bend):
        """Where a lens draws a direction, in degrees from the middle of its picture."""
        x, y = self._turn(x - off[0], y - off[1], turn)
        if not bend.any():
            return x, y
        right, down = powers(x, y)
        return x + np.tensordot(bend[0], right, 1), y + np.tensordot(bend[1], down, 1)

    def _seen(self, u, v, off, turn, bend):
        """The other way round."""
        x, y = u, v
        for _ in range(12 if bend.any() else 0):
            right, down = powers(x, y)
            x, y = u - np.tensordot(bend[0], right, 1), v - np.tensordot(bend[1], down, 1)
        x, y = self._turn(x, y, -turn)
        return x + off[0], y + off[1]

    def camera(self, eye, ax, ay):
        """Kept column and row at which a camera sees a direction. eye 0 is the left one."""
        x, y = self._drawn(ax, ay, self.cam_off[eye], self.cam_turn[eye], self.cam_bend[eye])
        return CAM_K * x + (CAM_COLS - 1) / 2, CAM_K * y + (CAM_ROWS - 1) / 2

    def camera_sees(self, eye, u, v):
        return self._seen((u - (CAM_COLS - 1) / 2) / CAM_K, (v - (CAM_ROWS - 1) / 2) / CAM_K, self.cam_off[eye], self.cam_turn[eye], self.cam_bend[eye])

    def near(self, eye, distance=None):
        """Degrees by which an eye's camera sees a thing further to the right than the core does: that stands between the cameras, 31 mm from each."""
        return np.degrees(0.031 / (distance or self.distance)) * (1 if eye == 0 else -1)

    def thermal(self, eye, ax, ay, distance=None):
        """Thermal column and row of what an eye's camera sees in a direction."""
        x, y = self._drawn(ax - self.near(eye, distance), ay, self.thm_off[eye], self.thm_turn[eye], self.thm_bend[eye])
        return THM_K * x + (THM_COLS - 1) / 2, THM_K * y + (THM_ROWS - 1) / 2

    def thermal_sees(self, u, v, eye=0):
        return self._seen((u - (THM_COLS - 1) / 2) / THM_K, (v - (THM_ROWS - 1) / 2) / THM_K, self.thm_off[eye], self.thm_turn[eye], self.thm_bend[eye])

    def screen_sees(self, eye, x, y, colour):
        """Direction in which this goggle's wearer sees a screen pixel in one colour."""
        ax, ay = screen_sees(x, y, colour)
        if colour == "green" or not self.fringe[eye].any():
            return ax, ay
        middle, edge = self.fringe[eye][0 if colour == "red" else 1]
        k = 1 + middle + edge * np.minimum(np.hypot(ax, ay) / FIELD, 40 / FIELD)**2
        return ax * k, ay * k


def screen_sees(x, y, colour):
    """Direction in which the eye sees a screen pixel in one colour."""
    dx, dy = x - (SCR_COLS - 1) / 2, y - (SCR_ROWS - 1) / 2
    r = np.hypot(dx, dy)
    k = np.divide(angle_of(r, colour), r, out=np.full(np.shape(r), 1 / 37.4), where=r > 1e-6)
    return dx * k, dy * k

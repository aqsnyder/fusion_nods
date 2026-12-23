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


class Unit:
    """One goggle as it was built: how far each part is off. Angles in degrees, right, down and turned clockwise."""

    def __init__(self, cam_turn=(0.4, -0.3), cam_off=((0.15, -0.10), (-0.20, 0.12)), thm_turn=0.6, thm_off=(0.30, -0.25),
                 distance=100.0):
        self.cam_turn, self.cam_off = cam_turn, cam_off
        self.thm_turn, self.thm_off, self.distance = thm_turn, thm_off, distance

    @staticmethod
    def _turn(x, y, deg):
        c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
        return c * x - s * y, s * x + c * y

    def camera(self, eye, ax, ay):
        """Kept column and row at which a camera sees a direction. eye 0 is the left one."""
        x, y = self._turn(ax - self.cam_off[eye][0], ay - self.cam_off[eye][1], self.cam_turn[eye])
        return CAM_K * x + (CAM_COLS - 1) / 2, CAM_K * y + (CAM_ROWS - 1) / 2

    def camera_sees(self, eye, u, v):
        x, y = self._turn((u - (CAM_COLS - 1) / 2) / CAM_K, (v - (CAM_ROWS - 1) / 2) / CAM_K, -self.cam_turn[eye])
        return x + self.cam_off[eye][0], y + self.cam_off[eye][1]

    def thermal(self, eye, ax, ay, distance=None):
        """Thermal column and row of what an eye's camera sees in a direction. The core stands between the cameras, 31 mm from each."""
        near = np.degrees(0.031 / (distance or self.distance)) * (1 if eye == 0 else -1)
        x, y = self._turn(ax - near - self.thm_off[0], ay - self.thm_off[1], self.thm_turn)
        return THM_K * x + (THM_COLS - 1) / 2, THM_K * y + (THM_ROWS - 1) / 2

    def thermal_sees(self, u, v):
        x, y = self._turn((u - (THM_COLS - 1) / 2) / THM_K, (v - (THM_ROWS - 1) / 2) / THM_K, -self.thm_turn)
        return x + self.thm_off[0], y + self.thm_off[1]


def screen_sees(x, y, colour):
    """Direction in which the eye sees a screen pixel in one colour."""
    dx, dy = x - (SCR_COLS - 1) / 2, y - (SCR_ROWS - 1) / 2
    r = np.hypot(dx, dy)
    k = np.divide(angle_of(r, colour), r, out=np.full(np.shape(r), 1 / 37.4), where=r > 1e-6)
    return dx * k, dy * k

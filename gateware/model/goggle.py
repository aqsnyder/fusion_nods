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
CAM_COLS, CAM_ROWS = 3456, 2160 # kept of the camera's 3840 x 2160, all of its rows at most
CAM_ALL = 3840
CAM_SIDE = (CAM_ALL - CAM_COLS) // 2                            # columns that are left out on either side
CAM_WHOLE, CAM_PAUSE = 2250, 90 # rows in a frame when it reads as fast as it can, and of them at least the pause between two pictures
PULSES = 25                     # of the lights in a frame
CAM_FIRST = 38                  # rows from the cameras' sync to their first one with pixels, by day and at night (the IMX585's data sheet, pages 36 and 38)
CAM_UNSTEADY = 8                # pictures after a camera's start that aren't steady yet (page 44)
SCR_COLS, SCR_ROWS = 2560, 1760 # of the screen's 2560 x 2560, at most
SCR_PAUSE = 24                  # empty rows between two of its pictures, at least
SCR_LINES = SCR_ROWS + SCR_PAUSE        # rows in a frame with the empty ones, at most: the links are reckoned for that
PITCH, MM_PER_DEG = 0.0029, 0.1278      # the camera's pixels, and the even scale from which it is counted how its lens draws
CAM_K = MM_PER_DEG / PITCH      # camera pixels per degree on that scale, 44.07
FIELD = 36.0                    # degrees from the axis that the eyepiece shows
STRAIGHT = np.zeros((2, 10))    # a lens that draws by that scale
COLOURS = ("red", "green", "blue")

# What lens.py has traced: our own eyepiece, and the one that can be bought. The latter's design isn't public. In its place stands one of ours to its maker's figures,
# until the first has been measured (Q-119)
EYEPIECES = {"custom": "lens.json", "ready-made": "lens-ready.json"}
_fine = np.linspace(0, 52, 5201)


def _curve(a, r):
    """Screen pixels from the axis for each angle, smooth, and carried on beyond what was traced."""
    fit = np.polynomial.Polynomial.fit(np.r_[-a[::-1], a], np.r_[-r[::-1], r], 11)
    inside = np.interp(_fine, a, r - fit(a)) * (_fine <= a[-1]) + fit(np.minimum(_fine, a[-1]))
    step = max(fit.deriv()(a[-1]), 24.0)
    return np.where(_fine <= a[-1], inside, inside[np.searchsorted(_fine, a[-1])] + (_fine - a[-1]) * step)


CURVE = {(e, c): _curve(rows[:, 0], rows[:, i + 1]) for e, f in EYEPIECES.items() for rows in [np.array(json.loads((HERE / f).read_text())["rows"])] for i, c in enumerate(COLOURS)}


class Core:
    """A thermal core with its lens, by FLIR's data sheets. line: clocks of 27 MHz in a row. blank: empty rows between two pictures, and wait: seconds
    from its sync until these begin. focal: millimetres of the lens. across: degrees that it shows from side to side. That is more than a lens would
    show that keeps lines straight, because it draws shorter towards the edge."""

    def __init__(self, cols, rows, line, blank, wait, focal, across):
        self.cols, self.rows, self.blank, self.wait, self.focal, self.across = cols, rows, blank, wait, focal, across
        self.line = line / 27e6                                                 # s
        self.first = wait + blank * self.line                                   # s from its sync to its first pixel
        self.k = np.radians(focal / 0.012)                                      # pixels per degree in the middle: they are 12 um wide
        straight = np.degrees(np.tan(np.radians(_fine))) * self.k
        shorter = 1 - cols / 2 / np.interp(across / 2, _fine, straight)         # at the left and right edge
        self.curve = straight * (1 - shorter * (_fine / (across / 2))**2)       # pixels from the axis for each angle
        assert abs(shorter) < 0.2 and (np.diff(self.curve) > 0).all(), f"a lens of {focal} mm doesn't show {across} degrees"


# What each of them has with any lens. The goggle's own, its smaller sister, and the older one that stands in for it on the bench
CORES = {"Boson+ 640": (640, 512, 750, 88, 0.006), "Boson+ 320": (320, 256, 1500, 44, 0.006), "Boson 320": (320, 256, 1500, 44, 0.024)}
CORE = Core(*CORES["Boson+ 640"], 9.2, 49.9)


def angle_of(radius, colour, eyepiece="custom"):
    """Degrees from the axis at which the eye sees a screen pixel so far from the middle."""
    return np.interp(radius, CURVE[eyepiece, colour], _fine)


def radius_of(angle, colour, eyepiece="custom"):
    return np.interp(angle, _fine, CURVE[eyepiece, colour])


def powers(x, y):
    """What a bend is made of, first for right, then for down: x, y, their squares and cubes, and x or y times the fourth power of the
    angle. The angles are counted in fields, and beyond 40 degrees they grow no more."""
    k = np.minimum(1, 40 / np.maximum(np.hypot(x, y), 1e-9)) / FIELD
    x, y = x * k, y * k
    same, far = [x, y, x * x, x * y, y * y, x**3, x * x * y, x * y * y, y**3], (x * x + y * y)**2
    return np.stack([*same, x * far]), np.stack([*same, y * far])


def lens(focal, square, fourth=0.0):
    """The bend of a camera lens of `focal` mm. One that keeps straight lines straight draws an angle a at focal x tan(a). This one draws it
    1 + square x (a / 36)^2 + fourth x (a / 36)^4 times as far from the middle."""
    a = np.linspace(1, 40, 40)
    off = focal / PITCH * np.tan(np.radians(a)) * (1 + square * (a / FIELD)**2 + fourth * (a / FIELD)**4) / CAM_K - a
    first, third, fifth = np.linalg.lstsq(np.stack([(a / FIELD)**i for i in (1, 3, 5)], 1), off, rcond=None)[0]
    return np.array([[first, 0, 0, 0, 0, third, 0, third, 0, fifth], [0, first, 0, 0, 0, 0, third, 0, third, fifth]])


# The two lenses that are tried in the low-light cameras, by their maker's data sheets (../../mechanical/optics/lens.py): sold as "6 mm" and as "4 mm"
LENSES = {"long": (8.45, -0.336, 0.116), "short": (5.1, -0.174, 0.0015)}


class Unit:
    """One goggle as it was built: how far each part is off. Angles in degrees, right, down and turned clockwise. What is given once for the
    thermal core holds for both eyes.

    cam_bend, thm_bend: for each eye what the lens draws differently from the design besides, in degrees: ten numbers for right and ten for
    down, for the powers above. fringe: for each eye how much further out than by the design red and then blue are seen, as shares: in the
    middle, and what comes to it at 36 degrees. bright: what each screen is dimmed to, so that the two are alike.

    whole: how many rows of a camera the time of a frame holds. The FPGA keeps only the newest rows, so the cameras have to read what the screens
    show at the pace at which they show it. With a lens that draws small that is fewer rows, each of them read more slowly.

    skip: how many rows the screens leave out above, and as many below, a multiple of 8. A lens that draws large shows less of the view than the
    screens can, and then these would run ahead of the cameras. pause: how many empty rows they have between two pictures.

    blue: how many degrees from the middle the blue light ends. The eyepiece draws it furthest out, so its edge needs the most rows of the camera. Where the
    FPGA's memory is short, it ends a little before the rest.

    core: the thermal core and its lens. eyepiece: one of EYEPIECES."""

    def __init__(self, cam_turn=(0.4, -0.3), cam_off=((0.15, -0.10), (-0.20, 0.12)), thm_turn=0.6, thm_off=(0.30, -0.25), distance=100.0, cam_bend=lens(*LENSES["long"]),
                 thm_bend=STRAIGHT, fringe=((0, 0), (0, 0)), bright=(1, 1), whole=CAM_WHOLE, skip=64, pause=35, blue=FIELD, core=CORE, eyepiece="custom"):
        self.distance, self.core, self.eyepiece = distance, core, eyepiece
        self.read(whole, skip, pause, blue)
        self.cam_turn, self.thm_turn, self.bright = (np.broadcast_to(np.asarray(v, float), 2) for v in (cam_turn, thm_turn, bright))
        self.cam_off, self.thm_off = (np.broadcast_to(np.asarray(v, float), (2, 2)) for v in (cam_off, thm_off))
        self.cam_bend, self.thm_bend = (np.broadcast_to(np.asarray(v, float), (2, 2, 10)) for v in (cam_bend, thm_bend))
        self.fringe = np.broadcast_to(np.asarray(fringe, float), (2, 2, 2))

    def read(self, whole, skip, pause=SCR_PAUSE, blue=FIELD):
        assert whole % (2 * PULSES) == 0, "the lights' pulses must each last a whole number of rows, and the camera counts its exposure in pairs of them"
        self.whole, self.rows = whole, min((whole - CAM_PAUSE) // 16 * 16, CAM_ROWS)
        self.row = 2 * -(-FRAME // (2 * whole))                                 # clocks; the camera counts in pairs of them
        self.frame = whole * self.row                                           # never shorter than FRAME: the thermal core couldn't keep up
        self.skip, self.pause, self.blue = skip, pause, blue
        self.shown = np.arange(skip, SCR_ROWS - skip)                           # the screens' rows
        assert skip % 8 == 0 and pause >= SCR_PAUSE and len(self.shown) + pause <= SCR_LINES
        self.scr_row = self.frame // (len(self.shown) + pause)                  # clocks

    def margin(self, half=False):
        """What a camera sends before the picture besides the one row above it that the FPGA wants: rows, and groups of four columns on the left. If it
        reads a window, that has two rows more than the picture above and below. half: it adds 2 x 2 pixels."""
        if self.rows < CAM_ROWS:
            return (0, 0) if half else (1, 0)
        return (5, 1) if half else (11, 2)

    def first(self, half=False):
        """Rows from the cameras' sync to the row above the picture. With 2 x 2 pixels each row that they send takes two."""
        return CAM_FIRST + self.margin(half)[0] * (2 if half else 1)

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
        return CAM_K * x + (CAM_COLS - 1) / 2, CAM_K * y + (self.rows - 1) / 2

    def camera_sees(self, eye, u, v):
        return self._seen((u - (CAM_COLS - 1) / 2) / CAM_K, (v - (self.rows - 1) / 2) / CAM_K, self.cam_off[eye], self.cam_turn[eye], self.cam_bend[eye])

    def near(self, eye, distance=None):
        """Degrees by which an eye's camera sees a thing further to the right than the core does: that stands between the cameras, 31 mm from each."""
        return np.degrees(0.031 / (distance or self.distance)) * (1 if eye == 0 else -1)

    def thermal(self, eye, ax, ay, distance=None):
        """Thermal column and row of what an eye's camera sees in a direction."""
        x, y = self._drawn(ax - self.near(eye, distance), ay, self.thm_off[eye], self.thm_turn[eye], self.thm_bend[eye])
        a = np.hypot(x, y)
        k = np.divide(np.interp(a, _fine, self.core.curve), a, out=np.full(np.shape(a), self.core.k), where=a > 1e-6)
        return k * x + (self.core.cols - 1) / 2, k * y + (self.core.rows - 1) / 2

    def thermal_sees(self, u, v, eye=0):
        x, y = u - (self.core.cols - 1) / 2, v - (self.core.rows - 1) / 2
        r = np.hypot(x, y)
        k = np.divide(np.interp(r, self.core.curve, _fine), r, out=np.full(np.shape(r), 1 / self.core.k), where=r > 1e-6)
        return self._seen(x * k, y * k, self.thm_off[eye], self.thm_turn[eye], self.thm_bend[eye])

    def screen_sees(self, eye, x, y, colour):
        """Direction in which this goggle's wearer sees a screen pixel in one colour."""
        ax, ay = screen_sees(x, y, colour, self.eyepiece)
        if colour == "green" or not self.fringe[eye].any():
            return ax, ay
        middle, edge = self.fringe[eye][0 if colour == "red" else 1]
        k = 1 + middle + edge * np.minimum(np.hypot(ax, ay) / FIELD, 40 / FIELD)**2
        return ax * k, ay * k


# Unit() has the long lens. This is a goggle to try everything with that differs from one to the next: it has two of the short ones that aren't quite alike, the
# left one off centre, a thermal lens that is 1 % longer than listed, and a right screen that is brighter
OTHER = Unit((-0.5, 0.35), ((-0.20, 0.15), (0.10, -0.20)), -0.4, (-0.25, 0.30), 100.0,
             (lens(5.14, -0.165, 0.0015) + np.reshape([0, 0, 0.1, 0, 0.1, *[0] * 8, 0.1, *[0] * 6], (2, 10)), lens(5.07, -0.18, 0.0015)), np.eye(2, 10) * 0.36,
             bright=(1, 0.93), whole=1550, skip=0, pause=SCR_PAUSE)
# The bench's core behind the same cameras, with a lens so long, and turned so, that this takes every row that the FPGA can keep. Its screens are seen through the eyepiece that can be
# bought: beside such lenses the cameras then read fewer rows and the screens leave out some as well
BENCH = Unit(OTHER.cam_turn, OTHER.cam_off, -1, (0.6, -0.8), OTHER.distance, OTHER.cam_bend, bright=OTHER.bright, whole=1650, skip=72, pause=SCR_PAUSE,
             core=Core(*CORES["Boson 320"], 16, 13.8), eyepiece="ready-made")


def screen_sees(x, y, colour, eyepiece="custom"):
    """Direction in which the eye sees a screen pixel in one colour."""
    dx, dy = x - (SCR_COLS - 1) / 2, y - (SCR_ROWS - 1) / 2
    r = np.hypot(dx, dy)
    k = np.divide(angle_of(r, colour, eyepiece), r, out=np.full(np.shape(r), 1 / 37.4), where=r > 1e-6)
    return dx * k, dy * k

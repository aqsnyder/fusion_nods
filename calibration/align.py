#!/usr/bin/env python3
"""Measures a finished goggle by photographs through its eyepieces, and corrects its data: so that each eye sees everything where it is, both eyes see it
at the same place, and the heat lies on what is warm.

    python3 calibration/align.py PHOTOS [--goggle firmware/tools/goggle.toml aligned.toml] [--out aligned.toml]

PHOTOS is a folder with five photographs for each eye, of a board with dots, taken by two small cameras that stand where the eyes go:

    left-bare     the board without the goggle. After this the cameras must not move, nor their focus
    left-light    through the goggle, set to NO HEAT
    left-heat     through the goggle, set to THERMAL
    left-cross    the cross and the line that the setting HEAT ACROSS shows, with the goggle's lenses covered
    left-after    the board without the goggle once more. It shows whether the cameras have moved

and right-bare and so on, as .jpg or .png. Both eyes' photographs of one kind are exposed alike. Board, stand and photographs are described in
docs/calibration.md, their sizes are in board.toml.

--goggle is the data that the goggle had in it when the photographs were taken. What comes out goes the same way as the last of these files:
firmware/tools/calibration.py makes the goggle's calibration from them. Then take the photographs again: the program says what is left.

How it works. The first photograph tells where on a photograph each direction lies, so a photograph through the goggle tells in which direction
each dot appears. Where it should appear follows from where the goggle's lenses are. The goggle's old data say which pixel of its camera was shown
in the one direction; that pixel belongs in the other. This is right but for the product of two errors, and those go when it is done once more.
"""
import argparse
import pathlib
import sys
import tomllib

import numpy as np
from scipy import ndimage, optimize, signal
from scipy.spatial.transform import Rotation

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT / "gateware/model"), str(ROOT / "firmware/tools")]
import calibration  # noqa: E402
import goggle as g  # noqa: E402
import signs  # noqa: E402
import tables  # noqa: E402

EYES = "left", "right"
SETUP = tomllib.loads((HERE / "board.toml").read_text())
BLUR = 0.6                      # degrees by which a dot reaches further than it is large, because the goggle is focused on what is far away
STAYS = 0.03                    # degrees by which a small camera may have moved while the goggle was put in and taken out
MIXED = 2.7                     # degrees. The core sits beside each camera, so with the eyes mixed up the heat lies this far to the right for the left eye, and to the left for the right one
LIGHT = np.array([v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in np.arange(256) / 255], np.float32)       # what a photograph's numbers mean
# What is good enough, in degrees: docs/requirements.md, DSP-6 and REG-1
UPRIGHT, SIDEWAYS, HEAT, SIGNS = 0.1, 0.15, 0.1, 0.05


class Unclear(Exception):
    """A photograph that doesn't show what it should."""


def angles(v):
    """Vectors to the right, down and ahead as two angles in degrees, counted as in gateware/model/goggle.py."""
    r = np.hypot(v[..., 0], v[..., 1])
    k = np.degrees(np.arctan2(r, v[..., 2])) / np.maximum(r, 1e-12)
    return np.stack([v[..., 0] * k, v[..., 1] * k], -1)


def vectors(a):
    r = np.radians(np.hypot(a[..., 0], a[..., 1]))
    k = np.radians(np.sinc(r / np.pi))
    return np.stack([a[..., 0] * k, a[..., 1] * k, np.cos(r)], -1)


def pixels(a, eyepiece):
    """Degrees to the right and down from the middle of a screen, as its pixels."""
    r = np.hypot(*a)
    return np.array(a, float) * g.radius_of(r, "green", eyepiece) / max(r, 1e-9)


def degrees(px, eyepiece):
    r = np.hypot(*px)
    return np.array(px, float) * g.angle_of(r, "green", eyepiece) / max(r, 1e-9)


# ---- what is on a photograph ----
def photograph(folder, name):
    """Red, green and blue as light, 0 to 1."""
    from PIL import Image, ImageOps
    for kind in (".jpg", ".png"):
        if (folder / (name + kind)).exists():
            return LIGHT[np.asarray(ImageOps.exif_transpose(Image.open(folder / (name + kind))).convert("RGB"))]
    raise Unclear(f"{folder} has no {name}.jpg")


def spots(picture, across):
    """Round things that are brighter than what is round them, about `across` pixels wide: column, row, area. The middle is that of the shape, not of
    the brightness, because metal doesn't shine evenly."""
    if across > 40:                                                             # four pixels at a time are exact enough, and quicker
        h, w = (n // 2 for n in picture.shape)
        return spots(picture[:2 * h, :2 * w].reshape(h, 2, w, 2).mean((1, 3)), across / 2) * [2, 2, 4] + [0.5, 0.5, 0]
    fine = ndimage.gaussian_filter(picture, across / 14)
    wide = 2 * int(1.5 * across) + 1
    low = ndimage.maximum_filter(ndimage.minimum_filter(fine, wide), wide)
    high = ndimage.maximum_filter(fine, 2 * int(0.9 * across) + 1)
    stands = high - low
    inside, n = ndimage.label(fine > low + stands / 2 + 0.1 * np.quantile(stands, 0.9))
    out, one = [], np.pi / 4 * across ** 2
    for k, at in enumerate(ndimage.find_objects(inside), 1):
        h, w = (s.stop - s.start for s in at)
        cut_off = any(s.start == 0 or s.stop == size for s, size in zip(at, fine.shape))
        if cut_off or not 0.4 * across < min(h, w) <= max(h, w) < 3 * across or max(h, w) > 1.8 * min(h, w):
            continue
        r = int(0.35 * max(h, w)) + 2
        box = tuple(slice(max(s.start - r, 0), min(s.stop + r, size)) for s, size in zip(at, fine.shape))
        mine, px = inside[box] == k, fine[box]
        area = mine.sum()
        if not 0.15 * one < area < 7 * one or area < 0.6 * h * w:
            continue
        near = ndimage.binary_dilation(mine, iterations=r)
        top, floor = np.median(px[ndimage.binary_erosion(mine, iterations=max(1, int(0.12 * min(h, w)))) | (px >= px[mine].max())]), np.median(px[near & ~mine])
        share = np.clip(2 * (px - floor) / (top - floor) - 0.5, 0, 1) * ndimage.binary_dilation(mine, iterations=max(1, r // 2))
        y, x = np.mgrid[box]
        out.append(((share * x).sum() / share.sum(), (share * y).sum() / share.sum(), share.sum()))
    return np.array(out).reshape(-1, 3)


def numbered(found, name):
    """Which spot is which dot: the big ones mark the middle, the next to its right and the next above it. From there on from one to the next."""
    if len(found) < 12:
        raise Unclear(f"{name}: only {len(found)} dots to be seen")
    at = found[:, :2]
    apart = np.linalg.norm(at[:, None] - at[None], axis=-1)
    near = np.argsort(apart, 1)[:, 1:9]
    step = np.median(apart[np.arange(len(at)), near[:, 1]])
    big = np.nonzero(found[:, 2] > 1.65 * np.median(found[near, 2], 1))[0]
    best = None
    for c in big:
        for r in big:
            for u in big:
                if len({c, r, u}) < 3:
                    continue
                a, b = at[r] - at[c], at[u] - at[c]
                la, lb = np.hypot(*a), np.hypot(*b)
                if max(la, lb) < 1.5 * step and abs(a @ b) < 0.35 * la * lb and abs(a[0]) > abs(a[1]) and abs(b[1]) > abs(b[0]):
                    miss = abs(la / lb - 1) + abs(a @ b) / la / lb
                    best = min(best or (9,), (miss, c, r, u))
    if not best:
        raise Unclear(f"{name}: the three big dots are not to be found")
    _, c, r, u = best
    if at[r][0] < at[c][0] or at[u][1] > at[c][1]:
        raise Unclear(f"{name}: the picture is " + " and ".join(["mirrored"] * bool(at[r][0] < at[c][0]) + ["upside down"] * bool(at[u][1] > at[c][1])) +
                      {"bare": ". Turn the small camera round", "light": ". Change turn_columns_round or turn_rows_round in goggle.toml"}.get(name.split("-")[1], ""))
    place, taken, grew = {(0, 0): c, (1, 0): r, (0, -1): u}, {c, r, u}, True
    cols, rows = SETUP["board"]["columns"] // 2, SETUP["board"]["rows"] // 2
    while grew:
        grew = False
        for (i, j), k in list(place.items()):
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                to = i + di, j + dj
                if to in place or abs(to[0]) > cols or abs(to[1]) > rows:
                    continue
                known = [(p, q) for p, q in place if (p + di, q + dj) in place or (p - di, q - dj) in place]
                if (i - di, j - dj) in place:
                    go = at[k] - at[place[i - di, j - dj]]
                elif known:                                                     # the step beside it
                    p, q = min(known, key=lambda n: (n[0] - i) ** 2 + (n[1] - j) ** 2)
                    go = at[place[p + di, q + dj]] - at[place[p, q]] if (p + di, q + dj) in place else at[place[p, q]] - at[place[p - di, q - dj]]
                else:
                    continue
                far = np.linalg.norm(at - at[k] - go, axis=1)
                n = int(np.argmin(far))
                if far[n] < 0.3 * np.hypot(*go) and n not in taken:
                    place[to] = n
                    taken.add(n)
                    grew = True
    return {to: at[n] for to, n in place.items()}


def per_radian(cols):
    """Pixels of a photograph, in its middle, if its lens kept straight lines straight."""
    return cols / 2 / np.tan(np.radians(SETUP["camera"]["across"] / 2))


def across(cols):
    """About how many pixels a dot is wide."""
    return per_radian(cols) * SETUP["board"]["dot"] / SETUP["board"]["distance"]


def dots(picture, name):
    return numbered(spots(picture, across(picture.shape[1])), name)


def warm_dots(picture, name):
    """The dots are colder or warmer than the board, by what the room is like."""
    tried = []
    for way in (picture, picture.max() - picture):
        try:
            tried.append(dots(way, name))
        except Unclear as e:
            why = e
    if not tried:
        raise why
    return max(tried, key=len)


def colours(photo, where, size):
    """The middle of each dot in red and in blue, as a distance from its middle in green."""
    out = {}
    for to, (x, y) in where.items():
        r = int(1.3 * size)
        y0, x0 = max(int(y) - r, 0), max(int(x) - r, 0)
        part = photo[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1]
        mid = []
        for c in range(3):
            px = ndimage.gaussian_filter(part[..., c], size / 14)
            rows, cols = np.ogrid[:px.shape[0], :px.shape[1]]
            far = np.hypot(rows + y0 - y, cols + x0 - x)
            top, floor = np.median(px[far < 0.3 * size]), np.median(px[(far > 0.9 * size) & (far < 1.25 * size)])
            share = np.clip(2 * (px - floor) / (top - floor) - 0.5, 0, 1) * (far < 0.95 * size)
            mid.append(((share * (cols + x0)).sum() / share.sum(), (share * (rows + y0)).sum() / share.sum()))
        out[to] = np.array([np.subtract(mid[0], mid[1]), np.subtract(mid[2], mid[1])])
    return out


def likest(picture, drawn):
    """Where in a picture it looks most like `drawn`: column and row of that part's upper left corner, and how like it is, 1 at most."""
    part = lambda a, b: signal.correlate(a.astype(float), b.astype(float), "valid", "fft")
    ones, drawn = np.ones(drawn.shape), drawn - drawn.mean()
    power = part(picture ** 2, ones) - part(picture, ones) ** 2 / drawn.size
    like = part(picture, drawn) / np.sqrt(np.maximum(power, 1e-9 * drawn.size) * (drawn ** 2).sum())
    y, x = (int(np.clip(i, 1, n - 2)) for i, n in zip(np.unravel_index(np.argmax(like), like.shape), like.shape))
    top = lambda a, b, c: np.clip((a - c) / min(a - 2 * b + c, -1e-9) / 2, -1, 1)        # of a parabola through three neighbours. b is the largest
    return np.array([x + top(*like[y, x - 1:x + 2]), y + top(*like[y - 1:y + 2, x])]), like.max()


def green(photo):
    """The signs are green. What stands round them is grey."""
    return photo[..., 1] - (photo[..., 0] + photo[..., 2]) / 2


def cross(photo, name, eyepiece="custom"):
    """The middle of the cross."""
    h, w = photo.shape[:2]
    degree = np.radians(per_radian(w))
    y0, x0, r = h // 2, w // 2, int(6 * degree)
    row, col, rows, cols = signs.CROSS
    drawn = (signs.picture()[row:row + rows, col:col + rows] > 1).astype(np.float32)
    zoom = degree / float(g.radius_of(1.0, "green", eyepiece))
    drawn = ndimage.zoom(ndimage.gaussian_filter(drawn, 1.5 / zoom), zoom, order=1)        # blurred first, or a small photograph would lose its thin lines
    corner, like = likest(green(photo[y0 - r:y0 + r, x0 - r:x0 + r]), drawn)
    if not like >= 0.7:
        raise Unclear(f"{name}: no cross to be seen")
    return corner + [x0 - r, y0 - r] + (np.array(drawn.shape[::-1]) - 1) / 2


# ---- the small cameras ----
class Bench:
    """How the two small cameras draw and how they stood, from the photographs of the board alone. The board's axes: to the right, down and away from the
    cameras, from its middle dot. What describes a camera: pixels per radian, three bends, the middle, two numbers for a lens that sits askew, and how it
    was turned. Then for both the place midway between them. That one is hard to tell, because a camera further to the right that is turned a little to the
    left sees nearly the same if its lens may sit anywhere. It hardly matters either, for what is wrong with it is the same with the goggle and without."""

    ONE = 11                                        # numbers for each camera
    BESIDE, ASKEW, LOOSE = 0.01, 0.001, 100         # what costs as much as one pixel: the middle so far off, as a share of the photograph's width; a lens so askew; mm that the place is off

    def __init__(self, bare, size):
        """bare: for each eye, or for one alone, the dots' places on the photograph. size: columns and rows of the photograph."""
        b, self.eyes = SETUP["board"], list(bare)
        self.far = b["distance"]
        index = {e: np.array(sorted(d)) for e, d in bare.items()}
        px = {e: np.array([bare[e][tuple(i)] for i in n]) for e, n in index.items()}
        spots = {e: np.c_[n * b["pitch"], np.zeros(len(n))] for e, n in index.items()}
        k, start = per_radian(size[0]), []
        for d in bare.values():
            aim = (d[0, 0] - np.array(size) / 2) / k
            start += [k, 1 / 3, 2 / 15, 17 / 315, size[0] / 2, size[1] / 2, 0, 0, aim[1], -aim[0], 0]
        scale = np.r_[np.tile([k / 10, 0.1, 0.1, 0.1, 20, 20, 0.001, 0.001, 0.05, 0.05, 0.05], len(bare)), 50, 50]

        def misses(p):
            return np.concatenate([(self._draws(p, e, spots[e] - self._place(p, e)) - px[e]).ravel() for e in bare])

        def costs(p):
            each = p[:-2].reshape(-1, self.ONE)
            return np.r_[misses(p), ((each[:, 4:6] / size - 0.5) * [1, size[1] / size[0]] / self.BESIDE).ravel(), each[:, 6:8].ravel() / self.ASKEW, p[-2:] / self.LOOSE]
        self.fit = optimize.least_squares(costs, [*start, 0, 0], x_scale=scale, loss="soft_l1", f_scale=0.3).x
        self.pixels_off = float(np.sqrt(np.mean(misses(self.fit) ** 2)))
        self.dots = {e: dict(zip(map(tuple, n), self._on_board(e, px[e]))) for e, n in index.items()}             # where they really are

    def _place(self, p, eye):
        return np.array([p[-2] + (-0.5, 0.5)[eye] * SETUP["stand"]["apart"], p[-1], -self.far])

    def _camera(self, p, eye):
        """The numbers for its lens, and how it was turned."""
        p = p[self.ONE * self.eyes.index(eye):][:self.ONE]
        return p[:8], Rotation.from_rotvec(p[8:])

    @staticmethod
    def _askew(p, a):
        """What a lens that sits askew moves, radians."""
        x, y = a.T
        r = x * x + y * y
        return np.c_[p[6] * (r + 2 * x * x) + 2 * p[7] * x * y, p[7] * (r + 2 * y * y) + 2 * p[6] * x * y]

    def _draws(self, p, eye, v):
        p, turn = self._camera(p, eye)
        a = np.radians(angles(turn.inv().apply(v)))
        r = (a * a).sum(1, keepdims=True)
        return p[4:6] + p[0] * (a * (1 + r * (p[1] + r * (p[2] + r * p[3]))) + self._askew(p, a))

    def draws(self, eye, v):
        """The place on a photograph of what lies in this direction, in the board's axes."""
        return self._draws(self.fit, eye, v)

    def looks(self, eye, px):
        """The direction, in the board's axes, of what is at this place on a photograph."""
        p, turn = self._camera(self.fit, eye)
        d, fine = (np.atleast_2d(px) - p[4:6]) / p[0], np.linspace(0, 1.2, 4801)
        a, r = np.zeros_like(d), fine * fine
        drawn = np.maximum.accumulate(fine * (1 + r * (p[1] + r * (p[2] + r * p[3]))))
        for _ in range(6):
            to = d - self._askew(p, a)
            r = np.hypot(*to.T)
            a = to * (np.interp(r, drawn, fine) / np.maximum(r, 1e-9))[:, None]
        return turn.apply(vectors(np.degrees(a)))

    def place(self, eye):
        return self._place(self.fit, eye)

    def _on_board(self, eye, px):
        v = self.looks(eye, px)
        return self.place(eye) + v * (self.far / v[:, 2:])


# ---- the goggle ----
def fitted(seen, drawn, off, turn, bend):
    """off, turn and bend of a lens that draws at `drawn` what lies in the directions `seen`, both in degrees: gateware/model/goggle.py. What the dots
    don't tell, because there are none at the very edge, stays as it was."""
    noise, free = 0.03, np.array([3, 3, 0.5, 0.5, 0.5, 2, 2, 2, 2, 1])           # degrees: how exact a dot is, and how far each number may well move
    off, turn, bend = np.array(off, float), float(turn), np.array(bend, float)
    was, trust = bend.copy(), np.ones(len(seen))
    was[0, 1] = was[1, 0] = (bend[0, 1] + bend[1, 0]) / 2                       # what turns belongs to `turn`
    for _ in range(12):
        x, y = g.Unit._turn(seen[:, 0] - off[0], seen[:, 1] - off[1], turn)
        shift, left = np.zeros(2), []
        for i, (part, powers) in enumerate(zip((x, y), g.powers(x, y))):
            a, b = np.c_[np.ones(len(x)), powers.T], drawn[:, i] - part
            shift[i], *bend[i] = fit = np.linalg.lstsq(np.r_[a * trust[:, None], np.c_[np.zeros(10), np.diag(noise / free)]], np.r_[b * trust, was[i] * noise / free], rcond=None)[0]
            left.append(a @ fit - b)
        left = np.hypot(*left)
        trust = np.minimum(1, 3 * np.maximum(np.median(left), noise / 3) / np.maximum(left, 1e-9))              # a dot that was measured wrongly shall not pull
        turn += np.degrees((bend[1, 0] - bend[0, 1]) / 2 / g.FIELD)
        off -= np.array(g.Unit._turn(*shift, -turn))
    bend[0, 1] = bend[1, 0] = (bend[0, 1] + bend[1, 0]) / 2
    return off, turn, bend


class Photographs:
    """All that the photographs tell, in directions: for each eye and dot where it should appear and where it does. A goggle for one eye has only that
    one's photographs."""

    def __init__(self, folder, unit, off, line_off):
        """off, line_off: by how many pixels the goggle's data move the cross and the line on each screen."""
        self.unit, size = unit, None
        self.high = float(-g.screen_sees((g.SCR_COLS - 1) / 2, float(unit.shown[0]), "green", unit.eyepiece)[1])               # degrees that the screens show above and below the middle
        self.line = float(g.angle_of(signs.LINE[3] / 2, "green", unit.eyepiece)), signs.DOWN, signs.DOWN + 1    # the line with the signs lies so far to either side, and from there to there below it

        def photo(e, what):
            nonlocal size
            p = photograph(folder, f"{EYES[e]}-{what}")
            if p.shape != (size := size or p.shape):
                raise Unclear("{0}-{1} has {3} x {2} pixels, but the photographs before it {5} x {4}".format(EYES[e], what, *p.shape[:2], *size[:2]))
            return p
        self.eyes = [e for e in (0, 1) if any(folder.glob(f"{EYES[e]}-*"))]
        if not self.eyes:
            raise Unclear(f"{folder} has no photographs that are called left-bare and so on")
        bare, shown = ({e: photo(e, what) for e in self.eyes} for what in ("bare", "cross"))
        rows, cols = bare[self.eyes[0]].shape[:2]
        self.size, self.bare = across(cols), {e: dots(p[..., 1], f"{EYES[e]}-bare") for e, p in bare.items()}
        for e in self.eyes:
            after = dots(photo(e, "after")[..., 1], f"{EYES[e]}-after")
            moved = np.hypot(*np.median([after[n] - p for n, p in self.bare[e].items() if n in after], 0)) / np.radians(per_radian(cols))
            if moved > STAYS:
                raise Unclear(f"The {EYES[e]} small camera has moved by {moved:.2f}° between {EYES[e]}-bare and {EYES[e]}-after. Take all photographs again")
        self.bench = Bench(self.bare, (cols, rows))
        middles = {e: self.bench.looks(e, cross(p, f"{EYES[e]}-cross", unit.eyepiece))[0] for e, p in shown.items()}
        self.goggle = Rotation.from_rotvec(np.cross([0, 0, 1], vectors(angles(sum(middles.values())))))         # it looks between where the two crosses are seen
        self.crosses = {e: angles(self.goggle.inv().apply(m)) for e, m in middles.items()}
        self.screens = {e: a - degrees(off[e], unit.eyepiece) for e, a in self.crosses.items()}                                # where the middle of each screen is seen
        self.signs = {e: a + degrees(line_off[e], unit.eyepiece) for e, a in self.screens.items()}              # and what self.line is counted from
        self.light, self.fringe, self.heat, self.lines, self.right_brighter = {}, {}, {}, {}, 1.0
        for e in self.eyes:
            self._low_light(e, bare[e], photo(e, "light"))
        heat = {e: photo(e, "heat").mean(-1) for e in self.eyes}
        warm = {e: warm_dots(p, f"{EYES[e]}-heat") for e, p in heat.items()}
        for e in self.eyes:
            self._warmth(e, warm[e])
        if len(self.eyes) == 2:
            beside = [np.median([v[0] for v in d.values()]) for d in self.errors()[1].values()]
            if beside[0] - beside[1] > MIXED:
                raise Unclear("The photographs called left seem to be the right eye's, and the other way round")
            self._line({e: green(p) for e, p in shown.items()})
            # One small camera may be more sensitive than the other. The board itself tells by how much
            self.right_brighter = self._right_brighter(heat, warm) / self._right_brighter({e: p.mean(-1) for e, p in bare.items()}, self.bare)

    def _right_brighter(self, photos, where):
        """How many times as bright the dots are on the right eye's photograph."""
        level = lambda e, n: np.median(photos[e][int(where[e][n][1]) - 2:, int(where[e][n][0]) - 2:][:5, :5])
        return float(np.median([level(1, n) / level(0, n) for n in where[0] if n in where[1] and n in self.heat[0] and n in self.heat[1]]))

    def _line(self, shown):
        """The direction in which each eye sees the middle of the line of signs. One photograph laid over the other tells how far they are apart."""
        step, spare = 0.025, 0.8                                                # degrees: between two samples, and how far the line may be from where it should be seen

        def view(e, more):
            x, y = (np.arange(a - more, b + more + step / 2, step) for a, b in ((-self.line[0] - 0.2, self.line[0] + 0.2), (self.line[1] - 0.3, self.line[2] + 0.3)))
            a = np.stack(np.meshgrid(x, y), -1) + self.signs[e]
            px = self.bench.draws(e, self.goggle.apply(vectors(a).reshape(-1, 3)))
            return ndimage.gaussian_filter(ndimage.map_coordinates(shown[e], px.T[::-1], order=1).reshape(a.shape[:2]), 0.05 / step)
        off, like = likest(view(1, spare), view(0, 0))
        if not like >= 0.7:
            raise Unclear("left-cross and right-cross don't show the same line of signs. Take both at the same time")
        self.lines = {e: self.signs[e] + [0, sum(self.line[1:]) / 2] + e * (off * step - spare) for e in (0, 1)}

    def _appears(self, eye, px):
        """The direction, seen from the goggle, of what is at this place on a photograph."""
        return angles(self.goggle.inv().apply(self.bench.looks(eye, px)))

    def _lies(self, eye, lens):
        """The direction of each dot from one of the goggle's lenses."""
        pupil = np.array([(-0.5, 0.5)[eye] * SETUP["stand"]["apart"], 0, 0])
        where = np.array(list(self.bench.dots[eye].values())) - self.bench.place(eye)
        return dict(zip(self.bench.dots[eye], angles(self.goggle.inv().apply(where) + pupil - SETUP["goggle"][lens])))

    def _whole(self, eye, a):
        """Is all of a dot to be seen, away from every edge and free of the signs? Else its middle is not where it seems."""
        (x, y), (right, down), half = a - self.screens[eye], a - self.signs[eye], np.degrees(SETUP["board"]["dot"] / 2 / SETUP["board"]["distance"]) + BLUR
        u, v = self.unit.camera(eye, x + np.array([half, -half, 0, 0]), y + np.array([0, 0, half, -half]))
        inside = min(u.min(), v.min(), g.CAM_COLS - 1 - u.max(), self.unit.rows - 1 - v.max()) > 0
        return inside and np.hypot(x, y) + half < g.FIELD and abs(y) + half < self.high and not (abs(right) < self.line[0] + half and self.line[1] - half < down < self.line[2] + half)

    def _low_light(self, e, bare, photo):
        found, lies = dots(photo[..., 1], f"{EYES[e]}-light"), self._lies(e, EYES[e])
        seen = {n: self._appears(e, p)[0] for n, p in found.items() if n in lies}
        self.light[e] = {n: (lies[n], a) for n, a in seen.items() if self._whole(e, a)}
        good = {n: found[n] for n in self.light[e]}
        apart, own = colours(photo, good, self.size), colours(bare, {n: self.bare[e][n] for n in good}, self.size)
        self.fringe[e] = {n: [self._appears(e, p + apart[n][c] - own[n][c])[0] for c in (0, 1)] for n, p in good.items()}

    def _warmth(self, e, found):
        lies, rim = self._lies(e, "core"), 10 + SETUP["board"]["dot"] / SETUP["board"]["distance"] * self.unit.core.focal / 0.012 / 2       # the core's picture fades out towards its edges
        self.heat[e] = {}
        for n, p in found.items():
            a = self._appears(e, p)[0]
            u, v = self.unit.thermal(e, *a - self.screens[e])
            if n in lies and self._whole(e, a) and rim < u < self.unit.core.cols - rim and rim < v < self.unit.core.rows - rim:
                self.heat[e][n] = lies[n] + [self.unit.near(e), 0], a                # as if it were as far away as the goggle is set to

    def errors(self):
        """How far things appear from where they are, for each eye; and the heat from what is warm. Degrees to the right and down, by dot."""
        light = {e: {n: a - t for n, (t, a) in d.items()} for e, d in self.light.items()}
        heat = {e: {n: a - t - light[e][n] for n, (t, a) in d.items() if n in light[e]} for e, d in self.heat.items()}
        return light, heat


def aligned(unit, photos):
    """The goggle's data as the photographs say that they should be."""
    new = g.Unit(unit.cam_turn, unit.cam_off, unit.thm_turn, unit.thm_off, unit.distance, unit.cam_bend, unit.thm_bend, unit.fringe, unit.bright, core=unit.core, eyepiece=unit.eyepiece)
    parts = "cam_turn", "cam_off", "cam_bend", "thm_turn", "thm_off", "thm_bend", "fringe", "bright"
    for name in parts:
        setattr(new, name, getattr(new, name).copy())
    straight = g.Unit(0, (0, 0), 0, (0, 0), cam_bend=g.STRAIGHT, whole=unit.whole, skip=unit.skip, pause=unit.pause, blue=unit.blue, core=unit.core)
    for e in photos.eyes:
        middle = photos.screens[e]                                              # all directions in the goggle's data are counted from there
        true, seen = (np.array([d[i] for d in photos.light[e].values()]) - middle for i in (0, 1))
        drawn = np.stack(straight.camera_sees(e, *unit.camera(e, *seen.T)), -1)
        new.cam_off[e], new.cam_turn[e], new.cam_bend[e] = fitted(true, drawn, unit.cam_off[e], unit.cam_turn[e], unit.cam_bend[e])
        true, seen = (np.array([d[i] for d in photos.heat[e].values()]) - middle for i in (0, 1))
        drawn = np.stack(straight.thermal_sees(*unit.thermal(e, *seen.T)), -1)
        new.thm_off[e], new.thm_turn[e], new.thm_bend[e] = fitted(true - [unit.near(e), 0], drawn, unit.thm_off[e], unit.thm_turn[e], unit.thm_bend[e])
        a = np.array([photos.light[e][n][1] for n in photos.fringe[e]]) - middle
        far = np.hypot(*a.T)
        for c in (0, 1):
            out = np.array([p[c] for p in photos.fringe[e].values()]) - middle
            more = ((out - a) * a).sum(1) / far ** 2                            # further out than green, as a share
            new.fringe[e][c] += np.linalg.lstsq(np.c_[far, far * (far / g.FIELD) ** 2], more * far, rcond=None)[0]
    new.bright *= np.array([1, 1 / photos.right_brighter]) ** (1 / 2.2)
    new.bright /= new.bright.max()
    for name in parts:
        setattr(new, name, np.round(getattr(new, name), 6))
    return new


def moved(off, line_off, photos):
    """Where the cross and the line have to stand on each screen, so that both eyes see them at one place. They can only move by whole pixels, so the
    right one also makes up for what the left one was rounded by."""
    if len(photos.eyes) < 2:
        return off, line_off

    def to(old, wanted, seen):
        left, right = (old[e] + pixels(wanted, photos.unit.eyepiece) - pixels(seen[e], photos.unit.eyepiece) for e in (0, 1))
        return [np.rint(v).astype(int).tolist() for v in (left, right + np.rint(left) - left)]
    return to(off, np.zeros(2), photos.crosses), to(line_off, (photos.lines[0] + photos.lines[1]) / 2, photos.lines)


def about(unit, eyes=(0, 1)):
    """How crooked the goggle is, and whether the FPGA has room for it."""
    share = tables.choose(unit)[unit.whole, unit.skip]
    focal = {e: np.ptp(unit.camera(e, unit.cam_off[e][0] + np.array([-1, 1]), unit.cam_off[e][1])[0]) * np.degrees(0.5) * g.PITCH for e in eyes}
    lines = [f"  {EYES[e]} camera against its screen: turned by {unit.cam_turn[e]:+.1f}°, looks {unit.cam_off[e][0]:+.1f}° to the right and {unit.cam_off[e][1]:+.1f}° down, "
             f"draws like a lens of {focal[e]:.2f} mm" for e in eyes]
    lines += [f"  The picture will reach {tables.shows(unit):.1f}° up and down, and the FPGA needs {share:.0%} of its memory for it" +
              ("" if share <= 1 else ". THAT IS TOO MUCH: turn the cameras straight, or take two lenses that draw equally large")]
    return "\n".join(lines), share <= 1


def report(photos):
    """What the photographs show, in words. And whether it is good enough."""
    (light, heat), lines, good = photos.errors(), [], True

    def say(what, degrees, most=None):
        nonlocal good
        rms, top = float(np.sqrt(np.mean(np.square(degrees)))), float(np.abs(degrees).max())
        ok = most is None or rms <= most
        good &= ok
        lines.append(f"  {what:36s} {rms:6.3f}° root mean square, at most {top:6.3f}°" + ("" if most is None else f"   {'good' if ok else 'TOO MUCH: ' + str(most) + '° would be good'}"))
    lines.append(f"The small cameras: {photos.bench.pixels_off:.1f} pixels off their best fit. Dots: " +
                 ", ".join(f"{EYES[e]} {len(photos.light[e])} and {len(photos.heat[e])} in the heat" for e in photos.eyes))
    if len(photos.eyes) == 2:
        both = np.array([light[1][n] - light[0][n] for n in light[0] if n in light[1]])
        say("between the eyes, up and down", both[:, 1], UPRIGHT)
        say("between the eyes, sideways", both[:, 0], SIDEWAYS)
        say("signs, between the eyes", np.concatenate([d[1] - d[0] for d in (photos.crosses, photos.lines)]), SIGNS)
    for e in photos.eyes:
        say(f"{EYES[e]}: things from where they are", np.hypot(*np.array(list(light[e].values())).T), None if len(photos.eyes) == 2 else SIDEWAYS)
        say(f"{EYES[e]}: heat from what is warm", np.hypot(*np.array(list(heat[e].values())).T), HEAT)
    if len(photos.eyes) == 2:
        lines.append(f"  the right eye's picture is {photos.right_brighter:.2f} times as bright as the left one's")
    return "\n".join(lines), good


def main(arguments=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("photos", type=pathlib.Path)
    p.add_argument("--goggle", type=pathlib.Path, nargs="+", default=[ROOT / "firmware/tools/goggle.toml"])
    p.add_argument("--out", type=pathlib.Path, default=pathlib.Path("aligned.toml"))
    a = p.parse_args(arguments)
    data = calibration.read(a.goggle)
    unit = calibration.optics(data)
    try:
        photos = Photographs(a.photos, unit, data["signs"]["off"], data["signs"]["line_off"])
    except Unclear as e:
        sys.exit(str(e))
    said, good = report(photos)
    print(said)
    new = aligned(unit, photos)
    said, fits = about(new, photos.eyes)
    print(said)
    if not fits:
        sys.exit(1)
    off, line_off = moved(data["signs"]["off"], data["signs"]["line_off"], photos)
    a.out.write_text(f"# Made by calibration/align.py from the photographs in {a.photos.name}\n\n{calibration.written(new)}\n[signs]\noff = {off}\nline_off = {line_off}\n")
    print(f"{a.out}: what the goggle needs to get better" + (". It is good as it is" if good else ", then photograph it again"))
    return good


if __name__ == "__main__":
    main()

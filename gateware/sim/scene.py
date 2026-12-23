"""A made-up night: a field, a fence, trees, stars, a boar in the open and a deer that only its warmth gives away. It says how bright
and how warm each direction is, so that both cameras, the thermal core and the check all look at the same thing.
"""
import numpy as np


def _noise(x, y, size, seed):
    """Smooth random numbers from 0 to 1 that change over `size` degrees."""
    n = 256
    grid = np.random.default_rng(seed).random((n, n), dtype=np.float32)
    x, y = np.asarray(x / size, np.float32), np.asarray(y / size, np.float32)
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    xi, yi = xi.astype(np.int32) % n, yi.astype(np.int32) % n
    xj, yj = (xi + 1) % n, (yi + 1) % n
    return (grid[yi, xi] * (1 - fx) + grid[yi, xj] * fx) * (1 - fy) + (grid[yj, xi] * (1 - fx) + grid[yj, xj] * fx) * fy


def _soft(d, edge):
    """1 where d is well below 0, 0 well above, over `edge` degrees."""
    return np.clip(0.5 - d / edge, 0, 1)


def _oval(x, y, cx, cy, rx, ry, turn=0.0):
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    dx, dy = x - cx, y - cy
    return (np.hypot((c * dx + s * dy) / rx, (c * dy - s * dx) / ry) - 1) * min(rx, ry)


def _animal(x, y, parts):
    d = np.full(np.shape(x), 99.0, np.float32)
    for p in parts:
        d = np.minimum(d, _oval(x, y, *p))
    return d


BOAR = [(-7.0, 5.6, 2.1, 1.05), (-9.1, 5.75, 1.0, 0.72, 18), (-10.0, 6.15, 0.55, 0.3, 25), (-9.0, 4.95, 0.22, 0.4, 20),
        (-8.4, 6.75, 0.24, 0.75), (-7.9, 6.75, 0.22, 0.7), (-5.9, 6.75, 0.24, 0.75), (-5.4, 6.7, 0.22, 0.7), (-4.8, 5.2, 0.1, 0.5, 40)]
DEER = [(9.6, 1.0, 1.15, 0.6), (10.7, 0.1, 0.32, 0.8, 25), (11.15, -0.6, 0.45, 0.24, 15), (11.0, -1.0, 0.09, 0.3, 20),
        (8.9, 2.0, 0.12, 0.75), (9.2, 2.0, 0.11, 0.75), (10.2, 2.0, 0.12, 0.75), (10.5, 2.0, 0.11, 0.75)]
DOT = (1.5, -0.6, 0.086)        # the red dot of a sight: 3 mrad across


def _trees(x):
    """How high the tops stand, in degrees below the horizon (negative is above)."""
    return -2.2 - 4.5 * _noise(x, 0 * x, 5.0, 3) - 2.2 * _noise(x, 0 * x, 1.1, 4) - 0.9 * _noise(x, 0 * x, 0.35, 5)


def light(x, y):
    """Brightness for the low-light cameras; the darkest wood is about 6, the sky 60, the dot 900."""
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    sky = 46 + 20 * np.clip((y + 24) / 24, 0, 1) + 26 * (_noise(x, y * 2.5, 9, 11) - 0.4)
    cell = np.floor(x / 0.9), np.floor(y / 0.9)
    pick = np.random.default_rng(12).random((64, 64, 3), dtype=np.float32)[cell[1].astype(np.int32) % 64, cell[0].astype(np.int32) % 64]
    star = np.hypot(x - (cell[0] + 0.2 + 0.6 * pick[..., 0]) * 0.9, y - (cell[1] + 0.2 + 0.6 * pick[..., 1]) * 0.9)
    sky += (pick[..., 2] > 0.8) * 900 * (pick[..., 2] - 0.79) * np.exp(-(star / 0.028) ** 2)
    trees = 6 + 13 * _noise(x, y, 0.6, 6) * _noise(x, y, 0.16, 7) + 5 * _noise(x, y, 2.3, 8)
    away = 1.7 / np.tan(np.radians(np.maximum(y, 1.5)))                         # the ground, seen from 1.7 m: metres ahead and aside
    side = away * np.tan(np.radians(x))
    grass = 22 + 16 * _noise(side, away, 1.9, 9) + 14 * _noise(side, away, 0.3, 10) * np.clip(12 / away, 0.2, 1) + 10 * _noise(side, away * 0.4, 0.09, 19) * np.clip(6 / away, 0, 1)
    out = sky + (trees - sky) * _soft(_trees(x) - y, 0.12)
    out = out + (grass - out) * _soft(2.0 - y, 0.05)
    post = np.abs((x + 0.06 * y - 14.0) % 7.0 - 3.5) - 0.13
    fence = np.maximum(post, np.abs(y - 4.4) - 1.7)
    wire = np.minimum(np.abs(y - 3.4 - 0.0008 * x * x), np.abs(y - 4.5 - 0.001 * x * x)) - 0.025
    out = out + (62 - out) * _soft(np.minimum(fence, wire), 0.04)
    out = out + (9 + 7 * _noise(x, y, 0.12, 13) - out) * _soft(_animal(x, y, BOAR), 0.05)
    out = out + (900 - out) * _soft(np.hypot(x - DOT[0], y - DOT[1]) - DOT[2], 0.03)
    return out


def heat(x, y):
    """Warmth for the thermal core, in its own counts of about 1/30 K."""
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    sky = 20000 + 130 * np.clip((y + 24) / 24, 0, 1) + 40 * _noise(x, y * 2.5, 9, 11)
    trees = 20420 + 60 * _noise(x, y, 0.8, 16)
    grass = 20350 + 45 * _noise(x, y, 1.3, 17) - 2.0 * np.clip(y, 0, 30)
    out = sky + (trees - sky) * _soft(_trees(x) - y, 0.15)
    out = out + (grass - out) * _soft(2.0 - y, 0.1)
    for parts, warm in ((BOAR, 20820), (DEER, 20760)):
        out = out + (warm + 60 * _noise(x, y, 0.5, 18) - out) * _soft(_animal(x, y, parts), 0.12)
    return out


def ramp(x, y):
    """For measuring: brightness rises evenly to the right and downwards, so a pixel's value tells where it came from."""
    return 1500 + 20.0 * np.asarray(x, np.float32) + 24.0 * np.asarray(y, np.float32)


def grid(x, y):
    """Thin lines every five degrees, to see by eye whether the picture lies true."""
    line = np.minimum(np.abs((np.asarray(x) + 2.5) % 5 - 2.5), np.abs((np.asarray(y) + 2.5) % 5 - 2.5)) - 0.03
    return 60 + 1500 * _soft(line, 0.03)

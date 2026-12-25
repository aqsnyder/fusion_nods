#!/usr/bin/env python3
"""By how much does one lens draw larger than another of its kind, and how sharp is it beside it? From pictures of the same place through both. A goggle needs two that
draw alike (Q-34), and their maker allows 5 % either way.

    python3 alike.py evenings/2027-01-07/01-window-long-1 evenings/2027-01-07/02-window-long-2      # two places that outside.py took and has worked out

outside.py does it by itself for each further lens at a place. The camera stays where it is, only the lens is changed.
"""
import functools
import itertools
import json
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / "model")]
import goggle as g      # noqa: E402

HALF = 120                                                      # pixels of the 2 x 2 picture to every side of the places where the sharpness is looked at
MOST = 0.12                                                     # share by which two lenses may differ to be compared
FULL, LEAST = 32, 4                                             # the camera's gain at which the pictures without light are kept, and the least one: where it is lighter it exposes for shorter


def out(lens, angle):
    """How many pixels from the middle of the 2 x 2 picture a lens draws what lies so many degrees off its axis."""
    focal, square, fourth = g.LENSES[lens]
    a = angle / g.FIELD
    return focal / (2 * g.PITCH) * np.tan(np.radians(angle)) * (1 + square * a**2 + fourth * a**4)


def five(lens):
    """Rows and columns from the middle where the sharpness is looked at: there, 27 degrees to the left and to the right, and 16 above and below. The goggle shows all of it."""
    side, up = round(out(lens, 27)), round(out(lens, 16))
    return (0, 0), (0, -side), (0, side), (-up, 0), (up, 0)


def keep(folder, pictures, black):
    """The mean of every other picture, and that of those between: what both of them show is no noise."""
    two = np.zeros((2, *next(iter(pictures)).shape), np.float32)
    for n, x in enumerate(pictures):
        two[n % 2] += x
    two /= np.float32([[[(len(pictures) + 1) // 2]], [[len(pictures) // 2]]])
    np.save(folder / "halves.npy", (two - black).astype(np.float16))


def binned(x, n):
    h, w = x.shape[0] // n * n, x.shape[1] // n * n
    return x[:h, :w].reshape(h // n, n, w // n, n).mean((1, 3))


def middle(x, rows, cols):
    """So many rows and columns from the middle of a picture, or of several. Where it has fewer, its edge goes on."""
    more = [(max(n - have, 0) + 1) // 2 for n, have in zip((rows, cols), x.shape[-2:])]
    if any(more):
        x = np.pad(x, [(0, 0)] * (x.ndim - 2) + [(n, n) for n in more], "edge")
    r, c = (x.shape[-2] - rows) // 2, (x.shape[-1] - cols) // 2
    return x[..., r:r + rows, c:c + cols]


def structure(x):
    """What stands out of its surroundings, whatever the light."""
    x = np.log(np.maximum(x, 0) + 0.05 * max(float(np.median(x)), 1))
    return x - x.mean()


def window(h, w):
    return np.outer(np.hanning(h + 2)[1:-1], np.hanning(w + 2)[1:-1]).astype(np.float32)


def at(x, r, c):
    """Between the pixels, in proportion. Beyond the edge the last one holds."""
    r, c = np.clip(r, 0, x.shape[0] - 1.001), np.clip(c, 0, x.shape[1] - 1.001)
    i, j = r.astype(np.int32), c.astype(np.int32)
    fr, fc = (r - i).astype(np.float32), (c - j).astype(np.float32)
    return (x[i, j] * (1 - fc) + x[i, j + 1] * fc) * (1 - fr) + (x[i + 1, j] * (1 - fc) + x[i + 1, j + 1] * fc) * fr


def shift(a, b):
    """By how many rows and columns b has to go to lie on a, and how far that stands out of all other ways."""
    f = np.fft.rfft2(a) * np.conj(np.fft.rfft2(b))
    c = np.fft.irfft2(f / np.maximum(np.abs(f), max(1e-6 * np.abs(f).max(), 1e-30)) ** 0.8, a.shape)          # it may be a piece of sky that is cut off everywhere
    peak = np.unravel_index(np.argmax(c), c.shape)
    found = []
    for axis, (n, p) in enumerate(zip(c.shape, peak)):
        low, mid, high = (c[tuple((p + d) % n if i == axis else q for i, q in enumerate(peak))] for d in (-1, 0, 1))
        found.append((p + n // 2) % n - n // 2 + (high - low) / 2 / max(2 * mid - high - low, 1e-9))
    return found[0], found[1], (c[peak] - c.mean()) / max(c.std(), 1e-30)


def lies(a, b, lens):
    """The step from a to b: size, turn, rows and columns. x of a lies in b at size * turned(x) + shift, counted from the middle. None if the size isn't sure to 0.15 %."""
    side = min(round(out(lens, g.FIELD)), a.shape[1] // 2)                                  # further out the goggle doesn't show it, and the lens may draw what it likes
    a, b = (x[:, x.shape[1] // 2 - side:x.shape[1] // 2 + side] for x in (a, b))
    small_a, small_b = (structure(binned(x, 4)) for x in (a, b))
    h, w = small_a.shape
    rows, cols, soft = np.arange(h) - (h - 1) / 2, np.arange(w) - (w - 1) / 2, window(h, w)
    tries = []
    for size in np.arange(1 - MOST, 1 + MOST + 0.001, 0.005):
        r, c = np.meshgrid(rows * size + (h - 1) / 2, cols * size + (w - 1) / 2, indexing="ij")
        dr, dc, sure = shift(small_a * soft, at(small_b, r, c) * soft)
        tries.append((sure, size, dr, dc))
    sure, size, dr, dc = max(tries)
    if sure < 12:
        return None
    m = np.array([size, 0, -4 * size * dr, -4 * size * dc])                                 # size x cos, size x sin, rows, columns
    a, b = (structure(binned(x, 2)) for x in (a, b))
    (h, w), n = a.shape, 64
    soft, along = window(n, n), np.arange(n) - (n - 1) / 2
    middles = list(itertools.product(np.linspace(-h / 2 + n / 2 + 4, h / 2 - n / 2 - 4, 8), np.linspace(-w / 2 + n / 2 + 4, w / 2 - n / 2 - 4, 14)))
    for _ in range(4):
        places, off = [], []
        for y, x in middles:
            r, c = np.meshgrid(along + y, along + x, indexing="ij")
            far_r, far_c = m[0] * r - m[1] * c + m[2] / 2, m[1] * r + m[0] * c + m[3] / 2
            if max(np.abs(far_r).max() - h / 2, np.abs(far_c).max() - w / 2) > 0:
                continue
            one, other = at(a, r + (h - 1) / 2, c + (w - 1) / 2), at(b, far_r + (h - 1) / 2, far_c + (w - 1) / 2)
            dr, dc, sure = shift((one - one.mean()) * soft, (other - other.mean()) * soft)
            if sure > 7 and np.hypot(dr, dc) < n / 4:
                places.append((2 * y, 2 * x))
                off.append((-2 * (m[0] * dr - m[1] * dc), -2 * (m[1] * dr + m[0] * dc)))
        if len(places) < 8:
            return None
        (y, x), off = np.array(places).T, np.array(off)
        lines = np.concatenate([np.stack([y, -x, np.ones_like(y), 0 * y], 1), np.stack([x, y, 0 * y, np.ones_like(y)], 1)])
        good = np.ones(len(y), bool)
        for _ in range(3):
            step = np.linalg.lstsq(lines[np.tile(good, 2)], off.T.ravel()[np.tile(good, 2)], rcond=None)[0]
            left = off.T - (lines @ step).reshape(2, -1)
            far = np.hypot(*left)
            good = far < 3 * max(np.median(far), 0.05)
        m += step
    used = lines[np.tile(good, 2)]
    if len(used) < 40 or np.linalg.inv(used.T @ used)[0, 0] * (left[:, good] ** 2).sum() / (len(used) - 4) > 0.0015 ** 2:
        return None
    return float(np.hypot(m[0], m[1])), float(np.degrees(np.arctan2(m[1], m[0]))), float(m[2]), float(m[3])


@functools.cache
def between(size, many):
    """For every pixel along a line how much each of the blocks counts, in proportion between their middles."""
    along, middles = np.arange(size * many) + 0.5, (np.arange(many) + 0.5) * size
    return np.stack([np.interp(along, middles, one) for one in np.eye(many)], 1).astype(np.float32)


def around(x, size=30):
    """How bright it is around each pixel of a square."""
    coarse = binned(x, size)
    fine = between(size, len(coarse))
    return fine @ np.maximum(coarse, max(0.1 * coarse.mean(), 0.1)) @ fine.T


def flat(x, light, most=3):
    """In proportion to the light around it, because lamps flicker with the mains, and then bright and dark bands wander over the picture. A lamp itself counts no more than
    something `most` times as bright as what is around it: it may be cut off."""
    return np.minimum(x / light, most)


def stuck(dark):
    """Pixels that aren't black without light."""
    x = dark.mean(0)
    x = np.abs(x - np.median(x))
    return x > 9 * np.median(x)


def healed(x, bad):
    """They take the mean of their neighbours to the left and to the right."""
    r, c = np.nonzero(bad)
    x[..., r, c] = (x[..., r, np.maximum(c - 1, 0)] + x[..., r, np.minimum(c + 1, x.shape[-1] - 1)]) / 2
    return x


def shared(x, y):
    """How strong the differences between neighbouring pixels are that both show."""
    return sum(float((np.diff(x, axis=i) * np.diff(y, axis=i)).mean()) for i in (0, 1))


def edges(two, dark, row, col):
    """How much edges stand out there, and how much has to stand out so that it is surely no noise. None beyond the picture. The camera's own pattern is in both halves too:
    what they show of it without light is taken off."""
    r, c = two.shape[1] // 2 + round(row), two.shape[2] // 2 + round(col)
    if min(r, c, two.shape[1] - r, two.shape[2] - c) < HALF:
        return None
    here = np.s_[:, r - HALF:r + HALF, c - HALF:c + HALF]
    light = around(two[here].mean(0))
    x, own = flat(two[here], light), dark[here] / light
    return shared(*x) - shared(*own), max(10 * float((x[0] - x[1]).var() + (own[0] - own[1]).var()) / HALF, 1e-9)


def beside_it(a, b, size):
    """How sharp b is in percent of a, from the edges of both. "under 40" or "over 250" where only one of them has edges that stand out of the noise. None where nothing tells."""
    if a is None or b is None:
        return None
    (one, least), (other, lesser) = a, b
    percent = round(100 * float(np.sqrt(max(other, lesser) / max(one, least) * size)))                          # in a larger picture fewer edges fall into the same square
    if one > least and other > lesser:
        return percent
    if one > least and percent < 100:
        return f"under {percent}"
    return f"over {percent}" if other > lesser and percent > 100 else None


def compare(a, b, lens, without=None):
    """Two halves each, black taken off, and the same for each `without` light. By how many percent b draws larger than a, and how sharp it is beside it at the five places.
    None if they don't show the same or it is too dark."""
    dark_a, dark_b = without or (np.zeros_like(a), np.zeros_like(b))
    a, dark_a, b, dark_b = (healed(x, bad) for x, dark, bad in ((a, dark_a, stuck(dark_a)), (b, dark_b, stuck(dark_b))) for x in (x, dark))
    found = lies(a.mean(0), b.mean(0), lens)
    if not found:
        return None
    size, turn, dr, dc = found
    along, across = size * np.cos(np.radians(turn)), size * np.sin(np.radians(turn))
    sharp = [beside_it(edges(a, dark_a, r, c), edges(b, dark_b, along * r - across * c + dr, across * r + along * c + dc), size) for r, c in five(lens)]
    return {"larger": round(100 * (size - 1), 2), "turned": round(turn, 2), "sharp": sharp}


def beside(first, other):
    """The same from two folders of outside.py."""
    a, b = (np.load(f / "halves.npy").astype(np.float32) for f in (first, other))
    told, dark = [json.loads((f / "about.json").read_text()) for f in (first, other)], first.parent / "dark" / "halves.npy"
    without = None
    if dark.exists():
        dark = np.load(dark).astype(np.float32)
        without = [middle(dark[:, ::way, ::way], *a.shape[1:]) * (max(t["gain"], LEAST) / FULL) for t in told for way in [-1 if t["turned"] else 1]]
    return compare(a, b, told[1]["lens"], without)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    found = beside(*map(pathlib.Path, sys.argv[1:]))
    if not found:
        sys.exit("They can't be compared: too dark, or not the same place.")
    print(f"The second draws {abs(found['larger']):.1f} % {'larger' if found['larger'] >= 0 else 'smaller'} than the first.")
    print("As sharp as the first, in percent: " + ", ".join(f"{name} {'?' if s is None else s}" for name, s in zip(("middle", "left", "right", "top", "bottom"), found["sharp"])))


if __name__ == "__main__":
    main()

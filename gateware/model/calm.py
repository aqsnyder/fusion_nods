"""Noise reduction over several night pictures, in the same whole numbers as rtl/calm/. Bit for bit the same: sim/run.py compares them.

A night picture has 1082 rows of 1920 pixels, one row more at the top and at the bottom than is seen, or fewer when the lens draws smaller
(goggle.py, Unit.read). Pixels are the camera's 12 bits with its black level still in them, so that the noise round black averages out.
What is kept from one picture to the next is a word of 16 bits for each pixel: the average so far in the lower 12, and over how many
pictures it goes in the upper 4. 0 there means that nothing is known.

While the head holds still a camera may expose for two or four pictures' time. The pictures between then show what is known already.
"""
import numpy as np

ROWS, COLS = 1082, 1920         # at most
TILE = 128                      # pixels each way for which one shift is set
TILES = (ROWS + TILE - 1) // TILE, COLS // TILE
NOWHERE = -128                  # a shift of that many rows says: start afresh
W5 = (1, 2, 2, 2, 1)            # weights of the smoothing, each way


def settings(per_electron=16, read_noise=1.4, most=16, stand_out=1.0, smooth=1.0, lift=2):
    """Register values for a camera that gives so many steps per electron, with so many electrons of noise of its own per pixel."""
    read = (read_noise * per_electron) ** 2
    return {"NR_MOST": most, "NR_TIME_SHOT": round(75 * per_electron * stand_out), "NR_TIME_READ": round(75 * read * stand_out),
            "NR_SPACE_SHOT": round(8 * per_electron * smooth), "NR_SPACE_READ": round(read * smooth), "NR_LIFT": lift}


def as_one(x, black, over):
    """A picture that the camera has exposed for the time of 1, 2 or 4 pictures, only as bright as if it had been one."""
    return ((x.astype(np.int64) + (over - 1) * black + over // 2) // over).astype(np.uint16)


def longer(reg, over):
    """The register values that fit the noise of such a picture. The FPGA works them out by itself."""
    return {**reg, **{k: reg[k] // over for k in ("NR_TIME_SHOT", "NR_SPACE_SHOT")}, **{k: reg[k] // over ** 2 for k in ("NR_TIME_READ", "NR_SPACE_READ")}}


def follow(kept, shifts):
    """The kept picture where the world is now: every tile is fetched `shifts[tile row, tile] = down, right` pixels away."""
    rows = len(kept)
    r, c = np.mgrid[0:rows, 0:COLS]
    down, right = shifts[r // TILE, c // TILE, 0], shifts[r // TILE, c // TILE, 1]
    r, c = r + down, c + right
    there = (down != NOWHERE) & (r >= 0) & (r < rows) & (c >= 0) & (c < COLS)
    return np.where(there, kept[np.clip(r, 0, rows - 1), np.clip(c, 0, COLS - 1)], 0).astype(np.uint16)


def _box(a):
    """Sum over 5 x 5 pixels. Outside the picture there is nothing."""
    p = np.pad(a, 2)
    a = sum(p[i:i + len(a)] for i in range(5))
    return sum(a[:, i:i + COLS] for i in range(5))


def average(x, old, black, reg):
    """A new picture x laid on what was kept of the ones before. Returns what is kept of it for the next.

    The difference from the average is added up over 5 x 5 pixels. When it is larger than noise explains, something has moved there, and
    the pictures before count for less: from 6 times the variance on in four steps, from 15 times on not at all.
    """
    n1 = (old >> 12).astype(np.int64)
    x = x.astype(np.int64)
    y1 = np.where(n1 > 0, old & 0xfff, x)
    d = x - y1
    t = _box(np.clip(d, -2048, 2047)) ** 2
    w = np.maximum(y1 - black, 0) * reg["NR_TIME_SHOT"] + reg["NR_TIME_READ"]   # 3 x 25 times the variance of a pixel
    w = w + np.select([n1 == 1, n1 == 2, (n1 == 3) | (n1 == 4)], [w, w >> 1, w >> 2], 0)        # a short average is noisy itself
    keep = 4 - sum((t > i * w).astype(np.int64) for i in (2, 3, 4, 5))
    n = np.minimum((n1 * keep >> 2) + 1, reg["NR_MOST"])
    return (np.minimum(n, 15) << 12 | y1 + (d * (256 // n) + 128 >> 8)).astype(np.uint16)


def between(old, black, reg):
    """What is kept in a picture for which the camera sends nothing because it still exposes: what was, and black where nothing is known."""
    n = np.minimum(old >> 12, reg["NR_MOST"])
    return np.where(n > 0, n << 12 | old & 0xfff, black).astype(np.uint16)


def _five(a):
    """Weighted sum over 5 x 5 pixels. A row above or below the picture is taken to be like the row in the middle."""
    r = np.arange(len(a))
    rows = [np.where((r + i >= 0) & (r + i < len(a)), r + i, r) for i in range(-2, 3)]
    a = np.pad(sum(w * a[i] for w, i in zip(W5, rows)), ((0, 0), (2, 2)))
    return sum(w * a[:, i:i + COLS] for i, w in enumerate(W5))


def smooth(kept, black, reg):
    """What is shown: detail that stands out of the noise left in the average stays, the rest is smoothed over 5 x 5 pixels (after J.-S.
    Lee, 1980). It leaves 2 to the power of NR_LIFT times as far above the black level."""
    y, n = (kept & 0xfff).astype(np.int64), np.maximum(kept >> 12, 1).astype(np.int64)
    m, q = _five(y), _five(y * y)
    s = np.minimum(64 * q - m * m >> 4, (1 << 26) - 1)                          # 256 times the variance found
    v = ((np.maximum(y - black, 0) * reg["NR_SPACE_SHOT"] >> 3) + reg["NR_SPACE_READ"]) * (256 // n)      # the same that noise alone makes
    g = np.where(s > v, 64 - 64 * v // np.maximum(s, 1), 0)
    lift = reg["NR_LIFT"]
    z = 64 * m + g * (64 * y - m) - 4096 * black
    return np.clip((z + (1 << 11 - lift) >> 12 - lift) + black, 0, 4095).astype(np.uint16)

#!/usr/bin/env python3
"""How many camera rows the lens correction needs, and how crooked a camera may sit before the store of 1024 words is full.

    python3 limits.py       # a minute
"""
import concurrent.futures as cf

import numpy as np

import goggle as g
import tables

TOTALS = (1768, 1776, 1784, 1792, 1800)


def need(rows_per_frame, turn=0.0, right=0.0, down=0.0):
    """Most rows any column keeps, and words of the 1024 that are used, for a left eye whose camera is off by so much."""
    unit = g.Unit(cam_turn=(turn, turn), cam_off=((right, down), (right, down)))
    _, rows = tables.schedule([tables.lens_nodes(unit, 0)], g.FRAME // rows_per_frame)
    deep = np.maximum((rows[0] + 7) // 8, 1)
    return int(rows[0].max()), int(max(deep[0::2].sum(), deep[1::2].sum()))


def row(total):
    good, bad = 0.0, 2.0
    while bad - good > 0.04:
        t = (good + bad) / 2
        good, bad = (t, bad) if all(need(total, turn=s * t)[1] <= 1024 for s in (1, -1)) else (good, t)
    other = max(need(total, **{k: s})[1] for k in ("right", "down") for s in (1, -1))
    return (total, *need(total), round(good, 1), other)


if __name__ == "__main__":
    print("| Screen rows in a frame, 1,760 of them shown | Camera rows kept at most | Words of 1,024 | Camera may be turned by | Words when it looks 1° too high, low, left or right |")
    print("|---|---|---|---|---|")
    with cf.ProcessPoolExecutor(2) as pool:
        for r in pool.map(row, TOTALS):
            print("| %d | %d | %d | %.1f° | %d |" % r)

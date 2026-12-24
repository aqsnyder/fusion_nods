#!/usr/bin/env python3
"""How many camera rows the lens correction needs, how crooked a camera may sit before the store of 1024 words is full, with which lenses it fits, and
how different the two of a goggle may be.

    python3 limits.py       # a quarter of a minute on four cores
"""
import concurrent.futures as cf

import goggle as g
import tables

TOTALS = (1768, 1776, 1784, 1792, 1800)
FOCAL = (5.0, 5.5, 6.0, 6.5, 7.0, 7.3)                          # mm
SHORT = (0.05, 0.08, 0.11, 0.135, 0.16, 0.19, 0.22, 0.25)       # by which a lens draws shorter at 36 degrees than one that keeps straight lines straight
APART = range(9)                                                # percent by which one lens draws larger than the other


def need(rows_per_frame, turn=0.0, right=0.0, down=0.0):
    """Most rows any column keeps, and words of the 1024 that are used, for a left eye whose camera is off by so much."""
    unit = g.Unit(cam_turn=turn, cam_off=(right, down))
    _, rows = tables.schedule(unit, tables.lens_nodes(unit, 0), unit.frame // rows_per_frame)
    return int(rows.max()), round(1024 * tables.depths(rows)[1])


def row(total):
    good, bad = 0.0, 2.0
    while bad - good > 0.04:
        t = (good + bad) / 2
        good, bad = (t, bad) if all(need(total, turn=s * t)[1] <= 1024 for s in (1, -1)) else (good, t)
    other = max(need(total, **{k: s})[1] for k in ("right", "down") for s in (1, -1))
    return (total, *need(total), round(good, 1), other)


def lens(focal, short, apart=0):
    """What a goggle, as crooked as the one that all is worked out for, needs at night with two such lenses, and the rows that its cameras read then."""
    unit = g.Unit(cam_bend=[g.lens(focal * (1 + s * apart / 200), short) for s in (-1, 1)])
    tried = tables.choose(unit)
    return tried[unit.whole], unit.rows


def share(at):
    share, rows = at.result()
    return f"{100 * share:.0f} % ({rows})" if share <= 1 else "no"


if __name__ == "__main__":
    with cf.ProcessPoolExecutor(4) as pool:
        print("| Screen rows in a frame, 1,760 of them shown | Camera rows kept at most | Words of 1,024 | Camera may be turned by | Words when it looks 1° too high, low, left or right |")
        print("|---|---|---|---|---|")
        for r in pool.map(row, TOTALS):
            print("| %d | %d | %d | %.1f° | %d |" % r)
        print("\n| Focal length | " + " | ".join(f"{100 * s:g} % shorter" for s in SHORT) + " |\n|" + "---|" * (len(SHORT) + 1))
        made = {(f, s): pool.submit(lens, f, s) for f in FOCAL for s in SHORT}
        made |= {(f, a): pool.submit(lens, f, 0.135, a) for f in (6.0, 7.3) for a in APART}
        for f in FOCAL:
            print(f"| {f:g} mm | " + " | ".join(share(made[f, s]) for s in SHORT) + " |", flush=True)
        print("\n| One lens draws larger than the other by | " + " | ".join(f"{a} %" for a in APART) + " |\n|" + "---|" * (len(APART) + 1))
        for f in (6.0, 7.3):
            print(f"| {f:g} mm, 13.5 % shorter | " + " | ".join(share(made[f, a]) for a in APART) + " |")

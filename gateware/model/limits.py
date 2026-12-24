#!/usr/bin/env python3
"""Which goggles the FPGA has room for: how long the screens may pause between two pictures, how crooked a camera may sit, with which lenses it fits, and
how different the two of a goggle may be. Prints the tables of docs/picture-path.md: the share of the memory for camera rows that is used, and how far up
and down the picture then reaches.

    python3 limits.py       # a minute and a half on four cores
"""
import concurrent.futures as cf

import goggle as g
import tables

PAUSES = (24, 48, 72, 96, 144, 192)                             # empty rows between two pictures of a screen, at least
TURNS = (0, 0.5, 1, 1.5, 2, 2.5)                                # degrees by which both cameras are turned, one to either side
FOCAL = (5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0)           # mm
SHORT = (0.05, 0.08, 0.11, 0.14, 0.17, 0.20, 0.23, 0.26)        # by which a lens draws shorter at 36 degrees than one that keeps straight lines straight
SIZE = (0.95, 0.975, 1, 1.025, 1.05)                            # of what a lens draws, against its data sheet
APART = range(9)                                                # percent by which one lens draws larger than the other


def fits(focal, *bent, apart=0, pause=g.SCR_PAUSE, **crooked):
    """What a goggle needs at night with two such lenses, and how many degrees up and down it shows. It is as crooked as the one that all is worked out
    for, if nothing else is said."""
    unit = g.Unit(cam_bend=[g.lens(focal * (1 + s * apart / 200), *bent) for s in (-1, 1)], **crooked)
    tried = tables.choose(unit, pause)
    return tried[unit.whole, unit.skip], tables.shows(unit)


def cell(at):
    share, degrees = at.result()
    return "no" if share > 1 else f"{100 * share:.0f} %, {degrees:.1f}°"


def table(title, heads, rows):
    print(f"\n| {title} | " + " | ".join(heads) + " |\n|" + "---|" * (len(heads) + 1))
    for name, cells in rows:
        print(f"| {name} | " + " | ".join(map(cell, cells)) + " |", flush=True)


if __name__ == "__main__":
    with cf.ProcessPoolExecutor(4) as pool:
        lenses = [(f"{v[0]} mm", v) for v in g.LENSES.values()]
        pause = [(name, [pool.submit(fits, *v, pause=p) for p in PAUSES]) for name, v in lenses]
        turned = [(name, [pool.submit(fits, *v, cam_turn=(t, -t), cam_off=(0, 0)) for t in TURNS]) for name, v in lenses]
        beside = [(name, [pool.submit(fits, *v, cam_turn=0, cam_off=off) for off in ((0, 0), (1, 0), (0, 1), ((0, 0.5), (0, -0.5)))]) for name, v in lenses]
        size = [(name, [pool.submit(fits, v[0] * s, *v[1:]) for s in SIZE]) for name, v in lenses]
        apart = [(name, [pool.submit(fits, *v, apart=a) for a in APART]) for name, v in lenses]
        others = [(f"{f:g} mm", [pool.submit(fits, f, -s) for s in SHORT]) for f in FOCAL]
        table("Empty rows between two pictures of a screen, at least", [str(p) for p in PAUSES], pause)
        table("The cameras are turned against each other, each by", [f"{t:g}°" for t in TURNS], turned)
        table("The cameras look", ["straight ahead", "both 1° to the side", "both 1° down", "one 1° further down than the other"], beside)
        table("It draws, against its data sheet,", [f"{100 * (s - 1):+g} %" if s != 1 else "as large" for s in SIZE], size)
        table("One lens draws larger than the other by", [f"{a} %" for a in APART], apart)
        table("Focal length", [f"{100 * s:g} % shorter" for s in SHORT], others)

#!/usr/bin/env python3
"""Which goggles the FPGA has room for: how long the screens may pause between two pictures, how crooked a camera may sit, with which lenses it fits, and
how different the two of a goggle may be. Prints the tables of docs/picture-path.md: how full the memory for camera rows or the one for thermal rows gets,
whichever gets fuller, how far up and down the picture then reaches, and where the blue light ends if that has to be before the edge. The first table is about the thermal core, for docs/thermal.md: how full the memory
for its rows gets, and how long its heat waits there.

    python3 limits.py       # two to three minutes on four cores
    python3 limits.py heat  # only the thermal core, a quarter of a minute
    python3 limits.py ready # that and the eyepiece that can be bought, a minute
"""
import concurrent.futures as cf
import sys

import numpy as np

import goggle as g
import tables

PAUSES = (24, 48, 72, 96, 144, 192)                             # empty rows between two pictures of a screen, at least
TURNS = (0, 0.5, 1, 1.5, 2, 2.5)                                # degrees by which both cameras are turned, one to either side
FOCAL = (5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0)           # mm
SHORT = (0.05, 0.08, 0.11, 0.14, 0.17, 0.20, 0.23, 0.26)        # by which a lens draws shorter at 36 degrees than one that keeps straight lines straight
SIZE = (0.95, 0.975, 1, 1.025, 1.05)                            # of what a lens draws, against its data sheet
APART = range(9)                                                # percent by which one lens draws larger than the other
CORES = [("Boson 320", *lens) for lens in ((4.3, 50.0), (6.3, 34.1), (9.1, 24.1), (13.8, 16.0), (18, 12.2), (25, 8.8))] + [("Boson+ 640", 9.2, 49.9)]     # mm, and
#                                                                 degrees that the lens shows from side to side, by FLIR's lists


def fits(focal, *bent, apart=0, pause=g.SCR_PAUSE, **crooked):
    """What a goggle needs at night with two such lenses, how many degrees up and down it shows, and how many from the middle the blue light ends. It is as crooked as
    the one that all is worked out for, if nothing else is said."""
    unit = g.Unit(cam_bend=[g.lens(focal * (1 + s * apart / 200), *bent) for s in (-1, 1)], **crooked)
    tried = tables.choose(unit, pause)
    return tried[unit.whole, unit.skip], tables.shows(unit), unit.blue


def heat(core, *lens):
    """What a thermal core needs at night of the memory for its rows, beside such cameras' lenses, and how many milliseconds its pixels wait by day until the
    camera's come over which they are laid, on average and at most."""
    unit = g.Unit(cam_bend=g.lens(*lens), core=core)
    tables.choose(unit)
    share, start = tables.views(unit)[1], tables.heat_schedule(unit, [tables.heat_nodes(unit, e) for e in (0, 1)])[0]
    x, y = np.meshgrid(np.linspace(-36, 36, 145), np.linspace(-25, 25, 101))
    (u, v), (_, row) = unit.thermal(0, x, y), unit.camera(0, x, y)
    seen = (np.hypot(x, y) < g.FIELD) & (row > 0) & (row < unit.rows - 1) & (u > 1) & (u < core.cols - 2) & (v > 1) & (v < core.rows - 2)
    waits = 1e3 * (((unit.first() + row) * unit.row - start) / g.CLOCK - v * core.line)[seen]
    return share, waits.mean(), waits.max()


def cell(at):
    share, one, two = at.result()
    if share > 1:
        return "no"
    return f"{100 * share:.0f} %, " + (f"{one:.1f} to {two:.1f} ms" if two < 30 else f"{one:.1f}°" + (f", blue {two:g}°" if two < g.FIELD else ""))


def table(title, heads, rows):
    print(f"\n| {title} | " + " | ".join(heads) + " |\n|" + "---|" * (len(heads) + 1))
    for name, cells in rows:
        print(f"| {name} | " + " | ".join(map(cell, cells)) + " |", flush=True)


if __name__ == "__main__":
    with cf.ProcessPoolExecutor(4) as pool:
        lenses = [(f"{v[0]} mm", v) for v in g.LENSES.values()]
        cores = [(name, g.Core(*g.CORES[name], *lens)) for name, *lens in CORES]
        cores = [(f"{name}, {c.focal:g} mm, {c.across:.0f} x {2 * np.interp(c.rows / 2, c.curve, g._fine):.0f}°", [pool.submit(heat, c, *v) for _, v in lenses]) for name, c in cores]
        table("Thermal core and its lens", [f"beside a low-light lens of {name}" for name, _ in lenses], cores)
        if "heat" in sys.argv:
            sys.exit()
        large = [f"{100 * (s - 1):+g} %" if s != 1 else "as large" for s in SIZE]
        ready = [(name, [pool.submit(fits, v[0] * s, *v[1:], eyepiece="ready-made") for s in SIZE]) for name, v in lenses]
        table("Behind the eyepiece that can be bought, a lens draws, against its data sheet,", large, ready)
        if "ready" in sys.argv:
            sys.exit()
        pause = [(name, [pool.submit(fits, *v, pause=p) for p in PAUSES]) for name, v in lenses]
        turned = [(name, [pool.submit(fits, *v, cam_turn=(t, -t), cam_off=(0, 0)) for t in TURNS]) for name, v in lenses]
        beside = [(name, [pool.submit(fits, *v, cam_turn=0, cam_off=off) for off in ((0, 0), (1, 0), (0, 1), ((0, 0.5), (0, -0.5)))]) for name, v in lenses]
        size = [(name, [pool.submit(fits, v[0] * s, *v[1:]) for s in SIZE]) for name, v in lenses]
        apart = [(name, [pool.submit(fits, *v, apart=a) for a in APART]) for name, v in lenses]
        others = [(f"{f:g} mm", [pool.submit(fits, f, -s) for s in SHORT]) for f in FOCAL]
        table("Empty rows between two pictures of a screen, at least", [str(p) for p in PAUSES], pause)
        table("The cameras are turned against each other, each by", [f"{t:g}°" for t in TURNS], turned)
        table("The cameras look", ["straight ahead", "both 1° to the side", "both 1° down", "one 1° further down than the other"], beside)
        table("It draws, against its data sheet,", large, size)
        table("One lens draws larger than the other by", [f"{a} %" for a in APART], apart)
        table("Focal length", [f"{100 * s:g} % shorter" for s in SHORT], others)

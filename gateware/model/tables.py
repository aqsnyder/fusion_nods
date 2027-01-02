#!/usr/bin/env python3
"""Works out what the microcontroller writes into the FPGA for one goggle: the lens tables, which camera rows are kept, when the
cameras, the thermal core and the screens begin, the tone curve and the fusion tables.

    python3 tables.py [--mode heat|highlight|outline|heat-only|low-light] [--out FILE]

The places of the lens map are worked out with the same whole numbers as in rtl/lens_map, so the rows it asks for are exactly the
ones the FPGA will ask for.
"""
import argparse
import csv
import functools
import json
import pathlib

import numpy as np

import goggle as g
import mend
import signs

HERE = pathlib.Path(__file__).resolve().parent
BIAS = 256
WORDS = g.CAM_COLS // 16
HEAT_POINTS = g.CAM_COLS // 128 + 1             # in a row of the table for the heat, one for every 64 pairs of columns
REGS = {r["name"]: r for r in csv.DictReader(open(HERE.parent / "regs/registers.csv", newline=""))}
START = {k: int(r["default"], 0) for k, r in REGS.items()}
TABLE = {t["name"]: int(t["block"]) << 16 for t in csv.DictReader(open(HERE.parent / "regs/tables.csv", newline=""))}
MODES = ("heat", "highlight", "outline", "heat-only", "low-light")
AMBER = np.array([255, 140, 16])
THERMAL_KEPT = {640: 96, 320: 204}              # rows that rtl/thermal/heat_layer.sv keeps of a thermal core with so many columns
FETCH = 8                       # rows that rtl/lens_map/row_store.sv hands out at once, for eight pixels
STEP = 1 << 18                  # of the camera's columns from one pixel to the next, 2.16: more don't fit into what rtl/lens_map/mesh.sv hands out
MARGIN = 150                    # clocks between the last camera pixel and the first use of its row
SPARE = round(1e-4 * g.CLOCK)   # clocks by which a thermal picture may come too early or too late, 0.1 ms: FLIR's core doesn't answer every sync after quite the same time
CALM = 9, 10                    # rows by which noise reduction holds the picture back, at least and at most: 9.8 were measured


def fixed(x):
    return np.clip(np.round((x + BIAS) * 256), 0, (1 << 20) - 1).astype(np.int64)


BLUE = (g.FIELD, 35.5, 35.0, 34.5)      # degrees from the middle at which the blue light may end: still less brings no more room
HOLD = 10                       # how firmly a point is held where the lens has it, against one lit place beside it. Weaker, and the points just outside the
#                                 picture run away for the sake of the few pixels beside them: then the lines there get too steep for the FPGA


@functools.lru_cache(None)
def spread(across, down, width, height, radius=None):
    """Every eighth pixel of a picture, or of its round field; for each the four points of the table round it and their shares; and the inverse that fit() needs."""
    y, x = (w.ravel() for w in np.mgrid[4:height:8, 4:width:8])
    if radius:
        x, y = (w[np.hypot(x - width / 2 + 0.5, y - height / 2 + 0.5) < radius + 2] for w in (x, y))
    i, j, a, b = x >> 6, y >> 6, (x & 63) / 64, (y & 63) / 64
    near, share = [(j + q) * across + i + p for q in (0, 1) for p in (0, 1)], [(b if q else 1 - b) * (a if p else 1 - a) for q in (0, 1) for p in (0, 1)]
    both = np.eye(across * down) * HOLD
    for m, s in zip(near, share):
        for n, t in zip(near, share):
            np.add.at(both, (m, n), s * t)
    return x, y, near, share, np.linalg.inv(both)


def fit(look, across, down, *picture):
    """What a table holds of look(x, y), with a point every 64 pixels. Straight lines between points on a curve all lie on one side of it. So the points stand a
    little beside it, where the lines come nearest to all lit pixels together: then they are about half as far off."""
    x, y, near, share, inverse = spread(across, down, *picture)
    out = []
    for there, here in zip(look(x, y), look(*(w.ravel() * 64.0 for w in np.meshgrid(np.arange(across), np.arange(down))))):
        out.append(fixed(inverse @ (HOLD * here + sum(np.bincount(m, s * there, across * down) for m, s in zip(near, share)))).reshape(down, across))
    return out


def lens_nodes(unit, eye):
    """u and v by colour, row and column of points."""
    out = [fit(lambda x, y: unit.camera(eye, *unit.screen_sees(eye, x, y, c)), 41, 29, g.SCR_COLS, g.SCR_ROWS, reach(c, eyepiece=unit.eyepiece)) for c in g.COLOURS]
    return np.array([o[0] for o in out]), np.array([o[1] for o in out])


def heat_nodes(unit, eye):
    return fit(lambda n, k: unit.thermal(eye, *unit.camera_sees(eye, 2 * n + 1, 2 * k + 1)), HEAT_POINTS, 18, g.CAM_COLS // 2, unit.rows // 2)


def stretches(nu, nv, y):
    """What rtl/lens_map/mesh.sv hands out for rows y: start, steps and slope of every stretch of 64."""
    j, f = y >> 6, (y & 63)[:, None]
    p = [(n[..., j, :] << 6) + (n[..., j + 1, :] - n[..., j, :]) * f for n in (nu, nv)]
    eu, ev = (np.diff(q, axis=-1) for q in p)
    u, v = ((q[..., :-1] + (1 << k >> 1)) >> k for q, k in zip(p, (4, 3)))
    size = np.where(ev < 0, (-ev) >> 6, ev >> 6)
    slope = (size << 12) // np.maximum(eu >> 6, 1)
    return u, v, (eu + 8) >> 4, (ev + 8) >> 4, np.where(ev < 0, -slope, slope)


def asked(nu, nv, y, rows):
    """First and last row and first column that rtl/lens_map/lens_map.sv asks the store for, and whether it gets them all at once: by colour, row and group of
    eight. Rows above and below the `rows` of the camera's picture are dark and need not be kept."""
    u, v, du, dv, slope = (np.repeat(q, 8, axis=-1) for q in stretches(nu, nv, y))
    j = np.tile(np.arange(8), 40)
    u3, v3 = (u << 6) + ((du * j) << 3), (v << 5) + ((dv * j) << 3)
    v5 = v3 - ((((65536 + (u3 & 0xffff)) >> 4) * slope) >> 8)
    w = [((v5 & 0xffff) + ((m * slope) << 4) + 1024) >> 16 for m in (0, 15)]
    row = v5 >> 16
    first, last = row + np.minimum(*w) - 2, row + np.maximum(*w) + 2
    return np.maximum(first, BIAS), np.minimum(last, BIAS + rows - 1), (u3 >> 16) - 1, (last - first < FETCH) & (du < STEP)


def reach(colour, blue=g.FIELD, eyepiece="custom"):
    """Radius of the round field on the screen, whole pixels. blue: degrees from the middle at which the blue light ends."""
    return int(g.radius_of(blue if colour == "blue" else g.FIELD, colour, eyepiece))


def lit(colour, y, blue=g.FIELD, eyepiece="custom"):
    """How many pixels of row y are lit on either side of the middle, as in rtl/fusion/round_field.sv."""
    return (np.sqrt(np.maximum(4.0 * reach(colour, blue, eyepiece) ** 2 - (2.0 * y - g.SCR_ROWS + 1) ** 2, 0)).astype(np.int64) + 1) // 2


def seen(colour, y, blue=g.FIELD, eyepiece="custom"):
    """Which groups of eight have a pixel inside the round field."""
    n = np.arange(320)
    return np.where(n < 160, 159 - n, n - 160) * 8 < lit(colour, y, blue, eyepiece)[:, None]


def schedule(unit, nodes, scr_row, half=False, held=(0, 0), every=1):
    """When a screen may begin at the earliest, how many rows each word of columns has to keep, and how many clocks the store still holds the
    picture after the screen's last row has asked for it: the next one's first row puts an end to it. Less than none if eight pixels need more rows than the store
    hands out at once. half: the cameras send half the rows and
    columns, so rtl/correct/widen.sv can hand on a row only after it has come in whole, one to two rows later. held: rows by which the picture is
    held back before that, at least and at most. every: looks only at every so many rows of the screen, which is quicker and nearly right."""
    y = unit.shown[::every]
    when = (y[:, None] - unit.skip + 1) * scr_row + np.arange(320) + 9          # after scr_at, for red
    done = lambda row: (unit.first(half) + 2 * half + held[1] + row - BIAS + 3) * unit.row       # after cam_at: this row is in the store at the latest
    start, wants = -1 << 60, []
    first, last, col, whole = asked(*nodes, y, unit.rows)
    for c, colour in enumerate(g.COLOURS):
        use = seen(colour, y, unit.blue, unit.eyepiece) & (first[c] <= last[c])                # else all of it is dark
        if not whole[c][use].all():
            return 0, np.zeros(WORDS, np.int64), -1
        start = max(start, (done(last[c]) + MARGIN - when - 320 * c)[use].max())
        wants.append((use, first[c], (col[c] >> 4) - BIAS // 16, when + 320 * c))
    rows, early = np.zeros(WORDS, np.int64), unit.first(half) + half + held[0] + 2
    for use, first, word, at in wants:
        now = np.minimum((start + at + 4) // unit.row - early, unit.rows - 1) + BIAS                                # row being written, at most
        for w in (word, word + 1):
            ok = use & (w >= 0) & (w < WORDS)
            np.maximum.at(rows, w[ok], (now + 2 - first)[ok])
    return int(start), rows, int((unit.whole + early) * unit.row - start - max(at[use].max() for use, _, _, at in wants))


def depths(rows):
    """How many groups of eight rows each word keeps, and which share of the memory that takes. Even and odd words lie in memories of their
    own, 1024 deep."""
    deep = np.maximum((rows + 7) // 8, 1)
    return deep, max(deep[0::2].sum(), deep[1::2].sum()) / 1024


def store_table(rows):
    """Depth in eights and first address of each word. The words on either side of the picture hold nothing, but are never too old."""
    deep, used = depths(rows)
    base = np.zeros_like(deep)
    for p in (0, 1):
        base[p::2] = np.cumsum(deep[p::2]) - deep[p::2]
    assert deep.max() < 16, "a column would need more than 120 rows"
    assert used <= 1, f"the camera rows need {used:.0%} of their memory"
    table = [(w, int(d) << 10 | int(b)) for w, (d, b) in enumerate(zip(deep, base))] + [(WORDS, 15 << 10), (255, 15 << 10)]
    return table


def heat_schedule(unit, nodes, half=False, held=(0, 0)):
    """When the first pixel of the thermal picture is wanted, in clocks after cam_at, and how many rows have to be kept then. That is SPARE before a row would
    come too late, and the rows are enough for one that comes as much earlier. Infinitely many if the core would begin its next picture before the last row of
    this one has been used."""
    k = np.arange(unit.rows // 2)
    at = (unit.first(half) + half + held[0] + 2 * k[:, None]) * unit.row + 12 + np.arange(0, g.CAM_COLS // 2, 8) * 1.06       # after cam_at: when a sample is worked out, at the earliest
    core, line = unit.core, unit.core.line * g.CLOCK
    start, rows = 1e18, 0
    for step in (0, 1):
        for nu, nv in nodes:
            u, v, du, dv, _ = (np.repeat(q, 8, axis=-1)[:, :WORDS] for q in stretches(nu, nv, k))
            j = np.tile(np.arange(8), WORDS // 8)
            col, row = (((u << 6) + du * 8 * j) >> 16) - BIAS, (((v << 5) + dv * 8 * j) >> 16) - BIAS
            use = (col > 0) & (col < core.cols - 2) & (row > 0) & (row < core.rows - 2)
            if step == 0:
                start = min(start, (at - (row + 3) * line)[use].min() - MARGIN - SPARE)
            else:
                now = np.floor((at + (half + held[1] - held[0]) * unit.row - start + SPARE) / line)
                rows = max(rows, (np.minimum(now, core.rows - 1) + 2 - (row - 1))[use].max()) if now[use].max() < core.rows + core.blank else np.inf
    return start, rows


def views(unit):
    """What needs() has to know of a goggle, however many rows its screens leave out: the tables of both lenses, and the share of the memory for the heat."""
    return [lens_nodes(unit, e) for e in (0, 1)], heat_schedule(unit, [heat_nodes(unit, e) for e in (0, 1)], True, CALM)[1] / THERMAL_KEPT[unit.core.cols]


def needs(unit, lenses, heat):
    """Which share of the FPGA's memory a goggle needs at night, when it is a little more than by day. Infinite if a screen would still be at its last
    rows when the next picture comes in: that is closer at night, too."""
    eyes = [schedule(unit, nodes, unit.scr_row, True, CALM) for nodes in lenses]
    return max(*(depths(rows)[1] for _, rows, _ in eyes), heat) if min(left for *_, left in eyes) > MARGIN else np.inf


def shows(unit):
    """Degrees up and down that the wearer sees, on average over both eyes and both ways: where the camera's picture ends, or the screen's."""
    screen = -g.screen_sees((g.SCR_COLS - 1) / 2, float(unit.shown[0]), "green", unit.eyepiece)[1]
    return np.mean([min(screen, abs(unit.camera_sees(e, (g.CAM_COLS - 1) / 2, v)[1])) for e in (0, 1) for v in (0, unit.rows - 1)])


def in_step(unit, lenses):
    """How many rows, with the empty ones, a frame of the screens has to have so that they draw the view about as fast as the cameras read it. Where the
    cameras are too slow for screens that show all their rows, it looks for the number with which the least memory is needed: turned cameras move it."""
    x, y = np.array([-12, 0, 12.0]), np.array([[-22.0], [22.0]])
    read = np.mean([np.ptp(unit.camera(e, x, y)[1].mean(1)) for e in (0, 1)])
    lines = int(unit.whole * 2 * g.radius_of(22.0, "green", unit.eyepiece) / read)
    if lines > g.SCR_LINES:
        return lines
    unit.read(unit.whole, (g.SCR_LINES - lines) // 16 * 8 + 24, blue=unit.blue)

    @functools.cache
    def share(lines):
        return max(depths(schedule(unit, nodes, unit.frame // lines, True, CALM, 8)[1])[1] for nodes in lenses)
    low, high = lines - 24, lines + 60
    while high - low > 6:                                                       # it falls until there and rises from there on
        a, b = low + round(0.382 * (high - low)), low + round(0.618 * (high - low))
        low, high = (low, b) if share(a) < share(b) else (a, high)
    return min((low + high) // 2, g.SCR_LINES)


def choose(unit, pause=g.SCR_PAUSE):
    """Sets how many rows the cameras read of this goggle, how many the screens leave out, and how many empty ones these have between two pictures:
    `pause` or more. Of all that the FPGA has room for, that which shows most, and if there are several the one that takes the least memory. A lens that
    draws small lets the cameras read fewer rows. With one that draws large they read all, and still go down the view more slowly than the screens
    would with all of theirs: then the screens leave out some above and below, where the cameras show nothing or hardly anything, and pause for longer.
    With a lens and an eyepiece that both draw small, there can be too little room for the heat: then the cameras read still fewer, and the screens leave out some.
    Where there is no room even so, or only for less of the view, the blue light ends up to 1.5 degrees before the edge, no more than it has to.
    Returns the share of the memory for all that was tried, by `whole` and `skip`."""
    found = None
    for blue in BLUE:
        tried, seen, pauses, at = _choose(unit, pause, blue)
        if found is None or (tried[at] <= 1 and (found[0] > 1 or seen[at] > found[1] + 0.1)) or 1 < tried[at] < found[0]:
            found = tried[at], seen[at], tried, (*at, pauses[at], blue)
        wish = min((k for k in seen if seen[k] > max(seen.values()) - 0.1), key=tried.get)                           # that which shows most
        if tried[at] <= 1 and seen[at] >= seen[wish] - 0.1:
            break
        unit.read(*wish, pauses[wish], BLUE[-1])
        if needs(unit, *views(unit)) > tried[wish] - 0.01:
            break                                                               # it isn't the blue that takes the room
    unit.read(*found[3])
    return found[2]


def _choose(unit, pause, blue):
    """The same for blue light that ends `blue` degrees from the middle: by `whole` and `skip` the share of the memory, how much it shows and the empty rows, and which
    of them is the best."""
    tried, seen, pauses = {}, {}, {}

    def fits(whole, skip, lines, known=None):
        rows, at = g.SCR_ROWS - 2 * skip, (whole, skip)
        pauses[at] = int(np.clip(lines - rows, pause, g.SCR_LINES - rows))      # lines = 0: as few empty ones as may be
        unit.read(*at, pauses[at], blue)
        tried[at], seen[at] = needs(unit, *(known or views(unit))), shows(unit)
        return tried[at] <= 1

    first, step = -(-(pause - g.SCR_PAUSE) // 16) * 8, 2 * g.PULSES             # a longer pause leaves less time for rows
    unit.read(g.CAM_WHOLE, first, blue=blue)
    known = views(unit)
    lines = in_step(unit, known[0])
    last = int(g.SCR_ROWS / 2 - g.radius_of(20.0, "green", unit.eyepiece)) // 8 * 8            # so much it has to show
    if lines > g.SCR_LINES:
        most = g.SCR_LINES * g.CAM_WHOLE // lines // step * step
        for whole in range(most - 2 * step, g.CAM_WHOLE + 1, step):
            if not fits(whole, first, g.SCR_LINES) and (tried[whole, first] == np.inf or min(tried.values()) <= 1):
                break                                                           # from here on the cameras are only faster
        for whole in range(most, 0, -step) if min(tried.values()) > 1 else ():  # it is the heat that takes the room, and it takes less if the cameras read fewer rows
            skip = -(-(g.SCR_LINES - lines * whole // g.CAM_WHOLE) // 16) * 8   # the screens leave out as many as keeps them in step with that
            if skip > last:
                break
            unit.read(whole, first, blue=blue)
            known = views(unit)
            if known[1] <= 1 and any([fits(whole, s, 0, known) for s in range(max(skip, first + 8), last + 1, 24)[:3]]):
                break                                                           # with still fewer it only shows less
    else:
        for skip in range(min(max(first, (g.SCR_LINES - lines) // 16 * 8), last), last + 1, 8):
            if not fits(g.CAM_WHOLE, skip, lines, known) and np.inf > tried[g.CAM_WHOLE, skip] > min(tried.values()) + 0.1:
                break                                                           # it doesn't get better
            if seen[g.CAM_WHOLE, skip] < max((seen[k] for k, v in tried.items() if v <= 1), default=0) - 0.1:
                break                                                           # it only shows less from here on
    good = [k for k, v in tried.items() if v <= 1] or [min(tried, key=tried.get)]
    best = min((k for k in good if seen[k] > max(seen[q] for q in good) - 0.1), key=tried.get)
    return tried, seen, pauses, best


def brightness(x):
    """Tone curve: brightness on the screen for a camera value of 0 to 4095, steep where it is dark."""
    return 255 * np.arcsinh(x / 90.0) / np.arcsinh(4095 / 90.0)


def tone():
    """The tone curve for each of the 1024 folded camera values."""
    i = np.arange(1024)
    x = np.where(i < 512, i, np.where(i < 640, 512 + (i - 512) * 4, np.where(i < 768, 1024 + (i - 640) * 8, 2048 + (i - 768) * 8)))
    step = np.where(i < 512, 0, np.where(i < 640, 1.5, 3.5))                    # the middle of the values that share an entry
    return np.round(brightness(x + step)).astype(np.int64)


def fusion_table(mode, bright=1):
    """By colour and heat: light added, and share of the camera's picture that is kept. bright: what the screen is dimmed to. That has to happen
    here, behind the light meter, or the exposure would make up for it."""
    t = np.arange(256) / 255
    share = {"heat": 0.85 * t ** 3, "highlight": np.clip((t - 0.72) / 0.12, 0, 1) * 0.8, "outline": t, "heat-only": np.ones(256),
             "low-light": 0 * t}[mode]
    colour = np.ones(3) * 255 if mode == "heat-only" else AMBER
    light = t if mode == "heat-only" else share
    dimmed = lambda x: np.rint(np.rint(x).astype(np.float32) * np.float32(bright)).astype(np.int64)         # the same as in firmware/app/view.c
    return np.array([dimmed(colour[c] * light) << 8 | dimmed(255 * (1 - share)) for c in range(3)])


def make(unit, mode="heat", smooth=0, gain=256, half=False, coldest=20000, hot=START["HOT"], noise=None, bad=(None, None), sign=None, unsteady=g.CAM_UNSTEADY):
    """noise: settings of the noise reduction (calm.settings), or None. bad: for each camera a picture in which the bad pixels are marked.
    sign: the small picture with the signs for the wearer and its registers (signs.py), or None. unsteady: pictures after the start of a camera that
    only the light meter sees."""
    scr_row, (above, beside) = unit.scr_row, unit.margin(half)
    held = CALM if noise else (0, 0)
    words, report = [], {}
    lens = [lens_nodes(unit, e) for e in (0, 1)]
    start, rows, left = zip(*(schedule(unit, nodes, scr_row, half, held) for nodes in lens))
    assert min(left) > 0, "a screen would still be drawn when the next picture comes in, or eight of its pixels need more than eight rows of the camera"
    heat = [heat_nodes(unit, e) for e in (0, 1)]
    first, kept = heat_schedule(unit, heat, half, held)
    assert kept <= THERMAL_KEPT[unit.core.cols], f"{kept} thermal rows would have to be kept"
    cam_at = max(0, -min(start) + 100)                                               # so that nothing begins before the frame does
    reg = {"CTRL": 0x71 | half << 7 | bool(noise) << 8 | (mode != "low-light") << 1 | (mode == "outline") << 2, "FRAME": unit.frame, "CAM_AT": cam_at,
           "SCR_LEFT": cam_at + start[0], "SCR_RIGHT": cam_at + start[1], "HEAT_AT": int(cam_at + first - unit.core.first * g.CLOCK) % unit.frame,
           "CORE_320": unit.core.cols == 320, "CAM_ROW": unit.row,
           "CAM_ROWS": unit.rows, "CAM_SKIP": unsteady << 6 | beside << 4 | above, "LAMP_EVERY": unit.frame // g.PULSES, "SCR_ROW": scr_row, "SCR_SKIP": unit.skip, "HOT": hot, "SMOOTH": smooth, "GAIN": gain, "AGC_LO": coldest, "AGC_SHIFT": 0} | (noise or {})
    reg |= {f"REACH_{c.upper()}": reach(c, unit.blue, unit.eyepiece) for c in g.COLOURS}
    if sign:
        reg |= sign[1]
        words += [(TABLE["SIGNS"] | i, v) for i, v in enumerate(signs.words(sign[0]))]
    for e in (0, 1):
        nu, nv = lens[e]
        n = np.arange(nu.size)
        words += [(TABLE["LENS"] | e << 13 | i << 1 | b, v) for b, t in ((0, nu), (1, nv)) for i, v in zip(n, t.ravel())]
        words += [(TABLE["STORE"] | e << 8 | w, v) for w, v in store_table(rows[e])]
        words += [(TABLE["TONE"] | e << 10 | i, v) for i, v in enumerate(tone())]
        words += [(TABLE["FUSION"] | e << 10 | c << 8 | i, v) for c, t in enumerate(fusion_table(mode, unit.bright[e])) for i, v in enumerate(t)]
        words += [(TABLE["BAD"] | e << 10 | i, v) for i, v in enumerate(mend.words(bad[e] if bad[e] is not None else np.zeros((1, 4), bool)))]
        nu, nv = heat[e]
        words += [(TABLE["HEAT"] | (e * nu.size + i) << 1 | b, v) for b, t in ((0, nu), (1, nv)) for i, v in enumerate(t.ravel())]
        report[("left", "right")[e]] = {"rows_most": int(rows[e].max()), "rows_mean": round(float(rows[e][rows[e] > 0].mean()), 1),
                                        "memory_used": round(float(depths(rows[e])[1]), 3), "screen_after_camera_us": round(start[e] / g.CLOCK * 1e6, 1)}
    words += [(int(REGS[k]["address"], 0), v) for k, v in reg.items() if k != "CTRL"]
    words += [(int(REGS["CTRL"]["address"], 0), reg["CTRL"])]                   # last: it starts the picture
    report |= {"registers": {k: int(v) for k, v in reg.items()}, "thermal_rows": int(kept), "heat_due": int(cam_at + first) % unit.frame}
    return np.array(words, np.uint32), report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", choices=MODES, default="heat")
    p.add_argument("--out", type=pathlib.Path)
    a = p.parse_args()
    table, about = make(g.Unit(), a.mode)
    if a.out:
        table.tofile(a.out)
    print(json.dumps(about, indent=1))

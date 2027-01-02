#!/usr/bin/env python3
"""How many hours does the battery give in the cold?

    python3 mechanical/heat/cold.py             # cold.json beside this file and docs/assets/img/cold.svg; a minute
    python3 mechanical/heat/cold.py --test      # discharges against sums by hand, and curves that were left out of the fit against what the laws foretell; a minute

A cold cell keeps its charge, but it gives its current at a lower voltage. The goggle switches itself off when its battery brings less than 5.4 V, and what is in the cells then stays
there. How much that is with our cell and our small current nobody has published: its maker shows ten times the current, with which it warms itself by 30 K. So this program looks for a
law of the voltage that agrees with the maker's curves for three cells, at several temperatures and currents, and with others' measurements. Many laws do. It shakes the readings by as
much as they may be wrong, fits a law, and does so again some hundreds of times. Each of these laws then runs the goggle until it goes dark, and the program tells what most of them say
and how far they lie apart. The sources stand in README.md.

Needs numpy, scipy and numba.
"""
import json
import pathlib
import sys

import numpy as np
from numba import njit, prange

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
quick = njit(cache=True, error_model="numpy")

# ---------------------------------------------------------------- what has been measured with such cells
# Volts after so many mAh, a few points read off the curves in the maker's data sheets. First the slowest curve at 23 degrees of each cell, with its amperes
SLOW = {"P50B": (1.0, {0: 4.18, 150: 4.09, 500: 4.05, 1000: 3.95, 1500: 3.84, 2000: 3.76, 2500: 3.65, 3000: 3.52, 3500: 3.38, 4000: 3.19, 4300: 3.04, 4600: 2.85, 4800: 2.69, 4940: 2.50}),
        "P42B": (4.2, {0: 4.10, 70: 4.06, 500: 3.99, 1000: 3.87, 1500: 3.77, 2000: 3.65, 2500: 3.54, 3000: 3.44, 3500: 3.32, 3800: 3.10, 4000: 2.74, 4050: 2.51}),
        "M35A": (0.68, {0: 4.10, 100: 3.99, 500: 3.92, 1000: 3.77, 1500: 3.64, 2000: 3.49, 2500: 3.35, 2800: 3.20, 3000: 3.08, 3200: 2.92, 3300: 2.79, 3400: 2.56, 3420: 2.49})}
# Then others: cell, degrees C of its chamber, amperes, and the lowest volts of the dip with which it begins, where there is one
READ = [("P50B", -40, 5.0, 2.62, {60: 2.64, 100: 2.79, 200: 3.24, 300: 3.38, 500: 3.48, 1000: 3.46, 2000: 3.27, 3000: 3.04, 3700: 2.85, 4100: 2.61}),
        ("P50B", 0, 5.0, 0, {300: 3.91, 1000: 3.80, 2000: 3.60, 3000: 3.38, 3700: 3.17, 4200: 2.92, 4500: 2.60}),
        ("P50B", 10, 5.0, 0, {1000: 3.84, 3000: 3.43, 4200: 2.98, 4600: 2.63}),
        ("P50B", 23, 5.0, 0, {300: 3.99, 1000: 3.86, 2000: 3.67, 3000: 3.45, 3700: 3.24, 4200: 3.03, 4600: 2.77}),
        ("P50B", 60, 5.0, 0, {1000: 3.92, 3000: 3.49, 4200: 3.08, 4800: 2.74}),
        ("P50B", 23, 2.5, 0, {1000: 3.92, 2000: 3.73, 3000: 3.50, 4200: 3.06}),
        ("P50B", 23, 10.0, 0, {1000: 3.80, 2000: 3.61, 3000: 3.40, 4200: 2.98}),
        ("P42B", -40, 4.2, 2.67, {60: 2.70, 100: 2.90, 200: 3.09, 300: 3.18, 500: 3.34, 1000: 3.44, 2000: 3.21, 3000: 2.94, 3400: 2.76}),
        ("P42B", -30, 4.2, 3.24, {60: 3.25, 100: 3.29, 200: 3.41, 300: 3.48, 500: 3.54, 1000: 3.53, 2000: 3.32, 3000: 3.06, 3400: 2.89}),
        ("P42B", 0, 4.2, 0, {300: 3.86, 1000: 3.77, 2000: 3.55, 3000: 3.33, 3400: 3.22, 3700: 3.04}),
        ("M35A", -40, 0.68, 0, {6: 2.67, 60: 2.56, 200: 2.56, 500: 2.45, 800: 2.33, 1000: 2.18}),
        ("M35A", -30, 0.68, 0, {8: 3.31, 100: 3.24, 300: 3.20, 600: 3.13, 1000: 3.01, 1500: 2.85, 2000: 2.60}),
        ("M35A", -20, 0.68, 0, {10: 3.62, 100: 3.57, 500: 3.55, 1000: 3.44, 1500: 3.30, 2000: 3.13, 2500: 2.93, 2800: 2.73}),
        ("M35A", 0, 0.68, 0, {100: 3.91, 500: 3.86, 1500: 3.59, 2500: 3.29, 3000: 2.95, 3200: 2.64}),
        ("M35A", 60, 0.68, 0, {500: 4.02, 1500: 3.74, 2500: 3.41, 3000: 3.15})]
OHMS = 0.0128, 0.0025                           # of a P50B at 23 degrees by its data sheet, and how far off that may be for our purpose
PULSES, NEAR = {15: 11.5, 25: 8.8, 35: 7.6, 45: 7.0, 55: 6.7}, 0.4                        # milliohm of a P45B, the cell between the two, after 0.1 s, at so many degrees; give or take
SAME = 0.024                                    # which changes by no more than this share between 0.5 and 5 A
GIVES = {"P50B": (-5, 0.95, 0.015), "P42B": (5, 0.974, 0.012)}                            # at so many degrees that share of what it gives at 25, at a third of its charge an hour
OFF = 0.02, 0.07                                # volts by which a law may miss a reading, and that share of what the cell has lost there
WORTH = 6                                       # so many independent readings a curve is worth, however many points of it stand above

# ---------------------------------------------------------------- the law
CELLS = {"P50B": 5000.0, "P42B": 4200.0, "M35A": 3480.0}                                  # mAh
MASS, SKIN = np.array([0.070, 0.070, 0.048]), np.array([0.0053, 0.0053, 0.0042])          # kg, m2
GAS, FARADAY, ROOM = 8.314, 96485.0, 296.15
# What is known of each number before the readings: a likely value and how far off that may well be, in the lower three rows as a factor
COMMON = {"liquid's": (15, 4), "glass": (110, 40),                                        # how fast the liquid stiffens in the cold: kJ/mol at 23 degrees, and K at which it would stand still
          "film's": (50, 6), "swap's": (55, 8), "deep's": (30, 8),                        # kJ/mol for the film on the grains, the swap of the ions on them, their way into them
          "holds": (0.95, 0.06),                                                          # kJ/(kg K)
          "builds": (0.25, 0.10), "within": (4.0, 1.0),                                   # share of what liquid and film lose that builds up slowly, and ln s in which it does so at -40
          "poor": (0.6, 0.2), "short": (0.10, 0.06)}                                      # what gets worse towards the end: film and swap at 85 % of the charge; share out of reach at -40
OWN = {"P50B": {"metal": (0.006, 1.5), "liquid": (0.005, 2.0), "film": (0.002, 2.7), "swap": (10, 2.7), "deep": (0.01, 2.7), "wind": (16, 1.5)},      # ohm, ohm, ohm, A, h, W/(m2 K)
       "P42B": {"metal": (0.006, 1.5), "liquid": (0.005, 2.0), "film": (0.002, 2.7), "swap": (10, 2.7), "deep": (0.01, 2.7), "wind": (16, 1.5)},
       "M35A": {"metal": (0.015, 1.6), "liquid": (0.03, 2.7), "film": (0.01, 2.7), "swap": (3, 2.7), "deep": (0.03, 2.7), "wind": (30, 2.0)},         # made for endurance: long ways, little surface
       "P45B": {"metal": (0.006, 1.5), "liquid": (0.005, 2.0), "film": (0.002, 2.7), "swap": (10, 2.7)}}
NAMES = list(COMMON) + [f"{c} {n}" for c, o in OWN.items() for n in o]
MIDDLE = np.array([v[0] for v in COMMON.values()] + [np.log(v[0]) for o in OWN.values() for v in o.values()])
GIVE = np.array([v[1] for v in COMMON.values()] + [np.log(v[1]) for o in OWN.values() for v in o.values()])
LAWS = 400

# ---------------------------------------------------------------- the goggle
LOADS = {"least": 6.2, "usual": 7.5, "most": 8.7}                                         # W at its battery plug, docs/power.md
LIGHT = 3.1                                     # W more with the flood light at full power
ASLEEP = {"cameras": 1.7, "thermal core": 1.3}   # W less while they sleep, because nobody looks at their pictures (D-151, docs/power.md)
EMPTY, DIM = 5.4, 5.55                          # V at which it switches itself off, and at which its lights give way (firmware/app/battery.c)
WAY = 0.3 / 1.3                                 # ohm from the cells to there (hw/battery-board/gauge/settings.csv, Term Voltage)
PACK = 415.0                                    # J/K: four cells, case, board
WRAPS = {"bare": 0.27, "covered": 0.12}         # W/K from the cells to the air: in the wind, and under 10 mm of closed foam that leaves the upper end free, for the gas of a failing cell
AIRS = (23, 10, 0, -10, -20, -30, -40, -46)
GOAL = 8.0                                      # h, PWR-1
# Others on docs/power.md, in a warm room: which cell's law, so many of its pairs side by side, W at the least and at the most, and whether the flood light shines all the time
OTHERS = {"with the flood light": ("P50B", 2, 6.2, 8.7, True), "with SiOnyx's cameras": ("P50B", 2, 7.1, 9.15, False),
          "two cells": ("P50B", 1, 6.2, 8.7, False), "two cells, with the flood light": ("P50B", 1, 6.2, 8.7, True),
          "cells of 5.8 Ah": ("M35A", 2 * 5.8 / 3.48, 6.2, 8.7, False), "cells of 6.5 Ah": ("M35A", 2 * 6.5 / 3.48, 6.2, 8.7, False), "camera battery NP-F750": ("M35A", 5.2 / 3.48, 6.2, 8.7, False)}


def slow(cell):
    """Its slowest curve at 23 degrees, in volts for each thousandth of the charge. Behind its last point it falls off a cliff."""
    x, at = np.array(list(SLOW[cell][1])) / CELLS[cell], np.arange(1201) / 1000
    return np.interp(at, x, list(SLOW[cell][1].values())) - np.maximum(0, at - x[-1]) * 25


FLAT = np.array([slow(c) for c in CELLS])
RATE = np.array([SLOW[c][0] for c in CELLS])
FULL = np.array(list(CELLS.values()))
MOST = max(len(r[4]) for r in READ)
WHICH = np.array([list(CELLS).index(r[0]) for r in READ])
AIR, AMPS, DIP = (np.array([float(r[k]) for r in READ]) for k in (1, 2, 3))
LONG = np.array([len(r[4]) for r in READ])
CHARGE, VOLTS = (np.array([list(f(r[4])) + [0] * (MOST - len(r[4])) for r in READ], float) for f in (dict.keys, dict.values))
PULSE = np.array([(t + 273.15, r / 1000) for t, r in PULSES.items()])
GIVEN = np.array([GIVES.get(c, (0, 0, 0)) for c in CELLS])
SIZE = len(MIDDLE)
MISSES = int(LONG.sum()) + int((DIP > 0).sum()) + 1 + 2 + len(PULSE) + 1 + SIZE


@quick
def between(rest, x):
    """Volts without a load at that share of the charge."""
    s = max(0.0, min(1199.999, x * 1000))
    k = int(s)
    return rest[k] + (rest[k + 1] - rest[k]) * (s - k)


@quick
def thick(law, T):
    """ln of how much worse the liquid conducts than at 23 degrees, by Vogel's law."""
    b = law[0] * 1e3 / GAS * ((ROOM - law[1]) / ROOM) ** 2
    return b / (T - law[1]) - b / (ROOM - law[1])


@quick
def falls(law, own, amps, T):
    """What a cell loses in its metal, its liquid and the film on its grains, in volts, and the amperes that the ions swap there by themselves."""
    a = (1 / T - 1 / ROOM) / GAS * 1e3
    return amps * np.exp(law[own]), amps * np.exp(law[own + 1] + thick(law, T)), amps * np.exp(law[own + 2] + law[2] * a), np.exp(law[own + 3] - law[3] * a)


@quick
def swapped(amps, swap, T):
    """Volts that the swap of the ions takes at both poles, by Butler and Volmer."""
    y = amps / 2 / swap
    return 4 * GAS * T / FARADAY * np.log(y + np.sqrt(y * y + 1))


@quick
def open_volts(law, kind, out):
    """A cell's voltage without a load: its slow curve and what the law says was lost there."""
    metal, liquid, film, swap = falls(law, 10 + 6 * kind, RATE[kind], ROOM)
    out[:] = FLAT[kind] + metal + liquid + film + swapped(RATE[kind], swap, ROOM)


@quick
def volts(law, kind, rest, amps, q, T, lag, up):
    """At so many mAh and K, with the share of its charge by which the skin of the grains is ahead of their middle, and with what has built up so far."""
    metal, liquid, film, swap = falls(law, 10 + 6 * kind, amps, T)
    x = q / FULL[kind] + lag
    poor = 1 + law[8] * (max(0.0, x - 0.6) / 0.25) ** 2
    x += law[9] * (ROOM - T) / 63.15 * (max(0.0, x - 0.7) / 0.3) ** 2
    return between(rest, x) - metal - (liquid + film * poor) * (1 - law[6] + law[6] * up) - swapped(amps * poor, swap, T)


@quick
def slows(law, kind, amps, T, dt, lag, up):
    """Both of these dt seconds later."""
    deep = np.exp(law[10 + 6 * kind + 4] + law[4] * 1e3 / GAS * (1 / T - 1 / ROOM))        # hours
    within = np.exp(law[7] + thick(law, T) - thick(law, 233.15))
    return lag + (amps * 1000 * deep / FULL[kind] - lag) * (1 - np.exp(-dt / 3600 / deep)), up + (1 - up) * (1 - np.exp(-dt / within))


@quick
def curve(law, kind, rest, amps, air, wind, at, n, out):
    """The cell alone in the maker's chamber, where it warms itself: its volts at the first n of the charges `at`, and the lowest of its beginning."""
    T = air = air + 273.15
    lag = up = q = before = last = 0.0
    lowest, j = 9.0, 0
    while j < n and q < 1.15 * FULL[kind]:
        dq = 5.0 if q < 400 else 25.0
        dt = dq / 1000 / amps * 3600
        lag, up = slows(law, kind, amps, T, dt, lag, up)
        v = volts(law, kind, rest, amps, q, T, lag, up)
        if q < 100:
            lowest = min(lowest, v)
        while j < n and at[j] <= q:
            out[j] = v if q == last else before + (v - before) * (at[j] - last) / (q - last)
            j += 1
        T += (amps * (between(rest, q / FULL[kind]) - v) - wind * SKIN[kind] * (T - air)) * dt / (MASS[kind] * law[5] * 1000)
        before, last = v, q
        q += dq
    out[j:n] = 0
    return lowest


@quick
def misses(law, shaken, without, out):
    """By how much a law misses each reading, and what was known beforehand, counted in what each may be off, after the shake. The curve `without` doesn't count."""
    rest, read, all_of = np.empty(1201), np.empty(61), np.linspace(3000.0, 5400.0, 61)
    i = 0
    for kind in range(3):
        own = 10 + 6 * kind
        wind = np.exp(law[own + 5])
        open_volts(law, kind, rest)
        for r in range(len(WHICH)):
            if WHICH[r] != kind:
                continue
            n = LONG[r]
            if r == without:
                out[i:i + n + (DIP[r] > 0)] = 0
                i += n + (DIP[r] > 0)
                continue
            lowest = curve(law, kind, rest, AMPS[r], AIR[r], wind, CHARGE[r], n, read)
            for j in range(n):
                lost = max(0.0, FLAT[kind, int(CHARGE[r, j] / FULL[kind] * 1000)] - VOLTS[r, j])
                out[i] = (max(read[j], 1.0) - VOLTS[r, j]) / (OFF[0] + OFF[1] * lost) / np.sqrt(n / WORTH) - shaken[i]
                i += 1
            if DIP[r] > 0:
                out[i] = min(0.0, (max(lowest, 1.0) - DIP[r]) / 0.05 - shaken[i])
                i += 1
        if kind == 0:
            metal, liquid, film, swap = falls(law, own, 1.0, ROOM)
            out[i] = (metal + liquid + film + 2 * GAS * ROOM / FARADAY / swap - OHMS[0]) / OHMS[1] - shaken[i]
            i += 1
        if GIVEN[kind, 2] > 0:
            gives = np.zeros(2)
            for g in range(2):
                curve(law, kind, rest, FULL[kind] / 3000, GIVEN[kind, 0] if g else 25.0, wind, all_of, 61, read)
                for j in range(1, 61):
                    if read[j] < 2.5:
                        gives[g] = all_of[j - 1] + (all_of[j] - all_of[j - 1]) * (read[j - 1] - 2.5) / (read[j - 1] - read[j])
                        break
            out[i] = (gives[1] / max(gives[0], 1.0) - GIVEN[kind, 1]) / GIVEN[kind, 2] - shaken[i]
            i += 1
    for k in range(len(PULSE)):
        T = PULSE[k, 0]
        metal, liquid, film, swap = falls(law, 28, 1.0, T)
        line, small = metal + liquid + film, 2 * GAS * T / FARADAY / swap
        out[i] = (line + small - PULSE[k, 1]) / (NEAR / 1000) - shaken[i]
        i += 1
        if k == 0:
            out[i] = ((line + swapped(5.0, swap, T) / 5) / (line + small) - 1) / SAME - shaken[i]
            i += 1
    for k in range(SIZE):
        out[i] = (law[k] - MIDDLE[k]) / GIVE[k] - shaken[i]
        i += 1
    for i in range(len(out)):
        out[i] = max(-50.0, min(50.0, out[i])) if np.isfinite(out[i]) else 50.0


@quick
def fit(law, shaken, without):
    """The nearest law to the shaken readings: Levenberg and Marquardt's steps downhill from the given one. Returns it and the sum of its squared misses."""
    law = law.copy()
    now, then = np.empty(MISSES), np.empty(MISSES)
    slope = np.empty((MISSES, SIZE))
    misses(law, shaken, without, now)
    total, damp = np.sum(now ** 2), 1.0
    for turn in range(60):
        for k in range(SIZE):
            other = law.copy()
            other[k] += 0.02 * GIVE[k]
            misses(other, shaken, without, then)
            slope[:, k] = (then - now) / 0.02
        square, down = slope.T @ slope, slope.T @ now
        better = False
        while damp < 1e6:
            step = np.linalg.solve(square + damp * np.eye(SIZE), -down)
            step = np.minimum(1.0, np.maximum(-1.0, step))                                # no more than what each may well be off
            other = law + step * GIVE
            other[1] = min(200.0, max(0.0, other[1]))
            other[6] = min(0.9, max(0.0, other[6]))
            other[8], other[9] = max(0.0, other[8]), max(0.0, other[9])
            misses(other, shaken, without, then)
            new = np.sum(then ** 2)
            if new < total:
                better = total - new > 0.01
                law, total, damp = other, new, max(1e-3, damp / 5)
                now[:] = then
                break
            damp *= 4
        if not better:
            break
    return law, total


@njit(parallel=True, cache=True, error_model="numpy")
def fits(starts, shaken, without, laws, totals):
    for i in prange(len(starts)):
        laws[i], totals[i] = fit(starts[i], shaken[i], without)


def draw_laws(count=LAWS, seed=1, without=-1):
    rng = np.random.default_rng(seed)
    starts, shaken = MIDDLE + GIVE * rng.normal(0, 1, (count, SIZE)) * 0.7, rng.normal(0, 1, (count, MISSES))
    laws, totals = np.zeros((count, SIZE)), np.full(count, np.inf)
    fits(starts, shaken, without, laws, totals)
    return laws, totals


@quick
def pack(law, kind, side, way, rest, amps, q, T, lag, up):
    """Volts that arrive at the goggle at so many amperes: two cells in series, `side` such pairs side by side, less what is lost on the way."""
    return 2 * volts(law, kind, rest, amps / side, q, T, lag, up) - way * amps


@quick
def most_at(law, kind, side, way, rest, end, q, T, lag, up):
    """The most watts that the goggle can take before it gets less than so many volts."""
    low, high = 0.0, 12.0
    for _ in range(24):
        amps = (low + high) / 2
        if pack(law, kind, side, way, rest, amps, q, T, lag, up) > end:
            low = amps
        else:
            high = amps
    return low * end


@quick
def worn(law, kind, side, way, watts, light, fades, air, start, wrap, end, begun, line, lit):
    """The goggle on a pack of 2 x `side` cells until it goes dark. The share `begun` of their charge is gone already. Without `fades` the light is only switched on for a moment, else it shines all the time and gives way before the voltage
    falls below so many volts. Returns the hours; K that the cells are above the air at last; hours before the end from which on the light would make the goggle dark, or gives way; share of
    the charge taken. `line` gets the volts every twentieth of an hour, `lit` those with the light on."""
    rest = np.empty(1201)
    open_volts(law, kind, rest)
    T, air = start + 273.15, air + 273.15
    lag = up = t = 0.0
    q = begun * FULL[kind]
    v, late, dt = 2 * between(rest, begun), -1.0, 20.0
    line[:], lit[:] = np.nan, np.nan
    amps = watts / v
    while q < 1.15 * FULL[kind]:
        takes = watts
        if fades > 0:
            takes = min(watts + light, max(watts, most_at(law, kind, side, way, rest, fades, q, T, lag, up)))
            if late < 0 and takes < watts + light:
                late = t
        for _ in range(4):
            amps = takes / max(3.0, pack(law, kind, side, way, rest, amps, q, T, lag, up))
        lag, up = slows(law, kind, amps / side, T, dt, lag, up)
        v = pack(law, kind, side, way, rest, amps, q, T, lag, up)
        if v < end:
            break
        more = (watts + light) / end                                                      # A just before it goes dark with the light on
        if fades == 0 and late < 0 and pack(law, kind, side, way, rest, more, q, T, lag, up) < end:
            late = t
        k = int(t / 180)
        if k < len(line) and np.isnan(line[k]):
            line[k] = v
            for _ in range(30):
                more = (watts + light) / max(3.0, pack(law, kind, side, way, rest, more, q, T, lag, up))
            lit[k] = pack(law, kind, side, way, rest, more, q, T, lag, up)
        lost = 2 * between(rest, q / FULL[kind]) - v - way * amps / 2                     # half of what the way takes warms the cells: gauge, fuse and strips sit beside them
        T += (amps * lost - wrap * (T - air)) * dt / (PACK * side / 2)
        q += amps / side * 1000 * dt / 3600
        t += dt
    return t / 3600, T - air, (t - late) / 3600 if late >= 0 else 0.0, q / FULL[kind]


@njit(parallel=True, cache=True, error_model="numpy")
def each(laws, kind, side, way, watts, light, fades, air, start, wrap, end, begun, out):
    for i in prange(len(laws)):
        out[:, i] = worn(laws[i], kind, side, way, watts, light, fades, air, start, wrap, end, begun[i], np.empty(1), np.empty(1))


def one(laws, watts, air, wrap="bare", start=None, kind="P50B", side=2, end=EMPTY, light=LIGHT, fades=0.0, begun=0.0):
    """What `worn` says of each law, in rows."""
    out = np.empty((4, len(laws)))
    each(np.array(laws), list(CELLS).index(kind), float(side), WAY, watts, light, fades, float(air), float(air if start is None else start), WRAPS[wrap], end, begun * np.ones(len(laws)), out)
    return out


def spread(values, digits=2):
    """The middle, and what nine in ten lie between."""
    a, b, c = np.percentile(values, (5, 50, 95))
    return [round(float(x), digits) for x in (b, a, c)]


def loses(law, kind, amps, celsius, x=0.5):
    """Volts that a cell loses under a steady load, at so much of its charge."""
    rest, T = np.empty(1201), celsius + 273.15
    open_volts(law, kind, rest)
    lag = amps * 1000 / FULL[kind] * np.exp(law[10 + 6 * kind + 4] + law[4] * 1e3 / GAS * (1 / T - 1 / ROOM))
    return between(rest, x) - volts(law, kind, rest, amps, x * FULL[kind], T, lag, 1.0)


def lasts(law, hours, air):
    """W that the goggle may take to run so long."""
    low, high = 3.0, 15.0
    for _ in range(12):
        watts = (low + high) / 2
        low, high = (watts, high) if one([law], watts, air)[0][0] > hours else (low, watts)
    return low


# ---------------------------------------------------------------- the picture
def draw(found):
    """Left the hours over the air's temperature, right the volts at the goggle over the hours."""
    INK, SOFTER, LINE, GREY, BLUE, ORANGE = "#191919", "#666666", "#dddddd", "#9a9a9a", "#257de0", "#f47230"
    out, foot = [], 370

    def text(x, y, words, ink=INK, anchor="start", weight="normal"):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{ink}" text-anchor="{anchor}" font-weight="{weight}">{words}</text>')

    def line(points, ink, width=2.0, dash=""):
        path = "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        out.append(f'<path d="M{path}" fill="none" stroke="{ink}" stroke-width="{width}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def dot(x, y, ink):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{ink}" stroke="#ffffff" stroke-width="2"/>')

    at = lambda t, h: (50 + (t + 46) * 5.4, foot - h * 27)
    text(20, 24, "Hours until the goggle goes dark", weight="bold")
    text(20, 44, "pack bare in the wind, cold from the start", SOFTER)
    for h in range(0, 12, 2):
        line([at(-46, h), at(23, h)], LINE if h else SOFTER, 1.0)
        text(at(-46, h)[0] - 8, at(0, h)[1] + 5, h, SOFTER, "end")
    for t in (-40, -30, -20, -10, 0, 10, 23):
        text(at(t, 0)[0], foot + 20, t, SOFTER, "middle")
    text(at(-11.5, 0)[0], foot + 42, "degrees C", SOFTER, "middle")
    for name, ink in (("least", GREY), ("most", GREY), ("usual", BLUE)):
        rows = [(t, found["hours"][name][t]["bare"]) for t in AIRS]
        out.append(f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in [at(t, r[1]) for t, r in rows] + [at(t, r[2]) for t, r in rows[::-1]])}Z" fill="{ink}" fill-opacity="0.18"/>')
        line([at(t, r[0]) for t, r in rows], ink)
        text(at(23, 0)[0] + 8, at(0, rows[0][1][0])[1] + 5, f"{LOADS[name]} W")
    line([at(-46, GOAL), at(23, GOAL)], SOFTER, 1.5, "6 4")
    text(at(23, 0)[0] + 8, at(0, GOAL)[1] + 5, "goal, PWR-1", SOFTER)

    on = lambda h, v: (560 + h * 40, foot - (v - 5) * 88)
    text(530, 24, f"Volts that arrive at the goggle, which takes {LOADS['usual']} W", weight="bold")
    for v in (6, 7, 8):
        line([on(0, v), on(9, v)], LINE, 1.0)
        text(on(0, v)[0] - 8, on(0, v)[1] + 5, v, SOFTER, "end")
    line([(560, foot), on(9, 5)], SOFTER, 1.0)
    for h in range(0, 10):
        text(on(h, 0)[0], foot + 20, h, SOFTER, "middle")
    text(on(4.5, 0)[0], foot + 42, "hours", SOFTER, "middle")
    line([on(0, EMPTY), on(9, EMPTY)], SOFTER, 1.5, "6 4")
    text(on(0, 0)[0] + 6, on(0, EMPTY)[1] + 18, f"{EMPTY} V: it switches itself off", SOFTER)
    every = found["every 3 minutes"]
    lit = [(k / 20, v) for k, v in enumerate(every["-40"]["with the light on"])]
    end = next(k for k, (_, v) in enumerate(lit) if v is None or v < EMPTY)
    line([on(*p) for p in lit[:end]], ORANGE)
    for name, ink in (("23", "#8fbdf0"), ("-20", BLUE), ("-40", "#12447d")):
        volts_ = [(k / 20, v) for k, v in enumerate(every[name]["volts"])]
        line([on(*p) for p in volts_], ink)
        dot(*on(*volts_[-1]), ink)
    dot(*on(*lit[end - 1]), ORANGE)
    out.append('<rect x="694" y="44" width="246" height="86" fill="#ffffff"/>')
    for k, (ink, words) in enumerate((("#8fbdf0", "at 23 degrees"), (BLUE, "at -20"), ("#12447d", "at -40"), (ORANGE, "at -40, with the flood light on"))):
        line([(704, 55 + 21 * k), (726, 55 + 21 * k)], ink)
        text(734, 60 + 21 * k, words)
    (ROOT / "docs/assets/img/cold.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 {foot + 56}" font-family="sans-serif" font-size="14">\n'
                                                   '<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8")


# ---------------------------------------------------------------- the whole
def main():
    laws, totals = draw_laws()
    usual = LOADS["usual"]
    found = {"laws": len(laws), "readings": int(LONG.sum()), "misses": spread(totals, 0)}
    found["numbers"] = {n: spread(a if n in COMMON else np.exp(a), 4) for n, a in zip(NAMES, laws.T)}
    found["cell loses"] = {t: spread([loses(p, 0, 0.6, t) for p in laws], 3) for t in AIRS}
    found["hours"] = {name: {t: {w: spread(one(laws, watts, t, w)[0]) for w in WRAPS} for t in AIRS} for name, watts in LOADS.items()}
    runs = {t: one(laws, usual, t) for t in AIRS}
    found["of those at 23"] = {t: spread(r[0] / runs[23][0]) for t, r in runs.items()}
    found["charge taken"] = {t: spread(r[3]) for t, r in runs.items()}
    found["cells warmer"] = {t: {w: spread(one(laws, usual, t, w)[1], 1) for w in WRAPS} for t in (-20, -40)}
    found["watts for 8 h"] = {t: spread([lasts(p, GOAL, t) for p in laws[:100]]) for t in (23, -20, -40)}
    found["light makes it dark, minutes before the end"] = {t: spread(60 * r[2], 0) for t, r in runs.items()}
    found["light all the time"] = {}
    for t in (23, -20, -40):
        gives = one(laws, usual, t, fades=DIM)
        found["light all the time"][t] = {"before": spread(one(laws, usual + LIGHT, t)[0]), "if it gives way": spread(gives[0]), "from so many minutes before the end": spread(60 * gives[2], 0)}
    found["asleep"] = {what: {t: spread(one(laws, usual - less, t)[0]) for t in (23, 0, -20, -40)} for what, less in ASLEEP.items()}
    found["from a warm room"] = {t: {w: spread(one(laws, usual, t, w, start=20)[0]) for w in WRAPS} for t in (-20, -40)}
    found["dark, and warmed again"] = {t: {"in a room": spread(one(laws, usual, 23, begun=runs[t][3])[0]), "out again": spread(one(laws, usual, t, start=20, begun=runs[t][3])[0])} for t in (-20, -40)}
    found["dark at other volts"] = {end: {t: spread(one(laws, usual, t, end=end)[0]) for t in (23, -20, -40)} for end in (5.8, 5.2)}
    long = one(laws, usual, 23, kind="M35A")[0]
    found["cells for endurance, of those at 23"] = {t: spread(one(laws, usual, t, kind="M35A")[0] / long) for t in AIRS[1:]}
    found["others, at 23"] = {n: [spread(one(laws, w, 23, kind=kind, side=side, fades=DIM * lit)[0]) for w in (most, least)] for n, (kind, side, least, most, lit) in OTHERS.items()}
    more = np.array([loses(p, 0, 0.55, -20) - loses(p, 0, 0.55, 23) for p in laws])
    near = np.abs(more - np.median(more)) < 0.01
    found["a cell in the freezer"] = {"volts less at -20": spread(more, 3), "then at -20": spread(runs[-20][0][near]), "then at -40": spread(runs[-40][0][near])}
    middle = laws[np.argsort(np.abs(runs[-40][0] - np.median(runs[-40][0])))[0]]
    rest = np.empty(1201)
    open_volts(middle, 0, rest)
    found["at rest"] = {f"{x / 1000:.2f}": round(float(rest[x]), 3) for x in (0, 50, 100, 200, 300, 400, 500, 600, 700, 800, 850, 900, 950, 1000)}
    found["every 3 minutes"] = {}
    for t in (23, -20, -40):
        line, lit = np.empty(400), np.empty(400)
        worn(middle, 0, 2.0, WAY, usual, LIGHT, 0.0, float(t), float(t), WRAPS["bare"], EMPTY, 0.0, line, lit)
        found["every 3 minutes"][str(t)] = {"volts": [round(float(v), 3) for v in line if v == v], "with the light on": [round(float(v), 3) if v > 3.1 else None for v in lit if v == v]}
    (HERE / "cold.json").write_text(json.dumps(found, indent=1) + "\n")
    draw(found)
    for name in ("cell loses", "of those at 23", "charge taken", "cells warmer", "watts for 8 h", "light makes it dark, minutes before the end", "light all the time", "asleep", "from a warm room",
                 "dark, and warmed again", "dark at other volts", "cells for endurance, of those at 23", "others, at 23", "a cell in the freezer"):
        print(f"{name}: {json.dumps(found[name])}")
    for t in AIRS:
        print(f"{t:4d} degrees, hours: " + "; ".join(f"{LOADS[n]} W {found['hours'][n][t]['bare']}, covered {found['hours'][n][t]['covered'][0]}" for n in LOADS))


def test():
    """Discharges against sums by hand, and curves that were left out of the fit against what the laws foretell."""
    ok = True

    def held_against(what, got, want, off=0.01):
        nonlocal ok
        good = abs(got - want) <= off * abs(want)
        ok &= good
        print(f"{'ok ' if good else 'NO '} {what}: {got:.4g}, by hand {want:.4g}")

    watts, cells = LOADS["usual"], CELLS["P50B"] / 1000
    for ohms in (1e-9, 0.1):                    # of each cell. Nothing else is lost in them, and the pack loses as many
        law = MIDDLE.copy()
        law[8:14] = 0, 0, np.log(ohms), np.log(1e-9), np.log(1e-9), np.log(1e9)
        law[14] = np.log(1e-9)
        x = np.arange(0, 1, 1e-4)
        rest = 2 * (np.interp(x, np.arange(1201) / 1000, FLAT[0]) + SLOW["P50B"][0] * ohms)
        amps = (rest - np.sqrt(np.maximum(0, rest ** 2 - 4 * (ohms + WAY) * watts))) / 2 / (ohms + WAY)
        runs = rest - (ohms + WAY) * amps > EMPTY
        hours = 2 * cells * 1e-4 / amps * runs
        heat = 3600 * np.sum(hours * amps ** 2 * (ohms + WAY / 2))
        WRAPS["none"] = 0.0
        found = one([law], watts, 23, "none")[:, 0]
        held_against(f"cells of {ohms:.1f} ohm: hours", found[0], np.sum(hours))
        held_against("   K warmer without any way out for the heat", found[1], heat / PACK)
        dark = rest - (ohms + WAY) * (watts + LIGHT) / EMPTY < EMPTY
        held_against("   minutes before the end from which on the light makes it dark", 60 * found[2], 60 * np.sum(hours * dark), 0.03)
        held_against("   W for 8 h", lasts(law, GOAL, 23), next(w for w in np.arange(5, 9, 0.001) if two(w, rest, ohms + WAY, cells) < GOAL), 0.005)
    for r, (cell, celsius, amps, dip, points) in enumerate(READ):
        if (cell, celsius) not in (("P50B", -40), ("P42B", -40), ("P42B", -30), ("M35A", -30)):
            continue
        laws, _ = draw_laws(100, 3, r)
        says = np.zeros((len(laws), MOST))
        for law, line in zip(laws, says):
            rest = np.empty(1201)
            open_volts(law, WHICH[r], rest)
            curve(law, WHICH[r], rest, amps, celsius, np.exp(law[15 + 6 * WHICH[r]]), CHARGE[r], LONG[r], line)
        off = np.median(says, 0)[:LONG[r]] - VOLTS[r, :LONG[r]]
        late = CHARGE[r, :LONG[r]] >= 200
        good = np.abs(off[late]).max() < 0.16 and abs(np.mean(off[late])) < 0.08
        ok &= good
        print(f"{'ok ' if good else 'NO '} {cell} at {celsius} degrees and {amps} A, foretold from the other curves: off by {off[late].min():+.2f} to {off[late].max():+.2f} V, in its first dip by "
              f"{off[~late].min():+.2f} to {off[~late].max():+.2f}")
        if r == 0:
            print(f"    and without it the goggle runs {spread(one(laws, watts, -40)[0])} h at -40 degrees")
    sys.exit(0 if ok else 1)


def two(watts, rest, ohms, cells):
    """Hours at so many watts, by hand."""
    root = rest ** 2 - 4 * ohms * watts
    amps = (rest - np.sqrt(np.maximum(0, root))) / 2 / ohms
    return np.sum(2 * cells * 1e-4 / amps * (rest - ohms * amps > EMPTY))


if __name__ == "__main__":
    test() if "--test" in sys.argv else main()

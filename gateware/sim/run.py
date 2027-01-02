#!/usr/bin/env python3
"""Runs the whole picture path in simulation, at full size and in real time, and measures what comes out.

    python3 run.py            # everything, about a quarter of an hour on four cores; writes ../docs/simulation.json and the pictures
    python3 run.py --quick    # one display mode and the grid only, about two minutes; writes nothing
    python3 run.py --check    # is simulation.json about the design as it is now?

Needs Verilator 5 and numpy, and Pillow for the pictures. Seven runs of the whole path: two through the display modes, one of them ending
with a thermal core that stops, one by starlight with the noise reduction on, one of a grid for measuring where things appear, two, by
day and by starlight, of another goggle, and one of it with the smaller thermal core that stands in on the bench and with the eyepiece that
can be bought. The first goggle's lenses draw large, so its screens leave rows out, and the other one's draw small, so its cameras read fewer
rows. With that eyepiece it does both. By day the other goggle's cameras have only just started, and later its left one is missing for a
picture. Before them two short ones: the control over SPI, with everything that hangs on the slow lines, and what cuts the picture out of all
that a camera sends. What makes 8 bits of the thermal core's 16 runs alone for both sizes of core and has to agree to the last bit. The noise
reduction also runs alone, over many pictures, with a memory that fails for a while, and what it gains is calculated.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT / "model"), str(HERE)]
import calm  # noqa: E402
import goggle as g  # noqa: E402
import mend  # noqa: E402
import night  # noqa: E402
import noise  # noqa: E402
import path  # noqa: E402
import scene  # noqa: E402
import signs  # noqa: E402
import tables  # noqa: E402

WORK = HERE / "work_run"
RESULT = ROOT / "docs/simulation.json"
PICTURES = ROOT.parent / "docs/assets/img/gateware"
UNIT, OTHER, BENCH = g.Unit(), g.OTHER, g.BENCH
MRAD = np.pi / 0.18
SCREEN, GROUPS = 2 * g.SCR_ROWS * g.SCR_COLS * 3, 2 * g.SCR_ROWS * 960
DAY = {"smooth": 0, "gain": 256}                             # also for a bright night: every pixel by itself, no noise reduction
SIGNED = {**DAY, "sign": (signs.picture(), signs.registers(((-3, -1), (2, 1)), ((-2, 3), (4, -5)), light=230))}      # with the signs for the wearer, not quite at the same place
STARS = {"smooth": 64, "gain": 512, "half": True, "hot": 160, "noise": calm.settings()}      # the cameras add 2 x 2 pixels, noise reduction on
STARLIGHT = 1.0                 # electrons per pixel of 2 x 2 and picture from the ground, mechanical/optics/night.py
CLOUDS = 0.2
NIGHTS = [(20.0, "walking", {}), (5.0, "walking", {}), (STARLIGHT, "turning", {}), (STARLIGHT, "walking", {}), (CLOUDS, "walking", {}),     # half a moon, a quarter, stars, clouds
          (STARLIGHT, "standing", {"drift": 1.0})]      # and a motion sensor as badly off as its maker allows
NIGHTS += [(e, "standing", {"over": o, "pictures": 48}) for e in (STARLIGHT, CLOUDS) for o in (1, 2, 4)]        # a head that is still: longer exposures
SHAKES = 90                     # us by which the bench's core comes too early and too late by turns. The tables leave room for 100
EXPOSED = 1, 1, 0, 2            # by starlight the cameras send two pictures, then none, then one that was exposed for two
RTL = [p for p in ROOT.glob("rtl/*/*.sv") if p.stem != "first"]                      # that one is simulated together with the microcontroller: ../firmware/sim
FILES = ["model/*.py", "model/lens*.json", "regs/*.csv", "sim/*.py", "sim/*.cpp", "sim/*.h", "sim/*.sv"]


def stamp():
    h = hashlib.sha256()
    for p in sorted([*RTL, *(p for f in FILES for p in ROOT.glob(f))]):
        h.update(p.relative_to(ROOT).as_posix().encode() + p.read_bytes())
    return h.hexdigest()[:16]


def build(top, bench):
    rtl = sorted(RTL, key=lambda p: (not p.stem.endswith("_pkg"), p.stem != "goggle_pkg", str(p))) + [*HERE.glob(f"{top}.sv")]
    cmd = ["verilator", "--cc", "--exe", "--build", "-j", "4", "-O3", "--x-assign", "fast", "--x-initial", "fast", "--noassert",
           "--top-module", top, "-Wno-fatal", "-Wno-lint", "-Wno-DECLFILENAME", "-CFLAGS", "-O2", "--Mdir", str(WORK / top),
           *map(str, rtl), str(HERE / bench), "-o", "tb"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stdout[-3000:] + r.stderr[-3000:])


def small(top, bench):
    """A part that is tried by itself, and whose test says what is wrong."""
    build(top, bench)
    r = subprocess.run([str(WORK / top / "tb")], capture_output=True, text=True)
    print(r.stdout, file=sys.stderr)
    return r.returncode == 0


def unit_of(name):
    """The goggle to which a run or its pictures belong."""
    return OTHER if name.startswith("other") else BENCH if name == "bench" else UNIT


def size(unit, half):
    """Rows and columns that a camera sends."""
    return (unit.rows // 2 + 2, calm.COLS) if half else (unit.rows + 2, g.CAM_ALL)


def bad(unit, eye, half):
    """Which pixels of a camera are bad, with the row above the picture and the one below it: single ones, pairs, and some worse."""
    rows, cols = size(unit, half)
    out = np.zeros((rows, cols), bool)
    rng = np.random.default_rng(70 + eye)
    for wide, many in ((1, 400), (2, 60), (3, 10), (6, 2)):
        r, c = rng.integers(0, rows, many), rng.integers(0, cols - wide, many)
        for i in range(wide):
            out[r, c + i] = True
    return out


def spoil(raw, unit, eye, half):
    """Half of the bad pixels are dark, the others too bright, but too little to stand out by themselves."""
    where = bad(unit, eye, half)
    warm = np.random.default_rng(80 + eye).integers(-400, 200, where.sum())
    raw[where] = np.where(warm < 0, 0, np.minimum(raw[where] + warm, 4095))
    return raw


def camera(eye, what):
    """What a camera sends by day or by a bright night: a row more above and below than the picture has, black level 200, with noise."""
    unit = unit_of(what)
    u, v = np.meshgrid(np.arange(-g.CAM_SIDE, g.CAM_COLS + g.CAM_SIDE), np.arange(-1, unit.rows + 1))
    out = []
    for a in range(0, len(u), 256):
        at = unit.camera_sees(eye, u[a:a + 256], v[a:a + 256])
        if what == "grid":
            out.append(200 + scene.grid(*at))
            continue
        light = scene.light(*at) * 6
        noise = np.random.default_rng(100 + 50 * eye + a).standard_normal(light.shape, np.float32) * np.sqrt(light + 20)
        out.append(light + noise + 200)
    spoil(np.clip(np.round(np.concatenate(out)), 0, 4095).astype(np.uint16), unit, eye, False).tofile(WORK / f"{what}{eye}.raw")


def starlight(eye, what):
    """The first pictures of a night by starlight, 2 x 2 pixels added up, from a head that walks. And how far the tiles moved."""
    unit = unit_of(what)
    sky = night.Night(STARLIGHT, "walking", unit, eye, plan=lambda n: EXPOSED[n - 1])
    pictures = range(1, len(EXPOSED) + 1)
    with open(WORK / f"{what}{eye}.raw", "wb") as f:
        for n in pictures:
            if sky.plan(n):
                spoil(sky.picture(n), unit, eye, True).tofile(f)
    return [sky.shifts(n) for n in pictures]


def warm(unit):
    return WORK / {UNIT: "heat.raw", OTHER: "other-heat.raw", BENCH: "bench-heat.raw"}[unit]


def core(what):
    unit = unit_of(what)
    x, y = np.meshgrid(np.arange(unit.core.cols), np.arange(unit.core.rows))
    h = scene.heat(*unit.thermal_sees(x, y)) + np.random.default_rng(1).normal(0, 1.5, x.shape)
    np.round(h).astype(np.uint16).tofile(warm(unit))


def warmth(unit):
    return np.fromfile(warm(unit), np.uint16).reshape(unit.core.rows, unit.core.cols)


def tone(what):
    """The thermal picture of a run from the core's pins to its 8 bits: how many pixels are not as calculated. Three pictures, the third turned upside down.
    It is drawn as the second one was counted, and that over the range of the first, so these two are the same."""
    unit = unit_of(what)
    px, c, f, wrong = warmth(unit), unit.core, WORK / f"tone{unit.core.cols}", 0
    turned = px[::-1, ::-1]
    np.stack([px, px, turned]).tofile(f.with_suffix(".raw"))
    for plateau, even in ((tables.START["PLATEAU"], tables.START["EVEN"]), (40, 600), (65535, 0)):
        subprocess.run([str(WORK / "heat_bench/tb"), "--core", f"{c.cols},{c.rows},{round(c.line * 27e6)},{c.blank}", "--px", str(f.with_suffix(".raw")), "--pictures", "3",
                        "--plateau", str(plateau), "--even", str(even), "--out", str(f.with_suffix(".out"))], check=True)
        came = np.fromfile(f.with_suffix(".out"), np.uint8).reshape(3, *px.shape)[2]
        wrong += int((came != path.spread(turned, px, plateau, even)).sum())
    return wrong


def play(name, what, modes, frames, lost=None, gone=None, shifts=None, unsteady=0, shakes=0, **filter_):
    """One run of the simulation: the modes are shown one after the other, the first of them in frame number `frames`. lost: the thermal core stops with
    this picture. gone: the left camera leaves this one out. unsteady: so many pictures after the cameras' start aren't to be seen. shakes: the thermal core's pictures come by
    turns so many us too early and too late."""
    files, half, about, unit = [], filter_.get("half", False), None, unit_of(name)
    core = unit.core
    if shifts:
        np.concatenate([noise.table_words(n + 1, s) for n, both in enumerate(zip(*shifts)) for s in both]).astype(np.uint32).tofile(WORK / f"{name}.shifts")
        files += ["--shifts", str(WORK / f"{name}.shifts"), *(a for n, over in enumerate(EXPOSED, 1) if not over for a in ("--hold", str(n)))]
    for i, mode in enumerate(modes):
        f = WORK / f"{name}{i}.bin"
        words = np.empty(0, np.uint32)
        if mode != "same":
            words, report = tables.make(unit, mode, coldest=int(warmth(unit).min()), bad=[bad(unit, e, half) for e in (0, 1)], unsteady=unsteady, **filter_)
            about = about or report
        words.tofile(f)
        files += ["--then" if i else "--cfg", str(f)]
    cmd = [str(WORK / "goggle/tb"), *files, "--left", str(WORK / f"{what}0.raw"), "--right", str(WORK / f"{what}1.raw"), "--heat", str(warm(unit)),
           "--rows", str(unit.rows), "--row", str(unit.row), "--frame", str(unit.frame), "--skip", str(unit.skip), "--frames", str(frames),
           "--core", ",".join(str(round(v)) for v in (core.cols, core.rows, core.line * 27e6, core.blank, core.wait * 27e6)),
           "--shakes", str(round(shakes * 27)), "--out", str(WORK / f"{name}.raw"), "--log", str(WORK / f"{name}.log")]
    subprocess.run(cmd + (["--lost", str(lost)] if lost else []) + (["--gone", str(gone)] if gone else []) + (["--half", "1"] if half else []), check=True)
    return about


def screens(name, frame, eye):
    """A screen as the FPGA drew it, and which groups of eight pixels were whole: rows, colours, groups."""
    at = frame * (SCREEN + GROUPS)
    f = WORK / f"{name}.raw"
    px = np.fromfile(f, np.uint8, SCREEN // 2, offset=at + eye * SCREEN // 2).reshape(g.SCR_ROWS, g.SCR_COLS, 3)
    ok = np.fromfile(f, np.uint8, GROUPS // 2, offset=at + SCREEN + eye * GROUPS // 2).reshape(g.SCR_ROWS, 3, 320)
    return px, ok


def seen(what, eye, filter_, shifts=None):
    """Brightness of a camera's pictures, one after the other, calculated: bad pixels mended, noise taken out, tone curve."""
    f = {k: v for k, v in filter_.items() if k != "sign"}
    hot, reg, half = f.pop("hot", tables.START["HOT"]), f.pop("noise", None), f.get("half", False)
    unit = unit_of(what)
    raw = iter(np.fromfile(WORK / f"{what}{eye}.raw", np.uint16).reshape(-1, *size(unit, half)))
    black = tables.START["BLACK"]
    if not reg:
        yield from (path.corrected(mend.mend(x, black, hot, bad(unit, eye, half)), **f) for x in raw)
        return
    kept, fits = np.zeros(size(unit, True), np.uint16), reg
    for over, moved in zip(EXPOSED, shifts[eye]):
        kept = calm.follow(kept, moved)
        if over:
            fits = calm.longer(reg, over)
            kept = calm.average(calm.as_one(mend.mend(next(raw), black, hot, bad(unit, eye, half)), black, over), kept, black, fits)
        else:
            kept = calm.between(kept, black, reg)
        yield path.corrected(calm.smooth(kept, black, fits), **f)


def compare(name, what, frames, eye, filter_, shifts=None):
    """Against the exact calculation. frames: number of the frame, its mode, and where the camera sent more than one picture which of them it
    shows, and a name for it. Instead of a picture's number the eyes can stand there that see one, and the others none. The heat of a small core covers so
    little of the view that it is judged by itself, too."""
    lights, unit = list(seen(what, eye, filter_, shifts)), unit_of(name)
    where = path.places(unit, eye)
    heat = path.spread(warmth(unit), warmth(unit))
    inside = [path.lit(c, unit.skip, unit.blue, unit.eyepiece) for c in g.COLOURS]
    out = {}
    for frame, mode, *more in frames:
        picture, title = more or (0, mode)
        layer = path.heat_layer(unit, eye, heat, mode == "outline") * (mode != "low-light")
        px, ok = screens(name, frame, eye)
        light = lights[0] * (eye in picture) if isinstance(picture, tuple) else lights[picture]
        off = px - path.draw(where, light, layer, mode, eye, filter_.get("sign"), unit.bright[eye], unit.skip, unit.blue, unit.eyepiece)
        warm = np.concatenate([(path.heat_at(layer > 0, *where[c]) > 0)[inside[c]] for c in range(3)])
        off = np.concatenate([off[..., c][inside[c]] for c in range(3)])
        out[title] = {"mean": round(float(off.mean()), 3), "rms": round(float(np.sqrt((off ** 2).mean())), 3),
                     "99.9_percent_within": round(float(np.quantile(np.abs(off), 0.999)), 2), "most": round(float(np.abs(off).max()), 1),
                     **({"99.9_percent_of_the_heat_within": round(float(np.quantile(np.abs(off[warm]), 0.999)), 2)} if mode == "heat" else {}),
                     "groups_missing": sum(int((inside[c].reshape(g.SCR_ROWS, 320, 8).any(2) & (ok[:, c] == 0)).sum()) for c in range(3)),
                     "light_outside_the_field": sum(int(px[..., c][~inside[c]].any()) for c in range(3))}
    meter = times(name)[f"light{eye}"] / lights[-2:][0].sum(dtype=np.float64) - 1       # what the microcontroller reads: the picture before the last
    return out, round(100 * float(meter), 2)


def times(name):
    return {k: (np.array(v, np.int64) if len(v) > 1 else int(v[0])) for k, *v in map(str.split, open(WORK / f"{name}.log")) if v}


def delay(name, eye, half=False):
    """From a pixel's arrival out of the camera's or the thermal core's link to the same place's departure to the screen, us."""
    t, unit, core = times(name), unit_of(name), unit_of(name).core
    y, x = np.mgrid[0:g.SCR_ROWS:4, 0:g.SCR_COLS:4]
    a = g.screen_sees(x, y, "green", unit.eyepiece)
    sent = t[f"out{eye}"][y] + x % 1280
    field, pixel = path.lit("green", unit.skip, eyepiece=unit.eyepiece)[::4, ::4], (0.275, 0.25)[eye]                 # clocks for a pixel: the left link makes pauses
    u, v = unit.camera(eye, *a)
    ok = field & (v > 0) & (v < unit.rows - 1)
    row = np.where(ok, np.round(v), 0).astype(int) + 1
    cam = sent - (t[f"in{eye}"][(row + 1) // 2] - (g.CAM_ALL // 2 - 1 - (u + g.CAM_SIDE) / 2) * pixel if half else
                  t[f"in{eye}"][row] - (g.CAM_ALL - 1 - u - g.CAM_SIDE) * pixel)
    tu, tv = unit.thermal(eye, *a)
    ok2 = field & (tv > 1) & (tv < core.rows - 2) & (tu > 1) & (tu < core.cols - 2)
    hot = sent - (t["heat"][np.where(ok2, np.round(tv), 0).astype(int)] - (core.cols - 1 - tu) * 5.5)
    three = lambda q: [round(float(f(q)) / g.CLOCK * 1e6, 1) for f in (np.min, np.mean, np.max)]
    return {"camera_to_screen_link": three(cam[ok]), "thermal_to_screen_link": three(hot[ok2])}


def said_of_the_core(name, about):
    """What the microcontroller hears of the thermal core's last picture: how many rows the one before had, and how many us later than wanted it came."""
    came, frame = times(name)["core"], about["registers"]["FRAME"]
    late = ((came >> 12) * 4 - about["heat_due"] + frame // 2) % frame - frame // 2
    return {"rows": came & 4095, "late_us": round(late / g.CLOCK * 1e6, 1)}


def grid_errors(eye):
    """Where the grid's lines appear through the lens, against where they stand in front of the goggle: mrad."""
    px, _ = screens("grid", 0, eye)
    s = np.linspace(-0.4, 0.4, 81)
    out = {}
    upright = [(x, y) for x in range(-35, 36, 5) for y in (-21.5, *np.arange(-17.5, 18, 5), 21.5) if np.hypot(abs(x) + 0.5, y) < g.FIELD]     # the picture ends at 22.6
    level = [(x, y) for y in range(-20, 21, 5) for x in np.arange(-32.5, 33, 5) if np.hypot(x, abs(y) + 0.5) < g.FIELD]
    for colour in g.COLOURS:
        off = []
        for points, across in ((upright, 0), (level, 1)):
            p = np.array(points, float)
            ax, ay = (p[:, i][:, None] + (s if i == across else 0 * s) for i in (0, 1))
            b = path.look(px, ax, ay, colour)
            b = np.maximum(b - (b[:, :1] + b[:, -1:]) / 2 - 12, 0)
            off.append((b * s).sum(1) / b.sum(1) * MRAD)
        off = np.concatenate(off)
        out[colour] = {"mean": round(float(off.mean()), 3), "rms": round(float(np.sqrt((off ** 2).mean())), 3), "most": round(float(np.abs(off).max()), 3)}
    return out


def boar():
    """Points on the back and the belly of the boar, and 141 points in 0.7 degrees across its border there, from inside to outside."""
    cx, cy, rx, ry = scene.BOAR[0]
    a = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    x, y = cx + rx * np.cos(a), cy + ry * np.sin(a)
    n = np.stack([np.cos(a) / rx, np.sin(a) / ry], 1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    free = np.min([scene._oval(x, y, *p) for p in scene.BOAR[1:]], 0) > 0.25
    s = np.linspace(-0.35, 0.35, 141)
    return n[free], s, (x[free, None] + n[free, :1] * s, y[free, None] + n[free, 1:] * s)


def boar_errors(eye):
    """How far the warm shape of the boar lies from the boar itself, in the picture that shows heat only: mrad to the right and down."""
    n, s, at = boar()
    b = path.look(screens("modes-b", 0, eye)[0], *at, "green")
    half = (b[:, :20].mean(1) + b[:, -20:].mean(1)) / 2
    k = (b > half[:, None]).sum(1)                                              # the profile falls from warm to cold
    fit, *_ = np.linalg.lstsq(np.c_[n, np.ones(len(n))], s[np.clip(k, 0, 140)], rcond=None)
    return [round(float(f) * MRAD, 2) for f in fit[:2]]


def widths(eye):
    """How wide the outline round the boar appears, and the red dot of the sight, which is 3 mrad in the scene: at half brightness, mrad."""
    px = screens("modes-a", 2, eye)[0]
    n, s, at = boar()
    b = path.look(px, *at, "red") - path.look(px, *at, "blue")                  # the line is amber, everything else grey
    line = (b > b.max(1, keepdims=True) / 2).sum(1) * (s[1] - s[0]) * MRAD
    px = screens("modes-b", 1, eye)[0]
    x, y, _ = scene.DOT
    s = np.linspace(-0.4, 0.4, 161)
    b = [path.look(px, x + s * (1 - i), y + s * i, "green") for i in (0, 1)]
    dot = [float(((q - q[:20].mean()) > (q.max() - q[:20].mean()) / 2).sum() * (s[1] - s[0]) * MRAD) for q in b]
    return {"outline_mean": round(float(line.mean()), 2), "outline_95_percent": round(float(np.quantile(line, 0.95)), 2), "dot": [round(d, 2) for d in dot]}


def table_errors(unit):
    """What the tables' straight lines between points cost, against the lens itself, within the field: mrad."""
    out = {}
    y, x = np.mgrid[0:g.SCR_ROWS:3, 0:g.SCR_COLS:3]
    lens = 0
    for c, colour in enumerate(g.COLOURS):
        nu, nv = tables.lens_nodes(unit, 0)
        u, v = unit.camera(0, *g.screen_sees(x, y, colour, unit.eyepiece))
        off = np.hypot(path.between(nu[c], x, y) - u, path.between(nv[c], x, y) - v)[path.lit(colour, unit.skip, unit.blue, unit.eyepiece)[::3, ::3]]
        lens = max(lens, off.max())
    out["lens"] = round(lens / g.CAM_K * MRAD, 3)
    k, n = np.mgrid[0:unit.rows // 2:3, 0:g.CAM_COLS // 2:3]
    nu, nv = tables.heat_nodes(unit, 0)
    u, v = unit.thermal(0, *unit.camera_sees(0, 2 * n + 1, 2 * k + 1))
    ok = (u > 0) & (u < unit.core.cols - 1) & (v > 0) & (v < unit.core.rows - 1)
    out["heat"] = round(float(np.hypot(path.between(nu, n, k) - u, path.between(nv, n, k) - v)[ok].max()) / unit.core.k * MRAD, 3)
    return out


def pictures():
    from PIL import Image, ImageDraw, ImageFont
    PICTURES.mkdir(parents=True, exist_ok=True)
    JPEG = {"quality": 90, "subsampling": 0}
    px = [screens("modes-a", 0, e)[0] for e in (0, 1)]
    both = np.concatenate([np.concatenate([p, np.zeros((g.SCR_ROWS, 60, 3), np.uint8)], 1) for p in px], 1)[:, :-60]
    Image.fromarray(both).resize((both.shape[1] * 3 // 8, both.shape[0] * 3 // 8), Image.LANCZOS).save(PICTURES / "screens.jpg", **JPEG)
    font = ImageFont.load_default(26)
    for file, name, frame, text in (("view-low-light", "modes-b", 1, "Low light alone"), ("view-heat", "modes-a", 0, "Heat laid over it"),
                                    ("view-highlight", "modes-a", 1, "Only what is hot"), ("view-outline", "modes-a", 2, "Outline of what is hot"),
                                    ("view-heat-only", "modes-b", 0, "Heat alone")):
        im = Image.fromarray(np.round(path.view(screens(name, frame, 0)[0])).astype(np.uint8))
        ImageDraw.Draw(im).text((720, 958), text, font=font, fill=(215, 215, 215), anchor="ms")
        im.save(PICTURES / f"{file}.jpg", **JPEG)

    # A part of a night by starlight, from a walking head, equally bright: a single picture smoothed over 3 x 3 pixels, and the noise reduction.
    # The same under clouds, from a head that is still: exposed for one picture at a time, and for four
    lift, where = STARS["noise"]["NR_LIFT"], path.places(UNIT, 0)
    for file, level, head, what, more in (("starlight-one", STARLIGHT, "walking_1", "one", 1 << lift), ("starlight-clean", STARLIGHT, "walking_1", "shown", 1),
                                          ("clouds-one", CLOUDS, "standing_1", "shown", 5), ("clouds-four", CLOUDS, "standing_4", "shown", 5)):
        x = mend.mend(np.load(WORK / f"clean_{level}_{head}.npz")[what], tables.START["BLACK"], STARS["hot"])
        x = path.corrected(x, smooth=STARS["smooth"], gain=STARS["gain"] * more, half=True)
        seen = path.view(path.draw(where, x, np.zeros((UNIT.rows // 2, g.CAM_COLS // 2), np.float32), "low-light", skip=UNIT.skip, blue=UNIT.blue), 30, 12, 8)
        Image.fromarray(np.round(seen.mean(-1)).astype(np.uint8)).save(PICTURES / f"{file}.png")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--quick", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.check:
        old = json.loads(RESULT.read_text())
        sys.exit(0 if old["design"] == stamp() else "gateware/docs/simulation.json is older than the design: run gateware/sim/run.py")
    WORK.mkdir(exist_ok=True)
    eyes = "left", "right"
    with cf.ProcessPoolExecutor(min(4, os.cpu_count())) as pool:
        jobs = [pool.submit(build, "goggle", "tb.cpp"), pool.submit(core, "night")]
        jobs += [] if a.quick else [pool.submit(night.Night.draw), pool.submit(build, "calm_bench", "tb_calm.cpp"), pool.submit(core, "other"), pool.submit(core, "bench"), pool.submit(build, "heat_bench", "tb_heat.cpp")]
        jobs += [pool.submit(camera, e, w) for w in (("night", "grid") if a.quick else ("night", "grid", "other", "bench")) for e in (0, 1)]
        lines, cuts = pool.submit(small, "top", "tb_top.cpp"), pool.submit(small, "rows_bench", "tb_rows.cpp")
        for j in jobs:
            j.result()
        moved, moved_2 = (None, None) if a.quick else ([s.result() for s in both] for both in [[pool.submit(starlight, e, w) for e in (0, 1)] for w in ("stars", "other-stars")])
        runs = {"modes-a": pool.submit(play, "modes-a", "night", ["heat"] if a.quick else ["heat", "highlight", "outline"], 3, **SIGNED),
                "grid": pool.submit(play, "grid", "grid", ["low-light"], 1, **DAY)}
        if not a.quick:
            runs["stars"] = pool.submit(play, "stars", "stars", ["low-light", "same", "same"], 2, shifts=moved, **STARS)
            runs["modes-b"] = pool.submit(play, "modes-b", "night", ["heat-only", "low-light", "heat", "heat"], 3, 4, **DAY)
            runs["other"] = pool.submit(play, "other", "other", ["heat", "same", "same", "same"], 3, gone=5, unsteady=3, **SIGNED)
            runs["other-stars"] = pool.submit(play, "other-stars", "other-stars", ["low-light", "same"], 2, shifts=moved_2, **STARS)
            runs["bench"] = pool.submit(play, "bench", "bench", ["heat", "same"], 5, shakes=SHAKES, **DAY)       # its core answers later
            spread = {f"{u.core.cols} x {u.core.rows}": pool.submit(tone, what) for what, u in (("night", UNIT), ("bench", BENCH))}
            by_itself = pool.submit(noise.alone, STARLIGHT, OTHER, {k: int(r["address"], 0) for k, r in tables.REGS.items()})
            cleaner = [pool.submit(noise.clean, level, head, UNIT, **more) for level, head, more in NIGHTS]
        about = {k: r.result() for k, r in runs.items()}
        shown = [("modes-a", "night", m, SIGNED, None) for m in enumerate(["heat"] if a.quick else ["heat", "highlight", "outline"])]
        if not a.quick:
            shown += [("modes-b", "night", m, DAY, None) for m in enumerate(["heat-only", "low-light"])]
            shown += [("stars", "stars", (i, "low-light", i + 1, "starlight" + title), STARS, moved)
                      for i, title in enumerate(["", ", the camera still exposing", ", exposed for two pictures"])]
            shown += [("other", "other", (i, "heat", eyes_with, "another goggle" + title), SIGNED, None)
                      for i, eyes_with, title in ((3, (0, 1), ""), (0, (), ", its cameras not steady yet"), (2, (1,), ", its left camera missing"))]
            shown += [("other-stars", "other-stars", (0, "low-light", 1, "another goggle by starlight"), STARS, moved_2)]
            shown += [("bench", "bench", (i, "heat", 0, "a thermal core of 320 x 256" + title), DAY, None) for i, title in enumerate(["", ", its next picture"])]
        drawn = {}
        for run in dict.fromkeys(s[0] for s in shown):
            mine = [s for s in shown if s[0] == run]
            for e in (0, 1):
                drawn[run, e] = pool.submit(compare, run, mine[0][1], [s[2] for s in mine], e, *mine[0][3:])
        result = {"about": "Results of gateware/sim/run.py", "design": stamp(), "made_with": about["modes-a"], "control_works": lines.result(), "rows_cut_out_as_they_should": cuts.result(), "against_the_exact_calculation": {},
                  "delay_us_least_mean_most": {eyes[e]: delay("modes-a", e) for e in (0, 1)}, "thermal_rows_late": times("modes-a")["late"],
                  "the_fpga_says_of_the_core": said_of_the_core("modes-a", about["modes-a"]),
                  "grid_off_mrad": {eyes[e]: grid_errors(e) for e in (0, 1)}, "tables_off_mrad": table_errors(UNIT), "light_meter_off_percent": {}}
        for (run, e), job in drawn.items():
            modes, meter = job.result()
            for mode, d in modes.items():
                result["against_the_exact_calculation"].setdefault(mode, {})[eyes[e]] = d
            if run in ("modes-a", "stars"):
                result["light_meter_off_percent"][("starlight, " if run == "stars" else "") + eyes[e]] = meter
        if not a.quick:
            for e in (0, 1):
                result["delay_us_least_mean_most"][eyes[e]]["camera_to_screen_link_by_starlight"] = delay("stars", e, True)["camera_to_screen_link"]
            result["rows"] = {}
            for name, unit in (("this goggle", UNIT), ("another goggle", OTHER), ("the bench's", BENCH)):
                set_to, wants = (unit.whole, unit.skip, unit.pause, unit.blue), tables.choose(unit)
                result["rows"][name] = {"in_a_camera_frame": set_to[0], "left_out_above_and_below": set_to[1], "empty_between_two_pictures": set_to[2],
                                        "best": (unit.whole, unit.skip, unit.pause, unit.blue) == set_to,
                                        "memory_needed": {f"{whole}, {skip} left out": round(float(v), 2) if np.isfinite(v) else None for (whole, skip), v in wants.items()}}
            result["another_goggle"] = {"made_with": about["other"], "by_starlight": {e: about["other-stars"][e] for e in eyes}, "tables_off_mrad": table_errors(OTHER),
                                        "delay_us_least_mean_most": {eyes[e]: delay("other", e) for e in (0, 1)},
                                        "rows_late": sum(times(r)[k] for r in ("other", "other-stars") for k in ("late", "past_late"))}
            result["core_of_320_x_256"] = {"made_with": about["bench"], "lens": f"{BENCH.core.focal} mm", "tables_off_mrad": table_errors(BENCH),
                                           "delay_us_least_mean_most": {eyes[e]: delay("bench", e) for e in (0, 1)}, "rows_late": times("bench")["late"],
                                           "eyepiece": BENCH.eyepiece, "too_early_and_too_late_by_us": SHAKES, "the_fpga_says_of_it": said_of_the_core("bench", about["bench"])}
            result["thermal_pixels_not_as_calculated"] = {k: v.result() for k, v in spread.items()}
            result["width_mrad"] = {eyes[e]: widths(e) for e in (0, 1)}
            result["heat_off_mrad_right_and_down"] = {eyes[e]: boar_errors(e) for e in (0, 1)}
            result["core_lost_leaves_the_low_light_picture"] = all((screens("modes-b", 3, e)[0] == screens("modes-b", 1, e)[0]).all() for e in (0, 1))
            t = times("stars")
            result["noise_reduction"] = {"rows_late": t["past_late"], "both_eyes_have_a_past": t["averages"] == 3, "alone": by_itself.result(),
                                         "electrons_off": [c.result() for c in cleaner]}
            pictures()
    print(json.dumps(result, indent=1))
    bad = [f"{m}, {e}: {k} is {d[k]}" for m, both in result["against_the_exact_calculation"].items() for e, d in both.items()
           for k, most in (("rms", 1), ("99.9_percent_within", 4), ("99.9_percent_of_the_heat_within", 4), ("groups_missing", 0), ("light_outside_the_field", 0)) if d.get(k, 0) > most]
    bad += [f"grid, {e}, {c}: {d['most']} mrad off" for e, r in result["grid_off_mrad"].items() for c, d in r.items() if d["most"] > 1]
    bad += ["the lines to cameras, screens, core and lights"] * (not result["control_works"]) + ["the rows that are cut out"] * (not result["rows_cut_out_as_they_should"])
    bad += [f"light meter, {k}: {v} % off" for k, v in result["light_meter_off_percent"].items() if abs(v) > 3]
    bad += ["thermal rows came too late"] * (result["thermal_rows_late"] > 0)
    told = [(result["the_fpga_says_of_the_core"], UNIT, 0)] + ([] if a.quick else [(result["core_of_320_x_256"]["the_fpga_says_of_it"], BENCH, SHAKES)])
    bad += [f"the FPGA says of a thermal core: {t}" for t, u, off in told if t["rows"] != u.core.rows or abs(abs(t["late_us"]) - off) > 0.4]
    if not a.quick:
        bad += [f"outline, {e}: {d['outline_95_percent']} mrad wide" for e, d in result["width_mrad"].items() if d["outline_95_percent"] > 2]     # AIM-3
        bad += [f"heat, {e}: {d} mrad off" for e, d in result["heat_off_mrad_right_and_down"].items() if np.hypot(*d) > 1]
        bad += ["a lost thermal core changes the picture"] * (not result["core_lost_leaves_the_low_light_picture"])
        o = result["another_goggle"]
        bad += [f"the other goggle: {o['rows_late']} rows late"] * (o["rows_late"] > 0) + [f"{k}: another number of rows would be better" for k, d in result["rows"].items() if not d["best"]]
        bad += [f"thermal core of {k}: {n} pixels not as calculated" for k, n in result["thermal_pixels_not_as_calculated"].items() if n]
        bad += ["the smaller thermal core: rows late"] * (result["core_of_320_x_256"]["rows_late"] > 0)
        n = result["noise_reduction"]
        bad += ["noise reduction: rows late"] * (n["rows_late"] > 0) + ["noise reduction: no picture to average with"] * (not n["both_eyes_have_a_past"])
        bad += [f"noise reduction: {n['alone']['pixels_wrong']} pixels not as in the model"] * (n["alone"]["pixels_wrong"] > 0)
        bad += ["the cameras are told to send other pictures than asked for"] * (not n["alone"]["held_back_as_asked"])
        bad += [f"noise reduction: worth only {c['as_if_light_times']} times the light, {c['head']} at {c['electrons']} electrons" for c in n["electrons_off"]
                if c["as_if_light_times"] < 4]
        RESULT.write_text(json.dumps(result, indent=1) + "\n")
    sys.exit("\n".join(["Not as it should be:"] + bad) if bad else 0)


if __name__ == "__main__":
    main()

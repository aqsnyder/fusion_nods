#!/usr/bin/env python3
"""Runs the whole picture path in simulation, at full size and in real time, and measures what comes out.

    python3 run.py            # everything, about five minutes on four cores; writes ../docs/simulation.json and the pictures
    python3 run.py --quick    # the night scene and the grid only, about two minutes; writes nothing
    python3 run.py --check    # is simulation.json about the design as it is now?

Needs Verilator 5 and numpy, and Pillow for the pictures. Four runs: two through the display modes, one of them ending with a thermal
core that stops, one in the darkest night with the filter on, and one of a grid for measuring where things appear. Before them a short
one of the control over SPI and of the sync lines.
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
import goggle as g  # noqa: E402
import path  # noqa: E402
import scene  # noqa: E402
import tables  # noqa: E402

WORK = HERE / "work_run"
RESULT = ROOT / "docs/simulation.json"
PICTURES = ROOT.parent / "docs/assets/img/gateware"
UNIT = g.Unit()
MRAD = np.pi / 0.18
SCREEN, GROUPS = 2 * g.SCR_ROWS * g.SCR_COLS * 3, 2 * g.SCR_ROWS * 960
NIGHT = {"smooth": 0, "gain": 256}
DARK = {"smooth": 64, "gain": 512, "half": True}    # an eighth of the light: the cameras add 2 x 2 pixels, twice the gain, filter on
FILES = ["rtl/**/*.sv", "model/*.py", "model/lens.json", "regs/*.csv", "sim/*.py", "sim/*.cpp"]


def stamp():
    h = hashlib.sha256()
    for p in sorted(p for f in FILES for p in ROOT.glob(f)):
        h.update(p.relative_to(ROOT).as_posix().encode() + p.read_bytes())
    return h.hexdigest()[:16]


def build(top, bench):
    rtl = sorted(ROOT.glob("rtl/*/*.sv"), key=lambda p: (not p.stem.endswith("_pkg"), p.stem != "goggle_pkg", str(p)))
    cmd = ["verilator", "--cc", "--exe", "--build", "-j", "4", "-O3", "--x-assign", "fast", "--x-initial", "fast", "--noassert",
           "--top-module", top, "-Wno-fatal", "-Wno-lint", "-Wno-DECLFILENAME", "-CFLAGS", "-O2", "--Mdir", str(WORK / top),
           *map(str, rtl), str(HERE / bench), "-o", "tb"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stdout[-3000:] + r.stderr[-3000:])


def control():
    build("top", "tb_top.cpp")
    r = subprocess.run([str(WORK / "top/tb")], capture_output=True, text=True)
    print(r.stdout, file=sys.stderr)
    return r.returncode == 0


def camera(eye, what):
    """What a camera sends: a row more above and below than the picture has, black level 200, with noise. In the dark it adds 2 x 2."""
    half = what == "dark"
    u, v = np.meshgrid(np.arange(-320, 3520), np.arange(-2, 2162) if half else np.arange(-1, 2161))
    out = []
    for a in range(0, len(u), 256):
        at = UNIT.camera_sees(eye, u[a:a + 256], v[a:a + 256])
        if what == "grid":
            out.append(200 + scene.grid(*at))
            continue
        light = scene.light(*at) * (0.75 if half else 6)
        if half:
            light = light.reshape(len(light) // 2, 2, -1, 2).sum((1, 3))
        noise = np.random.default_rng(100 + 50 * eye + a).standard_normal(light.shape, np.float32) * np.sqrt(light + 20)
        out.append(light + noise + 200)
    np.clip(np.round(np.concatenate(out)), 0, 4095).astype(np.uint16).tofile(WORK / f"{what}{eye}.raw")


def core():
    x, y = np.meshgrid(np.arange(g.THM_COLS), np.arange(g.THM_ROWS))
    h = scene.heat(*UNIT.thermal_sees(x, y)) + np.random.default_rng(1).normal(0, 1.5, x.shape)
    np.round(h).astype(np.uint16).tofile(WORK / "heat.raw")


def warmth():
    return np.fromfile(WORK / "heat.raw", np.uint16).reshape(g.THM_ROWS, g.THM_COLS)


def play(name, what, modes, frames, lost=None, **filter_):
    """One run of the simulation: the modes are shown one after the other, the first of them in frame number `frames`."""
    files = []
    for i, mode in enumerate(modes):
        f = WORK / f"{name}{i}.bin"
        words, report = tables.make(UNIT, mode, coldest=int(warmth().min()), **filter_)
        (words if mode != "same" else words[:0]).tofile(f)
        files += ["--then" if i else "--cfg", str(f)]
        if i == 0:
            about = report
    cmd = [str(WORK / "goggle/tb"), *files, "--left", str(WORK / f"{what}0.raw"), "--right", str(WORK / f"{what}1.raw"), "--heat", str(WORK / "heat.raw"),
           "--frames", str(frames), "--out", str(WORK / f"{name}.raw"), "--log", str(WORK / f"{name}.log")]
    subprocess.run(cmd + (["--lost", str(lost)] if lost else []) + (["--half", "1"] if filter_.get("half") else []), check=True)
    return about


def screens(name, frame, eye):
    """A screen as the FPGA drew it, and which groups of eight pixels were whole: rows, colours, groups."""
    at = frame * (SCREEN + GROUPS)
    f = WORK / f"{name}.raw"
    px = np.fromfile(f, np.uint8, SCREEN // 2, offset=at + eye * SCREEN // 2).reshape(g.SCR_ROWS, g.SCR_COLS, 3)
    ok = np.fromfile(f, np.uint8, GROUPS // 2, offset=at + SCREEN + eye * GROUPS // 2).reshape(g.SCR_ROWS, 3, 320)
    return px, ok


def compare(name, what, frames, eye, filter_):
    """Against the exact calculation. frames: number of the frame and its mode."""
    raw = np.fromfile(WORK / f"{what}{eye}.raw", np.uint16).reshape(-1, g.CAM_ALL // (2 if filter_.get("half") else 1))
    light = path.corrected(raw, **filter_)
    where = path.places(UNIT, eye)
    heat = path.spread(warmth(), warmth())
    inside = [path.lit(c) for c in g.COLOURS]
    out = {}
    for frame, mode in frames:
        layer = path.heat_layer(UNIT, eye, heat, mode == "outline") * (mode != "low-light")
        px, ok = screens(name, frame, eye)
        off = px - path.draw(where, light, layer, mode)
        off = np.concatenate([off[..., c][inside[c]] for c in range(3)])
        out[mode] = {"mean": round(float(off.mean()), 3), "rms": round(float(np.sqrt((off ** 2).mean())), 3),
                     "99.9_percent_within": round(float(np.quantile(np.abs(off), 0.999)), 2), "most": round(float(np.abs(off).max()), 1),
                     "groups_missing": sum(int((inside[c].reshape(g.SCR_ROWS, 320, 8).any(2) & (ok[:, c] == 0)).sum()) for c in range(3)),
                     "light_outside_the_field": sum(int(px[..., c][~inside[c]].any()) for c in range(3))}
    return out


def times(name):
    return {k: (np.array(v, np.int64) if len(v) > 1 else int(v[0])) for k, *v in map(str.split, open(WORK / f"{name}.log")) if v}


def light_meter(name, what, eye, filter_):
    """What the microcontroller reads as the picture's brightness, against its mean: how far off, in percent."""
    raw = np.fromfile(WORK / f"{what}{eye}.raw", np.uint16).reshape(-1, g.CAM_ALL // (2 if filter_.get("half") else 1))
    light = path.corrected(raw, **filter_)
    return round(100 * float(times(name)[f"light{eye}"] / light.sum(dtype=np.float64) - 1), 2)


def delay(name, eye, half=False):
    """From a pixel's arrival out of the camera's or the thermal core's link to the same place's departure to the screen, us."""
    t = times(name)
    y, x = np.mgrid[0:g.SCR_ROWS:4, 0:g.SCR_COLS:4]
    a = g.screen_sees(x, y, "green")
    sent = t[f"out{eye}"][y] + x % 1280
    field = path.lit("green")[::4, ::4]
    u, v = UNIT.camera(eye, *a)
    ok = field & (v > 0) & (v < g.CAM_ROWS - 1)
    row = np.where(ok, np.round(v), 0).astype(int) + 1
    cam = sent - (t[f"in{eye}"][(row + 1) // 2] - (g.CAM_ALL // 2 - 1 - (u + 320) / 2) * 0.275 if half else
                  t[f"in{eye}"][row] - (g.CAM_ALL - 1 - u - 320) * 0.275)
    tu, tv = UNIT.thermal(eye, *a)
    ok2 = field & (tv > 1) & (tv < g.THM_ROWS - 2) & (tu > 1) & (tu < g.THM_COLS - 2)
    hot = sent - (t["heat"][np.where(ok2, np.round(tv), 0).astype(int)] - (g.THM_COLS - 1 - tu) * 5.5)
    three = lambda q: [round(float(f(q)) / g.CLOCK * 1e6, 1) for f in (np.min, np.mean, np.max)]
    return {"camera_to_screen_link": three(cam[ok]), "thermal_to_screen_link": three(hot[ok2])}


def grid_errors(eye):
    """Where the grid's lines appear through the lens, against where they stand in front of the goggle: mrad."""
    px, _ = screens("grid", 0, eye)
    s = np.linspace(-0.4, 0.4, 81)
    out = {}
    upright = [(x, y) for x in range(-35, 36, 5) for y in np.arange(-22.5, 23, 5) if np.hypot(abs(x) + 0.5, y) < g.FIELD]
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


def table_errors():
    """What the tables' straight lines between points cost, against the lens itself, within the field: mrad."""
    out = {}
    y, x = np.mgrid[0:g.SCR_ROWS:3, 0:g.SCR_COLS:3]
    lens = 0
    for c, colour in enumerate(g.COLOURS):
        nu, nv = tables.lens_nodes(UNIT, 0)
        u, v = UNIT.camera(0, *g.screen_sees(x, y, colour))
        off = np.hypot(path.between(nu[c], x, y) - u, path.between(nv[c], x, y) - v)[path.lit(colour)[::3, ::3]]
        lens = max(lens, off.max())
    out["lens"] = round(lens / g.CAM_K * MRAD, 3)
    k, n = np.mgrid[0:g.CAM_ROWS // 2:3, 0:g.CAM_COLS // 2:3]
    nu, nv = tables.heat_nodes(UNIT, 0)
    u, v = UNIT.thermal(0, *UNIT.camera_sees(0, 2 * n + 1, 2 * k + 1))
    ok = (u > 0) & (u < g.THM_COLS - 1) & (v > 0) & (v < g.THM_ROWS - 1)
    out["heat"] = round(float(np.hypot(path.between(nu, n, k) - u, path.between(nv, n, k) - v)[ok].max()) / g.THM_K * MRAD, 3)
    return out


def pictures():
    from PIL import Image, ImageDraw, ImageFont
    PICTURES.mkdir(parents=True, exist_ok=True)
    px = [screens("modes-a", 0, e)[0] for e in (0, 1)]
    both = np.concatenate([np.concatenate([p, np.zeros((g.SCR_ROWS, 60, 3), np.uint8)], 1) for p in px], 1)[:, :-60]
    Image.fromarray(both).resize((both.shape[1] * 3 // 8, both.shape[0] * 3 // 8), Image.LANCZOS).save(PICTURES / "screens.png")
    font = ImageFont.load_default(26)
    for file, name, frame, text in (("view-low-light", "modes-b", 1, "Low light alone"), ("view-heat", "modes-a", 0, "Heat laid over it"),
                                    ("view-highlight", "modes-a", 1, "Only what is hot"), ("view-outline", "modes-a", 2, "Outline of what is hot"),
                                    ("view-heat-only", "modes-b", 0, "Heat alone")):
        im = Image.fromarray(np.round(path.view(screens(name, frame, 0)[0])).astype(np.uint8))
        ImageDraw.Draw(im).text((720, 958), text, font=font, fill=(215, 215, 215), anchor="ms")
        im.save(PICTURES / f"{file}.png")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--quick", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.check:
        old = json.loads(RESULT.read_text())
        sys.exit(0 if old["design"] == stamp() else "gateware/docs/simulation.json is older than the design: run gateware/sim/run.py")
    WORK.mkdir(exist_ok=True)
    with cf.ProcessPoolExecutor(min(4, os.cpu_count())) as pool:
        jobs = [pool.submit(build, "goggle", "tb.cpp"), pool.submit(core)] + [pool.submit(camera, e, w) for w in ("night", "grid") + (() if a.quick else ("dark",)) for e in (0, 1)]
        spi = pool.submit(control)
        for j in jobs:
            j.result()
        runs = {"modes-a": pool.submit(play, "modes-a", "night", ["heat"] if a.quick else ["heat", "highlight", "outline"], 3, **NIGHT),
                "grid": pool.submit(play, "grid", "grid", ["low-light"], 1, **NIGHT)}
        if not a.quick:
            runs["modes-b"] = pool.submit(play, "modes-b", "night", ["heat-only", "low-light", "heat", "heat"], 3, 4, **NIGHT)
            runs["dark"] = pool.submit(play, "dark", "dark", ["low-light"], 2, **DARK)
        about = {k: r.result() for k, r in runs.items()}["modes-a"]
        shown = {"modes-a": [(0, "heat"), (1, "highlight"), (2, "outline")][:1 if a.quick else 3], "modes-b": [(0, "heat-only"), (1, "low-light")]}
        drawn = {(n, e): pool.submit(compare, n, "night", shown[n], e, NIGHT) for n in shown if n in runs for e in (0, 1)}
        if not a.quick:
            drawn |= {("dark", e): pool.submit(compare, "dark", "dark", [(0, "low-light")], e, DARK) for e in (0, 1)}
        eyes = ("left", "right")
        result = {"about": "Results of gateware/sim/run.py", "design": stamp(), "made_with": about, "control_works": spi.result(), "against_the_exact_calculation": {},
                  "delay_us_least_mean_most": {eyes[e]: delay("modes-a", e) for e in (0, 1)}, "thermal_rows_late": times("modes-a")["late"],
                  "grid_off_mrad": {eyes[e]: grid_errors(e) for e in (0, 1)}, "tables_off_mrad": table_errors()}
        for (n, e), job in drawn.items():
            for mode, d in job.result().items():
                result["against_the_exact_calculation"].setdefault("darkest night" if n == "dark" else mode, {})[eyes[e]] = d
        meters = {(n, e): pool.submit(light_meter, n, w, e, f) for n, w, f in (("modes-a", "night", NIGHT), ("dark", "dark", DARK)) if n in runs for e in (0, 1)}
        result["light_meter_off_percent"] = {("darkest night, " if n == "dark" else "") + eyes[e]: m.result() for (n, e), m in meters.items()}
        if not a.quick:
            for e in (0, 1):
                result["delay_us_least_mean_most"][eyes[e]]["camera_to_screen_link_with_2x2"] = delay("dark", e, True)["camera_to_screen_link"]
            result["width_mrad"] = {eyes[e]: widths(e) for e in (0, 1)}
            result["heat_off_mrad_right_and_down"] = {eyes[e]: boar_errors(e) for e in (0, 1)}
            result["core_lost_leaves_the_low_light_picture"] = all((screens("modes-b", 3, e)[0] == screens("modes-b", 1, e)[0]).all() for e in (0, 1))
            pictures()
    print(json.dumps(result, indent=1))
    bad = [f"{m}, {e}: {k} is {d[k]}" for m, both in result["against_the_exact_calculation"].items() for e, d in both.items()
           for k, most in (("rms", 1), ("99.9_percent_within", 4), ("groups_missing", 0), ("light_outside_the_field", 0)) if d[k] > most]
    bad += [f"grid, {e}, {c}: {d['most']} mrad off" for e, r in result["grid_off_mrad"].items() for c, d in r.items() if d["most"] > 1]
    bad += ["control over SPI"] * (not result["control_works"])
    bad += [f"light meter, {k}: {v} % off" for k, v in result["light_meter_off_percent"].items() if abs(v) > 1]
    bad += ["thermal rows came too late"] * (result["thermal_rows_late"] > 0)
    if not a.quick:
        bad += [f"outline, {e}: {d['outline_95_percent']} mrad wide" for e, d in result["width_mrad"].items() if d["outline_95_percent"] > 2]     # AIM-3
        bad += [f"heat, {e}: {d} mrad off" for e, d in result["heat_off_mrad_right_and_down"].items() if np.hypot(*d) > 1]
        bad += ["a lost thermal core changes the picture"] * (not result["core_lost_leaves_the_low_light_picture"])
        RESULT.write_text(json.dumps(result, indent=1) + "\n")
    sys.exit("\n".join(["Not as it should be:"] + bad) if bad else 0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Makes the calibration of one goggle: an image for the microcontroller's flash with everything that isn't the same in the next one, and with
what the makers of the screen and of the camera sensor don't allow to be published.

    python3 tools/calibration.py OUT.bin [--goggle tools/goggle.toml aligned.toml] [--private firmware/private]

goggle.toml holds what is measured on the bench, and what ../calibration/align.py finds out from photographs through the eyepieces it writes into a file of
the same kind. What stands in a later file counts. The folder of private files holds
    screen.toml     start, stop: lists of messages, each the device's address and its bytes; a number alone is a pause in ms.
                    levels: eight such lists, from the darkest to the brightest. How many rows the screen shows hangs on the lenses, so in place of a
                    byte a message may say "rows high", "rows low", and in the same way "first ...", "last ..." and "pause ...": see filled()
    camera.csv      register, value: what Sony recommends. A public driver for Linux has it in its tables common_regs and common_normal_mode. What
                    drivers/camera.c sets by itself doesn't belong in it: see recommended()
The FPGA's tables come from gateware/model/tables.py. How the image is built up is said in app/unit.h and app/unit.c.
"""
import argparse
import csv
import json
import pathlib
import re
import struct
import sys
import tomllib
import zlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "gateware/model"), str(HERE.parent)]
import build  # noqa: E402
import calm  # noqa: E402
import goggle as g  # noqa: E402
import signs  # noqa: E402
import tables  # noqa: E402

MAGIC, LAYOUT = b"FNOD", build.layout()
UNIT, WORDS, FUSION, SCREEN, CAMERA = range(1, 6)       # enum block in app/unit.h
COMMON, DAY, NIGHT = range(3)                           # enum tables in app/tables.h
NIGHT_FILTER = 64                                       # softens the steps between the camera's 2 x 2 pixels: share of each neighbour in 1/256, as in gateware/sim/run.py
SCREEN_ROWS = 2560                                      # that a screen has. It shows the middle ones
MESSAGE = 32                                            # bytes in one to the screen, at most: fpga_say in drivers/fpga.c takes 38
# The firmware sets these by itself
OURS = {"CTRL", "HEAT_AT", "GAIN", "HEAT_LEFT", "HEAT_RIGHT", "SIGN_A", "SIGN_B", "LINES", "IRQ_AT", "FLOOD_ON", "SPOT_ON", "HOLD",
        "NR_MOST", "NR_TIME_SHOT", "NR_TIME_READ", "NR_SPACE_SHOT", "NR_SPACE_READ", "NR_LIFT"}


def read(files):
    """All that these files say, the later ones before the earlier ones."""
    t = {}
    for f in files:
        for table, values in tomllib.loads(pathlib.Path(f).read_text()).items():
            t.setdefault(table, {}).update(values)
    return t


def optics(t):
    """The goggle as gateware/model/goggle.py knows it."""
    cams, thermal, eyes = [t["camera_left"], t["camera_right"]], t["thermal"], t.get("eyepieces", {})
    by_its_sheet, core = g.lens(*g.LENSES[t["cameras"]["lens"]]), g.Core(*g.CORES[thermal["core"]], *thermal["lens"])
    made = g.Unit([c["turn"] for c in cams], [c["off"] for c in cams], thermal["turn"], thermal["off"], thermal["distance"], [c.get("bend", by_its_sheet) for c in cams],
                  thermal.get("bend", g.STRAIGHT), eyes.get("fringe", ((0, 0), (0, 0))), eyes.get("bright", (1, 1)), core=core, eyepiece=eyes.get("kind", "custom"))
    tables.choose(made)
    return made


def written(goggle):
    """The other way round: what optics() reads."""
    n = lambda v: json.dumps(np.asarray(v, float).tolist())
    cams = "".join(f"[camera_{side}]\nturn = {n(goggle.cam_turn[e])}\noff = {n(goggle.cam_off[e])}\nbend = {n(goggle.cam_bend[e])}\n\n" for e, side in enumerate(("left", "right")))
    return f"""{cams}[thermal]
turn = {n(goggle.thm_turn)}
off = {n(goggle.thm_off)}
bend = {n(goggle.thm_bend)}
distance = {n(goggle.distance)}

[eyepieces]
kind = "{goggle.eyepiece}"
fringe = {n(goggle.fringe)}
bright = {n(goggle.bright)}
"""


def unit(t, goggle, due):
    """struct unit in app/unit.h. due: when the thermal core's first pixel is, by day and at night."""
    rad = np.radians
    near = goggle.core.k * np.degrees(0.031)            # the core stands 31 mm from each camera
    return struct.pack("<9ff f3f f2f4f40f I2ff 2f3I 2f 2f".replace(" ", ""), *np.ravel(t["imu"]["axes"]), t["imu"]["scale"], t["imu"]["late_us"], *rad(t["imu"]["zero"]),
                       np.degrees(g.CAM_K), *rad(goggle.cam_turn), *rad(goggle.cam_off).ravel(), *rad(goggle.cam_bend).ravel(),
                       t["cameras"]["turn_columns_round"] | t["cameras"]["turn_rows_round"] << 1, t["cameras"]["day_steps"], t["cameras"]["night_steps"],
                       t["cameras"]["night_noise"], near, goggle.distance, *due, round(goggle.core.first * g.CLOCK), t["screens"]["warmer"], t["screens"]["most"], *goggle.bright)


def runs(words):
    """Rows of words that follow each other: address, count, words. Tables first, then the registers."""
    out, words = [], sorted(words, key=lambda w: (w[0] < 0x10000, w[0]))
    for a, v in words:
        if out and out[-1][0] + len(out[-1]) - 2 == a:
            out[-1].append(v)
            out[-1][1] += 1
        else:
            out.append([a, 1, v])
    return np.array([x for r in out for x in r], np.uint32).tobytes()


def fpga(t, goggle):
    """What day and night have in common, what is only right by day, and at night. And when the thermal core's first pixel is due by day and at night."""
    sign = signs.picture(), signs.registers(t["signs"]["off"], t["signs"]["line_off"], light=t["signs"]["light"], eyepiece=goggle.eyepiece)
    keep = {int(r["address"], 0): n for n, r in tables.REGS.items() if n not in OURS}
    made, due = [], []
    for half in (False, True):
        words, about = tables.make(goggle, half=half, smooth=NIGHT_FILTER * half, noise=calm.settings() if half else None, sign=sign)
        due.append(about["heat_due"])
        w = {a: tables.START[n] for a, n in keep.items()} | {int(a): int(v) for a, v in words}
        made.append({a: v for a, v in w.items() if a in keep or (a >= 0x10000 and a >> 16 not in (tables.TABLE["FUSION"] >> 16, tables.TABLE["SIGNS"] >> 16))})
    hot = int(tables.REGS["HOT"]["address"], 0)             # at night the firmware sets it by itself, and has to get the day's back
    del made[1][hot]
    both = {a: v for a, v in made[0].items() if made[1].get(a) == v}
    return [both] + [{a: v for a, v in m.items() if a not in both} for m in made], due


def filled(messages, goggle):
    """Puts in which rows of its own the screen shows: the first and the last one, counted from 0, and how many. And how many empty ones the FPGA
    leaves between two pictures."""
    rows = len(goggle.shown)
    first = (SCREEN_ROWS - rows) // 2
    at = {f"{name} {part}": n >> 8 if part == "high" else n & 255 for name, n in (("first", first), ("last", first + rows - 1), ("rows", rows), ("pause", goggle.pause))
          for part in ("high", "low")}
    return [m if isinstance(m, int) else [at[b] if isinstance(b, str) else b for b in m] for m in messages]


def played(messages):
    """The bytes that drivers/screen.c plays."""
    out = b""
    for m in messages:
        if isinstance(m, int):
            assert 0 < m < 256, f"a pause of {m} ms"
            out += bytes([0, m])
        else:
            assert 1 < len(m) <= MESSAGE + 1, f"a message of {len(m) - 1} bytes"
            out += bytes([len(m) - 1, *m])
    return out + bytes(2)


def recommended(file):
    """The camera's further registers. The program writes them after its own ones and so would undo those: with the whole tables of a driver the camera
    would drive the lines of its sync, against the FPGA. And 0x303a would silence what it says of each picture, which the FPGA hands on. Only the clock
    may be another one, as on the bench."""
    rows = [[int(x, 0) for x in r] for r in csv.reader(open(file, newline="")) if r and r[0].strip()[0] in "0123456789"]
    own = re.search(r"ours\[\] = \{(.*?)\n\};", (HERE.parent / "drivers/camera.c").read_text(), re.S)[1]
    wrong = {a for a, _ in rows} & ({int(a, 16) for a in re.findall(r"\b0x3\w{3}\b", own)} - {0x3014} | {0x3000, 0x303a})
    assert not wrong, f"take out of {file.name}: {', '.join(f'{a:#x}' for a in sorted(wrong))}"
    return b"".join(struct.pack("<HB", a, v) for a, v in rows)


def image(files, private):
    t = read(files)
    goggle = optics(t)
    words, due = fpga(t, goggle)
    blocks = [(UNIT, 0, unit(t, goggle, due))]
    blocks += [(WORDS, i, runs(w.items())) for i, w in zip((COMMON, DAY, NIGHT), words)]
    blocks += [(FUSION, i, tables.fusion_table(m).astype("<u2").tobytes()) for i, m in enumerate(tables.MODES)]
    screen, camera = private / "screen.toml", private / "camera.csv"
    if screen.exists():
        s = tomllib.loads(screen.read_text())
        assert len(s["levels"]) == 8
        blocks += [(SCREEN, i, played(filled(m, goggle))) for i, m in enumerate([s["start"], s["stop"], *s["levels"]])]
    if camera.exists():
        blocks.append((CAMERA, 0, recommended(camera)))
    body = b"".join(struct.pack("<HHI", kind, item, len(b)) + b + bytes(-len(b) % 4) for kind, item, b in blocks) + bytes(8)
    return MAGIC + struct.pack("<III", LAYOUT, len(body), zlib.crc32(body)) + body, [n.name for n in (screen, camera) if not n.exists()]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", type=pathlib.Path)
    p.add_argument("--goggle", type=pathlib.Path, nargs="+", default=[HERE / "goggle.toml"])
    p.add_argument("--private", type=pathlib.Path, default=HERE.parent / "private")
    a = p.parse_args()
    made, missing = image(a.goggle, a.private)
    a.out.write_bytes(made)
    print(f"{a.out}: {len(made):,} bytes" + (f". Not in it, because they weren't there: {', '.join(missing)}" if missing else ""))

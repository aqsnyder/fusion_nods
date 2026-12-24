#!/usr/bin/env python3
"""Makes the calibration of one goggle: an image for the microcontroller's flash with everything that isn't the same in the next one, and with
what the makers of the screen and of the camera sensor don't allow to be published.

    python3 tools/calibration.py OUT.bin [--goggle tools/goggle.toml] [--private firmware/private]

goggle.toml holds what is measured on the bench. The folder of private files holds
    screen.toml     start, stop: lists of messages, each the device's address and its bytes; a number alone is a pause in ms.
                    levels: eight such lists, from the darkest to the brightest
    camera.csv      register, value: what Sony recommends beside the registers that drivers/camera.c knows
The FPGA's tables come from gateware/model/tables.py. How the image is built up is said in app/unit.h and app/unit.c.
"""
import argparse
import csv
import pathlib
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
MESSAGE = 32                                            # bytes in one to the screen, at most: fpga_say in drivers/fpga.c takes 38
# The firmware sets these by itself
OURS = {"CTRL", "GAIN", "HEAT_LEFT", "HEAT_RIGHT", "SIGN_A", "SIGN_B", "LINES", "IRQ_AT", "FLOOD_ON", "SPOT_ON", "HOLD",
        "NR_MOST", "NR_TIME_SHOT", "NR_TIME_READ", "NR_SPACE_SHOT", "NR_SPACE_READ", "NR_LIFT"}


def unit(t):
    """struct unit in app/unit.h."""
    rad = np.radians
    cams = [t["camera_left"], t["camera_right"]]
    near = g.THM_K * np.degrees(0.031)                  # the core stands 31 mm from each camera
    return struct.pack("<9ff f3f f2f4f I2ff 2f 2f".replace(" ", ""), *np.ravel(t["imu"]["axes"]), t["imu"]["scale"], t["imu"]["late_us"], *rad(t["imu"]["zero"]),
                       np.degrees(g.CAM_K), *rad([c["turn"] for c in cams]), *rad([c["off"] for c in cams]).ravel(),
                       t["cameras"]["turn_columns_round"] | t["cameras"]["turn_rows_round"] << 1, t["cameras"]["day_steps"], t["cameras"]["night_steps"],
                       t["cameras"]["night_noise"], near, t["thermal"]["distance"], t["screens"]["warmer"], t["screens"]["most"])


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


def fpga(t):
    """What day and night have in common, what is only right by day, and at night."""
    goggle = g.Unit([t[c]["turn"] for c in ("camera_left", "camera_right")], [t[c]["off"] for c in ("camera_left", "camera_right")],
                    t["thermal"]["turn"], t["thermal"]["off"], t["thermal"]["distance"])
    sign = signs.picture(), signs.registers(t["signs"]["off"], light=t["signs"]["light"])
    keep = {int(r["address"], 0): n for n, r in tables.REGS.items() if n not in OURS}
    made = []
    for half in (False, True):
        words, _ = tables.make(goggle, half=half, noise=calm.settings() if half else None, sign=sign)
        w = {a: tables.START[n] for a, n in keep.items()} | {int(a): int(v) for a, v in words}
        made.append({a: v for a, v in w.items() if a in keep or (a >= 0x10000 and a >> 16 not in (tables.TABLE["FUSION"] >> 16, tables.TABLE["SIGNS"] >> 16))})
    hot = int(tables.REGS["HOT"]["address"], 0)             # at night the firmware sets it by itself, and has to get the day's back
    del made[1][hot]
    both = {a: v for a, v in made[0].items() if made[1].get(a) == v}
    return [both] + [{a: v for a, v in m.items() if a not in both} for m in made]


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


def image(goggle, private):
    t = tomllib.loads(pathlib.Path(goggle).read_text())
    blocks = [(UNIT, 0, unit(t))]
    blocks += [(WORDS, i, runs(w.items())) for i, w in zip((COMMON, DAY, NIGHT), fpga(t))]
    blocks += [(FUSION, i, tables.fusion_table(m).astype("<u2").tobytes()) for i, m in enumerate(tables.MODES)]
    screen, camera = private / "screen.toml", private / "camera.csv"
    if screen.exists():
        s = tomllib.loads(screen.read_text())
        assert len(s["levels"]) == 8
        blocks += [(SCREEN, i, played(m)) for i, m in enumerate([s["start"], s["stop"], *s["levels"]])]
    if camera.exists():
        rows = [[int(x, 0) for x in r] for r in csv.reader(open(camera, newline="")) if r and r[0].strip()[0] in "0123456789"]
        blocks.append((CAMERA, 0, b"".join(struct.pack("<HB", a, v) for a, v in rows)))
    body = b"".join(struct.pack("<HHI", kind, item, len(b)) + b + bytes(-len(b) % 4) for kind, item, b in blocks) + bytes(8)
    return MAGIC + struct.pack("<III", LAYOUT, len(body), zlib.crc32(body)) + body, [n.name for n in (screen, camera) if not n.exists()]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", type=pathlib.Path)
    p.add_argument("--goggle", type=pathlib.Path, default=HERE / "goggle.toml")
    p.add_argument("--private", type=pathlib.Path, default=HERE.parent / "private")
    a = p.parse_args()
    made, missing = image(a.goggle, a.private)
    a.out.write_bytes(made)
    print(f"{a.out}: {len(made):,} bytes" + (f". Not in it, because they weren't there: {', '.join(missing)}" if missing else ""))

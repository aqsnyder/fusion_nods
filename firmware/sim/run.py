#!/usr/bin/env python3
"""Runs the firmware on this computer against a simulated goggle, and looks at what it does.

    python3 sim/run.py              # everything, which takes some minutes on four cores; writes ../docs/simulation.json
    python3 sim/run.py dusk keys    # only these; writes nothing
    python3 sim/run.py --check      # is simulation.json about the firmware as it is now?

Needs gcc, g++, numpy and Verilator, Pillow for the signs, and for "chip" what build.py needs and Unicorn (pip install unicorn).
main.cpp and updates.hpp say what each test is; the names here are the same, and a name after a colon is one way of it. Three things are held against the
calculations in gateware/model and gateware/sim, which the FPGA's code was held against as well: what stands in the FPGA's tables, the signs, and
how far the picture moves from one to the next while the head moves.

There are three goggles. Most tests run the firmware's source with a model of the FPGA. "same" runs it with the FPGA's real code as well, and
those that begin with "chip" run the finished programs, instruction by instruction, on a simulated microcontroller. The FPGA's small first design
is the real code in all three. For "wire" the adapter's program and tools/update.py run as well, joined to the goggle by a pipe: wire.py.
Those that begin with "other" are done with OTHER in gateware/model/goggle.py, whose lenses draw smaller: its cameras read fewer rows, more slowly.
"""
import argparse
import binascii
import collections
import concurrent.futures as cf
import csv
import functools
import hashlib
import json
import os
import pathlib
import socket
import struct
import subprocess
import sys
import threading
import time
import zlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
GATEWARE = ROOT.parent / "gateware"
sys.path[:0] = [str(GATEWARE / "model"), str(GATEWARE / "sim"), str(ROOT / "tools"), str(ROOT)]
import build as program  # noqa: E402
import calibration  # noqa: E402
import calm  # noqa: E402
import goggle as g  # noqa: E402
import night  # noqa: E402
import signs  # noqa: E402
import tables  # noqa: E402
import update  # noqa: E402
import wire  # noqa: E402

WORK = ROOT / "build/sim"
RESULT = ROOT / "docs/simulation.json"
PICTURE = ROOT.parent / "docs/assets/img/firmware/signs.png"
FILES = ["app/*.[ch]", "drivers/*.[ch]", "loader/*.[ch]", "adapter/*", "include/*.h", "port/port.h", "port/stm32g474/*", "build.py", "sim/*.*pp", "sim/*.c", "sim/*.py", "sim/stand_in/*", "tools/*",
         "../gateware/regs/*.csv", "../gateware/model/*", "../gateware/rtl/first/*"]
SANE = ["-fsanitize=address,undefined", "-fno-sanitize-recover=undefined"]
FIRST = WORK / "first"
USE = [f"-I{ROOT / d}" for d in ("include", "port", "drivers", "app", "loader")] + [f"-I{WORK}", f"-I{FIRST}"]
C = sorted([*ROOT.glob("app/*.c"), *ROOT.glob("drivers/*.c"), *ROOT.glob("loader/*.c"), HERE / "access.c"])
CPP = [HERE / "main.cpp", HERE / "world.cpp"]
CHIP = {"loader": ROOT / "build/loader.bin", "program_a": ROOT / "build/goggle_a.bin", "program_b": ROOT / "build/goggle_b.bin",
        "loader_symbols": WORK / "loader.txt", "symbols": WORK / "goggle.txt"}
KIT = {"bench": ROOT / "build/bench/goggle.bin", "bench_a": ROOT / "build/bench/goggle_a.bin", "bench_b": ROOT / "build/bench/goggle_b.bin",
       "loader_symbols": WORK / "bench_loader.txt", "symbols": WORK / "bench_goggle.txt", "bought": 1}
STANDS = 20                     # seconds that the wearer stands still before setting off, and then ...
MEASURED = 8                    # ... those that are held against the exact calculation
WALKS = {"standing": 1.0, "walking": 12.0, "turning": 5.0}              # electrons in the longest exposure of one picture
LARGEST = 6_262_080             # bytes of a bitstream for the Ti180, by its data sheet
REGISTERS = max(int(r["address"], 0) for r in tables.REGS.values()) + 1
BENCH = [ROOT / "tools" / f for f in ("goggle.toml", "bench.toml")]
UNITS = {"calibration.bin": g.Unit(), "other.bin": g.OTHER, "bench.bin": calibration.optics(calibration.read(BENCH))}           # what the calibrations are of
TESTS = ["same", "chip:same", "other:same", "other:start", "other:night:walking", "other:still", "other:dusk", "other:lamps", "speed:largest", "speed:usual", "chip:start", "chip:bench", "chip:kit", "chip:night:turning", "chip:still", "chip:pulled", "chip:doze", "chip:stuck", "chip:paints", "chip:update", "chip:crash", "chip:volts",
         "wire", "update", "line", "refusals", "choice", "trial", *(f"cuts:{i}" for i in range(4)), "frames", "start", *(f"night:{h}" for h in WALKS), "still", "shot", "dusk", "step", "keys", "stuck", "signs", "stow", "saves", "alone", "faults", "battery", "pulled", "cold", "hot", "sun", "reckons", "beside", "pack", "lamps", "volts", "gyro", *(f"chance:{i}" for i in range(1, 5))]


def stamp():
    h = hashlib.sha256()
    for p in sorted(p for f in FILES for p in ROOT.glob(f) if p.is_file() and "__pycache__" not in p.parts):
        h.update(p.name.encode() + p.read_bytes())
    return h.hexdigest()[:16]


def made(command):
    r = subprocess.run([str(c) for c in command], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit((r.stdout + r.stderr)[-6000:])


def compiled(folder, sources, flags):
    """Their object files, made anew where something has changed."""
    folder.mkdir(parents=True, exist_ok=True)
    headers = max(p.stat().st_mtime for p in [WORK / "registers.inc", *ROOT.glob("*/*.h"), *HERE.glob("*.hpp")])
    jobs, objects = [], [folder / f"{p.name}.o" for p in sources]
    for p, o in zip(sources, objects):
        if not o.exists() or o.stat().st_mtime < max(headers, p.stat().st_mtime):
            tool = ["gcc", "-std=c11", "-Wdouble-promotion", "-fexceptions"] if p.suffix == ".c" else ["g++", "-std=c++20"]
            jobs.append([*tool, "-Wall", "-Wextra", "-Werror", *flags, *USE, "-c", p, "-o", o])
    with cf.ThreadPoolExecutor(os.cpu_count()) as pool:
        list(pool.map(made, jobs))
    return objects, bool(jobs)


def build_first():
    """The real code of the FPGA's first design, which is in all three goggles, and what Verilator needs beside it"""
    source = GATEWARE / "rtl/first/first.sv"
    there = pathlib.Path(program.run("verilator", "--getenv", "VERILATOR_ROOT").strip()) / "include"
    parts = [FIRST / "Vfirst__ALL.a", FIRST / "libverilated.a"]
    if not all(p.exists() and p.stat().st_mtime > source.stat().st_mtime for p in parts):
        made(["verilator", "--cc", "--build", "-j", "4", "-O3", "--top-module", "first", "--prefix", "Vfirst", "--Mdir", FIRST, source])
    return parts, [f"-isystem{there}", f"-isystem{there / 'vltstd'}"]


def build():
    WORK.mkdir(parents=True, exist_ok=True)
    rows = csv.DictReader(open(GATEWARE / "regs/registers.csv", newline=""))
    text = "".join(f'{{{r["address"]}, {r["bits"]}, {r["default"]}, "{r["name"]}"}},\n' for r in rows)
    inc = WORK / "registers.inc"
    if not inc.exists() or inc.read_text() != text:
        inc.write_text(text)
    first, use = build_first()
    objects, new = compiled(WORK / "model", [*C, *CPP], ["-O1", "-g", *SANE, *use])
    if new or not (WORK / "sim").exists():
        made(["g++", *SANE, *objects, *first, "-lpthread", "-latomic", "-o", WORK / "sim"])


def build_rtl():
    """The same with the FPGA's real code, all but the picture. Without the checks of the memory, because this takes long enough."""
    left_out = {"first", "eye", "capture", "agc", "fade", "heat_layer"}
    rtl = sorted(GATEWARE.glob("rtl/*/*.sv"), key=lambda p: (not p.stem.endswith("_pkg"), p.stem != "goggle_pkg", str(p)))
    rtl = [p for p in rtl if p.stem not in left_out] + [HERE / "rtl/still.sv"]
    first, _ = build_first()
    objects, new = compiled(WORK / "real", C, ["-O2"])
    out = WORK / "rtl"
    if not new and (out / "sim").exists() and (out / "sim").stat().st_mtime > max(p.stat().st_mtime for p in [*rtl, *CPP, *HERE.glob("*.hpp")]):
        return
    made(["verilator", "--cc", "--exe", "--build", "-j", "4", "-O3", "--x-assign", "fast", "--x-initial", "fast", "--noassert", "--top-module", "top",
          "-Wno-fatal", "-Wno-lint", "-CFLAGS", " ".join(["-std=c++20", "-O2", "-DRTL", *USE]), "--Mdir", out, *rtl, *CPP, *objects, first[0], "-o", "sim"])


def build_chip():
    """The finished programs, and the simulated microcontroller that runs them."""
    try:
        import unicorn
    except ImportError:
        raise SystemExit("Unicorn is missing: pip install unicorn")
    there = pathlib.Path(unicorn.__file__).parent
    for board, files in (("BOARD_A", CHIP), ("BENCH", KIT)):
        names = {n: program.run("arm-none-eabi-nm", e) for n, e in program.build(board).items()}
        ram = [sorted(x for x in names[n].splitlines() if x.startswith("2000")) for n in ("goggle_a", "goggle_b")]
        if ram[0] != ram[1]:
            raise SystemExit("the variables of the two programs don't lie at the same places")
        files["loader_symbols"].write_text(names["loader"])
        files["symbols"].write_text(names["goggle_a"])
    first, use = build_first()
    objects, new = compiled(WORK / "chip", [*C, *CPP], ["-O2", "-DCHIP", f"-I{there / 'include'}", *use])
    if new or not (WORK / "chip/sim").exists():
        made(["g++", *objects, *first, there / "lib/libunicorn.so.2", f"-Wl,-rpath,{there / 'lib'}", "-lpthread", "-latomic", "-o", WORK / "chip/sim"])


def head(kind):
    """Angles 2,000 times a second, as night.Head makes them, but for longer: first the wearer stands, then sets off within two seconds."""
    t = np.arange(0, STANDS + 6 + MEASURED + 4, 1 / 2000)
    out = np.zeros((len(t), 3))
    go = np.clip((t - STANDS) / 2, 0, 1)
    for name, share in (("standing", 1 - go), (kind, go)):
        rng = np.random.default_rng(5)
        speeds, tones, turn = night.HEADS[name]
        for k, (rms, f) in enumerate(zip(speeds, tones)):
            a = sum(np.sin(2 * np.pi * h * t + p) / h for h, p in zip(f, rng.uniform(0, 2 * np.pi, len(f))))
            rate = np.gradient(a, t)
            out[:, k] += np.cumsum(rate / rate.std() * rms * share) / 2000
        out[:, 0] += np.cumsum(turn * share) / 2000
    f = WORK / f"head_{kind}.bin"
    mine = f.with_suffix(f".{threading.get_ident()}")   # another test may just be reading it
    out.astype("<f4").tofile(mine)
    mine.replace(f)
    return f, t, out


def shifts(kind, log, unit):
    """How far the firmware's shifts are from the true ones, added up over the pictures that the noise reduction averages. The true ones come
    from night.py's own rule for where a direction lies in the world."""
    _, t, path = head(kind)
    rows, period, row = unit.rows // 2 + 2, unit.frame / g.CLOCK, unit.row / g.CLOCK            # of a night picture; seconds for all of it, and for a row of the camera
    a = np.fromfile(log, "<f4").reshape(-1, 4 + 2 * 9 * 15 * 2)
    at, sends, over, moved = a[:, 1].astype(float), a[:, 2] > 0, a[:, 3].astype(int), a[:, 4:].reshape(-1, 2, 9, 15, 2)[:, :, :-(-rows // calm.TILE)]
    at = at[0] + (a[:, 0] - a[0, 0]).astype(float) * period                      # float32 is too coarse for this
    r = np.minimum(np.arange(moved.shape[2]) * calm.TILE + calm.TILE / 2 - 0.5, rows - 1)[:, None]
    c = (np.arange(15) * calm.TILE + calm.TILE / 2 - 0.5)[None]
    here = 2 * c + 0.5 - g.CAM_SIDE, 2 * r + 0.5 - 2

    def looks(n, straight):                             # turned back by a common angle, because world() can't look behind
        exposed = (1 << over[n] if sends[n] else 1) * period - period / g.PULSES
        when = at[n] + (unit.first(True) + 2 * r) * row - exposed / 2
        return np.stack([np.interp(when, t, path[:, k]) - straight * (k == 0) for k in range(3)], -1)

    off = np.zeros_like(moved)
    nowhere = moved[..., 0] == calm.NOWHERE
    for eye in (0, 1):
        x, y = unit.camera_sees(eye, *here)
        for n in range(1, len(a)):
            straight = np.interp(at[n], t, path[:, 0])
            ax, ay = night.world(x, y, looks(n, straight))
            then = looks(n - 1, straight)
            u, v = x, y
            for _ in range(6):
                bx, by = night.world(u, v, then)
                u, v = u + ax - bx, v + ay - by
            there = unit.camera(eye, u, v)
            off[n, eye] = moved[n, eye] - np.stack(np.broadcast_arrays(there[1] - here[1], there[0] - here[0]), -1) / 2
    off[nowhere] = 0
    total = np.cumsum(off, 0)
    out = {"nowhere": int(nowhere.sum())}
    for n in (1, 16):                                   # an error that adds up over 16 pictures smears the average
        e = np.linalg.norm(total[1 + n:] - total[1:-n], axis=-1)
        out |= {f"off_after_{n}_rms": float(np.sqrt((e**2).mean())), f"off_after_{n}_most": float(e.max())}
    out["fastest_shift"] = float(np.abs(np.where(nowhere[..., None], 0, moved)).max())
    return out


def in_the_fpga(dump, said, unit):
    """Everything that stands in the FPGA after the start, against the tables' own calculation."""
    a = np.fromfile(dump, "<u4")
    reg, table = a[:REGISTERS], a[REGISTERS:].reshape(8, 65536)
    want, _ = tables.make(unit, half=True, hot=160, smooth=64, noise=calm.settings(), sign=(signs.picture(), signs.registers(light=60, eyepiece=unit.eyepiece)))
    differ = 0
    for address, v in ((int(x), int(y)) for x, y in want):
        if address >= 0x10000 and address >> 16 not in (tables.TABLE["SIGNS"] >> 16,):
            differ += int(table[(address >> 16) - 1, address & 0xffff]) != v
    by_gain = {"HOT", "NR_TIME_SHOT", "NR_TIME_READ", "NR_SPACE_SHOT", "NR_SPACE_READ"}         # the camera's gain has steps of 0.3 dB
    free = calibration.OURS - by_gain - {"HEAT_LEFT", "HEAT_RIGHT"}
    known = {int(x): int(y) for x, y in want if x < 0x10000}
    names = {int(r["address"], 0): n for n, r in tables.REGS.items()}
    wrong = [f"{names[i]} is {reg[i]} and not {v}" for i, v in known.items() if names[i] not in free and abs(int(reg[i]) - v) > (0.03 * v if names[i] in by_gain else 0)]
    share = int(37 * said["battery_share"]) / 37
    minutes = int(said["battery_minutes"])
    px = signs.words(signs.picture(share, f"{minutes // 60}:{minutes % 60:02d}", "HEAT", "", False))
    drawn = int((table[(tables.TABLE["SIGNS"] >> 16) - 1, :4096] != px).sum())
    return {"table_words": sum(int(x) >= 0x10000 for x, _ in want), "table_words_wrong": differ, "registers_wrong": wrong, "sign_words_wrong": drawn}


@functools.cache
def due(own):
    """The clock of the frame at which the thermal core's first pixel has to come, by day and at night."""
    return {f"due_{name}": tables.make(UNITS[own], half=half, noise=calm.settings() if half else None)[1]["heat_due"] for name, half in (("day", False), ("night", True))}


def frames(out):
    """How many of the frames and checks differ from what Python's own functions make of the same."""
    bad = 0
    for sequence, function, crc, data, line in (x.split() for x in open(out)):
        data = bytes.fromhex(data.strip("-"))
        inside = struct.pack(">BIII", 0, int(sequence), int(function), 0xFFFFFFFF) + data
        inside += struct.pack(">H", binascii.crc_hqx(inside, 0x1D0F))
        want = b"\x8e" + b"".join(bytes([0x9E, b - 13]) if b in (0x8E, 0x9E, 0xAE) else bytes([b]) for b in inside) + b"\xae"
        bad += line != want.hex() or zlib.crc32(data) != int(crc)
    return bad


def alike(notes, dumps, chip):
    """What happened in both: the same things, at the same times, and with the same tables in the end? The firmware looks at
    the keys every 5 ms and for answers every 2 ms, so the finished program may do things half a picture earlier or later than the source, no
    more, and the thermal core's sync may begin and end with another picture. It also takes longer to fill the FPGA's tables. So its times count from the first
    picture on or from the supplies, by which the start of screens and cameras goes. With the FPGA's real code a message may go out a look or two later, and a
    key be seen with the next look. The FPGA's own signals have to come at the same time."""
    seen = []
    for f in notes:
        what = collections.defaultdict(list)
        for t, k, v in (line.split("\t") for line in open(f)):
            what[k].append((float(t), v))
        seen.append(what)
    first, fed = (seen[1][k][0][0] - seen[0][k][0][0] if chip else 0 for k in ("picture", "left screen supply"))
    out = {"events": sum(map(len, seen[1].values())), "events_differ": 0, "fpga_ms_apart": 0.0, "messages_ms_apart": 0.0, "others_ms_apart": 0.0}
    for k in (seen[0].keys() | seen[1].keys()) - ({"core's sync"} if chip else set()):
        a, b = seen[0][k], seen[1][k]
        out["events_differ"] += abs(len(a) - len(b)) + sum(x[1] != y[1] for x, y in zip(a, b))
        own = k in ("picture", "interrupt", "core's sync") or k.endswith(" begins")
        w = "fpga_ms_apart" if own else "messages_ms_apart" if k.endswith("told") else "others_ms_apart"
        out[w] = max([out[w], *(min(abs(x[0] + first - y[0]), abs(x[0] + (first if own else fed) - y[0])) for x, y in zip(a, b))])
    model, real = (np.fromfile(f, "<u4")[REGISTERS:].reshape(8, 65536) for f in dumps)
    there = (model != 0xdeadbeef) & (np.arange(1, 9) != tables.TABLE["SHIFT"] >> 16)[:, None]
    return out | {"table_words": int(there.sum()), "table_words_wrong": int((model != real)[there].sum())}


def drawing(file):
    """The line in the picture at every step of the test "signs", as the FPGA would draw it, for docs/firmware.md."""
    from PIL import Image, ImageDraw, ImageFont
    data, one, high, left = file.read_bytes(), 80 + 4 * 2048, 84, 560
    im = Image.new("RGB", (left + 1040, high * (len(data) // one) - 12), "white")
    d, font = ImageDraw.Draw(im), ImageFont.load_default(26)
    for i in range(len(data) // one):
        words = np.frombuffer(data, "<u4", 2048, i * one + 80).reshape(32, 64, 1)
        px = (words >> 2 * np.arange(8) & 3).reshape(32, 512).repeat(2, 0).repeat(2, 1)
        colours = np.array([(26, 38, 28), (0, 0, 0), (50, 128, 66), (104, 255, 136)], np.uint8)
        im.paste(Image.fromarray(np.pad(colours[px], ((4, 4), (8, 8), (0, 0)), constant_values=26)), (left, i * high))
        d.text((left - 20, i * high + 36), data[i * one:][:80].decode().strip(), font=font, fill="#191919", anchor="rm")
    PICTURE.parent.mkdir(exist_ok=True)
    im.quantize(64).save(PICTURE)


def one(test):
    chip, other = test.startswith("chip:"), test.startswith("other:")
    name, _, way = test.removeprefix("chip:").removeprefix("other:").partition(":")
    where, own = WORK / ("chip" if chip else "other" if other else ""), "other.bin" if other else "bench.bin" if name == "kit" else "calibration.bin"
    where.mkdir(exist_ok=True)
    if name == "same":
        return both_ways(where if chip else WORK / "rtl", where, own)
    if name == "wire":
        return wired()
    args = (CHIP if chip else {}) | due(own)
    if name == "frames":
        args = args | {"out": where / "frames.txt"}
    if name == "start":
        args = args | {"dump": where / "dump.bin"}
    if name == "signs":
        args = args | {"out": where / "signs.bin"}
    if name == "night":
        args = args | {"head": head(way)[0], "log": where / f"shifts_{way}.bin", "light": WALKS[way], "settle": STANDS + 6 - 9.4}
    if name == "chance":
        args = args | {"seed": way}
    if name == "speed":
        args = args | {"bytes": LARGEST if way == "largest" else LARGEST // 2, "as": "update_s"}
    if name == "cuts":
        args = args | {"part": way, "parts": 4}
    if name == "bench":
        args = args | {"bench": ROOT / "build/goggle.bin"}
    if name == "kit":
        args = args | KIT
    if name in ("pulled", "again"):
        args = args | {"save" if name == "pulled" else "keep": where / "keep.bin"}
    if chip and name == "again":
        args = args | {"used": 1}
    began = time.time()
    r = subprocess.run([(where if chip else WORK) / "sim", name, WORK / own, *(f"{k}={v}" for k, v in args.items())], capture_output=True, text=True)
    said = {w[1]: float(w[2]) for w in (x.split() for x in r.stdout.splitlines()) if w[:1] == ["="]}
    text, good = f"  ({time.time() - began:.0f} s)\n{r.stdout}{r.stderr[-3000:]}", r.returncode == 0

    def expect(right, what):
        nonlocal good, text
        good &= bool(right)
        text += f"  {'ok ' if right else 'NOT'} {what}\n"

    if name == "signs" and good:
        drawing(args["out"])
    if name == "frames":
        said["frames_wrong"] = n = frames(args["out"])
        expect(not n, f"{n} of 500 commands to the thermal core, or of their checks, differ from Python's own")
    if name == "start" and "battery_share" in said:
        f = in_the_fpga(args["dump"], said, UNITS[own])
        said |= f
        expect(not f["table_words_wrong"], f"{f['table_words_wrong']} of {f['table_words']:,} words of the FPGA's tables differ from the calculation")
        expect(not f["registers_wrong"], f"registers: {'; '.join(f['registers_wrong']) or 'as calculated'}")
        expect(not f["sign_words_wrong"], f"{f['sign_words_wrong']} of the 4,096 words of the signs differ from the drawing")
    if name == "night":
        f = shifts(way, args["log"], UNITS[own])
        said |= f
        expect(f["off_after_16_rms"] < 1 and f["nowhere"] == 0, f"over 16 pictures the shifts are off by {f['off_after_16_rms']:.2f} pixels rms, "
               f"{f['off_after_16_most']:.2f} at most, from one to the next by {f['off_after_1_rms']:.2f}; they reach {f['fastest_shift']:.0f}")
    if name == "pulled" and good:
        more, t, g2 = one(test.replace("pulled", "again"))
        said, text, good = said | {f"again_{k}": v for k, v in more.items()}, text + "  -- and with a new battery --\n" + t, g2
    return said, text, good


def both_ways(second, where, own):
    """The firmware's source with the FPGA's model, and either with the FPGA's real code or as the finished program."""
    chip = second.name == "chip"
    began, notes, dumps = time.time(), [where / f"notes_{i}.txt" for i in (0, 1)], [where / f"dump_{i}.bin" for i in (0, 1)]
    runs = [subprocess.Popen([s, "same", WORK / own, f"notes={n}", f"dump={d}", *(f"{k}={v}" for k, v in CHIP.items())], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for s, n, d in zip((WORK / "sim", second / "sim"), notes, dumps)]
    said = [r.communicate()[0] for r in runs]
    good = not any(r.returncode for r in runs)
    f = alike(notes, dumps, chip) if good else {}
    text = f"  -- the source, with the FPGA's model --\n{said[0]}  -- {'the finished program' if chip else 'with its real code'} ({time.time() - began:.0f} s) --\n{said[1]}"
    if f:
        good = not f["events_differ"] and f["fpga_ms_apart"] < 0.05 and max(f["messages_ms_apart"], f["others_ms_apart"]) < (8 if chip else 5) and not f["table_words_wrong"]
        text += f"  {'ok ' if good else 'NOT'} {f['events']:,} events, {f['events_differ']} of them different; the FPGA's own at most {f['fpga_ms_apart']:.2f} ms apart, " \
                f"messages {f['messages_ms_apart']:.1f}, the others {f['others_ms_apart']:.1f}; {f['table_words_wrong']} of {f['table_words']:,} words in the tables differ\n"
    return f, text, good


def wired():
    """An update with the adapter's own program and the computer's own: tools/update.py is used as Aaron will, and what it says is looked at."""
    began, folder, dice = time.time(), WORK / "wire", np.random.default_rng(3)
    folder.mkdir(exist_ok=True)
    body = dice.bytes(30001)
    parts = {"program_a": dice.bytes(48003), "program_b": dice.bytes(47998), "calibration": (WORK / "calibration.bin").read_bytes(),
             "design": struct.pack("<4I", 0x42495453, 2, len(body), zlib.crc32(body)) + body}                                                   # sim/store.hpp
    (folder / "picture.hex").write_text("".join(f"{b:02X}\n" for b in parts["design"]))
    for name, data in parts.items():
        (folder / f"{name}.bin").write_bytes(data)
    update.pack(folder / "goggle.zip", "wire", parts | {"design": update.picture(folder / "picture.hex")})
    update.pack(folder / "short.zip", "short", parts | {"calibration": b"", "design": b""})
    mine, other = socket.socketpair()
    goggle = subprocess.Popen([WORK / "sim", "wire", WORK / "calibration.bin", f"pipe={other.fileno()}", *(f"{n}={folder / n}.bin" for n in parts)], pass_fds=[other.fileno()],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    other.close()
    text, good, desk = "", True, wire.Desk(mine.fileno())

    def expect(right, what, said=""):
        nonlocal good, text
        good &= bool(right)
        text += f"  {'ok ' if right else 'NOT'} {what}\n" + ("" if right else said)

    def after(*arguments, until=None):
        code, said = desk.runs(*arguments, until=until)
        last = said.replace("\r", "\n").strip().splitlines()
        return code, said, last[-1] if last else ""

    try:
        code, said, _ = after("state")
        expect(code == 0 and "-> place A: number 1" in said and "place B: empty" in said, "state: it says what is in the goggle", said)
        for until in (300, 800, 1100):
            code, said, last = after("send", folder / "goggle.zip", until=until)
            expect(code is None and "%" in last, f"send, and stopped after {until} messages: {last}", said)
        code, said, _ = after("send", folder / "goggle.zip")
        expect(code == 0 and "The update is in the goggle." in said and "-> place B: wire (number 2" in said, "send, begun once more: the update is in the goggle, and is next", said)
        expect(desk.battery() == 1, "with the battery back the new program starts")
        code, said, _ = after("back")
        expect(code == 0 and "goes back to the version before" in said and "-> place A: number 1" in said and "called back" in said, "back: the one before it is next", said)
        code, said, _ = after("back")
        expect(code == 1 and "no other version" in said, "back once more: there is no other one", said)
        expect(desk.battery() == 0, "with the battery the one before starts")
        code, said, _ = after("send", folder / "short.zip")
        expect(code == 0 and "-> place B: short (number 3" in said, "a program without its calibration and design, which the goggle has already", said)
        code, said, _ = after("send", folder / "goggle.zip")
        expect(code == 0 and "-> place B: wire (number 4" in said, "and the first file again", said)
        expect(desk.pico.lights > 100, f"the adapter's light has changed {desk.pico.lights} times")
        desk.end()
    except (EOFError, OSError) as e:
        expect(False, f"{e}")
    mine.close()
    said = goggle.communicate(timeout=60)[0]
    good &= goggle.returncode == 0
    return {"wire_messages": desk.messages}, f"  ({time.time() - began:.0f} s)\n{text}{said}", good


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tests", nargs="*", help=", ".join(TESTS))
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.check:
        old = json.loads(RESULT.read_text())
        sys.exit(0 if old["firmware"] == stamp() else "firmware/docs/simulation.json is older than the firmware: run firmware/sim/run.py")
    todo = [t for t in TESTS if not a.tests or t in a.tests or t.split(":")[0] in a.tests]
    unknown = [n for n in a.tests if not any(n in (t, t.split(":")[0]) for t in TESTS)]
    if unknown:
        p.error(f"no such test: {', '.join(unknown)}")
    build()
    if {"same", "other:same"} & set(todo):
        build_rtl()
    if any(t.startswith("chip") for t in todo):
        build_chip()
    second = WORK / "other.toml"
    second.write_text(calibration.written(g.OTHER))
    for name, files in (("calibration.bin", ()), ("other.bin", (second,)), ("bench.bin", BENCH[1:])):
        image, _ = calibration.image([ROOT / "tools/goggle.toml", *files], HERE / "stand_in")
        (WORK / name).write_bytes(image)
    result, bad = {}, []
    with cf.ThreadPoolExecutor(os.cpu_count()) as pool:
        for t, (said, text, good) in zip(todo, pool.map(one, todo)):
            print(f"{t}\n{text}", end="", flush=True)
            result[t] = said
            bad += [] if good else [t]
    print("\nAll as it should be" if not bad else f"\nNOT as it should be: {', '.join(bad)}")
    if not a.tests and not bad:
        RESULT.parent.mkdir(exist_ok=True)
        RESULT.write_text(json.dumps({"about": "Results of firmware/sim/run.py", "firmware": stamp(), "tests": result}, indent=1) + "\n")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()

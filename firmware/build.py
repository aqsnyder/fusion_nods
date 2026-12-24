#!/usr/bin/env python3
"""Builds the three programs for board A's microcontroller: the loader, which stays in the chip for good, and the goggle's own twice, once for each
of its two places in the flash (D-89). And the same three for the bench (docs/bench.md), where the chip sits on a bought board.

    python3 build.py            needs Arm's compiler, arm-none-eabi-gcc with newlib (Ubuntu: gcc-arm-none-eabi, libnewlib-arm-none-eabi)

    build/goggle.bin                    for a new board, to be flashed at 0x08000000: the loader, and the program in place A
    build/loader.elf, goggle_a.elf ...  for a debugger. goggle_a.bin and goggle_b.bin are what tools/update.py puts into an update
    build/bench/                        all of this for the bench

It also says how much of the chip is used. How much of its stack the program needs, and of the processor's time, comes from running it on a
simulated chip: sim/run.py.
"""
import concurrent.futures as cf
import os
import pathlib
import re
import struct
import subprocess
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
PORT = HERE / "port" / "stm32g474"
OUT = {"BOARD_A": HERE / "build", "BENCH": HERE / "build/bench"}     # the boards, by their names in port/port.h
CPU = ["-mcpu=cortex-m4", "-mthumb", "-mfpu=fpv4-sp-d16", "-mfloat-abi=hard"]
FLAGS = [*CPU, "-std=c11", "-O2", "-g", "-ffunction-sections", "-fdata-sections", "-fno-math-errno", "-Wall", "-Wextra", "-Werror",
         "-Wdouble-promotion", "-Wshadow", "-Wundef", "-Wno-override-init", *(f"-I{HERE / d}" for d in ("app", "drivers", "include", "loader", "port", "port/stm32g474"))]
BOTH = [PORT / "board.c", PORT / "start.c"]
GOGGLE = [*sorted((HERE / "app").glob("*.c")), *sorted((HERE / "drivers").glob("*.c")), *BOTH, PORT / "main.c"]
LOADER = [*sorted((HERE / "loader").glob("*.c")), *(HERE / f for f in ("drivers/crc.c", "drivers/fpga.c", "drivers/place.c", "app/unit.c")), *BOTH, PORT / "load.c"]
FLASH, HEAD = 0x08000000, 4096                              # HEAD: the label's, PORT_HEAD in port/port.h
PLACES = {"goggle_a": 0x08004000, "goggle_b": 0x08022000}   # as in port/stm32g474/board.c
PROGRAM, RAM = 120 * 1024 - HEAD, 128 * 1024
PROGRAMS = {"loader": (LOADER, FLASH, 16 * 1024, 0x20010000, RAM // 2), **{n: (GOGGLE, at + HEAD, PROGRAM, 0x20000000, RAM) for n, at in PLACES.items()}}
LABEL = struct.Struct("<8I28s")                             # drivers/place.h; behind it its own check


def run(*command, **more):
    r = subprocess.run([str(c) for c in command], capture_output=True, text=True, **more)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    return r.stdout


def version():
    """What the program calls itself: the commit, and a plus if something isn't committed"""
    try:
        return run("git", "-C", HERE, "describe", "--always", "--abbrev=8", "--dirty=+", "--match", "firmware-v*").strip()
    except SystemExit:
        return "unknown"


def layout():
    """That of the calibration, as this program knows it"""
    return int(re.search(r"UNIT_LAYOUT = (\d+)", (HERE / "app/unit.h").read_text())[1])


def number(board):
    return int(re.search(rf"\b{board} = (\d+)", (HERE / "port/port.h").read_text())[1])


def label(program, count=1, slot=0, design=b"", name=""):
    body = LABEL.pack(0x4C504E46, count, len(program), zlib.crc32(program), layout(), slot, zlib.crc32(design), len(design), name.encode()[:27])
    return body + struct.pack("<I", zlib.crc32(body))


def build(board="BOARD_A"):
    """The three programs, by their names: where their .elf is. The .bin lies beside it"""
    out = OUT[board]
    parts = out / "chip"
    parts.mkdir(parents=True, exist_ok=True)
    objects, elves, called = {s: parts / f"{s.parent.name}_{s.stem}.o" for s in {*GOGGLE, *LOADER}}, {}, version()
    with cf.ThreadPoolExecutor(os.cpu_count()) as pool:
        list(pool.map(lambda s: run("arm-none-eabi-gcc", *FLAGS, f"-DBOARD={board}", f'-DPROGRAM_NAME="{called}"', "-c", s, "-o", objects[s]), objects))
    for name, (sources, at, most, ram, ram_most) in PROGRAMS.items():
        elf = elves[name] = out / f"{name}.elf"
        where = {"FROM": at, "ROOM": most, "RAM_FROM": ram, "RAM_ROOM": ram_most}
        run("arm-none-eabi-gcc", *CPU, "-nostartfiles", "--specs=nano.specs", "-Wl,--gc-sections", "-Wl,--fatal-warnings", f"-Wl,-T{PORT / 'flash.ld'}",
            *(f"-Wl,--defsym={k}={v:#x}" for k, v in where.items()), f"-Wl,-Map={parts / name}.map", *(objects[s] for s in sources), "-lm", "-o", elf)
        run("arm-none-eabi-objcopy", "-O", "binary", elf, elf.with_suffix(".bin"))
    program = elves["goggle_a"].with_suffix(".bin").read_bytes()
    proven = bytes.fromhex("ff" * 40 + "00" * 8)            # the marks: no tries, and it counts as one that works
    whole = elves["loader"].with_suffix(".bin").read_bytes().ljust(PLACES["goggle_a"] - FLASH, b"\xff")
    whole += (label(program, name=called) + proven).ljust(HEAD, b"\xff") + program
    (out / "goggle.bin").write_bytes(whole)
    return elves


def sizes(elf):
    """Bytes of flash and of RAM, the stack apart"""
    s = dict((n, int(v, 16)) for n, v in re.findall(r"^\s*\d+ (\.\S+)\s+([0-9a-f]+)", run("arm-none-eabi-objdump", "-h", elf), re.M))
    return sum(s.get(n, 0) for n in (".vectors", ".about", ".text", ".ARM.exidx", ".data")), sum(s.get(n, 0) for n in (".noinit", ".data", ".bss")), s[".stack"]


if __name__ == "__main__":
    for name, elf in build().items():
        flash, ram, stack = sizes(elf)
        print(f"{name:9s} flash {flash / 1024:.1f} of {PROGRAMS[name][2] // 1024} KB, RAM {ram / 1024:.1f} KB and {stack // 1024} KB of stack, of {PROGRAMS[name][4] // 1024} KB")
    build("BENCH")

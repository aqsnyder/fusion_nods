#!/usr/bin/env python3
"""Builds the firmware for board A's microcontroller: build/goggle.elf for a debugger, build/goggle.bin to be flashed at 0x08000000.

    python3 build.py            needs Arm's compiler, arm-none-eabi-gcc with newlib (Ubuntu: gcc-arm-none-eabi, libnewlib-arm-none-eabi)

It also says how much of the chip is used. How much of its stack the program needs, and of the processor's time, comes from running it on a
simulated chip: sim/run.py.
"""
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
PORT = HERE / "port" / "stm32g474"
OUT = HERE / "build" / "chip"
CPU = ["-mcpu=cortex-m4", "-mthumb", "-mfpu=fpv4-sp-d16", "-mfloat-abi=hard"]
FLAGS = [*CPU, "-std=c11", "-O2", "-g", "-ffunction-sections", "-fdata-sections", "-fno-math-errno", "-Wall", "-Wextra", "-Werror",
         "-Wdouble-promotion", "-Wshadow", "-Wundef", "-Wno-override-init", *(f"-I{HERE / d}" for d in ("app", "drivers", "include", "port", "port/stm32g474"))]
SOURCES = [*sorted((HERE / "app").glob("*.c")), *sorted((HERE / "drivers").glob("*.c")), *sorted(PORT.glob("*.c"))]
PROGRAM, RAM = 256 * 1024, 128 * 1024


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


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    objects = []
    for s in SOURCES:
        o = OUT / f"{s.parent.name}_{s.stem}.o"
        run("arm-none-eabi-gcc", *FLAGS, f'-DPROGRAM_NAME="{version()}"', "-c", s, "-o", o)
        objects.append(o)
    elf = OUT.parent / "goggle.elf"
    run("arm-none-eabi-gcc", *CPU, "-nostartfiles", "--specs=nano.specs", "-Wl,--gc-sections", "-Wl,--fatal-warnings", f"-Wl,-T{PORT / 'flash.ld'}",
        f"-Wl,-Map={OUT / 'goggle.map'}", *objects, "-lm", "-o", elf)
    run("arm-none-eabi-objcopy", "-O", "binary", elf, elf.with_suffix(".bin"))
    return elf


def sizes(elf):
    """Bytes of flash and of RAM, the stack apart"""
    s = dict((n, int(v, 16)) for n, v in re.findall(r"^\s*\d+ (\.\S+)\s+([0-9a-f]+)", run("arm-none-eabi-objdump", "-h", elf), re.M))
    return sum(s.get(n, 0) for n in (".vectors", ".about", ".text", ".ARM.exidx", ".data")), sum(s.get(n, 0) for n in (".noinit", ".data", ".bss")), s[".stack"]


if __name__ == "__main__":
    elf = build()
    flash, ram, stack = sizes(elf)
    print(f"flash {flash / 1024:.1f} of {PROGRAM // 1024} KB, RAM {ram / 1024:.1f} KB and {stack // 1024} KB of stack, of {RAM // 1024} KB")

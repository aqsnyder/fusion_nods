#!/usr/bin/env python3
"""The quick checks, a few seconds: is the code clean for Verilator, do RTL and firmware have the registers of regs/, do the pins in boards/ fit
the boards as they are drawn, and are the results in docs/ about the design as it is now? The long ones are sim/run.py and synth/count.py.

    python3 check.py
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
# Not faults: several modules in one file, a parameter or a bit that only some users need, an output left open
LEAVE = ["DECLFILENAME", "UNUSEDPARAM", "UNUSEDSIGNAL", "PINCONNECTEMPTY", "VARHIDDEN"]


def main():
    first = ROOT / "rtl/first/first.sv"                     # a design of its own, which loads the other one
    rtl = sorted((str(f) for f in ROOT.glob("rtl/*/*.sv") if f != first), key=lambda f: ("goggle_pkg" not in f, "_pkg" not in f, f))
    lint = ["verilator", "--lint-only", "-Wall", *(f"-Wno-{w}" for w in LEAVE), "--top-module"]
    jobs = {"Verilator's lint": [*lint, "top", *rtl], "the same for the first design": [*lint, "first", str(first)]}
    jobs |= {f: [sys.executable, str(ROOT / f), "--check"] for f in ("regs/make.py", "boards/pins.py", "sim/run.py", "synth/count.py")}
    bad = 0
    for name, cmd in jobs.items():
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
        bad += r.returncode != 0
        print(f"{'ok' if r.returncode == 0 else 'NOT ok':6s}  {name}")
        if r.returncode:
            print((r.stdout + r.stderr)[-3000:])
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()

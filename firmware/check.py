#!/usr/bin/env python3
"""The quick checks, a second: are the files that a tool writes as it would write them now, and are the results in docs/ about the firmware as
it is? The long ones are build.py and sim/run.py.

    python3 check.py
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent


def main():
    bad = 0
    for f in ("../gateware/regs/make.py", "port/stm32g474/chip.py", "tools/letters.py", "sim/run.py"):
        r = subprocess.run([sys.executable, str(ROOT / f), "--check"], capture_output=True, text=True, cwd=ROOT)
        bad += r.returncode != 0
        print(f"{'ok' if r.returncode == 0 else 'NOT ok':6s}  {f} {(r.stdout + r.stderr).strip()[-3000:]}")
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Does the design fit into the Ti180? Synthesises all of it, and every block alone, with Yosys, and counts logic, memories and multipliers.
The small first design (rtl/first) is counted by itself: it is never loaded together with the other one.

    python3 count.py            # about two minutes; writes ../docs/size.json
    python3 count.py --check    # is size.json about the design as it is now?

Needs Yosys with its SystemVerilog reader: `pip install yowasp-yosys` is enough. It is a count, not a layout: only Efinity can say
whether every path is fast enough, and it packs the cells better or worse than assumed here. Assumed:

- A logic cell holds one LUT, one bit of an adder or eight bits of a delay line, and the flip-flop behind it. A flip-flop that is fed by
  something else, or by logic that goes elsewhere too, takes a cell of its own.
- A memory block holds 10 kbit in one of the shapes of the data sheet; two readers need the true dual-port shapes, or two copies.
- A DSP block holds one multiplication up to 19 x 18, or one up to 11 x 10 and one up to 8 x 8. The register behind it is its own.
"""
import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = HERE / "work_synth"
RESULT = ROOT / "docs/size.json"
YOSYS = os.environ.get("YOSYS") or shutil.which("yowasp-yosys") or shutil.which("yosys") or str(pathlib.Path(sys.executable).parent / "yowasp-yosys")
CHIP = {"cells": 172_800, "shift": 32_000, "memories": 1_280, "dsp": 640}       # Ti180 data sheet v3.5, table 1
BLOCKS = {                                                                      # how often each is there
    "row_in": 2, "mend": 2, "calm": 2, "widen": 2, "front": 2, "mesh": 2, "row_store": 2, "lens_map": 2, "fusion": 2, "signs": 2, "round_field": 2, "row_out": 2,
    "screen_rows": 2, "capture": 1, "agc": 1, "fade": 1, "heat_layer": 1, "genlock": 1, "spi": 1, "lines": 1, "i2c": 1}
WHOLE, FIRST = "top", "first"
NAMES = {
    "row_in": "Cutting the picture out of what a camera sends", "mend": "Bad pixels", "calm": "Noise reduction", "widen": "Night mode, 2 x 2 pixels", "front": "Camera corrections", "mesh": "Lens tables", "row_store": "Store of camera rows",
    "lens_map": "Lens correction", "fusion": "Blending", "signs": "Signs for the wearer", "round_field": "Round field", "row_out": "Rows for the screen's links", "screen_rows": "Screen timing", "capture": "Thermal input",
    "agc": "Thermal contrast", "fade": "Fading at the edge", "heat_layer": "Laying the heat over both pictures", "genlock": "Frame clock",
    "spi": "Control from the microcontroller", "lines": "Switching lines and lights", "i2c": "I2C to cameras and screens"}
# Efinix's own cores, from their user guides, for the C4 grade with four lanes: cells (the larger of LUTs and flip-flops), memories
CORES = {"MIPI CSI-2 receivers, one per camera": (2, 3308, 21), "MIPI DSI transmitters, two per screen": (4, 2919, 28)}
SHAPES = [(512, 20), (1024, 10), (2048, 5), (4096, 2), (8192, 1)]


def stamp():
    h = hashlib.sha256()
    for p in sorted([*ROOT.glob("rtl/**/*.sv"), HERE / "count.py", *HERE.glob("*.v")]):
        h.update(p.relative_to(ROOT).as_posix().encode() + p.read_bytes())
    return h.hexdigest()[:16]


def synthesise(block):
    out = WORK / f"{block}.json"
    key = WORK / f"{block}.stamp"
    if out.exists() and key.exists() and key.read_text() == stamp():
        return
    src = sorted((str(p.relative_to(ROOT)) for p in ROOT.glob("rtl/*/*.sv")), key=lambda s: ("goggle_pkg" not in s, "_pkg" not in s, s))
    # read, note the sizes of the memories, map to Efinix's cells. Memories and delay lines stay whole and are counted by their size
    script = [f"read_verilog -lib {HERE.name}/dsp.v", f"read_slang --threads 1 --keep-hierarchy --top {block} " + " ".join(src), f"hierarchy -top {block}",
              f"write_json {HERE.name}/work_synth/{block}.raw.json", "blackbox ram* delay*", "proc", "flatten", "opt", "wreduce", "opt_clean",
              f"techmap -map {HERE.name}/mul.v", f"synth_efinix -top {block} -nobram -run begin:map_luts", "abc -lut 4", "clean",
              "techmap -map +/efinix/cells_map.v", "clean", f"write_json {HERE.name}/work_synth/{block}.json"]
    r = subprocess.run([YOSYS, "-q", "-p", "; ".join(script)], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{block}: {r.stdout[-2000:]}{r.stderr[-2000:]}")
    key.write_text(stamp())


def blocks_of_memory(width, depth, readers):
    shapes = [min(math.ceil(width / w) * math.ceil(depth / d) for d, w in SHAPES)]
    if readers == 2:
        shapes = [2 * shapes[0], min(math.ceil(width / w) * math.ceil(depth / d) for d, w in SHAPES[1:])]
    return min(shapes)


def number(p):
    return int(p, 2) if isinstance(p, str) else p


def count(block):
    raw = json.loads((WORK / f"{block}.raw.json").read_text())["modules"]
    top = json.loads((WORK / f"{block}.json").read_text())["modules"][block]
    cells = top["cells"]
    kinds = collections.Counter(c["type"] for c in cells.values())
    n = collections.Counter(lut=kinds["EFX_LUT4"], add=kinds["EFX_ADD"], ff=kinds["EFX_FF"])
    drives, users = {}, collections.Counter(b for p in top["ports"].values() if p["direction"] == "output" for b in p["bits"])
    for name, c in cells.items():
        for port, bits in c["connections"].items():
            if c["port_directions"][port] == "output":
                drives |= {b: (name, port) for b in bits}
            else:
                users.update(bits)
    alone = 0
    for c in cells.values():
        if c["type"] != "EFX_FF":
            continue
        d = c["connections"]["D"][0]
        by = cells[drives[d][0]]["type"] if d in drives else ""
        if by == "DSP":
            n["ff_in_dsp"] += 1
        elif not (by in ("EFX_LUT4", "EFX_ADD") and users[d] == 1):
            alone += 1
    small = large = 0
    for name, c in cells.items():
        kind = c["type"].split("$")[0]
        if kind == "DSP":
            a, b = sorted(number(c["parameters"][k]) for k in ("A_WIDTH", "B_WIDTH"))
            if a <= 8 and b <= 8:
                small += 1
            elif a <= 10 and b <= 11:
                n["dsp_half"] += 1
            else:
                large += math.ceil(b / 19) * math.ceil(a / 18)
        elif kind in ("ram", "ram2"):
            m = raw[c["type"]]["memories"]["mem"]
            n["memories"] += blocks_of_memory(m["width"], m["size"], 1 + (kind == "ram2"))
            n["bits"] += m["width"] * m["size"]
        elif kind in ("delay", "delay_ce"):
            m = raw[c["type"]]
            width = len(m["ports"]["q"]["bits"])
            length = len(m["netnames"]["r"]["bits"]) // width
            if length > 2:
                n["shift"] += width * math.ceil(length / 8)
            else:
                alone += width * length
    n["dsp"] = large + n["dsp_half"] + max(0, small - n["dsp_half"] + 1) // 2 * (small > n["dsp_half"])
    n["multiplications"] = kinds["DSP"]
    n["cells"] = n["lut"] + n["add"] + n["shift"] + alone
    n["levels"], n["path"] = depth(top, cells, drives)
    return n


def depth(top, cells, drives):
    """The longest way between two registers, in LUTs. A carry chain counts as one and a tenth for every four bits, a multiplier as four."""
    memo, came = {}, {}
    sys.setrecursionlimit(100000)

    def at(bit):
        if bit not in drives:
            return 0.0
        if bit in memo:
            return memo[bit]
        name, port = drives[bit]
        c = cells[name]
        kind = c["type"].split("$")[0]
        memo[bit] = 0.0
        if kind == "EFX_LUT4":
            best = max(((at(b), str(b), b) for p in ("I0", "I1", "I2", "I3") for b in c["connections"].get(p, [])), default=(0, "", None))
            memo[bit], came[bit] = best[0] + 1, best[2]
        elif kind == "EFX_ADD":
            best = max(((at(b) + (0.025 if p == "CI" else 1.0), str(b), b) for p in ("I0", "I1", "CI") for b in c["connections"].get(p, [])), default=(1, "", None))
            memo[bit], came[bit] = best[0], best[2]
        elif kind == "DSP":
            best = max(((at(b), str(b), b) for p in ("A", "B") for b in c["connections"][p]), default=(0, "", None))
            memo[bit], came[bit] = best[0] + 4, best[2]
        return memo[bit]

    worst, end = 0.0, None
    for name, c in cells.items():
        kind = c["type"].split("$")[0]
        if kind in ("EFX_FF", "ram", "ram2", "delay", "delay_ce"):
            for p, bits in c["connections"].items():
                if c["port_directions"][p] == "input":
                    for b in bits:
                        if at(b) > worst:
                            worst, end = at(b), (name, p, b)
    for p in top["ports"].values():
        if p["direction"] == "output":
            for b in p["bits"]:
                if at(b) > worst:
                    worst, end = at(b), ("output", "", b)
    names = {b: k for k, v in top["netnames"].items() if not v.get("hide_name") for b in v["bits"]}
    trail, b = [], end and end[2]
    while b is not None:                                                        # from the end back to the beginning
        what = names.get(b) or {"EFX_ADD": "+", "DSP": "x"}.get(cells[drives[b][0]]["type"] if b in drives else "", "")
        if what and (not trail or trail[-1] != what):
            trail.append(what)
        b = came.get(b)
    into = end and cells[end[0]]["connections"].get("Q", [None])[0] if end and end[0] in cells else None
    return round(worst, 1), " <- ".join(filter(None, [names.get(into)] + trail))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.check:
        sys.exit(0 if json.loads(RESULT.read_text())["design"] == stamp() else "gateware/docs/size.json is older than the design: run gateware/synth/count.py")
    WORK.mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(os.cpu_count()) as pool:
        list(pool.map(synthesise, [WHOLE, FIRST, *sorted(BLOCKS, key=lambda b: b not in ("calm", "lens_map", "row_store", "heat_layer"))]))
    rows, total = {}, collections.Counter()
    for block, times in [*BLOCKS.items(), (WHOLE, 1), (FIRST, 1)]:
        n = count(block)
        line = {k: n[k] for k in ("cells", "lut", "add", "ff", "shift", "memories", "multiplications", "dsp", "levels")}
        print(f"{block:12s} x{times} " + " ".join(f"{k} {v}" for k, v in line.items()) + f"  {n['path'][:200]}")
        if block == WHOLE:
            whole = line
        elif block == FIRST:
            first = line
        else:
            rows[block] = {"name": NAMES[block], "times": times, **line}
    total.update({k: whole[k] for k in ("cells", "shift", "memories", "dsp")})
    for name, (times, cells, memories) in CORES.items():
        rows[name] = {"name": name, "times": times, "cells": cells, "memories": memories}
        total.update(cells=times * cells, memories=times * memories)
    result = {"about": "Results of gateware/synth/count.py", "design": stamp(), "blocks": rows, "all_blocks_together": whole, "first_design": first, "total": dict(total), "chip": CHIP,
              "share_percent": {k: round(100 * total[k] / CHIP[k], 1) for k in CHIP}}
    RESULT.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["total"]), json.dumps(result["share_percent"]))


if __name__ == "__main__":
    main()

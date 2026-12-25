#!/usr/bin/env python3
"""Writes everything that must agree on the register map, from registers.csv, status.csv and tables.csv.

    python3 regs/make.py            # rtl/regs/regs_pkg.sv, firmware/include/fpga_regs.h, gateware/docs/registers.md
    python3 regs/make.py --check    # says whether they are up to date
"""
import csv
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NOTE = "Made by gateware/regs/make.py from registers.csv, status.csv and tables.csv. Don't edit it."


def rows(name):
    with open(HERE / name, newline="") as f:
        return list(csv.DictReader(f))


REGISTERS, STATUS, TABLES = rows("registers.csv"), rows("status.csv"), rows("tables.csv")
SIZES = (ROOT / "gateware/rtl/common/goggle_pkg.sv").read_text()
CAM_COLS, CAM_FIRST = (re.search(rf"{name} *= (\d+)", SIZES)[1] for name in ("CAM_COLS", "CAM_FIRST"))


def package():
    out = [f"// {NOTE}", "package regs_pkg;", "  typedef struct packed {"]
    out += [f"    logic [{int(r['bits']) - 1}:0] {r['name'].lower()};" for r in REGISTERS]
    out += ["  } regs_t;", "", "  localparam regs_t DEFAULTS = '{"]
    out += [",\n".join(f"    {r['name'].lower()}: {r['bits']}'d{int(r['default'], 0)}" for r in REGISTERS), "  };", ""]
    out += [f"  localparam logic [15:0] A_{r['name']} = 16'h{int(r['address'], 0):02x};" for r in REGISTERS]
    out += [""] + [f"  localparam logic [15:0] S_{r['name']} = 16'h{int(r['address'], 0):02x};" for r in STATUS]
    out += [""] + [f"  localparam logic [3:0] T_{t['name']} = 4'd{t['block']};" for t in TABLES]
    out += ["", "  function automatic regs_t put(input regs_t old, input logic [15:0] a, input logic [31:0] d);", "    put = old;",
            "    case (a)"]
    out += [f"      A_{r['name']}: put.{r['name'].lower()} = d[{int(r['bits']) - 1}:0];" for r in REGISTERS]
    out += ["      default: ;", "    endcase", "  endfunction", "endpackage", ""]
    return "\n".join(out)


def header():
    out = [f"/* {NOTE} */", "#ifndef FPGA_REGS_H", "#define FPGA_REGS_H", ""]
    for r in REGISTERS:
        out += [f"/* {r['meaning']}. {r['bits']} bits, starts as {r['default']} */", f"#define FPGA_{r['name']} 0x{int(r['address'], 0):05x}u"]
    out += ["/* All of their addresses are below this */", f"#define FPGA_REGISTERS 0x{max(int(r['address'], 0) for r in REGISTERS) + 1:05x}u"]
    out += ["", "/* When read, the same addresses hold something else */"]
    for r in STATUS:
        out += [f"/* {r['meaning']} */", f"#define FPGA_READ_{r['name']} 0x{int(r['address'], 0):05x}u"]
    out += [""]
    for t in TABLES:
        out += [f"/* {t['meaning']}. {t['bits']} bits */", f"#define FPGA_{t['name']} 0x{int(t['block']) << 16:05x}u"]
    out += ["", "/* As in gateware/rtl/common/goggle_pkg.sv: columns that it keeps of a camera's 3840, and rows from the cameras' sync to the first one that they send */",
            f"#define FPGA_CAM_COLS {CAM_COLS}u", f"#define FPGA_CAM_FIRST {CAM_FIRST}u"]
    return "\n".join(out + ["", "#endif", ""])


def page():
    out = ["# Register map", "", f"{NOTE}", "",
           "The microcontroller writes 32-bit words to 20-bit addresses. The upper four bits choose a block: 0 the registers, the others a table.",
           "", "| Address | Register | Bits | Starts as | Meaning |", "|---|---|---|---|---|"]
    out += [f"| `0x{int(r['address'], 0):05x}` | `{r['name']}` | {r['bits']} | {r['default']} | {r['meaning']} |" for r in REGISTERS]
    out += ["", "Registers and tables can only be written. When read, the lowest addresses hold what the FPGA has to say:", "",
            "| Address | Name | Meaning |", "|---|---|---|"]
    out += [f"| `0x{int(r['address'], 0):05x}` | `{r['name']}` | {r['meaning']} |" for r in STATUS]
    out += ["", "| From | Table | Words | Bits | Meaning |", "|---|---|---|---|---|"]
    out += [f"| `0x{int(t['block']) << 16:05x}` | `{t['name']}` | {t['words']} | {t['bits']} | {t['meaning']} |" for t in TABLES]
    return "\n".join(out + [""])


FILES = {ROOT / "gateware/rtl/regs/regs_pkg.sv": package, ROOT / "firmware/include/fpga_regs.h": header,
         ROOT / "gateware/docs/registers.md": page}

if __name__ == "__main__":
    old = [p for p, f in FILES.items() if not p.exists() or p.read_text() != f()]
    if "--check" in sys.argv:
        sys.exit("Not up to date, run gateware/regs/make.py: " + ", ".join(str(p.relative_to(ROOT)) for p in old) if old else 0)
    for p in old:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(FILES[p]())
        print("wrote", p.relative_to(ROOT))

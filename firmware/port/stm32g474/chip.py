#!/usr/bin/env python3
"""Makes chip.h: the registers and bits that this folder and the simulated chip use, and no others, out of ST's own header for the STM32G474.

    python3 chip.py             fetches ST's header (47 MB with everything round it, once) and writes chip.h
    python3 chip.py --check     only says whether chip.h is what it would write

ST's header itself isn't kept here: it has 17,000 lines, and the archive that it comes in has no licence beside it.
"""
import argparse
import hashlib
import pathlib
import re
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
KEPT = HERE.parents[1] / "build" / "st"
URL = "https://github.com/stm32duino/Arduino_Core_STM32/releases/download/2.7.1/STM32-2.7.1.tar.bz2"
SHA256 = "8b2adbc9ca4a58130bba5023448fddd60df302fce179de2453bdd767438ca70c"
INSIDE = "STM32/system/Drivers/CMSIS/Device/ST/STM32G4xx/Include/stm32g474xx.h"
USERS = [*HERE.glob("*.c"), *(HERE.parents[1] / "sim").glob("chip*.[ch]pp")]


def header():
    """ST's header, fetched if it isn't there"""
    at = KEPT / "stm32g474xx.h"
    if not at.exists():
        KEPT.mkdir(parents=True, exist_ok=True)
        archive = KEPT / "archive.tar.bz2"
        print("fetching", URL)
        urllib.request.urlretrieve(URL, archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA256:
            sys.exit("the archive isn't the one that was read when this was written")
        with tarfile.open(archive) as t:
            at.write_bytes(t.extractfile(INSIDE).read())
        archive.unlink()
    return at


def made():
    text = header().read_text(errors="replace")
    used = "\n".join(p.read_text() for p in sorted(USERS))
    used = re.sub(r"/\*.*?\*/|//[^\n]*", "", used, flags=re.S)
    words = set(re.findall(r"\b[A-Z][A-Za-z0-9_]+\b", used))
    kinds = dict(re.findall(r"^#define (\w+)\s+\(\((\w+_TypeDef) \*\)", text, re.M))
    parts = sorted(w for w in words if w in kinds)
    types = sorted({kinds[p] for p in parts} | {w for w in words if w.endswith("_TypeDef")})
    of = {t: re.search(r"typedef struct\s*\{([^{}]*)\}\s*%s;" % t, text).group(1) for t in types}
    names = {t: re.findall(r"(\w+)(?:\[\w+\])?\s*;", of[t]) for t in types}
    asked = set(re.findall(r"(?:->|\.|, )([A-Z][A-Z0-9_]+)\b", used))
    fields = [(t, n) for t in types for n in names[t] if n in asked]
    macros = set(re.findall(r"^#define (\w+)[ \t]", text, re.M))
    values = sorted(w for w in words if (w in macros and w not in kinds and not w.endswith("_BASE")) or w.endswith("_IRQn"))
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "core_cm4.h").write_text("#include <stdint.h>\n#define __I volatile const\n#define __O volatile\n#define __IO volatile\n#define __IM\n#define __OM\n#define __IOM\n")
        (d / "system_stm32g4xx.h").write_text("")
        lines = [f'printf("part {p} %lx\\n", (unsigned long)(uintptr_t){p});' for p in parts]
        lines += [f'printf("field {t} {n} %zu %zu\\n", offsetof({t}, {n}), sizeof((({t} *)0)->{n}));' for t, n in fields]
        lines += [f'printf("value {v} %lx\\n", (unsigned long)({v}));' for v in values]
        (d / "ask.c").write_text(f'#include <stddef.h>\n#include <stdio.h>\n#include "{header()}"\nint main(void) {{\n' + "\n".join(lines) + "\n}\n")
        subprocess.run(["gcc", "-w", "-I", d, "-o", d / "ask", d / "ask.c"], check=True)
        said = [line.split() for line in subprocess.run([d / "ask"], check=True, capture_output=True, text=True).stdout.splitlines()]
    out = ["/* Made by chip.py from ST's header stm32g474xx.h: only what is used. The names are those of the reference manual RM0440 */",
           "#ifndef CHIP_H", "#define CHIP_H", "", "#include <stdint.h>", ""]
    for t in types:
        out.append("typedef struct {")
        at = 0
        for _, _, n, offset, size in sorted((s for s in said if s[0] == "field" and s[1] == t), key=lambda s: int(s[3])):
            offset, size = int(offset), int(size)
            if size % 4 or offset % 4:
                sys.exit(f"{t}.{n} isn't made of whole words")
            if offset > at:
                out.append(f"    uint32_t gap_{at:x}[{(offset - at) // 4}];")
            out.append(f"    volatile uint32_t {n}{f'[{size // 4}]' if size > 4 else ''};")
            at = offset + size
        out += [f"}} {t};", ""]
    for k, p, *a in said:
        if k == "part":
            out += [f"#define {p}_BASE 0x{int(a[0], 16):08x}u", f"#define {p} (({kinds[p]} *){p}_BASE)"]
    out.append("")
    out += [f"#define {v} {f'0x{int(a, 16):08x}u' if not v.endswith(('_Pos', '_IRQn')) else int(a, 16)}" for k, v, *a in said if k == "value" for a in a]
    return "\n".join(out + ["", "#endif", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    new, at = made(), HERE / "chip.h"
    if a.check:
        if not at.exists() or at.read_text() != new:
            sys.exit("chip.h isn't what chip.py makes: run port/stm32g474/chip.py")
        print("chip.h agrees with ST's header")
    else:
        at.write_text(new)
        print(f"chip.h: {len(new.splitlines())} lines")

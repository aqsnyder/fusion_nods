#!/usr/bin/env python3
"""Draws the letters for the signs in the picture and writes them down for app/signs.c. They are the same as in gateware/model/signs.py: Aileron
(CC0), which comes with Pillow, at 26 pixels.

    python3 tools/letters.py            # writes app/letters.c
    python3 tools/letters.py --check    # says whether it is up to date
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path(__file__).resolve().parents[1] / "app/letters.c"
LETTERS = " %+-.:?0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZhm"
BASE, PEN = 25, 8               # row of the base line, and the column at which the letter is drawn here


def main():
    font = ImageFont.load_default(26)
    table, ink = [], []
    for c in LETTERS:
        im = Image.new("L", (40, 40))
        ImageDraw.Draw(im).text((PEN, BASE), c, font=font, fill=255, anchor="ls")
        a = np.array(im)
        rows, cols = (np.nonzero((a > 85).any(axis=k))[0] for k in (1, 0))
        first, last, left = (rows[0], rows[-1], cols[0]) if len(rows) else (0, -1, PEN)
        assert last < 32 and (not len(cols) or cols[-1] - left < 32)
        bits = [[int(sum(1 << i for i, v in enumerate(a[r, left:left + 32]) if how(v))) for how in (lambda v: v > 170, lambda v: 85 < v <= 170)]
                for r in range(first, last + 1)]
        table.append(f"    {{{ord(c)}, {round(font.getlength(c))}, {left - PEN}, {first}, {len(bits)}, {len(ink)}}},")
        ink += bits
    lines = ["/* Made by tools/letters.py from Pillow's Aileron (CC0). Don't edit it. */", '#include "letters.h"', "",
             "const struct letter letters[] = {", *table, "    {0, 0, 0, 0, 0, 0},", "};", "", "const uint32_t letter_ink[][2] = {"]
    lines += ["    " + " ".join(f"{{{a:#x}, {b:#x}}}," for a, b in ink[i:i + 8]) for i in range(0, len(ink), 8)]
    return "\n".join(lines + ["};", ""])


if __name__ == "__main__":
    text = main()
    if "--check" in sys.argv:
        sys.exit(0 if OUT.exists() and OUT.read_text() == text else "Not up to date, run firmware/tools/letters.py")
    OUT.write_text(text)

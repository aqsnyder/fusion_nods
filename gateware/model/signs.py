"""The signs that the wearer sees, as the microcontroller draws them for rtl/fusion/signs.sv: battery with the hours left, the way the heat is
shown, the near setting, a warning while the infrared light is on, which others can see, and a cross for trimming the heat.

    python3 signs.py FILE.png       # draws them, four times as large

The letters are Aileron (CC0), which comes with Pillow.
"""
import sys

import numpy as np

import goggle as g

ROWS, COLS = 64, 512
LINE = 0, 0, 32, 512            # first row and column in the small picture, rows, columns: the line with the signs
CROSS = 32, 0, 31, 32
DOWN = 18.6                     # degrees below the middle: the line's upper edge


def picture(battery=0.7, left="6:40", mode="HEAT", near="NEAR 5 m", light=True):
    """64 x 512 pixels: 0 nothing, 1 dark, 2 half bright, 3 bright. battery is a share of 1, left the hours and minutes it lasts."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("L", (COLS, ROWS))
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default(26)
    d.rounded_rectangle((6, 6, 51, 26), 4, outline=255, width=2)
    d.rectangle((52, 12, 55, 20), fill=255)
    d.rectangle((10, 10, 10 + round(37 * battery), 22), fill=255)
    for x, text in ((66, left), (170, mode), (312, near), (468, "IR" if light else "")):
        d.text((x, 25), text, font=font, fill=255, anchor="ls")
    a = np.array(im)
    y, x = np.mgrid[0:31, 0:31] - 15
    arm = (np.minimum(abs(x), abs(y)) < 1) & (np.maximum(abs(x), abs(y)) > 3) & (np.maximum(abs(x), abs(y)) < 13)
    a[CROSS[0]:CROSS[0] + 31, CROSS[1]:CROSS[1] + 31] = 255 * arm
    near_to = np.zeros((ROWS + 4, COLS + 4), bool)
    for i in range(5):                                                          # dark for two pixels round everything
        for j in range(5):
            near_to[i:i + ROWS, j:j + COLS] |= a > 85
    return np.where(a > 170, 3, np.where(a > 85, 2, near_to[2:-2, 2:-2])).astype(np.uint8)


def words(px):
    """For the table SIGNS: eight pixels to a word, the leftmost in the lowest bits."""
    return (px.reshape(-1, 8).astype(np.int64) << 2 * np.arange(8)).sum(1)


def shape(part):
    row, col, rows, cols = part
    return rows << 19 | cols // 8 << 12 | row << 6 | col // 8


def registers(off=((0, 0), (0, 0)), line_off=None, line=True, cross=True, light=120, eyepiece="custom"):
    """off: how far the cross is moved for each eye, columns and rows, so that the two are seen as one. line_off: the same for the line, which needs
    another where one eyepiece shows things larger than the other. None: like the cross."""
    out = {"SIGN_LIGHT": light, "SIGN_A": shape(LINE) * line, "SIGN_B": shape(CROSS) * cross}
    first = (g.SCR_COLS - LINE[3]) // 2, round((g.SCR_ROWS - 1) / 2 + float(g.radius_of(DOWN, "green", eyepiece)))
    apart = round(float(g.radius_of(DOWN + 0.4, "red", eyepiece) - g.radius_of(DOWN + 0.4, "blue", eyepiece)) / 2)      # rows that red stands lower, and blue higher
    middle = g.SCR_COLS // 2 - 15, g.SCR_ROWS // 2 - 15
    for window, at, a, moved in (("A", first, apart, line_off or off), ("B", middle, 0, off)):
        for eye, (x, y) in zip(("LEFT", "RIGHT"), moved):
            out[f"SIGN_{window}_{eye}"] = (a & 31) << 27 | at[1] + y << 16 | at[0] + x
    return out


def lay_over(screen, px, reg, eye):
    """Puts them on a screen of 1760 x 2560 x 3, as the FPGA does."""
    for window in "AB":
        s, at = reg[f"SIGN_{window}"], reg[f"SIGN_{window}_{('LEFT', 'RIGHT')[eye]}"]
        rows, cols, row, col = s >> 19, 8 * (s >> 12 & 127), s >> 6 & 63, 8 * (s & 63)
        part = px[row:row + rows, col:col + cols]
        down, right = ((at >> 27) + 16) % 32 - 16, ((at >> 12 & 15) + 8) % 16 - 8
        for c, way in enumerate((1, 0, -1)):
            r, k = (at >> 16 & 0x7ff) + way * down, (at & 0xfff) + way * right
            there = screen[r:r + rows, k:k + cols, c]
            there[part > 0] = 0
            if c == 1:
                there += np.array([0, 0, reg["SIGN_LIGHT"] >> 1, reg["SIGN_LIGHT"]], screen.dtype)[part]


if __name__ == "__main__":
    from PIL import Image
    Image.fromarray((picture() * 85).astype(np.uint8)).resize((COLS * 4, ROWS * 4), Image.NEAREST).save(sys.argv[1])

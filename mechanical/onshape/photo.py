#!/usr/bin/env python3
"""The two pictures of the goggle in the documents, taken from Onshape's shaded views of the assembly.

    python3 mechanical/onshape/photo.py                # both, into docs/assets/img/
    python3 mechanical/onshape/photo.py closed         # goggle-render.png: as it is worn
    python3 mechanical/onshape/photo.py open           # goggle-open.png: covers off, boards named

"open" suppresses the covers, their screws and the drying bags, and for one picture the pods, while the pictures are taken, and then puts them back.
If it is interrupted, run it again: it ends with every part in place. Needs Onshape access and Pillow.
"""
import base64
import io
import math
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

import calls
import model

IMG = pathlib.Path(__file__).resolve().parents[2] / "docs/assets/img"
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
COVERS = {"Sensor head assembly": ("Rear cover", "Bottom cover", "Button lid", "Key", "O-ring 66", "O-ring 72", "O-ring 29", "Screw M1.6 x 3, countersunk", "Sealing screw", "Drying bag"),
          "Display pod assembly": ("Pod cover", "O-ring 41", "Screw M1.6 x 3", "Drying bag"), "Battery pack assembly": ("Battery lid", "O-ring 108", "Vent cover", "Umbrella valve", "Screw M2 x 6", "Drying bag", "Wire cloth")}
PODS = {"Goggle": ("Display pod",)}                             # they stand right behind the housing


class View:
    """A camera: seen from az degrees to the wearer's left of straight ahead and el degrees up, on a point (x, ahead, up), at so many mm per pixel."""

    def __init__(self, tab, az, el, at, size, scale):
        a, e = math.radians(az), math.radians(el)
        right, back = (math.cos(a), math.sin(a), 0), (math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
        up = tuple(back[(i + 1) % 3] * right[(i + 2) % 3] - back[(i + 2) % 3] * right[(i + 1) % 3] for i in range(3))
        self.tab, self.size, self.scale, self.rows = tab, size, scale, (right, up, back)
        self.shift = [-sum(r[i] * p for i, p in enumerate((at[0], -at[1], at[2]))) for r in self.rows]

    def on(self, x, f, z):
        """Where a point of the goggle is in the picture, in pixels."""
        u, v, _ = (sum(r[i] * p for i, p in enumerate((x, -f, z))) + s for r, s in zip(self.rows, self.shift))
        return self.size[0] / 2 + u / self.scale, self.size[1] / 2 - v / self.scale

    def take(self, call, els):
        m = ",".join(f"{c:.6f}" for r, s in zip(self.rows, self.shift) for c in (*r, s / 1000))
        w, h = self.size
        r = call("GET", f"/assemblies{model.BASE}/e/{els[self.tab]}/shadedviews?viewMatrix={m}&outputWidth={w}&outputHeight={h}&pixelSize={self.scale / 1000}&edges=show&useAntiAliasing=true")
        shot = Image.open(io.BytesIO(base64.b64decode(r["images"][0]))).convert("RGBA")
        page = Image.new("RGBA", shot.size, "white")
        page.alpha_composite(shot)
        return page.convert("RGB")


# view, title, and what to name in it: text, point (x to the wearer's left, ahead of the eyes, up), where the text goes in the picture in pixels
CLOSED = [
    (View("Goggle", 35, 25, (0, 66, 17), (900, 800), 0.19), "", []),
    (View("Goggle", 150, 25, (0, 66, 17), (900, 800), 0.19), "", []),
    (View("Goggle", 35, -30, (0, 66, 15), (900, 800), 0.19), "", []),
    (View("Battery pack assembly", 35, 25, (-1, 9, 0), (900, 800), 0.19), "", []),
]
OPEN = [
    (View("Goggle", 152, 24, (0, 76, 14), (900, 760), 0.17), "Sensor head from behind: pods, rear cover and buttons off", [
        ("F: buttons and light drivers", (47.9, 74, -9), (165, 700)),
        ("B: camera sensor, two", (31, 56.9, 9), (430, 725)),
        ("C: flex to the thermal core", (0, 56, 4), (670, 670)),
        ("B", (-31, 56.9, 9), (810, 560)),
    ]),
    (View("Display pod assembly", 35, 20, (0, 32, 0), (900, 760), 0.1), "Pod from ahead, cover off", [
        ("D: screen board", (4, 45.9, -12), (640, 700)),
    ]),
    (View("Battery pack assembly", 18, 18, (-1, 9, -2), (900, 760), 0.16), "Battery pack, lid off", [
        ("E: battery board", (0, 6.5, -37), (180, 720)),
        ("four 21700 cells", (11, 22, 20), (640, 60)),
    ]),
    (View("Sensor head assembly", 0, -90, (0, 85, -15), (900, 760), 0.125), "A: main board, straight from below", [
        ("USB-C", (-27, 92, -21), (130, 150)),
        ("cables to the screens", (38.4, 78, -23), (740, 725)),
        ("camera and core flexes", (0, 71, -20), (450, 725)),
    ]),
]


def off(call, els, away, what):
    """Take parts out of the assemblies, or put them back."""
    for tab, names in what.items():
        there = call("GET", f"/assemblies{model.BASE}/e/{els[tab]}?includeNonSolids=true")["rootAssembly"]["instances"]
        ids = [i["id"] for i in there if i["name"].startswith(names)]
        call("POST", f"/assemblies{model.BASE}/e/{els[tab]}/modify", {"suppressInstances" if away else "unsuppressInstances": ids, "editDescription": "Parts off for a picture" if away else "Parts back on"})


def sheet(shots, name, columns=2, gap=10):
    """Pictures side by side, with their names and labels."""
    big, small = ImageFont.truetype(FONT.replace("Regular", "Bold"), 26), ImageFont.truetype(FONT, 25)
    rows = [shots[i:i + columns] for i in range(0, len(shots), columns)]
    page = Image.new("RGB", (max(sum(v.size[0] for _, v, _, _ in r) for r in rows), sum(max(v.size[1] for _, v, _, _ in r) for r in rows) + gap * (len(rows) - 1)), "white")
    draw, y = ImageDraw.Draw(page), 0
    for r in rows:
        x = 0
        for picture, view, title, labels in r:
            page.paste(picture, (x, y))
            draw.text((x + 24, y + 14), title, "#111", big, stroke_width=4, stroke_fill="white")
            for text, point, place in labels:
                px, py = view.on(*point)
                a, b = (x + px, y + py), (x + place[0], y + place[1])
                below = b[1] > a[1]
                for colour, wide in (("white", 6), ("#111", 2)):
                    draw.line((*a, b[0], b[1] + (-18 if below else 18)), colour, wide)
                draw.ellipse((a[0] - 6, a[1] - 6, a[0] + 6, a[1] + 6), "#111", "white", 2)
                draw.text(b, text, "#111", small, "mm", stroke_width=4, stroke_fill="white")
            x += view.size[0]
        y += max(v.size[1] for _, v, _, _ in r) + gap
    page.save(IMG / name)
    print(IMG / name)


def main(*which):
    call = calls.session()
    els = model.elements(call)
    take = lambda views: [(p, *v) for p, v in zip(pool.map(lambda v: v[0].take(call, els), views), views)]
    with ThreadPoolExecutor(4) as pool:
        if "closed" in which or not which:
            sheet(take(CLOSED), "goggle-render.png")
        if "open" in which or not which:
            try:
                off(call, els, True, COVERS)
                shots = take(OPEN[1:])
                off(call, els, True, PODS)
                shots = take(OPEN[:1]) + shots
            finally:
                off(call, els, False, COVERS)
                off(call, els, False, PODS)
            sheet(shots, "goggle-open.png")


if __name__ == "__main__":
    main(*sys.argv[1:])

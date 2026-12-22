#!/usr/bin/env python3
"""The two pictures of the goggle in the documents, taken from Onshape's shaded views of the assembly.

    python3 mechanical/onshape/photo.py                # both, into docs/assets/img/
    python3 mechanical/onshape/photo.py closed         # goggle-render.png: as it is worn
    python3 mechanical/onshape/photo.py open           # goggle-open.png: covers off, boards named

"open" suppresses the covers and their screws in the assembly while the pictures are taken, and then puts them back. If it is
interrupted, run it again: it ends with every part in place. Needs Onshape access and Pillow.
"""
import base64
import io
import math
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

import layout
import model

IMG = pathlib.Path(__file__).resolve().parents[2] / "docs/assets/img"
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
COVERS = {"Sensor head assembly": ("Rear cover", "Bottom cover", "Button cover"), "Display pod assembly": ("Pod cover",), "Battery pack assembly": ("Battery lid", "Battery gasket")}
HOLDS = ("Screw M2 x 5, pan head", "Screw M1.6 x 4, pan head", "Screw M2.5")        # these hold boards and brackets, all other screws hold covers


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
    (View("Goggle", 35, 25, (6, 64, 20), (900, 800), 0.178), "", []),
    (View("Goggle", 150, 25, (-2, 64, 18), (900, 800), 0.178), "", []),
    (View("Goggle", 35, -30, (4, 64, 16), (900, 800), 0.178), "", []),
    (View("Battery pack assembly", 35, 25, (0, 13, -1), (900, 800), 0.178), "", []),
]
OPEN = [
    (View("Goggle", 150, 24, (-4, 64, 21), (900, 840), 0.178), "From behind, rear and side covers off", [
        ("F: buttons and light drivers", (47.9, 88, 44.5), (190, 105)),
        ("B: camera sensor, two", (31, 62.9, 44), (420, 66)),
        ("C: flex to the thermal core", (-3, 61.9, 40), (640, 105)),
        ("B", (-31, 62.9, 44), (815, 160)),
    ]),
    (View("Goggle", 8, -42, (0, 64, 21), (900, 840), 0.178), "From below, bottom and pod covers off", [
        ("A: main board", (-37, 89, 15.3), (105, 165)),
        ("D: screen board, two", (33, 45.9, -11), (640, 805)),
        ("D", (-31, 45.9, -11), (60, 700)),
    ]),
    (View("Battery pack assembly", 18, 18, (0, 13, 0), (900, 700), 0.140), "Battery pack, lid off", [
        ("E: battery board", (-3, 6, -22), (150, 660)),
        ("Two 21700 cells", (0, 25, 20), (640, 60)),
    ]),
    (View("Sensor head assembly", 0, -90, (0, 88, 15), (900, 700), 0.125), "Main board, straight from below", [
        ("USB-C", (-27, 97, 13), (250, 130)),
        ("cables to the screens", (13, 82, 13), (650, 655)),
        ("flexes from the cameras and the core", (-31, 76, 13), (250, 655)),
    ]),
]


def off(call, els, away):
    """Take the covers and the battery pack out of the assemblies, or put them back."""
    for tab, names in {**COVERS, "Goggle": ("Battery pack",)}.items():
        there = call("GET", f"/assemblies{model.BASE}/e/{els[tab]}?includeNonSolids=true")["rootAssembly"]["instances"]
        ids = [i["id"] for i in there if i["name"].startswith(names) or (tab != "Goggle" and i["name"].startswith("Screw") and not i["name"].startswith(HOLDS))]
        call("POST", f"/assemblies{model.BASE}/e/{els[tab]}/modify", {"suppressInstances" if away else "unsuppressInstances": ids, "editDescription": "Covers off for a picture" if away else "Covers back on"})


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
    call = layout.session()
    els = model.elements(call)
    take = lambda views: [(p, *v) for p, v in zip(pool.map(lambda v: v[0].take(call, els), views), views)]
    with ThreadPoolExecutor(4) as pool:
        if "closed" in which or not which:
            sheet(take(CLOSED), "goggle-render.png")
        if "open" in which or not which:
            try:
                off(call, els, True)
                shots = take(OPEN)
            finally:
                off(call, els, False)
            sheet(shots, "goggle-open.png")


if __name__ == "__main__":
    main(*sys.argv[1:])

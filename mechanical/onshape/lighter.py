#!/usr/bin/env python3
"""What came off between two versions of the model (D-146): cuts through the parts that changed, laid over one another, and what those parts weigh.

    git show 4a379c7:docs/viewer/goggle.glb > OLDER.glb
    python3 mechanical/onshape/lighter.py OLDER.glb          # docs/assets/img/lighter.svg; needs manifold3d and numpy, and no access to Onshape

Light grey stays, orange came off, blue was added. The weights are the shapes' volumes times 2.70, the density of 6061.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mechanical/helmet"))
import helmet  # noqa: E402

STAYS, OFF, ON, INK, SOFT = "#c3c9d2", "#f47230", "#257de0", "#191919", "#666666"
S, LETTERS = 8, 23                                          # pixels per mm, and the height of the letters
# Which axis points right, which up, and along which one it is cut: x to the wearer's left, ahead of the eye, up
PLANES = {"across": (0, 2, 1), "lengthwise": (1, 2, 0), "level": (0, 1, 2)}
# unit, parts, how it is cut and where (mm), the window (left, right, bottom, top), where it goes on the sheet (mm from the left and the top), and what stands above it
CUTS = [
    ("head", ["Sensor housing"], "across", 60, (-50, 53.5, -14.5, 14.5), (0, 19), "Sensor housing", "Cut 60 mm ahead of the eyes, where the thermal core sits between the cameras"),
    ("head", ["Sensor housing"], "level", -20, (-50, 53.5, 63.5, 98), (0, 58), "", "Cut through the main board's bay, its front upwards"),
    ("left camera", ["Camera cell"], "lengthwise", 31, (57.5, 91, -12.5, 12.5), (114, 19), "Two camera cells", "Cut lengthwise, the lens on the right"),
    ("left pod", ["Display carrier", "Pod body"], "across", 42, (9, 55, -24, 26.5), (114, 56), "Two display carriers", "In their pods, behind the screen"),
    ("left pod", ["Pod cover"], "lengthwise", 32, (45.5, 52.5, -24, 16.5), (168, 19), "Two pod covers", "Thinner between the ribs"),
]


def grams(solid):
    return solid.volume() / 1000 * 2.70


def slices(solids, how, at):
    """The cut as one flat shape."""
    right, up, along = PLANES[how]
    rows = [[float(k == axis) for k in range(3)] + [0.0] for axis in (right, up, along)]
    rows[2][3] = -at
    flat = [solid.transform(rows).slice(0) for solid in solids]
    return sum(flat[1:], flat[0])


def main(older):
    before, now = ({(unit, name): solid for unit, name, solid in helmet.read_glb(pathlib.Path(p))[1]} for p in (older, ROOT / "docs/viewer/goggle.glb"))
    wide, high = 212 * S, 107 * S
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide} {high}" font-family="sans-serif" font-size="{LETTERS}">', f'<rect width="{wide}" height="{high}" fill="#fff"/>']
    for k, (fill, text) in enumerate(((STAYS, "stays"), (OFF, "came off"), (ON, "added"))):
        svg.append(f'<rect x="{155 * k}" y="8" width="26" height="20" fill="{fill}"/><text x="{34 + 155 * k}" y="26" fill="{INK}">{text}</text>')
    for unit, parts, how, at, (a, b, low, top), (x0, y0), name, note in CUTS:
        was, has = (slices([m[unit, p] for p in parts], how, at) for m in (before, now))
        for shape, fill in ((was ^ has, STAYS), (was - has, OFF), (has - was, ON)):
            d = "".join("M" + "L".join(f"{(x0 + x - a) * S:.1f} {(y0 + top - y) * S:.1f}" for x, y in loop) + "Z" for loop in shape.to_polygons())
            if shape.area() > 0.5:                            # mm2
                svg.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd"/>')
        if name:
            n = 1 if unit == "head" else 2
            g = [n * grams(m[unit, parts[0]]) for m in (before, now)]
            digits = int(g[0] < 50)
            print(f"{name:22} {g[0]:6.2f} -> {g[1]:6.2f} g")
            svg.append(f'<text x="{x0 * S}" y="{y0 * S - 46}" font-weight="600" fill="{INK}">{name}: {g[0]:.{digits}f} → {g[1]:.{digits}f} g</text>')
        svg.append(f'<text x="{x0 * S}" y="{y0 * S - 17}" fill="{SOFT}">{note}</text>')
    (ROOT / "docs/assets/img/lighter.svg").write_text("\n".join(svg + ["</svg>"]) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])

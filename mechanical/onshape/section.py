#!/usr/bin/env python3
"""Draw docs/assets/img/section.svg, the real parts cut through one eye and through the thermal core, and section-pods.svg, the two pods beside each other.

    python3 mechanical/onshape/section.py            # needs Onshape access, manifold3d and numpy
    python3 mechanical/onshape/section.py pods       # only the two pods
"""
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import calls
import layout
import model

IMG = pathlib.Path(__file__).resolve().parents[2] / "docs/assets/img"
S = 8                                                           # pixels per mm
VIEW = {"eye": (-38, 38), "core": (-38, 66)}                    # above the eye from, to
AHEAD = (-8, 126)
FROM = {"eye": -9.25, "core": 36}                               # where each half begins when it is shown alone: its <view> in the drawing
STEEL, METAL, PLATE, GLASS, FLEX, RUBBER = "#7d828a", "#c3c9d2", "#dde1e7", "#a9cbe0", "#e0a030", "#4b4d52"
COLOURS = [("quarter-wave", "#f47230"), ("body for the ready", "#f6b48c"), ("its own thread", "#f47230"), ("eyepiece, lens", GLASS), ("eyepiece, tube", "#8b8f98"), ("behind its screen", PLATE),
           ("eyepiece, base", "#b9bdc6"), ("O-ring", RUBBER), ("shoe", "#5b5e66"), ("Mount bridge", PLATE), ("window ring", PLATE), ("window cap", PLATE), ("window", GLASS), ("Near lens", GLASS), ("Lens flap", "#6a6d75"), ("cable boot", RUBBER), ("filling", "#d9cba6"),
           ("cable frame", PLATE), ("elbow", RUBBER), ("chamber cap", PLATE), ("Battery socket", "#8b8f98"), ("Battery plug", STEEL), ("nut of the battery", STEEL), ("Board C", FLEX), ("Board", "#3f9a5f"), ("flex connector", "#e6dcae"), ("connector", "#e6dcae"), ("DF40", "#e6dcae"),
           ("flex", FLEX), ("tail", FLEX), ("Lens cell", PLATE), ("Field lens retaining", METAL), ("Eyepiece front", METAL), ("front element", GLASS), ("cover glass", GLASS), ("Low-light lens", "#8b8f98"),
           ("Lens", GLASS), ("Screen", "#4a78c0"), ("Image sensor", "#4a78c0"), ("FPGA", "#4a78c0"), ("Thermal core", "#e08a52"), ("Thermal pad", "#d58bd0"),
           ("Eyecup", RUBBER), ("crew", STEEL), ("pin", STEEL), ("pellet", RUBBER), ("Stop line", RUBBER), ("Copper braid", "#c98a5a"),
           ("housing", METAL), ("body", METAL), ("cell", PLATE), ("cover", PLATE), ("carrier", PLATE), ("ring", PLATE)]
# text, the point it names, where the text goes: (ahead of the eye, up)
NOTES = {
    "eye": [("eyecup", (15, -19.3), (4, -31)), ("pancake lens", (24, -14), (17, -35)), ("lens cell, turns to focus", (33, -17.4), (36, -30)), ("screen", (39.3, -7), (47, -36)),
            ("eye-spacing pins", (34.5, 22.8), (20, 31)), ("board D", (45.4, 8.4), (37, 36)), ("pod carrier", (55.8, 18.5), (49, 29)), ("board B with the IMX585", (58.4, 10.8), (65, 35)),
            ("flap with the near lens, open", (80, 14.9), (92, 28)), ("window, sapphire", (91.2, 6), (112, 9)), ("8.45 mm f/1.0 lens", (84, -4), (112, 1)), ("camera cell", (76, -9.6), (112, -7)), ("board A", (91, -17.9), (112, -15)),
            ("housing", (95.6, -21.5), (112, -23)), ("bottom cover", (89, -25.2), (98, -33)), ("camera flex", (67.6, -16.5), (76, -35)), ("pod cable in its boot", (57, -16.9), (59, -31))],
    "core": [("dovetail shoe", (100, 56), (80, 62)), ("battery plug", (70, 45), (58, 56)), ("its socket", (98, 38), (78, 31)), ("cap with an O-ring", (111.2, 34.5), (114, 26)), ("mount bridge, hollow", (76, 21), (57, 32)),
             ("pod carrier", (57, 17), (45, 24)), ("core connector", (57.6, 3), (44, 11)), ("board C, a flex", (56.2, -2), (44.5, 3)), ("rear cover", (53.3, -8), (43, -6)), ("Boson+ 640", (78, -1), (78, -2)),
             ("O-ring", (71.8, -12.1), (55, -22)), ("germanium window", (100.2, 3), (115, 11)), ("housing", (94, 11), (108, 18)), ("FPGA", (81, -16.4), (62, -30)), ("pad to the housing", (91, -15.2), (114, -15)),
             ("board A", (91.5, -17.9), (112, -21)), ("bottom cover", (72, -25.2), (74, -35)), ("purge port", (86.2, -23), (96, -33))],
}

# the pods seen from above, cut at the height of the eye: (ahead of the eye, to the wearer's left)
PODS = {"pod": ("The custom eyepiece", [
            ("eyecup", (14, 18.6), (7, 27)), ("cover glass", (19.3, 10), (7, 13.5)), ("three lenses, two of them cemented", (23, -15.5), (12, -31)), ("lens cell, turns to focus", (26, 19.8), (18, 31)),
            ("focus thread", (31, -18.3), (30, -27)), ("screen", (39.1, 8), (37, 31)), ("pod body FN-101", (44, 17.9), (46, 27)), ("carrier", (40.4, -15), (40.4, -27)), ("board D", (45.4, -12), (49, -27))]),
        "ready pod": ("The eyepiece that can be bought", [
            ("eyecup", (14, 18.6), (7, 27)), ("lens", (14.5, 8), (7, 13.5)), ("focus ring, its tube may turn", (17, -18.6), (8, -27)), ("flange in its seat", (29.1, 18.5), (20, 31)),
            ("screw into a foot", (36, -15), (30, -27)), ("fins, then heat gel", (37.4, 5), (37.8, 31)), ("pod body FN-145", (44, 17.9), (46, 27)), ("carrier, board D and cover: the same", (40.4, -15), (38.5, -31))])}


def colour(name):
    return next((c for key, c in COLOURS if key in name), "#9aa0a8")


def cut(parts, x=None, z=None):
    """Section at x: [(name, [closed loops of (ahead of the eye, up)])], or at z: (ahead of the eye, to the wearer's left)."""
    out = []
    for name, solid in parts:
        # turn the solid so that x becomes z, -y becomes x and z becomes y, then slice
        loops = (solid.transform(((0, -1, 0, 0), (0, 0, 1, 0), (-1, 0, 0, 0))).slice(-x) if z is None else solid.transform(((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0))).slice(z)).to_polygons()
        if len(loops):
            out.append((name, loops))
    return out


def drawn(parts, notes, px, f1, z0):
    """The pieces of one cut: the line of sight with the eye, the parts, their names, and the scale below. px turns millimetres into pixels; f1 and z0 = its right and its lower end."""
    svg = []
    (xa, ya), (xb, _) = px(-6, 0), px(f1, 0)
    svg.append(f'<line x1="{xa}" y1="{ya}" x2="{xb}" y2="{ya}" stroke="#999" stroke-dasharray="14 4 3 4"/>')
    ex, ey = px(-3.4, 0)
    svg.append(f'<path d="M{ex} {ey - 34} Q{ex + 54} {ey} {ex} {ey + 34}" fill="none" stroke="#333" stroke-width="2"/><text x="{ex + 2}" y="{ey - 42}" text-anchor="middle">eye</text>')
    for name, loops in sorted(parts, key=lambda p: "housing" not in p[0] and "body" not in p[0]):
        d = "".join("M" + "L".join("%.1f %.1f" % px(*p) for p in loop) + "Z" for loop in loops)
        svg.append(f'<path d="{d}" fill="{colour(name)}" fill-rule="evenodd" stroke="#333" stroke-width="0.7"><title>{name}</title></path>')
    for text, at, to in notes:
        (x1, y1), (x2, y2) = px(*at), px(*to)
        if abs(x1 - x2) + abs(y1 - y2) > 30:
            side = 0 if abs(x2 - x1) < len(text) * 4.6 else (1 if x1 > x2 else -1)
            xe, ye = (x2 + side * (len(text) * (5.4 if text.isupper() else 4.2) + 3), y2 - 5) if side else (x2, y2 + (-16 if y2 > y1 else 5))
            svg.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{xe:.0f}" y2="{ye:.0f}" stroke="#222" stroke-width="0.9"/><circle cx="{x1:.0f}" cy="{y1:.0f}" r="2.4" fill="#222"/>')
        svg.append(f'<text x="{x2:.0f}" y="{y2:.0f}" text-anchor="middle">{text}</text>')
    for f in range(0, f1, 10):
        a, b = px(f, z0)
        svg.append(f'<line x1="{a}" y1="{b}" x2="{a}" y2="{b + 6}" stroke="#666"/><text x="{a}" y="{b + 21}" text-anchor="middle" font-size="13" fill="#666">{f}{" mm" if f == 0 else ""}</text>')
    return svg


def write(name, svg, wide, high):
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide} {high}" font-family="sans-serif" font-size="16">', f'<rect width="{wide}" height="{high}" fill="#fff"/>'] + svg
    svg.append("</svg>")
    (IMG / name).write_text("\n".join(svg) + "\n")
    print(IMG / name)


def pods(call, els):
    """The pod for the custom eyepiece and the one for that which can be bought, with the eye at the same place."""
    f0, f1, low, high, wide = -8, 54, -33, 33, 510
    svg = []
    for k, (key, (title, notes)) in enumerate(PODS.items()):
        px = lambda f, z: (10 + k * wide + (f - f0) * S, 34 + (high - z) * S)
        svg.append(f'<text x="{14 + k * wide}" y="26" font-size="20" font-weight="600">{title}</text>')
        svg += drawn(cut(model.solids(call, els, key), z=0.01), notes, px, f1, low)
    write("section-pods.svg", svg, 2 * wide + 10, 34 + (high - low) * S + 32)


def main(only=None):
    call = calls.session()
    els = model.elements(call)
    pods(call, els)
    if only == "pods":
        return
    v = layout.evaluate()
    keys = ("pod", "camera", "head")
    with ThreadPoolExecutor(3) as pool:
        got = dict(zip(keys, pool.map(lambda k: model.solids(call, els, k), keys)))
    # the pod is drawn straight behind its camera: that is how they stand at an eye spacing of twice the cameras' distance from the centre
    x = v["cam_x"]
    eye = got["head"] + [(n, s.translate((x, 0, 0))) for n, s in got["pod"]] + [(n, s.translate((x, 0, v["cam_z"]))) for n, s in got["camera"]]
    views = [("eye", f"Through the left eye and its camera, {2 * x:.0f} mm eye spacing", cut(eye, x + 0.01)), ("core", "Through the thermal core, on the centreline", cut(got["head"], 0.01))]
    f0, f1 = AHEAD
    w, gap, top = (f1 - f0) * S, 58, 0
    svg = []
    for key, title, parts in views:
        z0, z1 = VIEW[key]
        px = lambda f, z: (10 + (f - f0) * S, 34 + top + (z1 - z) * S)
        svg.append(f'<text x="14" y="{top + 26}" font-size="20" font-weight="600">{title}</text>')
        svg += drawn(parts, NOTES[key], px, f1, z0)
        left, high = px(FROM[key], 0)[0], top + 38
        top += (z1 - z0) * S + gap + 10
        svg.append(f'<view id="{key}" viewBox="{left:g} {high} {w + 20 - left:g} {top - 6 - high}"/>')
    write("section.svg", svg, w + 20, top)


if __name__ == "__main__":
    main(*sys.argv[1:])

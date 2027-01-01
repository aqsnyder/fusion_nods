#!/usr/bin/env python3
"""Draw docs/assets/img/section.svg: the real parts cut through one eye and through the thermal core.

    python3 mechanical/onshape/section.py            # needs Onshape access, manifold3d and numpy
"""
import pathlib
from concurrent.futures import ThreadPoolExecutor

import calls
import layout
import model

OUT = pathlib.Path(__file__).resolve().parents[2] / "docs/assets/img/section.svg"
S = 8                                                           # pixels per mm
VIEW = {"eye": (-38, 38), "core": (-38, 66)}                    # above the eye from, to
AHEAD = (-8, 126)
FROM = {"eye": -9.25, "core": 36}                               # where each half begins when it is shown alone: its <view> in the drawing
STEEL, METAL, PLATE, GLASS, FLEX, RUBBER = "#7d828a", "#c3c9d2", "#dde1e7", "#a9cbe0", "#e0a030", "#4b4d52"
COLOURS = [("quarter-wave", "#f47230"), ("O-ring", RUBBER), ("shoe", "#5b5e66"), ("Mount bridge", PLATE), ("window ring", PLATE), ("window cap", PLATE), ("window", GLASS), ("Near lens", GLASS), ("Lens flap", "#6a6d75"), ("cable boot", RUBBER), ("filling", "#d9cba6"),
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


def colour(name):
    return next((c for key, c in COLOURS if key in name), "#9aa0a8")


def cut(parts, x):
    """Section at x: [(name, [closed loops of (ahead of the eye, up)])]."""
    out = []
    for name, solid in parts:
        # turn the solid so that x becomes z, -y becomes x and z becomes y, then slice
        loops = solid.transform(((0, -1, 0, 0), (0, 0, 1, 0), (-1, 0, 0, 0))).slice(-x).to_polygons()
        if len(loops):
            out.append((name, loops))
    return out


def main():
    call = calls.session()
    els = model.elements(call)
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
        (xa, ya), (xb, _) = px(-6, 0), px(f1, 0)
        svg.append(f'<line x1="{xa}" y1="{ya}" x2="{xb}" y2="{ya}" stroke="#999" stroke-dasharray="14 4 3 4"/>')
        ex, ey = px(-3.4, 0)
        svg.append(f'<path d="M{ex} {ey - 34} Q{ex + 54} {ey} {ex} {ey + 34}" fill="none" stroke="#333" stroke-width="2"/><text x="{ex + 2}" y="{ey - 42}" text-anchor="middle">eye</text>')
        for name, loops in sorted(parts, key=lambda p: "housing" not in p[0] and "body" not in p[0]):
            d = "".join("M" + "L".join("%.1f %.1f" % px(*p) for p in loop) + "Z" for loop in loops)
            svg.append(f'<path d="{d}" fill="{colour(name)}" fill-rule="evenodd" stroke="#333" stroke-width="0.7"><title>{name}</title></path>')
        for text, at, to in NOTES[key]:
            (x1, y1), (x2, y2) = px(*at), px(*to)
            if abs(x1 - x2) + abs(y1 - y2) > 30:
                side = 0 if abs(x2 - x1) < len(text) * 4.6 else (1 if x1 > x2 else -1)
                xe, ye = (x2 + side * (len(text) * (5.4 if text.isupper() else 4.2) + 3), y2 - 5) if side else (x2, y2 + (-16 if y2 > y1 else 5))
                svg.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{xe:.0f}" y2="{ye:.0f}" stroke="#222" stroke-width="0.9"/><circle cx="{x1:.0f}" cy="{y1:.0f}" r="2.4" fill="#222"/>')
            svg.append(f'<text x="{x2:.0f}" y="{y2:.0f}" text-anchor="middle">{text}</text>')
        for f in range(0, f1, 10):
            a, b = px(f, z0)
            svg.append(f'<line x1="{a}" y1="{b}" x2="{a}" y2="{b + 6}" stroke="#666"/><text x="{a}" y="{b + 21}" text-anchor="middle" font-size="13" fill="#666">{f}{" mm" if f == 0 else ""}</text>')
        left, high = px(FROM[key], 0)[0], top + 38
        top += (z1 - z0) * S + gap + 10
        svg.append(f'<view id="{key}" viewBox="{left:g} {high} {w + 20 - left:g} {top - 6 - high}"/>')
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w + 20} {top}" font-family="sans-serif" font-size="16">', f'<rect width="{w + 20}" height="{top}" fill="#fff"/>'] + svg
    svg.append("</svg>")
    OUT.write_text("\n".join(svg) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()

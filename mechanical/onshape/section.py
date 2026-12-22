#!/usr/bin/env python3
"""Draw docs/assets/img/section.svg: the real parts cut through one eye and through the thermal core.

    python3 mechanical/onshape/section.py            # needs Onshape access, manifold3d and numpy
"""
import pathlib
from concurrent.futures import ThreadPoolExecutor

import layout
import model

OUT = pathlib.Path(__file__).resolve().parents[2] / "docs/assets/img/section.svg"
S = 6                                                           # pixels per mm
COLOURS = [("Board", "#3f9a5f"), ("Low-light lens", "#8b8f98"), ("lens", "#a9cbe0"), ("Image sensor cover", "#a9cbe0"), ("Display panel tail", "#e0a030"), ("flex", "#e0a030"),
           ("Display panel", "#4a78c0"), ("Image sensor", "#4a78c0"), ("Boson", "#e08a52"), ("Eyecup", "#4b4d52"),
           ("O-ring", "#4b4d52"), ("gasket", "#4b4d52"), ("cap", "#4b4d52"), ("shoe", "#5b5e66"), ("Screw", "#7d828a"), ("screw", "#7d828a"),
           ("rod", "#7d828a"), ("Dowel", "#7d828a"), ("body", "#c3c9d2"), ("housing", "#c3c9d2"), ("lid", "#d6dae0"), ("cover", "#d6dae0"),
           ("ring", "#d6dae0"), ("cell", "#e6e8ec"), ("carrier", "#d6dae0"), ("Thermal pad", "#d58bd0"), ("connector", "#e6dcae")]
# text, the point it names, where the text goes: (ahead of the eye, up)
NOTES = {
    "eye": [("eyecup", (16, 18.5), (12, 28)), ("focus thread M34 x 1", (42, 16.7), (24, 36)), ("placeholder optics", (32, -8), (28, -25)), ("display", (53.7, -5), (46, -25)),
            ("board D", (57.7, -12), (57, -25)), ("board B", (62.7, -12), (67.5, -25)), ("IMX585", (64, -7), (78, -25)), ("C-mount", (80, -13.2), (89, -25)),
            ("Kowa LM12JCM", (105, -12), (106, -25)), ("pod flex", (58.8, 18), (46, 41)), ("board A", (64, 26.8), (64, 41)), ("eye-spacing rods", (78.5, 19), (88, 41))],
    "core": [("dovetail shoe", (56, 39), (38, 44)), ("pad to the lid", (62, 30.3), (32, 35)), ("board A", (50, 26.8), (34, 26)), ("board C", (71.8, 8), (52, 12)), ("heat block", (71, -5), (52, -8)),
             ("button", (96, 35.5), (95, 45)), ("illuminator", (106, 28), (112, 41)), ("Boson+ 640", (90, -8), (84, -20)), ("O-ring", (104.4, -10.5), (106, -20))],
}


def colour(name):
    if "front element" in name:
        return "#a9cbe0"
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
    call = layout.session()
    els = model.elements(call)
    keys = ("pod", "bridge", "thermal")
    with ThreadPoolExecutor(3) as pool:
        got = dict(zip(keys, pool.map(lambda k: model.solids(call, els, k), keys)))
    half = 32
    pod = [(n, s.translate((half, 0, 0))) for n, s in got["pod"]]
    views = [("eye", "Through the left eye, x = 32 mm", cut(got["bridge"] + pod, half + 0.01)),
             ("core", "Through the thermal core, x = 0", cut(got["bridge"] + got["thermal"], 0.01))]
    w, h = 122 * S, 82 * S
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w + 40} {2 * h + 90}" font-family="sans-serif" font-size="15">',
           f'<rect width="{w + 40}" height="{2 * h + 90}" fill="#fff"/>']
    for row, (key, title, parts) in enumerate(views):
        px = lambda f, z: (20 + (f - 2) * S, 34 + row * (h + 30) + (50 - z) * S)
        svg.append(f'<text x="20" y="{row * (h + 30) + 24}" font-size="19" font-weight="600">{title}</text>')
        x0, y0 = px(2, 0)
        svg.append(f'<line x1="{x0}" y1="{y0}" x2="{x0 + 120 * S}" y2="{y0}" stroke="#999" stroke-dasharray="14 4 3 4"/>')
        for name, loops in parts:
            d = "".join("M" + "L".join("%.1f %.1f" % px(*p) for p in loop) + "Z" for loop in loops)
            svg.append(f'<path d="{d}" fill="{colour(name)}" fill-rule="evenodd" stroke="#333" stroke-width="0.6"><title>{name}</title></path>')
        for text, at, to in NOTES[key]:
            (x1, y1), (x2, y2) = px(*at), px(*to)
            svg.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2 + (-13 if y2 > y1 else 5):.0f}" stroke="#222" stroke-width="0.9"/>'
                       f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="2" fill="#222"/><text x="{x2:.0f}" y="{y2:.0f}" text-anchor="middle">{text}</text>')
        for f in range(10, 121, 10):
            x, y = px(f, -29)
            svg.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 6}" stroke="#666"/><text x="{x}" y="{y + 20}" text-anchor="middle" font-size="12" fill="#666">{f}</text>')
    svg.append("</svg>")
    OUT.write_text("\n".join(svg) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()

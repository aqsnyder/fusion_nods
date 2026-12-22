#!/usr/bin/env python3
"""Draw the dimensioned side section and front view of the layout: docs/assets/img/layout.svg."""
import pathlib

import layout

OUT = pathlib.Path(__file__).resolve().parents[2] / "docs/assets/img/layout.svg"
FILL = {"OPTICS": "#c9d3e3", "BOARD": "#2f8f55", "PARTS": "#bfe0c4", "STRUCTURE": "#eceff2", "THERMAL": "#f0a070",
        "DISPLAY": "#4a90d9", "BATTERY": "#e8b83a", "METAL": "#b4b9c0"}
S = 7.2          # pixels per millimetre
X0, Z0 = 40, 440  # eye pupil in the side view
FX = 1350


def main():
    v, parts = layout.evaluate()
    head = [p for p in parts if p["studio"] == "head"]
    o = []
    X, Z = lambda f: X0 + f * S, lambda z: Z0 - z * S
    text = lambda x, y, t, anchor="middle", size=17, extra="": o.append(
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" {extra}>{t}</text>')
    line = lambda a, b, c, d, extra="": o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="#333" stroke-width="1.2" {extra}/>')

    def dim(x1, x2, y, label, below=False):
        line(x1, y, x2, y, 'marker-start="url(#a)" marker-end="url(#a)"')
        text((x1 + x2) / 2, y + (20 if below else -7), label, size=16)

    # side section through the wearer's left eye, thermal core behind it as a dashed outline
    text(X0, 40, "Side section through one eye", "start", 22, 'font-weight="600"')
    skip = ("Eye pupil", "Cables", "Board C rear", "Boson heat", "Board C,", "Thermal housing")
    order = {"STRUCTURE": 0, "METAL": 1}
    for p in sorted(head, key=lambda p: order.get(p["look"], 2)):
        if p["name"].endswith("(-X)") or p["name"].startswith(skip):
            continue
        h = p["w"] if p["shape"] == "CYLINDER" else p["h"]
        ghost = p["look"] == "THERMAL"
        style = 'fill="none" stroke="#d2601a" stroke-width="2" stroke-dasharray="7 5"' if ghost else f'fill="{FILL[p["look"]]}" stroke="#444" stroke-width="1"'
        o.append(f'<rect x="{X(p["fwd"]):.1f}" y="{Z(p["cz"] + h / 2):.1f}" width="{p["len"] * S:.1f}" height="{h * S:.1f}" {style}/>')
    line(X0 - 15, Z0, X(v["lens_front"]) + 30, Z0, 'stroke-dasharray="14 4 3 4"')
    o.append(f'<path d="M{X0 - 14} {Z0 - 24} Q{X0 + 14} {Z0} {X0 - 14} {Z0 + 24}" fill="none" stroke="#333" stroke-width="2"/>')
    text(X0 - 6, Z0 + 48, "eye", "middle", 16)

    for f, z, t in ((34.5, 4, "eyepiece"), (100, 13, "low-light lens"), (101, -4.2, "Boson+, on the"), (101, -7.2, "centreline (dashed)"), (16, 4, "eyecup")):
        text(X(f), Z(z) + 5, t, extra='fill="#a04410"' if "entre" in t or "Boson" in t else "")
    text(X(60), Z(v["bridge_z"] + v["bridge_h"] + 5), "mount shoe")
    text(X(110), Z(v["bridge_z"] + v["bridge_h"] + 1.5), "IR illuminator")
    text(X(97), Z(v["main_z"] + 1) + 5, "board A", size=16)
    text(X(56), Z(v["bridge_z"] - 3.5) + 5, "flex", size=15)
    # leaders to the thin parts
    for f, zt, tf, t in ((v["disp_plane"], -7, 46, "display panel"), (v["d_front"] - 0.4, -13.2, 55, "board D"), (v["b_rear"] + 0.6, -13.2, 64, "board B"),
                         (v["sensor_plane"] - 0.5, -8, 74, "image sensor")):
        level = -24 if t in ("display panel", "image sensor") else -28
        line(X(f), Z(zt), X(tf), Z(level + 2.2))
        text(X(tf), Z(level) + 4, t, size=16)
    # stations ahead of the eye
    y = Z(-36)
    marks = [0, v["eye_relief"], v["disp_plane"], v["sensor_plane"], v["flange"], v["lens_front"]]
    names = ["eye relief", "eyepiece to display", None, None, "lens"]
    for m in marks:
        line(X(m), Z(-31), X(m), y + 40, 'stroke-opacity="0.45"')
        text(X(m), y + 60, f"{m:.1f}".removesuffix(".0"), size=16)
    for a, b, n in zip(marks, marks[1:], names):
        dim(X(a), X(b), y, f"{b - a:.1f}".removesuffix(".0"))
        if n:
            text((X(a) + X(b)) / 2, y + 20, n, size=15)
    text(X(v["lens_front"] / 2), y + 84, "millimetres ahead of the eye", size=15)

    # front view
    FXx = lambda x: FX + x * S
    text(FX - 49 * S, 40, f"Front view at {v['ipd']:.0f} mm between the eyes", "start", 22, 'font-weight="600"')
    for p in sorted(head, key=lambda p: (-(p["fwd"] < 0), p["fwd"] + p["len"])):
        if p["name"].startswith(("Eye pupil", "Cables", "Eyecup", "Focus", "Board F", "Flex", "Boson+ 640 core")):
            continue
        fill = FILL[p["look"]]
        op = 0.55 if p["name"].startswith("Bridge housing") else 1
        if p["shape"] == "CYLINDER":
            o.append(f'<circle cx="{FXx(p["cx"]):.1f}" cy="{Z(p["cz"]):.1f}" r="{p["w"] / 2 * S:.1f}" fill="{fill}" stroke="#444"/>')
        else:
            o.append(f'<rect x="{FXx(p["cx"] - p["w"] / 2):.1f}" y="{Z(p["cz"] + p["h"] / 2):.1f}" width="{p["w"] * S:.1f}" height="{p["h"] * S:.1f}" fill="{fill}" fill-opacity="{op}" stroke="#444"/>')
    for sx in (-1, 1):
        text(FXx(sx * v["ipd"] / 2), Z0 + 5, f"{v['lens_od']:.0f} mm lens")
    text(FX, Z0 - 2, "Boson+", size=16)
    text(FX, Z0 + 18, f"{v['keel']:.0f} mm wide", size=15)
    text(FXx(-28), Z(v["bridge_z"] + v["bridge_h"] - 4) + 5, "bridge", size=16)
    text(FX, Z(v["bridge_z"] + v["bridge_h"] + 5), "mount shoe")
    y = Z(-22)
    for x in (-v["ipd"] / 2, v["ipd"] / 2):
        line(FXx(x), Z(-18), FXx(x), y + 8)
    dim(FXx(-v["ipd"] / 2), FXx(v["ipd"] / 2), y, f"{v['ipd']:.0f}, adjustable 58 to 72", below=True)
    w = v["ipd"] + v["lens_od"]
    y = Z(-30)
    for x in (-w / 2, w / 2):
        line(FXx(x), Z(-2), FXx(x), y + 8, 'stroke-opacity="0.45"')
    dim(FXx(-w / 2), FXx(w / 2), y, f"{w:.0f}", below=True)

    W, H = 1740, 820
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif" fill="#222">\n'
                   '<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 1.5 L10 5 L0 8.5 z" fill="#333"/></marker></defs>\n'
                   f'<rect width="{W}" height="{H}" fill="#fff"/>\n' + "\n".join(o) + "\n</svg>\n")


if __name__ == "__main__":
    main()

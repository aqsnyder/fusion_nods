#!/usr/bin/env python3
"""Write each board's envelope for KiCad: mechanical/ecad/<board>_outline.dxf and _interface.json.

Outlines come from layout.py. Holes, dowels, connector places and height limits are those of the parts in goggle.fs.

    python3 mechanical/onshape/boards.py "v0.2 parts" <Onshape version id>
"""
import json
import pathlib
import sys

import layout

OUT = pathlib.Path(__file__).resolve().parents[1] / "ecad"
UPRIGHT = "board centre; +x = wearer's left, +y = up, seen from the front of the goggle"
FLAT = "board centre; +x = wearer's left, +y = forward, seen from above"
FOUR = lambda x, y, d: [((sx * x, sy * y), d) for sx in (-1, 1) for sy in (-1, 1)]
TWO = lambda x, y, d: [((sx * x, y), d) for sx in (-1, 1)]


def boards(v):
    a_top = v["main_z"] + 1.6
    lid = v["bridge_z"] + v["bridge_h"] - 1.8                   # underside of the bridge lid
    mid = v["main_rear"] + v["main_len"] / 2                    # board A's centre, ahead of the eyes
    return {
        "main-board": dict(
            board="A", part="Board A, main", axes=FLAT, plane="xy", holes=FOUR(29, 18, 2.2), ears=(80, -10, -2),
            top=[["under the lid's heat block, 20 x 20 mm at the centre: the FPGA, 2.5 mm, and a 0.5 mm pad", 2.5],
                 ["within 3.5 mm of the four shoe-screw bosses, (+-12.7, %.1f) and (+-12.7, %.1f)" % (v["shoe_centre"] - 12.7 - mid, v["shoe_centre"] + 12.7 - mid), lid - 2.4 - a_top - 0.3],
                 ["elsewhere", lid - a_top - 0.5]],
            bottom=[["over the thermal core's screw heads, 5 mm circles at (+-7, %.1f) and (+-7, %.1f)" % (v["boson_rear"] - 12 - mid, v["boson_rear"] + 2.7 - mid), 1.0],
                    ["elsewhere", 2.2]],
            connectors=[
                ["Eye pod flex, left", "bottom", [v["ipd"] / 2, v["d_front"] + 5 - mid], "about 60 ways; the pod moves 29 to 36 mm from the centreline (Q-31)"],
                ["Eye pod flex, right", "bottom", [-v["ipd"] / 2, v["d_front"] + 5 - mid], "as left"],
                ["Thermal board flex", "bottom", [0, v["boson_rear"] + 1.5 - mid], "16-bit video, clock, sync, UART, supply"],
                ["Battery cable", "top", [22.5, 4.5 - v["main_len"] / 2], "rear edge; the cable enters at x = 36"],
                ["Board F", "top", [0, v["main_len"] / 2 - 2.2], "front edge"]],
            notes=["Two ears, 8 x 8 mm each side, make the board 80 mm wide from y = -10 to -2 so that the pod flex connectors fit above the pods.",
                   "FPGA centred on the board; its heat goes up through a pad into the lid, under the mount shoe.",
                   "M2 screws into posts in the bridge body: keep 2.5 mm around each hole clear on both sides."]),
        "sensor-board": dict(
            board="B", part="Board B, low-light sensor (+X)", axes=UPRIGHT, plane="xz", holes=FOUR(11.5, 11.5, 1.7), dowels=TWO(11.9, 0, 1.5),
            top=[["image plane height above the board, estimate", 1.5], ["4.2 mm squares at the corners and 2.8 x 4 mm at each dowel: pod posts sit here", 0.0]],
            bottom=[["3 mm circles at the screws, for the 4.0 mm spacers", 0.0], ["elsewhere", 1.8]],
            connectors=[["To board D", "bottom", [0, -3.05], "Hirose DF40C-60DP-0.4V(51); 4.0 mm stack; position to match FRAMOS FSM-IMX585"]],
            notes=["Sensor optical centre on the board centre, within 0.1 mm. Top side faces the lens.",
                   "Mount rotated 180 degrees (or use the reversed readout) so the image is read top first, as the panel is written.",
                   "Dowel holes locate the board (MEC-6): 1.50 to 1.55 mm finished, not plated. Dowels are ISO 2338 1.5 x 14."]),
        "display-board": dict(
            board="D", part="Board D, display (+X)", axes=UPRIGHT, plane="xz", holes=FOUR(11.5, 11.5, 1.7), dowels=TWO(11.9, 0, 1.9),
            top=[["y below +6.5 mm, under the sensor board", 1.8], ["y above +7.4 mm, flex connector", 1.4], ["3 mm circles at the screws, for the spacers", 0.0]],
            bottom=[["whole board, towards the eye", 1.4], ["3 mm circles at the screws, for the 1.5 mm spacers", 0.0]],
            connectors=[["To board B", "top", [0, -3.05], "Hirose DF40HC(4.0)-60DS-0.4V(51); 4.0 mm stack"],
                        ["Panel ECX335SN", "bottom", [0, -8.2], "81 ways, 0.2 mm pitch; the panel's tail leaves its top edge, folds down behind it and reaches about 18 mm"],
                        ["Flex to board A", "top", [0, 9.1], "about 60 ways, 14 mm wide, leaves upwards through the pod's roof (Q-31)"]],
            notes=["Panel active area centred on the board centre; the panel body is centred 0.65 mm higher.",
                   "The dowels pass through with clearance. The display carrier and board B are located by them, this board is not."]),
        "thermal-board": dict(
            board="C, final form", part="Board C, thermal interface", axes=UPRIGHT, plane="xz", holes=[],
            top=[["towards the Boson+", 1.8]], bottom=[["2 x 6 mm at (+-9.3, 5.5): ribs of the rear cover press here", 0.0], ["elsewhere", 2.0]],
            connectors=[["Boson+", "top", [0, -5.8], "Hirose DF40HC(4.0)-80DS-0.4V(51); offset from the core's axis per the FLIR drawing (Q-28)"],
                        ["Flex to board A", "bottom", [0, 5.8], "leaves upwards into the bridge"]],
            notes=["Replaces the 51.5 x 46 mm prototype adapter in hw/thermal-adapter, which is for the bench only.",
                   "Origin is 10.5 mm above the thermal axis. The board stops at the axis, because the lower half of the core's rear face is its heat path.",
                   "No screws: held by the core's connector and two ribs on the rear cover."]),
        "battery-board": dict(
            board="E", part="Board E, battery", axes=UPRIGHT, plane="xz", holes=TWO(25, 0, 2.2),
            top=[["whole board, away from the helmet", 5.0]], bottom=[["whole board", 4.0]],
            connectors=[["USB-C", "top", [0, -5.5], "overhangs the lower edge by 1.6 mm, through the tray wall"],
                        ["Output cable", "top", [20, -5], "through the lower wall of the pack at x = 20"]],
            notes=["M2 screws into two posts in the tray."]),
        "ui-board": dict(
            board="F", part="Board F, buttons", axes=FLAT, plane="xy", holes=TWO(23.4, 0, 2.2),
            top=[["switches, under the button caps", 1.5]], bottom=[["whole board", 4.0]],
            connectors=[["Switches", "top", [0, 0.3], "three, 16 mm apart"], ["Board A", "bottom", None, "flex"], ["Illuminator", "bottom", None, "two wires"]],
            notes=["Hangs from two bosses under the bridge lid."]),
    }


def dxf(w, h, holes, ears=None):
    e = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    if ears:                                                    # total width, lower and upper edge
        e2, lo, hi = ears[0] / 2, *ears[1:]
        c[2:2] = [(w / 2, lo), (e2, lo), (e2, hi), (w / 2, hi)]
        c += [(-w / 2, hi), (-e2, hi), (-e2, lo), (-w / 2, lo)]
    for (x1, y1), (x2, y2) in zip(c, c[1:] + c[:1]):
        e += ["0", "LINE", "8", "Edge.Cuts", "10", f"{x1:.4f}", "20", f"{y1:.4f}", "11", f"{x2:.4f}", "21", f"{y2:.4f}"]
    for (x, y), d in holes:
        e += ["0", "CIRCLE", "8", "Holes", "10", f"{x:.4f}", "20", f"{y:.4f}", "40", f"{d / 2:.4f}"]
    return "\n".join(e + ["0", "ENDSEC", "0", "EOF", ""])


def main(version_name="", version_id=""):
    v, parts = layout.evaluate()
    OUT.mkdir(exist_ok=True)
    for name, b in boards(v).items():
        p = next(q for q in parts if q["name"] == b["part"])
        w, h, t = (p["w"], p["len"], p["h"]) if b["plane"] == "xy" else (p["w"], p["h"], p["len"])
        holes, dowels = b["holes"], b.get("dowels", [])
        lim = lambda rows: [{"where": a, "max_mm": round(z, 2)} for a, z in rows]
        out = {
            "board": b["board"], "status": "layout envelope: place parts and check fit against it; not yet a fabrication outline",
            "onshape": {"document": layout.DOC, "version": version_name, "version_id": version_id, "tab": layout.TABS[p["studio"]]},
            "units": "mm", "axes": b["axes"], "outline": {"width": round(w, 3), "height": round(h, 3), "thickness": round(t, 3),
                        **({"ears": dict(zip(("total_width", "y_from", "y_to"), b["ears"]))} if "ears" in b else {})},
            "mounting_holes": [{"x": round(x, 3), "y": round(y, 3), "drill": d} for (x, y), d in holes],
            "dowel_holes": [{"x": round(x, 3), "y": round(y, 3), "drill": d} for (x, y), d in dowels],
            "height_limits": {"top": lim(b["top"]), "bottom": lim(b["bottom"])},
            "connectors": [{"to": n, "side": s, "at": [round(c, 1) for c in at] if at else "free", "note": note} for n, s, at, note in b["connectors"]],
            "notes": b["notes"],
        }
        (OUT / f"{name}_interface.json").write_text(json.dumps(out, indent=2) + "\n")
        (OUT / f"{name}_outline.dxf").write_text(dxf(w, h, holes + dowels, b.get("ears")))
        print(f"{name:14} {w:.1f} x {h:.1f} x {t:.1f} mm, {len(holes)} holes, top {out['height_limits']['top'][0]['max_mm']} mm")


if __name__ == "__main__":
    main(*sys.argv[1:])

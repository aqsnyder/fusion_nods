#!/usr/bin/env python3
"""Write each board's envelope from the layout for KiCad: mechanical/ecad/<board>_outline.dxf and _interface.json.

    python3 mechanical/onshape/boards.py "layout v0.1" <Onshape version id>
"""
import json
import pathlib
import sys

import layout

OUT = pathlib.Path(__file__).resolve().parents[1] / "ecad"
UPRIGHT = "board centre; +x = wearer's left, +y = up, seen from the front of the goggle"
FLAT = "board centre; +x = wearer's left, +y = forward, seen from above"
CORNERS = lambda w, h, inset: [[sx * (w / 2 - inset), sy * (h / 2 - inset)] for sx in (-1, 1) for sy in (-1, 1)]


def boards(v):
    a_top = v["main_z"] + 1.6
    return {
        "main-board": dict(
            board="A", part="Board A, main", axes=FLAT, plane="xy", holes=(2.2, 3.0),
            top=[["under the heat spreader, 40 x 38 mm", v["main_z"] + 5.6 - 0.75 - a_top], ["elsewhere", v["bridge_z"] + v["bridge_h"] - v["wall"] - a_top - 1.5]],
            bottom=[["whole board", 2.3]],
            connectors=[
                ["Eye pod flex, left", "bottom", [v["ipd"] / 2 - 7, v["d_front"] + 0.8 - (v["bridge_rear"] + 2.5 + v["main_len"] / 2)], "about 60 ways; leave slack for the 7 mm the pod moves (29 to 36 mm from the centreline)"],
                ["Eye pod flex, right", "bottom", [7 - v["ipd"] / 2, v["d_front"] + 0.8 - (v["bridge_rear"] + 2.5 + v["main_len"] / 2)], "as left"],
                ["Thermal board flex", "bottom", [0, v["boson_rear"] - 4.5 - (v["bridge_rear"] + 2.5 + v["main_len"] / 2)], "16-bit video, clock, sync, UART, supply"],
                ["Battery cable", "top", [-26, -v["main_len"] / 2 + 4], "rear edge"],
                ["Board F", "top", [0, v["main_len"] / 2 - 3], "front edge"]],
            notes=["FPGA centred on x = 0; its heat goes up through a pad and spreader to the bridge lid under the mount shoe."]),
        "sensor-board": dict(
            board="B", part="Board B, low-light sensor (+X)", axes=UPRIGHT, plane="xz", holes=(1.8, 2.0),
            top=[["image plane height above the board, estimate", 1.5]], bottom=[["whole board", 1.8]],
            connectors=[["To board D", "bottom", None, "Hirose DF40C-60DP-0.4V(51); 4.0 mm stack; position to match FRAMOS FSM-IMX585"]],
            notes=["Sensor optical centre on the board centre, within 0.1 mm. Top side faces the lens.",
                   "Mount rotated 180 degrees (or use the reversed readout) so the image is read top first, as the panel is written.",
                   "Two dowel holes beside the sensor (MEC-6), positions with the pod design."]),
        "display-board": dict(
            board="D", part="Board D, display (+X)", axes=UPRIGHT, plane="xz", holes=(1.8, 2.0),
            top=[["y below +6.5 mm, under the sensor board", 1.8], ["y above +7.5 mm, flex connector", 1.4]],
            bottom=[["whole board, towards the eye", 1.4]],
            connectors=[["To board B", "top", None, "Hirose DF40HC(4.0)-60DS-0.4V(51); 4.0 mm stack"],
                        ["Panel ECX335SN", "bottom", None, "81 ways, 0.2 mm pitch; the panel's tail leaves its top edge, folds down behind it and reaches about 18 mm"],
                        ["Flex to board A", "top", [0, 10.5], "about 60 ways, 14 mm wide, leaves upwards"]],
            notes=["Panel active area centred on the board centre; the panel body is centred 0.65 mm higher."]),
        "thermal-board": dict(
            board="C, final form", part="Board C, thermal interface", axes=UPRIGHT, plane="xz", holes=None,
            top=[["towards the Boson+", 1.8]], bottom=[["whole board", 2.0]],
            connectors=[["Boson+", "top", [0, 0 - 6.5], "Hirose DF40HC(4.0)-80DS-0.4V(51); offset from the core's axis per the FLIR drawing"],
                        ["Flex to board A", "bottom", [0, 13], "leaves upwards into the bridge"]],
            notes=["Replaces the 51.5 x 46 mm prototype adapter in hw/thermal-adapter, which is for the bench only.",
                   "Origin is 6.5 mm above the thermal axis. The lower half of the core's rear face stays clear for its heat plate."]),
        "battery-board": dict(
            board="E", part="Board E, battery", axes=UPRIGHT, plane="xz", holes=(2.2, 3.0),
            top=[["whole board", 5.0]], bottom=[["whole board", 4.0]],
            connectors=[["USB-C and output cable", "top", None, "through the lower wall of the pack"]], notes=[]),
        "ui-board": dict(
            board="F", part="Board F, buttons", axes=FLAT, plane="xy", holes=(1.8, 2.0),
            top=[["buttons, through the lid", 1.5]], bottom=[["whole board", 4.0]],
            connectors=[["Board A", "bottom", None, "flex"], ["Illuminator", "bottom", None, "two wires"]], notes=[]),
    }


def dxf(w, h, holes):
    e = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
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
        holes = [(xy, b["holes"][0]) for xy in CORNERS(w, h, b["holes"][1])] if b["holes"] else []
        lim = lambda rows: [{"where": a, "max_mm": round(z, 2)} for a, z in rows]
        out = {
            "board": b["board"], "status": "layout envelope: place parts and check fit against it; not yet a fabrication outline",
            "onshape": {"document": layout.DOC, "version": version_name, "version_id": version_id, "tab": layout.TABS[p["studio"]]},
            "units": "mm", "axes": b["axes"], "outline": {"width": round(w, 3), "height": round(h, 3), "thickness": round(t, 3)},
            "mounting_holes": [{"x": round(x, 3), "y": round(y, 3), "drill": d} for (x, y), d in holes],
            "height_limits": {"top": lim(b["top"]), "bottom": lim(b["bottom"])},
            "connectors": [{"to": n, "side": s, "at": [round(c, 1) for c in at] if at else "free", "note": note} for n, s, at, note in b["connectors"]],
            "notes": b["notes"],
        }
        (OUT / f"{name}_interface.json").write_text(json.dumps(out, indent=2) + "\n")
        (OUT / f"{name}_outline.dxf").write_text(dxf(w, h, holes))
        print(f"{name:14} {w:.1f} x {h:.1f} x {t:.1f} mm, {len(holes)} holes, top {out['height_limits']['top'][0]['max_mm']} mm")


if __name__ == "__main__":
    main(*sys.argv[1:])

#!/usr/bin/env python3
"""Read each board out of the Onshape model for KiCad: mechanical/ecad/<board>_outline.dxf and _interface.json.

The outline, the holes and the places kept for the large parts are those of the model, so a board cannot drift away
from its housing. Only the height limits and the notes are written here.

    python3 mechanical/onshape/boards.py v0.3
"""
import json
import pathlib
import sys

import calls
import layout
import model

OUT = pathlib.Path(__file__).resolve().parents[1] / "ecad"
REAR = layout.evaluate()["rear"]                    # the sensor housing's boards move with it
FRONT = "seen from the front of the goggle; +x = the wearer's left, +y = up"
# board: letter, studio, part, number, origin in the model (x, f, z), direction of +x, of +y and of the top side
BOARDS = {
    "main-board": ("A", "head", "Board A, main", "FN-204", (0, REAR + 28.1, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "sensor-board": ("B", "camera", "Board B, low-light sensor", "FN-201", (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "display-board": ("D", "pod", "Board D, display", "FN-202", (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "battery-board": ("E", "pack", "Board E, battery", "FN-208", (-8, 0, -37.2), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "ui-board": ("F", "head", "Board F, buttons and light drivers", "FN-206", (0, REAR + 19.1, layout.evaluate()["cam_z"] + 0.35), (0, -1, 0), (0, 0, 1), (1, 0, 0)),
}
TEXT = {
    "main-board": dict(
        axes=f"seen from above; +x = the wearer's right, +y = forward; origin on the centreline, {REAR + 28.1:.1f} mm ahead of the eyes",
        top=[["18 x 18 mm round x = 0.4, y = 2.2: the FPGA (1.4 at most), under a soft pad of 1.7 mm that spreads beside it", 1.4],
             ["x = 10.9 to 22.6, y = -0.8 to 3.2, and round (35.4, 4.9), (26.9, 8.8), (37.0, -7.7) and (31.8, -7.7): converters under bosses and pads of 0.6 mm", 1.6],
             ["x = -19.6 to -8.9, y = -3.2 to 7.9: the memory, under a soft pad of 1.7 mm", 1.1], ["elsewhere", 2.6], ["4.4 mm circles at the seven holes: housing posts", 0]],
        bottom=[["everywhere, so that the light wires can cross under the parts", 2.0], ["the strip y = -5.5 to -1, where the pod cables cross to their connectors, and two lanes at x = +-32.5, 3 mm wide, from there to the rear edge", 1.2],
                ["the USB-C socket at the front edge; it stands 1 mm proud of the board", 3.4],
                ["4.4 mm circles at the four inner holes: bosses of the bottom cover", 0], ["4 mm circles at the other three: screw heads", 0]],
        notes=["The four holes at x = +-19.4 take the bottom cover's M2 x 9.5 sealing screws, which clamp the board. The other three hold it while the cover is off, and in a fall.",
               "The front corners are cut back for the flood lights' boards, the rear left for a housing post and the light wires, the rear right for the wires from the battery socket.",
               "The three flexes come in from the rear edge and turn into connectors on the bottom side, mouth to the rear.",
               "The two pod cables also leave to the rear, through the housing's rear wall at x = +-32.5."]),
    "sensor-board": dict(
        axes=FRONT + "; origin on the optical axis",
        top=[["the image sensor only; the camera cell sits on the rest", 0]],
        bottom=[["4 mm circles at the holes: screw heads", 0], ["elsewhere, up to the rear cover less the flex", 1.4]],
        notes=["Image centre on the board's origin within 0.1 mm. The camera cell is focused and squared to this board on the bench, then the two stay together.",
               "One design for both cameras."]),
    "display-board": dict(
        axes=FRONT + "; origin on the lens axis",
        top=[["the outer 1 mm at both sides and at the feet of the legs, under the rim of the pod cover", 1.5], ["4 mm circles at x = +-6.8, y = -18.6: posts of the pod cover", 2.3],
             ["a lane 2.2 mm wide from the pod cable's connector at x = 11.4, y = -3.2 down and round to the middle between the legs: the pod cable", 1.4],
             ["3.2 mm circles at the holes: screw heads", 0], ["x = -9 to 8.2, y = -11 to -6, and x = -9 to 9, y = 1 to 4: strips of silicone on two ribs of the pod cover hold the board there in a fall", 2.1],
             ["elsewhere", 3.7]],
        bottom=[["none: the screen's folded tail runs 0.4 mm behind the board, posts of the display carrier press at the holes", 0]],
        notes=["The screen's tail comes over the upper notch and folds down into its connector.",
               "The pod cable comes in through the pod cover, below the board. It climbs in front of the board on the wearer's left and turns down into its connector, whose mouth points up: one design serves both eyes. It leaves between the two legs."]),
    "battery-board": dict(
        axes=FRONT + " with the pack held the same way; origin at the board's centre",
        top=[["everywhere, away from the helmet", 5.0]],
        bottom=[["x = -12.5 to -8.7, y = -0.5 to 3.4: a soft pad on a raised place of the tray, for the charger's heat", 0], ["elsewhere", 3.8]],
        notes=["Two M2 screws and an M1.6 into three posts in the tray.", "The cells' wires and both thermistors are soldered to the front, so that they can come last."]),
    "ui-board": dict(
        axes="seen from the wearer's left; +x = to the rear, +y = up; origin at the board's centre",
        top=[["switches", 1.5], ["elsewhere, away from the button caps", 2.0], ["4.4 mm circles at the holes: screw heads", 0]],
        bottom=[["everywhere, towards the housing", 2.1], ["3.5 mm circles at the holes: housing posts", 0]],
        notes=["The flat cable to board A and the light wires leave the lower edge and drop through a slot in the housing, 1.5 mm wide, from x = +5.3 to x = -12.8 mm. The wires use its rear end, down to x = +0.7.",
               "The flat cable is centred at x = -4.9 mm, the same distance ahead as its connector on board A.",
               "A 2.4 mm soft thermal pad fills the gap to the housing from x = -9.0 to +9.0 and y = -2.15 to +11.25 mm: keep the parts that get warm there, and the parts under it low."]),
}


def frame(b):
    """Model metres to board millimetres: (x, y, height along the top side)."""
    o, ex, ey, ez = BOARDS[b][4:]
    def to(p):
        q = (p["x"] * 1000 - o[0], -p["y"] * 1000 - o[1], p["z"] * 1000 - o[2])
        return tuple(sum(a * c for a, c in zip(q, e)) for e in (ex, ey, ez))
    return to


def outline(body, to):
    """Edges of the board's top face: lines, arcs and circles in board coordinates, and the height of that face."""
    edges = {e["id"]: e for e in body["edges"]}
    best = None
    for f in body["faces"]:
        if f["surface"]["type"] != "PLANE":
            continue
        ring = [edges[c["edgeId"]] for loop in f["loops"] for c in loop["coedges"]]
        pts = [to(e["geometry"][k]) for e in ring for k in ("startPoint", "midPoint", "endPoint")]
        z = [p[2] for p in pts]
        if max(z) - min(z) < 1e-3:
            size = (max(p[0] for p in pts) - min(p[0] for p in pts)) * (max(p[1] for p in pts) - min(p[1] for p in pts))
            if best is None or (round(size, 2), z[0]) > best[0]:
                best = ((round(size, 2), z[0]), ring)
    shapes = []
    for e in best[1]:
        g = e["geometry"]
        a, m, b = (to(g[k])[:2] for k in ("startPoint", "midPoint", "endPoint"))
        if e["curve"]["type"] == "LINE":
            shapes.append(("line", a, b))
        else:
            c, r = to(e["curve"]["origin"])[:2], e["curve"]["radius"] * 1000
            shapes.append(("circle", c, r) if abs(a[0] - b[0]) + abs(a[1] - b[1]) < 1e-6 else ("arc", a, m, b, c, r))
    return shapes, best[0][1]


def dxf(shapes):
    import math
    e = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for s in shapes:
        if s[0] == "line":
            (x1, y1), (x2, y2) = s[1:]
            e += ["0", "LINE", "8", "Edge.Cuts", "10", f"{x1:.4f}", "20", f"{y1:.4f}", "11", f"{x2:.4f}", "21", f"{y2:.4f}"]
        elif s[0] == "circle":
            e += ["0", "CIRCLE", "8", "Holes", "10", f"{s[1][0]:.4f}", "20", f"{s[1][1]:.4f}", "40", f"{s[2]:.4f}"]
        else:
            _, a, m, b, c, r = s
            t = [math.degrees(math.atan2(p[1] - c[1], p[0] - c[0])) % 360 for p in (a, m, b)]
            if (t[1] - t[0]) % 360 > (t[2] - t[0]) % 360:       # DXF arcs run anticlockwise
                t = t[::-1]
            e += ["0", "ARC", "8", "Edge.Cuts", "10", f"{c[0]:.4f}", "20", f"{c[1]:.4f}", "40", f"{r:.4f}", "50", f"{t[0]:.4f}", "51", f"{t[2]:.4f}"]
    return "\n".join(e + ["0", "ENDSEC", "0", "EOF", ""])


def main(version):
    call = calls.session()
    els = model.elements(call)
    vid = next((x["id"] for x in call("GET", f"/documents/d/{layout.DOC}/versions") if x["name"].startswith(version)), "")
    studios = {k: els[model.STUDIOS[k][0]] for k in {b[1] for b in BOARDS.values()}}
    parts = {k: {p["partId"]: p for p in call("GET", f"/parts{model.BASE}/e/{e}")} for k, e in studios.items()}
    bodies = {k: {b["id"]: b for b in call("GET", f"/partstudios{model.BASE}/e/{e}/bodydetails")["bodies"]} for k, e in studios.items()}
    OUT.mkdir(exist_ok=True)
    for name, (letter, studio, part, number, *_) in BOARDS.items():
        to, text = frame(name), TEXT[name]
        pid = next(i for i, p in parts[studio].items() if p["name"] == part)
        shapes, face = outline(bodies[studio][pid], to)
        heights = [to(v["point"])[2] for v in bodies[studio][pid]["vertices"]]
        thick = max(heights) - min(heights)
        pts = [p for s in shapes if s[0] != "circle" for p in s[1:3 if s[0] == "line" else 4]]
        x, y = [p[0] for p in pts], [p[1] for p in pts]
        placed = []
        for i, p in parts[studio].items():
            if i == pid or p.get("partNumber") != number and not (letter == "B" and p["name"].startswith("Image sensor IMX")):
                continue
            c = [to(v["point"]) for v in bodies[studio][i]["vertices"]]
            lo, hi = [min(q[k] for q in c) for k in range(3)], [max(q[k] for q in c) for k in range(3)]
            top = (lo[2] + hi[2]) / 2 > face - thick / 2
            placed.append({"part": p["name"], "side": "top" if top else "bottom", "at": [round((lo[k] + hi[k]) / 2, 2) + 0.0 for k in (0, 1)],
                           "size": [round(hi[k] - lo[k], 2) for k in (0, 1)], "height": round(hi[2] - face if top else face - thick - lo[2], 2)})
        limit = lambda rows: [{"where": a, "max_mm": z} for a, z in rows]
        out = {
            "board": letter, "onshape": {"document": layout.DOC, "version": version, "version_id": vid, "tab": model.STUDIOS[studio][0]},
            "units": "mm", "axes": text["axes"],
            "outline": {"x": [round(min(x), 3), round(max(x), 3)], "y": [round(min(y), 3), round(max(y), 3)], "thickness": round(thick, 3), "file": f"{name}_outline.dxf"},
            "holes": sorted(({"x": round(s[1][0], 3), "y": round(s[1][1], 3), "drill": round(2 * s[2], 3)} for s in shapes if s[0] == "circle"), key=lambda h: (h["x"], h["y"])),
            "height_limits": {"top": limit(text["top"]), "bottom": limit(text["bottom"])},
            "placed_in_the_model": sorted(placed, key=lambda q: (q["side"], q["part"], q["at"])), "notes": text["notes"],
        }
        (OUT / f"{name}_interface.json").write_text(json.dumps(out, indent=2) + "\n")
        (OUT / f"{name}_outline.dxf").write_text(dxf(shapes))
        print(f"{letter}  {name:14} {max(x) - min(x):5.1f} x {max(y) - min(y):4.1f} x {thick:.1f} mm, {len(out['holes'])} holes, {len(placed)} parts placed")


if __name__ == "__main__":
    main(*sys.argv[1:])

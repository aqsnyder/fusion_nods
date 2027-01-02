#!/usr/bin/env python3
"""The goggle's stack-up: one table of variables that goggle.fs builds every part from.

    python3 mechanical/onshape/layout.py                       # print the table with its values
    python3 mechanical/onshape/layout.py push                  # write it to the "Layout variables" tab
    python3 mechanical/onshape/layout.py set "ipd=58 mm"       # try another value in Onshape; plain "set" puts them back
    python3 mechanical/onshape/layout.py version "name" "why"  # save an Onshape version

Frame: origin midway between the pupils, +X the wearer's left, +Z up, forward = distance ahead of the eyes
(-Y in Onshape, so the Front view shows the front of the goggle). Millimetres and grams.
Onshape credentials are added by the session's proxy.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
DOC, WS = "6920d4ee4a4d1613863cb3b9", "4c32ca1ff58fd607b6e56618"
NOW, BEFORE = "v0.15", "v0.14"                      # the model's newest version, and the one that the calculations in ../strength, ../heat and ../radio compare it with
SAVED = "v0.15.6"                                   # the same as it is saved in Onshape, with its corrections: this name goes on the drawings
VARS_TAB = "Layout variables"
API = "https://cad.onshape.com/api/v10"

# name, expression in mm, description. [V] vendor drawing or datasheet, [T] ray trace, [E] estimate, [C] our choice
VARIABLES = [
    ("ipd", "64", "Distance between the eyes; the pods slide from 58 to 72 mm (MEC-2)"),
    ("eye_relief", "20.3", "Eye to the flat face of the pancake lens, which its films, a gel and the cover glass stand 1.31 mm in front of [T]"),
    ("disp_plane", "#eye_relief + 18.75", "Emitting plane of the screen with the picture at -1 dioptre, the middle of the focus ring's way: 18 mm of lens, films and air, and the screen's own cover glass, 0.7 mm on 0.05 of glue [T]"),
    ("d_rear", "#disp_plane + 5.95", "Eye-side face of board D: panel, 1 mm carrier, 4.1 mm for the folded screen tail [C]"),
    ("pod_front", "#d_rear + 5.7", "Outside of the pod cover: 3.7 mm ahead of board D for its screws, the cover's rim and the pod cable's wires [C]"),
    ("pin1_f", "34.5", "Rear eye-spacing pin, ahead of the eye [C]"),
    ("pin1_z", "22.8", "Rear eye-spacing pin, above the eye axis [C]"),
    ("pin2_f", "44", "Front eye-spacing pin, ahead of the eye [C]"),
    ("pin2_z", "18.2", "Front eye-spacing pin, above the eye axis [C]"),
    ("rear", "#pod_front + 2", "Outside of the rear cover. The pods slide 2 mm behind it. Moves the whole housing; only FN-125, FN-126 and the pod cables change with it [C]"),
    ("cam_x", "31", "Camera axis from the centreline [C]"),
    ("cam_z", "0", "Camera axis above the eye axis: in line with the eyes [Aaron, D-59]. Moves the whole housing up or down, as rear does"),
    ("th_z", "#cam_z - 1.5", "Thermal axis above the eye axis [C]"),
    ("base_z", "#cam_z - 14", "Underside of the housing behind the main board's bay, and the ceiling over board A [C]"),
    ("top_z", "#cam_z + 13.4", "Top of the sensor housing, seat of the pod carrier and the mount bridge [C]"),
    ("b_rear", "#rear + 5.0", "Eye-side face of board B: 1.2 mm cover, its rim with an O-ring, parts and flex [C]"),
    ("lens_front", "#b_rear + 1.2 + 0.92 + 29.95", "Front of the low-light lenses: board, the image sensor's picture above it [V, Sony], from there to the lens's front rim [V, its maker's drawing, Q-34]"),
    ("front", "#rear + 33.5", "Outside of the housing's front wall [C]"),
    ("boson_rear", "#rear + 5.2", "Rear face of the Boson+: 1.2 mm cover, its rim with an O-ring, flex, 1.5 mm DF40 stack [V]"),
    ("chin_front", "#rear + 43.4", "Front of the main board's bay: room for the O-ring of the bottom cover ahead of the board's screws [C]"),
    ("main_z", "#cam_z - 18.7", "Underside of board A: 3.1 mm above it for the FPGA and its pad [C]"),
    ("chin_z", "#cam_z - 25.6", "Outside of the bottom cover: 5.7 mm below board A for the USB socket, parts and the slack of the pod cables [C]"),
    ("shoe_centre", "98.6", "Middle of the mount shoe's dovetail ahead of the eyes. A Wilcox G24 on a FAST SF comes no closer than 92 to 97 [C, mechanical/helmet, Q-32]"),
    ("shoe_screws", "#shoe_centre + 12.2", "Middle of the shoe's four screws: on a Wilcox 51700G01 the dovetail stands behind them [E, the seller's photo, Q-32]"),
    ("shoe_z", "50", "Seat of the mount shoe on its bridge: as low as the mount reaches with the helmet's brim at its highest [C, mechanical/helmet, Q-32]"),
    ("shoe_pitch", "25.4", "Mount shoe screws, across: 1 inch per the seller. Measure the shoe [E, Q-32]"),
    ("shoe_depth", "19.5", "Mount shoe screws, front to back. Measure the shoe [E, the seller's photo, Q-32]"),
]


def evaluate(overrides=None):
    """The table as plain numbers, from the same expressions Onshape gets."""
    v = {}
    for n, e, _ in VARIABLES:
        v[n] = float(overrides[n]) if overrides and n in overrides else eval(re.sub(r"#(\w+)", r"v['\1']", e), {}, {"v": v})
        v[n] = float(v[n])
    return v


def onshape(e):
    """8.2 -> 8.2 mm, #a + 8.2 -> #a + 8.2 mm"""
    return re.sub(r"(?<![#\w.])(\d+(?:\.\d+)?)", r"\1 mm", e)


# ---------------------------------------------------------------- Onshape
def session():
    import requests
    s = requests.Session()
    s.headers.update({"Accept": "application/json;charset=UTF-8; qs=0.09", "Content-Type": "application/json", "Authorization": "Basic x"})

    def call(method, path, body=None):
        r = s.request(method, API + path, json=body, timeout=120)
        if r.status_code >= 300:
            sys.exit(f"{method} {path}: {r.status_code} {r.text[:900]}")
        return r.json() if r.text else {}
    return call


def tab(call, name):
    return next(e["id"] for e in call("GET", f"/documents/d/{DOC}/w/{WS}/elements") if e["name"] == name)


def set_variables(call, *overrides):
    """Write the variable table; overrides look like "ipd=58 mm"."""
    over = dict(o.split("=", 1) for o in overrides)
    if set(over) - {n for n, *_ in VARIABLES}:
        sys.exit(f"unknown variable in {over}")
    table = f"/variables/d/{DOC}/w/{WS}/e/{tab(call, VARS_TAB)}/variables"
    body = [{"name": n, "type": "LENGTH", "expression": over.get(n, onshape(e)), "description": d} for n, e, d in VARIABLES]
    known = {x["name"] for group in call("GET", table) for x in group["variables"]}
    if known != {x["name"] for x in body}:       # an expression may only name variables that already exist
        call("POST", table, [{**x, "expression": "1 mm"} for x in body])
    call("POST", table, body)


def show():
    v = evaluate()
    for n, e, d in VARIABLES:
        print(f"{n:12} {v[n]:7.2f}  {d}")


def version(name, why=""):
    import calls
    v = calls.session()("POST", f"/documents/d/{DOC}/versions", {"documentId": DOC, "workspaceId": WS, "name": name, "description": why})
    print("version", v["id"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "show"
    {"show": show, "push": lambda: set_variables(session()), "set": lambda *o: set_variables(session(), *o), "version": version}[cmd](*sys.argv[2:])

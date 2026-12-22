#!/usr/bin/env python3
"""The goggle's space layout: one table of variables and parts, checked offline and pushed to Onshape.

    python3 mechanical/onshape/layout.py check                 # stack, mass, balance, clearances, thermal view
    python3 mechanical/onshape/layout.py push                  # feature studio, variables, both part studios
    python3 mechanical/onshape/layout.py set "ipd=58 mm" sionyx=1   # try other values in Onshape; plain "set" puts them back
    python3 mechanical/onshape/layout.py verify                # Onshape's own mass, balance and clash check
    python3 mechanical/onshape/layout.py version "name" "why"  # save an Onshape version

Frame: origin midway between the pupils, +X the wearer's left, +Z up, forward = distance ahead of the eyes
(-Y in Onshape, so the Front view shows the front of the goggle). Millimetres and grams.
Onshape credentials are added by the session's proxy.
"""
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
DOC, WS = "6920d4ee4a4d1613863cb3b9", "4c32ca1ff58fd607b6e56618"
FS_TAB = "f5d0d62ab0f2d472e3bd1714"
TABS = {"head": "Head unit layout", "pack": "Battery pack layout", "vars": "Layout variables"}
API = "https://cad.onshape.com/api/v10"

# name, type, expression, description. [V] vendor drawing or datasheet, [E] estimate, [C] our choice
VARIABLES = [
    ("ipd", "LENGTH", "64 mm", "Distance between the eyes; 58 to 72 mm (MEC-2)"),
    ("sionyx", "NUMBER", "0", "0 = IMX585 with a 12 mm 2/3 in lens, 1 = SiOnyx XRB-1350S with a 16 mm 1 in lens"),
    ("eye_relief", "LENGTH", "22 mm", "Eye to the last eyepiece surface; 20 to 25 mm (DSP-4) [C]"),
    ("eyepiece_len", "LENGTH", "32 mm", "Last eyepiece surface to the display's emitting plane [E, needs a ray trace, Q-21]"),
    ("eyepiece_od", "LENGTH", "32 mm", "Eyepiece cell; 27.2 mm clear aperture for an 8 mm pupil at 22 mm relief [E]"),
    ("pod", "LENGTH", "32 mm", "Eye pod, outside width and height [C]"),
    ("wall", "LENGTH", "1.5 mm", "Housing wall [C]"),
    ("board_bd", "LENGTH", "27 mm", "Boards B and D, square [C]"),
    ("disp_plane", "LENGTH", "#eye_relief + #eyepiece_len", "Display emitting plane"),
    ("d_front", "LENGTH", "#disp_plane + 0.775 mm + 1 mm + 1.5 mm + 0.8 mm", "Forward face of board D: panel back, 1 mm heat plate, 1.5 mm for the panel connector, 0.8 mm board"),
    ("b_rear", "LENGTH", "#d_front + (#sionyx == 1 ? 8 mm : 4 mm)", "Eye-side face of the sensor board. 4 mm is the DF40 stack of the FRAMOS FSM-IMX585 module [V]; the SiOnyx value is a guess, its connector is under NDA [E]"),
    ("sensor_plane", "LENGTH", "#b_rear + 1.2 mm + (#sionyx == 1 ? 3 mm : 1.5 mm)", "Sensor image plane [E: height of the image plane above the board]"),
    ("flange", "LENGTH", "#sensor_plane + 17.526 mm", "C-mount flange [V]"),
    ("lens_od", "LENGTH", "#sionyx == 1 ? 43 mm : 34 mm", "Kowa LM16HC or LM12JCM, largest diameter without thumb screws [V]"),
    ("lens_len", "LENGTH", "#sionyx == 1 ? 52.9 mm : 37 mm", "Flange to front rim [V]"),
    ("lens_front", "LENGTH", "#flange + #lens_len", "Front of the low-light lenses"),
    ("lens_grams", "NUMBER", "#sionyx == 1 ? 145 : 75", "Mass of one low-light lens [V]"),
    ("thermal_z", "LENGTH", "#sionyx == 1 ? 26 mm : 0 mm", "Thermal axis above the eye axis. 0 fits between the 34 mm lenses; the 43 mm ones force it up (Q-19)"),
    ("thermal_setback", "LENGTH", "3 mm", "Front of the thermal lens behind the front of the low-light lenses [C, see check]"),
    ("thermal_front", "LENGTH", "#lens_front - #thermal_setback", "Front of the thermal lens"),
    ("boson_rear", "LENGTH", "#thermal_front - 40 mm", "Rear face of the Boson+ 640 with the 9.2 mm lens, 40 mm long [V]"),
    ("keel", "LENGTH", "23 mm", "Thermal housing width: 21 mm core and 1 mm walls [C]"),
    ("bridge_z", "LENGTH", "#pod / 2 + 6 mm", "Underside of the bridge: pod top and a 6 mm slide for the IPD adjustment"),
    ("bridge_h", "LENGTH", "#sionyx == 1 ? 15.5 mm : 13.5 mm", "Bridge outside height, lid included"),
    ("bridge_w", "LENGTH", "90 mm", "Bridge width; the pod flexes enter it at 72 mm eye spacing [C]"),
    ("bridge_rear", "LENGTH", "44 mm", "Rear face of the bridge; keeps clear of a helmet brim [C, check on the helmet]"),
    ("bridge_len", "LENGTH", "#sionyx == 1 ? 48 mm : 60 mm", "Bridge length along the line of sight"),
    ("main_w", "LENGTH", "64 mm", "Board A width [C]"),
    ("main_len", "LENGTH", "42 mm", "Board A length along the line of sight [C]"),
    ("main_rear", "LENGTH", "#bridge_rear + (#sionyx == 1 ? 2 mm : 4.5 mm)", "Rear edge of board A"),
    ("main_z", "LENGTH", "#bridge_z + #wall + 2.5 mm", "Underside of board A: housing wall and 2.5 mm of bottom parts"),
    ("rod_z", "LENGTH", "#pod / 2 + 3 mm", "Height of the eye-spacing rods [C]"),
    ("rod_rear", "LENGTH", "#sensor_plane + 0.5 mm", "Rear eye-spacing rod"),
    ("rod_front", "LENGTH", "#flange - 3.8 mm", "Front eye-spacing rod"),
    ("rod_out", "LENGTH", "49.5 mm", "Outer face of the rod lugs: 36 mm to the pod at 72 mm, half its 20 mm carriage, 3.5 mm of lug"),
    ("shoe_centre", "LENGTH", "64 mm", "Centre of the mount shoe ahead of the eyes [C]"),
    ("shoe_pitch", "LENGTH", "25.4 mm", "Mount shoe screw spacing: 1 inch one way per the seller, assumed square. Measure the shoe [E]"),
]


def P(name, shape, look, fwd, length, w, h=None, cx="0 mm", cz="0 mm", wall="0 mm", open_ends=False, pair=False,
      grams="0", studio="head", only=None, note=""):
    return dict(name=name, shape=shape, look=look, fwd=fwd, len=length, w=w, h=h or w, cx=cx, cz=cz, wall=wall,
                open=open_ends, pair=pair, grams=str(grams), studio=studio, note=note)


EYE = dict(cx="#ipd / 2", pair=True)
PARTS = [
    P("Eye pupil position (reference)", "CYLINDER", "METAL", "-0.5 mm", "0.5 mm", "8 mm", **EYE),
    P("Eyecup", "CYLINDER", "STRUCTURE", "#eye_relief - 12 mm", "12 mm", "36 mm", wall="1.5 mm", open_ends=True, grams=5, **EYE),
    P("Eyepiece, 17 mm, custom", "CYLINDER", "OPTICS", "#eye_relief", "#eyepiece_len - 7 mm", "#eyepiece_od", grams=40, **EYE),
    P("Focus ring and eyepiece seat", "CYLINDER", "STRUCTURE", "#disp_plane - 15 mm", "9 mm", "#eyepiece_od + 5 mm", wall="2 mm", open_ends=True, grams=6, **EYE),
    P("Display panel ECX335SN", "BOX", "DISPLAY", "#disp_plane - 0.7 mm", "1.475 mm", "21.443 mm", "15.623 mm", cz="0.65 mm", grams=1.3, **EYE),
    P("Panel heat plate", "BOX", "METAL", "#disp_plane + 0.775 mm", "1 mm", "24 mm", "18 mm", cz="-0.5 mm", grams=1.2, **EYE),
    P("Board D, display", "BOX", "BOARD", "#d_front - 0.8 mm", "0.8 mm", "#board_bd", grams=2, **EYE),
    P("Board D parts", "BOX", "PARTS", "#d_front", "1.8 mm", "#board_bd - 2 mm", "19 mm", cz="-3 mm", grams=2, **EYE),
    P("Board B rear parts", "BOX", "PARTS", "#b_rear - (#sionyx == 1 ? 5.5 mm : 1.8 mm)", "#sionyx == 1 ? 5.5 mm : 1.8 mm", "#sionyx == 1 ? 21.75 mm : #board_bd - 2 mm", grams=1.5, **EYE),
    P("Board B, low-light sensor", "BOX", "BOARD", "#b_rear", "1.2 mm", "#sionyx == 1 ? 23.75 mm : #board_bd", grams="#sionyx == 1 ? 3 : 3.5", **EYE),
    P("Image sensor", "BOX", "OPTICS", "#b_rear + 1.2 mm", "#sionyx == 1 ? 3 mm : 1.5 mm", "#sionyx == 1 ? 18 mm : 20 mm", "#sionyx == 1 ? 16 mm : 16.8 mm", grams=2, **EYE),
    P("Eye pod body", "BOX", "STRUCTURE", "#disp_plane - 6 mm", "#flange - #disp_plane + 6 mm - 3.5 mm", "#pod", wall="#wall", open_ends=True, grams=16, **EYE),
    P("C-mount plate", "BOX", "METAL", "#flange - 3.5 mm", "3.5 mm", "#pod", grams=7, **EYE),
    P("Low-light lens", "CYLINDER", "OPTICS", "#flange", "#lens_len", "#lens_od", grams="#lens_grams", **EYE),
    P("IPD slide", "BOX", "METAL", "#sensor_plane + 1 mm", "16.5 mm", "24 mm", "6 mm", cz="#pod / 2 + 3 mm", grams=5, **EYE),
    P("Flex, boards B and D to board A", "BOX", "PARTS", "#d_front + 0.2 mm", "1.2 mm", "14 mm", "16 mm", cz="#bridge_z - 6.5 mm", grams=1, **EYE),
    P("Boson+ 640 lens, 9.2 mm", "CYLINDER", "THERMAL", "#boson_rear + 11 mm", "29 mm", "20 mm", cz="#thermal_z", grams=28.5),
    P("Boson+ 640 core", "BOX", "THERMAL", "#boson_rear", "11 mm", "21 mm", cz="#thermal_z", grams=7.5),
    P("Boson heat plate", "BOX", "METAL", "#boson_rear - 2 mm", "2 mm", "21 mm", "10 mm", cz="#thermal_z - 5.5 mm", grams=1.1),
    P("Board C, thermal interface", "BOX", "BOARD", "#boson_rear - 5 mm", "1 mm", "20.8 mm", "#sionyx == 1 ? 21 mm : 20.1 mm", cz="#thermal_z + (#sionyx == 1 ? 0 mm : 10.45 mm)", grams="#sionyx == 1 ? 3.5 : 2.5"),
    P("Board C rear parts", "BOX", "PARTS", "#boson_rear - 7 mm", "2 mm", "19 mm", "#sionyx == 1 ? 19 mm : 18 mm", cz="#thermal_z + (#sionyx == 1 ? 0 mm : 10.5 mm)", grams=1.5),
    P("Thermal housing", "BOX", "STRUCTURE", "#boson_rear - 8 mm", "43 mm", "#keel", cz="#thermal_z", wall="1 mm", open_ends=True, grams=9),
    P("Bridge housing", "BOX", "STRUCTURE", "#bridge_rear", "#bridge_len", "#bridge_w", "#bridge_h", cz="#bridge_z + #bridge_h / 2", wall="#wall", grams=36),
    P("Board A bottom parts", "BOX", "PARTS", "#main_rear", "#main_len - 2 mm", "#main_w - 2 mm", "2.3 mm", cz="#main_z - 1.15 mm", grams=3),
    P("Board A, main", "BOX", "BOARD", "#main_rear", "#main_len", "#main_w", "1.6 mm", cz="#main_z + 0.8 mm", grams=14),
    P("Ti180 FPGA, 18 mm", "BOX", "PARTS", "#main_rear + 12 mm", "18 mm", "18 mm", "2.5 mm", cz="#main_z + 1.6 mm + 1.25 mm", grams=2.5),
    P("Heat spreader and pad", "BOX", "METAL", "#bridge_rear + 4 mm", "38 mm", "40 mm", "1.5 mm", cz="#main_z + 5.6 mm", grams=6.5),
    P("Mount shoe", "BOX", "METAL", "#bridge_rear + 4 mm", "24 mm", "25 mm", "12 mm", cz="#bridge_z + #bridge_h + 6 mm", grams=25),
    P("Cables, screws, seals (allowance)", "BOX", "PARTS", "#bridge_rear + 2.5 mm", "10 mm", "10 mm", "2 mm", cx="26 mm", cz="#bridge_z + #bridge_h - 3.2 mm", grams=40),
    P("Board F, buttons", "BOX", "BOARD", "#sionyx == 1 ? #bridge_rear + 6 mm : #bridge_rear + 47.8 mm", "7.8 mm", "#sionyx == 1 ? 14 mm : 52 mm", "0.8 mm", cx="#sionyx == 1 ? -29 mm : 0 mm", cz="#bridge_z + #bridge_h - 4.6 mm", grams=5),
    P("IR illuminator", "CYLINDER", "OPTICS", "#bridge_rear + #bridge_len", "12 mm", "12 mm", cx="#sionyx == 1 ? 26 mm : 0 mm", cz="#bridge_z + #bridge_h / 2", grams=8),

    P("21700 cell, upper", "CYLINDER_X", "BATTERY", "0 mm", "21.55 mm", "70.15 mm", cz="19 mm", grams=71, studio="pack"),
    P("21700 cell, lower", "CYLINDER_X", "BATTERY", "0 mm", "21.55 mm", "70.15 mm", cz="-3 mm", grams=71, studio="pack"),
    P("Board E, battery", "BOX", "BOARD", "6.9 mm", "1.2 mm", "56 mm", "15.2 mm", cz="-25.2 mm", grams=4, studio="pack"),
    P("Board E parts, USB-C side", "BOX", "PARTS", "8.1 mm", "5 mm", "54 mm", "13.4 mm", cz="-25.2 mm", grams=4, studio="pack"),
    P("Pack case", "BOX", "STRUCTURE", "-2.7 mm", "27 mm", "76 mm", "67 mm", cz="-1.5 mm", wall="1.8 mm", grams=42, studio="pack"),
]

# touching or interlocking on purpose
ALLOWED = [
    ("C-mount plate", "Eye pod body"), ("C-mount plate", "Low-light lens"), ("Eyepiece", "Eye pod body"),
    ("Eyecup", "Eyepiece"), ("IPD slide", "Eye pod body"), ("IPD slide", "Bridge housing"), ("Mount shoe", "Bridge housing"),
    ("IR illuminator", "Bridge housing"), ("Thermal housing", "Bridge housing"), ("Board C", "Bridge housing"),
    ("Board C", "Thermal housing"), ("Heat spreader", "Ti180"), ("Boson+ 640 core", "Thermal housing"),
    ("Focus ring", "Eyepiece"), ("Flex", "Eye pod body"), ("Flex", "Bridge housing"),
]


def evaluate(overrides=None):
    """Variables and parts as plain numbers, using the same expressions Onshape gets."""
    v = {}

    def ev(e):
        e = re.sub(r"(-?[\d.]+) mm", r"\1", str(e))
        e = re.sub(r"#(\w+)", r"v['\1']", e)
        while "?" in e:
            new = re.sub(r"\(?(v\['sionyx'\] == 1) \? ([^:()]+?) : ([^:()]+?)(\)|$)", r"((\2) if \1 else (\3))", e, count=1)
            if new == e:
                raise ValueError(e)
            e = new
        return float(eval(e, {}, {"v": v}))

    for n, _, e, _ in VARIABLES:
        v[n] = float(overrides[n]) if overrides and n in overrides else ev(e)
    out = []
    for p in PARTS:
        q = {k: ev(p[k]) for k in ("fwd", "len", "w", "h", "cx", "cz", "wall", "grams")}
        for sx, tag in ((1, " (+X)"), (-1, " (-X)")) if p["pair"] else ((1, ""),):
            out.append({**p, **q, "cx": sx * q["cx"], "name": p["name"] + tag})
    return v, out


def allowed(a, b):
    return any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in ALLOWED)


def section_gap(a, b):
    """Clearance between two outlines in the X-Z plane (negative = overlap), boxes and circles along the view axis."""
    ra = a["w"] / 2 if a["shape"] == "CYLINDER" else None
    rb = b["w"] / 2 if b["shape"] == "CYLINDER" else None
    dx, dz = abs(a["cx"] - b["cx"]), abs(a["cz"] - b["cz"])
    if ra is not None and rb is not None:
        return math.hypot(dx, dz) - ra - rb
    if ra is not None or rb is not None:
        c, q, r = (a, b, ra) if ra is not None else (b, a, rb)
        ex, ez = dx - q["w"] / 2, dz - q["h"] / 2
        return (math.hypot(max(ex, 0), max(ez, 0)) if max(ex, ez) > 0 else max(ex, ez)) - r
    ex, ez = dx - (a["w"] + b["w"]) / 2, dz - (a["h"] + b["h"]) / 2
    return math.hypot(max(ex, 0), max(ez, 0)) if max(ex, ez) > 0 else max(ex, ez)


def clashes(parts, limit=0.0):
    hits = []
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            if a["studio"] != b["studio"] or "CYLINDER_X" in (a["shape"], b["shape"]) or allowed(a["name"], b["name"]):
                continue
            along = max(a["fwd"], b["fwd"]) - min(a["fwd"] + a["len"], b["fwd"] + b["len"])
            if along >= -1e-6:
                continue
            gap = section_gap(a, b)
            hollow = next((s for s in (a, b) if s["wall"] > 0), None)
            if hollow and gap < 0:
                o = b if hollow is a else a
                in_w = hollow["w"] / 2 - hollow["wall"] - (abs(o["cx"] - hollow["cx"]) + o["w"] / 2)
                in_h = hollow["h"] / 2 - hollow["wall"] - (abs(o["cz"] - hollow["cz"]) + o["h"] / 2)
                gap = min(in_w, in_h)
                if hollow["open"] is False:
                    gap = min(gap, o["fwd"] - hollow["fwd"] - hollow["wall"],
                              hollow["fwd"] + hollow["len"] - hollow["wall"] - o["fwd"] - o["len"])
            if gap < limit - 1e-6:
                hits.append((round(gap, 2), a["name"], b["name"]))
    return sorted(hits)


def balance(parts, studio="head"):
    ps = [p for p in parts if p["studio"] == studio]
    m = sum(p["grams"] for p in ps)
    return m, sum(p["grams"] * (p["fwd"] + p["len"] / 2) for p in ps) / m, sum(p["grams"] * p["cz"] for p in ps) / m


def thermal_view(v, half_h, half_v, n=41):
    """Worst share of the thermal lens's rays blocked by the low-light lenses, over +-half_h by +-half_v degrees."""
    import numpy as np
    r_lens = 7.0                                 # clear radius of the front element, estimated from f/1.01 and the 20 mm barrel
    depth = v["lens_front"] - v["thermal_front"]
    ang, rad = np.meshgrid(np.arange(24) * np.pi / 12, r_lens * np.array([0.35, 0.7, 1.0]))
    x0, z0 = (rad * np.cos(ang)).ravel(), v["thermal_z"] + (rad * np.sin(ang)).ravel()
    tx, tz = np.meshgrid(np.tan(np.radians(np.linspace(-half_h, half_h, n))), np.tan(np.radians(np.linspace(-half_v, half_v, n))))
    d = (depth * np.arange(1, 13) / 12)[:, None, None, None]
    x, z = x0 + tx[..., None] * d, z0 + tz[..., None] * d
    near = np.minimum(np.hypot(x - v["ipd"] / 2, z), np.hypot(x + v["ipd"] / 2, z)) < v["lens_od"] / 2
    return near.any(axis=0).mean(axis=-1).max()


def check():
    for label, base in (("IMX585, 12 mm f/1.4", {"sionyx": 0}), ("SiOnyx XRB-1350S, 16 mm f/1.4", {"sionyx": 1})):
        v, parts = evaluate(base)
        m, f, z = balance(parts)
        print(f"\n== {label}")
        print(f"  display {v['disp_plane']:.1f}  sensor {v['sensor_plane']:.1f}  flange {v['flange']:.1f}  lens front {v['lens_front']:.1f} mm ahead of the eye")
        print(f"  head unit {m:.0f} g, balance {f:.0f} mm ahead of the eyes and {z:+.0f} mm above the eye axis; with 15% growth {m * 1.15:.0f} g")
        base_mm = math.hypot(v["ipd"] / 2, v["thermal_z"])
        print(f"  thermal axis {v['thermal_z']:.0f} mm above the eye axis, {base_mm:.0f} mm from each low-light axis")
        for ipd in (58, 64, 72):
            vi, pi = evaluate({**base, "ipd": ipd})
            pod_gap = ipd - max(vi["pod"], vi["lens_od"])
            th = [p for p in pi if p["name"] == "Thermal housing"][0]
            lens = [p for p in pi if p["name"].startswith("Low-light lens (+X)")][0]
            pod = [p for p in pi if p["name"].startswith("Eye pod body (+X)")][0]
            print(f"  IPD {ipd}: {pod_gap:.1f} mm between lenses, thermal housing to lens {section_gap(th, lens):.1f}, to pod {section_gap(th, pod):.1f};"
                  f" thermal rays blocked at the worst corner {thermal_view(vi, 25, 19.7):.0%}, in the 40 x 31 window {thermal_view(vi, 20, 15.5):.0%}; clashes {clashes(pi) or 'none'}")
    m, *_ = balance(evaluate()[1], "pack")
    print(f"\nBattery pack {m:.0f} g plus its cable")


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


def tabs(call):
    els = call("GET", f"/documents/d/{DOC}/w/{WS}/elements")
    return {k: next(e["id"] for e in els if e["name"] == n) for k, n in TABS.items()}


def feature(p, ns):
    q = lambda pid, e: {"btType": "BTMParameterQuantity-147", "parameterId": pid, "expression": str(e)}
    en = lambda pid, name, val: {"btType": "BTMParameterEnum-145", "parameterId": pid, "enumName": name, "value": val, "namespace": ns}
    b = lambda pid, val: {"btType": "BTMParameterBoolean-144", "parameterId": pid, "value": val}
    return {"btType": "BTMFeature-134", "featureType": "layoutPart", "name": p["name"], "namespace": ns, "parameters": [
        {"btType": "BTMParameterString-149", "parameterId": "partName", "value": p["name"]},
        en("shape", "EnvShape", p["shape"]), en("look", "EnvLook", p["look"]),
        q("cx", p["cx"]), q("fwd", p["fwd"]), q("cz", p["cz"]), q("len", p["len"]), q("w", p["w"]), q("h", p["h"]),
        q("wall", p["wall"]), b("openEnds", p["open"]), b("pair", p["pair"]), q("grams", p["grams"])]}


def settings(f):
    return f["namespace"], {x["parameterId"]: x.get("expression", x.get("value")) for x in f["parameters"]}


def set_variables(call, t, overrides=()):
    """Write the variable table; overrides look like "ipd=58 mm"."""
    over = dict(o.split("=", 1) for o in overrides)
    if set(over) - {n for n, *_ in VARIABLES}:
        sys.exit(f"unknown variable in {over}")
    table = f"/variables/d/{DOC}/w/{WS}/e/{t['vars']}/variables"
    body = [{"name": n, "type": ty, "expression": over.get(n, e), "description": d} for n, ty, e, d in VARIABLES]
    known = {x["name"] for group in call("GET", table) for x in group["variables"]}
    if known != {x["name"] for x in body}:       # an expression may only name variables that already exist
        call("POST", table, [{**x, "expression": "1 mm" if x["type"] == "LENGTH" else "1"} for x in body])
    call("POST", table, body)


def push():
    call, base = session(), f"/d/{DOC}/w/{WS}/e/"
    t = tabs(call)
    fs = "/featurestudios" + base + FS_TAB
    cur = call("GET", fs)
    src = (HERE / "envelope.fs").read_text()
    if cur.get("contents") != src:
        call("POST", fs, {"contents": src, "serializationVersion": cur["serializationVersion"], "sourceMicroversion": cur["sourceMicroversion"]})
    specs = call("GET", fs + "/featurespecs").get("featureSpecs") or sys.exit("the feature studio does not compile")
    ns = specs[0]["namespace"]
    set_variables(call, t)
    for studio in ("head", "pack"):
        ps = "/partstudios" + base + t[studio] + "/features"
        if studio == "head":
            refs = call("GET", "/variables" + base + t[studio] + "/variablestudioreferences")
            if not refs.get("references"):
                call("POST", "/variables" + base + t[studio] + "/variablestudioreferences",
                     {"references": [{"referenceElementId": t["vars"], "entireVariableStudio": True}]})
        have = {f["name"]: f for f in call("GET", ps)["features"]}
        for p in (p for p in PARTS if p["studio"] == studio):
            f = feature(p, ns)
            if p["name"] in have and settings(have[p["name"]]) == settings(f):
                continue
            if p["name"] in have:
                f["featureId"] = have[p["name"]]["featureId"]
                r = call("POST", f"{ps}/featureid/{f['featureId']}", {"btType": "BTFeatureDefinitionCall-1406", "feature": f})
            else:
                r = call("POST", ps, {"btType": "BTFeatureDefinitionCall-1406", "feature": f})
            st = r["featureState"]["featureStatus"]
            print(f"{st:8} {studio} {p['name']}")
            if st == "ERROR":
                sys.exit(json.dumps(r["featureState"])[:600])


def verify():
    call = session()
    t = tabs(call)
    script = """function(context is Context, queries) {
        const bodies = evaluateQuery(context, qBodyType(qEverything(EntityType.BODY), BodyType.SOLID));
        var out = []; var m = 0 * gram; var c = vector(0, 0, 0) * gram * meter;
        for (var b in bodies) {
            const name = getProperty(context, {"entity" : b, "propertyType" : PropertyType.NAME});
            const p = getProperty(context, {"entity" : b, "propertyType" : PropertyType.MATERIAL});
            const mass = p.density * evVolume(context, {"entities" : b});
            const cen = evApproximateCentroid(context, {"entities" : b});
            m += mass; c += mass * cen;
            out = append(out, name);
        }
        var hits = [];
        for (var i = 0; i < size(bodies); i += 1)
            for (var j = i + 1; j < size(bodies); j += 1)
                for (var k in evCollision(context, {"tools" : bodies[i], "targets" : bodies[j]}))
                    if (k['type'] == ClashType.INTERFERE || k['type'] == ClashType.TARGET_IN_TOOL || k['type'] == ClashType.TOOL_IN_TARGET)
                        hits = append(hits, out[i] ~ " | " ~ out[j]);
        return {"grams" : m / gram, "com" : c / m / millimeter, "count" : size(bodies), "hits" : hits};
    }"""
    for studio in ("head", "pack"):
        r = call("POST", f"/partstudios/d/{DOC}/w/{WS}/e/{t[studio]}/featurescript", {"script": script, "queries": {}})
        if not r.get("result"):
            sys.exit(json.dumps(r)[:900])

        def val(x):
            v = x.get("value")
            if x["btType"].endswith("BTFSValueMap"):
                return {val(e["key"]): val(e["value"]) for e in v}
            return [val(e) for e in v] if isinstance(v, list) else v
        d = val(r["result"])
        real = sorted({h for h in d["hits"] if not allowed(*h.split(" | "))})
        print(f"{studio}: {d['count']:.0f} bodies, {d['grams']:.0f} g, centre of mass x {d['com'][0]:.1f}, forward {-d['com'][1]:.1f}, up {d['com'][2]:.1f} mm; "
              f"{len(d['hits']) - len(real)} planned overlaps, unplanned clashes: {real or 'none'}")


def version(name, why=""):
    v = session()("POST", f"/documents/d/{DOC}/versions", {"documentId": DOC, "workspaceId": WS, "name": name, "description": why})
    print("version", v["id"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    {"check": check, "push": push, "set": lambda *o: set_variables(c := session(), tabs(c), o), "verify": verify, "version": version}[cmd](*sys.argv[2:])

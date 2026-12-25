#!/usr/bin/env python3
"""The goggle on the helmet in Onshape: brings in the head, the helmet and the mount of ../helmet as meshes and hangs the goggle on the mount.

    python3 mechanical/onshape/worn.py          # after model.py assemble and ../helmet/helmet.py
    python3 mechanical/onshape/worn.py flip 130 # turn the goggle up by so many degrees; 0 is worn

Two tabs of meshes, and the assembly "Goggle on the helmet". Its mate "Flip up" is the mount's hinge: drag the goggle, or give it an angle.
The loose end of the battery cable is left out, as nothing in an assembly could make it follow; docs/viewer shows it.
"""
import json
import math
import pathlib
import struct
import sys
import tempfile
import urllib.parse

import numpy as np

import calls
import fit
import layout
import model

sys.path.insert(0, str(model.HERE.parent / "helmet"))
TOP = "Goggle on the helmet"
TABS = {"Helmet, head and mount (meshes)": ("wearer", "helmet", "mount"), "Mount arm (meshes)": ("arm",)}
APPEARANCE = "57f3fb8efa3416c06701d60c"             # Onshape's number for this property, the same in every document


def colours(path):
    """{part: [red, green, blue]} of a GLB file, 0 to 255 as a screen shows them."""
    raw = path.read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
    linear = lambda n: doc["materials"][doc["meshes"][n["mesh"]]["primitives"][0]["material"]]["pbrMetallicRoughness"]["baseColorFactor"][:3]
    return {n["name"]: [round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)) for c in linear(n)] for n in doc["nodes"] if "mesh" in n}


def obj(parts):
    """Parts as one OBJ file, each under its name, in Onshape's axes. Onshape takes the numbers for metres."""
    out, first = [], 1
    for name, body in parts:
        m = body.to_mesh()
        p, t = np.asarray(m.vert_properties, float)[:, :3] * [0.001, -0.001, 0.001], np.asarray(m.tri_verts, int)[:, ::-1] + first
        out += [f"o {name}"] + ["v %.7f %.7f %.7f" % tuple(q) for q in p] + ["f %d %d %d" % tuple(q) for q in t]
        first += len(p)
    return "\n".join(out) + "\n"


def flip(call, top, degrees=0.0):
    path = f"/assemblies{model.BASE}/e/{top}"
    values = [{**m, "rotationZ": math.radians(float(degrees))} for m in call("GET", path + "/matevalues")["mateValues"] if m["mateName"] == "Flip up"]
    call("POST", path + "/matevalues", {"mateValues": values})
    got = next(m["rotationZ"] for m in call("GET", path + "/matevalues")["mateValues"] if m["mateName"] == "Flip up")
    print(f"  turned up {math.degrees(got):.0f} degrees")


def main():
    import helmet
    call = calls.session()
    els = model.elements(call)
    about, parts = helmet.read_glb(helmet.OUT)
    paint = colours(helmet.OUT)
    fs = f"/featurestudios{model.BASE}/e/{els[model.FS_TAB]}/featurespecs"
    namespace = next(s["namespace"] for s in call("GET", fs)["featureSpecs"] if s["featureType"] == "mountHinge")
    mm = lambda k, v: {"btType": "BTMParameterQuantity-147", "parameterId": k, "expression": f"{v} mm"}
    top = model.ensure(call, "assemblies", TOP, els)
    for i in model.definition(call, top)["rootAssembly"]["instances"]:
        call("DELETE", f"/assemblies{model.BASE}/e/{top}/instance/nodeid/" + urllib.parse.quote(i["id"], safe=""))
    connector, everything = {}, {}
    for tab, units in TABS.items():
        if tab in els:
            call("DELETE", f"/elements{model.BASE}/e/{els.pop(tab)}")
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "meshes.obj"
            path.write_text(obj([(n, b) for u, n, b in parts if u in units]))
            els[tab] = fit.bring_in(call, tab, path)
        r = call("POST", f"/partstudios{model.BASE}/e/{els[tab]}/features", {"btType": "BTFeatureDefinitionCall-1406", "feature": {
            "btType": "BTMFeature-134", "featureType": "mountHinge", "name": "Hinge", "namespace": namespace, "parameters": [
                mm("ahead", about["hinge"][1]), mm("above", about["hinge"][2]), mm("packBehind", model.PACK_AT[1]), mm("packAbove", model.PACK_AT[2])]}})
        found = call("GET", f"/parts{model.BASE}/e/{els[tab]}")
        print(f"{r['featureState']['featureStatus']:8} {tab}: {len(found)} parts")
        for p in found:
            red, green, blue = paint[p["name"].split(" (")[0]]
            call("POST", f"/metadata{model.BASE}/e/{els[tab]}/p/" + urllib.parse.quote(p["partId"], safe=""),
                 {"properties": [{"propertyId": APPEARANCE, "value": {"color": {"red": red, "green": green, "blue": blue}, "opacity": 255, "isGenerated": False}}]})
        call("POST", f"/assemblies{model.BASE}/e/{top}/instances", {"documentId": layout.DOC, "elementId": els[tab], "isAssembly": False, "isWholePartStudio": True, "includePartTypes": ["PARTS"]})
    call("POST", f"/assemblies{model.BASE}/e/{top}/instances", {"documentId": layout.DOC, "elementId": els[model.TOP], "isAssembly": True})
    d = model.definition(call, top)
    instances = d["rootAssembly"]["instances"]
    for tab in TABS:
        ids = {i["partId"]: i["id"] for i in instances if i["elementId"] == els[tab]}
        everything[tab] = list(ids.values())
        for p in d["parts"]:
            for m in p.get("mateConnectors") or [] if p["elementId"] == els[tab] else []:
                connector[tab, m["featureId"].split(".")[-1]] = [ids[p["partId"]]], m["featureId"]
    goggle = next(i["id"] for i in instances if i["elementId"] == els[model.TOP])
    inside = {i["name"].rsplit(" <", 1)[0]: i for i in model.definition(call, els[model.TOP])["rootAssembly"]["instances"]}

    def at(name, end):
        """The mate connector of a unit of the goggle: the way to its part, and its number."""
        own, d = inside[f"{name} assembly"]["id"], model.definition(call, els[f"{name} assembly"])
        return next(([goggle, own, i["id"]], m["featureId"]) for p in d["parts"] for m in p.get("mateConnectors") or [] if m["featureId"].endswith(end)
                    for i in d["rootAssembly"]["instances"] if i["partId"] == p["partId"] and i["elementId"] == p["elementId"])

    still, moving = TABS
    bad = model.add(call, top, model.origin("Eyes"))
    own = next(f["featureId"] for f in call("GET", f"/assemblies{model.BASE}/e/{top}/features")["features"] if f["name"] == "Eyes")
    bad += model.add(call, top, model.group("Helmet, head and mount", everything[still]))
    bad += model.add(call, top, model.group("Mount arm", everything[moving]))
    bad += model.add(call, top, model.mate("Helmet at the eyes", "FASTENED", connector[still, "eyes"], ([], own)))
    bad += model.add(call, top, model.mate("Goggle on the mount", "FASTENED", at("Sensor head", "eyes"), connector[moving, "eyes"]))
    bad += model.add(call, top, model.mate("Battery pack on the helmet", "FASTENED", at("Battery pack", "helmet"), connector[still, "pack"]))
    hinge = model.mate("Flip up", "REVOLUTE", connector[moving, "hinge"], connector[still, "hinge"])
    hinge["parameters"].append({"btType": "BTMParameterBoolean-144", "parameterId": "limitsEnabled", "value": True})
    hinge["parameters"] += [{"btType": "BTMParameterNullableQuantity-807", "parameterId": p, "expression": f"{v} deg", "isNull": False, "value": math.radians(v), "units": "radian"}
                            for p, v in (("limitAxialZMin", 0), ("limitAxialZMax", about["flip"]))]
    bad += model.add(call, top, hinge)
    flip(call, top)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if "flip" in sys.argv:
        call = calls.session()
        flip(call, model.elements(call)[TOP], sys.argv[-1])
    else:
        main()

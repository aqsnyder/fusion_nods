#!/usr/bin/env python3
"""The goggle's real CAD model: builds the part studios from goggle.fs and checks them.

    python3 mechanical/onshape/model.py push            # variables, feature studio, the four part studios; "push pod" for one
    python3 mechanical/onshape/model.py assemble        # one subassembly per unit, then the goggle with its mates
    python3 mechanical/onshape/model.py pose 58         # slide the pods to an eye spacing; 64 is the resting value
    python3 mechanical/onshape/model.py clash           # solid overlaps inside each unit and across the slide's travel
    python3 mechanical/onshape/model.py mass            # parts, materials and masses, from Onshape

The stack-up is the variable table in layout.py. Onshape credentials are added by the session's proxy.
"""
import csv
import json
import pathlib
import sys
import urllib.parse

import layout

HERE = pathlib.Path(__file__).resolve().parent
FS_TAB = "Goggle parts (features)"
TOP = "Goggle"
STUDIOS = {"pod": ("Display pod", "displayPod"), "camera": ("Camera module", "cameraModule"), "head": ("Sensor head", "sensorHead"), "pack": ("Battery pack", "batteryPack")}
COUNT = {"pod": 2, "camera": 2, "head": 1, "pack": 1}
LENS = HERE.parent / "optics/designs/pancake-20.json"
SHOP = HERE.parents[1] / "bom/goggle-parts.csv"
BASE = f"/d/{layout.DOC}/w/{layout.WS}"


def elements(call):
    return {e["name"]: e["id"] for e in call("GET", f"/documents{BASE}/elements")}


def ensure(call, kind, name, els):
    if name not in els:
        els[name] = call("POST", f"/{kind}{BASE}", {"name": name})["id"]
    return els[name]


def source():
    """goggle.fs with the lens prescription and the shopping list filled in."""
    d = json.loads(LENS.read_text())
    at, rows = layout.evaluate()["eye_relief"], []
    for s in d["surfaces"]:
        rows.append([at, 1 / s["radius"] if s["radius"] else 0.0, s["a4"], s["a6"], s["a8"], s["a10"], s["semi"]])
        at += s["thickness"]
    q = lambda t: json.dumps(t.strip(), ensure_ascii=False)
    shop = {}
    if SHOP.exists():
        for r in csv.DictReader(SHOP.open()):
            price = f"${r['price_usd']} ({r['checked']})" if r["price_usd"] else ""
            shop[r["part"]] = [r["maker"], r["makers_number"], r["buy"], price]
    fs = (HERE / "goggle.fs").read_text()
    fs = fs.replace("const LENS = [];", "const LENS = [" + ", ".join("[" + ", ".join(f"{x:.9g}" for x in r) + "]" for r in rows) + "];")
    return fs.replace("const SHOP = {};", "const SHOP = {" + ", ".join(f"{q(k)} : [{', '.join(q(x) for x in v)}]" for k, v in shop.items()) + "};")


def push(*only):
    call = layout.session()
    els = elements(call)
    fs = f"/featurestudios{BASE}/e/" + ensure(call, "featurestudios", FS_TAB, els)
    cur, src = call("GET", fs), source()
    if cur.get("contents") != src:
        call("POST", fs, {"contents": src, "serializationVersion": cur["serializationVersion"], "sourceMicroversion": cur["sourceMicroversion"]})
    specs = {s["featureType"]: s["namespace"] for s in call("GET", fs + "/featurespecs").get("featureSpecs", [])}
    if len(specs) != len(STUDIOS):
        sys.exit("the feature studio does not compile")
    layout.set_variables(call)
    bad = 0
    for key, (name, ftype) in STUDIOS.items():
        if only and key not in only:
            continue
        eid = ensure(call, "partstudios", name, els)
        refs = f"/variables{BASE}/e/{eid}/variablestudioreferences"
        if not call("GET", refs).get("references"):
            call("POST", refs, {"references": [{"referenceElementId": els["Layout variables"], "entireVariableStudio": True}]})
        ps = f"/partstudios{BASE}/e/{eid}/features"
        feature = {"btType": "BTMFeature-134", "featureType": ftype, "name": name, "namespace": specs[ftype], "parameters": [
            {"btType": "BTMParameterEnum-145", "parameterId": "draw", "enumName": "PodDraw", "value": "ALL", "namespace": specs[ftype]}]}
        have = next((f for f in call("GET", ps)["features"] if f.get("featureType") == ftype), None)
        body = {"btType": "BTFeatureDefinitionCall-1406", "feature": feature}
        if have:
            feature["featureId"] = have["featureId"]
        r = call("POST", ps + ("/featureid/" + urllib.parse.quote(have["featureId"], safe="") if have else ""), body)
        state = r["featureState"]["featureStatus"]
        print(f"{state:8} {name}")
        bad += state == "ERROR"
    sys.exit(1 if bad else 0)


def mate(name, kind, a, b, limits=None):
    """A mate between two mate connectors, each given as (path of instance ids, feature id); no path means the assembly's own."""
    query = [{"btType": "BTMPartStudioMateConnectorQuery-1324" if path else "BTMFeatureQueryWithOccurrence-157",
              "featureId": f, "path": path, "queryData": ""} for path, f in (a, b)]
    par = [{"btType": "BTMParameterEnum-145", "parameterId": "mateType", "enumName": "Mate type", "value": kind, "namespace": ""},
           {"btType": "BTMParameterQueryWithOccurrenceList-67", "parameterId": "mateConnectorsQuery", "queries": query}]
    if limits:
        par.append({"btType": "BTMParameterBoolean-144", "parameterId": "limitsEnabled", "value": True})
        # Onshape stores the expression but works from value and units: without them both limits read as zero
        par += [{"btType": "BTMParameterNullableQuantity-807", "parameterId": p, "expression": f"{v} mm", "isNull": False,
                 "value": v / 1000, "units": "meter"} for p, v in zip(("limitZMin", "limitZMax"), limits)]
    return {"btType": "BTMMate-64", "featureType": "mate", "name": name, "suppressed": False, "parameters": par}


def origin(name):
    return {"btType": "BTMMateConnector-66", "featureType": "mateConnector", "name": name, "suppressed": False, "parameters": [
        {"btType": "BTMParameterEnum-145", "parameterId": "originType", "enumName": "Origin type", "value": "ON_ENTITY", "namespace": ""},
        {"btType": "BTMParameterQueryWithOccurrenceList-67", "parameterId": "originQuery",
         "queries": [{"btType": "BTMFeatureQueryWithOccurrence-157", "path": [], "featureId": "Origin", "queryData": "ORIGIN_Z"}]}]}


def group(name, ids):
    return {"btType": "BTMMateGroup-65", "featureType": "mateGroup", "name": name, "suppressed": False, "parameters": [
        {"btType": "BTMParameterQueryWithOccurrenceList-67", "parameterId": "occurrencesQuery",
         "queries": [{"btType": "BTMIndividualOccurrenceQuery-626", "path": [i]} for i in ids]}]}


def add(call, tab, feature):
    """Add an assembly feature, or replace the one with the same name."""
    path = f"/assemblies{BASE}/e/{tab}/features"
    have = next((f for f in call("GET", path)["features"] if f["name"] == feature["name"]), None)
    if have:
        feature = {**feature, "featureId": have["featureId"]}
    r = call("POST", path + ("/featureid/" + urllib.parse.quote(have["featureId"], safe="") if have else ""), {"btType": "BTFeatureDefinitionCall-1406", "feature": feature})
    print(f"{r['featureState']['featureStatus']:8} {feature['name']}")
    return r["featureState"]["featureStatus"] == "ERROR"


def definition(call, tab):
    return call("GET", f"/assemblies{BASE}/e/{tab}?includeMateConnectors=true&includeMateFeatures=true")


def unit(call, els, name):
    """The subassembly of one unit: every part of its studio, grouped. Returns {connector name: (path, feature id)}."""
    tab = ensure(call, "assemblies", f"{name} assembly", els)
    want = {p["partId"] for p in call("GET", f"/parts{BASE}/e/{els[name]}")}
    have = set()
    for i in definition(call, tab)["rootAssembly"]["instances"]:
        if i["partId"] in want - have:
            have.add(i["partId"])
        else:                                       # a part that no longer exists
            call("DELETE", f"/assemblies{BASE}/e/{tab}/instance/nodeid/" + urllib.parse.quote(i["id"], safe=""))
    new = {"documentId": layout.DOC, "elementId": els[name], "isAssembly": False, "includePartTypes": ["PARTS"]}
    if not have:
        call("POST", f"/assemblies{BASE}/e/{tab}/instances", {**new, "isWholePartStudio": True})
    else:
        for pid in want - have:
            call("POST", f"/assemblies{BASE}/e/{tab}/instances", {**new, "isWholePartStudio": False, "partId": pid})
    d = definition(call, tab)
    ids = {i["partId"]: i["id"] for i in d["rootAssembly"]["instances"]}
    bad = add(call, tab, group(f"{name} parts", sorted(ids.values())))
    found = {m["featureId"].split(".")[-1]: ([ids[p["partId"]]], m["featureId"]) for p in d["parts"] for m in p.get("mateConnectors") or []}
    return tab, found, bad


def assemble():
    call = layout.session()
    els = elements(call)
    units = {key: unit(call, els, name) for key, (name, _) in STUDIOS.items()}
    top = ensure(call, "assemblies", TOP, els)
    have = [i["name"].rsplit(" <", 1)[0] for i in definition(call, top)["rootAssembly"]["instances"]]
    for key, count in COUNT.items():
        for _ in range(count - have.count(f"{STUDIOS[key][0]} assembly")):
            call("POST", f"/assemblies{BASE}/e/{top}/instances", {"documentId": layout.DOC, "elementId": units[key][0], "isAssembly": True})
    ids = {}
    for i in definition(call, top)["rootAssembly"]["instances"]:
        ids.setdefault(i["name"].rsplit(" <", 1)[0], []).append(i["id"])

    def at(key, connector, n=0):
        path, fid = units[key][1][connector]
        return [ids[f"{STUDIOS[key][0]} assembly"][n]] + path, fid

    lo, hi = 29, 36                                 # half of the 58 to 72 mm in MEC-2
    bad = sum(u[2] for u in units.values())
    bad += add(call, top, origin("Eyes"))
    eyes = next(f["featureId"] for f in call("GET", f"/assemblies{BASE}/e/{top}/features")["features"] if f["name"] == "Eyes")
    bad += add(call, top, mate("Sensor head at the eyes", "FASTENED", at("head", "eyes"), ([], eyes)))
    bad += add(call, top, mate("Left camera", "FASTENED", at("camera", "seat"), at("head", "camL")))
    bad += add(call, top, mate("Right camera", "FASTENED", at("camera", "seat", 1), at("head", "camR")))
    bad += add(call, top, mate("Left pod on pins", "SLIDER", at("pod", "slide"), at("head", "slide"), (lo, hi)))
    bad += add(call, top, mate("Right pod on pins", "SLIDER", at("pod", "slide", 1), at("head", "slide"), (-hi, -lo)))
    pose(call=call)
    sys.exit(1 if bad else 0)


def pose(ipd=64, call=None):
    """Slide the pods to an eye spacing in mm through their mates, and put the battery pack behind the head."""
    call = call or layout.session()
    top = elements(call)[TOP]
    path = f"/assemblies{BASE}/e/{top}"
    half = float(ipd) / 2000
    pack = next(i["id"] for i in definition(call, top)["rootAssembly"]["instances"] if i["name"].startswith(STUDIOS["pack"][0]))
    # the pack's place is nominal: 210 mm behind the eyes and 40 mm above them, about the back of a helmet
    call("POST", path + "/occurrencetransforms", {"isRelative": False, "occurrences": [{"path": [pack]}],
                                                  "transform": [-1, 0, 0, 0, 0, -1, 0, 0.210, 0, 0, 1, 0.040, 0, 0, 0, 1]})
    want = {"Left pod on pins": half, "Right pod on pins": -half}
    values = [{**m, "translationZ": want[m["mateName"]]} for m in call("GET", path + "/matevalues")["mateValues"] if m["mateName"] in want]
    call("POST", path + "/matevalues", {"mateValues": values})
    got = {m["mateName"]: m["translationZ"] * 1000 for m in call("GET", path + "/matevalues")["mateValues"] if m["mateName"] in want}
    print("  " + ", ".join(f"{n.lower()} at {v:.1f} mm" for n, v in got.items()))


def mass():
    call = layout.session()
    els = elements(call)
    total = {}
    for key, (name, _) in STUDIOS.items():
        eid = els[name]
        m = call("GET", f"/partstudios{BASE}/e/{eid}/massproperties?massAsGroup=false")["bodies"]
        parts = {p["partId"]: p for p in call("GET", f"/parts{BASE}/e/{eid}")}
        rows = {}
        for pid, p in parts.items():
            k = (p.get("partNumber") or "", p["name"])
            g = m[pid]["mass"][0] * 1000
            rows[k] = (rows.get(k, (0, 0))[0] + 1, rows.get(k, (0, 0))[1] + g)
        total[key] = sum(g for _, g in rows.values())
        print(f"\n{name}: {len(parts)} parts, {total[key]:.0f} g")
        for (n, t), (q, g) in sorted(rows.items()):
            print(f"  {n:7} {q:2} x {t:45} {g:6.1f} g")
    print(f"\nHead unit: 2 pods + 2 cameras + sensor head = {2 * total['pod'] + 2 * total['camera'] + total['head']:.0f} g; pack {total['pack']:.0f} g")


def solids(call, els, key):
    """Every part of a studio as (name, manifold), from Onshape's tessellation."""
    import manifold3d
    import numpy as np
    eid = els[STUDIOS[key][0]]
    names = {p["partId"]: p["name"] for p in call("GET", f"/parts{BASE}/e/{eid}")}
    out = []
    for b in call("GET", f"/partstudios{BASE}/e/{eid}/tessellatedfaces?chordTolerance=0.03&angleTolerance=0.12")["bodies"]:
        pts = np.array([[p["x"], p["y"], p["z"]] for f in b["faces"] for t in f["facets"] for p in t["vertices"]]) * 1000
        grid, index = np.unique(np.round(pts / 1e-4).astype(np.int64), axis=0, return_inverse=True)
        mesh = manifold3d.Mesh(vert_properties=(grid * 1e-4).astype(np.float32), tri_verts=index.reshape(-1, 3).astype(np.uint32))
        mesh.merge()
        solid = manifold3d.Manifold(mesh)
        if solid.status() != manifold3d.Error.NoError or solid.volume() <= 0:
            sys.exit(f"{names.get(b['id'])}: the mesh is not a closed solid, so it cannot be checked")
        out.append((names.get(b["id"], b["id"]), solid))
    return out


def clash(limit=0.02):
    """Overlaps above limit mm3 inside each unit, and between units at 58, 64 and 72 mm. Needs manifold3d and numpy."""
    import itertools
    from concurrent.futures import ThreadPoolExecutor
    call = layout.session()
    els = elements(call)
    with ThreadPoolExecutor(len(STUDIOS)) as pool:
        unit_solids = dict(zip(STUDIOS, pool.map(lambda k: solids(call, els, k), STUDIOS)))
    print("checked " + ", ".join(f"{STUDIOS[k][0].lower()} {len(p)} parts" for k, p in unit_solids.items()))
    found = 0

    def report(where, pairs):
        nonlocal found
        for (na, a), (nb, b) in pairs:
            overlap = a ^ b
            if overlap.volume() > limit:
                found += 1
                print(f"  {where}: {na} / {nb} {overlap.volume():.2f} mm3 at {[round(c, 1) for c in overlap.bounding_box()]}")

    for key, parts in unit_solids.items():
        report(STUDIOS[key][0], itertools.combinations(parts, 2))
    v = layout.evaluate()
    move = lambda key, x, z=0: [(n, s.translate((x, 0, z))) for n, s in unit_solids[key]]
    cameras = [move("camera", s * v["cam_x"], v["cam_z"]) for s in (1, -1)]
    report("Cameras", itertools.product(cameras[0] + cameras[1], unit_solids["head"]))
    for ipd in (58, 64, 72):
        left, right = move("pod", ipd / 2), move("pod", -ipd / 2)
        # the pod cables are flexible; they and the plugs are drawn for 64 mm
        fixed = cameras[0] + cameras[1] + [p for p in unit_solids["head"] if ipd == 64 or not p[0].startswith(("Pod cable", "Pod plug"))]
        report(f"Pods at {ipd} mm", itertools.chain(itertools.product(left + right, fixed), itertools.product(left, right)))
    print(f"{found} overlaps")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    {"push": push, "assemble": assemble, "pose": pose, "clash": clash, "mass": mass}[sys.argv[1]](*sys.argv[2:])

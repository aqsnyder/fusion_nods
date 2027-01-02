#!/usr/bin/env python3
"""The goggle's real CAD model: builds the part studios from goggle.fs and checks them.

    python3 mechanical/onshape/model.py push            # variables, feature studio, the four part studios; "push pod" for one
    python3 mechanical/onshape/model.py assemble        # one subassembly per unit, then the goggle with its mates
    python3 mechanical/onshape/model.py pose 58         # slide the pods to an eye spacing; 64 is the resting value
    python3 mechanical/onshape/model.py clash           # solid overlaps inside each unit and across the slide's travel
    python3 mechanical/onshape/model.py walls 0.6       # places in the made parts with a wall thinner than this, mm
    python3 mechanical/onshape/model.py mass            # parts, materials and masses, from Onshape

The stack-up is the variable table in layout.py. Onshape credentials are added by the session's proxy.
"""
import csv
import json
import pathlib
import sys
import urllib.parse

import calls
import layout

HERE = pathlib.Path(__file__).resolve().parent
FS_TAB = "Goggle parts (features)"
KICAD = " from KiCad"                               # tabs that fit.py makes
TOP = "Goggle"
STUDIOS = {"pod": ("Display pod", "displayPod"), "camera": ("Camera module", "cameraModule"), "head": ("Sensor head", "sensorHead"), "pack": ("Battery pack", "batteryPack")}
OTHERS = {"ready pod": ("Display pod, ready-made eyepiece", "displayPod", {"ready": True})}     # beside the goggle: the pod that takes an eyepiece as it can be bought (D-152)
COUNT = {"pod": 2, "camera": 2, "head": 1, "pack": 1}
PACK_AT = (0, 213, 41)                              # the pack, turned round: x, behind the eyes, above them in mm. On hook and loop at the back of the helmet (../helmet)
LENS = HERE.parent / "optics/designs/pancake-21.json"
SHOP = HERE.parents[1] / "bom/goggle-parts.csv"
SOFT = {"FN-104", "FN-105", "FN-109", "FN-114", "FN-115", "FN-119", "FN-123", "FN-139", "FN-143"}     # silicone, pads, film, optics: no wall check
BASE = f"/d/{layout.DOC}/w/{layout.WS}"


def recipe(key):
    """A part studio's name, the type of its feature, and what that feature is given."""
    name, ftype, *given = {**STUDIOS, **OTHERS}[key]
    return name, ftype, given[0] if given else {}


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
    for s in (q for q in d["surfaces"] if "part" not in q):         # but for the screen's own glass
        rows.append([at, 1 / s["radius"] if s["radius"] else 0.0, s["a4"], s["a6"], s["a8"], s["a10"], s["semi"]])
        at += s["thickness"]
    q = lambda t: json.dumps(t.strip(), ensure_ascii=False)
    shop = {}
    if SHOP.exists():
        for r in csv.DictReader(SHOP.open()):
            shop[r["part"]] = [r["from"], " ".join(x for x in (r["ask_for"], r["price"], r["link"]) if x)]
    fs = (HERE / "goggle.fs").read_text()
    fs = fs.replace("const LENS = [];", "const LENS = [" + ", ".join("[" + ", ".join(f"{x:.9g}" for x in r) + "]" for r in rows) + "];")
    return fs.replace("const SHOP = {};", "const SHOP = {" + ", ".join(f"{q(k)} : [{', '.join(q(x) for x in v)}]" for k, v in shop.items()) + "};")


def push(*only):
    call = calls.session()
    els = elements(call)
    fs = f"/featurestudios{BASE}/e/" + ensure(call, "featurestudios", FS_TAB, els)
    cur, src = call("GET", fs), source()
    if cur.get("contents") != src:
        call("POST", fs, {"contents": src, "serializationVersion": cur["serializationVersion"], "sourceMicroversion": cur["sourceMicroversion"]})
    specs = {s["featureType"]: s["namespace"] for s in call("GET", fs + "/featurespecs").get("featureSpecs", [])}
    if len(specs) != len(STUDIOS) + 2:              # and those for boards from KiCad and for the helmet
        sys.exit("the feature studio does not compile")
    layout.set_variables(call)
    bad = 0
    for key in [*STUDIOS, *OTHERS]:
        if only and key not in only:
            continue
        name, ftype, given = recipe(key)
        eid = ensure(call, "partstudios", name, els)
        refs = f"/variables{BASE}/e/{eid}/variablestudioreferences"
        if not call("GET", refs).get("references"):
            call("POST", refs, {"references": [{"referenceElementId": els["Layout variables"], "entireVariableStudio": True}]})
        ps = f"/partstudios{BASE}/e/{eid}/features"
        feature = {"btType": "BTMFeature-134", "featureType": ftype, "name": name, "namespace": specs[ftype], "parameters": [
            {"btType": "BTMParameterEnum-145", "parameterId": "draw", "enumName": "PodDraw", "value": "ALL", "namespace": specs[ftype]},
            *({"btType": "BTMParameterBoolean-144", "parameterId": k, "value": v} for k, v in given.items())]}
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


def features(call, tab):
    """{name: number} of what is in an assembly besides its parts: mates, groups, origins."""
    return {f["name"]: f["featureId"] for f in call("GET", f"/assemblies{BASE}/e/{tab}/features")["features"]}


def add(call, tab, feature, have):
    """Add an assembly feature, or replace the one with the same name. have is what features() said, and is kept up to date."""
    old = have.get(feature["name"])
    if old:
        feature = {**feature, "featureId": old}
    r = call("POST", f"/assemblies{BASE}/e/{tab}/features" + ("/featureid/" + urllib.parse.quote(old, safe="") if old else ""), {"btType": "BTFeatureDefinitionCall-1406", "feature": feature})
    have[feature["name"]] = r["feature"]["featureId"]
    print(f"{r['featureState']['featureStatus']:8} {feature['name']}")
    return r["featureState"]["featureStatus"] == "ERROR"


def definition(call, tab):
    return call("GET", f"/assemblies{BASE}/e/{tab}?includeMateConnectors=true&includeMateFeatures=true&includeNonSolids=true")


def out(call, tab, ids):
    """Take instances out of an assembly, all at once."""
    if ids:
        call("POST", f"/assemblies{BASE}/e/{tab}/modify", {"deleteInstances": ids, "editDescription": "Parts no longer in the model"})


def unit(call, els, name):
    """The subassembly of one unit: every part of its studio, grouped. Returns {connector name: (path, feature id)}."""
    tab = ensure(call, "assemblies", f"{name} assembly", els)
    now = definition(call, tab)["rootAssembly"]["instances"]
    real = {eid for n, eid in els.items() if n.endswith(KICAD)}
    # boards that fit.py has put in: the simplified ones stay out
    done = {p["partNumber"] for eid in real & {i.get("elementId") for i in now} for p in call("GET", f"/parts{BASE}/e/{eid}?includeCompositeParts=true") if p["bodyType"] == "composite"}
    want = {p["partId"] for p in call("GET", f"/parts{BASE}/e/{els[name]}") if p.get("partNumber") not in done}
    have, gone = set(), []
    for i in now:
        if i.get("elementId") in real:
            continue
        if i.get("elementId") == els[name] and i["partId"] in want - have:
            have.add(i["partId"])
        else:                                       # a part that no longer exists, or whose tab is gone
            gone.append(i["id"])
    out(call, tab, gone)
    new = [{"documentId": layout.DOC, "elementId": els[name], "isAssembly": False, "isWholePartStudio": False, "partId": p} for p in sorted(want - have)]
    if new:
        call("POST", f"/assemblies{BASE}/e/{tab}/transformedinstances", {"transformGroups": [{"transform": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], "instances": new}]})
    print(f"{name}: {len(have)} parts stay, {len(gone)} out, {len(new)} in")
    d = definition(call, tab)
    ids = {i["partId"]: i["id"] for i in d["rootAssembly"]["instances"] if i["elementId"] not in real}
    if want - set(ids):
        sys.exit(f"{name}: {len(want - set(ids))} parts are missing in the assembly")
    bad = add(call, tab, group(f"{name} parts", sorted(i["id"] for i in d["rootAssembly"]["instances"])), features(call, tab))
    found = {m["featureId"].split(".")[-1]: ([ids[p["partId"]]], m["featureId"]) for p in d["parts"] if p["elementId"] not in real for m in p.get("mateConnectors") or []}
    return tab, found, bad


def assemble():
    call = calls.session()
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
    bad, have = sum(u[2] for u in units.values()), features(call, top)
    bad += add(call, top, origin("Eyes"), have)
    for one in (mate("Sensor head at the eyes", "FASTENED", at("head", "eyes"), ([], have["Eyes"])),
                mate("Left camera", "FASTENED", at("camera", "seat"), at("head", "camL")), mate("Right camera", "FASTENED", at("camera", "seat", 1), at("head", "camR")),
                mate("Left pod on pins", "SLIDER", at("pod", "slide"), at("head", "slide"), (lo, hi)), mate("Right pod on pins", "SLIDER", at("pod", "slide", 1), at("head", "slide"), (-hi, -lo))):
        bad += add(call, top, one, have)
    pose(call=call)
    sys.exit(1 if bad else 0)


def pose(ipd=64, call=None):
    """Slide the pods to an eye spacing in mm through their mates, and put the battery pack behind the head."""
    call = call or calls.session()
    top = elements(call)[TOP]
    path = f"/assemblies{BASE}/e/{top}"
    half = float(ipd) / 2000
    pack = next(i["id"] for i in definition(call, top)["rootAssembly"]["instances"] if i["name"].startswith(STUDIOS["pack"][0]))
    x, y, z = (c / 1000 for c in PACK_AT)
    call("POST", path + "/occurrencetransforms", {"isRelative": False, "occurrences": [{"path": [pack]}],
                                                  "transform": [-1, 0, 0, x, 0, -1, 0, y, 0, 0, 1, z, 0, 0, 0, 1]})
    want = {"Left pod on pins": half, "Right pod on pins": -half}
    values = [{**m, "translationZ": want[m["mateName"]]} for m in call("GET", path + "/matevalues")["mateValues"] if m["mateName"] in want]
    call("POST", path + "/matevalues", {"mateValues": values})
    got = {m["mateName"]: m["translationZ"] * 1000 for m in call("GET", path + "/matevalues")["mateValues"] if m["mateName"] in want}
    print("  " + ", ".join(f"{n.lower()} at {v:.1f} mm" for n, v in got.items()))


def mass():
    """Every part's mass, and how far ahead of the eyes the head unit's centre of mass lies: that is what pulls at the neck (MEC-3)."""
    call, v = calls.session(), layout.evaluate()
    els = elements(call)
    total = {}
    for key in [*STUDIOS, *OTHERS]:
        name = recipe(key)[0]
        eid = els[name]
        m = call("GET", f"/partstudios{BASE}/e/{eid}/massproperties?massAsGroup=false")["bodies"]
        parts = {p["partId"]: p for p in call("GET", f"/parts{BASE}/e/{eid}")}
        rows, sums = {}, [0, 0, 0]                                                         # grams, and grams times mm ahead and up
        for pid, p in parts.items():
            k = (p.get("partNumber") or "", p["name"])
            g, (_, y, z) = m[pid]["mass"][0] * 1000, (1000 * c for c in m[pid]["centroid"][:3])
            rows[k] = (rows.get(k, (0, 0))[0] + 1, rows.get(k, (0, 0))[1] + g)
            sums = [sums[0] + g, sums[1] - g * y, sums[2] + g * (z + (v["cam_z"] if key == "camera" else 0))]        # drawn about its lens
        total[key] = sums
        print(f"\n{name}: {len(parts)} parts, {sums[0]:.0f} g")
        for (n, t), (q, g) in sorted(rows.items()):
            print(f"  {n:7} {q:2} x {t:45} {g:6.1f} g")
    print()
    for key in ("pod", "ready pod", "camera", "head"):
        g, f, z = total[key]
        print(f"{key:9} {g:6.1f} g, centre of mass {f / g:5.1f} mm ahead of the eyes, {z / g:5.1f} above them")
    for pod, what in (("pod", "Head unit"), ("ready pod", "With ready-made eyepieces")):
        g, f, z = (2 * total[pod][i] + 2 * total["camera"][i] + total["head"][i] for i in range(3))
        print(f"{what}: 2 pods + 2 cameras + sensor head = {g:.0f} g, centre of mass {f / g:.1f} mm ahead of the eyes and {z / g:.1f} above them; pack {total['pack'][0]:.0f} g")


def solids(call, els, key):
    """Every part of a studio as (name, manifold), from Onshape's tessellation."""
    import manifold3d
    import numpy as np
    eid = els[recipe(key)[0]]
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


# Threads are drawn as the part is before they are cut, outside at the full diameter and inside at the tap drill, so two made parts that screw together overlap by the thread's
# depth: the axis, where it stands across and up (across and ahead for z), from and to along it, the smaller and the larger radius
THREADS = {("Pod body", "Lens cell"): ("f", 0, 0, 29.3, 33.1, 18.1, 18.45), ("Lens cell", "Eyepiece front ring"): ("f", 0, 0, 17.9, 19.3, 19.23, 19.5),
           ("Camera cell", "Camera nut"): ("f", 0, 0, 86.9, 87.9, 11.23, 11.5), ("Camera cell", "Camera window cap"): ("f", 0, 0, 87.9, 89.1, 11.23, 11.5),
           ("Sensor housing", "Thermal window ring"): ("f", 0, -1.5, 101.5, 103.6, 12.73, 13.0), ("Mount bridge", "Socket chamber cap"): ("f", 0, 41, 109.0, 112.7, 7.23, 7.5),
           ("Battery tray", "Socket chamber cap"): ("z", 49.0, -4.3, -47.0, -43.3, 7.23, 7.5), ("Battery tray", "Charging cap, battery pack"): ("z", -8, 8, -53.0, -50.7, 7.46, 8.0),
           # no threads: the eyecup's sleeve and its lip, drawn as they are made, lie stretched on the lens cell's grip and on the pod body's collar
           ("Lens cell", "Eyecup"): ("f", 0, 0, 17.8, 28.9, 20.0, 20.2), ("Pod body", "Eyecup"): ("f", 0, 0, 29.5, 30.6, 19.2, 19.6),
           ("Pod body for the ready-made eyepiece", "Eyecup"): ("f", 0, 0, 28.9, 30.6, 19.2, 19.6)}


def clash(limit=0.02):
    """Overlaps above limit mm3 inside each unit, between units at 58, 64 and 72 mm, and of the lens flaps on their way. Needs manifold3d and numpy."""
    import itertools
    import re
    from concurrent.futures import ThreadPoolExecutor
    import manifold3d
    call = calls.session()
    els = elements(call)
    every = [*STUDIOS, *OTHERS]
    with ThreadPoolExecutor(len(every)) as pool:
        unit_solids = dict(zip(every, pool.map(lambda k: solids(call, els, k), every)))
    print("checked " + "; ".join(f"{recipe(k)[0].lower()} {len(p)} parts" for k, p in unit_solids.items()))
    found = 0

    def ring(axis, a, b, start, end, small, large):
        r = manifold3d.Manifold.cylinder(end - start, large + 0.02, large + 0.02, 360) - manifold3d.Manifold.cylinder(end - start, small - 0.05, small - 0.05, 360)
        return r.rotate((90, 0, 0)).translate((a, -start, b)) if axis == "f" else r.translate((a, -b, start))
    thread = {frozenset(pair): ring(*where) for pair, where in THREADS.items()}
    # silicone that seals by a bead is drawn as it is made, so the bead goes this many mm into what squeezes it
    beads = {frozenset(("Key", "Button lid")): 0.2, frozenset(("Pod cable boot", "Pod cover")): 0.25, frozenset(("Pod cable boot", "Sensor housing")): 0.25}

    def report(where, pairs):
        nonlocal found
        for (na, a), (nb, b) in pairs:
            overlap = a ^ b
            if overlap.volume() > limit and frozenset((na, nb)) in thread:
                overlap = overlap - thread[frozenset((na, nb))]
            box = overlap.bounding_box()
            if overlap.volume() > limit and min(box[i + 3] - box[i] for i in range(3)) > beads.get(frozenset((na, nb)), 0) + 0.02:
                found += 1
                print(f"  {where}: {na} / {nb} {overlap.volume():.2f} mm3 at {[round(c, 1) for c in box]}")

    for key, parts in unit_solids.items():
        report(recipe(key)[0], itertools.combinations(parts, 2))
    v = layout.evaluate()
    move = lambda key, x, z=0: [(n, s.translate((x, 0, z))) for n, s in unit_solids[key]]
    cameras = [move("camera", s * v["cam_x"], v["cam_z"]) for s in (1, -1)]
    report("Cameras", itertools.product(cameras[0] + cameras[1], unit_solids["head"]))
    for ipd, pod in itertools.product((58, 64, 72), ("pod", "ready pod")):
        left, right = move(pod, ipd / 2), move(pod, -ipd / 2)
        # the pod cables are flexible; they and the plugs are drawn for 64 mm
        fixed = cameras[0] + cameras[1] + [p for p in unit_solids["head"] if ipd == 64 or not p[0].startswith(("Pod cable", "Pod plug"))]
        report(f"{recipe(pod)[0]}, pods at {ipd} mm", itertools.chain(itertools.product(left + right, fixed), itertools.product(left, right)))

    fs = (HERE / "goggle.fs").read_text()
    number = lambda name: [float(x) for x in re.search(rf"const {name} = \[?([^\];]+)", fs)[1].split(",")]
    hinge = 0, -(number("FLAP")[0] + v["rear"] - number("HOME")[0]), number("FLAP")[1] + v["cam_z"] - number("HOMEZ")[0]
    for name, way in zip(("near lens", "hole"), number("FLAP_OPEN")):
        moving = [p for p in unit_solids["head"] if p[0].startswith("Lens flap") and name in p[0] or name == "near lens" and p[0].startswith("Near lens")]
        still = cameras[0] + cameras[1] + [p for p in unit_solids["head"] if p not in moving]
        for step in range(1, 25):
            turned = [(n, s.translate([-c for c in hinge]).rotate((way * step / 24, 0, 0)).translate(hinge)) for n, s in moving]
            report(f"Flap {100 * step // 24} % closed", itertools.product(turned, still))
    print(f"{found} overlaps")
    sys.exit(1 if found else 0)


def walls(limit=0.6):
    """Shoot rays into every made part from all over its faces and list the walls thinner than limit mm.

    Only a wall counts, metal between two faces that look away from each other: the crest of a countersink does not.
    Tapped holes are drawn at the tap drill, so a wall beside one is 0.2 mm thinner than reported.
    """
    import numpy as np
    from concurrent.futures import ThreadPoolExecutor
    limit = float(limit)
    call = calls.session()
    els = elements(call)
    made = {n for n in (f"FN-{i}" for i in range(101, 160)) if n not in SOFT}
    rng = np.random.default_rng(1)

    def studio(key):
        number = {p["name"]: p.get("partNumber") for p in call("GET", f"/parts{BASE}/e/{els[recipe(key)[0]]}")}
        return [(number[n], n, s) for n, s in solids(call, els, key) if number[n] in made]

    every = [*STUDIOS, *OTHERS]
    with ThreadPoolExecutor(len(every)) as pool:
        found = dict(zip(every, pool.map(studio, every)))
    parts = [p for key in STUDIOS for p in found[key]]
    parts += [p for key in OTHERS for p in found[key] if p[0] not in {q[0] for q in parts}]
    for number, name, solid in sorted(parts, key=lambda p: p[0]):
        mesh = solid.to_mesh()
        v = np.asarray(mesh.vert_properties)[:, :3].astype(float)
        t = v[np.asarray(mesh.tri_verts)]
        a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        n = np.cross(a, b)
        area = np.linalg.norm(n, axis=1) / 2
        n /= np.maximum(2 * area, 1e-12)[:, None]
        pick = rng.choice(len(t), 30000, p=area / area.sum())
        r = rng.random((len(pick), 2))
        r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
        at = t[pick, 0] + r[:, :1] * a[pick] + r[:, 1:] * b[pick]
        thin = {}
        for p, d in zip(at, n[pick]):
            hits = solid.ray_cast(tuple(p - 1e-3 * d), tuple(p - limit * d))
            if hits and np.dot(hits[0].normal, d) < -0.93:
                w = float(np.linalg.norm(np.asarray(hits[0].position) - p))
                place = tuple(np.round(p / 3).astype(int))
                if w < thin.get(place, (9,))[0]:
                    thin[place] = (w, p)
        print(f"{number} {name}: " + (f"{len(thin)} places under {limit} mm" if thin else "ok"))
        for w, p in sorted(thin.values(), key=lambda q: q[0])[:5]:
            print(f"    {w:.2f} mm at x {p[0]:.1f}, {-p[1]:.1f} ahead of the eyes, z {p[2]:.1f}")


if __name__ == "__main__":
    {"push": push, "assemble": assemble, "pose": pose, "clash": clash, "walls": walls, "mass": mass}[sys.argv[1]](*sys.argv[2:])

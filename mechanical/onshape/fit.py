#!/usr/bin/env python3
"""Put the KiCad boards, with every component on them, into the goggle: check that they fit, then place them in Onshape.

    python3 mechanical/onshape/fit.py check                       # every board that has a layout in hw/
    python3 mechanical/onshape/fit.py check path/to/ui-board.kicad_pcb
    python3 mechanical/onshape/fit.py place ui-board              # swap the simplified board for the real one in Onshape
    python3 mechanical/onshape/fit.py edges                       # how much room there is beside each board's edges

check compares each component's 3D model with every part of the goggle around it. The board is laid over the model's
simplified one, so this also stops when the outline or the thickness differs. place brings the same board into Onshape as
one numbered part in a tab "Board F from KiCad", and puts it into its unit instead of the simplified one; run it again
after a change to the board. edges writes mechanical/ecad/edges.json, from which hw/tools/tabs.py knows where a fab may leave
the stub of a frame. All need Onshape access, manifold3d and numpy; check and place also KiCad 10: kicad-cli, or the
command in KICAD_CLI.
"""
import fnmatch
import json
import os
import pathlib
import re
import shlex
import struct
import subprocess
import sys
import tempfile

import boards
import calls
import layout
import model

ROOT = pathlib.Path(__file__).resolve().parents[2]
SIDES = {"camera": ("camera", "head"), "head": ("head", "camera"), "pod": ("pod", "head"), "pack": ("pack",)}       # the units around a board, its own first
KICAD = shlex.split(os.environ.get("KICAD_CLI", "kicad-cli"))
REACH = 2.0                                                     # how far edges looks beyond a board's edge, mm
# parts that the model draws better than the board does: they stay, the board's own block is left out
KEPT = {"sensor-board": ["U1"], "main-board": [], "display-board": [], "battery-board": [], "ui-board": []}
# contacts that are meant to be: component, part of the goggle, why
MEANT = {
    "sensor-board": [("J1", "Camera flex", "the flex sits in its connector")],
    "main-board": [("J*", "Camera flex", "the flex sits in its connector"), ("J*", "Board C, thermal flex", "the flex sits in its connector"), ("J*", "Flat cable*", "the flex sits in its connector"),
                   ("J*", "Pod cable*", "the cable's plug"), ("J*", "Light wires*", "the wires' plug"), ("J*", "Battery wires*", "the wires' plug"), ("J*", "USB plug*", "the plug fills the socket"),
                   ("*", "Thermal pad*", "a soft pad closes around the parts")],
    "display-board": [("J*", "Pod cable*", "the cable's plug"), ("J*", "Screen*tail*", "the tail sits in its connector"), ("J*", "Silicone strip*", "the strip cures on the plug and takes its shape")],
    "battery-board": [("J1", "USB plug*", "the plug fills the socket")],
    "ui-board": [("SW*", "Key", "the key rests on its switch"), ("J1", "Flat cable*", "the flex sits in its connector"), ("J2", "Light wires*", "the wires sit in their plug"), ("*", "Thermal pad*", "a soft pad closes around the parts")],
}


def layouts(names):
    """{board: its .kicad_pcb}, for names, paths, or every board that has been laid out."""
    if not names:
        names = [b for b in boards.BOARDS if (ROOT / f"hw/{b}/{b}.kicad_pcb").exists()]
    files = [pathlib.Path(n) if n.endswith(".kicad_pcb") else ROOT / f"hw/{n}/{n}.kicad_pcb" for n in names]
    return {f.stem: f.resolve() for f in files}


def export(kind, pcb, out, *more):
    """Board and components as a 3D file; returns the components KiCad found no 3D model for. out needs a folder of its own: KiCad
    writes a file of a fixed name into the folder it runs in, so two exports side by side spoil each other."""
    r = subprocess.run([*KICAD, "pcb", "export", kind, "--force", "--subst-models", "--no-dnp", *more, "-o", str(out), str(pcb)], capture_output=True, text=True, cwd=out.parent)
    if r.returncode and not out.exists():
        sys.exit(f"{pcb.name}: {r.stdout}{r.stderr}")
    return re.findall(r"Could not add 3D model for (\S+?)\.", r.stdout + r.stderr)


def pieces(path):
    """Every piece of a KiCad 3D file: (reference, or "board"; points in mm; normals; triangles; colour, metal and roughness), in
    KiCad's frame: x right, y down the board, z out of the top side."""
    import numpy as np
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + size]), raw[28 + size:]
    kind = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}

    def values(i, width):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(data, kind[a["componentType"]], a["count"] * width, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, width)

    def matrix(n):
        if "matrix" in n:
            return np.array(n["matrix"]).reshape(4, 4).T
        x, y, z, w = n.get("rotation", (0, 0, 0, 1))
        m = np.eye(4)
        m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", (1, 1, 1)))
        m[:3, 3] = n.get("translation", (0, 0, 0))
        return m

    found = []

    def walk(i, m, ref):
        n = doc["nodes"][i]
        m, name = m @ matrix(n), n.get("name", "")
        if ref is None and name:
            ref = "board" if name.startswith("=>") else name
        for p in doc["meshes"][n["mesh"]]["primitives"] if "mesh" in n else []:
            v = (values(p["attributes"]["POSITION"], 3).astype(float) @ m[:3, :3].T + m[:3, 3]) * 1000
            u = values(p["attributes"]["NORMAL"], 3).astype(float) @ m[:3, :3].T if "NORMAL" in p["attributes"] else np.zeros_like(v)
            look = doc["materials"][p["material"]].get("pbrMetallicRoughness", {}) if "material" in p else {}
            found.append((ref or "board", v[:, [0, 2, 1]], u[:, [0, 2, 1]], values(p["indices"], 1).reshape(-1, 3).astype(np.int64),
                          (look.get("baseColorFactor", [0.6, 0.6, 0.6, 1]), look.get("metallicFactor", 1), look.get("roughnessFactor", 1))))
        for c in n.get("children", []):
            walk(c, m, ref)

    for i in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(i, np.eye(4), None)
    return found


def read_glb(path):
    """{reference, or "board": (points in mm, triangles)} in KiCad's frame."""
    import numpy as np
    found, out = {}, {}
    for ref, points, _, tris, _ in pieces(path):
        found.setdefault(ref, []).append((points, tris))
    for ref, parts in found.items():
        start = np.cumsum([0] + [len(v) for v, _ in parts])
        out[ref] = np.vstack([v for v, _ in parts]), np.vstack([t + s for (_, t), s in zip(parts, start)])
    return out


def solid(points, tris):
    """The component as a manifold. A mesh that is not closed is replaced by the hulls of its pieces, which can only be larger."""
    import manifold3d
    import numpy as np
    grid, index = np.unique(np.round(points / 1e-4).astype(np.int64), axis=0, return_inverse=True)
    tris = index.reshape(-1)[tris]
    mesh = manifold3d.Mesh(vert_properties=(grid * 1e-4).astype(np.float32), tri_verts=tris.astype(np.uint32))
    mesh.merge()
    s = manifold3d.Manifold(mesh)
    if s.status() == manifold3d.Error.NoError and s.volume() > 0:
        return s, True
    root = np.arange(len(grid))
    while True:                                                 # label the pieces that hang together
        low = root[tris].min(1)
        new = root.copy()
        np.minimum.at(new, tris.reshape(-1), np.repeat(low, 3))
        if (new == root).all():
            break
        root = new
    hulls = [manifold3d.Manifold.hull_points((grid[root == r] * 1e-4).astype(np.float32)) for r in np.unique(root[tris])]
    return manifold3d.Manifold.batch_boolean([h for h in hulls if h.volume() > 0], manifold3d.OpType.Add), False


class Place:
    """Where a board is in its part studio: from the model's simplified board to the KiCad file's frame."""

    def __init__(self, name, simple):
        import numpy as np
        origin, ex, ey, ez = boards.BOARDS[name][4:]
        flip = np.array([1, -1, 1])                             # the boards' places are written with f = -y
        self.axes = np.array([ex, ey, ez]) * flip               # rows: the board's x, y and top side, in the studio
        self.origin = np.array(origin, float) * flip
        self.iface = json.loads((boards.OUT / f"{name}_interface.json").read_text())
        pts = (np.asarray(simple.to_mesh().vert_properties)[:, :3] - self.origin) @ self.axes.T
        self.low, self.high = pts.min(0), pts.max(0)
        self.name = name

    def fix(self, body):
        """Lay the KiCad board over the simplified one: the centre of the outline and the middle of the thickness."""
        import numpy as np
        lo, hi = body.min(0), body.max(0)
        size, want = hi - lo, self.high - self.low
        if abs(size[:2] - want[:2]).max() > 0.02 or not 0 <= want[2] - size[2] < 0.15:      # KiCad's body is the laminate without its copper
            sys.exit(f"{self.name}: the board is {size.round(2)} mm, the model has {want.round(2)}")
        middle, target = (lo + hi) / 2, (self.low + self.high) / 2
        turn = np.array([1, -1, 1])                             # KiCad's y points down the board
        # studio point = origin + axes' * (target + turn * (p - middle))
        self.matrix = np.c_[self.axes.T * turn, self.origin + self.axes.T @ (target - turn * middle)]
        self.middle = middle

    def __call__(self, points):
        return points @ self.matrix[:, :3].T + self.matrix[:, 3]


def around(name, got):
    """Every part of the goggle near a board, in the frame of the board's studio: [(which place, [(part, solid)])]."""
    key, v = boards.BOARDS[name][1], layout.evaluate()
    if key == "camera":
        return [(side, got["camera"] + [(n, s.translate((k * v["cam_x"], 0, -v["cam_z"]))) for n, s in got["head"]]) for side, k in (("left", -1), ("right", 1))]
    if key == "head":
        return [("", got["head"] + [(n, s.translate((k * v["cam_x"], 0, v["cam_z"]))) for k in (1, -1) for n, s in got["camera"]])]
    if key == "pod":
        cables = [(n, s) for n, s in got["head"] if n.startswith("Pod ")]
        return [(side, got["pod"] + [(n, s.translate((k * v["ipd"] / 2, 0, 0))) for n, s in cables if s.bounding_box()[0] * -k > 0]) for side, k in (("left", -1), ("right", 1))]
    return [("", got[key])]


def load(names, folder=None):
    """What the commands need: the session, the tabs, the boards' meshes, the goggle's solids and where each board goes.
    KiCad's 3D files stay in folder as <board>/<board>.glb, if one is given."""
    from concurrent.futures import ThreadPoolExecutor
    call = calls.session()
    files = layouts(names)
    els = model.elements(call)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(8) as pool:
        glb = {b: pathlib.Path(folder or tmp) / b / f"{b}.glb" for b in files}
        for p in glb.values():
            p.parent.mkdir()
        jobs = {k: pool.submit(model.solids, call, els, k) for k in {k for b in files for k in SIDES[boards.BOARDS[b][1]]}}
        missing = {b: pool.submit(export, "glb", f, glb[b]) for b, f in files.items()}
        got, missing = {k: j.result() for k, j in jobs.items()}, {b: j.result() for b, j in missing.items()}
        meshes = {b: read_glb(p) for b, p in glb.items()}
    at = {}
    for name, parts in meshes.items():
        at[name] = Place(name, next(s for n, s in got[boards.BOARDS[name][1]] if n == boards.BOARDS[name][2]))
        at[name].fix(parts["board"][0])
    return call, els, files, meshes, missing, got, at


def check(*names):
    call, els, files, meshes, missing, got, at = load(names)
    number = {k: {p["name"]: p.get("partNumber") for p in call("GET", f"/parts{model.BASE}/e/{els[model.STUDIOS[k][0]]}")} for k in {boards.BOARDS[b][1] for b in files}}
    bad = 0
    for name, parts in meshes.items():
        letter, key, _, own = boards.BOARDS[name][:4]
        made = {ref: solid(at[name](p), t) for ref, (p, t) in parts.items() if ref not in KEPT[name]}
        hulls = sorted(r for r, (_, closed) in made.items() if not closed)
        print(f"\n{letter}  {name}: {len(made) - 1} components" + (f", {', '.join(hulls)} as hulls" if hulls else "") + (f"; no 3D model: {', '.join(missing[name])}" if missing[name] else ""))
        near = {}
        for side, goggle in around(name, got):
            for part, s in goggle:
                if number[key].get(part) == own:                # the simplified board and its blocks
                    continue
                b = s.bounding_box()
                for ref, (c, _) in made.items():
                    d = c.bounding_box()
                    if any(d[i] > b[i + 3] + 0.5 or d[i + 3] < b[i] - 0.5 for i in range(3)):
                        continue
                    if any(fnmatch.fnmatch(ref, r) and fnmatch.fnmatch(part, p) for r, p, _ in MEANT[name]):
                        continue
                    overlap = c ^ s
                    if overlap.volume() > 0.02:
                        bad += 1
                        o = [round(x, 1) for x in overlap.bounding_box()]
                        print(f"  OVERLAP {side} {ref} / {part}: {overlap.volume():.2f} mm3, {o[3] - o[0]:.1f} x {o[4] - o[1]:.1f} x {o[5] - o[2]:.1f} mm at x {o[0]}, {-o[4]:.1f} ahead, z {o[2]}")
                    elif ref != "board":
                        gap = c.min_gap(s, 0.5)
                        if gap < min(near.get((ref, part), 9), 0.5):
                            near[ref, part] = gap
        for (ref, part), gap in sorted(near.items(), key=lambda q: q[1])[:8]:
            print(f"  {gap:.2f} mm from {ref} to {part}")
    print(f"\n{bad} overlaps")
    sys.exit(1 if bad else 0)


def edges(*names):
    """The room that the goggle leaves outside each straight edge of a board, felt in steps of 1 mm with a tongue as thick as the board and
    REACH long. Places are counted from the outline's upper left corner, seen from the board's front."""
    import manifold3d
    import numpy as np
    call = calls.session()
    els = model.elements(call)
    names = names or list(boards.BOARDS)
    got = {k: model.solids(call, els, k) for k in {k for b in names for k in SIDES[boards.BOARDS[b][1]]}}
    number = {k: {p["name"]: p.get("partNumber") for p in call("GET", f"/parts{model.BASE}/e/{els[model.STUDIOS[k][0]]}")} for k in {boards.BOARDS[b][1] for b in names}}
    path = boards.OUT / "edges.json"
    out = json.loads(path.read_text())["boards"] if path.exists() else {}
    for name in names:
        letter, key, title, own = boards.BOARDS[name][:4]
        simple = next(s for n, s in got[key] if n == title)
        p = Place(name, simple)
        low, high = p.low, p.high
        flat = simple.transform(np.c_[p.axes, -p.axes @ p.origin]).slice((low[2] + high[2]) / 2).simplify(0.002)
        ring = max(flat.to_polygons(), key=lambda r: np.ptp(r, 0).prod())
        following = np.roll(ring, -1, 0)
        way = np.sign((ring[:, 0] * following[:, 1] - ring[:, 1] * following[:, 0]).sum())         # which way round it is given
        near = [(n, s) for _, goggle in around(name, got) for n, s in goggle if number[key].get(n) != own]
        rows = []
        for a, b in zip(ring, following):
            length = np.linalg.norm(b - a)
            if length < 2:                                      # a piece of a round corner
                continue
            along, outward = (b - a) / length, np.array([(b - a)[1], (a - b)[0]]) / length * way
            for i in range(steps := int(length)):
                c = a + (b - a) * (i + 0.5) / steps
                tongue = [[*(c + along * k + outward * r), z] for k in (-0.5, 0.5) for r in (0.02, REACH) for z in (low[2] + 0.05, high[2] - 0.05)]
                feeler = manifold3d.Manifold.hull_points((p.origin + np.array(tongue) @ p.axes).astype(np.float32))
                room, what, box = REACH, None, feeler.bounding_box()
                for part, s in near:
                    q = s.bounding_box()
                    if any(q[k] > box[k + 3] or q[k + 3] < box[k] for k in range(3)) or (hit := feeler ^ s).volume() < 1e-4:
                        continue
                    there = (np.asarray(hit.to_mesh().vert_properties)[:, :3] - p.origin) @ p.axes.T
                    if (first := ((there[:, :2] - c) @ outward).min()) < room:
                        room, what = first, part
                ends = [[round(float(x), 1) + 0.0 for x in (q[0] - low[0], high[1] - q[1])] for q in (c - along * length / steps / 2, c + along * length / steps / 2)]
                if rows and rows[-1]["part"] == what and abs(rows[-1]["room"] - room) < 0.02 and rows[-1]["to"] == ends[0]:
                    rows[-1]["to"] = ends[1]
                else:
                    rows.append({"from": ends[0], "to": ends[1], "room": round(float(room), 2), "part": what})
        out[name] = {"version": p.iface["onshape"]["version"], "size": [round(float(x), 1) for x in (high - low)[:2]], "edges": rows}
        print(f"\n{letter}  {name}")
        for r in rows:
            print(f"  {r['from'][0]:5.1f},{r['from'][1]:5.1f} to {r['to'][0]:5.1f},{r['to'][1]:5.1f}: " + (f"{r['room']:.2f} mm to {r['part']}" if r["part"] else f"more than {REACH:.0f} mm"))
    lines = ",\n".join(f'  "{b}": {{"version": "{d["version"]}", "size": {d["size"]}, "edges": [\n    ' + ",\n    ".join(json.dumps(r) for r in d["edges"]) + "]}" for b, d in sorted(out.items()))
    path.write_text('{"about": "Room outside each board\'s edges in the goggle, mm. Made by fit.py edges, for hw/tools/tabs.py", "reach": %.1f, "boards": {\n%s\n}}\n' % (REACH, lines), newline="\n")
    print(f"\n{path.relative_to(ROOT)} written")


def bring_in(call, name, path):
    """Upload a STEP or OBJ file, in millimetres, as a part studio of its own; returns the tab's id."""
    title = name + path.suffix
    form = {"formatName": "", "encodedFilename": title, "unit": "millimeter", "translate": "true", "flattenAssemblies": "true", "storeInDocument": "true", "yAxisIsUp": "false",
            "importAppearances": "true", "allowFaultyParts": "true", "splitAssembliesIntoMultipleDocuments": "false"}
    with path.open("rb") as f:
        job = call.send(f"/translations{model.BASE}", form, {"file": (title, f, "application/octet-stream")})
    return call.finished(job)["resultElementIds"][0]


def place(*names):
    import numpy as np
    call, els, files, meshes, _, _, at = load(names)
    fs = f"/featurestudios{model.BASE}/e/{els[model.FS_TAB]}/featurespecs"
    namespace = next(s["namespace"] for s in call("GET", fs)["featureSpecs"] if s["featureType"] == "kicadBoard")
    text = lambda k, v: {"btType": "BTMParameterString-149", "parameterId": k, "value": v}
    units = {}
    for name, pcb in files.items():
        letter, key, title, number = boards.BOARDS[name][:4]
        tab, unit = f"Board {letter}{model.KICAD}", model.STUDIOS[key][0]
        with tempfile.TemporaryDirectory() as tmp:
            step = pathlib.Path(tmp) / f"{name}.step"
            refs = sorted(r for r in meshes[name] if r != "board" and r not in KEPT[name])
            x, y, z = at[name].middle                           # the board's centre becomes the studio's origin
            export("step", pcb, step, "--user-origin", f"{x:.4f}x{y:.4f}mm", *(["--component-filter", ",".join(refs)] if KEPT[name] else []))
            if tab in els:                                      # the board as it was before
                call("DELETE", f"/elements{model.BASE}/e/{els.pop(tab)}")
            els[tab] = bring_in(call, tab, step)
        r = call("POST", f"/partstudios{model.BASE}/e/{els[tab]}/features", {"btType": "BTFeatureDefinitionCall-1406", "feature": {
            "btType": "BTMFeature-134", "featureType": "kicadBoard", "name": "One part", "namespace": namespace, "parameters": [text("partNo", number), text("title", title)]}})
        one = [p for p in call("GET", f"/parts{model.BASE}/e/{els[tab]}?includeCompositeParts=true") if p["bodyType"] == "composite"]
        print(f"{r['featureState']['featureStatus']:8} {tab}: {len(refs)} components, {len(one)} part")
        m = at[name].matrix
        turn = m[:, :3] * [1, -1, 1]                            # the STEP file's y points up the board
        shift = (m[:, 3] + m[:, :3] @ [x, y, 0]) / 1000
        tab_a = f"/assemblies{model.BASE}/e/{els[f'{unit} assembly']}"
        call("POST", tab_a + "/transformedinstances", {"transformGroups": [{"transform": [*np.c_[turn, shift].reshape(-1), 0, 0, 0, 1], "instances": [
            {"documentId": layout.DOC, "elementId": els[tab], "isAssembly": False, "isWholePartStudio": False, "partId": one[0]["partId"]}]}]})
        units[unit] = None
    sys.exit(1 if sum(model.unit(call, els, unit)[2] for unit in units) else 0)            # takes the simplified boards out and groups the rest again


if __name__ == "__main__":
    {"check": check, "place": place, "edges": edges}[sys.argv[1]](*sys.argv[2:])

#!/usr/bin/env python3
"""The whole goggle as one 3D file, docs/viewer/goggle.glb: every part of the Onshape model by name and number, and the
KiCad boards with every component on them.

    python3 mechanical/onshape/export.py               # parts from Onshape, boards from hw/
    python3 mechanical/onshape/export.py --values      # after other values or part numbers on a board, or another row in bom/goggle-parts.csv,
                                                       # and nothing else. No Onshape needed
    python3 mechanical/onshape/export.py --copper      # the same after new tracks, when every part is where it was. Needs KiCad, no Onshape
    python3 mechanical/onshape/export.py --check       # is the file about the boards and the parts as they are now? No Onshape needed

The viewer in docs/viewer/ and the exploded views and animations of mechanical/views/ are drawn from this file, so they need
neither Onshape nor KiCad. The boards are placed by fit.py, which stops when an outline does not match the model. Each board's faces carry a
picture of its real copper, solder mask and print, made by KiCad without the components. Flexes are drawn folded, with the
picture of the flat flex laid along the fold.

Another resistor or capacitor on the same pads can't be seen, only its value and its part number stand in the file. So --values writes those
into the file as it is, and who sells a part, the only thing it takes from the shopping list. --copper also puts new pictures of the bare board on its faces. Both take the board that the file was made from out
of git's history, and stop when more than that has changed.

Needs Onshape access, KiCad 10 (kicad-cli, or the command in KICAD_CLI), manifold3d, numpy and Pillow; --copper all but the first, --values only git.
"""
import csv
import hashlib
import json
import pathlib
import re
import struct
import sys

import boards
import layout
import model

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/viewer/goggle.glb"
CHORD, ANGLE = 0.015, 0.12                          # mm and rad: how closely the triangles follow a curved face
SHOP = "bom/goggle-parts.csv"
SOURCES = ["mechanical/onshape/goggle.fs", "mechanical/onshape/layout.py", SHOP]
BESIDES = ["camera-flex", "thermal-flex", "led-boards"]        # drawn by the model, with pictures of their copper from KiCad


def digest(path, raw=None):
    return hashlib.sha256((raw or (ROOT / path).read_bytes()).replace(b"\r\n", b"\n")).hexdigest()


def sources():
    """What the file is made from, with a checksum of each: the model's scripts, the boards, and our own 3D models on them."""
    found = set(SOURCES)
    for pcb in sorted((ROOT / "hw").glob("*/*.kicad_pcb")):
        if pcb.parent.name in {*boards.BOARDS, *BESIDES}:
            found.add(pcb.relative_to(ROOT).as_posix())
            found |= {f"hw/lib/3d_models/{m}" for m in re.findall(r'/lib/3d_models/([^"]+)"', pcb.read_text(encoding="utf-8"))}
    return {p: digest(p) for p in sorted(found)}


def sellers():
    """Who sells each part number, by the shopping list. Nothing else of that list stands in the file, neither prices nor links."""
    return {r["part"]: r["from"] for r in csv.DictReader((ROOT / SHOP).open(encoding="utf-8"))}


# ---------------------------------------------------------------- glTF
class Glb:
    """A small writer: meshes with places, normals, picture coordinates and colours, in metres with y up as glTF wants it."""

    def __init__(self):
        self.doc = {"asset": {"version": "2.0", "generator": "fusion_nods export.py"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [],
                    "accessors": [], "bufferViews": [], "buffers": [], "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"]}
        self.data, self.known = bytearray(), {}

    def view(self, raw, target=None):
        while len(self.data) % 4:
            self.data.append(0)
        v = {"buffer": 0, "byteOffset": len(self.data), "byteLength": len(raw)}
        if target:
            v["target"] = target
        self.data += raw
        self.doc["bufferViews"].append(v)
        return len(self.doc["bufferViews"]) - 1

    def accessor(self, array, kind, component, target, normalized=False):
        a = {"bufferView": self.view(array.tobytes(), target), "componentType": component, "count": len(array), "type": kind}
        if normalized:
            a["normalized"] = True
        if kind == "VEC3" and component == 5126:
            a["min"], a["max"] = array.min(0).tolist(), array.max(0).tolist()
        self.doc["accessors"].append(a)
        return len(self.doc["accessors"]) - 1

    def material(self, colour, metal=0.0, rough=0.6, texture=None):
        key = (tuple(round(c, 4) for c in colour), metal, rough, texture)
        if key not in self.known:
            linear = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in colour[:3]] + [colour[3]]
            m = {"pbrMetallicRoughness": {"baseColorFactor": linear, "metallicFactor": metal, "roughnessFactor": rough}}
            if colour[3] < 1:
                m["alphaMode"] = "BLEND"
            if texture is not None:
                m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": texture}
            self.doc["materials"].append(m)
            self.known[key] = len(self.doc["materials"]) - 1
        return self.known[key]

    def texture(self, name, jpeg):
        self.doc.setdefault("images", []).append({"name": name, "bufferView": self.view(jpeg), "mimeType": "image/jpeg"})
        self.doc.setdefault("samplers", [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}])
        self.doc.setdefault("textures", []).append({"source": len(self.doc["images"]) - 1, "sampler": 0})
        return len(self.doc["textures"]) - 1

    def mesh(self, name, pieces):
        """pieces: (points in mm, x left, y back, z up; normals; triangles; material; picture coordinates or None)."""
        import numpy as np
        prims = []
        for pts, nor, tri, mat, uv in pieces:
            p = np.c_[pts[:, 0], pts[:, 2], -pts[:, 1]].astype(np.float32) / 1000      # Onshape's z up to glTF's y up
            n = np.c_[nor[:, 0], nor[:, 2], -nor[:, 1], np.zeros(len(nor))]
            attr = {"POSITION": self.accessor(p, "VEC3", 5126, 34962), "NORMAL": None}
            view = self.view(np.round(n * 127).astype(np.int8).tobytes(), 34962)
            self.doc["bufferViews"][view]["byteStride"] = 4
            self.doc["accessors"].append({"bufferView": view, "componentType": 5120, "count": len(n), "type": "VEC3", "normalized": True})
            attr["NORMAL"] = len(self.doc["accessors"]) - 1
            if uv is not None:
                attr["TEXCOORD_0"] = self.accessor(uv.astype(np.float32), "VEC2", 5126, 34962)
            small = len(p) < 65536
            prims.append({"attributes": attr, "indices": self.accessor(tri.reshape(-1).astype(np.uint16 if small else np.uint32), "SCALAR", 5123 if small else 5125, 34963), "material": mat})
        self.doc["meshes"].append({"name": name, "primitives": prims})
        return len(self.doc["meshes"]) - 1

    def node(self, name, parent=None, mesh=None, extras=None, move=None, about=False):
        """about: turned round, to look backwards."""
        n = {"name": name}
        if mesh is not None:
            n["mesh"] = mesh
        if extras:
            n["extras"] = extras
        if move:
            n["translation"] = [move[0] / 1000, move[2] / 1000, -move[1] / 1000]
        if about:
            n["rotation"] = [0, 1, 0, 0]
        self.doc["nodes"].append(n)
        i = len(self.doc["nodes"]) - 1
        if parent is None:
            self.doc["scenes"][0]["nodes"].append(i)
        else:
            self.doc["nodes"][parent].setdefault("children", []).append(i)
        return i

    def save(self, path):
        while len(self.data) % 4:
            self.data.append(0)
        self.doc["buffers"] = [{"byteLength": len(self.data)}]
        write(path, self.doc, bytes(self.data))


def write(path, doc, data):
    text = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(data)) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(data), b"BIN\0") + data)


def read(path):
    """What write() wrote: (doc, data)."""
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    return json.loads(raw[20:20 + n]), raw[28 + n:]


def exchange(doc, data, new):
    """The file's data with other bytes in some of its views. new: {number of the view: bytes}."""
    out = bytearray()
    for i, v in enumerate(doc["bufferViews"]):
        raw = new.get(i, data[v["byteOffset"]:v["byteOffset"] + v["byteLength"]])
        out += bytes(-len(out) % 4)
        v["byteOffset"], v["byteLength"] = len(out), len(raw)
        out += raw
    out += bytes(-len(out) % 4)
    doc["buffers"] = [{"byteLength": len(out)}]
    return bytes(out)


# ---------------------------------------------------------------- parts from Onshape
def weld(pts, nor, uv=None):
    """The same corners once: (points, normals, uv, triangles)."""
    import numpy as np
    key = np.c_[np.round(pts / 1e-4), np.round(nor * 100)] if uv is None else np.c_[np.round(pts / 1e-4), np.round(nor * 100), np.round(uv * 1e5)]
    _, first, index = np.unique(key.astype(np.int64), axis=0, return_index=True, return_inverse=True)
    return pts[first], nor[first], None if uv is None else uv[first], index.reshape(-1, 3)


def studio(call, els, key):
    """[(part data from Onshape, corners, normals)] of one part studio, three corners for each triangle."""
    import numpy as np
    eid = els[model.STUDIOS[key][0]]
    data = {p["partId"]: p for p in call("GET", f"/parts{model.BASE}/e/{eid}")}
    got = call("GET", f"/partstudios{model.BASE}/e/{eid}/tessellatedfaces?chordTolerance={CHORD}&angleTolerance={ANGLE}&outputVertexNormals=true")["bodies"]
    out = []
    for b in got:
        facets = [t for f in b["faces"] for t in f["facets"]]
        xyz = lambda p: (p["x"], p["y"], p["z"])
        pts = np.array([xyz(p) for t in facets for p in t["vertices"]]) * 1000
        nor = np.array([xyz(p) for t in facets for p in (t["normals"] or [t["normal"]] * 3)])
        out.append((data[b["id"]], pts, nor))
    return out


def unroll(pts, nor):
    """A folded sheet laid flat: for each triangle its corners in the plane, or NaN for the edges of the sheet.

    Starts at the largest triangle and rolls over every edge that two triangles share, on each of the sheet's two faces.
    Returns the places and the face (0 or 1) of each triangle.
    """
    import numpy as np
    tri = pts.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(n, axis=1)
    n /= np.maximum(area, 1e-12)[:, None]
    ids = np.unique(np.round(pts / 1e-3 + 0.25).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1, 3)     # the quarter: the model has steps of half a micrometre
    edges = {}
    for t, (a, b, c) in enumerate(ids):
        for i, j in ((a, b), (b, c), (c, a)):
            edges.setdefault((min(i, j), max(i, j)), []).append(t)
    flat, face = np.full((len(tri), 3, 2), np.nan), np.full(len(tri), -1)
    side = np.abs(nor.reshape(-1, 3, 3).mean(1)[:, 0]) > 0.5              # the sheet's own edges look along x, or are its two ends
    order = np.argsort(-area)
    for k in (0, 1):
        seed = next(t for t in order if face[t] < 0 and not side[t] and (k == 0 or n[t] @ n[order[0]] < -0.9))
        p = tri[seed]
        u = np.array([1.0, 0, 0])                                         # the fold lines run along x
        v = np.cross(n[seed], u)
        flat[seed], face[seed] = np.c_[p @ u, p @ v], k
        todo = [seed]
        while todo:
            t = todo.pop()
            for i in range(3):
                a, b = ids[t][i], ids[t][(i + 1) % 3]
                for s in edges[min(a, b), max(a, b)]:
                    if face[s] >= 0 or side[s] or n[s] @ n[t] < 0.75:
                        continue
                    ja, jb = list(ids[s]).index(a), list(ids[s]).index(b)
                    jc = 3 - ja - jb
                    A, B = flat[t][i], flat[t][(i + 1) % 3]
                    e = (tri[s][jb] - tri[s][ja])
                    length = np.linalg.norm(e)
                    if length < 1e-6:
                        continue
                    along = (tri[s][jc] - tri[s][ja]) @ e / length
                    off = np.linalg.norm(tri[s][jc] - tri[s][ja] - along * e / length)
                    d = (B - A) / np.linalg.norm(B - A)
                    turn = np.array([d[1], -d[0]])                        # away from the triangle it came from
                    third = flat[t][(i + 2) % 3]
                    if (third - A) @ turn > 0:
                        turn = -turn
                    flat[s][ja], flat[s][jb], flat[s][jc] = A, B, A + d * along + turn * off
                    face[s] = k
                    todo.append(s)
    return flat, face


# ---------------------------------------------------------------- boards from KiCad
def bare(text):
    """A board file without the 3D models of its components."""
    out, at = [], 0
    while (i := text.find("(model ", at)) >= 0:
        out.append(text[at:i])
        depth, k, quoted = 0, i, False
        while True:
            c = text[k]
            if c == '"' and text[k - 1] != "\\":
                quoted = not quoted
            elif not quoted:
                depth += (c == "(") - (c == ")")
            k += 1
            if depth == 0:
                break
        at = k
    return "".join(out) + text[at:]


def skin(name, side, tmp):
    """A picture of one side of the bare board, cut to its outline, as JPEG. Seen from that side, so the bottom one is mirrored.
    Drawing takes a while, so pictures are kept in the system's temporary folder until the board changes."""
    import subprocess
    import tempfile
    import fit
    import numpy as np
    from PIL import Image
    kept = pathlib.Path(tempfile.gettempdir()) / "goggle-skins" / f"{digest(f'hw/{name}/{name}.kicad_pcb')[:16]}-{side}.jpg"
    if kept.exists():
        return kept.read_bytes()
    kept.parent.mkdir(exist_ok=True)
    folder = tmp / f"{name}-{side}"
    folder.mkdir()
    (folder / "bare.kicad_pcb").write_text(bare((ROOT / f"hw/{name}/{name}.kicad_pcb").read_text(encoding="utf-8")), encoding="utf-8")
    (folder / "bare.kicad_pro").write_bytes((ROOT / f"hw/{name}/{name}.kicad_pro").read_bytes())       # the texts in the print come from here
    r = subprocess.run([*fit.KICAD, "pcb", "render", "--side", side, "--quality", "basic", "--use-board-stackup-colors", "--background", "transparent", "-w", "3200", "-h", "3200",
                        "--zoom", "1", "-o", str(folder / "bare.png"), str(folder / "bare.kicad_pcb")], capture_output=True, text=True, cwd=folder)
    if not (folder / "bare.png").exists():
        sys.exit(f"{name}: {r.stdout}{r.stderr}")
    im = Image.open(folder / "bare.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 * (a > 127)).getbbox())
    solid = np.asarray(im)[np.asarray(im)[..., 3] > 250][:, :3]
    page = Image.new("RGBA", im.size, (*np.median(solid, axis=0).astype(int), 255))        # outside the outline: the mask's colour
    page.alpha_composite(im)
    page.thumbnail((2400, 2400), Image.LANCZOS)
    page.convert("RGB").save(kept, "JPEG", quality=84)
    return kept.read_bytes()


def values(name):
    """{reference: [value, part number]} from the board file."""
    out = {}
    for block in re.split(r"\n\t\(footprint ", (ROOT / f"hw/{name}/{name}.kicad_pcb").read_text(encoding="utf-8"))[1:]:
        p = dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', block))
        out[p.get("Reference", "")] = [p.get("Value", ""), p.get("MPN", "")]
    return out


def face_uv(points, low, high, side):
    """Picture coordinates on a board's top or bottom, in KiCad's frame."""
    import numpy as np
    u, v = ((points[:, :2] - low[:2]) / (high[:2] - low[:2])).T
    return np.c_[u if side == "top" else 1 - u, v]


def turn(tri, pts, nor):
    """Triangles going round the way their normals say."""
    import numpy as np
    a, b, c = (pts[tri[:, i]] for i in range(3))
    back = np.einsum("ij,ij->i", np.cross(b - a, c - a), nor[tri].mean(1)) < 0
    tri = tri.copy()
    tri[back] = tri[back][:, ::-1]
    return tri


def corner_normals(pts, tri, nor):
    """KiCad's normals, or those of the triangles where it gives none."""
    import numpy as np
    if np.abs(nor).max() > 0:
        return pts, nor, tri
    p = pts[tri].reshape(-1, 3)
    n = np.cross(p[1::3] - p[::3], p[2::3] - p[::3])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    return p, np.repeat(n, 3, 0), np.arange(len(p)).reshape(-1, 3)


def contacts(name, ref):
    """{contact number: (x, y)} of one connector in a board file."""
    import math
    stack = [[]]
    for m in re.finditer(r'\(|\)|"((?:[^"\\]|\\.)*)"|[^\s()]+', (ROOT / f"hw/{name}/{name}.kicad_pcb").read_text(encoding="utf-8")):
        if m[0] == "(":
            stack.append([])
        elif m[0] == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(m[0] if m[1] is None else m[1])
    of = lambda item, word: next(x for x in item if isinstance(x, list) and x[0] == word)
    for f in stack[0][0]:
        if f[0] == "footprint" and any(x[:3] == ["property", "Reference", ref] for x in f if isinstance(x, list)):
            x, y, *more = (float(v) for v in of(f, "at")[1:])
            c, s = (g(math.radians(more[0] if more else 0)) for g in (math.cos, math.sin))
            out = {}
            for pad in (p for p in f if isinstance(p, list) and p[0] == "pad" and p[1].isdigit()):
                dx, dy = (float(v) for v in of(pad, "at")[1:3])
                out[int(pad[1])] = (x + dx * c + dy * s, y - dx * s + dy * c)
            return out
    sys.exit(f"{name} has no {ref}")


# ---------------------------------------------------------------- everything together
# folded flexes: part of the model, its KiCad board, and for each of its ends the connector it sits in, on the wearer's left, in the middle or on the right
FLEXES = {
    "Camera flex": ("camera-flex", {"left": {"J1": ("sensor-board", "J1"), "J2": ("main-board", "J6")}, "right": {"J1": ("sensor-board", "J1"), "J2": ("main-board", "J7")}}),
    "Board C, thermal flex": ("thermal-flex", {"middle": {"J2": ("main-board", "J8")}}),
}
# metal-core light boards: part of the model and which of the three outlines in led-boards.kicad_pcb it is, from the left
LIGHTS = {"Flood light board, metal core": 0, "Spot light board, metal core": 2}
LOOK = {"Aluminium 6061-T6": (0.55, 0.42), "Aluminium 7075-T651": (0.55, 0.42), "Steel": (0.9, 0.35), "Stainless steel": (0.9, 0.35)}              # metal and roughness by material


def flex_uv(board, pts, nor, size, ends):
    """Lays the picture of a flat flex along the folded one. Tries the four ways a flex can lie and takes the one that brings its contacts
    to the pads of its connectors; stops if none does within 0.1 mm across the flex. Returns picture coordinates, and for each triangle
    0 = no picture, 1 = the side with the contacts, 2 = the back."""
    import itertools
    import numpy as np
    flat, face = unroll(pts, nor)
    (x0, y0), (x1, y1) = size
    tri = pts.reshape(-1, 3, 3)
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-12)[:, None]
    best = None
    for sx, sv, top in itertools.product((1, -1), (1, -1), (0, 1)):
        uv = np.full((len(tri), 3, 2), np.nan)
        for k in (0, 1):
            here = face == k
            x, v = tri[here][..., 0], flat[here][..., 1]
            along = -tri[here][..., 1] - tri[here][..., 2]                       # both flexes only ever run forward and down
            v = v * np.sign(((v - v.mean()) * (along - along.mean())).sum())
            t = (v - v.min()) / (v.max() - v.min())
            uv[here] = np.stack([(x0 + x1) / 2 + sx * (x - (x.min() + x.max()) / 2), y0 + (y1 - y0) * (t if sv > 0 else 1 - t)], -1)
        # a flex is not a mirror image: seen on the contact side, x to the right and y down turn the way they do in KiCad
        a, b = uv[face == top][:, 1] - uv[face == top][:, 0], uv[face == top][:, 2] - uv[face == top][:, 0]
        winding = np.sign(np.einsum("ij,ij->i", normal[face == top], nor.reshape(-1, 3, 3).mean(1)[face == top]))
        if np.median((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) * winding) > 0:                                                    # y points down, so a true copy turns the other way
            continue
        worst = 0
        for end, pads in ends.items():
            for n, (px, py) in contacts(board, end).items():
                p = np.array([px, py])
                q = uv[face == top]
                d0, d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0], p - q[:, 0]
                det = d0[:, 0] * d1[:, 1] - d0[:, 1] * d1[:, 0]
                det[abs(det) < 1e-9] = np.nan
                s, r = (d2[:, 0] * d1[:, 1] - d2[:, 1] * d1[:, 0]) / det, (d0[:, 0] * d2[:, 1] - d0[:, 1] * d2[:, 0]) / det
                hit = np.nanargmin(np.maximum.reduce([-s, -r, s + r - 1, np.zeros(len(s))]) + np.isnan(s) * 9)
                c = tri[face == top][hit]
                at = c[0] + s[hit] * (c[1] - c[0]) + r[hit] * (c[2] - c[0])
                want, toward = pads[n]
                worst = max(worst, abs(at[0] - want[0]))
                if nor.reshape(-1, 3, 3).mean(1)[face == top][hit] @ toward < 0.9:
                    worst = max(worst, 9)                              # the contacts look away from the board
        if best is None or worst < best[0]:
            best = worst, uv, np.where(face < 0, 0, np.where(face == top, 1, 2))
    if best is None or best[0] > 0.1:
        sys.exit(f"{board}: no way to lay it brings its contacts to the connectors" + (f" ({best[0]:.2f} mm off)" if best else ""))
    print(f"  {board}: every contact within {best[0]:.3f} mm of the pad of the same number")
    uv = best[1].reshape(-1, 2)
    side = np.repeat(best[2], 3)
    out = (uv - [x0, y0]) / [x1 - x0, y1 - y0]
    out[side == 2, 0] = 1 - out[side == 2, 0]
    return out, best[2]


def main():
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    import fit
    import numpy as np
    v, before = layout.evaluate(), sources()
    glb = Glb()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        call, els, files, _, missing, _, at = fit.load([], tmp)
        with ThreadPoolExecutor(4) as pool:
            parts = dict(zip(model.STUDIOS, pool.map(lambda k: studio(call, els, k), model.STUDIOS)))
            sides = [(b, s) for b in [*files, *BESIDES] for s in ("top", "bottom")]
            skins = dict(zip(sides, pool.map(lambda q: skin(*q, tmp), sides)))
        solid = {b: fit.pieces(tmp / b / f"{b}.glb") for b in files}
        outline = {}
        for b in BESIDES:
            (tmp / b).mkdir()
            fit.export("glb", ROOT / f"hw/{b}/{b}.kicad_pcb", tmp / b / f"{b}.glb")
            body = np.vstack([p for ref, p, *_ in fit.pieces(tmp / b / f"{b}.glb") if ref == "board"])
            outline[b] = body.min(0)[:2], body.max(0)[:2]
    print("  drawn: " + ", ".join(f"{b} {len({r for r, *_ in s}) - 1} components" + (f" (no 3D model: {', '.join(missing[b])})" if missing[b] else "") for b, s in solid.items()))
    texture = {q: glb.texture(" ".join(q), j) for q, j in skins.items()}

    def pads(name, ref, move):
        """Where the pads of a connector are in the sensor head, and the way from a flex in it to the board."""
        m, bottom = at[name].matrix, name in ("main-board", "sensor-board")          # these connectors sit on the bottom
        toward = m[:, 2] if bottom else -m[:, 2]
        face = at[name].middle[2]
        return {n: (at[name](np.array([[x, y, face]]))[0] + move, toward) for n, (x, y) in contacts(name, ref).items()}

    def own(d, pts, nor, side):
        """A part of the model as one mesh, with a picture where it is a flex or a light board."""
        a = d.get("appearance") or {}
        colour = [a["color"][c] / 255 for c in ("red", "green", "blue")] + [a["opacity"] / 255] if a else [0.7, 0.7, 0.7, 1]
        look = LOOK.get((d.get("material") or {}).get("displayName"), (0.0, 0.6))
        plain = glb.material(colour, *look)
        white = lambda b, s: glb.material([1, 1, 1, 1], 0.0, 0.55, texture[b, s])
        name, tris, uv = d["name"], np.zeros(len(pts) // 3, int), np.zeros((len(pts), 2))
        if name in FLEXES:
            board, where = FLEXES[name]
            ends = {end: pads(b, ref, (0, 0, 0) if b == "main-board" else ((v["cam_x"] if side == "left" else -v["cam_x"]), 0, v["cam_z"])) for end, (b, ref) in where[side].items()}
            uv, tris = flex_uv(board, pts, nor, outline[board], ends)
        elif name in LIGHTS:
            board, k = "led-boards", LIGHTS[name]
            (x0, y0), (x1, y1) = outline[board]
            wide, tall = pts[:, 0].max() - pts[:, 0].min(), pts[:, 2].max() - pts[:, 2].min()
            left = x0 if k == 0 else x1 - wide                                          # seen from the front, KiCad's x is the wearer's left
            low = y0 if k == 0 else (y0 + y1) / 2 - tall / 2
            uv = np.c_[(left + pts[:, 0] - pts[:, 0].min() - x0) / (x1 - x0), (low + pts[:, 2].max() - pts[:, 2] - y0) / (y1 - y0)]
            tris = np.where(nor.reshape(-1, 3, 3).mean(1)[:, 1] < -0.9, 1, 0)
        out = []
        for kind in (0, 1, 2):
            keep = np.repeat(tris == kind, 3)
            if keep.any():
                p, n, u, i = weld(pts[keep], nor[keep], uv[keep] if kind else None)
                out.append((p, n, i, white(board, "top" if kind == 1 else "bottom") if kind else plain, u))
        return glb.mesh(name, out)

    def kicad(name, parent):
        """A board with its components as nodes of its own, each named by its reference."""
        m, known = at[name].matrix, values(name)
        low, high = (f(np.vstack([p for ref, p, *_ in solid[name] if ref == "board"]), 0) for f in (np.min, np.max))
        groups = {}
        for ref, p, n, i, (colour, metal, rough) in solid[name]:
            if ref in fit.KEPT[name]:
                continue
            p, n, i = corner_normals(p, i, n)
            q, u = at[name](p), n @ m[:, :3].T
            i = turn(i, q, u)
            if ref == "board":
                up = n[i].mean(1)[:, 2]
                for kind, pick in (("top", up > 0.9), ("bottom", up < -0.9), (None, abs(up) <= 0.9)):
                    if pick.any():
                        c = i[pick].reshape(-1)
                        mat = glb.material([1, 1, 1, 1], 0.0, 0.5, texture[name, kind]) if kind else glb.material([0.05, 0.20, 0.12, 1], 0.0, 0.7)
                        w = weld(q[c], u[c], face_uv(p[c], low, high, kind) if kind else None)
                        groups.setdefault(ref, []).append((w[0], w[1], w[3], mat, w[2]))
            else:
                srgb = [12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in colour[:3]] + [colour[3]]
                groups.setdefault(ref, []).append((q, u, i, glb.material(srgb, min(metal, 0.6), max(rough, 0.35)), None))
        for ref in groups:                                      # KiCad writes every face on its own: one piece for each colour instead
            by = {}
            for p, n, i, mat, uv in groups[ref]:
                by.setdefault((mat, uv is None), []).append((p, n, i, uv))
            merged = []
            for (mat, plain), rows in by.items():
                start = np.cumsum([0] + [len(p) for p, *_ in rows])
                merged.append((np.vstack([p for p, *_ in rows]), np.vstack([n for _, n, *_ in rows]), np.vstack([i + s for (_, _, i, _), s in zip(rows, start)]), mat,
                               None if plain else np.vstack([uv for *_, uv in rows])))
            groups[ref] = merged
        first = glb.node("board", parent, glb.mesh(f"{name} board", groups.pop("board")))
        for ref in sorted(groups):
            glb.node(ref, parent, glb.mesh(f"{name} {ref}", groups[ref]), {"value": known.get(ref, [""])[0], "mpn": known.get(ref, ["", ""])[1]})
        return first

    shop = sellers()
    real = {boards.BOARDS[b][3]: b for b in files}
    known, shared, count = {}, {}, 0

    def unit(title, key, side="", move=(0, 0, 0), about=False):
        nonlocal count
        node = glb.node(title, None, extras={"unit": key, "side": side}, move=move, about=about)
        for d, pts, nor in parts[key]:
            number = d.get("partNumber") or ""
            if number in real and boards.BOARDS[real[number]][1] == key:                # a simplified board: the real one follows
                continue
            here = side if key != "head" else ("left" if pts[:, 0].min() > 0 else "right" if pts[:, 0].max() < 0 else "middle")
            if (key, d["partId"]) not in known:
                known[key, d["partId"]] = own(d, pts, nor, here)
            glb.node(d["name"], node, known[key, d["partId"]], {"number": number, "material": (d.get("material") or {}).get("displayName", ""), "from": shop.get(number, "")})
            count += 1
        for b in files:
            if boards.BOARDS[b][1] == key:
                letter, _, name, number = boards.BOARDS[b][:4]
                top = glb.node(name, node, None, {"number": number, "board": b, "letter": letter, "material": "Printed circuit board, assembled", "from": shop.get(number, "")})
                if b not in shared:
                    first = len(glb.doc["nodes"])
                    kicad(b, top)
                    shared[b] = [glb.doc["nodes"][i] for i in range(first, len(glb.doc["nodes"]))]
                else:
                    for n in shared[b]:
                        glb.node(n["name"], top, n["mesh"], n.get("extras"))
                count += 1

    unit("Sensor head", "head")
    for side, s in (("left", 1), ("right", -1)):
        unit(f"Camera module, {side}", "camera", side, (s * v["cam_x"], 0, v["cam_z"]))
        unit(f"Display pod, {side}", "pod", side, (s * v["ipd"] / 2, 0, 0))
    unit("Battery pack", "pack", "", model.PACK_AT, True)
    glb.doc["extras"] = glb.doc["scenes"][0]["extras"] = {
        "what": "Fusion goggle, every part and every component. Units: metres; y up, the wearer's left is +x, forward is +z.",
        "made_from": before}
    if sources() != before:
        sys.exit("a board or a script has changed while its picture was taken: run export.py again")
    glb.save(OUT)
    tri = sum(glb.doc["accessors"][p["indices"]]["count"] for m in glb.doc["meshes"] for p in m["primitives"]) // 3
    print(f"  {OUT.relative_to(ROOT)}: {count} parts, {len(glb.doc['nodes'])} nodes, {tri:,} triangles, {OUT.stat().st_size / 1e6:.1f} MB")


def stale(doc):
    """[(path, its checksum in the file)] of all that has changed since the file was made."""
    then, now = doc["extras"]["made_from"], sources()
    return [(p, then.get(p)) for p in sorted({*then, *now}) if then.get(p) != now.get(p)]


def renew(copper):
    """--values and --copper: what is new on a board, into the file as it is."""
    import tempfile
    sys.path.insert(0, str(ROOT / "hw/tools"))
    import onlyvalues
    doc, data = read(OUT)
    changed, pictures = [], {}
    for path, then in stale(doc):
        if path == SHOP:
            shop, count = sellers(), 0
            for extras in (node["extras"] for node in doc["nodes"] if "from" in node.get("extras", {})):
                count += extras["from"] != shop.get(extras["number"], "")
                extras["from"] = shop.get(extras["number"], "")
            changed.append(f"{path} ({count})")
            for extras in (doc["extras"], doc["scenes"][0]["extras"]):
                extras["made_from"][path] = digest(path)
            continue
        if not path.endswith(".kicad_pcb") or then is None or not (ROOT / path).exists():
            sys.exit(f"{path} has changed: run export.py")
        why = onlyvalues.refused(path, lambda raw: digest(path, raw) == then, onlyvalues.shape if copper else onlyvalues.plain)
        if why:
            sys.exit(f"{path}: {why}: run export.py" + ("" if copper else ", with --copper if every part is where it was"))
        name, count = path.split("/")[1], 0
        known = values(name)
        for node in doc["nodes"]:
            if node.get("extras", {}).get("board") == name:
                for part in (doc["nodes"][i] for i in node["children"]):
                    if part["name"] in known and "value" in part.get("extras", {}):
                        new = dict(zip(("value", "mpn"), known[part["name"]]))
                        count += new != part["extras"]
                        part["extras"] = new
        if copper:
            with tempfile.TemporaryDirectory() as tmp:
                pictures |= {next(im["bufferView"] for im in doc["images"] if im["name"] == f"{name} {side}"): skin(name, side, pathlib.Path(tmp)) for side in ("top", "bottom")}
        changed.append(f"{name} ({count})")
        for extras in (doc["extras"], doc["scenes"][0]["extras"]):
            extras["made_from"][path] = digest(path)
    if changed:
        write(OUT, doc, exchange(doc, data, pictures))
    print(f"{OUT.relative_to(ROOT)}: " + (f"new {'pictures and ' if copper else ''}values written: {', '.join(changed)}" if changed else "up to date"))


def check():
    old = [p for p, _ in stale(read(OUT)[0])]
    print(f"{OUT.relative_to(ROOT)}: " + (f"older than {', '.join(old)}: run export.py" if old else "up to date"))
    sys.exit(1 if old else 0)


if __name__ == "__main__":
    if {*sys.argv[1:]} - {"--values", "--copper", "--check"}:
        sys.exit(__doc__)
    check() if "--check" in sys.argv else renew("--copper" in sys.argv) if {"--copper", "--values"} & {*sys.argv} else main()

#!/usr/bin/env python3
"""The model without Onshape: builds it from goggle.fs on this machine, and lets the other scripts work on that.

    python3 mechanical/onshape/local.py                       # build it, and compare the made parts with those that Onshape gave us (../parts)
    python3 mechanical/onshape/local.py model.py clash        # any script that only reads the model, with its arguments: its answers come from here
    python3 mechanical/onshape/local.py seal.py head 0.6
    python3 mechanical/onshape/local.py ../strength/vibration.py
    python3 mechanical/onshape/local.py --parts               # write our own STEP files over ../parts, for a try with strength.py or machining.py --keep

Onshape allows programs so many calls a year (see calls.py), and every try of a change took about 30 of them. Here a try costs none: featurescript.py turns goggle.fs into
Python, kernel.py does with Open CASCADE what Onshape's own library does there, and what the scripts want to know is laid down in kept/here as Onshape would have answered.
Everything is built anew when goggle.fs, layout.py, the lens, the shopping list or one of these three files has changed: about a minute.

What it can't do: boards from KiCad, assemblies, drawings of its own. And a few inner corners stay sharp here that Onshape can round. So a version of the model is made in
Onshape, and its files come from there; this is for finding out beforehand whether it will be right.

Needs OCP (pip install cadquery-ocp-novtk==7.9.3.1), manifold3d and numpy.
"""
import functools
import hashlib
import json
import os
import pathlib
import subprocess
import sys

import calls
import layout
import model

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = calls.KEPT / "here"
PARTS = ROOT / "mechanical/parts"
MESHES = ("?chordTolerance=0.03&angleTolerance=0.12", "?chordTolerance=0.015&angleTolerance=0.12&outputVertexNormals=true")       # model.py's and export.py's
CHORD, ANGLE = 0.015, 0.12                          # mm and rad: how closely the triangles follow a curved face


def stamp():
    """What the build depends on."""
    own = [(calls.KEPT.parent / f"{n}.py").read_text() for n in ("featurescript", "kernel", "local")]
    return hashlib.sha256(json.dumps([model.source(), layout.evaluate(), own]).encode()).hexdigest()


def build(key):
    """The bodies of one part studio, as kernel.py's."""
    import featurescript
    import kernel
    context = kernel.Context(layout.evaluate())
    _, feature, given = model.recipe(key)
    featurescript.run(model.source(), kernel)[feature](context, featurescript.Id((key,)), given)
    return context.bodies


def ready():
    """The answers for the model as it is now. Each part studio is built by a process of its own."""
    now, note = stamp(), HERE / "made-from.txt"
    if note.exists() and note.read_text() == now:
        return
    print("building the model ...", flush=True)
    HERE.mkdir(parents=True, exist_ok=True)
    for old in HERE.iterdir():
        old.unlink()
    every = [*model.STUDIOS, *model.OTHERS]
    jobs = [subprocess.Popen([sys.executable, __file__, "--studio", key]) for key in every]
    if any([job.wait() for job in jobs]):
        sys.exit("the model can't be built")
    calls.keep(HERE, f"/documents{model.BASE}/elements", [{"id": f"here-{key}", "name": model.recipe(key)[0]} for key in every])
    note.write_text(now)


def studio(key):
    """Build one part studio and lay down what the scripts ask Onshape about it: metres, kilograms, bodies by their numbers."""
    from OCP.BRepTools import BRepTools
    bodies, at = build(key), f"{model.BASE}/e/here-{key}"
    parts, masses, meshes = [], {}, []
    for i, b in enumerate(bodies):
        colour, stuff = b.props["APPEARANCE"], b.props["MATERIAL"]
        parts.append({"partId": f"P{i}", "name": b.props["NAME"], "partNumber": b.props["PART_NUMBER"], "bodyType": "solid", "material": {"displayName": stuff["name"]},
                      "appearance": {"color": {c: round(255 * v) for c, v in zip(("red", "green", "blue"), colour)}, "opacity": round(255 * colour[3])}})
        masses[f"P{i}"] = mass_of([(b.shape, stuff["density"])])
        meshes.append({"id": f"P{i}", "faces": faces(b.shape)})
        BRepTools.Write_s(b.shape, str(HERE / f"{key}-{i}.brep"))
    calls.keep(HERE, f"/parts{at}", parts)
    calls.keep(HERE, f"/partstudios{at}/massproperties?massAsGroup=false", {"bodies": masses})
    calls.keep(HERE, f"/partstudios{at}/massproperties?massAsGroup=true", {"bodies": {"-all-": mass_of([(b.shape, b.props["MATERIAL"]["density"]) for b in bodies])}})
    for mesh in MESHES:
        calls.keep(HERE, f"/partstudios{at}/tessellatedfaces{mesh}", {"bodies": meshes})
    print(f"  {model.recipe(key)[0].lower()}: {len(bodies)} parts", flush=True)


def mass_of(shapes):
    """Mass, centre of mass and inertia about it, of shapes with their densities in g/mm3."""
    import numpy as np
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    whole = GProp_GProps()
    for shape, density in shapes:
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape, g)
        whole.Add(g, density)
    c, m = whole.CentreOfMass(), whole.MatrixOfInertia()
    inertia = np.array([[m.Value(i, k) for k in (1, 2, 3)] for i in (1, 2, 3)])
    return {"mass": [whole.Mass() / 1000], "centroid": [c.X() / 1000, c.Y() / 1000, c.Z() / 1000], "inertia": list((inertia * 1e-9).ravel())}


def faces(shape):
    """A shape's faces as triangles with the normals at their corners."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepLib import BRepLib_ToolTriangulatedShape
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS

    import kernel
    BRepMesh_IncrementalMesh(shape, CHORD, False, ANGLE, False)
    out = []
    for f in map(TopoDS.Face_s, kernel.explored(shape, TopAbs_FACE)):
        place = TopLoc_Location()
        t, turned = BRep_Tool.Triangulation_s(f, place), f.Orientation() == TopAbs_REVERSED
        BRepLib_ToolTriangulatedShape.ComputeNormals_s(f, t)                # they point the way the surface does, and a face may lie on it the other way round
        move, sign = place.Transformation(), -1 if turned else 1
        point = lambda p: {"x": p.X() / 1000, "y": p.Y() / 1000, "z": p.Z() / 1000}
        way = lambda n: {"x": sign * n.X(), "y": sign * n.Y(), "z": sign * n.Z()}
        points = [point(t.Node(i).Transformed(move)) for i in range(1, t.NbNodes() + 1)]
        normals = [way(t.Normal(i).Transformed(move)) for i in range(1, t.NbNodes() + 1)]
        facets = []
        for i in range(1, t.NbTriangles() + 1):
            corners = [k - 1 for k in t.Triangle(i).Get()][::-1 if turned else 1]
            facets.append({"vertices": [points[k] for k in corners], "normals": [normals[k] for k in corners]})
        out.append({"facets": facets})
    return out + [{"facets": gaps(out)}]


def gaps(faces):
    """Triangles for the gaps, of hundredths of a millimetre, where Open CASCADE's faces meet along two edges that only nearly are the same."""
    place = lambda p: tuple(round(p[c] * 1e9) for c in "xyz")
    at, sides = {}, set()
    for f in faces:
        for t in f["facets"]:
            k = [place(p) for p in t["vertices"]]
            at.update(zip(k, zip(t["vertices"], t["normals"])))
            sides.update(zip(k, k[1:] + k[:1]))
    open_ = {b: a for a, b in sides if (b, a) not in sides}                     # round each gap, the other way than its neighbours
    out = []
    while open_:
        loop = list(open_.popitem())
        while loop[-1] in open_:
            loop.append(open_.pop(loop[-1]))
        out += [[loop[0], b, c] for b, c in zip(loop[1:], loop[2:]) if len({loop[0], b, c}) == 3]
    return [{"vertices": [at[k][0] for k in t], "normals": [at[k][1] for k in t]} for t in out]


# ---------------------------------------------------------------- against Onshape
@functools.cache
def made():
    """The made parts: number -> [(name, file)]."""
    out = {}
    for key in [*model.STUDIOS, *model.OTHERS]:
        known = set(out) if key in model.OTHERS else ()
        for i, p in enumerate(calls.kept(HERE, f"/parts{model.BASE}/e/here-{key}")):
            if p["partNumber"] not in known:
                out.setdefault(p["partNumber"], []).append((p["name"], HERE / f"{key}-{i}.brep"))
    return out


def ours(file):
    from OCP.BRep import BRep_Builder
    from OCP.BRepTools import BRepTools
    from OCP.TopoDS import TopoDS_Shape
    shape = TopoDS_Shape()
    BRepTools.Read_s(shape, str(file), BRep_Builder())
    return shape


def theirs(file):
    from OCP.Message import Message
    from OCP.STEPControl import STEPControl_Reader
    for printer in list(Message.DefaultMessenger_s().Printers()):
        Message.DefaultMessenger_s().RemovePrinter(printer)
    r = STEPControl_Reader()
    r.ReadFile(str(file))
    r.TransferRoots()
    return r.OneShape()


def pairs():
    """Every STEP file that Onshape gave us, with the body here of the same number that stands where it does: the file, our name and file for it, volume, how much more it is here, how far apart they are."""
    import numpy as np
    for file in sorted(PARTS.glob("FN-???.step")):
        them = mass_of([(theirs(file), 1)])
        here = []
        for name, f in made().get(file.stem, []):
            us = mass_of([(ours(f), 1)])
            here.append((1000 * float(np.linalg.norm(np.subtract(us["centroid"], them["centroid"]))), 1000 * (us["mass"][0] - them["mass"][0]), name, f))
        if not here:
            print(f"{file.stem} isn't in the model any more")
            continue
        off, more, name, f = min(here)
        yield file, name, f, 1000 * them["mass"][0], more, off


def new():
    """The made parts that have no STEP file from Onshape yet: the file, our name and file for it."""
    import machining
    return [(PARTS / f"{n}.step", *made()[n][-1]) for n in sorted({**machining.PARTS, **machining.PLAIN}) if n in made() and not (PARTS / f"{n}.step").exists()]


def compare():
    """Every made part against Onshape's: volume, and how far the centre of mass has moved."""
    rows = []
    for file, name, _, v, more, off in pairs():
        rows.append((abs(more) / v, v, more))
        print(f"{file.stem} {name:32} {v:9.1f} mm3 by Onshape, here {more:+7.2f}   its middle {off:.4f} mm off")
    for file, name, f in new():
        print(f"{file.stem} {name:32} new, {1000 * mass_of([(ours(f), 1)])['mass'][0]:.1f} mm3 here")
    print(f"{len(rows)} made parts, {sum(r[1] for r in rows):.0f} mm3 by Onshape, here {sum(r[2] for r in rows):+.1f}; the largest difference in one is {100 * max(rows)[0]:.2f} %")


def write_parts():
    """Our own STEP files instead of Onshape's, and one for every new part. For a try only: git shows them until machining.py fetches the real ones."""
    from OCP.Interface import Interface_Static
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
    for file, _, f, *_ in [*pairs(), *new()]:
        w = STEPControl_Writer()
        Interface_Static.SetCVal_s("write.step.unit", "MM")
        w.Transfer(ours(f), STEPControl_AsIs)
        w.Write(str(file))
    print("our own STEP files are in mechanical/parts: don't commit them")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--studio"]:
        studio(sys.argv[2])
    else:
        ready()
        if not sys.argv[1:]:
            compare()
        elif sys.argv[1] == "--parts":
            write_parts()
        else:
            script = calls.KEPT.parent / sys.argv[1]
            sys.exit(subprocess.run([sys.executable, str(script), *sys.argv[2:]], env={**os.environ, "ONSHAPE_KEPT": str(HERE)}).returncode)

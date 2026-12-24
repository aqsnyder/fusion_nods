#!/usr/bin/env python3
"""The set as one project for Bambu Studio, mechanical/try-on/try-on.3mf: four plates for an X1 Carbon, every piece with the settings it needs.

    python3 mechanical/try-on/bambu.py             # slice the plates, then write the project and plates.json: about a minute
    python3 mechanical/try-on/bambu.py --check     # is the project made from these STL files, and does the page say how long it takes?

Slicing is done by Bambu Studio itself, in a container (Docker). The check needs only what tryon.py needs. Run it after tryon.py.
"""
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
STL, PROJECT, FACTS, PAGE = HERE / "stl", HERE / "try-on.3mf", HERE / "plates.json", HERE.parents[1] / "docs/try-on.md"

# Bambu Studio 2.9.2.62, packed by linuxserver.io
IMAGE = "linuxserver/bambustudio@sha256:249ce317403dae972aa567d92472ab04dae87e057cfbe62c6d8b262e08ba72c1"
PRINTER, QUALITY, HARD, SOFT, BED = "Bambu Lab X1 Carbon 0.4 nozzle", "0.20mm Standard @BBL X1C", "Bambu PLA Basic @BBL X1C", "Bambu TPU 95A HF @BBL X1C", "Textured PEI Plate"
COLOURS = "#8E9089", "#161616"

SOLID = {"wall_loops": "3", "sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag"}        # for the weight; everything else is the printer's own standard
HELD = {"enable_support": "1", "support_type": "tree(auto)", "support_on_build_plate_only": "1"}
PLATES = [("Head, chin and pods", ("head", "chin", "pod"), SOLID), ("Small pieces", ("carrier", "bridge", "shoe", "plug", "flap-hole", "flap-near", "camera-ring"), SOLID),
          ("Battery pack", ("pack",), {}), ("Eyecups, soft", ("eyecup",), SOLID)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pieces():
    return {r["file"].removesuffix(".stl"): r for r in json.loads((HERE / "pieces.json").read_text())["pieces"]}


def profile(folder, kind, name):
    """A profile with everything that the ones it builds on say: the command line takes only whole ones."""
    known = {d["name"]: d for d in (json.loads(f.read_text()) for f in (folder / kind).rglob("*.json")) if isinstance(d, dict) and "name" in d}

    def whole(name):
        d = known[name]
        out = whole(d["inherits"]) if d.get("inherits") else {}
        for more in d.get("include", []):
            out |= {k: v for k, v in known[more].items() if k not in ("name", "type", "inherits", "instantiation")}
        return out | d
    return {k: v for k, v in whole(name).items() if k != "inherits"} | {"from": "system"}


def studio(work, plates, out, soft, *more):
    """Bambu Studio on those plates. soft: which of its filaments the eyecups take."""
    of = pieces()
    layout = [{"plate_name": name, "need_arrange": True, "plate_params": {"curr_bed_type": BED},
               "objects": [{"path": f"/stl/{f}.stl", "count": of[f]["copies"], "filaments": [soft if of[f]["of"] == "TPU" else 1], "print_params": how | (HELD if of[f]["supports"] else {})} for f in files]}
              for name, files, how in plates]
    (work / "layout.json").write_text(json.dumps({"plates": layout}))
    filaments = ["hard"] * any(of[f]["of"] == "PLA" for p in plates for f in p[1]) + ["soft"] * any(of[f]["of"] == "TPU" for p in plates for f in p[1])
    run = subprocess.run(["docker", "run", "--rm", "--entrypoint", "/bin/bash", "-v", f"{work}:/work", "-v", f"{STL}:/stl:ro", IMAGE, "-c",
                          'cd /work; export HOME=/tmp LD_LIBRARY_PATH=/opt/bambustudio/bin; /opt/bambustudio/bin/bambu-studio "$@"; chmod a+rw *', "bambu", "--debug", "2",
                          "--load-settings", "printer.json;quality.json", "--load-filaments", ";".join(f"{f}.json" for f in filaments), "--load-assemble-list", "layout.json", *more, "--export-3mf", out], capture_output=True, text=True)
    if not (work / out).exists():
        sys.exit("\n".join((run.stdout + run.stderr).splitlines()[-15:]))
    return re.findall(r"slicing warnings: (.*)", run.stdout + run.stderr)


def write():
    work = pathlib.Path(tempfile.mkdtemp(prefix="bambu"))
    subprocess.run(["docker", "run", "--rm", "--entrypoint", "/bin/bash", "-v", f"{work}:/work", IMAGE, "-c",
                    "mkdir /work/BBL; cp -r /opt/bambustudio/resources/profiles/BBL/{machine,process,filament} /work/BBL; chmod -R a+rwX /work/BBL"], check=True)
    for file, kind, name in (("printer", "machine", PRINTER), ("quality", "process", QUALITY), ("hard", "filament", HARD), ("soft", "filament", SOFT)):
        (work / f"{file}.json").write_text(json.dumps(profile(work / "BBL", kind, name)))

    # hard and soft pieces apart: the command line can't slice a plate that takes only the second filament
    rows, complaints = [], []
    for k, plates in enumerate((PLATES[:3], PLATES[3:])):
        complaints += studio(work, plates, f"sliced{k}.3mf", 1, "--slice", "0")
        info = zipfile.ZipFile(work / f"sliced{k}.3mf").read("Metadata/slice_info.config").decode().split("<plate>")[1:]
        for (name, files, _), plate in zip(plates, info):
            of = dict(re.findall(r'key="(\w+)" value="([^"]*)"', plate))
            rows.append({"name": name, "files": [f"{f}.stl" for f in files], "minutes": round(int(of["prediction"]) / 60), "g": round(float(of["weight"]), 1), "of": pieces()[files[0]]["of"]})

    # the project: all four plates and both filaments, not sliced
    studio(work, PLATES, "project.3mf", 2)
    with zipfile.ZipFile(work / "project.3mf") as old, zipfile.ZipFile(PROJECT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as new:
        for name in old.namelist():
            data = old.read(name)
            if name == "Metadata/project_settings.config":
                data = json.dumps(json.loads(data) | {"filament_colour": list(COLOURS), "curr_bed_type": BED}, indent=1).encode()       # it left the second colour out, and with it the filament
            new.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
    FACTS.write_text(json.dumps({"made with": "Bambu Studio 2.9.2.62", "for": [PRINTER, QUALITY, HARD, SOFT], "plates": rows, "warnings": complaints,
                                 "from": {f.name: sha(f) for f in sorted(STL.glob("*.stl"))}, "project": sha(PROJECT)}, indent=1) + "\n")
    shutil.rmtree(work)
    print(table(rows))
    print(f"{PROJECT.name}: {PROJECT.stat().st_size / 1e6:.1f} MB; {len(complaints)} warnings", *complaints, sep="\n")


def table(rows):
    """The page's table of plates."""
    copies, out = {p["file"]: p["copies"] for p in pieces().values()}, ["| Plate | What is on it | Time | Plastic |", "|---|---|---|---|"]
    for k, r in enumerate(rows, 1):
        out.append(f"| {k}. {r['name']} | {', '.join(f'`{f}`' + ' twice' * (copies[f] == 2) for f in r['files'])} | {r['minutes'] // 60} h {r['minutes'] % 60:02d} min | {r['g']:.0f} g of {r['of']} |")
    return "\n".join(out)


def check():
    from tryon import HOLLOW
    found, bad = json.loads(FACTS.read_text()), 0
    pack = next(r["g"] for r in found["plates"] if r["files"] == ["pack.stl"])
    for good, what in ((found["from"] == {f.name: sha(f) for f in sorted(STL.glob("*.stl"))} and found["project"] == sha(PROJECT), f"{PROJECT.name} is made from these STL files"),
                       (sorted(f for r in found["plates"] for f in r["files"]) == sorted(found["from"]), "every file has its plate"),
                       (not found["warnings"], f"Bambu Studio has {len(found['warnings'])} warnings"),
                       (abs(pack - HOLLOW) < 3, f"the printed pack weighs {pack:.0f} g, tryon.py counts with {HOLLOW:.0f}"),
                       (table(found["plates"]) in PAGE.read_text(), f"docs/{PAGE.name} has the table of these plates")):
        print("ok " if good else "NO ", what)
        bad += not good
    print(f"{bad} things are not right")
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(1 if check() else 0)
    if sys.argv[1:]:
        sys.exit(__doc__)
    write()

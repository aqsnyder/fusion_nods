"""Reads the repository for the master document: tables and sections of the pages, study records, parts, history.

Everything that is taken is noted in `used`, so that build.py can tell what the document leaves out.
"""
import csv
import hashlib
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
used = set()          # paths, relative to the repository, that the document shows or was written from


def path(name):
    p = ROOT / name
    if not p.exists():
        raise FileNotFoundError(f"{name} is not in the repository any more")
    used.add(str(p.relative_to(ROOT)))
    return p


def read(name):
    return path(name).read_text(encoding="utf-8")


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


# ---- Markdown pages ----------------------------------------------------------------------------------------------

def body(name):
    """A page without its front matter."""
    return re.sub(r"\A---\n.*?\n---\n", "", read(name), flags=re.S)


def section(name, heading):
    try:
        return section_of(body(name), heading)
    except KeyError:
        raise KeyError(f"{name} has no heading '{heading}'") from None


def section_of(text, heading):
    """The text under a heading, up to the next heading of the same or a higher level."""
    m = re.search(rf"^(#+)[ \t]+{re.escape(heading)}[ \t]*$", text, re.M)
    if not m:
        raise KeyError(heading)
    rest = text[m.end():]
    end = re.search(rf"^#{{1,{len(m[1])}}}[ \t]", rest, re.M)
    return (rest[:end.start()] if end else rest).strip()


def tables(text):
    """Every table of a Markdown text as (header, rows), cells still in Markdown."""
    found, block = [], []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            block.append([c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))])
        elif block:
            if len(block) > 2:
                found.append((block[0], block[2:]))
            block = []
    return found


def table(name, heading=None, nth=0):
    got = tables(section(name, heading) if heading else body(name))
    if len(got) <= nth:
        raise KeyError(f"{name}, '{heading}', has no table number {nth + 1}")
    return got[nth]


def rows(name):
    with open(path(name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def data(name):
    return json.loads(read(name))


# ---- versions ------------------------------------------------------------------------------------------------------

def source_text(source):
    """The text of a source: a file, or one section of a page as 'docs/page.md#Heading'."""
    name, _, heading = source.partition("#")
    return section(name, heading) if heading else read(name)


def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def mark(source):
    return fingerprint(source_text(source))


def older(source):
    """Earlier versions of a source, newest first, from the history."""
    name, _, heading = source.partition("#")
    for commit in git("log", "--format=%H", "--", name).split():
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{name}"], capture_output=True, text=True)
        try:
            yield section_of(r.stdout, heading) if heading else r.stdout
        except KeyError:
            continue


def version():
    """What the document is built from: commit, date, and whether files differ from the commit."""
    own = ("master-doc/out/",)
    dirty = [f for f in git("status", "--porcelain").splitlines() if not f[3:].startswith(own)]
    return {"commit": git("rev-parse", "--short=8", "HEAD"), "date": git("log", "-1", "--format=%cs"), "dirty": bool(dirty)}


def history(count):
    """The latest merged changes, newest first, as (date, title)."""
    out = []
    for line in git("log", "--first-parent", f"-{count * 3}", "--format=%cs%x09%s%x09%b%x1e").split("\x1e"):
        parts = line.strip().split("\t")
        if len(parts) < 2:
            continue
        title = parts[1]
        if title.startswith("Merge pull request"):
            title = (parts[2].strip().splitlines() or [title])[0] if len(parts) > 2 else title
        out.append((parts[0], title))
    return out[:count]


# ---- boards and their studies ----------------------------------------------------------------------------------------

BOARDS = [  # folder, letter, name, how many in a goggle
    ("main-board", "A", "Main board", 1), ("sensor-board", "B", "Camera sensor board", 2),
    ("thermal-flex", "C", "Thermal flex", 1), ("display-board", "D", "Screen board", 2),
    ("battery-board", "E", "Battery board", 1), ("ui-board", "F", "Button and light driver board", 1),
    ("camera-flex", "", "Camera flex", 2), ("led-boards", "", "Infrared light boards", 1),
    ("thermal-adapter", "C", "Thermal adapter, bench only", 1), ("screen-adapter", "", "Screen adapter, bench only", 1)]


def board_facts(folder):
    """The first table of a board's notes: size, layers, checks."""
    return dict((r[0], r[1]) for r in table(f"hw/{folder}/README.md")[1])


def picks(folder):
    """How many parts a board carries, and how many different ones, from its pick list."""
    p = ROOT / f"hw/{folder}/assembly.json"
    text = read(f"hw/{folder}/assembly/{folder}_pick_list.md") if p.exists() else ""
    got = tables(text)
    if not got:
        return 0, 0
    head, lines = got[0]
    col = next((i for i, h in enumerate(head) if h.lower() in ("qty", "quantity", "count", "n")), None)
    return sum(int(re.sub(r"\D", "", r[col]) or 0) for r in lines) if col is not None else len(lines), len(lines)


def studies(folder):
    """Every result of a board's physics and circuit studies, in one shape:
    kind, name, result, limit, passed, the picture and the folder of the record."""
    out = []
    base = ROOT / f"hw/{folder}/{folder}.physics"
    for rec in sorted(base.glob("*/summary.json")):
        kind, d = rec.parent.name, data(str(rec.relative_to(ROOT)))
        at = str(rec.parent.relative_to(ROOT))
        def add(name, result, limit, ok, plot=None):
            out.append({"kind": kind, "name": name, "result": result, "limit": limit, "passed": ok, "plot": f"{at}/{plot}" if plot else None, "record": at})
        for x in d.get("loops", []):
            add(x["name"], f"{x['L_nH']:.1f} nH", f"{x['max_nH']:g} nH" if x.get("max_nH") else "", x["status"] == "ok", x.get("plot"))
        for x in d.get("rails", []):
            add(x["name"], f"{x['drop_mV']:.1f} mV lost at {x['current_A']:g} A", f"{x['max_drop_mV']:g} mV" if x.get("max_drop_mV") else "", x["status"] == "ok", x.get("plot"))
        for x in d.get("senses", []):
            add(x["name"], x.get("result") or f"{x.get('error_pct', 0):+.1f} % from the copper", "", x.get("status", "ok") == "ok", x.get("plot"))
        for x in d.get("heat", []):
            add(x["name"], f"{x['hottest_C']:.0f} °C at {x['hottest'].get('near') or 'the copper'}, {x['heat_W']:.1f} W", f"{x['max_C']:g} °C" if x.get("max_C") else "", x["status"] == "ok", x.get("plot"))
        for x in d.get("impedance", []):
            longest = max(x["rows"], key=lambda r: r["length_mm"]) if x.get("rows") else {}
            aim = f"{x['target_ohm']:g} Ω ± {x.get('tolerance_pct', 10):g} %" if x.get("target_ohm") else ""
            add(x["name"], f"{longest.get('ohm', 0):.0f} Ω over {longest.get('length_mm', 0):.0f} of {x.get('length_mm', 0):.0f} mm", aim, x["status"] == "ok", x.get("plot"))
        if "returns" in d:
            x = d["returns"]
            plots = sorted(p.name for p in rec.parent.glob("returns_*.png"))
            share = 100 * x["off_mm"] / x["track_mm"] if x["track_mm"] else 0
            add("Fast signals over an unbroken plane", f"{x['track_mm'] / 1000:.1f} m of track, {share:.0f} % without a plane, {x['listed']} faults", f"{x['max_listed']} faults" if x.get("max_listed") is not None else "", x["status"] == "ok", plots[0] if plots else None)
    pads = f"hw/{folder}/{folder}.pads"                      # heat with soft pads, by hw/tools/padheat.py
    for x in data(f"{pads}/summary.json")["heat"] if (ROOT / pads).is_dir() else []:
        near = x["makers"][0]                                # the part that comes nearest to what its maker allows, or stands above it
        out.append({"kind": "thermal", "name": x["name"], "result": f"{x['hottest_C']:.0f} °C at {x['hottest']['near']}, {x['heat_W']:.1f} W",
                    "also": f"{near['ref']} at {near['C']:.0f} °C, {near['max_C']:g} allowed",
                    "limit": f"{x['max_C']:g} °C" if x.get("max_C") else "", "passed": x["status"] == "ok", "plot": f"{pads}/{x['plot']}", "record": pads})
    bus = f"hw/{folder}/{folder}.membus"                     # the lines to a fast memory, by hw/tools/membus.py
    for x in data(f"{bus}/summary.json")["cases"] if (ROOT / bus).is_dir() else []:
        if x["status"] != "shown":
            out.append({"kind": "membus", "name": x["name"], "result": f"{x['left_ps']:.0f} of {x['bit_ps']:.0f} ps left", "limit": f"{x['asked_ps']:.0f} ps",
                        "passed": x["status"] == "ok", "plot": f"{bus}/eyes.png", "record": bus})
    for rec in sorted((ROOT / f"hw/{folder}/{folder}.spice").glob("*/summary.json")):
        d = data(str(rec.relative_to(ROOT)))
        at = str(rec.parent.relative_to(ROOT))
        checks = [c for a in d.get("analyses", []) for c in a.get("checks", [])]
        good = sum(bool(c.get("passed")) for c in checks)
        plots = [p.name for p in sorted(rec.parent.glob("*.png")) if p.name != "schematic.png"]
        out.append({"kind": "spice", "name": d["circuit"], "result": f"{good} of {len(checks)} limits met", "limit": "", "passed": d["passed"], "plot": f"{at}/{plots[0]}" if plots else None, "plots": [f"{at}/{p}" for p in plots], "record": at})
    return out


KINDS = {"loops": "Hot loops of the converters", "rails": "Voltage lost in the copper", "thermal": "Heat", "impedance": "Impedance of fast lines", "returns": "Return paths of fast signals", "membus": "Memory lines at full speed", "spice": "Circuit simulation"}


def judged(s):
    """Has this result a limit? Some have none, because they are only there to compare. A circuit's limits are counted in its result."""
    return bool(s["limit"]) or s["kind"] == "spice"


def study_totals():
    """How many results with a limit there are, per board and kind, and how many of them pass."""
    grid = {}
    for folder, *_ in BOARDS:
        for s in filter(judged, studies(folder)):
            n = grid.setdefault(folder, {}).setdefault(s["kind"], [0, 0])
            n[0] += 1
            n[1] += bool(s["passed"])
    return grid


# ---- goggle parts and the order of building ----------------------------------------------------------------------------

def goggle_parts():
    return rows("bom/goggle-parts.csv")


def build_steps(unit):
    order = data("docs/viewer/build-order.json")["units"][unit]
    return [s for s in order if not s.get("later")]


def model_counts():
    """What the 3D file says about the goggle: parts, part numbers, components on the boards."""
    raw = path("docs/viewer/goggle.glb").read_bytes()
    nodes = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])["nodes"]
    extras = [n["extras"] for n in nodes if n.get("extras")]
    whole = [e for e in extras if e.get("number")]
    return {"parts": len(whole), "numbers": len({e["number"] for e in whole}), "components": sum(bool(e.get("value") or e.get("mpn")) for e in extras)}

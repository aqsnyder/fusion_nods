#!/usr/bin/env python3
"""Has every board been through every KiCad tool, and are the results about the board as it is now?

  python3 hw/toolcheck.py                 a table of all boards
  python3 hw/toolcheck.py hw/ui-board     one board, with the lines behind each entry that is not ok
  python3 hw/toolcheck.py --markdown      for hw/README.md and the run summary in CI

What is asked of a board, in the order of the columns:
  physics     kicad-physics all, its records committed, made from this board file, and passing; the same for tools/padheat.py where a
              board has soft pads (<board>.pads.toml), and for tools/membus.py where it has a memory (<board>.membus.toml)
  spice       kicad-spice run, the same for the schematic
  assembly    kicad-assembly, its drawings committed and equal to what a run would write
  fab rules   fab-rules.toml and the FAB text variable, which kicad-fab-export --fab auto needs
  parts       every footprint from hw/lib on the board is in hw/lib/CHECKED.md with what it was checked against, none open
  review      kicad-review check finds nothing grave, and the notes for a reviewer (<board>.review.toml) name parts and nets of this board

A board that a tool has nothing to say about is listed with the reason in hw/toolcheck.toml. Under the table seven things that no
board can tell alone: is every part made for the goggle's climate (order/climate.py), do the lanes of cameras and screens arrive
together with their clocks (tools/lanes.py), is every board drawn, and ordered, on layers that a fab really lists (tools/stackups.py),
does the order sheet name places for the assembly frame that are clear of parts and of the housing (tools/tabs.py), do the heads
of the screws and the posts under them touch what they are meant to (tools/screws.py), can the fab print every label
(tools/labels.py), and does no open hole draw the solder out of a pad (tools/holes.py)?
Exit code 1 when anything is missing, stale or failing. The tools: pip install -r hw/requirements-tools.txt, then
requirements-spice.txt (see there). KiCad is not needed.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

HW = Path(__file__).resolve().parent
sys.path[:0] = [str(HW / "tools"), str(HW.parent / "order")]
import climate                                        # noqa: E402
import holes                                          # noqa: E402
import labels                                         # noqa: E402
import lanes                                          # noqa: E402
import membus                                         # noqa: E402
import padheat                                        # noqa: E402
import screws                                         # noqa: E402
import stackups                                       # noqa: E402
import tabs                                           # noqa: E402
COLUMNS = ["physics", "spice", "assembly", "fab rules", "parts", "review"]
MODEL_MISSING = re.compile(r"models\.toml: file \S+ not found")


def run(*command):
    if not shutil.which(command[0]):
        return None, f"{command[0]} is not installed"
    done = subprocess.run([str(part) for part in command], capture_output=True, text=True)
    return done.returncode, (done.stdout + done.stderr).strip()


def records(tool, source, settings):
    """kicad-physics and kicad-spice print one table row per record: name, time, result, state."""
    if not settings.exists():
        return "missing", f"no {settings.name}"
    code, text = run(tool, "status", source)
    if code is None:
        return "?", text
    if MODEL_MISSING.search(text):
        return without_models(tool, source)
    rows = [[cell.strip() for cell in line.strip("| ").split("|")] for line in text.splitlines()
            if line.startswith("|") and not line.startswith("|---")][1:]
    if code == 0:
        return f"ok ({len(rows)})", ""
    if any("NO RECORD" in row[-1] for row in rows):
        return "missing", text
    if any("STALE" in row[-1] for row in rows):
        return "stale", text
    return "failing", text


def without_models(tool, source):
    """The makers' simulation models are not ours to pass on, so they are not in the repository. With empty models in
    their place, in a copy of the board, the tool still says whether a record passed and whether the schematic and the settings
    are the recorded ones."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / source.parent.name
        shutil.copytree(source.parent, copy, ignore=shutil.ignore_patterns("*.kicad_pcb", "*.physics", "assembly", "gen", "*.png"))
        for library in copy.rglob("models.toml"):
            for entry in tomllib.loads(library.read_text(encoding="utf-8")).get("models", {}).values():
                file = library.parent / entry.get("file", "models.toml")
                if not file.exists():
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_text(f".subckt {entry.get('name', 'MODEL')}\n.ends\n", encoding="utf-8")
        code, text = run(tool, "status", copy / source.name)
    rows = [line for line in text.splitlines() if line.startswith("|") and not line.startswith("|---")][1:]
    if rows and all(re.search(r"\| ok \| (STALE: a model has changed|current)", row) for row in rows):
        return f"ok ({len(rows)})", ""
    return ("stale" if "STALE" in text else "failing"), text


def physics(board, name):
    if (board / f"{name}.loops.toml").exists() and not (board / f"{name}.physics.toml").exists():
        return "missing", f"{name}.loops.toml is the old name of {name}.physics.toml"
    word, why = records("kicad-physics", board / f"{name}.kicad_pcb", board / f"{name}.physics.toml")
    for own, settings in ((padheat, "pads"), (membus, "membus")):
        if word.startswith("ok") and (board / f"{name}.{settings}.toml").exists():
            state, reason = own.state(board)
            if state != "ok":
                return state, reason
    return word, why


def spice(board, name):
    return records("kicad-spice", board / f"{name}.kicad_sch", board / f"{name}.spice.toml")


def assembly(board, name):
    if not (board / "assembly").is_dir():
        return "missing", "no assembly/ folder"
    code, text = run("kicad-assembly", board, "--check")
    if code is None:
        return "?", text
    return ("ok", "") if code == 0 else ("stale" if code == 1 else "failing", text)


def fab_rules(board, name):
    fab = json.loads((board / f"{name}.kicad_pro").read_text(encoding="utf-8")).get("text_variables", {}).get("FAB", "")
    if not fab:
        return "missing", "no FAB text variable (python3 hw/fab.py set)"
    if not (board / "fab-rules.toml").exists():
        return "missing", "no fab-rules.toml"
    return f"ok ({fab.split()[0]})", ""


def parts(board, name):
    """Our own footprints on this board that hw/lib/CHECKED.md does not name, or whose result there starts with "open"."""
    used = set(re.findall(r'\(footprint "(fn_[^"]+)"', (board / f"{name}.kicad_pcb").read_text(encoding="utf-8")))
    record = HW / "lib" / "CHECKED.md"
    text = record.read_text(encoding="utf-8") if record.exists() else ""
    result = dict(re.findall(r"^\| `([^`]+)` \|.*\| ([^|]*) \|$", text, re.M))
    open_ones = {f: result.get(f.split(":")[1], "not in hw/lib/CHECKED.md") for f in sorted(used)}
    open_ones = {f: why for f, why in open_ones.items() if why.startswith(("open", "not in"))}
    if open_ones:
        return f"{len(open_ones)} of {len(used)} open", "\n".join(f"{f}: {why}" for f, why in open_ones.items())
    return f"ok ({len(used)})", ""


def review(board, name):
    notes = board / f"{name}.review.toml"
    if not notes.exists():
        return "missing", f"no {notes.name}"
    code, text = run("kicad-review", "check", board / f"{name}.kicad_pro")
    if code is None:
        return "?", text
    if code:
        return "failing", text
    copper = (board / f"{name}.kicad_pcb").read_text(encoding="utf-8")
    there = {"refs": set(re.findall(r'\(property "Reference" "([^"]+)"', copper)), "nets": set(re.findall(r'\(net (?:\d+ )?"([^"]+)"', copper))}
    found = tomllib.loads(notes.read_text(encoding="utf-8")).get("finding", [])
    unknown = [f"{entry['title']}: {thing} is not on the board" for entry in found for kind, all_ in there.items()
               for thing in entry.get(kind, []) if thing not in all_]
    return ("stale", "\n".join(unknown)) if unknown else (f"ok ({len(found)})", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("boards", nargs="*", type=Path)
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()

    reasons = tomllib.loads((HW / "toolcheck.toml").read_text(encoding="utf-8"))
    folders = [path.resolve() for path in args.boards] or sorted({p.parent for p in HW.glob("*/*.kicad_pro")})
    checks = dict(zip(COLUMNS, (physics, spice, assembly, fab_rules, parts, review)))
    table, details, bad = [], [], False
    for board in folders:
        name = board.name
        row = [name]
        for column, check in checks.items():
            reason = reasons.get(name, {}).get(column)
            state, why = ("not needed", reason) if reason else check(board, name)
            row.append(state)
            if not reason and not state.startswith("ok"):
                bad = True
                details.append(f"{name}, {column}: {state}\n" + "\n".join("    " + line for line in why.splitlines()))
            elif reason:
                details.append(f"{name}, {column}: not needed, {reason}")
        table.append(row)

    header = ["board"] + COLUMNS
    if args.markdown:
        print("| " + " | ".join(header) + " |\n" + "|---" * len(header) + "|")
        for row in table:
            print("| " + " | ".join(row) + " |")
        print()
    else:
        widths = [max(len(row[i]) for row in [header] + table) for i in range(len(header))]
        for row in [header] + table:
            print("  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip())
        print()
    if not args.boards:
        faults = climate.survey()[1]
        print("Climate: " + ("; ".join(faults) or climate.summary()) + "\n")
        word, why = lanes.state()
        print("Fast links: " + why + "\n")
        built, layers = stackups.state()
        print("Stack-ups: " + layers + "\n")
        held, where = tabs.state()
        print("Tabs: " + where + "\n")
        bolted, touch = screws.state()
        print("Screws: " + touch + "\n")
        printed, letters = labels.state()
        print("Labels: " + letters + "\n")
        dry, solder = holes.state()
        print("Holes: " + solder + "\n")
        bad = bad or bool(faults) or {word, built, held, bolted, printed, dry} != {"ok"}
    if args.boards or args.markdown:
        for entry in details:
            print(entry if not args.markdown else "- " + " ".join(entry.splitlines()[0].split()))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

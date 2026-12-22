#!/usr/bin/env python3
"""Compare the parts on our boards with the part files that their makers and the model sites publish.

The footprints and symbols in hw/lib are our own drawings, because the licences of the published files do not
allow them as separate files in a public repository. This script is the check on our drawings: it reads a
downloaded zip (SnapMagic, Ultra Librarian or SamacSys) without unpacking it, finds the same part on the boards
and compares pad positions, pad sizes and pin names.

  python3 hw/vendorcheck.py ZIP ...                       every board in hw/ that carries the part
  python3 hw/vendorcheck.py ZIP ... --board hw/ui-board   one board
  python3 hw/vendorcheck.py ZIP --board hw/ui-board --ref J2
  python3 hw/vendorcheck.py ZIP ... --markdown            a table for the board's README

Result per part: ok, "look" (pads differ in place or size, or pins have other names: a person decides) or
DIFFERENT (a pad is missing, or lies so far off that a lead could miss it). Exit code 1 for DIFFERENT, 2 when no
board carries the part. Python 3.11 or newer, no other packages, no KiCad.
"""

import argparse
import math
import re
import sys
import zipfile
from pathlib import Path

HW = Path(__file__).resolve().parent
SHIFT = 0.05            # mm a pad's centre may be off before a person should look
SIZE = 0.10             # mm a pad may be longer, shorter, wider or narrower before a person should look
COVER = 0.6             # part of the smaller pad that the other one must cover, or the pads are different
HEAT_PAD = {"PAD", "EP", "EPAD", "EXP", "THERMALPAD", "PPAD"}      # names of a heat pad
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+')


# ---- KiCad's file format

def parse(text):
    """The file as nested lists of strings."""
    root = []
    stack = [root]
    for token in TOKEN.findall(text):
        if token == "(":
            stack.append([])
        elif token == ")":
            done = stack.pop()
            stack[-1].append(done)
        elif token[0] == '"':
            stack[-1].append(re.sub(r"\\(.)", r"\1", token[1:-1]))
        else:
            stack[-1].append(token)
    return root[0]


def every(node, name):
    return [child for child in node if isinstance(child, list) and child and child[0] == name]


def first(node, name):
    found = every(node, name)
    return found[0] if found else None


def numbers(node):
    return [float(value) for value in node[1:] if re.fullmatch(r"-?[\d.]+(e-?\d+)?", value)] if node else []


# ---- pads

def turned(x, y, degrees):
    """KiCad's angles run counter-clockwise on a screen whose y points down."""
    a = math.radians(degrees)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def pad_box(pad, angle):
    """Half width and half height of the pad's copper, seen along the footprint's axes, and the box centre."""
    width, height = (numbers(first(pad, "size")) + [0, 0])[:2]
    corners = [(sx * width / 2, sy * height / 2) for sx in (-1, 1) for sy in (-1, 1)]
    if pad[3] == "custom":
        for shape in first(pad, "primitives") or []:
            if not isinstance(shape, list):
                continue
            grow = (numbers(first(shape, "width")) + [0])[0] / 2
            for points in every(shape, "pts"):
                for x, y in (numbers(point) for point in every(points, "xy")):
                    corners += [(x + sx * grow, y + sy * grow) for sx in (-1, 1) for sy in (-1, 1)]
    offset = numbers(first(first(pad, "drill") or [], "offset")) or [0, 0]
    points = [turned(x + offset[0], y + offset[1], angle) for x, y in corners]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys))


def pads_of(footprint, on_board=False):
    """{pad number: [(x, y, width, height), ...]} as seen from the part's own side. Holes without copper, which locate a
    connector, are listed under "hole"."""
    place = numbers(first(footprint, "at")) if on_board else []
    own_angle = place[2] if len(place) > 2 else 0
    back = on_board and (first(footprint, "layer") or ["", ""])[1] == "B.Cu"
    pads = {}
    for pad in every(footprint, "pad"):
        layers = (first(pad, "layers") or [""])[1:]
        at = numbers(first(pad, "at"))
        if pad[2] == "np_thru_hole":
            drill = numbers(first(pad, "drill"))[0]
            pads.setdefault("hole", []).append((at[0], -at[1] if back else at[1], drill, drill))
            continue
        if not any("Cu" in layer for layer in layers) or not pad[1]:
            continue
        angle = (at[2] if len(at) > 2 else 0) - own_angle
        cx, cy, width, height = pad_box(pad, angle)
        x, y = at[0] + cx, at[1] + cy
        number = re.sub(r"^0+(?=\d)", "", pad[1])          # 01 is pad 1
        pads.setdefault(number, []).append((x, -y if back else y, width, height))
    return pads


def joined(boxes):
    left, right = min(x - w / 2 for x, y, w, h in boxes), max(x + w / 2 for x, y, w, h in boxes)
    top, bottom = min(y - h / 2 for x, y, w, h in boxes), max(y + h / 2 for x, y, w, h in boxes)
    return ((left + right) / 2, (top + bottom) / 2, right - left, bottom - top)


def outer(boxes):
    """Heat pads are often drawn as one large pad plus vias or paste windows: drop the boxes inside another one."""
    keep = []
    for box in sorted(set(boxes), key=lambda b: -b[2] * b[3]):
        x, y, w, h = box
        if not any(abs(x - X) + w / 2 <= W / 2 + 0.01 and abs(y - Y) + h / 2 <= H / 2 + 0.01 for X, Y, W, H in keep):
            keep.append(box)
    return keep


def inside(boxes, others):
    """Whether all boxes lie in one of the others, as the vias of a heat pad do."""
    return all(any(abs(x - X) + w / 2 <= W / 2 + 0.01 and abs(y - Y) + h / 2 <= H / 2 + 0.01 for X, Y, W, H in others)
               for x, y, w, h in boxes)


def tidy(pads):
    """SnapMagic numbers the second half of a split pad 1_1 and gives the vias of a heat pad numbers of their own."""
    merged = {}
    for number, boxes in pads.items():
        whole = re.sub(r"_\d+$", "", number)
        merged.setdefault(whole if whole in pads else number, []).extend(boxes)
    return {n: boxes for n, boxes in merged.items()
            if not inside(boxes, [b for other, more in merged.items() if other != n for b in more])}


def covered(p, q):
    """How much of the smaller pad lies on the other one."""
    w = min(p[0] + p[2] / 2, q[0] + q[2] / 2) - max(p[0] - p[2] / 2, q[0] - q[2] / 2)
    h = min(p[1] + p[3] / 2, q[1] + q[3] / 2) - max(p[1] - p[3] / 2, q[1] - q[3] / 2)
    return max(w, 0) * max(h, 0) / min(p[2] * p[3], q[2] * q[3])


def compare(ours, theirs):
    """The best of four turns: (largest shift, largest size difference, turn, [what each pad is like]). Pads that only one
    side has, but that lie on each other, count too: an anchor pad is MP in KiCad's library and 7 in others."""
    common = [number for number in ours if number in theirs]
    if not common:
        return None
    ours = {n: outer(boxes) for n, boxes in ours.items()}
    theirs = {n: outer(boxes) for n, boxes in theirs.items()}
    best = None
    for turn in (0, 90, 180, 270):
        moved = {}
        for number, boxes in theirs.items():
            moved[number] = []
            for x, y, w, h in boxes:
                X, Y = turned(x, y, turn)
                moved[number].append((X, Y, h, w) if turn in (90, 270) else (X, Y, w, h))
        pairs = []
        for number in common:
            a, b = ours[number], moved[number]
            if len(a) != len(b):
                a, b = [joined(a)], [joined(b)]
            pairs += [(number, p, q) for p, q in zip(sorted(a), sorted(b))]
        dx = (min(p[0] - q[0] for _, p, q in pairs) + max(p[0] - q[0] for _, p, q in pairs)) / 2
        dy = (min(p[1] - q[1] for _, p, q in pairs) + max(p[1] - q[1] for _, p, q in pairs)) / 2
        spare = [(number, box) for number in moved if number not in ours for box in moved[number]]
        for number in (n for n in ours if n not in theirs):
            for p in ours[number]:
                near = min(spare, default=None, key=lambda s: math.hypot(p[0] - s[1][0] - dx, p[1] - s[1][1] - dy))
                if near and covered(p, (near[1][0] + dx, near[1][1] + dy, *near[1][2:])) > COVER:
                    pairs.append((f"{number} ({near[0]})", p, near[1]))
                    spare.remove(near)
        found = []
        for number, p, q in pairs:
            shift = math.hypot(p[0] - q[0] - dx, p[1] - q[1] - dy)
            size = max(abs(p[2] - q[2]), abs(p[3] - q[3]))
            cover = covered(p, (q[0] + dx, q[1] + dy, q[2], q[3]))
            found.append((number, shift, size, cover, p, q))
        score = max(f[1] for f in found)
        if best is None or score < best[0] - 1e-6:
            best = (score, max(f[2] for f in found), turn, found)
    return best


# ---- the files

def plain(text):
    return re.sub(r"[^A-Z0-9]", "", text.upper())


def named(name, number):
    """A connector's pins are often called ~, 7 or Pin_7: that is no name to compare."""
    return not re.fullmatch(f"((PIN|P)?0*{re.escape(plain(number))})?", plain(name))


def same_name(ours, theirs):
    """Pin names, where SCL/SPC is the same pin as SCL and SnapMagic calls the second GND pin GND__1."""
    ours, theirs = ({plain(name) for name in re.sub(r"__\d+$", "", text).split("/")} for text in (ours, theirs))
    return bool(ours & theirs) or (ours <= HEAT_PAD and theirs <= HEAT_PAD)


def read_zip(path):
    """Footprints {name: pads} and symbols {name: {pin number: pin name}} of a downloaded zip."""
    footprints, symbols = {}, {}
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            if info.file_size > 20_000_000:
                continue
            if info.filename.endswith(".kicad_mod"):
                tree = parse(archive.read(info).decode("utf-8", "replace"))
                footprints[Path(info.filename).stem] = tidy(pads_of(tree))
            elif info.filename.endswith(".kicad_sym"):
                symbols |= pins_of(parse(archive.read(info).decode("utf-8", "replace")))
    return footprints, symbols


def pins_of(library):
    """{symbol: {pin number: pin name}} of a symbol library, or of the copies in a schematic."""
    symbols = {}
    for symbol in every(library, "symbol"):
        symbols[symbol[1]] = {re.sub(r"^0+(?=\d)", "", first(pin, "number")[1]): first(pin, "name")[1]
                              for part in [symbol] + every(symbol, "symbol") for pin in every(part, "pin")}
    return symbols


def read_board(path):
    """[(reference, {field: text}, pads, pin names)] of every footprint on a board and in its schematic."""
    names = {}
    for sheet in path.parent.glob("*.kicad_sch"):
        tree = parse(sheet.read_text(encoding="utf-8"))
        symbols = pins_of(first(tree, "lib_symbols") or [])
        for placed in every(tree, "symbol"):
            kind = (first(placed, "lib_name") or first(placed, "lib_id"))[1]
            for prop in every(placed, "property"):
                if prop[1] == "Reference":
                    names[prop[2]] = symbols.get(kind, {})
    parts = []
    for footprint in every(parse(path.read_text(encoding="utf-8")), "footprint"):
        fields = {prop[1]: prop[2] for prop in every(footprint, "property") if len(prop) > 2}
        reference = fields.get("Reference", "?")
        parts.append((reference, fields | {"footprint": footprint[1]}, pads_of(footprint, on_board=True),
                      names.get(reference, {})))
    return parts


def order_number(text):
    return plain(text).lstrip("0")                  # the same Molex part is 0781715006 and 78171-5006


def carries(fields, wanted):
    """Whether a part's order number (or value) is the downloaded part, packing suffixes aside."""
    for key in ("MPN", "Manufacturer Part Number", "Value"):
        have = order_number(fields.get(key, ""))
        if len(have) >= 5 and any(have.startswith(w) or w.startswith(have) for w in wanted if len(w) >= 5):
            return True
    return False


def check(zip_path, boards, ref=None):
    footprints, symbols = read_zip(zip_path)
    wanted = [order_number(zip_path.stem)] + [order_number(name) for name in symbols]
    rows, seen = [], set()
    for board, parts in boards.items():
        for reference, fields, pads, names in parts:
            if ref != reference if ref else not carries(fields, wanted):
                continue
            key = (board, fields["footprint"], tuple(sorted(names.items())))
            if key in seen:
                continue
            seen.add(key)
            rows.append(judge(zip_path, board, reference, fields, pads, names, footprints, symbols))
    return rows


def judge(zip_path, board, reference, fields, pads, names, footprints, symbols):
    notes, state = [], "ok"
    results = [(compare(pads, theirs), name, theirs) for name, theirs in footprints.items()]
    results = [r for r in results if r[0]]
    row = {"zip": zip_path.name, "board": board, "ref": reference, "footprint": fields["footprint"], "shift": None,
           "size": None}
    if not results:
        notes.append("the zip has no KiCad footprint with our pad numbers")
        state = "look"
    else:
        (shift, size, turn, found), name, theirs = min(
            results, key=lambda r: (len(set(pads) ^ set(r[2])), r[0][0], r[0][1]))
        row |= {"shift": shift, "size": size, "theirs": name}
        twins = [f[0] for f in found if " (" in f[0]]
        only_ours = sorted(n for n in set(pads) - set(theirs) if sum(t.startswith(n + " (") for t in twins) < len(outer(pads[n])))
        only_theirs = sorted(n for n in set(theirs) - set(pads) if not any(t.endswith(f" ({n})") for t in twins))
        if twins:
            notes.append("the same pads under other numbers, ours (theirs): " + ", ".join(twins))
        if turn:
            notes.append(f"theirs is drawn turned by {turn} degrees")
        if size > SIZE or shift > SHIFT:
            state = "look"
        groups = {}
        for number, off, bigger, cover, p, q in found:
            if off > SHIFT or bigger > SIZE:
                groups.setdefault(f"ours {p[2]:.2f} x {p[3]:.2f}, theirs {q[2]:.2f} x {q[3]:.2f} mm, "
                                  f"{off:.2f} mm apart", []).append(number)
        notes += [f"pad{'s' if len(who) > 1 else ''} {', '.join(who)}: {what}" for what, who in groups.items()]
        least = min(f[3] for f in found)
        if only_theirs or only_ours or least < COVER:
            state = "DIFFERENT"
        if only_theirs:
            notes.append("pads only in theirs: " + ", ".join(only_theirs))
        if only_ours:
            notes.append("pads only in ours: " + ", ".join(only_ours))
    if symbols and names:
        pins = max(symbols.values(), key=lambda s: len(set(s) & set(names)))
        both = [n for n in sorted(names, key=lambda n: (len(n), n)) if n in pins and named(names[n], n) and named(pins[n], n)]
        other = [f"{n} {names[n]} / {pins[n]}" for n in both if not same_name(names[n], pins[n])]
        row["pins"] = f"{len(both) - len(other)} of {len(names)}" if both else "none, the pins have no names"
        if other:
            notes.append("pin names, ours / theirs: " + ", ".join(other))
            state = "look" if state == "ok" else state
    else:
        row["pins"] = "not compared"
    return row | {"state": state, "notes": notes}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("zips", nargs="+", type=Path)
    parser.add_argument("--board", action="append", type=Path, help="a board's folder or .kicad_pcb file")
    parser.add_argument("--ref", help="the part's reference on the board, when its order number is another one")
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()

    files = []
    for board in args.board or sorted(HW.glob("*/")):
        files += [board] if board.suffix == ".kicad_pcb" else sorted(board.glob("*.kicad_pcb"))
    boards = {path.stem: read_board(path) for path in files}

    if args.markdown:
        print("| Board | Ref | Our footprint | Checked against | Largest shift | Largest size difference "
              "| Same pin names | Result |\n|---|---|---|---|---|---|---|---|")
    worst = 0
    for zip_path in args.zips:
        rows = check(zip_path, boards, args.ref)
        if not rows:
            print(f"{zip_path.name}: no board carries this part (give --ref)", file=sys.stderr)
            worst = max(worst, 2)
        for row in rows:
            worst = max(worst, 1 if row["state"] == "DIFFERENT" else 0)
            shift, size = (("-" if row[k] is None else f"{row[k]:.2f} mm") for k in ("shift", "size"))
            if args.markdown:
                notes = "; ".join([row["state"]] + row["notes"])
                print(f"| {row['board']} | {row['ref']} | `{row['footprint']}` | {row['zip']} | {shift} | {size} "
                      f"| {row['pins']} | {notes} |")
            else:
                print(f"{row['state']:<10}{row['board']} {row['ref']}  {row['footprint']}  against {row['zip']}: "
                      f"shift {shift}, size {size}, pin names {row['pins']}")
                for note in row["notes"]:
                    print(f"          {note}")
    return worst


if __name__ == "__main__":
    sys.exit(main())

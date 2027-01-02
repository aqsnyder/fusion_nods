"""Diagrams of the master document, drawn from the numbers in the repository. 100 units are one inch on the page."""
import html
import re

import repo

INK, SOFT, LINE, TINT = "#1c2128", "#59626e", "#c9d0d8", "#f3f5f7"
HEAT, LOW, POWER = "#c2410c", "#0f6b78", "#7a6a12"


def clean(text):
    return re.sub(r"[*_`]|\[([^\]]*)\]\([^)]*\)", r"\1", text)


def span(text):
    """The first figure or range in a cell, as (low, high)."""
    got = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", clean(text))]
    if not got:
        return None
    two = re.match(r"\D*[\d,.]+\s*(?:-|–|to)\s*[\d,.]+", clean(text))
    return (got[0], got[1]) if two and len(got) > 1 else (got[0], got[0])


class Drawing:
    def __init__(self, width, height, label):
        self.size, self.label, self.out, self.heads = (width, height), label, [], set()

    def text(self, x, y, words, size=12, colour=INK, weight=400, anchor="start", **more):
        extra = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in more.items())
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{colour}" font-weight="{weight}" text-anchor="{anchor}"{extra}>{html.escape(words)}</text>')

    def lines(self, x, y, words, size=11, step=14, **more):
        for i, w in enumerate(words):
            self.text(x, y + i * step, w, size, **more)

    def rect(self, x, y, w, h, fill="#fff", stroke=LINE, r=4, width=1):
        self.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def path(self, d, colour=INK, width=1.4, dash=None, arrow=False, fill="none"):
        end = ""
        if arrow:
            self.heads.add(colour)
            end = f' marker-end="url(#a{colour[1:]})"'
        self.out.append(f'<path d="{d}" fill="{fill}" stroke="{colour}" stroke-width="{width}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}{end}/>')

    def box(self, x, y, w, h, title, words=(), colour=LINE, fill="#fff"):
        self.rect(x, y, w, h, fill, colour, 5, 1.4 if colour != LINE else 1)
        self.text(x + 10, y + 18, title, 12.5, weight=600)
        self.lines(x + 10, y + 34, words, 10.6, 13.5, colour=SOFT)

    def svg(self):
        w, h = self.size
        marks = "".join(f'<marker id="a{c[1:]}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0.6 8 4 0 7.4z" fill="{c}"/></marker>' for c in sorted(self.heads))
        return f'<svg class="drawing" viewBox="-1 -1 {w + 2} {h + 2}" role="img" aria-label="{html.escape(self.label)}"><defs>{marks}</defs>{"".join(self.out)}</svg>'


def system_map():
    """Every unit of the goggle, what joins them, and the way of the picture."""
    d = Drawing(970, 452, "How the parts of the goggle are joined: cameras and thermal core on the left, the main board in the middle, screens and eyes on the right, battery and buttons below")
    # sources
    d.text(0, 12, "SEE", 10, SOFT, 600, letter_spacing="1.2")
    d.box(0, 24, 188, 70, "Low-light camera, left", ["Board B: Sony IMX585,", "3840 x 2160 at 60 Hz"], LOW)
    d.box(0, 136, 188, 70, "Thermal core", ["Teledyne FLIR Boson+ 640,", "640 x 512 at 60 Hz"], HEAT)
    d.box(0, 248, 188, 70, "Low-light camera, right", ["Board B, the same as", "the left one"], LOW)
    # main board
    d.text(330, 12, "THINK", 10, SOFT, 600, letter_spacing="1.2")
    d.rect(330, 24, 330, 294, TINT, LINE, 6)
    d.text(342, 42, "Board A, main board", 12.5, weight=600)
    d.box(342, 54, 200, 148, "FPGA, Efinix Ti180", ["every pixel, in hardware"])
    d.rect(352, 98, 180, 27, "#fff", LOW, 3)
    d.text(360, 115.5, "correct, scale, map to the lens", 10.6)
    d.rect(352, 131, 180, 27, "#fff", HEAT, 3)
    d.text(360, 148.5, "contrast, enlarge 2.9x, warp", 10.6)
    d.rect(352, 164, 180, 27, "#fff", INK, 3)
    d.text(360, 181.5, "blend both, add symbols", 10.6)
    d.box(554, 54, 96, 66, "Memory", ["LPDDR4,", "noise reduction"])
    d.box(554, 136, 96, 66, "Motion", ["of the head, for", "noise reduction"])
    d.box(342, 214, 146, 92, "Microcontroller", ["buttons, light level,", "camera and screen", "settings, calibration,", "battery, updates"])
    d.box(500, 214, 150, 92, "Supplies", ["seven converters that", "start in a fixed order,", "whatever the firmware", "does"])
    d.path("M542 87H552", SOFT, 1.2, arrow=True)
    # screens and eyes
    d.text(800, 12, "SHOW", 10, SOFT, 600, letter_spacing="1.2")
    for y, side in ((24, "left"), (178, "right")):
        d.box(800, y, 170, 140, f"Display pod, {side} eye", ["Board D: supplies in", "their safe order", "Screen: 1.03 inch OLED,", "2560 x 2560", "Lens: pancake, 72° view,", "20 mm from the eye"], INK)
    # battery and buttons
    d.text(0, 356, "FEED AND CONTROL", 10, SOFT, 600, letter_spacing="1.2")
    d.box(0, 366, 250, 78, "Battery pack, rear of the helmet", ["Board E: protects, measures and charges", "four 21700 cells, USB-C, 5.4 to 8.4 V"], POWER)
    d.box(420, 366, 240, 78, "Buttons and light drivers", ["Board F: three buttons, two constant-", "current drivers"])
    d.box(800, 366, 170, 78, "Infrared lights", ["Two flood LEDs and a", "spot, 858 nm"])
    # links
    def link(x1, y1, x2, y2, words, colour, at, mid=None, **more):
        d.path(f"M{x1} {y1}H{mid}V{y2}H{x2}" if mid else f"M{x1} {y1}H{x2}", colour, 2.2, arrow=True, **more)
        d.lines(at[0], at[1], words, 10.2, 12.5, colour=colour)
    link(188, 50, 350, 111, ["39-way flex", "4 fast lanes"], LOW, (196, 66), 318)
    link(188, 171, 350, 145, ["Board C, 39-way flex", "16 bits side by side"], HEAT, (196, 186), 306)
    link(188, 283, 350, 117, ["39-way flex", "4 fast lanes"], LOW, (196, 299), 294)
    d.path("M532 178H548V128H680V94H798", INK, 2.2, arrow=True)
    d.path("M680 128V248H798", INK, 2.2, arrow=True)
    d.lines(690, 66, ["30-way micro-coax", "8 fast lanes per eye"], 10.2, 12.5, colour=INK)
    d.lines(690, 265, ["the same cable;", "it bends as the pod", "slides"], 10.2, 12.5, colour=INK)
    d.path("M250 394H300V336H575V308", POWER, 1.8, arrow=True)
    d.lines(258, 408, ["cable with 4 contacts:", "battery and its gauge"], 10.2, 12.5, colour=POWER)
    d.path("M415 364V308", SOFT, 1.6, arrow=True)
    d.text(424, 332, "20-way flat cable", 10.2, SOFT)
    d.path("M660 405H798", SOFT, 1.6, arrow=True)
    d.text(690, 398, "6 wires", 10.2, SOFT)
    return d.svg()


def bars(rows, unit, label, limit=None, width=470, name=150, step=30, high=None, digits=1):
    """Horizontal bars. rows: (name, (low, high), colour, words after the bar)."""
    top = high or max(r[1][1] for r in rows) * 1.02
    room = width - name - 92
    d = Drawing(width, step * len(rows) + 14 + (16 if limit else 0), label)
    x = lambda v: name + v / top * room
    if limit:
        d.path(f"M{x(limit[0]):.1f} 14V{step * len(rows) + 14}", SOFT, 1, "3 3")
        d.text(x(limit[0]), 10, limit[1], 9.6, SOFT, anchor="middle")
    for i, (words, (lo, hi), colour, say) in enumerate(rows):
        y = i * step + (22 if limit else 6)
        d.text(name - 10, y + 13, words, 11, anchor="end")
        d.out.append(f'<path d="M{name} {y}H{max(name + 1.5, x(lo)):.1f}V{y + 17}H{name}z" fill="{colour}"/>')
        if hi > lo:
            d.out.append(f'<path d="M{x(lo):.1f} {y}H{max(x(hi), x(lo) + 1.5):.1f}V{y + 17}H{x(lo):.1f}z" fill="{colour}" opacity="0.38"/>')
        d.text(max(x(hi), name + 2) + 7, y + 13, say or (f"{lo:g} {unit}" if lo == hi else f"{lo:g} to {hi:g} {unit}"), 11, weight=600, paint_order="stroke", stroke="#fff", stroke_width=5, stroke_linejoin="round")
    return d.svg()


def latency():
    """The delay of each way through the goggle, from the tables of docs/processing.md."""
    text = repo.section("docs/processing.md", "Latency budget")
    low, thermal = (dict((clean(r[0]).split(" at ")[0].strip(), r[1:]) for r in rows) for _, rows in repo.tables(text)[:2])
    ms = re.search(r"([\d.]+)-([\d.]+) ms", clean(low["Total"][0]))
    slow = re.search(r"(\d+)-(\d+) ms", repo.section("docs/processing.md", "Why there is no SoC in the path"))
    return bars([("Low light", (float(ms[1]), float(ms[2])), LOW, None), ("Thermal", span(thermal["Total"][0]), HEAT, None), ("Thermal, bench core", span(thermal["Total"][1]), "#d98a63", None),
                 ("A computer instead", (float(slow[1]), float(slow[2])), "#9aa3ad", None)],
                "ms", "Delay from light in to light out", (20, "limit, 20 ms"))


def mass():
    """What the head unit weighs, part by part, from docs/mechanical.md."""
    rows = [(clean(r[0]).split(":")[0], span(r[1])) for r in repo.table("docs/mechanical.md", "Mass budget (head unit)")[1] if "Total" not in r[0]]
    short = {"Rear, bottom and button covers": "Covers, small metal parts", "Thermal core with lens": "Thermal core", "Thermal window": "Windows, spot lens", "Boards A, C, F": "Boards, cables, seals", "Lens flaps": "Lens flaps",
             "Battery socket": "Battery socket", "Battery plug": "Battery plug", "Mount shoe": "Mount shoe"}
    rows = sorted(((next((s for k, s in short.items() if n.startswith(k)), n), v) for n, v in rows), key=lambda r: -r[1][0])
    return bars([(n, v, "#475569", None) for n, v in rows], "g", "Mass of the head unit by part", step=20)


def power():
    """Where the battery's power goes in the finished goggle, from docs/power.md."""
    rows = []
    for r in repo.table("docs/power.md", "Budget")[1]:
        n = clean(r[0])
        if n.startswith("Total"):
            continue
        rows.append((n.replace("Converter losses at 85-88%", "Lost in converters").replace(" at full power", "").replace("Screens at night brightness", "Screens, at night"), span(r[2]), "#b9a43a" if "light" in n else POWER, None))
    return bars(rows, "W", "Power by load", step=26)


def offset():
    """Side view: the camera stands on the eye's line of sight, ahead of it, so a near object looks larger."""
    d = Drawing(470, 150, "Side view of the eye, the camera ahead of it at the same height, and an object that fills a wider angle for the camera")
    ex, cx, y, ox, top = 34, 142, 82, 430, 34
    d.path(f"M{ex} {y}H{ox}", SOFT, 1.2, "4 3")
    for x, colour in ((ex, SOFT), (cx, LOW)):
        d.path(f"M{ox} {top}L{x} {y}L{ox} {2 * y - top}", colour, 1.2 if x == ex else 1.8, "2 3" if x == ex else None)
    d.path(f"M{ox} {top}V{2 * y - top}", HEAT, 5)
    d.out.append(f'<circle cx="{ex}" cy="{y}" r="9" fill="#fff" stroke="{INK}" stroke-width="1.5"/><circle cx="{ex + 4}" cy="{y}" r="3.4" fill="{INK}"/>')
    d.rect(cx - 26, y - 9, 26, 18, "#e2eef0", LOW, 3, 1.4)
    ahead = re.search(r"their pupils (\d+) mm ahead of the eyes", re.sub(r"\s+", " ", repo.section("docs/display-optics.md", "Layout and parallax")))[1]
    d.path(f"M{ex} 128H{cx}M{ex} 124V132M{cx} 124V132", SOFT, 1)
    d.text((ex + cx) / 2, 144, f"{ahead} mm", 10.6, SOFT, anchor="middle")
    d.text(cx - 13, y - 16, "camera", 11, LOW, 600, "middle")
    d.text(ex, y - 16, "eye", 11, INK, 600, "middle")
    d.text(ox + 10, y + 4, "object", 11, HEAT, 600)
    return d.svg()

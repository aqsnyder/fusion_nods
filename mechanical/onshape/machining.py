#!/usr/bin/env python3
"""What a shop needs for each part to make: mechanical/parts/FN-1xx.step, and for the metal ones a drawing beside it, FN-1xx.pdf.

    python3 mechanical/onshape/machining.py            # all of them
    python3 mechanical/onshape/machining.py FN-121     # one
    python3 mechanical/onshape/machining.py --keep ... # draw again from the STEP files already there

The STEP file is the geometry. The drawing carries what a STEP file can't: threads, fits, the sizes that matter with their
tolerances, the finish and what to keep bare. Every hole on a drawing is found in the STEP file, and the run stops when a
hole has no entry here, or an entry has no hole. Cast and printed parts get the STEP file alone. Needs Onshape access, OCP (pip install cadquery-ocp-novtk==7.9.3.1) and
Chromium for the PDF: chromium, or the command in CHROMIUM.
"""
import math
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

import layout
import model

OUT = pathlib.Path(__file__).resolve().parents[1] / "parts"
REV, DATE, MODEL = "0.1", "2026-12-22", "v0.10"
MATERIAL = "Aluminium 6061-T6"
FINISH = "Fine bead blast, black anodise type II (MIL-A-8625, class 2)"
BLACK = ["Matt black inside: no bright tool marks where light can reach the lens or the sensor."]
GENERAL = ["The STEP file is the geometry. Coordinates here are the STEP file's: x to the wearer's left, y backwards, z up.",
           "Sizes are after finishing.",
           "Where two walls and a floor meet in a drawn sharp corner, a radius up to 1.5 is fine."]
THREADS = ["Threads must still gauge after anodising: plug them or run a tap through."]
M16, M20, M25 = "M1.6 x 0.35 - 6H", "M2 x 0.4 - 6H", "M2.5 x 0.45 - 6H"
P = lambda x, f, z: (x, -f, z)                                  # f = ahead of the eyes, as in goggle.fs
REAR = layout.evaluate()["rear"]
H = lambda x, f, z: P(x, REAR + f, z)                           # f = ahead of the housing's rear face: for all that moves with the housing


class Part:
    """A shape with its sheet, the tables that fill up as things are drawn, and the holes still without a mark."""

    def __init__(self, number, name, path, size="A3", scale="2 : 1", material=MATERIAL, finish=FINISH):
        import drawing
        from OCP.BRepGProp import BRepGProp
        from OCP.GProp import GProp_GProps
        self.d, self.number = drawing, number
        self.shape = drawing.read(path)
        self.sheet = drawing.Sheet(size)
        self.left = drawing.holes(self.shape)
        self.sizes, self.threads, self.views, self.notes = [], [], [], []
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(self.shape, g)
        self.block = dict(number=number, name=name, material=material, finish=finish, tolerance="\u00b10.1, angles \u00b10.5\u00b0", edges="broken 0.1 to 0.2", scale=scale, rev=REV, date=DATE,
                          model=f"{number}.step, Onshape {MODEL}", mass=f"{g.Mass() * 2.70e-3:.1f} g")

    def view(self, name, at, scale=2, title=None, **more):
        v = self.d.View(self.sheet, self.shape, name, at, scale, title, **more)
        self.views.append(v)
        return v

    def size(self, what, size, *marks):
        """A size that matters: its row in the table, and a balloon per (view, point, offset)."""
        self.sizes.append((len(self.sizes) + 1, what, size))
        for v, point, to in marks:
            v.balloon(len(self.sizes), point, to)

    def take(self, diameter, axis, deep=None):
        """Holes of one size and direction in the STEP file, struck off the list of those still to be named."""
        k = "xyz".index(axis)
        mine = [h for h in self.left if abs(2 * h["r"] - diameter) < 0.006 and abs(h["axis"][k]) > 0.999 and (deep is None or abs(h["hi"] - h["lo"] - deep) < 0.06)]
        if not mine:
            sys.exit(f"{self.number}: no hole of {diameter} along {axis}")
        self.left = [h for h in self.left if h not in mine]
        return mine

    def depth(self, diameter, axis):
        """How deep the holes of that size and direction are."""
        k = "xyz".index(axis)
        return max(h["hi"] - h["lo"] for h in self.left if abs(2 * h["r"] - diameter) < 0.006 and abs(h["axis"][k]) > 0.999)

    def hole(self, mark, diameter, axis, text, use, view, turn=None, deep=None, with_=(), rim=None):
        """Holes of one kind: their row in the table and a letter beside each in the view, clear of a rim of that radius.
        with_ = other sizes on the same axis that the text names too."""
        mine = self.take(diameter, axis, deep)
        for d in with_:
            self.take(d, axis)
        length = max(h["hi"] - h["lo"] for h in mine)
        places = {tuple(round(q, 2) for q in h["at"]) for h in mine}
        self.threads.append((mark, len(places), text.format(L=f"{length:.1f}", T=f"{length - 0.7:.1f}"), use))
        size, sunk = re.match(r"M([\d.]+)", text), re.search("countersunk.* to \u2300([\\d.]+)", text)
        major = float(size[1]) / 2 if size else 2.845 / 2 if text.startswith("No. 4") else 0
        for at in sorted(places):
            view.tag(mark, at, rim or (float(sunk[1]) / 2 if sunk else diameter / 2), turn, major)

    def done(self, x, y, width=176, notes=()):
        """Tables, notes and title block; every hole must have had its mark."""
        if self.left:
            sys.exit(f"{self.number}: holes without an entry: " + "; ".join(f"{2 * h['r']:.2f} at {[round(q, 1) for q in h['at']]}" for h in self.left))
        s = self.sheet
        if self.sizes:
            rows = [(k, "\n".join(fold(what, (width - 66) / 1.28)), size) for k, what, size in self.sizes]
            y = s.table(x, y, [8, width - 66, 58], [("No.", "Sizes that matter", "Size and tolerance")] + rows) + 6
        if self.threads:
            use = 66 if width > 160 else 52
            y = s.table(x, y, [9, 9, width - 18 - use, use], [("Hole", "Qty", "What", "For")] + self.threads) + 7
        s.text(x, y, "Notes", 3, bold=True)
        threaded = any(k in row[2] for row in self.sizes + self.threads for k in ("6H", "6g", "UNC"))
        for k, line in enumerate([*notes, *GENERAL, *(THREADS if threaded else [])], 1):
            for j, part in enumerate(fold(line, width / 1.3)):
                y += 3.9
                s.text(x + 3.4 * (j > 0), y, (f"{k}. " if j == 0 else "") + part, 2.6)
        s.title_block(self.block)
        if y > s.h - 56:
            print(f"  {self.number}: the notes run into the title block ({y:.0f})")
        return s.svg()


def fold(text, width):
    lines = [""]
    for word in text.split():
        if len(lines[-1]) + len(word) > width:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


# ================================================================ the parts
def fn_101(p):
    rear = p.view("rear", (62, 74), 2, "Seen from the eye")
    side = p.view("left", (154, 88), 3, "Section A-A, 3 : 1", cut=(0, 0, 0))
    front = p.view("front", (62, 196), 2, "Seen from the front")
    top = p.view("top", (166, 205), 2, "From above")
    p.view("iso", (206, 100), 0.95)
    p.view("iso rear", (206, 262), 0.95)
    rear.cutting(side, P(0, 40, -22), P(0, 40, 28.5), "A")
    front.overall()
    top.size(P(18.3, 47.8, 0), P(18.3, 28.9, 0), 6, across=False)
    side.datum("A", P(0, 39.88, -15), (-9, -9))
    side.datum("B", P(0, 34, -17.6), (-3, -15))
    p.size("Focus thread, full to 1 mm from its shoulder; lead-in \u230037.3 x 2", "M36 x 0.75 - 6H", (side, P(0, 33, -17.6), (24, -10)))
    p.size("Seat of the display carrier, datum A", "flat 0.03", (front, P(14.6, 39.88, -5), (17, 22)))
    p.size("Thread axis (datum B) square to A", "0.05", (side, P(0, 36, 17.6), (30, 16)))
    p.size("Front pin hole, reamed, 18 long: the pod slides on it (MEC-2)", "\u23003.010 +0.008 / 0", (side, P(0, 44, 17.6), (-15, -8)))
    p.size("Rear pin hole, open in the middle", "\u23003.06 \u00b10.02", (side, P(0, 34.5, 22.8), (24, 6)))
    p.size("Rear pin hole from the front one", "9.50 \u00b10.02 back, 5.20 \u00b10.02 up")
    p.size("The two pin holes parallel", "0.02 over 18")
    p.size("Front pin hole above B and in front of A", "17.60 \u00b10.05, 4.12 \u00b10.05")
    p.size("Pocket, from A to the face of the cover", "7.92 \u00b10.05", (side, P(0, 47.8, -15.9), (-9, 11)))
    p.hole("a", 1.25, "y", M16 + ", drill 1.25 x {L} deep, thread {T}", "pod cover, through carrier and board D", front)
    p.hole("b", 2.06, "y", M25 + ", through to the pin hole", "drag set screw FN-326", rear, turn=20, rim=2.6)
    for bore in ((3.01, "x"), (3.06, "x"), (35.2, "y"), (37.3, "y")):      # nos. 4, 5 and 1, and the lead-in of 1
        p.take(*bore)
    return p.done(232, 14, notes=["Mask the front pin hole when anodising, or ream it after.", *BLACK])


def fn_102(p):
    front = p.view("front", (70, 62), 2, "Seen from the front")
    inside = p.view("rear", (165, 62), 2, "Inside", lift=9)
    side = p.view("left", (70, 200), 4, "Section A-A, 4 : 1", cut=(15.2, 0, 0))
    p.view("iso rear", (165, 195), 1.6)
    inside.cutting(side, P(15.2, 47, -19), P(15.2, 47, 16.8), "A")
    front.overall()
    p.size("Bosses that clamp board D, above the inside face", "2.00 +0.05 / 0", (side, P(15.2, 45.8, 11.9), (13, -6)))
    p.size("Ends of the four bosses in one plane", "0.03")
    p.size("Plate", "1.20 \u00b10.05", (side, P(15.2, 48.4, -3), (14, 4)))
    p.hole("a", 1.8, "y", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "M1.6 screws FN-321, heads just below the face", front)
    return p.done(232, 14)


def fn_103(p):
    eye = p.view("rear", (62, 84), 2, "Seen from the eye", lift=9)
    side = p.view("left", (170, 86), 3, "Section A-A, 3 : 1", cut=(0, 0, 0))
    p.view("iso", (62, 210), 1.6)
    p.view("iso rear", (160, 210), 1.6)
    eye.cutting(side, P(0, 20, -23), P(0, 20, 23), "A")
    eye.overall(13, turned=True)
    side.size(P(0, 37, -20.6), P(0, 19.2, -20.6), 7)
    side.datum("B", P(0, 35, 17.95), (-13, -5))
    p.size("Focus thread, datum B", "M36 x 0.75 - 6g", (side, P(0, 34, -17.95), (-17, -10)))
    p.size("Bore for lenses 1 and 2, \u230037.80, bonded", "\u230037.90 +0.03 / 0", (side, P(0, 23, 18.95), (-6, 17)))
    p.size("Bore for the field lens, \u230032.20, and its ring FN-107", "\u230032.30 +0.03 / 0", (side, P(0, 36, -16.15), (7, -17)))
    p.size("Between the seats of the two", "%.2f \u00b10.02" % gap(p, 37.9, 32.3), (side, P(0, 28.09, -18.3), (13, -15)))
    p.size("Both bores coaxial with B", "\u23000.05")
    p.size("Both seats, run-out to B", "0.02")
    p.take(37.9, "y")                                           # nos. 2 and 3
    p.take(32.3, "y")
    return p.done(232, 14, notes=["Turned; the 30 grooves of the grip are milled, R1.0.", *BLACK])


def gap(p, d1, d2):
    """Distance between the seats at the ends of two coaxial bores that open to opposite sides."""
    a, b = (next(h for h in p.d.holes(p.shape) if abs(2 * h["r"] - d) < 0.006) for d in (d1, d2))
    return max(a["lo"], b["lo"]) - min(a["hi"], b["hi"])


def fn_106(p):
    eye = p.view("rear", (66, 62), 2, "Screen side")
    front = p.view("front", (165, 62), 2, "Board side")
    side = p.view("left", (66, 198), 4, "From the side, 4 : 1")
    p.view("iso", (165, 195), 1.8)
    eye.overall()
    side.datum("A", P(16.7, 39.88, -5), (13, -5))
    p.size("Face the screen is bonded to, datum A: bare, not anodised", "flat 0.02", (eye, P(4, 39.88, 0), (0, -14)))
    p.size("Plate", "1.00 \u00b10.05", (side, P(16.7, 40.4, -9), (15, 9)))
    p.size("Ends of the four posts above A", "5.12 \u00b10.03", (side, P(15.2, 45, 10.6), (-13, 6)))
    p.size("Posts' ends in one plane, parallel to A", "0.03")
    p.size("Three ribs for thermal pads FN-115, below the posts' ends", "0.80 \u00b10.05", (front, P(12.6, 44.2, -8), (24, 6)))
    p.size("Recess for the screen's tail, floor above A; edges broken 0.2", "0.55 \u00b10.05", (front, P(3, 40.43, 10.6), (-16, 17)))
    p.hole("a", 1.7, "y", "\u23001.7 through", "M1.6 screws FN-321", front)
    return p.done(232, 14, notes=["Mask the whole screen side when anodising, and clean it: the screen's heat goes through the bond."])


def fn_107(p):
    face = p.view("rear", (75, 72), 2, "Seen from the eye", lift=9)
    side = p.view("left", (170, 78), 3, "Section A-A, 3 : 1", cut=(0, 0, 0))
    p.view("iso", (75, 190), 1.8)
    face.cutting(side, P(0, 37, -18.5), P(0, 37, 18.5), "A")
    face.overall(13, turned=True)
    p.size("Outside, in the lens cell's \u230032.30 bore", "\u230032.20 0 / -0.05", (face, P(-11.4, 37, 11.4), (13, -10)))
    p.size("Thickness, both faces parallel within 0.02", "%.2f \u00b10.05" % (p.d.box(p.shape)[1][1] - p.d.box(p.shape)[0][1]), (side, P(0, 36.5, -15), (12, 8)))
    p.size("Hole: the edge of the picture", "\u230029.0", (face, P(10.25, 37, -10.25), (-17, 9)))
    p.take(29.0, "y")
    return p.done(232, 14, notes=["Bonded in the lens cell FN-103, on the screen side of the field lens.", *BLACK])


def fn_111(p):
    rear = p.view("rear", (134, 66), 2, "Seen from behind")
    front = p.view("front", (402, 66), 2, "Seen from the front")
    below = p.view("bottom", (134, 186), 2, "From below")
    top = p.view("top", (402, 186), 2, "From above")
    cam = p.view("left", (66, 306), 2, "Section A-A, left camera", cut=(31, 0, 0))
    core = p.view("left", (194, 306), 2, "Section B-B, thermal core", cut=(0, 0, 0))
    left = p.view("left", (322, 306), 2, "Wearer's left")
    right = p.view("right", (450, 306), 2, "Wearer's right")
    p.view("iso", (112, 460), 1.7)
    p.view("iso rear", (314, 460), 1.7)
    p.view("iso below", (514, 460), 1.6)
    front.overall()
    left.overall(height=False)
    rear.cutting(cam, H(31, 20, 9.5), H(31, 20, 49.5), "A")
    rear.cutting(core, H(0, 20, 9.5), H(0, 20, 49.5), "B")
    cam.datum("A", H(31, 30, 24.5), (-9, -9))
    core.datum("B", H(0, 7, 20), (-9, 9))
    p.size("Seats of the two camera modules, datum A: one plane, flat", "0.03", (rear, H(-40.5, 30, 36), (10, -26)))
    p.size("Bores for the cameras, square to A within 0.03", "2 x \u230021.44 +0.03 / 0", (cam, H(31, 31, 44.7), (31, -10.5)))
    p.size("The two bores apart, and level with each other", "62.00 \u00b10.03, 0.03", (front, H(31, 32, 44.7), (-4, -14)), (front, H(-31, 32, 44.7), (4, -14)))
    p.size("Underside that the pod carrier FN-125 is screwed to, datum B: flat; square to A 0.03", "0.02", (below, H(0, 8.6, 20), (0, 10)))
    p.size("Dowel holes for the pod carrier, loose on its two pins: it has to come off and go back", "2 x \u23002.00 +0.07 / +0.05 x {:.1f}".format(p.depth(2.0, "z")), (below, H(17.3, 8.5, 20), (24, 5)), (below, H(-17.3, 8.5, 20), (-24, 5)))
    p.size("The two dowel holes apart; the line through them parallel to A", "34.60 \u00b10.02, 0.02")
    p.size("Camera bores above B; A in front of the dowel holes", "14.00 \u00b10.05, 21.50 \u00b10.05")
    p.size("Pocket for the thermal core, square", "21.20 +0.05 / 0", (rear, H(3, 14.7, 43.1), (-9, -14)))
    p.size("Its depth from the rear face; floor parallel to A 0.05", "13.50 \u00b10.05", (core, H(0, 14.7, 22.5), (-6, 26)))
    p.size("Bore for the thermal lens, coaxial with the pocket \u23000.05; it opens to \u230021.1 behind", "\u230020.40 +0.05 / 0", (core, H(0, 37.5, 42.7), (37, -14)))
    p.size("Groove in that \u230021.1 for O-ring FN-315, 1.90 \u00b10.05 ahead of the pocket's floor, Ra 1.6", "\u230022.60 +0.05 / 0 x 2.0 +0.1 / 0", (core, H(0, 17.6, 21.2), (-18, 21)))
    p.size("Faces of the six posts for board A, below the ceiling", "3.10 \u00b10.05, one plane 0.05", (below, H(18.0, 17, 16.9), (-13, 11)))
    p.size("Boss for the FPGA's thermal pad, 18 x 18: its face above those posts' faces", "2.10 \u00b10.05, flat 0.05", (below, H(-7, 28, 19), (-12, 36)))
    p.size("Its arm to the wearer's right and the small boss beyond it, for three converters: faces above those posts' faces", "2.35 \u00b10.05", (below, H(-18, 27.8, 19.3), (-16, 24)), (below, H(-35.4, 31, 19.3), (-10, 14)))
    p.size("Its arm to the wearer's left, for the memory: face above those posts' faces", "1.80 \u00b10.05", (below, H(14.3, 28.5, 18.7), (14, 30)))
    p.size("Posts for board F, above the side face", "2.40 \u00b10.05", (top, H(46.9, 6.4, 43.4), (5, 11)))
    p.size("Seats for the two flood light windows, bonded; \u23005.6 through behind", "\u23006.45 +0.05 / 0 x 1.0 \u00b10.05", (front, H(37, 40.5, 14.2), (6, 16)), (front, H(-37, 40.5, 14.2), (-6, 16)))
    p.size("Seat of the battery socket's plate FN-127, flat 0.03, and the bore behind it, open to the bay", "\u230013.60 \u00b10.1", (right, H(-57.7, 21.2 + 6.8 * 0.7071, 20.1 + 6.8 * 0.7071), (6, -15)))
    p.hole("a", 1.25, "y", M16 + ", drill 1.25 x {L} deep, thread {T}", "rear cover", rear)
    p.hole("b", 1.25, "z", M16 + ", drill 1.25 x {L} deep, thread {T}", "bottom cover", below)
    p.hole("k", 1.25, "x", M16 + ", drill 1.25 x {L} deep, thread {T}", "battery socket plate FN-127", right, deep=5.0)
    p.hole("c", 1.25, "x", M16 + ", drill 1.25 x {L} deep, bottoming tap", "board F and button cover", left)
    p.hole("d", 1.6, "z", M20 + ", drill 1.6 x {L} deep, bottoming tap", "bottom cover, through board A", below, deep=3.8)
    p.hole("e", 1.6, "z", M20 + ", drill 1.6 x {L} deep, bottoming tap", "board A alone", below, deep=3.9)
    p.hole("f", 2.2, "y", "\u23002.2 through, countersunk 90\u00b0 to \u23004.4", "camera modules; no eighth one", front)
    p.hole("g", 2.05, "z", M25 + ", drill 2.05 x {L} deep, thread 4.2", "mount bridge FN-126, screws FN-341", top, deep=5.0)
    p.hole("j", 2.05, "z", M25 + ", drill 2.05 x {L} deep, bottoming tap", "pod carrier FN-125, screws FN-339", below, deep=6.0)
    p.hole("h", 6.5, "y", "\u23006.50 +0.05 / 0 x {L} deep, \u23002.0 on to the pocket", "spot light barrel, bonded", front, with_=[2.0])
    p.hole("i", 2.2, "z", "\u23002.2 x {L} deep, into the pocket", "spot light's wires", below)
    for bore in ((2.0, "z"), (13.6, "x"), (6.45, "y"), (5.6, "y"), (21.44, "y"), (20.4, "y"), (22.6, "y"), (21.1, "y")):      # nos. 5, 17, 2, 10 and 11
        p.take(*bore)
    return p.done(600, 14, 230, notes=["Before cutting: check nos. 8 to 11 against Teledyne FLIR's drawing of the core.",
                                       "Mask the dowel holes when anodising, or ream them after.",
                                       "Keep the six post faces for board A bare: they ground it. Chromate them.",
                                       "Cut A and the camera bores in one setup, from the rear if the tool reaches.", *BLACK])


def fn_112(p):
    rear = p.view("rear", (112, 60), 2, "Seen from behind")
    inside = p.view("front", (112, 140), 2, "Inside")
    side = p.view("left", (45, 225), 3, "Section A-A", cut=(8.5, 0, 0))
    p.view("iso", (140, 225), 1.4)
    inside.cutting(side, H(8.5, 2, 17.5), H(8.5, 2, 50), "A")
    rear.overall()
    p.size("Pillars that cool the thermal core, above the inside face: bare", "2.00 \u00b10.05", (side, H(8.5, 3.2, 27), (-13, 8)), (inside, H(8.5, 3.2, 27), (9, 14)))
    p.size("Ends of the two pillars in one plane, flat", "0.03")
    p.size("Plate", "1.20 \u00b10.05", (side, H(8.5, 0.6, 40), (-14, 4)))
    p.hole("a", 1.8, "y", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "M1.6 screws FN-336", rear)
    return p.done(232, 14, notes=["Mask the ends of the two pillars when anodising: the core's heat goes through them."])


def fn_113(p):
    below = p.view("bottom", (118, 56), 2, "Seen from below")
    inside = p.view("top", (118, 138), 2, "Inside")
    side = p.view("front", (118, 196), 2, "Section A-A", cut=H(0, 36.2, 0))
    p.view("iso", (118, 254), 1.15)
    inside.cutting(side, H(-50.5, 36.2, 13), H(50.5, 36.2, 13), "A")
    below.overall()
    p.size("Bosses that clamp board A, above the inside face", "3.70 \u00b10.05", (side, H(19.4, 36.2, 15.3), (10, -9)), (side, H(-19.4, 36.2, 15.3), (-10, -9)))
    p.size("Ends of the four bosses in one plane", "0.05")
    p.size("Plate", "1.20 \u00b10.05", (side, H(0, 36.2, 11), (5, 12)))
    p.hole("a", 1.8, "z", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "M1.6 screws FN-327", below)
    p.hole("b", 4.3, "z", "\u23002.2 through, counterbored \u23004.3 x {L} \u00b10.05, flat bottom", "M2 screws FN-333", below, with_=[2.2])
    return p.done(232, 14)


def fn_116(p):
    front = p.view("front", (60, 72), 5, "Seen from the front", lift=12)
    side = p.view("left", (165, 72), 5, "Section A-A", cut=(15.75, 0, 0))
    p.view("iso", (60, 185), 4)
    p.view("iso rear", (150, 185), 4)
    front.cutting(side, H(15.75, 32, 35.6), H(15.75, 32, 49.2), "A")
    front.overall(13, turned=True)
    side.size(H(15.75, 40.4, 36.7), H(15.75, 30.85, 36.7), 6)
    p.size("Shank, in the housing's \u23006.50 seat", "\u23006.40 0 / -0.05", (side, H(15.75, 31.4, 45.6), (12, -12)))
    p.size("Bore for the lens (Carclo 10412) and the light's board, square to the shank's face 0.05", "\u230010.04 +0.04 / 0 x 7.2 \u00b10.05", (side, H(15.75, 37, 37.4), (-4, -16)))
    p.size("Floor under the light's board: bare", "1.20 \u00b10.05", (side, H(15.75, 33.2, 44.2), (-14, 5)))
    p.hole("a", 2.0, "y", "\u23002.0 through", "the light's two wires", front, turn=0)
    p.take(10.04, "y")                                          # no. 2
    return p.done(232, 14, notes=["Mask the floor when anodising: the light's heat goes through it.", "The groove from the floor to the hole is 2 wide and 0.8 deep: 0.4 stays under it."])


def fn_118(p):
    out = p.view("left", (70, 66), 2, "Seen from outside", lift=12)
    inside = p.view("right", (165, 66), 2, "Inside")
    side = p.view("top", (70, 165), 2, "From above")
    across = p.view("rear", (165, 172), 3, "Section A-A, 3 : 1", cut=H(0, 16.7, 0))
    p.view("iso", (70, 240), 1.5)
    out.overall(13)
    side.size(H(44.5, 31.8, 0), H(51.8, 31.8, 0), 6)
    out.cutting(across, H(51.8, 16.7, 18.5), H(51.8, 16.7, 49.5), "A")
    p.size("Faces of the four posts on board F, from the outside face", "3.90 \u00b10.05", (inside, H(47.9, 28.8, 43.4), (-14, -9)), (inside, H(47.9, 6.4, 25.2), (12, 12)))
    p.size("The four faces in one plane", "0.05")
    p.size("Holes for the silicone button caps, edges broken 0.3", "3 x \u23008.20 \u00b10.05", (out, H(51.8, 7.8, 40.4), (22, -10)))
    p.hole("a", 3.5, "x", "\u23001.7 through, counterbored \u23003.5 x {L} \u00b10.05, flat bottom", "M1.6 screws FN-335", out, with_=[1.7])
    p.take(8.2, "x")                                            # no. 3
    return p.done(232, 14)


def fn_121(p):
    rear = p.view("rear", (62, 62), 3, "Sensor side")
    side = p.view("left", (170, 62), 3, "Section A-A", cut=(0, 0, 0), lift=14)
    front = p.view("front", (62, 170), 3, "Seen from the front")
    p.view("iso", (150, 165), 1.9)
    p.view("iso rear", (150, 240), 1.9)
    rear.cutting(side, H(0, 5, -13.5), H(0, 5, 13.5), "A")
    side.overall(13)
    front.overall()
    side.datum("A", H(0, 4.8, -10), (-11, 6))
    side.datum("B", H(0, 15, -7.73), (0, 13))
    p.size("Seat of the sensor board, datum A", "flat 0.01", (rear, H(10.9, 4.8, 3), (-16, -20)))
    p.size("Lens thread, datum B", "M16 x 0.5 - 6H", (side, H(0, 17, 7.73), (0, 12)))
    p.size("B square to A", "0.02 over 23.4")
    p.size("Tube, in the housing's \u230021.44 bore; coaxial with B \u23000.03", "\u230021.40 0 / -0.03", (side, H(0, 31, 10.7), (10, -9)))
    p.size("Shoulder that rests on the housing, from A", "25.20 \u00b10.05, parallel 0.02", (side, H(0, 30, -11.2), (12, 8)))
    p.size("O-ring groove, Ra 1.6", "\u230019.70 +0.05 / 0 x 1.5 +0.1 / 0", (side, H(0, 28.35, -9.7), (22, 0)))
    p.size("Clear bore in front of the thread", "\u230018.20 \u00b10.05", (side, H(0, 23, 9.1), (4, -18)))
    p.hole("a", 1.25, "y", M16 + ", through", "sensor board, screws FN-332", rear)
    p.hole("b", 1.6, "y", M20 + ", through", "housing, screws FN-334", front)
    for bore in ((15.46, "y"), (14.8, "y"), (18.2, "y"), (19.7, "y")):      # no. 2 and its undercut, nos. 7 and 6
        p.take(*bore)
    return p.done(232, 14, notes=["Cut A, B and the tube in one setup, or turn B and the tube on a mandrel from A.", *BLACK])


def fn_122(p):
    front = p.view("front", (62, 72), 4, "Seen from the front", lift=12)
    side = p.view("left", (165, 72), 4, "Section A-A", cut=(0, 0, 0))
    p.view("iso", (62, 185), 3)
    right = p.view("left", (165, 185), 4, "From the side")
    front.cutting(side, H(0, 37, -13.3), H(0, 37, 13.3), "A")
    side.overall()
    p.size("Bore, on the lens's \u230018.0 head", "\u230018.06 +0.03 / 0", (side, H(0, 35, -9.03), (22, 4)))
    p.hole("a", 1.6, "x", M20 + ", through to the bore", "set screw FN-338", right)
    p.take(18.06, "y")                                          # no. 1
    return p.done(232, 14, notes=["Turned; the 24 grooves of the grip are milled, R0.8, open at the front."])


def fn_125(p):
    """It hangs under the housing and carries the four eye-spacing pins, so the pods' straight run depends on it alone (MEC-2)."""
    below = p.view("bottom", (123, 62), 2, "Seen from below")
    top = p.view("top", (123, 150), 2, "From above: the side on the housing")
    rear = p.view("rear", (123, 208), 2, "Seen from the eye")
    side = p.view("left", (62, 254), 2, "Section A-A", cut=(15, 0, 0))
    p.view("iso", (320, 168), 1.35)
    p.view("iso below", (172, 257), 0.85)
    rear.overall()
    top.cutting(side, P(15, 29.5, 20), P(15, 72, 20), "A")
    side.datum("A", H(15, 5.6, 20), (9, -9))
    p.size("Face on the housing, datum A", "flat 0.02", (top, H(-15.6, 5.5, 20), (-17, -19)))
    p.size("Pin holes, reamed through all four lugs in one setup, front and rear; pins FN-313 bonded", "8 x \u23003.010 +0.008 / 0", (side, P(15, 42.9, 16.6), (9, 9)), (side, P(15, 33.5, 23.9), (13, -7)))
    p.size("Rear pin holes from the front ones", "9.50 \u00b10.02 back, 5.20 \u00b10.02 up")
    p.size("All pin holes parallel to each other", "0.02 over 36")
    p.size("Front pin holes below A, parallel to it 0.05; behind the dowel holes, parallel to their line 0.05", "2.40 \u00b10.05, {:.2f} \u00b10.05".format(REAR + 8.5 - 44))
    p.size("Dowel holes, reamed; pins FN-342 pressed in", "2 x \u23002.00 +0.010 / 0, through", (below, H(17.3, 8.5, 17), (17, 9)), (below, H(-17.3, 8.5, 17), (-17, 9)))
    p.size("The two dowel holes apart", "34.60 \u00b10.02")
    p.hole("a", 2.7, "z", "\u23002.7 through, countersunk 90\u00b0 to \u23005.4", "M2.5 screws FN-339", below)
    p.take(3.01, "x")                                           # no. 2
    p.take(2.0, "z")                                            # no. 6
    return p.done(232, 14, notes=["Mask the pin and dowel holes when anodising, or ream them after.", "The four corners of the slopes and slots away from the housing may keep the tool's radius."])


def fn_126(p):
    """It carries the goggle on the shoe: the shoe's holes are the one thing here that has to be measured on the bought part first (Q-32)."""
    top = p.view("top", (66, 82), 2, "From above")
    below = p.view("bottom", (166, 82), 2, "From below: the side on the housing")
    side = p.view("left", (84, 182), 2, "Section A-A", cut=(12.7, 0, 0))
    mid = p.view("left", (84, 214), 2, "Section B-B", cut=(0, 0, 0))
    p.view("iso", (320, 124), 1.5)
    p.view("iso below", (320, 194), 1.5)
    top.overall(13)
    side.overall()
    s = layout.evaluate()
    f, x = s["shoe_screws"], s["shoe_pitch"] / 2
    top.cutting(side, P(12.7, REAR - 1, 50), P(12.7, f + 15, 50), "A")
    top.cutting(mid, P(0, REAR - 1, 50), P(0, f + 15, 50), "B")
    side.datum("A", P(12.7, REAR + 14, s["top_z"]), (0, 9))
    p.size("Face on the housing, datum A", "flat 0.03")
    p.size("Seat of the shoe, parallel to A 0.05", "{:.2f} \u00b10.05 above A".format(s["shoe_z"] - s["top_z"]), (mid, P(0, f + 9, s["shoe_z"]), (26, -6)))
    p.size("The shoe's four holes, across and front to back. Measure the bought shoe first and correct them (Q-32)", "{:.2f} x {:.2f} \u00b10.05".format(2 * x, s["shoe_depth"]), (top, P(x, f - s["shoe_depth"] / 2, 53), (24, 0)))
    p.size("Plate at the screws to the housing", "2.00 \u00b10.05", (side, P(12.7, REAR + 8, 48.4), (-6, -12)))
    p.hole("a", 2.7, "z", "\u23002.7 through, room \u23005.6 for the head", "M2.5 screws FN-341", top)
    p.hole("b", 2.3, "z", "No. 4-40 UNC-2B, drill 2.3 through", "shoe FN-312, its screws FN-329", top)
    return p.done(232, 14, notes=["The front end's underside slopes up at 24.5\u00b0 and stays out of the cameras' picture: no step below it."])


def fn_127(p):
    """It carries the battery socket. Another connector, or a correction to this one, changes this plate and not the housing."""
    f, z = 21.2, 20.1                                           # the socket's axis
    out = p.view("right", (80, 78), 5, "Seen from outside", lift=12)
    side = p.view("front", (180, 78), 5, "Section A-A", cut=H(0, f, 0))
    p.view("iso rear", (80, 208), 4)
    out.cutting(side, H(-59.7, f, z - 11), H(-59.7, f, z + 11), "A")
    out.overall(20)
    side.size(H(-59.7, f, z + 8.5), H(-57.7, f, z + 8.5), 6)
    c, s = math.cos(math.radians(70)), math.sin(math.radians(70))
    p.size("Hole for the socket, Fischer UltiMate UR02 size 07. The flat keeps it from turning", "\u23009.10 +0.10 / 0, 8.00 +0.10 / 0 over the flat", (out, H(-59.7, f + 4.55 * c, z + 4.55 * s), (-15, -20)))
    p.size("The flat lies away from the way the cable leaves: 70\u00b0 above straight ahead", "70\u00b0 \u00b11\u00b0", (out, H(-59.7, f - 3.45 * c, z - 3.45 * s), (18, 20)))
    p.size("Plate: the maker allows 3.5 at most", "2.00 \u00b10.05", (side, H(-58.7, f, z - 6.5), (16, 6)))
    p.size("Inner face, where the socket's O-ring and the housing seal; outer face under the ring nut", "flat 0.03, Ra 1.6", (side, H(-57.7, f, z + 5.4), (16, 4)))
    p.hole("a", 1.8, "x", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "M1.6 screws FN-327", out)
    p.take(9.1, "x")                                            # no. 1
    return p.done(232, 14, notes=["Check no. 1 against the maker's drawing of the socket that is bought (Q-72)."])


PARTS = {  # number: (name, studio, how to draw it, sheet size, scale)
    "FN-101": ("Pod body", "pod", fn_101, "A3", "2 : 1"), "FN-102": ("Pod cover", "pod", fn_102, "A3", "2 : 1, section 4 : 1"), "FN-103": ("Lens cell", "pod", fn_103, "A3", "2 : 1, section 3 : 1"),
    "FN-106": ("Display carrier", "pod", fn_106, "A3", "2 : 1, side 4 : 1"), "FN-107": ("Field lens retaining ring", "pod", fn_107, "A3", "2 : 1, section 3 : 1"),
    "FN-111": ("Sensor housing", "head", fn_111, "A1", "2 : 1"), "FN-112": ("Rear cover", "head", fn_112, "A3", "2 : 1, section 3 : 1"), "FN-113": ("Bottom cover", "head", fn_113, "A3", "2 : 1"),
    "FN-116": ("Spot light barrel", "head", fn_116, "A3", "5 : 1"), "FN-118": ("Button cover", "head", fn_118, "A3", "2 : 1, section 3 : 1"),
    "FN-125": ("Pod carrier", "head", fn_125, "A3", "2 : 1"), "FN-126": ("Mount bridge", "head", fn_126, "A3", "2 : 1"), "FN-127": ("Battery socket plate", "head", fn_127, "A3", "5 : 1"),
    "FN-121": ("Camera cell", "camera", fn_121, "A3", "3 : 1"), "FN-122": ("Focus ring", "camera", fn_122, "A3", "4 : 1"),
}
# made from the STEP file alone: cast in silicone (pod, head, pack) or printed in nylon (FN-131, FN-132)
PLAIN = {"FN-105": "pod", "FN-108": "head", "FN-109": "head", "FN-114": "head", "FN-120": "head", "FN-124": "head",
         "FN-131": "pack", "FN-132": "pack", "FN-134": "pack", "FN-135": "pack"}


def fetch(numbers):
    """The parts' STEP files, from Onshape."""
    import requests
    call = layout.session()
    els = model.elements(call)
    studio = {n: PLAIN.get(n) or PARTS[n][1] for n in numbers}
    ids = {key: {p.get("partNumber"): p["partId"] for p in call("GET", f"/parts{model.BASE}/e/{els[model.STUDIOS[key][0]]}")} for key in set(studio.values())}

    def one(n):
        eid = els[model.STUDIOS[studio[n]][0]]
        t = call("POST", f"/partstudios{model.BASE}/e/{eid}/translations", {"formatName": "STEP", "partIds": ids[studio[n]][n], "storeInDocument": False, "stepVersionString": "AP242"})
        while t["requestState"] == "ACTIVE":
            time.sleep(1.5)
            t = call("GET", f"/translations/{t['id']}")
        r = requests.get(f"{layout.API}/documents/d/{layout.DOC}/externaldata/{t['resultExternalDataIds'][0]}", timeout=120, headers={"Accept": "application/octet-stream", "Authorization": "Basic x"})
        r.raise_for_status()
        stamp, path = re.compile(rb"time_stamp \*/ '[^']*'"), OUT / f"{n}.step"
        if not path.exists() or stamp.sub(b"", path.read_bytes()) != stamp.sub(b"", r.content):      # leave an unchanged part's file alone
            path.write_bytes(r.content)

    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, numbers))


def draw(n):
    name, _, how, size, scale = PARTS[n]
    part = Part(n, name, OUT / f"{n}.step", size, scale)
    svg, w, h = how(part), part.sheet.w, part.sheet.h
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "sheet.html"
        page.write_text(f"<!doctype html><meta charset=utf-8><title>{n} {name}</title><style>@page{{size:{w}mm {h}mm;margin:0}}body{{margin:0}}svg{{display:block}}</style>{svg}", encoding="utf-8")
        subprocess.run([*shlex.split(os.environ.get("CHROMIUM", "chromium")), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={OUT / n}.pdf", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    return n


def main(*args):
    keep = "--keep" in args
    numbers = [a for a in args if a != "--keep"] or [*PARTS, *PLAIN]
    if not keep:
        fetch(numbers)
    for n in numbers:
        print(draw(n), PARTS[n][0]) if n in PARTS else print(n, "STEP only")


if __name__ == "__main__":
    main(*sys.argv[1:])

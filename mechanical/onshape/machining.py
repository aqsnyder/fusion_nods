#!/usr/bin/env python3
"""What a shop needs for each part to make: mechanical/parts/FN-1xx.step, and for the metal ones a drawing beside it, FN-1xx.pdf.

    python3 mechanical/onshape/machining.py            # those that have changed in Onshape since they were made last
    python3 mechanical/onshape/machining.py FN-121     # this one, if it has changed
    python3 mechanical/onshape/machining.py --all ...  # whether it has changed or not
    python3 mechanical/onshape/machining.py --keep ... # draw again from the STEP files already there; no Onshape needed

The STEP file is the geometry. The drawing carries what a STEP file can't: threads, fits, the sizes that matter with their
tolerances, the finish and what to keep bare. Every hole on a drawing is found in the STEP file, and the run stops when a
hole has no entry here, or an entry has no hole. Cast and printed parts get the STEP file alone. Needs Onshape access, OCP (pip install cadquery-ocp-novtk==7.9.3.1) and
Chromium for the PDF: chromium, or the command in CHROMIUM.
"""
import hashlib
import json
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import calls
import layout
import model

OUT = pathlib.Path(__file__).resolve().parents[1] / "parts"
MADE = OUT / "made-from.json"                       # which shape of each part in Onshape its STEP file and its drawing were made from
REV, DATE, MODEL = "0.1", "2026-12-23", "v0.14"
MATERIAL = {"6061": ("Aluminium 6061-T6", 2.70), "7075": ("Aluminium 7075-T651", 2.81)}
FINISH = "Fine bead blast, black hard anodise (MIL-A-8625 type III, class 2), 0.025 thick"
BLACK = ["Matt black inside: no bright tool marks where light can reach the lens or the sensor."]
WHERE = {True: "Coordinates here are the STEP file's: x to the wearer's left, y backwards, z up.",
         False: "Coordinates here are the STEP file's: x to the wearer's right, y towards the helmet, z up."}         # False: a part of the battery pack
GENERAL = ["Sizes are after finishing.",
           "Where two walls and a floor meet in a drawn sharp corner, a radius up to 1.5 is fine."]
BARE = ["Threads, reamed holes and what is called bare here: masked when anodising, then chemical film (MIL-DTL-5541 type II, class 3)."]
SEAL = ["Where an O-ring seals or slides (all faces with an Ra): not blasted, no marks across it, first edges smooth and without burr."]
LEAD = "Ra 0.8, first edge 0.3 x 45\u00b0"                         # of a wall that a cover's O-ring slides on
M16, M20, M25, M30 = "M1.6 x 0.35 - 6H", "M2 x 0.4 - 6H", "M2.5 x 0.45 - 6H", "M3 x 0.5 - 6H"
P = lambda x, f, z: (x, -f, z)                                  # f = ahead of the eyes, as in goggle.fs


class Part:
    """A shape with its sheet, the tables that fill up as things are drawn, and the holes still without a mark."""

    def __init__(self, number, name, path, size="A3", scale="2 : 1", metal="6061", goggle=True):
        import drawing
        from OCP.BRepGProp import BRepGProp
        from OCP.GProp import GProp_GProps
        self.d, self.number, self.goggle = drawing, number, goggle
        self.shape = drawing.read(path)
        self.flats, self.rounds = drawing.faces(self.shape)
        self.sheet = drawing.Sheet(size)
        self.left = drawing.holes(self.shape)
        self.sizes, self.threads, self.views, self.notes = [], [], [], []
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(self.shape, g)
        material, density = MATERIAL[metal]
        self.block = dict(number=number, name=name, material=material, finish=FINISH, tolerance="\u00b10.1, angles \u00b10.5\u00b0", edges="broken 0.1 to 0.2", scale=scale, rev=REV, date=DATE,
                          model=f"{number}.step, Onshape {MODEL}", mass=f"{g.Mass() * density * 1e-3:.1f} g")

    def view(self, name, at, scale=2, title=None, **more):
        v = self.d.View(self.sheet, self.shape, name, at, scale, title, **more)
        self.views.append(v)
        return v

    def size(self, what, size, *marks):
        """A size that matters: its row in the table, and a balloon per (view, point, offset)."""
        self.sizes.append((len(self.sizes) + 1, what, size))
        for v, point, to in marks:
            v.balloon(len(self.sizes), point, to)

    # what a size says is read from the STEP file: the numbers in the calls below only find the faces, and the run stops when a face isn't there
    def flat(self, axis, near):
        """The place of the flat face nearest to that one, along x, f or z."""
        best = min(self.flats[axis], key=lambda q: abs(q - near), default=1e9)
        if abs(best - near) > 0.3:
            sys.exit(f"{self.number}: no flat face at {axis} {near}")
        return best

    def apart(self, axis, a, b):
        """The distance of two flat faces."""
        return f"{abs(self.flat(axis, a) - self.flat(axis, b)):.2f}"

    def dia(self, near):
        """The diameter of a round face, inside or outside."""
        best = min(self.rounds, key=lambda q: abs(q - near), default=1e9)
        if abs(best - near) > 0.05:
            sys.exit(f"{self.number}: no round face of {near}")
        return f"\u2300{best:.2f}"

    def opening(self, what, axes, mouth, corner, *marks):
        """An opening that a cover's rim plugs into. axes = across and up; mouth = [from, to, from, to]."""
        size = [self.apart(k, *q) for k, q in zip(axes, (mouth[:2], mouth[2:]))]
        self.size(f"{what}: its O-ring seals on this wall, {LEAD}", f"{size[0]} x {size[1]}, R{corner:.2f}, +0.05 / 0", *marks)

    def rim(self, ring, axes, mouth, corner, face, end, view, groove, lip):
        """The rows of a cover's rim: its O-ring's groove, and the rim itself. axes and mouth as for its opening; face and end = along the third axis."""
        a, b, c = *axes, next(k for k in "xfz" if k not in axes)
        inner = [self.apart(k, q0 + 0.76, q1 - 0.76) for k, q0, q1 in ((a, *mouth[:2]), (b, *mouth[2:]))]
        outer = [self.apart(k, q0 + 0.05, q1 - 0.05) for k, q0, q1 in ((a, *mouth[:2]), (b, *mouth[2:]))]
        s = 1 if end > face else -1
        self.size(f"Groove for O-ring {ring}, floor to floor, Ra 0.8", f"{inner[0]} x {inner[1]}, R{corner - 0.76:.2f}, 0 / -0.06", (view, *groove))
        self.size("Its width; from the plate's inside face", f"{self.apart(c, face + s * 0.35, face + s * 1.65)} +0.1 / 0; {self.apart(c, face, face + s * 0.35)} \u00b10.03")
        self.size("Rim that plugs into the opening, and its height", f"{outer[0]} x {outer[1]}, R{corner - 0.05:.2f}, 0 / -0.05; {self.apart(c, face, end)}", (view, *lip))

    def take(self, diameter, axis, deep=None):
        """Holes of one size and direction in the STEP file, struck off the list of those still to be named. axis = x, y, z or, when it leans, its direction."""
        along = tuple(float(k == axis) for k in "xyz") if isinstance(axis, str) else self.d.unit(axis)
        mine = [h for h in self.left if abs(2 * h["r"] - diameter) < 0.006 and abs(self.d.DOT(h["axis"], along)) > 0.9999 and (deep is None or abs(h["hi"] - h["lo"] - deep) < 0.06)]
        if not mine:
            sys.exit(f"{self.number}: no hole of {diameter} along {axis}")
        self.left = [h for h in self.left if h not in mine]
        return mine

    def hole(self, mark, diameter, axis, text, use, view, turn=None, deep=None, with_=(), rim=None, qty=None):
        """Holes of one kind: their row in the table and a letter beside each in the view, clear of a rim of that radius.
        with_ = other sizes on the same axis that the text names too; qty = when two holes from opposite sides share an axis."""
        mine = self.take(diameter, axis, deep)
        for d in with_:
            self.take(d, axis)
        length = max(h["hi"] - h["lo"] for h in mine)
        places = {tuple(round(q, 2) for q in h["at"]) for h in mine}
        self.threads.append((mark, qty or len(places), text.format(L=f"{length:.1f}", T=f"{length - 0.7:.1f}"), use))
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
            rows = [(m, q, "\n".join(fold(what, (width - 18 - use) / 1.28)), "\n".join(fold(for_, use / 1.28))) for m, q, what, for_ in self.threads]
            y = s.table(x, y, [9, 9, width - 18 - use, use], [("Hole", "Qty", "What", "For")] + rows) + 7
        s.text(x, y, "Notes", 3, bold=True)
        said = " ".join(str(k) for row in self.sizes + self.threads for k in row) + " ".join(notes)
        bare = BARE if re.search("6H|6g|UNC|reamed|bare", said) else []
        for k, line in enumerate(["The STEP file is the geometry. " + WHERE[self.goggle], *notes, *GENERAL, *bare, *(SEAL if "O-ring" in said else [])], 1):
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
    rear = p.view("rear", (62, 76), 2, "Seen from the eye")
    side = p.view("left", (154, 90), 3, "Section A-A, 3 : 1", cut=P(0, 0, 0))
    front = p.view("front", (62, 200), 2, "Seen from the front")
    top = p.view("top", (166, 212), 2, "From above")
    p.view("iso", (206, 104), 0.95)
    p.view("iso rear", (206, 262), 0.95)
    rear.cutting(side, P(0, 40, -24), P(0, 40, 27), "A")
    front.overall()
    top.size(P(18.3, 49.5, 0), P(18.3, 28.9, 0), 6, across=False)
    side.datum("A", P(0, 39.88, -15), (-9, -9))
    side.datum("B", P(0, 31, 18.1), (11, 7))
    p.size("Focus thread, on the wet side", "M37 x 0.75 - 6H", (side, P(0, 31.5, -18.1), (24, -8)))
    p.size("Bore behind it that the lens cell's O-ring FN-345 turns in, coaxial with the thread \u23000.05, Ra 0.8", f"{p.dia(35.3)} +0.04 / 0 x 4.6", (side, P(0, 36, -17.65), (14, -15)))
    p.size("Step from the thread into that bore: the ring passes it", "45\u00b0, then R0.3, smooth", (side, P(0, 33.6, 17.9), (30, 17)))
    p.size("Seat of the display carrier, datum A", "flat 0.03", (front, P(14.6, 39.88, -5), (25, 6)))
    p.size("Thread axis (datum B) square to A", "0.05")
    p.size("Front pin holes, reamed, in line: the pod slides on them (MEC-2)", "\u23003.010 +0.008 / 0, 2 x 4.5", (side, P(0, 44, 18.2), (-17, -9)))
    p.size("Rear pin holes, reamed, in line", f"{p.dia(3.06)} \u00b10.02, 2 x 5.1", (side, P(0, 34.5, 22.8), (24, 4)))
    p.size("Rear pin holes from the front ones", "9.50 \u00b10.02 back, 4.60 \u00b10.02 up")
    p.size("The two axes parallel", "0.02 over 18")
    p.size("Front pin holes above B and ahead of A", "18.20 \u00b10.05, 4.12 \u00b10.05")
    p.size("From A to the face of the cover", f"{p.apart('f', 39.88, 49.5)} \u00b10.05", (side, P(0, 49.5, -22.6), (-9, 9)))
    p.opening("Opening for the pod cover", "xz", [-17.25, 17.25, -21.95, 14.4], 3.3, (front, P(17.25, 49.5, 3), (20, -4)))
    p.size("From A to the rear end. The lens cell stops here, 0.19 before its glass would reach the screen", f"{p.apart('f', 39.88, 29.54)} \u00b10.03", (side, P(0, 29.54, -19.1), (14, 8)))
    p.hole("a", 1.25, "y", M16 + ", drill 1.25 x {L} deep, thread {T}", "pod cover, screws FN-336", front, deep=3.6)
    p.hole("b", 1.25, "y", M16 + ", drill 1.25 x {L} deep, bottoming tap", "carrier and board D, screws FN-359", front, deep=2.6)
    p.hole("c", 2.06, "y", M25 + ", through to the pin hole", "drag set screw FN-326", rear, turn=20, rim=2.6)
    for bore in ((3.01, "x"), (3.06, "x"), (35.3, "y"), (36.2, "y")):      # nos. 6, 7, 2 and 1
        p.take(*bore)
    return p.done(232, 14, notes=BLACK)


def fn_102(p):
    front = p.view("front", (70, 64), 2, "Seen from the front")
    inside = p.view("rear", (170, 64), 2, "Inside", lift=9)
    side = p.view("left", (50, 204), 4, "Section A-A, 4 : 1", cut=P(0, 0, 0))
    p.view("iso rear", (155, 200), 1.6)
    inside.cutting(side, P(0, 48, -25.5), P(0, 48, 18), "A")
    front.overall(14)
    p.rim("FN-344 (41 x 1)", "xz", [-17.25, 17.25, -21.95, 14.4], 3.3, 49.5, 47.3, side, (P(0, 48.5, 13.64), (18, -7)), (P(0, 47.3, -20.8), (15, -6)))
    p.size("Plate", f"{p.apart('f', 50.7, 49.5)} \u00b10.05", (side, P(0, 50.1, 3), (-14, 5)))
    p.size("Way out of the pod cable, edges rounded R0.2", f"7.20 x {p.apart('z', -16.9, -20.3)} \u00b10.05", (front, P(3.0, 50.7, -19.9), (9, 15)))
    p.size("Face round it, where the cable's boot FN-109 is squeezed on: flat, Ra 1.6", "0.03", (front, P(-5.0, 50.7, -20.6), (-11, 14)))
    p.hole("a", 1.8, "y", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "screws FN-336, heads just below the face", front)
    p.hole("b", 1.25, "y", M16 + ", drill 1.25 x {L} deep, bottoming tap. Blind: water would come in here", "frame of the cable's boot, screws FN-336", front)
    return p.done(232, 14)


def fn_103(p):
    eye = p.view("rear", (62, 84), 2, "Seen from the eye", lift=9)
    side = p.view("left", (170, 86), 3, "Section A-A, 3 : 1", cut=P(0, 0, 0))
    p.view("iso", (62, 210), 1.6)
    p.view("iso rear", (160, 210), 1.6)
    eye.cutting(side, P(0, 20, -23), P(0, 20, 23), "A")
    eye.overall(13, turned=True)
    side.size(P(0, 37, -20.6), P(0, 18.8, -20.6), 12)
    side.datum("B", P(0, 30.5, 18.45), (-13, -5))
    p.size("Focus thread, datum B", "M37 x 0.75 - 6g", (side, P(0, 31, -18.45), (-12, 10)))
    p.size("Groove for O-ring FN-345 (33 x 1), Ra 0.8", f"{p.dia(33.8)} 0 / -0.05 x {p.apart('f', 34.4, 35.75)} +0.1 / 0", (side, P(0, 35, -16.9), (-25, 1)))
    p.size("Lands on both sides of it", f"{p.dia(35.14)} 0 / -0.04", (side, P(0, 36.5, 17.57), (-15, 6)))
    p.size("Bore for lenses 1 and 2 and the cover glass, bonded", f"{p.dia(37.9)} +0.03 / 0", (side, P(0, 22, 18.95), (-6, 17)))
    p.size("Bore for the field lens, \u230032.20, and its ring FN-107", f"{p.dia(32.3)} +0.03 / 0", (side, P(0, 36, -16.15), (7, -17)))
    p.size("Between the seats of the two", "%.2f \u00b10.02" % gap(p, 37.9, 32.3), (side, P(0, 28.09, -18.3), (13, -15)))
    p.size("Both bores and the lands coaxial with B", "\u23000.05")
    p.size("Both seats, run-out to B", "0.02")
    p.size("From the grip, which stops at the pod body, to the seat of the field lens", f"{p.apart('f', 33.994, 28.79)} \u00b10.03", (side, P(0, 28.79, 19.4), (7, -8)))
    p.take(37.9, "y")                                           # nos. 4 and 5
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
    p.size("Face the screen is bonded to, datum A: bare", "flat 0.02", (eye, P(4, 39.88, 0), (0, -14)))
    p.size("Plate", f"{p.apart('f', 39.88, 40.88)} \u00b10.05", (side, P(16.7, 40.4, -9), (15, 9)))
    p.size("Ends of the four posts above A", f"{p.apart('f', 39.88, 45)} \u00b10.03", (side, P(15.2, 45, 10.6), (-13, 6)))
    p.size("Posts' ends in one plane, parallel to A", "0.03")
    p.size("Three ribs for thermal pads FN-115, below the posts' ends", f"{p.apart('f', 45, 44.2)} \u00b10.05", (front, P(12.6, 44.2, -8), (24, 6)))
    p.size("Recess for the screen's tail, floor above A; edges broken 0.2", f"{p.apart('f', 39.88, 40.43)} \u00b10.05", (front, P(3, 40.43, 10.6), (-16, 17)))
    p.hole("a", 1.7, "y", "\u23001.7 through", "screws FN-359", front)
    return p.done(232, 14, notes=["Mask the whole screen side when anodising, and clean it: the screen's heat goes through the bond."])


def fn_107(p):
    face = p.view("rear", (75, 72), 2, "Seen from the eye", lift=9)
    side = p.view("left", (170, 78), 3, "Section A-A, 3 : 1", cut=P(0, 0, 0))
    p.view("iso", (75, 190), 1.8)
    face.cutting(side, P(0, 37, -18.5), P(0, 37, 18.5), "A")
    face.overall(13, turned=True)
    p.size("Outside, in the lens cell's \u230032.30 bore", f"{p.dia(32.2)} 0 / -0.05", (face, P(-11.4, 37, 11.4), (13, -10)))
    p.size("Thickness, both faces parallel within 0.02", f"{p.apart('f', 37, 36.15)} \u00b10.05", (side, P(0, 36.5, -15), (12, 8)))
    p.size("Hole: the edge of the picture", p.dia(29.0), (face, P(10.25, 37, -10.25), (-17, 9)))
    p.take(29.0, "y")
    return p.done(232, 14, notes=["Bonded in the lens cell FN-103, on the screen side of the field lens.", *BLACK])


def fn_111(p):
    rear = p.view("rear", (134, 66), 2, "Seen from behind")
    front = p.view("front", (402, 66), 2, "Seen from the front")
    below = p.view("bottom", (134, 192), 2, "From below")
    top = p.view("top", (402, 192), 2, "From above")
    cam = p.view("left", (66, 306), 2, "Section A-A, left camera", cut=P(31, 0, 0))
    core = p.view("left", (194, 306), 2, "Section B-B, thermal core", cut=P(0, 0, 0))
    left = p.view("left", (322, 306), 2, "Wearer's left")
    p.view("right", (450, 306), 2, "Wearer's right")
    p.view("iso", (112, 460), 1.7)
    p.view("iso rear", (314, 460), 1.7)
    p.view("iso below", (514, 460), 1.6)
    front.overall()
    left.overall(height=False)
    rear.cutting(cam, P(31, 60, -26.5), P(31, 60, 16), "A")
    rear.cutting(core, P(0, 60, -26.5), P(0, 60, 16), "B")
    cam.datum("A", P(31, 84.2, -11.8), (9, -9))
    core.datum("B", P(0, 60, 13.4), (8, -9))
    a = 84.2
    p.size("Inside face of the front wall, which both camera modules rest on, datum A: one plane, flat", "0.03", (rear, P(21.6, a, -11), (-6, 38)))
    p.size("Bores for the cameras, square to A 0.03; the module's O-ring FN-347 seals in them: Ra 0.8, first edge inside 0.3 x 45\u00b0", f"2 x {p.dia(21.44)} +0.03 / 0", (front, P(38.6, 86.2, 7.58), (-12, 10)), (front, P(-38.6, 86.2, 7.58), (12, 10)))
    p.size("The two bores apart, and level with each other", "62.00 \u00b10.03, 0.03")
    p.size("Holes for the modules' pins FN-358, from the bore's axis 9.90 \u00b10.03 to the wearer's left and down", f"2 x {p.dia(1.52)} +0.02 / 0 x 1.4", (rear, P(40.9, a, -9.9), (-18, 34)), (rear, P(-21.1, a, -9.9), (13, 34)))
    p.size("Top face, which the pod carrier and the mount bridge are screwed to, datum B: flat; square to A 0.03. Ra 0.8 where the bridge's O-ring FN-347 seals, 21 x 17 round the middle", "0.02", (top, P(27, 80, 13.4), (9, -7)))
    p.size("Dowel holes for the pod carrier, loose on its two pins: it has to come off and go back", f"2 x {p.dia(2.0)} +0.07 / +0.05 x 3.3", (top, P(17.4, 64.8, 13.4), (18, -32)), (top, P(-17.4, 64.8, 13.4), (-18, -32)))
    p.size("The two dowel holes apart; the line through them parallel to A", "34.80 \u00b10.02, 0.02")
    p.size("Camera bores below B; A ahead of the dowel holes", f"{abs(p.flat('z', 13.4)):.2f} \u00b10.05, {p.flat('f', a) - 64.8:.2f} \u00b10.05")
    p.size("Pocket for the thermal core, square", "21.20 +0.05 / 0", (rear, P(4, 60, 9.1), (-5, 16)))
    p.size("Its depth from the rear face; floor parallel to A 0.05", f"{p.apart('f', 53.9, 68.9)} \u00b10.05")
    p.size("Bore ahead of it for the core's barrel; it opens the pocket's floor but for the corners", f"{p.dia(21.1)} +0.05 / 0")
    p.size("Groove in that bore for O-ring FN-315, 1.90 \u00b10.05 ahead of the pocket's floor, Ra 1.6", f"{p.dia(22.6)} +0.05 / 0 x {p.apart('f', 70.8, 72.8)} +0.1 / 0", (core, P(0, 71.8, -12.8), (20, 31)))
    p.size("Bore for the thermal lens, coaxial with the pocket \u23000.05", f"{p.dia(20.4)} +0.05 / 0", (core, P(0, 91, 8.7), (5, 14)))
    p.size("Seat of the thermal window FN-352, square to that bore 0.03, flat 0.02", f"{p.dia(25.1)} +0.05 / 0 x {p.apart('f', 98.7, 101.5)}", (core, P(0, 99.6, -14.05), (-9, 19)))
    p.size(f"Groove in the seat for the window's O-ring FN-351 (21 x 1), {p.apart('f', 98.7, 97.95)} \u00b10.03 deep, Ra 0.8", f"{p.dia(24.2)} +0.05 / 0, {p.dia(21.5)} 0 / -0.05", (core, P(0, 97.95, 9.9), (-22, -9)))
    p.size("Thread for the window's ring FN-130", "M26 x 0.5 - 6H x 2.0", (core, P(0, 102.5, 11.2), (-17, 14)))
    p.size("Faces of the six posts for board A, below the ceiling over it: bare, they ground the board", f"{p.apart('z', -14, -17.1)} \u00b10.05, one plane 0.05", (below, P(20.5, 69.5, -17.1), (10, -13)))
    p.size("Boss for the FPGA's thermal pad, 18.4 x 18: its face above those posts' faces", f"{p.apart('z', -15, -17.1)} \u00b10.05, flat 0.05", (below, P(-4, 80, -15), (10, -7)))
    p.size("Its arm to the wearer's right and the small boss beyond it, for three converters: faces above the posts' faces", f"{p.apart('z', -14.75, -17.1)} \u00b10.05", (below, P(-18, 81.5, -14.75), (-10, 21)), (below, P(-35.4, 84, -14.75), (7, 21)))
    p.size("Its arm to the wearer's left, for the memory: face above the posts' faces", f"{p.apart('z', -15.3, -17.1)} \u00b10.05", (below, P(12, 80, -15.3), (7, -8)))
    p.size("Posts for board F, above the side face", f"{p.apart('x', 44.5, 46.9)} \u00b10.05", (left, P(46.9, 82.2, -1.8), (9, 8)))
    p.size("Seats for the two flood light windows FN-119, bonded; \u23005.6 through behind", f"2 x {p.dia(6.45)} +0.05 / 0 x {p.apart('f', 96.1, 95.1)} \u00b10.05", (front, P(33.76, 96.1, -16.7), (-12, 0)), (front, P(-33.76, 96.1, -16.7), (12, 0)))
    p.opening("Rear opening", "xz", [-43.3, 43.3, -12.9, 12.3], 3.5, (rear, P(-43.3, 53.9, 0), (22, 3)))
    p.opening("Bottom opening", "xf", [-46.5, 46.5, 66.3, 94.6], 4.6, (below, P(46.5, 80, -24.4), (18, 6)))
    p.opening("Opening at the buttons", "fz", [58.2, 85.4, -12.8, 12.7], 3.6, (left, P(51.6, 71.8, -12.8), (0, 12)))
    p.size("Way for the battery's wires, drilled at 45\u00b0 from the pocket in the top into the right-hand web; its edges rounded R0.3", p.dia(3.8), (top, P(-7.2, 75.35, 10.9), (12, 8)))
    p.hole("a", 1.25, "y", M16 + ", drill 1.25 x {L} deep, thread {T}", "rear cover, screws FN-336", rear, deep=3.4)
    p.hole("b", 1.25, "y", M16 + ", drill 1.25 x {L} deep, bottoming tap. Blind: water would come in here", "frames of the cable boots, screws FN-336", rear, deep=1.95)
    p.hole("c", 1.25, "x", M16 + ", drill 1.25 x {L} deep, bottoming tap", "button lid, screws FN-336", left, deep=2.8)
    p.hole("d", 1.25, "x", M16 + ", drill 1.25 x {L} deep, bottoming tap", "board F, screws FN-356", left, deep=3.0)
    p.hole("e", 1.6, "y", M20 + ", drill 1.6 x {L} deep, bottoming tap; \u23006.80 x 1.8 before it", "rear cover, sealing screws FN-355", rear, with_=[6.8], rim=3.4)
    p.hole("f", 1.6, "z", M20 + ", drill 1.6 x {L} deep, bottoming tap", "bottom cover, through board A, sealing screws FN-354", below, deep=3.6)
    p.hole("g", 1.6, "z", M20 + ", drill 1.6 x {L} deep, bottoming tap", "board A alone, screws FN-324", below, deep=3.9)
    p.hole("h", 2.05, "z", M25 + ", drill 2.05 x {L} deep, thread 4.2", "mount bridge, screws FN-341, and pod carrier, screws FN-339", top)
    p.hole("i", 6.5, "y", "\u23006.50 +0.05 / 0 x {L} deep, flat round it; \u23002.0 on to the inside", "spot light barrel FN-116, bonded", front, with_=[2.0])
    p.take(3.8, (1, 0, 1))                                      # no. 26
    for bore in ((2.0, "z"), (1.52, "y"), (6.45, "y"), (5.6, "y"), (21.44, "y"), (20.4, "y"), (22.6, "y"), (21.1, "y"), (24.2, "y"), (25.1, "y"), (25.46, "y")):      # nos. 6, 4, 22, 2 and 11 to 16
        p.take(*bore)
    return p.done(600, 14, 230, notes=["Before cutting: check nos. 9 to 13 against Teledyne FLIR's drawing of the core.",
                                       "Five setups, none from the wearer's right. Cut A, the camera bores and the pin holes in one of them, from the rear.",
                                       "The housing must be gas-tight: it is filled with nitrogen and tested with a vacuum. No porosity, no hole that breaks through.", *BLACK])


def fn_112(p):
    rear = p.view("rear", (112, 60), 2, "Seen from behind")
    inside = p.view("front", (112, 142), 2, "Inside", lift=9)
    side = p.view("left", (45, 228), 3, "Section A-A, 3 : 1", cut=P(8.5, 0, 0))
    p.view("iso", (140, 228), 1.4)
    inside.cutting(side, P(8.5, 55, -17), P(8.5, 55, 16.5), "A")
    rear.overall()
    p.rim("FN-348 (66 x 1)", "xz", [-43.3, 43.3, -12.9, 12.3], 3.5, 53.9, 56.1, side, (P(8.5, 54.9, 11.54), (-16, -7)), (P(8.5, 56.1, -12.2), (-14, 6)))
    p.size("Two pillars that cool the thermal core, above the inside face; ends in one plane, flat 0.03: bare", f"{p.apart('f', 53.9, 57.4)} \u00b10.05", (side, P(8.5, 57.4, -6), (-12, 3)), (inside, P(8.5, 57.4, -6), (9, 34)))
    p.size("Plate", f"{p.apart('f', 52.7, 53.9)} \u00b10.05", (side, P(8.5, 53.3, 5), (15, 4)))
    p.size("Plate over the two camera bays", f"{p.apart('f', 52.7, 53.6)} \u00b10.05", (inside, P(31, 53.6, 3), (9, -7)))
    p.hole("a", 1.8, "y", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "screws FN-336", rear)
    p.hole("b", 5.2, "y", "\u23002.36 through, counterbored \u23005.2 x {L} \u00b10.05, floor flat, Ra 1.6", "sealing screws FN-355: the O-ring under the head seals on that floor", rear, with_=[2.36])
    return p.done(232, 14)


def fn_113(p):
    below = p.view("bottom", (118, 58), 2, "Seen from below")
    inside = p.view("top", (118, 146), 2, "Inside", lift=9)
    side = p.view("front", (118, 208), 2, "Section A-A", cut=P(0, 71.2, 0), lift=12)
    p.view("iso", (118, 258), 1.1)
    inside.cutting(side, P(-52, 71.2, -20), P(52, 71.2, -20), "A")
    below.overall()
    p.rim("FN-349 (72 x 1)", "xf", [-46.5, 46.5, 66.3, 94.6], 4.6, -24.4, -22.2, side, (P(-45.74, 71.2, -23.4), (-8, -15)), (P(46.45, 71.2, -22.4), (8, -15)))
    p.size("Four bosses that clamp board A, above the inside face; ends in one plane 0.05: bare", f"{p.apart('z', -24.4, -18.7)} \u00b10.05", (side, P(20.8, 71.2, -18.7), (10, -9)), (side, P(-20.8, 71.2, -18.7), (-10, -9)))
    p.size("Plate at the rim", f"{p.apart('z', -25.6, -24.4)} \u00b10.05", (side, P(47.2, 71.2, -25), (10, 9)))
    p.size("Plate between the bosses", f"{p.apart('z', -25.6, -24.7)} \u00b10.05", (inside, P(31, 80, -24.7), (9, -7)))
    p.hole("a", 2.36, "z", "\u23002.36 through, counterbored \u23005.2 x 1.7 \u00b10.05, floor flat, Ra 1.6", "sealing screws FN-354, through board A: their O-rings seal on that floor", below, rim=2.6)
    p.hole("b", 1.6, "z", M20 + ", through; counterbored \u23005.2 x 1.7 \u00b10.05, floor flat, Ra 1.6", "port for nitrogen and the leak test, closed by sealing screw FN-355", below, rim=2.6)
    p.take(5.2, "z")
    return p.done(232, 14)


def fn_116(p):
    front = p.view("front", (60, 72), 5, "Seen from the front", lift=12)
    side = p.view("left", (165, 72), 5, "Section A-A", cut=P(15.75, 0, 0))
    p.view("iso", (60, 185), 4)
    p.view("iso rear", (150, 185), 4)
    front.cutting(side, P(15.75, 86, 1.6), P(15.75, 86, 15.2), "A")
    front.overall(13, turned=True)
    side.size(P(15.75, 94.6, 2.7), P(15.75, 85.05, 2.7), 6)
    p.size("Shank, in the housing's \u23006.50 seat", f"{p.dia(6.4)} 0 / -0.05", (side, P(15.75, 85.6, 11.6), (12, -12)))
    p.size("Bore for the lens (Carclo 10412) and the light's board, square to the shank's face 0.05", f"{p.dia(10.04)} +0.04 / 0 x {p.apart('f', 94.6, 87.4)} \u00b10.05", (side, P(15.75, 91.2, 3.4), (-4, -16)))
    p.size("Floor under the light's board: bare", f"{p.apart('f', 86.2, 87.4)} \u00b10.05", (side, P(15.75, 87.4, 10.2), (-14, 5)))
    p.hole("a", 2.0, "y", "\u23002.0 through", "the light's two wires", front, turn=0)
    p.take(10.04, "y")                                          # no. 2
    return p.done(232, 14, notes=["Mask the floor when anodising: the light's heat goes through it.", "The groove from the floor to the hole is 2 wide and 0.8 deep: 0.4 stays under it."])


def fn_118(p):
    out = p.view("left", (70, 66), 2, "Seen from outside", lift=12)
    inside = p.view("right", (166, 66), 2, "Inside")
    side = p.view("top", (70, 165), 2, "From above")
    across = p.view("rear", (166, 176), 3, "Section A-A, 3 : 1", cut=P(0, 70.9, 0))
    p.view("iso", (70, 240), 1.5)
    out.overall(13)
    side.size(P(49.4, 54.0, 0), P(54.7, 54.0, 0), 6)
    out.cutting(across, P(54.7, 70.9, -17), P(54.7, 70.9, 17), "A")
    p.rim("FN-350 (29 x 1)", "fz", [58.2, 85.4, -12.8, 12.7], 3.6, 51.6, 49.4, across, (P(50.6, 70.9, 11.94), (16, -7)), (P(49.4, 70.9, -11.6), (12, 7)))
    p.size("Plate; the middle round the keys", f"{p.apart('x', 51.6, 53.4)} \u00b10.05, {p.apart('x', 51.6, 54.7)}", (across, P(52.6, 70.9, 13.2), (-16, -4)))
    p.size("Holes for the silicone keys FN-114, a 45\u00b0 cone to \u230010.2 outside", f"3 x {p.dia(8.4)} \u00b10.05", (out, P(54.7, 60.7, 3.5), (25, 3)))
    p.size("Recesses for the keys' flanges, which are the seal: floor flat 0.02, Ra 0.8", f"3 x {p.dia(10.3)} \u00b10.05 x {p.apart('x', 51.6, 52.2)} \u00b10.03", (inside, P(51.6, 76.9, 8.5), (8, -26)))
    p.hole("a", 1.8, "x", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "screws FN-336", out)
    p.hole("b", 1.25, "x", M16 + ", drill 1.25 x {L} deep, bottoming tap. Blind: water would come in here", "key plate, screws FN-336", inside)
    p.take(8.4, "x")                                            # nos. 5 and 6
    p.take(10.3, "x")
    return p.done(232, 14)


def fn_121(p):
    rear = p.view("rear", (62, 62), 3, "Sensor side")
    side = p.view("left", (170, 62), 3, "Section A-A", cut=P(0, 0, 0), lift=14)
    front = p.view("front", (62, 172), 3, "Seen from the front")
    p.view("iso", (160, 168), 1.8)
    p.view("iso rear", (160, 243), 1.8)
    rear.cutting(side, P(0, 60, -13.5), P(0, 60, 13.5), "A")
    side.size(P(0, 89.95, -11.7), P(0, 59.0, -11.7), 18)
    front.overall()
    side.datum("A", P(0, 59.0, -10), (7, 9))
    side.datum("B", P(0, 67.5, -7.73), (0, -12))
    p.size("Seat of the sensor board, datum A", "flat 0.01", (rear, P(-3, 59.0, 10.3), (6, -14)))
    p.size("Lens thread, datum B", "M16 x 0.5 - 6H", (side, P(0, 69, 7.73), (0, 14)))
    p.size("B square to A", "0.02 over 23.4")
    p.size("Shoulder that rests on the housing, from A; parallel 0.02", f"{p.apart('f', 59.0, 84.2)} \u00b10.05", (side, P(0, 84.2, -11.3), (-9, 14)))
    p.size("Tube, in the housing's \u230021.44 bore; coaxial with B \u23000.03", f"{p.dia(21.4)} 0 / -0.03", (side, P(0, 86.0, 10.7), (-10, -13)))
    p.size("Groove in it for O-ring FN-347 (19 x 1), Ra 0.8; 0.40 \u00b10.03 ahead of the shoulder", f"{p.dia(19.9)} 0 / -0.05 x {p.apart('f', 84.6, 85.8)} +0.1 / 0", (side, P(0, 85.2, -9.95), (-24, 11)))
    p.size("Thread for the nut FN-122 and the window's cap FN-129", "M21 x 0.5 - 6g", (side, P(0, 88, 10.5), (-17, -3)))
    p.size("Front end, from A: the window's O-ring FN-318 seals on it, flat 0.02, Ra 0.8", f"{p.apart('f', 59.0, 89.95)} \u00b10.05", (side, P(0, 89.95, -9.8), (-13, 1)))
    p.size("Clear bore ahead of the lens thread", f"{p.dia(18.2)} \u00b10.05", (side, P(0, 79, 9.1), (4, 18)))
    p.size("Hole for the pin FN-358, pressed in, 9.90 \u00b10.02 to the wearer's left and down from B", "\u23001.50 -0.005 / -0.015 x 2.75", (front, P(9.9, 84.2, -9.9), (15, 10)))
    p.hole("a", 1.25, "y", M16 + ", through", "sensor board, screws FN-332", rear)
    for bore in ((15.46, "y"), (14.8, "y"), (18.2, "y"), (1.5, "y")):      # no. 2 and its undercut, nos. 9 and 10
        p.take(*bore)
    return p.done(232, 14, notes=["Cut A, B and the tube in one setup, or turn B and the tube on a mandrel from A.", *BLACK])


def fn_122(p):
    front = p.view("front", (62, 72), 4, "Seen from the front", lift=12)
    side = p.view("left", (165, 72), 4, "Section A-A", cut=P(0, 0, 0))
    p.view("iso", (62, 185), 3)
    front.cutting(side, P(0, 87, -13.3), P(0, 87, 13.3), "A")
    front.overall(13, turned=True)
    p.size("Thread, on the camera cell's tube", "M21 x 0.5 - 6H", (front, P(7.43, 87.8, 7.43), (-15, 12)))
    p.size("Thickness; the face on the housing flat 0.02", f"{p.apart('f', 86.2, 87.8)} \u00b10.05", (side, P(0, 87.0, -11.1), (14, 7)))
    p.size("Four slots for a spanner, wide and deep", f"{p.apart('x', 0.8, -0.8)} +0.1 / 0, {p.apart('f', 87.8, 87.1)}", (front, P(11, 87.8, 0.8), (13, -12)))
    p.take(21.02, "y")                                          # no. 1
    return p.done(232, 14, notes=["Two for a goggle.", "Turned; the STEP file shows the thread as a bore of its outside diameter."])


def fn_125(p):
    """It stands on the housing and carries the four eye-spacing pins, so the pods' straight run depends on it alone (MEC-2)."""
    top = p.view("top", (123, 60), 2, "From above")
    below = p.view("bottom", (123, 150), 2, "From below: the side on the housing", lift=13)
    rear = p.view("rear", (123, 212), 2, "Seen from the eye")
    side = p.view("left", (62, 257), 2, "Section A-A", cut=P(15, 0, 0))
    end = p.view("left", (150, 257), 2, "From the wearer's left")
    p.view("iso", (320, 172), 1.35)
    rear.overall()
    top.cutting(side, P(15, 29.5, 20), P(15, 69.5, 20), "A")
    side.datum("A", P(15, 62.5, 13.4), (-9, 7))
    p.size("Face on the housing, datum A", "flat 0.02", (below, P(5, 58, 13.4), (0, 20)))
    p.size("Pin holes, reamed through all four lugs in one setup, front and rear; pins FN-313 bonded", "8 x \u23003.010 +0.008 / 0", (side, P(15, 44, 16.7), (9, 9)), (side, P(15, 34.5, 24.3), (13, -7)))
    p.size("Rear pin holes from the front ones", "9.50 \u00b10.02 back, 4.60 \u00b10.02 up")
    p.size("All pin holes parallel to each other", "0.02 over 36")
    p.size("Front pin holes above A, parallel to it 0.05; behind the dowel holes, parallel to their line 0.05", f"{18.2 - p.flat('z', 13.4):.2f} \u00b10.05, 20.80 \u00b10.05")
    p.size("Dowel holes, reamed; pins FN-342 pressed in", "2 x \u23002.00 +0.010 / 0, through", (below, P(17.4, 64.8, 13.4), (17, -8)), (below, P(-17.4, 64.8, 13.4), (-17, -8)))
    p.size("The two dowel holes apart", "34.80 \u00b10.02")
    p.hole("a", 2.7, "z", "\u23002.7 through, countersunk 90\u00b0 to \u23005.4, \u23005.5 free above it", "screws FN-339", top, with_=[5.5])
    p.hole("b", 3.6, "x", "\u23003.6 x {L} deep, from both ends of the beam", "less weight", end, qty=2, turn=180)
    p.hole("c", 1.2, "y", "\u23001.2 into those, at their inner ends", "so that water runs out", rear, turn=-90)
    p.take(3.01, "x")                                           # no. 2
    p.take(2.0, "z")                                            # no. 6
    return p.done(232, 14, notes=["Its corners away from the housing may keep the tool's radius."])


def fn_126(p):
    """It carries the goggle on the shoe: the shoe's holes are the one thing here that has to be measured on the bought part first (Q-32)."""
    top = p.view("top", (66, 80), 2, "From above")
    below = p.view("bottom", (166, 80), 2, "From below: the side on the housing")
    mid = p.view("left", (296, 64), 2, "Section A-A", cut=P(0, 0, 0))
    left = p.view("left", (296, 160), 2, "Wearer's left")
    front = p.view("front", (66, 200), 2, "Seen from the front")
    rear = p.view("rear", (166, 200), 2, "Seen from the eye")
    p.view("iso", (70, 325), 1.8)
    p.view("iso rear", (180, 325), 1.8)
    p.view("iso below", (300, 300), 1.8)
    s = layout.evaluate()
    f, x, zs = s["shoe_screws"], s["shoe_pitch"] / 2, s["shoe_z"]
    top.overall()
    left.overall()
    top.cutting(mid, P(0, 65.5, 50), P(0, 125, 50), "A")
    mid.datum("A", P(0, 88, 13.4), (0, 9))
    p.size("Face on the housing, datum A: bare", "flat 0.02", (below, P(14.6, 75, 13.4), (18, 0)))
    p.size("Groove in it for O-ring FN-347 (19 x 1), Ra 0.8: its middle line; width and depth", f"19.80 x 15.00, R4.00; 1.30 +0.1 / 0 x {p.apart('z', 13.4, 14.16)} \u00b10.03", (below, P(9.9, 72.5, 14.16), (24, 24)))
    p.size("Seat of the shoe, parallel to A 0.05", f"{p.apart('z', 13.4, zs)} \u00b10.05 above A", (mid, P(0, 118, zs), (14, -8)))
    p.size("The shoe's four holes, across and front to back. Measure the bought shoe first and correct them (Q-32)", f"{2 * x:.2f} x {s['shoe_depth']:.2f} \u00b10.05", (top, P(-x, f - s["shoe_depth"] / 2, zs), (17, 12)))
    p.size("Hole for the battery socket FN-343, Fischer UltiMate UR02 size 07. The flat keeps it from turning", "\u23009.10 +0.10 / 0, 8.00 +0.10 / 0 over the flat", (rear, P(-3.2, 92, 44.2), (20, -14)))
    p.size("The flat faces the wearer's left, turned down from level; seen from the eye that is to the left", "25\u00b0 \u00b11\u00b0", (rear, P(3.13, 92, 39.54), (-22, 4)))
    p.size("Panel with that hole: the maker allows 3.5 at most. Inside, where the socket's O-ring seals, flat 0.03, Ra 1.6", f"{p.apart('f', 92, 94)} \u00b10.05", (mid, P(0, 93, 35.4), (14, 9)))
    p.size("Chamber for the socket and its wires, square to the panel 0.05. The cap's O-ring FN-366 seals in it: Ra 0.8, first edge behind the thread 45\u00b0, then R0.3", f"{p.dia(13.6)} +0.05 / 0", (mid, P(0, 103, 47.8), (-6, 13)))
    p.size("Thread for the chamber's cap FN-136", "M15 x 0.5 - 6H x 4.4", (mid, P(0, 110.5, 33.77), (-14, 9)))
    p.size("Slot for the wires, at 39.2\u00b0 to A; edges rounded R0.3", "14.0 x 6.2", (mid, P(0, 85.5, 22), (18, -4)))
    p.hole("a", 2.7, "z", "\u23002.7 through", "housing, screws FN-341", top)
    p.hole("b", 2.3, "z", "No. 4-40 UNC-2B, drill 2.3 through", "shoe FN-312, its screws FN-329", top)
    p.hole("c", 2.5, "x", M30 + ", drill 2.5 through, both in line 0.1", "pivots of the lens flaps, shoulder screws FN-363", left, qty=2)
    p.hole("d", 3.6, "z", "\u23003.6 through, edges rounded R0.5", "lanyard to the helmet", top)
    for bore in ((9.1, "y"), (13.6, "y"), (14.46, "y")):       # nos. 5, 8 and 9
        p.take(*bore)
    return p.done(402, 14, notes=["Bare: face A with its groove, the chamber and its thread. The rest is anodised.",
                                  "Check no. 5 against the maker's drawing of the socket that is bought (Q-72).",
                                  "The goggle hangs on this part: no tool marks across the root of its neck, R1.5 there and R2.5 along its edges."])


def fn_128(p):
    front = p.view("rear", (76, 52), 5, "Side of the heads")
    side = p.view("top", (76, 116), 5, "Section A-A", cut=P(0, 0, -20.1))
    p.view("iso rear", (176, 60), 4)
    front.overall(14)
    front.cutting(side, P(-42.6, 64, -20.1), P(-22.4, 64, -20.1), "A")
    p.size("Thickness; the face on the boot flat 0.03, its edges broken 0.2", f"{p.apart('f', 62.5, 64)} \u00b10.05", (side, P(-24.5, 63.3, -20.1), (12, 9)))
    p.size("Opening for the boot FN-109, edges rounded R0.2", "10.2 x 6.0", (front, P(-32.5, 62.5, -17.1), (8, 9)))
    p.hole("a", 1.8, "y", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "screws FN-336", front)
    return p.done(232, 14, notes=["Four for a goggle, all the same: two on the housing, two on the pods."])


def fn_129(p):
    front = p.view("front", (62, 72), 4, "Seen from the front", lift=12)
    side = p.view("left", (165, 72), 4, "Section A-A", cut=P(0, 0, 0))
    p.view("iso", (62, 185), 3)
    p.view("iso rear", (165, 185), 3)
    front.cutting(side, P(0, 90, -13.3), P(0, 90, 13.3), "A")
    front.overall(13, turned=True)
    side.size(P(0, 92.4, -11.5), P(0, 88.0, -11.5), 7)
    p.size("Thread, on the camera cell's tube", "M21 x 0.5 - 6H x 2.0", (side, P(0, 89.0, 10.51), (14, 12)))
    p.size("Seat of the window FN-346, coaxial with the thread \u23000.05", f"{p.dia(20.2)} +0.05 / 0", (side, P(0, 90.8, -10.1), (15, -12)))
    p.size("Its depth from the thread's end", f"{p.apart('f', 90.0, 91.71)} \u00b10.03")
    p.size("Opening for the picture, a cone to \u230020.4 outside; no burr, no sharp edge", "\u230018.50 \u00b10.05", (side, P(0, 91.71, 9.25), (-14, 9)))
    p.take(21.02, "y")                                          # nos. 1 and 2
    p.take(20.2, "y")
    return p.done(232, 14, notes=["Two for a goggle.", "Turned; the 18 grooves of the grip are milled, R0.7.", *BLACK])


def fn_130(p):
    front = p.view("front", (66, 82), 4, "Seen from the front", lift=12)
    side = p.view("left", (165, 82), 4, "Section A-A", cut=P(0, 0, 0))
    p.view("iso", (66, 198), 3)
    front.cutting(side, P(0, 103, -16.4), P(0, 103, 13.4), "A")
    p.size("Thread, in the housing's nose", "M26 x 0.5 - 6g", (front, P(-8.97, 103.5, 7.47), (-9, -17)))
    p.size("Thickness; the face on the window flat 0.01, no burr: it touches germanium", f"{p.apart('f', 101.72, 103.5)} \u00b10.05", (side, P(0, 102.6, -12.8), (14, 8)))
    p.size("Opening for the picture", f"{p.dia(20.0)} +0.1 / 0", (front, P(7.07, 103.5, -8.57), (-15, -11)))
    p.size("Two slots for a spanner, wide and deep", f"{p.apart('z', -2.3, -0.7)} +0.1 / 0, {p.apart('f', 102.7, 103.5)}", (front, P(11.3, 103.5, -0.7), (14, -12)))
    p.take(20.0, "y")                                           # no. 3
    return p.done(232, 14, notes=["Turned.", *BLACK])


def fn_131(p):
    inside = p.view("front", (122, 126), 2, "Inside, seen from outside the pack")
    outer = p.view("rear", (350, 126), 2, "Side on the helmet")
    side = p.view("left", (497, 126), 2, "Socket's side")
    chamber = p.view("left", (563, 126), 2, "Section A-A", cut=P(48.2, 0, 0))
    low = p.view("bottom", (122, 292), 2, "From below")
    p.view("top", (350, 292), 2, "From above")
    across = p.view("top", (122, 372), 2, "Section B-B, through the cells", cut=P(0, 0, 10))
    p.view("iso", (140, 495), 1.25)
    p.view("iso rear", (320, 495), 1.25)
    p.view("iso below", (490, 440), 1.25)
    inside.overall(height=False)
    outer.size(P(56.4, 10, -53.0), P(56.4, 10, 52.3), -6, across=False)
    inside.cutting(chamber, P(48.2, 10, -55), P(48.2, 10, -20), "A")
    inside.cutting(across, P(-53, 10, 10), P(53, 10, 10), "B")
    side.datum("A", P(56, 16, 8), (-9, -9))
    p.size("Face to the lid, datum A", "flat 0.05", (inside, P(-44.4, 16, -5), (-10, 3)))
    p.opening("Opening for the lid FN-132", "xz", [-43.8, 43.8, -45.8, 45.8], 3.8, (inside, P(5, 16, 45.8), (8, -12)))
    p.size("Seats of the four cells, side by side 11.10 and 32.80 from the middle, below A 3.85 and 8.05", f"4 x {p.dia(21.9)} \u00b10.1 x 70.8", (across, P(11.1, 1.25, 10), (6, 22)), (across, P(-32.8, -2.95, 10), (-9, 19)))
    p.size("Wall all round and under the cells", "1.20 \u00b10.1", (across, P(20, -1.6, 10), (6, -12)))
    p.size("Hole for the battery socket FN-367, Fischer UltiMate UR02 size 07. The flat keeps it from turning: it faces the cells", "\u23009.10 +0.10 / 0, 8.00 +0.10 / 0 over the flat", (inside, P(48.2, -4.3, -26.3), (12, -22)))
    p.size("Panel with that hole: the maker allows 3.5 at most. Below, where the socket's O-ring seals, flat 0.03, Ra 1.6", f"{p.apart('z', -26.3, -28.3)} \u00b10.05", (chamber, P(48.2, 0.9, -27.3), (-20, -9)))
    p.size("Chamber for the socket and its wires, square to the panel 0.05. The cap's O-ring FN-366 seals in it: Ra 0.8, first edge behind the thread 45\u00b0, then R0.3", f"{p.dia(13.6)} +0.05 / 0", (chamber, P(48.2, 2.5, -34), (-21, 9)))
    p.size("Thread for the chamber's cap FN-136", "M15 x 0.5 - 6H x 4.4", (chamber, P(48.2, 2.9, -45), (-21, 9)))
    p.size("Way for the wires from the chamber into the pack, drilled through the pack's opening at 50\u00b0 to A; edges rounded R0.3", p.dia(4.0), (inside, P(41.5, 4, -37.6), (-18, 10)))
    p.size("Spout for the charging cap FN-135; its end flat, Ra 0.8: O-ring FN-361 seals on it", f"M16 x 1 - 6g x {p.apart('z', -53, -47)}", (low, P(-16, 8, -53), (-14, 12)))
    p.size("Opening for the USB-C socket; room for the plug's body before it", f"{p.apart('x', -12.8, -3.2)} x {p.apart('f', 6.1, 9.9)}; {p.apart('x', -14.5, -1.5)} x {p.apart('f', 4.25, 11.75)}", (low, P(-3.2, 8, -46), (17, 14)))
    p.size("Two posts for board E, below A; ends in one plane 0.05", f"{p.apart('f', 16, 5.05)} \u00b10.05", (inside, P(17, 5.05, -35.4), (10, 9)))
    p.size("Slots for the helmet's webbing, edges rounded R0.5", f"2 x {p.apart('x', 45.8, 48.2)} x {p.apart('z', 6, 32)}", (outer, P(-47, 4.2, 22), (12.6, -14)))
    p.size("Raised place for the soft pad under board E's charger, below A", f"{p.apart('f', 16, 4.25)} \u00b10.05", (inside, P(-18.6, 4.25, -35.8), (14, -9)))
    p.hole("a", 1.6, "y", M20 + ", drill 1.6 x {L} deep, thread {T}", "lid, screws FN-333", inside, deep=6.2)
    p.hole("b", 1.6, "y", M20 + ", drill 1.6 x {L} deep, bottoming tap", "board E, screws FN-324", inside, deep=5.2)
    p.take(4.0, (0.643, 0.766, 0))                              # no. 9
    for bore in ((9.1, "z"), (13.6, "z"), (14.46, "z")):       # nos. 5, 7 and 8
        p.take(*bore)
    return p.done(600, 14, 230, notes=["Bare: the chamber and the two threads M15 and M16. The rest is anodised.",
                                       "Check no. 5 against the maker's drawing of the socket that is bought (Q-72).",
                                       "The case must be tight: no porosity, no hole that breaks through. No sharp edge inside where a cell or a wire lies."])


def fn_132(p):
    out = p.view("front", (134, 126), 2, "Seen from outside")
    inside = p.view("rear", (370, 126), 2, "Inside")
    across = p.view("bottom", (134, 276), 2, "Section A-A, through the vent", cut=P(0, 0, -36))
    p.view("iso", (140, 430), 1.7)
    p.view("iso rear", (370, 430), 1.7)
    out.overall()
    inside.cutting(across, P(-53, 15, -36), P(53, 15, -36), "A")
    p.rim("FN-360 (107 x 1)", "xz", [-43.8, 43.8, -45.8, 45.8], 3.8, 16, 13.8, across, (P(-43.04, 15, -36), (-9, -14)), (P(43.4, 13.8, -36), (9, -14)))
    p.size("Wall", "1.20 \u00b10.1", (across, P(30, 19.6, -36), (6, 13)))
    p.size("Pocket for the vent's umbrella valve FN-362 and its cover FN-138", f"{p.dia(16.0)} +0.03 / 0 x {p.apart('f', 24.3, 20.3)}", (out, P(5.7, 24.3, -30.3), (26, -16)))
    p.size("Its floor, which the valve seals on: flat 0.02, Ra 0.8; its thickness", f"{p.apart('f', 20.3, 18.8)} \u00b10.05", (across, P(6, 20.3, -36), (13, 13)))
    p.size("Hole for the valve's stem", f"{p.dia(3.2)} \u00b10.05", (out, P(0, 20.3, -37.6), (3, 26)))
    p.size("Ribs between the cells, thick", f"3 x {p.apart('x', -0.6, 0.6)}", (inside, P(0, 19, 20), (14, -12)))
    p.hole("a", 2.2, "y", "\u23002.2 through; the ear flat round it for \u23004.4", "screws FN-333", out, "out", rim=2.9)
    p.hole("b", 1.8, "y", "\u23001.8 through, on a circle of \u23007.6, no burr", "the vent's way out, under the valve", out)
    for bore in ((3.2, "y"), (16.0, "y")):                      # nos. 7 and 5
        p.take(*bore)
    return p.done(600, 14, 230)


def fn_135(p):
    top = p.view("top", (62, 70), 4, "Seen from the pack", lift=12)
    side = p.view("front", (170, 70), 4, "Section A-A", cut=P(0, 8, 0))
    p.view("iso", (62, 180), 3.5)
    p.view("iso below", (170, 180), 3.5)
    top.cutting(side, P(-18.8, 8, -47.3), P(2.8, 8, -47.3), "A")
    top.overall(13, turned=True)
    side.size(P(-17.4, 8, -47.3), P(-17.4, 8, -55.5), -7, across=False)
    p.size("Thread, on the battery tray's spout", "M16 x 1 - 6H x 6.5", (side, P(-0.0, 8, -49.5), (-16, 9)))
    p.size("Floor, which O-ring FN-361 (14 x 1) seals on: flat 0.03, Ra 0.8; its thickness", f"{p.apart('z', -53.8, -55.5)} \u00b10.1", (side, P(-11, 8, -53.8), (4, -14)))
    p.take(16.06, "z")                                          # no. 1
    return p.done(232, 14, notes=["Turned; the 18 grooves of the grip are milled, R0.7.", "The STEP file shows the thread as a bore of its outside diameter."])


def fn_136(p):
    front = p.view("front", (62, 74), 6, "Seen from outside", lift=12)
    side = p.view("left", (165, 74), 6, "Section A-A", cut=P(0, 0, 41), lift=12)
    p.view("iso", (62, 195), 5)
    p.view("iso rear", (165, 195), 5)
    front.cutting(side, P(0, 110, 32.6), P(0, 110, 49.4), "A")
    front.overall(13, turned=True)
    side.size(P(0, 112.3, 33.8), P(0, 105.4, 33.8), 7)
    p.size("Thread", "M15 x 0.5 - 6g", (side, P(0, 110, 48.21), (17, -8)))
    p.size("Nose, in the \u230013.60 chamber", f"{p.dia(13.5)} 0 / -0.04", (side, P(0, 105.75, 47.75), (13, -8)))
    p.size("Groove for O-ring FN-366 (12 x 1), Ra 0.8", f"{p.dia(12.08)} 0 / -0.05 x {p.apart('f', 106.1, 107.4)} +0.1 / 0", (side, P(0, 106.75, 34.96), (16, 12)))
    p.size("Hollow, for the wires' solder cups", f"{p.dia(9.8)} x {p.apart('f', 105.4, 110.5)}", (side, P(0, 107, 45.9), (14, 9)))
    p.size("Slot for a wide screwdriver, wide and deep", f"{p.apart('z', 40.2, 41.8)} +0.1 / 0 x {p.apart('f', 112.3, 111.2)}", (front, P(4, 112.3, 41.8), (24, -26)))
    p.take(9.8, "y")                                            # no. 4
    return p.done(232, 14, notes=["Two: one in the mount bridge, one in the battery pack."])


def fn_137(p):
    inside = p.view("right", (74, 62), 3, "Side to board F")
    out = p.view("left", (177, 62), 3, "Side to the keys")
    side = p.view(((0, 0, 1), (0, -1, 0)), (74, 134), 3, "Section A-A", cut=P(0, 0, 3.5))
    p.view("iso", (177, 165), 2.2)
    inside.overall(14)
    inside.cutting(side, P(50, 57.5, 3.5), P(50, 86, 3.5), "A")
    p.size("Thickness, flat 0.05: it squeezes the keys' flanges in the lid FN-118", f"{p.apart('x', 50.6, 51.59)} \u00b10.03", (side, P(51.1, 60.5, 3.5), (12, 8)))
    p.size("Recesses the keys come to rest in, 0.4 on, when water presses on them", f"3 x {p.dia(8.6)} \u00b10.05 x {p.apart('x', 51.59, 51.19)} \u00b10.03", (out, P(51.59, 76.9, 7.8), (-27, -4)))
    p.size("Holes for the keys' plungers", f"3 x {p.dia(5.2)} \u00b10.05", (inside, P(50.6, 76.9, 6.1), (22, -20)))
    p.hole("a", 1.8, "x", "\u23001.8 through, countersunk 90\u00b0 to \u23003.5", "screws FN-336, heads just below the face", inside)
    p.take(8.6, "x")                                            # nos. 2 and 3
    p.take(5.2, "x")
    return p.done(232, 14)


def fn_138(p):
    front = p.view("front", (62, 66), 5, "Seen from outside")
    side = p.view("left", (165, 66), 5, "From the side")
    p.view("iso", (62, 170), 4)
    front.overall(6, turned=True)
    p.size("Outside, in the lid's \u230016.00 pocket: held there by three dots of silicone DOWSIL 3145", f"{p.dia(15.96)} 0 / -0.05", (front, P(5.64, 24.25, -30.36), (16, -9)))
    p.size("Thickness", f"{p.apart('f', 24.25, 23.3)} \u00b10.05", (side, P(0, 23.8, -43.6), (14, 6)))
    p.size("Five slots, 2.4 apart, no burr", f"{p.apart('z', -36.4, -35.6)} \u00b10.05 wide", (front, P(5, 24.25, -36), (20, 9)))
    return p.done(232, 14)


PARTS = {  # number: (name, studio, how to draw it, sheet size, scale, and the metal where it isn't 6061)
    "FN-101": ("Pod body", "pod", fn_101, "A3", "2 : 1"), "FN-102": ("Pod cover", "pod", fn_102, "A3", "2 : 1, section 4 : 1"), "FN-103": ("Lens cell", "pod", fn_103, "A3", "2 : 1, section 3 : 1"),
    "FN-106": ("Display carrier", "pod", fn_106, "A3", "2 : 1, side 4 : 1"), "FN-107": ("Field lens retaining ring", "pod", fn_107, "A3", "2 : 1, section 3 : 1"),
    "FN-111": ("Sensor housing", "head", fn_111, "A1", "2 : 1"), "FN-112": ("Rear cover", "head", fn_112, "A3", "2 : 1, section 3 : 1"), "FN-113": ("Bottom cover", "head", fn_113, "A3", "2 : 1"),
    "FN-116": ("Spot light barrel", "head", fn_116, "A3", "5 : 1"), "FN-118": ("Button lid", "head", fn_118, "A3", "2 : 1, section 3 : 1"),
    "FN-121": ("Camera cell", "camera", fn_121, "A3", "3 : 1"), "FN-122": ("Camera nut", "camera", fn_122, "A3", "4 : 1"),
    "FN-125": ("Pod carrier", "head", fn_125, "A3", "2 : 1", "7075"), "FN-126": ("Mount bridge", "head", fn_126, "A2", "2 : 1", "7075"), "FN-128": ("Pod cable frame", "head", fn_128, "A3", "5 : 1", "7075"),
    "FN-129": ("Camera window cap", "camera", fn_129, "A3", "4 : 1"), "FN-130": ("Thermal window ring", "head", fn_130, "A3", "4 : 1"),
    "FN-131": ("Battery tray", "pack", fn_131, "A1", "2 : 1"), "FN-132": ("Battery lid", "pack", fn_132, "A1", "2 : 1"), "FN-135": ("Charging cap", "pack", fn_135, "A3", "4 : 1"),
    "FN-136": ("Socket chamber cap", "head", fn_136, "A3", "6 : 1"), "FN-137": ("Key plate", "head", fn_137, "A3", "3 : 1"), "FN-138": ("Vent cover", "pack", fn_138, "A3", "5 : 1"),
}
# made from the STEP file alone: cast in silicone, or printed in nylon (FN-140, FN-141)
PLAIN = {"FN-105": "pod", "FN-109": "head", "FN-114": "head", "FN-140": "head", "FN-141": "head"}


def shape(part, body):
    """A checksum of a part as Onshape describes it: its name, its material, and every face, edge and corner to 0.1 um. The numbers that Onshape gives to faces and edges are left out,
    because they can change while the part doesn't."""
    def plain(x):
        if isinstance(x, dict):
            return {k: plain(v) for k, v in sorted(x.items()) if k not in ("id", "loops", "vertices", "faceProperties", "appearancePropertyNodeId", "decalIdToDecal")}
        return [plain(v) for v in x] if isinstance(x, list) else round(x, 7) + 0.0 if isinstance(x, float) else x
    rows = sorted(json.dumps(plain(x)) for what in ("faces", "edges", "vertices") for x in body[what])
    return hashlib.sha256("\n".join([part["name"], (part.get("material") or {}).get("displayName", ""), *rows]).encode()).hexdigest()


def note(made, what, n, shape):
    made[what][n] = shape
    MADE.write_text(json.dumps({k: dict(sorted(v.items())) for k, v in made.items()}, indent=1) + "\n")


def fetch(numbers, made, every=False):
    """The STEP files of those parts that have changed since theirs was made, from Onshape."""
    call = calls.session()
    els = model.elements(call)
    now = {}
    for key in sorted({PLAIN.get(n) or PARTS[n][1] for n in numbers}):
        eid = els[model.STUDIOS[key][0]]
        bodies = {b["id"]: b for b in call("GET", f"/partstudios{model.BASE}/e/{eid}/bodydetails")["bodies"]}
        now |= {p["partNumber"]: (eid, p["partId"], shape(p, bodies[p["partId"]])) for p in call("GET", f"/parts{model.BASE}/e/{eid}") if p.get("partNumber") in numbers}
    changed = [n for n in numbers if every or made["STEP file"].get(n) != now[n][2] or not (OUT / f"{n}.step").exists()]
    with ThreadPoolExecutor(6) as pool:                         # first all the orders, because Onshape works on many at once
        jobs = list(pool.map(lambda n: call("POST", f"/partstudios{model.BASE}/e/{now[n][0]}/translations",
                                            {"formatName": "STEP", "partIds": now[n][1], "storeInDocument": False, "stepVersionString": "AP242"}), changed))
        jobs = list(pool.map(call.finished, jobs))
    OUT.mkdir(exist_ok=True)
    for n, job in zip(changed, jobs):
        raw = call.content(f"/documents/d/{layout.DOC}/externaldata/{job['resultExternalDataIds'][0]}")
        stamp, path = re.compile(rb"time_stamp \*/ '[^']*'"), OUT / f"{n}.step"
        if not path.exists() or stamp.sub(b"", path.read_bytes()) != stamp.sub(b"", raw):       # leave an unchanged part's file alone
            path.write_bytes(raw)
        note(made, "STEP file", n, now[n][2])
    print(f"{len(changed)} of {len(numbers)} parts have changed")


def draw(n):
    name, studio, how, size, scale, *metal = PARTS[n]
    part = Part(n, name, OUT / f"{n}.step", size, scale, *(metal or ["6061"]), goggle=studio != "pack")
    svg, w, h = how(part), part.sheet.w, part.sheet.h
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "sheet.html"
        page.write_text(f"<!doctype html><meta charset=utf-8><title>{n} {name}</title><style>@page{{size:{w}mm {h}mm;margin:0}}body{{margin:0}}svg{{display:block}}</style>{svg}", encoding="utf-8")
        subprocess.run([*shlex.split(os.environ.get("CHROMIUM", "chromium")), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={OUT / n}.pdf", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    return n


def main(*args):
    numbers = [a for a in args if not a.startswith("--")] or [*PARTS, *PLAIN]
    made = json.loads(MADE.read_text()) if MADE.exists() else {"STEP file": {}, "drawing": {}}
    if "--keep" not in args:
        fetch(numbers, made, "--all" in args)
        numbers = [n for n in numbers if "--all" in args or made["drawing"].get(n) != made["STEP file"][n]]       # also one whose drawing did not succeed last time
    for n in numbers:
        if n in PARTS:
            print(draw(n), PARTS[n][0])
            if n in made["STEP file"]:
                note(made, "drawing", n, made["STEP file"][n])


if __name__ == "__main__":
    main(*sys.argv[1:])

"""Drawing sheets from STEP files: projected views with hidden lines removed, sections, balloons and tables, as SVG.

Used by machining.py. Needs OCP (pip install cadquery-ocp-novtk==7.9.3.1). One SVG unit is one millimetre on the sheet.
Third-angle projection. Points on a part are given as (x, y, z) in the frame of its STEP file.
"""
import html
import math
import sys

from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.BRepGProp import BRepGProp_Face
from OCP.BRepLib import BRepLib
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.GCPnts import GCPnts_TangentialDeflection
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane
from OCP.gp import gp_Ax2, gp_Dir, gp_Pln, gp_Pnt, gp_Vec
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_WIRE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

# name: (towards the viewer, to the right). The front view is the front of the goggle, so +x (the wearer's left) is on the right.
VIEWS = {"front": ((0, -1, 0), (1, 0, 0)), "rear": ((0, 1, 0), (-1, 0, 0)), "top": ((0, 0, 1), (1, 0, 0)), "bottom": ((0, 0, -1), (1, 0, 0)),
         "left": ((1, 0, 0), (0, 1, 0)), "right": ((-1, 0, 0), (0, -1, 0)), "iso": ((0.55, -0.65, 0.52), (0.763, 0.646, 0)), "iso rear": ((-0.55, 0.65, 0.52), (-0.763, -0.646, 0)),
         "iso below": ((0.5, -0.6, -0.62), (0.768, 0.64, 0))}
SUB = lambda a, b: tuple(p - q for p, q in zip(a, b))
DOT = lambda a, b: sum(p * q for p, q in zip(a, b))
CROSS = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    n = math.sqrt(DOT(a, a))
    return tuple(p / n for p in a)


def read(path):
    r = STEPControl_Reader()
    r.ReadFile(str(path))
    r.TransferRoots()
    return r.OneShape()


def each(shape, kind):
    e = TopExp_Explorer(shape, kind)
    while e.More():
        yield e.Current()
        e.Next()


def box(shape):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, b, False, False)
    v = b.Get()
    return v[:3], v[3:]


def line_of(edge, angle=0.12, chord=0.01):
    c = BRepAdaptor_Curve(TopoDS.Edge_s(edge))
    d = GCPnts_TangentialDeflection(c, angle, chord)
    return [(d.Value(i).X(), d.Value(i).Y(), d.Value(i).Z()) for i in range(1, d.NbPoints() + 1)]


def holes(shape):
    """Round holes: [{r, axis, at, lo, hi}], with lo and hi the ends along the axis; parts of one bore are joined."""
    found = []
    for f in each(shape, TopAbs_FACE):
        s = BRepAdaptor_Surface(TopoDS.Face_s(f))
        if s.GetType() != GeomAbs_Cylinder:
            continue
        c = s.Cylinder()
        a, o = c.Axis().Direction(), c.Axis().Location()
        axis = (a.X(), a.Y(), a.Z())
        if next(q for q in axis if abs(q) > 1e-6) < 0:
            axis = tuple(-q for q in axis)
        g, p, n = BRepGProp_Face(TopoDS.Face_s(f)), gp_Pnt(), gp_Vec()
        u0, u1, v0, v1 = BRepTools.UVBounds_s(TopoDS.Face_s(f))
        g.Normal((u0 + u1) / 2, (v0 + v1) / 2, p, n)
        q = SUB((p.X(), p.Y(), p.Z()), (o.X(), o.Y(), o.Z()))
        out = SUB(q, tuple(DOT(q, axis) * k for k in axis))
        if DOT(out, (n.X(), n.Y(), n.Z())) > 0:                 # the outside of a shaft
            continue
        at = SUB((o.X(), o.Y(), o.Z()), tuple(DOT((o.X(), o.Y(), o.Z()), axis) * k for k in axis))
        ends = [DOT(q, axis) for e in each(f, TopAbs_EDGE) for q in line_of(e)]
        found.append(dict(r=round(c.Radius(), 4), axis=tuple(round(k, 5) for k in axis), at=at, lo=min(ends), hi=max(ends), turn=u1 - u0))
    out = []
    for h in found:
        twin = next((k for k in out if k["r"] == h["r"] and k["axis"] == h["axis"] and math.dist(k["at"], h["at"]) < 0.01 and h["lo"] < k["hi"] + 0.05 and k["lo"] < h["hi"] + 0.05), None)
        if twin:
            twin.update(lo=min(twin["lo"], h["lo"]), hi=max(twin["hi"], h["hi"]), turn=twin["turn"] + h["turn"])
        else:
            out.append(h)
    return [h for h in out if h["turn"] > 3.6]                  # more than half round: not a pocket's corner


def faces(shape):
    """What sizes are read from: {"x": places of the flat faces square to x, "f": the same along f = -y, "z": ...}, and the diameters of all round faces."""
    flat, round_ = {"x": set(), "f": set(), "z": set()}, set()
    for f in each(shape, TopAbs_FACE):
        s = BRepAdaptor_Surface(TopoDS.Face_s(f))
        if s.GetType() == GeomAbs_Cylinder:
            round_.add(round(2 * s.Cylinder().Radius(), 3))
        elif s.GetType() == GeomAbs_Plane:
            n, o = s.Plane().Axis().Direction(), s.Plane().Location()
            for k, sign, along, at in (("x", 1, n.X(), o.X()), ("f", -1, n.Y(), o.Y()), ("z", 1, n.Z(), o.Z())):
                if abs(along) > 0.99999:
                    flat[k].add(round(sign * at, 3))
    return flat, round_


def cones(shape):
    """Every cone, such as a sloped round edge: its smaller diameter, its larger one, and its length along the axis."""
    found = []
    for f in each(shape, TopAbs_FACE):
        s = BRepAdaptor_Surface(TopoDS.Face_s(f))
        if s.GetType() == GeomAbs_Cone:
            c, ends = s.Cone(), (s.FirstVParameter(), s.LastVParameter())
            wide = sorted(2 * abs(c.RefRadius() + v * math.sin(c.SemiAngle())) for v in ends)
            found.append((*wide, abs((ends[1] - ends[0]) * math.cos(c.SemiAngle()))))
    return found


class View:
    """One projection of a shape on the sheet. at = where the centre of the part's box goes; cut = (point, title) for a section seen from this side."""

    def __init__(self, sheet, shape, name, at, scale, title=None, cut=None, hidden=False, thin=True, lift=4):
        self.sheet, self.shape, self.at, self.scale = sheet, shape, at, scale
        n, r = VIEWS[name] if isinstance(name, str) else name
        self.n, self.r = unit(n), unit(r)
        self.u = CROSS(self.n, self.r)
        lo, hi = box(shape)
        self.centre = tuple((a + b) / 2 for a, b in zip(lo, hi))
        full = shape
        if cut:
            plane = gp_Pln(gp_Pnt(*cut), gp_Dir(*self.n))
            tool = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(plane, -400, 400, -400, 400).Face(), gp_Vec(*(400 * k for k in self.n))).Shape()
            shape = BRepAlgoAPI_Cut(shape, tool).Shape()
        algo = HLRBRep_Algo()
        algo.Add(shape)
        algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(*self.centre), gp_Dir(*self.n), gp_Dir(*self.r))))
        algo.Update()
        algo.Hide()
        to = HLRBRep_HLRToShape(algo)
        layers = [(to.HCompound, "hid"), (to.OutLineHCompound, "hid")] if hidden else []
        layers += [(to.Rg1LineVCompound, "thin")] if thin else []
        layers += [(to.VCompound, "vis"), (to.OutLineVCompound, "vis")]
        if cut:
            self.hatch(shape, plane)
        xs, ys = [], []
        for get, style in layers:
            c = get()
            if c is None or c.IsNull():
                continue
            BRepLib.BuildCurves3d_s(c)
            d = []
            for e in each(c, TopAbs_EDGE):
                pts = [self.place(p[0], p[1]) for p in line_of(e, 0.15, 0.02 / scale)]
                d.append("M" + "L".join("%.2f %.2f" % p for p in pts))
                xs += [p[0] for p in pts]
                ys += [p[1] for p in pts]
            sheet.add(f'<path class="{style}" d="{"".join(d)}"/>')
        self.box = min(xs), min(ys), max(xs), max(ys)
        if title:
            sheet.text(self.box[0], self.box[1] - lift, title, 3, bold=True)
        self.full = full

    def place(self, a, b):
        return self.at[0] + a * self.scale, self.at[1] - b * self.scale

    def __call__(self, p):
        """Sheet position of a point on the part."""
        q = SUB(p, self.centre)
        return self.place(DOT(q, self.r), DOT(q, self.u))

    def hatch(self, shape, plane, pitch=1.6):
        n = plane.Axis().Direction()
        o = plane.Location()
        for f in each(shape, TopAbs_FACE):
            s = BRepAdaptor_Surface(TopoDS.Face_s(f))
            if s.GetType() != GeomAbs_Plane:
                continue
            q = s.Plane()
            if abs(abs(q.Axis().Direction().Dot(n)) - 1) > 1e-6 or abs(DOT(SUB((q.Location().X(), q.Location().Y(), q.Location().Z()), (o.X(), o.Y(), o.Z())), self.n)) > 1e-4:
                continue
            sides = []
            for w in each(f, TopAbs_WIRE):
                for e in each(w, TopAbs_EDGE):
                    pts = [self(p) for p in line_of(e, 0.15, 0.02 / self.scale)]
                    sides += list(zip(pts, pts[1:]))
            if not sides:
                continue
            turn = [((b[0] + b[1]) / 1.41421356, (b[1] - b[0]) / 1.41421356) for s2 in sides for b in s2]
            turned = list(zip(turn[::2], turn[1::2]))
            k = math.ceil(min(p[1] for p in turn) / pitch)
            d = []
            while k * pitch < max(p[1] for p in turn):
                y = k * pitch + 1e-7
                hit = sorted(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]) for a, b in turned if (a[1] > y) != (b[1] > y))
                for x0, x1 in zip(hit[::2], hit[1::2]):
                    p0, p1 = ((x0 - y) / 1.41421356, (x0 + y) / 1.41421356), ((x1 - y) / 1.41421356, (x1 + y) / 1.41421356)
                    d.append("M%.2f %.2fL%.2f %.2f" % (*p0, *p1))
                k += 1
            self.sheet.add(f'<path class="hatch" d="{"".join(d)}"/>')

    # ------------------------------------------------ on top of the view
    def balloon(self, mark, point, to):
        """Numbered circle at the sheet offset to (dx, dy) from the point, with a leader that ends on it."""
        x, y = self(point)
        cx, cy = x + to[0], y + to[1]
        k = 1 - 2.9 / math.hypot(*to)
        self.sheet.top(f'<path class="lead" d="M{cx - to[0] * (1 - k):.2f} {cy - to[1] * (1 - k):.2f}L{x:.2f} {y:.2f}"/><circle cx="{x:.2f}" cy="{y:.2f}" r="0.45" fill="#000"/>'
                       f'<circle class="ball" cx="{cx:.2f}" cy="{cy:.2f}" r="2.9"/>')
        self.sheet.text(cx, cy + 1.1, str(mark), 3, "middle", over=True, bold=True)

    def datum(self, mark, point, to):
        x, y = self(point)
        cx, cy = x + to[0], y + to[1]
        n = math.hypot(*to)
        ux, uy = to[0] / n, to[1] / n
        self.sheet.top(f'<path class="lead" d="M{cx:.2f} {cy:.2f}L{x:.2f} {y:.2f}"/><path d="M{x:.2f} {y:.2f}L{x + 2.2 * ux - 1.2 * uy:.2f} {y + 2.2 * uy + 1.2 * ux:.2f}L{x + 2.2 * ux + 1.2 * uy:.2f} {y + 2.2 * uy - 1.2 * ux:.2f}Z" style="fill:#000"/>'
                       f'<rect class="ball" x="{cx - 2.6:.2f}" y="{cy - 2.6:.2f}" width="5.2" height="5.2"/>')
        self.sheet.text(cx, cy + 1.2, mark, 3.4, "middle", over=True, bold=True)

    def tag(self, mark, point, r, turn=None, thread=0):
        """Letter beside a hole whose rim on this side is r, and three quarters of a thin circle for the outside of its thread.
        turn = where the letter stands, in degrees; None is towards the middle of the view, "out" away from it."""
        x, y = self(point)
        if turn in (None, "out"):
            turn = math.degrees(math.atan2(y - (self.box[1] + self.box[3]) / 2, (self.box[0] + self.box[2]) / 2 - x)) + 180 * (turn == "out")
        d = max(r, thread) * self.scale + 1.9
        if thread:
            q = thread * self.scale
            c, s = q * math.cos(math.radians(-80)), q * math.sin(math.radians(-80))
            self.sheet.top(f'<path class="lead" d="M{x + c:.2f} {y - s:.2f}A{q:.2f} {q:.2f} 0 1 0 {x - q * 0.985:.2f} {y + q * 0.174:.2f}"/>')
        self.sheet.text(x + d * math.cos(math.radians(turn)), y - d * math.sin(math.radians(turn)) + 0.9, mark, 2.6, "middle", over=True, halo=True)

    def onto(self, a, b):
        """Two points, each moved onto the flat face or the end of the part that is nearest to it on the way to the other one."""
        k = max(range(3), key=lambda i: abs(a[i] - b[i]))
        there = [end[k] for end in box(self.shape)] + [-q if k == 1 else q for q in faces(self.shape)[0]["xfz"[k]]]
        out = []
        for p in (a, b):
            best = min(there, key=lambda q: abs(q - p[k]))
            if abs(best - p[k]) > 0.35:
                sys.exit(f"no flat face at {'xyz'[k]} {p[k]}, where a dimension should end")
            out.append(tuple(best if i == k else q for i, q in enumerate(p)))
        return out

    def size(self, a, b, off, text=None, across=True):
        """Dimension between two faces of the part, the nearest ones to these points: across the sheet, or up it; off = distance of the line from the view's edge."""
        (x1, y1), (x2, y2) = map(self, self.onto(a, b))
        k = self.scale
        if across:
            y = self.box[3] + off if off > 0 else self.box[1] + off
            text = text or "%.1f" % (abs(x1 - x2) / k)
            s = 1 if off > 0 else -1
            self.sheet.top(f'<path class="lead" d="M{x1:.2f} {y1 + 0.8 * s:.2f}V{y + 1.2 * s:.2f}M{x2:.2f} {y2 + 0.8 * s:.2f}V{y + 1.2 * s:.2f}M{x1:.2f} {y:.2f}H{x2:.2f}"/>' + self.arrows((x1, y), (x2, y)))
            self.sheet.text((x1 + x2) / 2, y - 0.9, text, 2.6, "middle", over=True, halo=True)
        else:
            x = self.box[2] + off if off > 0 else self.box[0] + off
            text = text or "%.1f" % (abs(y1 - y2) / k)
            s = 1 if off > 0 else -1
            self.sheet.top(f'<path class="lead" d="M{x1 + 0.8 * s:.2f} {y1:.2f}H{x + 1.2 * s:.2f}M{x2 + 0.8 * s:.2f} {y2:.2f}H{x + 1.2 * s:.2f}M{x:.2f} {y1:.2f}V{y2:.2f}"/>' + self.arrows((x, y1), (x, y2)))
            self.sheet.text(x - 0.9, (y1 + y2) / 2, text, 2.6, "middle", over=True, halo=True, turn=-90)

    @staticmethod
    def arrows(a, b):
        n = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
        if n < 6:                                               # no room between them: arrows from outside
            ux, uy = -ux, -uy
        out = ""
        for p, s in ((a, 1), (b, -1)):
            out += f'<path d="M{p[0]:.2f} {p[1]:.2f}L{p[0] + s * 2 * ux - 0.45 * uy:.2f} {p[1] + s * 2 * uy + 0.45 * ux:.2f}L{p[0] + s * 2 * ux + 0.45 * uy:.2f} {p[1] + s * 2 * uy - 0.45 * ux:.2f}Z" style="fill:#000"/>'
        return out

    def overall(self, off=6, height=True, turned=False):
        """Width under the view and height on its left; of a turned part seen along its axis, the diameter alone."""
        lo, hi = box(self.full)
        corners = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        along = lambda axis: (min(corners, key=lambda p: DOT(p, axis)), max(corners, key=lambda p: DOT(p, axis)))
        a, b = along(self.r)
        self.size(a, b, off, "\u2300%.1f" % DOT(SUB(b, a), self.r) if turned else None)
        if height and not turned:
            self.size(*along(self.u), -off, across=False)

    def cutting(self, section, a, b, mark):
        """The line of a section on this view, from a to b, with arrows the way the section is looked at."""
        (x1, y1), (x2, y2) = self(a), self(b)
        ux, uy = -DOT(section.n, self.r), DOT(section.n, self.u)
        self.sheet.top(f'<path class="cut" d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}"/>')
        for x, y in ((x1, y1), (x2, y2)):
            tx, ty = x + 6 * ux, y + 6 * uy
            self.sheet.top(f'<path class="vis" d="M{x:.2f} {y:.2f}L{tx:.2f} {ty:.2f}"/><path d="M{tx:.2f} {ty:.2f}L{tx - 2.4 * ux - 0.8 * uy:.2f} {ty - 2.4 * uy + 0.8 * ux:.2f}'
                           f'L{tx - 2.4 * ux + 0.8 * uy:.2f} {ty - 2.4 * uy - 0.8 * ux:.2f}Z" style="fill:#000"/>')
            self.sheet.text(tx + 2.4 * ux, ty + 2.4 * uy + 1.2, mark, 3.4, "middle", over=True, bold=True)


class Sheet:
    SIZES = {"A3": (420, 297), "A2": (594, 420), "A1": (841, 594)}
    STYLE = """path{fill:none;stroke-linejoin:round;stroke-linecap:round}.vis{stroke:#000;stroke-width:.32}.thin{stroke:#555;stroke-width:.12}.hid{stroke:#555;stroke-width:.15;stroke-dasharray:1.6 .9}
.hatch{stroke:#444;stroke-width:.1}.lead{stroke:#000;stroke-width:.16}.cut{stroke:#000;stroke-width:.3;stroke-dasharray:7 1.4 1.4 1.4}.ball{fill:#fff;stroke:#000;stroke-width:.25}
.halo{paint-order:stroke;stroke:#fff;stroke-width:.9;stroke-linejoin:round}.grid{stroke:#000;stroke-width:.18}.frame{stroke:#000;stroke-width:.5}text{fill:#000}"""

    def __init__(self, size="A3"):
        self.size, (self.w, self.h) = size, self.SIZES[size]
        self.body, self.over = [], []

    def add(self, s):
        self.body.append(s)

    def top(self, s):
        self.over.append(s)

    def text(self, x, y, s, size=2.6, anchor="start", bold=False, over=False, halo=False, turn=0):
        s = html.escape(str(s))
        (self.over if over else self.body).append(
            f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}"' + (' font-weight="700"' if bold else "") + (' class="halo"' if halo else "")
            + (f' transform="rotate({turn} {x:.2f} {y:.2f})"' if turn else "") + f">{s}</text>")

    def table(self, x, y, widths, rows, title=None, row=4.3, head=True, size=2.6):
        """Rows of cells; the first row is the heading. Returns the y under the table."""
        if title:
            self.text(x, y - 1.6, title, 3, bold=True)
        w = sum(widths)
        for i, cells in enumerate(rows):
            lines = max(str(c).count("\n") + 1 for c in cells)
            h = row + (lines - 1) * (size + 0.7)
            self.add(f'<path class="grid" d="M{x} {y:.2f}h{w}v{h:.2f}h-{w}z"/>')
            cx = x
            for c, cw in zip(cells, widths):
                if cx > x:
                    self.add(f'<path class="grid" d="M{cx} {y:.2f}v{h:.2f}"/>')
                for k, part in enumerate(str(c).split("\n")):
                    self.text(cx + 1.2, y + 3.1 + k * (size + 0.7), part, size, bold=head and i == 0)
                cx += cw
            y += h
        return y

    def title_block(self, d):
        """The frame, and the block in the lower right corner. d: number, name, material, finish, tolerance, scale, rev, date, model, mass."""
        self.add(f'<path class="frame" d="M8 8H{self.w - 8}V{self.h - 8}H8Z"/>')
        w, h = 176, 47
        x, y = self.w - 8 - w, self.h - 8 - h
        self.add(f'<path class="frame" d="M{x} {y}h{w}v{h}h-{w}z"/><path class="grid" d="M{x} {y + 15}h{w}M{x} {y + 23}h{w}M{x} {y + 31}h{w}M{x} {y + 39}h{w}M{x + 132} {y}v{h}M{x + 88} {y + 31}v16M{x + 44} {y + 39}v8"/>')
        cell = lambda dx, dy, name, value, size=2.8: (self.text(x + dx + 1.2, y + dy + 2.6, name, 1.8), self.text(x + dx + 1.2, y + dy + 6.3, value, size))
        self.text(x + 3, y + 7.4, d["name"], 5.4, bold=True)
        self.text(x + 3, y + 12.6, "Fusion goggle, github.com/aqsnyder/fusion_nods", 2.6)
        self.text(x + 134, y + 7.6, d["number"], 6, bold=True)
        self.text(x + 134, y + 12.6, f"Revision {d['rev']}, {d['date']}", 2.6)
        cell(0, 15, "Material", d["material"])
        cell(0, 23, "Finish", d["finish"], 2.5)
        cell(0, 31, "Tolerance where none is given", d["tolerance"], 2.5)
        cell(88, 31, "Edges", d["edges"], 2.5)
        cell(132, 15, "Scale", d["scale"])
        cell(132, 23, "Mass", d["mass"])
        cell(132, 31, "Units", "millimetres")
        cell(0, 39, "Drawn from", d["model"], 2.4)
        cell(44, 39, "Threads", d.get("threads", "ISO 965, as listed"), 2.4)
        cell(88, 39, "Projection", "third angle", 2.4)
        cx, cy = x + 124, y + 43
        self.add(f'<g stroke="#000" stroke-width=".25" fill="none"><circle cx="{cx}" cy="{cy}" r="2.2"/><circle cx="{cx}" cy="{cy}" r="1.1"/><path d="M{cx - 11} {cy - 1.1}l6 -1.1v4.4l-6 -1.1z"/></g>')
        cell(132, 39, "Sheet", f"{d.get('sheet', '1 of 1')}, {self.size}", 2.4)

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" viewBox="0 0 {self.w} {self.h}" font-family="Liberation Sans, Arial, sans-serif">'
                f"<style>{self.STYLE}</style><rect width='{self.w}' height='{self.h}' fill='#fff'/>" + "\n".join(self.body + self.over) + "</svg>")

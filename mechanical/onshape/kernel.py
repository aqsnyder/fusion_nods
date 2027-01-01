"""The functions of Onshape's standard library that goggle.fs calls, on Open CASCADE instead of Onshape's own geometry.

Used by local.py through featurescript.py. The names and arguments are Onshape's (https://cad.onshape.com/FsDoc/library.html), so they are not explained
again here. Lengths are plain numbers in mm, angles in radians, masses in grams. Needs OCP (pip install cadquery-ocp-novtk==7.9.3.1) and numpy.
"""
import functools
import math

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse, BRepAlgoAPI_Splitter
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeVertex, BRepBuilderAPI_MakeWire, BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepFilletAPI import BRepFilletAPI_MakeChamfer, BRepFilletAPI_MakeFillet
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCone, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism, BRepPrimAPI_MakeRevol, BRepPrimAPI_MakeSphere
from OCP.GC import GC_MakeArcOfCircle
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Cylinder, GeomAbs_Line, GeomAbs_Plane
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Lin, gp_Pln, gp_Pnt, gp_Trsf, gp_Vec
from OCP.GProp import GProp_GProps
from OCP.ShapeAnalysis import ShapeAnalysis_FreeBounds
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.TColgp import TColgp_HArray1OfPnt
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_IN, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp, TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopTools import TopTools_HSequenceOfShape, TopTools_IndexedDataMapOfShapeListOfShape, TopTools_ListOfShape

from featurescript import Names, Vector

NEAR = 1e-5                                         # mm: closer than that is the same place
EntityType, BodyType, BoundingType, BooleanOperationType, ChamferType, EdgeConvexityType, PropertyType = map(
    Names, ("EntityType", "BodyType", "BoundingType", "BooleanOperationType", "ChamferType", "EdgeConvexityType", "PropertyType"))
millimeter, centimeter, gram, radian, degree, PI = 1.0, 10.0, 1.0, 1.0, math.pi / 180, math.pi


class Failed(Exception):
    """Something that can't be built, such as a radius with no room for it."""


# ---------------------------------------------------------------- plain calculation
sqrt, sin, cos, tan, asin, atan2 = math.sqrt, math.sin, math.cos, math.tan, math.asin, math.atan2
_abs, _min, _max = abs, min, max


def abs(x): return _abs(x)
def min(*x): return _min(*x)
def max(*x): return _max(*x)
def vector(*x): return Vector(x)
def dot(a, b): return sum(p * q for p, q in zip(a, b, strict=True))
def norm(a): return math.sqrt(dot(a, a))
def normalize(a): return a / norm(a)
def size(x): return len(x)
def append(x, one): return [*x, one]
def reverse(x): return list(x)[::-1]
def concatenateArrays(x): return [b for a in x for b in a]
def mapArray(x, f): return [f(a) for a in x]
def color(*x): return tuple(x)
def material(name, density): return {"name": name, "density": density}
def line(origin, direction): return {"origin": origin, "direction": normalize(direction)}


def cross(a, b):
    return Vector((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))


def plane(origin, normal, x=None):
    n = normalize(normal)
    if x is None:
        x = cross(vector(0, 1, 0) if _abs(n[1]) < 0.9 else vector(1, 0, 0), n)
    x = normalize(x)
    return {"origin": origin, "normal": n, "x": x, "y": cross(n, x)}


def coordSystem(origin, x, z):
    return {"origin": origin, "xAxis": normalize(x), "zAxis": normalize(z)}


class Move:
    """A shift, a turn, or both: rows of three numbers and a fourth for the shift."""
    def __init__(self, rows): self.rows = np.asarray(rows, float)

    def __mul__(self, other):
        whole = lambda m: np.vstack([m.rows, [0, 0, 0, 1]])
        return Move((whole(self) @ whole(other))[:3])

    def way(self, d): return Vector(map(float, self.rows[:, :3] @ np.array(d)))
    def point(self, p): return self.way(p) + Vector(map(float, self.rows[:, 3]))

    def occ(self):
        t = gp_Trsf()
        t.SetValues(*(float(x) for x in self.rows.ravel()))
        return t


def transform(by):
    return Move(np.column_stack([np.eye(3), by]))


def rotationAround(axis, angle):
    k, o = np.array(axis["direction"]), np.array(axis["origin"])
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    r = np.eye(3) + math.sin(angle) * K + (1 - math.cos(angle)) * K @ K
    return Move(np.column_stack([r, o - r @ o]))


# ---------------------------------------------------------------- what there is in a part studio
def pnt(p): return gp_Pnt(*map(float, p))
def direction(d): return gp_Dir(*map(float, d))
def place(p): return Vector((p.X(), p.Y(), p.Z()))


def listed(shapes):
    out = TopTools_ListOfShape()
    for s in shapes:
        out.Append(s)
    return out


def explored(shape, kind):
    e, out = TopExp_Explorer(shape, kind), []
    while e.More():
        out.append(e.Current())
        e.Next()
    return out


def volume(shape):
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    return g.Mass()


class Edge:
    def __init__(self, body, shape, faces):
        self.body, self.shape, self.faces = body, shape, faces

    @functools.cached_property
    def curve(self): return BRepAdaptor_Curve(self.shape)

    @functools.cached_property
    def points(self):
        """Five of them, from its start to its end."""
        return [place(self.curve.Value(self.a + (self.b - self.a) * k / 4)) for k in range(5)]

    a = property(lambda self: self.curve.FirstParameter())
    b = property(lambda self: self.curve.LastParameter())
    straight = property(lambda self: self.curve.GetType() == GeomAbs_Line)

    def now(self):
        """The edge as it is after what has happened to its body since: the one that goes through its middle the same way."""
        if any(self is e for e in self.body.edges()):
            return self
        return next((e for e in self.body.edges() if e.straight == self.straight and e.far(self.points[2]) < NEAR and self.along(e)), None)

    def along(self, other):
        if not self.straight:
            return True
        a, b = normalize(self.points[4] - self.points[0]), normalize(other.points[4] - other.points[0])
        return _abs(_abs(dot(a, b)) - 1) < 1e-9

    def far(self, p):
        if self.straight:
            a, way = self.points[0], self.points[4] - self.points[0]
            k = _min(1, _max(0, dot(p - a, way) / dot(way, way)))
            return norm(p - (a + way * k))
        return BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(pnt(p)).Vertex(), self.shape).Value()


class Body:
    def __init__(self, id, shape):
        self.id, self.shape, self.props, self.seen = id, shape, {}, None

    def edges(self):
        """All edges between two faces. The seam by which Open CASCADE closes a cylinder isn't one: Onshape knows no such thing."""
        if self.seen is None or not self.seen[0].IsSame(self.shape):
            m, out = TopTools_IndexedDataMapOfShapeListOfShape(), []
            TopExp.MapShapesAndAncestors_s(self.shape, TopAbs_EDGE, TopAbs_FACE, m)
            for i in range(1, m.Extent() + 1):
                e, faces = TopoDS.Edge_s(m.FindKey(i)), list(m.FindFromIndex(i))
                if len(faces) == 2 and not faces[0].IsSame(faces[1]) and not BRep_Tool.Degenerated_s(e):
                    out.append(Edge(self, e, [TopoDS.Face_s(f) for f in faces]))
            self.seen = self.shape, out
        return self.seen[1]


class Context:
    def __init__(self, variables):
        self.bodies, self.sketches, self.variables, self.connectors = [], {}, dict(variables), {}

    def add(self, id, shape):
        self.bodies.append(Body(id, shape))

    def change(self, body, shape):
        """The body with another shape; where that has fallen apart, each piece is a body of the same name."""
        pieces = explored(shape, TopAbs_SOLID)
        if not pieces:
            return self.bodies.remove(body)
        body.shape = pieces[0]
        at = self.bodies.index(body)
        for p in pieces[1:]:
            at += 1
            self.bodies.insert(at, Body(body.id, p))
            self.bodies[at].props = dict(body.props)


def getVariable(context, name): return context.variables[name]


def defineFeature(make, defaults=None):
    return lambda context, id, definition: make(context, id, {**(defaults or {}), **definition})


# ---------------------------------------------------------------- queries: what they mean is looked up only when it is needed
class Query:
    def __init__(self, find): self.find = find


def under(id, whole): return whole[:len(id)] == id


def pieces(context, q, kind):
    return [e for b in q.find(context) for e in (b.edges() if kind == EntityType.get("EDGE") else [b])]


def qCreatedBy(id, kind):
    return Query(lambda c: pieces(c, Query(lambda c: [b for b in c.bodies if under(id, b.id)]), kind))


def qEverything(kind): return Query(lambda c: pieces(c, Query(lambda c: list(c.bodies)), kind))
def qBodyType(q, kind): return q
def qOwnedByBody(q, kind): return Query(lambda c: pieces(c, q, kind))
def qUnion(q): return Query(lambda c: list(dict.fromkeys(e for one in q for e in one.find(c))))
def qNthElement(q, n): return Query(lambda c: q.find(c)[n:n + 1])
def qLargest(q): return Query(lambda c: sorted(q.find(c), key=lambda b: -volume(b.shape))[:1])
def qSketchRegion(id): return Query(lambda c: c.sketches[id].faces)


def qSubtraction(a, b):
    def find(c):
        less = {id(e) for e in b.find(c)}
        return [e for e in a.find(c) if id(e) not in less]
    return Query(find)


def qParallelEdges(q, way):
    way = normalize(way)
    return Query(lambda c: [e for e in q.find(c) if e.straight and norm(cross(normalize(e.points[4] - e.points[0]), way)) < 1e-6])


def qCoincidesWithPlane(q, p):
    return Query(lambda c: [e for e in q.find(c) if all(_abs(dot(x - p["origin"], p["normal"])) < NEAR for x in e.points)])


def qClosestTo(q, p):
    return Query(lambda c: sorted(q.find(c), key=lambda e: e.far(p))[:1])


def qContainsPoint(q, p):
    return Query(lambda c: [e for e in q.find(c) if e.far(p) < NEAR])


def evaluateQuery(context, q):
    def one(e):
        if isinstance(e, Edge):
            return Query(lambda c: [x for x in [e.now()] if x])
        return Query(lambda c: [e] if e in c.bodies else [])
    return [one(e) for e in q.find(context)]


def isQueryEmpty(context, q): return not q.find(context)


# ---------------------------------------------------------------- measuring
def evVolume(context, d): return sum(volume(b.shape) for b in d["entities"].find(context))


def evBox3d(context, d):
    box = Bnd_Box()
    for e in d["topology"].find(context):
        BRepBndLib.AddOptimal_s(e.shape, box, False, False)
    lo, hi = box.CornerMin(), box.CornerMax()
    return {"minCorner": place(lo), "maxCorner": place(hi)}


def outwards(face, edge):
    """In the middle of an edge: which way the face looks, and which way it goes on from there."""
    curve, a, b = BRep_Tool.CurveOnSurface_s(edge.shape, face, 0.0, 1.0), edge.a, edge.b
    uv = curve.Value((a + b) / 2)
    s, p, du, dv = BRepAdaptor_Surface(face, False), gp_Pnt(), gp_Vec(), gp_Vec()
    s.D1(uv.X(), uv.Y(), p, du, dv)
    n = normalize(place(du.Crossed(dv)))
    if face.Orientation() == TopAbs_REVERSED:
        n = -n
    q, way = gp_Pnt(), gp_Vec()
    edge.curve.D1((a + b) / 2, q, way)
    here = next(e for e in explored(face, TopAbs_EDGE) if e.IsSame(edge.shape))
    t = normalize(place(way)) * (-1 if here.Orientation() == TopAbs_REVERSED else 1)
    return n, cross(n, t)


def evEdgeConvexity(context, d):
    e = d["edge"].find(context)[0]
    (n1, into1), (n2, into2) = (outwards(f, e) for f in e.faces)
    rise = dot(n2, into1)
    return EdgeConvexityType.get("SMOOTH" if _abs(rise) < 1e-6 else "CONVEX" if rise < 0 else "CONCAVE")


# ---------------------------------------------------------------- making
def tidy(shape):
    """Faces and edges that go on into one another become one, as they do in Onshape."""
    u = ShapeUpgrade_UnifySameDomain(shape, True, True, False)
    u.Build()
    return u.Shape() if _abs(volume(u.Shape()) - volume(shape)) < 1e-6 * volume(shape) + 1e-9 else shape


def fCuboid(context, id, d):
    a, b = d["corner1"], d["corner2"]
    context.add(id, BRepPrimAPI_MakeBox(pnt(map(_min, a, b)), pnt(map(_max, a, b))).Solid())


def fCone(context, id, d):
    way = d["topCenter"] - d["bottomCenter"]
    axis = gp_Ax2(pnt(d["bottomCenter"]), direction(way))
    r1, r2 = d["bottomRadius"], d["topRadius"]
    make = BRepPrimAPI_MakeCylinder(axis, r1, norm(way)) if _abs(r1 - r2) < 1e-9 else BRepPrimAPI_MakeCone(axis, r1, r2, norm(way))
    context.add(id, make.Solid())


def fCylinder(context, id, d):
    fCone(context, id, {**d, "bottomRadius": d["radius"], "topRadius": d["radius"]})


def opSphere(context, id, d):
    context.add(id, BRepPrimAPI_MakeSphere(pnt(d["center"]), d["radius"]).Solid())


class Sketch:
    def __init__(self, on): self.on, self.edges, self.faces = on, [], []

    def at(self, p): return pnt(self.on["origin"] + self.on["x"] * p[0] + self.on["y"] * p[1])


def newSketchOnPlane(context, id, d):
    context.sketches[id] = Sketch(d["sketchPlane"])
    return context.sketches[id]


def skLineSegment(sk, name, d): sk.edges.append(BRepBuilderAPI_MakeEdge(sk.at(d["start"]), sk.at(d["end"])).Edge())


def skPolyline(sk, name, d):
    p = d["points"]
    for a, b in zip(p, p[1:]):
        if norm(b - a) > NEAR:
            skLineSegment(sk, name, {"start": a, "end": b})


def skArc(sk, name, d):
    sk.edges.append(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(*(sk.at(d[k]) for k in ("start", "mid", "end"))).Value()).Edge())


def skFitSpline(sk, name, d):
    p = TColgp_HArray1OfPnt(1, len(d["points"]))
    for i, x in enumerate(d["points"]):
        p.SetValue(i + 1, sk.at(x))
    fit = GeomAPI_Interpolate(p, False, 1e-7)
    fit.Perform()
    sk.edges.append(BRepBuilderAPI_MakeEdge(fit.Curve()).Edge())


def skSolve(sk):
    loose, wires = TopTools_HSequenceOfShape(), TopTools_HSequenceOfShape()
    for e in sk.edges:
        loose.Append(e)
    ShapeAnalysis_FreeBounds.ConnectEdgesToWires_s(loose, NEAR, False, wires)
    for i in range(1, wires.Length() + 1):
        face = BRepBuilderAPI_MakeFace(TopoDS.Wire_s(wires.Value(i)), True)
        if not face.IsDone():
            raise Failed("a sketch that isn't closed")
        sk.faces.append(face.Face())


def opExtrude(context, id, d):
    way = gp_Vec(*map(float, normalize(d["direction"]) * d["endDepth"]))
    for face in d["entities"].find(context):
        context.add(id, BRepPrimAPI_MakePrism(face, way).Shape())


def opRevolve(context, id, d):
    axis = gp_Ax1(pnt(d["axis"]["origin"]), direction(d["axis"]["direction"]))
    turn = d["angleForward"]
    for face in d["entities"].find(context):
        context.add(id, (BRepPrimAPI_MakeRevol(face, axis, turn) if turn < 2 * PI - 1e-9 else BRepPrimAPI_MakeRevol(face, axis)).Shape())


def edges_of(context, q):
    by = {}
    for e in q.find(context):
        by.setdefault(e.body, []).append(e)
    if not by:
        raise Failed("no edge")
    return by


def rounded(context, id, q, make, by):
    for body, edges in edges_of(context, q).items():
        whole = tried(make, body.shape, edges, by)
        try:
            context.change(body, whole or by_hand(body.shape, edges, by, make is BRepFilletAPI_MakeChamfer))
        except Failed as problem:
            raise Failed(f"{'/'.join(id)}: {problem}") from None


def tried(make, shape, edges, by):
    """The body with these edges rounded by Open CASCADE. None where it can't, or where it would go on along a smooth neighbour that nobody asked for: Onshape doesn't."""
    m = make(shape)
    try:
        for e in edges:
            m.Add(by, e.shape)
        if any(not any(m.Edge(i, j).IsSame(e.shape) for e in edges) for i in range(1, m.NbContours() + 1) for j in range(1, m.NbEdges(i) + 1)):
            return None
        m.Build()
        return m.Shape() if m.IsDone() and volume(m.Shape()) > 0 and BRepCheck_Analyzer(m.Shape()).IsValid() else None
    except Exception:                               # Open CASCADE's own, of many kinds
        return None


def by_hand(shape, edges, by, broken):
    """Edges rounded (or broken) without Open CASCADE's own function, which gives up at some ends: straight ones between two flat faces, and arcs between a flat face and a
    cylinder that stands on it. The strip between the two faces and the rounding goes, or is filled in a corner that points inwards."""
    go, come = [], []
    for e in edges:
        pieces, convex = strip(shape, e, by, broken, edges)
        if not pieces and norm(e.points[4] - e.points[0]) + norm(e.points[2] - e.points[0]) > 2 * by:     # a shorter one goes with its neighbours
            raise Failed(f"no room for {by:g} mm at the edge through {[round(c, 2) for c in e.points[2]]}")
        (go if convex else come).extend(pieces)
    shape = combined(BRepAlgoAPI_Cut, [shape], go) if go else shape
    return combined(BRepAlgoAPI_Fuse, [shape], come) if come else shape


def leaving(e, k):
    """The direction in which an edge leaves its start (0) or its end (4)."""
    p, way = gp_Pnt(), gp_Vec()
    e.curve.D1(e.b if k else e.a, p, way)
    return normalize(place(way)) * (1 if k else -1)


def strip(shape, e, by, broken, edges):
    """The pieces of such a strip, and whether it goes or comes. It is cut at both ends of its edge, in the mitre with the next of the edges if there is one, and along the faces
    that it meets there. Between the ends everything counts that isn't part of what the edge runs into. Beyond them the strip goes on, as Onshape lets it, as long as it finds one of the
    edge's own faces and nothing outside their planes."""
    (n1, into1), (n2, into2) = (outwards(f, e) for f in e.faces)
    kinds = [BRepAdaptor_Surface(f).GetType() for f in e.faces]
    half, middle, convex = math.acos(dot(into1, into2)) / 2, normalize(into1 + into2), dot(n2, into1) < 0
    long = by if broken else by / tan(half)
    if e.straight and kinds == [GeomAbs_Plane] * 2:
        way, length, beyond = leaving(e, 4), norm(e.points[4] - e.points[0]), 6 * by
        reach = length + 2 * beyond
        swept = lambda f: BRepPrimAPI_MakePrism(f, gp_Vec(*(way * reach))).Shape()
        turns = transform(way * (-length / 2 - beyond)), transform(way * (-length / 2)), transform(way * (length / 2))
    elif not e.straight and set(kinds) == {GeomAbs_Plane, GeomAbs_Cylinder} and e.curve.GetType() == GeomAbs_Circle:
        axis, turn = e.curve.Circle().Axis(), e.b - e.a
        beyond = _min(6 * by / e.curve.Circle().Radius(), (2 * PI - turn) / 2)
        reach = 4 * (e.curve.Circle().Radius() + 6 * by)
        swept = lambda f: BRepPrimAPI_MakeRevol(f, axis, turn + 2 * beyond).Shape()
        about = {"origin": place(axis.Location()), "direction": place(axis.Direction())}
        turns = rotationAround(about, -turn / 2 - beyond), rotationAround(about, -turn / 2), rotationAround(about, turn / 2)
    else:
        raise Failed(f"an edge between faces of kinds {kinds}")

    def profile(move):
        o, a, b = (move.point(e.points[2] + d) for d in (Vector((0, 0, 0)), into1 * long, into2 * long))
        last = BRepBuilderAPI_MakeEdge(pnt(b), pnt(a)) if broken else BRepBuilderAPI_MakeEdge(
            GC_MakeArcOfCircle(pnt(b), pnt(move.point(e.points[2] + middle * (by / sin(half) - by))), pnt(a)).Value())
        around = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(pnt(o), pnt(a)).Edge(), last.Edge(), BRepBuilderAPI_MakeEdge(pnt(b), pnt(o)).Edge())
        return BRepBuilderAPI_MakeFace(around.Wire(), True).Face()

    first, *at_ends = map(profile, turns)
    whole = combined(BRepAlgoAPI_Common if convex else BRepAlgoAPI_Cut, [swept(first)], [shape])
    if norm(e.points[4] - e.points[0]) < NEAR:      # all the way round
        return explored(whole, TopAbs_SOLID), convex
    ends, ways = [], []
    for k in (0, 4):
        on = [leaving(o, j) for o in edges for j in (0, 4) if o is not e and norm(o.points[j] - e.points[k]) < NEAR]
        ends.append((e.points[k], normalize(leaving(e, k) - on[0] if on else leaving(e, k))))
        ways.append(BRepBuilderAPI_MakeFace(gp_Pln(pnt(ends[-1][0]), direction(ends[-1][1])), -reach, reach, -reach, reach).Face())
    for f in map(TopoDS.Face_s, explored(shape, TopAbs_FACE)):
        if not any(f.IsSame(own) for own in e.faces) and any(meet(f, end) for end in at_ends):
            ways.append(endless(f, e.points[2], reach))
    cut = BRepAlgoAPI_Splitter()
    cut.SetArguments(listed([whole]))
    cut.SetTools(listed(ways))
    cut.Build()
    out = []
    for piece in explored(cut.Shape(), TopAbs_SOLID):
        on, off = along(piece, e.faces)
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(piece, g)
        between = all(dot(place(g.CentreOfMass()) - p, n) < 0 for p, n in ends)
        if off < 1e-4 and (between or on > 1e-6):
            out.append(piece)
    return out, convex


def meet(a, b):
    boxes = Bnd_Box(), Bnd_Box()
    for shape, box in zip((a, b), boxes):
        BRepBndLib.Add_s(shape, box, False)
        box.Enlarge(NEAR)
    return not boxes[0].IsOut(boxes[1]) and BRepExtrema_DistShapeShape(a, b).Value() < NEAR


def endless(face, near, reach):
    """The whole plane or cylinder of a face, as far as reach about a place."""
    s = BRepAdaptor_Surface(face)
    if s.GetType() == GeomAbs_Plane:
        p, n = s.Plane(), place(s.Plane().Axis().Direction())
        p.SetLocation(pnt(near - n * dot(near - place(p.Location()), n)))
        return BRepBuilderAPI_MakeFace(p, -reach, reach, -reach, reach).Face()
    if s.GetType() == GeomAbs_Cylinder:
        c, n = s.Cylinder(), place(s.Cylinder().Axis().Direction())
        c.SetLocation(pnt(place(c.Location()) + n * dot(near - place(c.Location()), n)))
        return BRepBuilderAPI_MakeFace(c, 0, 2 * PI, -reach, reach).Face()
    return face


def along(piece, faces):
    """How much of a piece's sides lies on an edge's own faces, and how much only in their planes (or cylinders), where the faces have ended."""
    on = off = 0
    for f in faces:
        for side in map(TopoDS.Face_s, explored(piece, TopAbs_FACE)):
            if same_place(BRepAdaptor_Surface(f), BRepAdaptor_Surface(side)):
                here = area(BRepAlgoAPI_Common(side, f).Shape())
                on, off = on + here, off + area(side) - here
    return on, off


def same_place(a, b):
    """Whether two surfaces are the same plane or the same cylinder."""
    if a.GetType() != b.GetType() or a.GetType() not in (GeomAbs_Plane, GeomAbs_Cylinder):
        return False
    if a.GetType() == GeomAbs_Plane:
        return a.Plane().Axis().IsParallel(b.Plane().Axis(), 1e-9) and a.Plane().Distance(b.Plane().Location()) < NEAR
    a, b = a.Cylinder(), b.Cylinder()
    return _abs(a.Radius() - b.Radius()) < NEAR and a.Axis().IsParallel(b.Axis(), 1e-9) and gp_Lin(a.Axis()).Distance(b.Axis().Location()) < NEAR


def area(shape):
    g = GProp_GProps()
    BRepGProp.SurfaceProperties_s(shape, g)
    return g.Mass()


def opFillet(context, id, d): rounded(context, id, d["entities"], BRepFilletAPI_MakeFillet, d["radius"])
def opChamfer(context, id, d): rounded(context, id, d["entities"], BRepFilletAPI_MakeChamfer, d["width"])


def combined(kind, first, others):
    b = kind()
    b.SetArguments(listed(first))
    b.SetTools(listed(others))
    b.SetRunParallel(True)
    b.Build()
    if not b.IsDone():
        raise Failed("a boolean operation")
    return tidy(b.Shape())


def inside(shape, near):
    """A point within a solid."""
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    middle = g.CentreOfMass()
    for f in [None, *explored(shape, TopAbs_FACE)]:
        if f is None:
            p = middle
        else:                                       # a little below the middle of a face
            f = TopoDS.Face_s(f)
            s = BRepAdaptor_Surface(f)
            q, du, dv = gp_Pnt(), gp_Vec(), gp_Vec()
            s.D1((s.FirstUParameter() + s.LastUParameter()) / 2, (s.FirstVParameter() + s.LastVParameter()) / 2, q, du, dv)
            n = place(du.Crossed(dv))
            if norm(n) < 1e-9:
                continue
            p = pnt(place(q) - normalize(n) * near * (-1 if f.Orientation() == TopAbs_REVERSED else 1))
        if BRepClass3d_SolidClassifier(shape, p, 1e-7).State() == TopAbs_IN:
            return p
    raise Failed("a solid without an inside")


def without(shape, tools):
    """A shape with all of these cut off. Where faces of two tools lie in one another and their round corners don't, Open CASCADE may leave one out and say nothing."""
    left = combined(BRepAlgoAPI_Cut, [shape], tools)
    for t in tools:
        p = inside(t, 1e-3)
        if BRepClass3d_SolidClassifier(left, p, 1e-7).State() == TopAbs_IN:
            raise Failed("a cut that was left out, round x %.1f, %.1f ahead, z %.1f as goggle.fs draws it: move its faces a little" % (p.X(), -p.Y(), p.Z()))
    return left


def opBoolean(context, id, d):
    tools, kind = d["tools"].find(context), d["operationType"]
    if kind == BooleanOperationType.get("SUBTRACTION"):
        for body in d["targets"].find(context):
            context.change(body, without(body.shape, [t.shape for t in tools]))
        if not d.get("keepTools"):
            context.bodies = [b for b in context.bodies if b not in tools]
        return
    first, others = tools[0], tools[1:]
    whole = combined(BRepAlgoAPI_Common if kind == BooleanOperationType.get("INTERSECTION") else BRepAlgoAPI_Fuse, [first.shape], [t.shape for t in others])
    found = explored(whole, TopAbs_SOLID)
    if len(found) < 2 or kind == BooleanOperationType.get("INTERSECTION"):
        context.bodies = [b for b in context.bodies if b not in others]
        return context.change(first, whole)
    points = [(t, inside(t.shape, 1e-3)) for t in tools]                        # bodies that don't touch stay apart, each under the first name in it
    for s in found:
        mine = [t for t, p in points if BRepClass3d_SolidClassifier(s, p, 1e-7).State() == TopAbs_IN]
        mine[0].shape = s
        context.bodies = [b for b in context.bodies if b not in mine[1:]]


def opDeleteBodies(context, id, d):
    gone = d["entities"].find(context)
    context.bodies = [b for b in context.bodies if b not in gone]


def opTransform(context, id, d):
    for b in d["bodies"].find(context):
        b.shape = BRepBuilderAPI_Transform(b.shape, d["transform"].occ(), True).Shape()


def opMateConnector(context, id, d): context.connectors[id] = d["coordSystem"]


def setProperty(context, d):
    for b in d["entities"].find(context):
        b.props[d["propertyType"].split(".")[1]] = d["value"]


def opCreateCompositePart(context, id, d):
    raise NotImplementedError("boards from KiCad are numbered in Onshape only")

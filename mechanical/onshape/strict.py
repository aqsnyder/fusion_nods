#!/usr/bin/env python3
"""Hold goggle.fs to those rules of Onshape's that the build on this machine passes over, before a push spends calls on finding them out.

    python3 mechanical/onshape/strict.py                 # all part studios: what Onshape would refuse, and in which line
    python3 mechanical/onshape/strict.py pod             # one of them
    FS=old.fs python3 mechanical/onshape/strict.py       # another text, for example one that Onshape has taken: what it says there is no fault

local.py takes a length for a plain number and lets any value stand for true or false. Onshape doesn't, and a push that it refuses costs about four calls. So here the same
text is built once more, with every value carrying its unit, and with a look at:

- units: a length and a number can't be added or compared; radii, points and depths have to be lengths, turns angles
- what stands where true or false is wanted, or a type that a function has declared
- keys: undefined has none, an array only those it holds, counted from 0
- names of operations: letters, digits, _ + - / . only; none twice; and all that begin alike have to follow each other without another in between
- names within a sketch: none twice
- operations with nothing to work on

What only shows on the finished shape stays Onshape's: a rounding that its geometry kernel can't make, for example.
"""
import collections
import functools
import math
import os
import pathlib
import re
import subprocess
import sys

import featurescript
import kernel
import layout
import model
from featurescript import Id, Names, Vector

strict, Failed = True, kernel.Failed
LENGTH, ANGLE, MASS, VOLUME = (1, 0, 0), (0, 1, 0), (0, 0, 1), (3, 0, 0)
UNITS = {LENGTH: "length", ANGLE: "angle", MASS: "mass", VOLUME: "volume"}
WANTED = {**dict.fromkeys(("radius", "width", "endDepth", "startDepth", "bottomRadius", "topRadius"), LENGTH), **dict.fromkeys(("angleForward", "angleBack"), ANGLE)}
POINTS = {"corner1", "corner2", "bottomCenter", "topCenter", "center", "start", "mid", "end"}
said = collections.OrderedDict()


def where():
    """The line of goggle.fs that is at work, and those that it was called from."""
    f, at = sys._getframe(1), []
    while f:
        if f.f_code.co_filename == "goggle.fs in Python":
            found = re.search(r"# (\d+)$", code[f.f_lineno - 1]) if code else None
            at += [found[1]] if found and found[1] not in at else []
        f = f.f_back
    return "line " + ", from ".join(at[:3])


def say(what):
    said[where(), what] = said.get((where(), what), 0) + 1


class Q:
    """A value with its unit, given as the powers of length, angle and mass; in mm, radians and grams."""
    __slots__ = "v", "d"

    def __init__(self, v, d): self.v, self.d = v, d
    def __repr__(self): return f"{self.v:g} ({UNITS.get(self.d, self.d)})"
    def __hash__(self): return hash(self.v)
    def __neg__(self): return Q(-self.v, self.d)
    def __add__(self, o): return summed(self, o, 1)
    def __radd__(self, o): return summed(o, self, 1)
    def __sub__(self, o): return summed(self, o, -1)
    def __rsub__(self, o): return summed(o, self, -1)
    def __mul__(self, o): return NotImplemented if isinstance(o, Vector) else with_unit(self.v * plain(o), tuple(a + b for a, b in zip(self.d, unit(o))))
    __rmul__ = __mul__
    def __truediv__(self, o): return with_unit(self.v / plain(o), tuple(a - b for a, b in zip(self.d, unit(o))))
    def __rtruediv__(self, o): return with_unit(plain(o) / self.v, tuple(b - a for a, b in zip(self.d, unit(o))))
    def __eq__(self, o): return isinstance(o, Q) and (self.v, self.d) == (o.v, o.d)
    def __lt__(self, o): return compared(self, o)[0] < compared(self, o)[1]
    def __gt__(self, o): return compared(self, o)[0] > compared(self, o)[1]
    def __le__(self, o): return compared(self, o)[0] <= compared(self, o)[1]
    def __ge__(self, o): return compared(self, o)[0] >= compared(self, o)[1]


def number(x): return isinstance(x, (int, float)) and not isinstance(x, bool)
def unit(x): return x.d if isinstance(x, Q) else (0, 0, 0)
def with_unit(v, d): return Q(v, d) if any(d) else v


def plain(x):
    """Without units, as kernel.py works."""
    if isinstance(x, Q):
        return x.v
    if isinstance(x, Vector):
        return Vector(map(plain, x))
    if isinstance(x, (list, tuple)) and not isinstance(x, Id):
        return type(x)(map(plain, x))
    return {k: plain(v) for k, v in x.items()} if isinstance(x, dict) else x


def compared(a, b):
    if unit(a) != unit(b):
        say(f"{a} compared with {b}")
    return plain(a), plain(b)


def summed(a, b, sign):
    if unit(a) != unit(b):
        say(f"{a} {'+' if sign > 0 else '-'} {b}")
    return with_unit(plain(a) + sign * plain(b), unit(a))


# ---------------------------------------------------------------- what featurescript.py asks of a strict library
def words(x):
    if x is None:
        say("undefined in a text")
    return featurescript.words(plain(x))


def sure(x):
    if not isinstance(x, bool):
        say(f"{x!r:.60} where true or false is wanted")
    return x


KINDS = {"number": number, "string": lambda x: isinstance(x, str), "boolean": lambda x: isinstance(x, bool), "array": lambda x: isinstance(x, (list, Vector)), "map": lambda x: isinstance(x, dict),
         "function": callable, "ValueWithUnits": lambda x: isinstance(x, Q), "Vector": lambda x: isinstance(x, Vector), "Id": lambda x: isinstance(x, Id),
         "Context": lambda x: isinstance(x, kernel.Context), "Query": lambda x: isinstance(x, kernel.Query), "Transform": lambda x: isinstance(x, kernel.Move),
         "Sketch": lambda x: isinstance(x, kernel.Sketch), **dict.fromkeys(("Plane", "Line", "CoordSystem"), lambda x: isinstance(x, dict) and "origin" in x)}


def isa(x, kind): return KINDS[kind](x)


def typed(name, kinds, back):
    """Looks at what a function is given and gives back, if its text says what that has to be."""
    title = re.sub(r"_\d+$", "", name)

    def around(f):
        @functools.wraps(f)
        def look(*given):
            if len(given) != len(kinds):
                say(f"{title} wants {len(kinds)} values and gets {len(given)}")
            for i, (x, kind) in enumerate(zip(given, kinds)):
                if kind and not KINDS[kind](x):
                    say(f"{title}: value {i + 1} has to be a {kind} and is {x!r:.60}")
            out = f(*given)
            if back and not KINDS[back](out):
                say(f"{title} has to give back a {back}, not {out!r:.60}")
            return out
        return look
    return around


def member(x, key):
    if isinstance(x, (dict, Names)):
        return x.get(key)
    if not isinstance(x, (list, Vector)) or not number(key) or key != int(key) or not 0 <= key < len(x):
        say(f"[{key!r:.30}] of {'an array of ' + str(len(x)) if isinstance(x, (list, Vector)) else repr(x)[:60]}")
        if not isinstance(x, (list, Vector)):
            return None
    return x[int(key)]


changed = featurescript.changed
DO = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b, "/": lambda a, b: a / b, "%": lambda a, b: a % b, "^": lambda a, b: a ** b, "==": lambda a, b: a == b,
      "!=": lambda a, b: a != b, "<": lambda a, b: a < b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b}


def do(a, sign, b):
    """An operator between two values."""
    if sign == "-1":
        if not (number(b) or isinstance(b, (Q, Vector))):
            say(f"- in front of {b!r:.60}")
        return -b
    count = lambda x: number(x) or isinstance(x, Q)
    if sign in ("==", "!="):
        if None not in (a, b) and count(a) and count(b) and unit(a) != unit(b):
            say(f"{a} {sign} {b}")
        return DO[sign](a, b)
    good = count(a) and count(b) or sign in "+-" and isinstance(a, Vector) and isinstance(b, Vector) or sign == "+" and isinstance(a, Id) and (isinstance(b, str) or number(b)) \
        or sign in "*/" and isinstance(a, Vector) and count(b) or sign == "*" and (count(a) and isinstance(b, Vector) or isinstance(a, kernel.Move)) \
        or sign in ("<", ">", "<=", ">=") and isinstance(a, str) and isinstance(b, str)
    if not good:
        say(f"{a!r:.50} {sign} {b!r:.50}")
    if sign in ("<", ">", "<=", ">=") and count(a) and count(b):
        a, b = compared(a, b)
    if sign in "+-" and count(a) and count(b):
        return summed(a, b, 1 if sign == "+" else -1)
    if sign == "^" and isinstance(a, Q):
        return with_unit(a.v ** b, tuple(p * b for p in a.d))
    return DO[sign](a, b)


# ---------------------------------------------------------------- the standard functions that calculate
def angle(x):
    if unit(x) != ANGLE:
        say(f"an angle is wanted, not {x!r:.40}")
    return plain(x)


def alike(x):
    x = x[0] if len(x) == 1 else x
    for a, b in zip(x, x[1:]):
        compared(a, b)
    return x


def total(x): return functools.reduce(lambda a, b: a + b, x)


millimeter, centimeter, gram, radian, degree, PI = Q(1.0, LENGTH), Q(10.0, LENGTH), Q(1.0, MASS), Q(1.0, ANGLE), Q(math.pi / 180, ANGLE), math.pi
def sin(x): return math.sin(angle(x))
def cos(x): return math.cos(angle(x))
def tan(x): return math.tan(angle(x))
def asin(x): return Q(math.asin(x), ANGLE)
def acos(x): return Q(math.acos(x), ANGLE)
def atan2(y, x): return Q(math.atan2(*compared(y, x)), ANGLE)
def sqrt(x): return with_unit(math.sqrt(plain(x)), tuple(p / 2 for p in unit(x)))
def abs(x): return with_unit(math.fabs(plain(x)), unit(x))
def min(*x): return functools.reduce(lambda a, b: b if plain(b) < plain(a) else a, alike(x))
def max(*x): return functools.reduce(lambda a, b: b if plain(b) > plain(a) else a, alike(x))
def vector(*x): return Vector(x)
def dot(a, b): return total([p * q for p, q in zip(a, b, strict=True)])
def norm(a): return sqrt(dot(a, a))
def normalize(a): return a / norm(a)
def size(x): return len(x)
def append(x, one): return [*x, one]
def reverse(x): return list(x)[::-1]
def concatenateArrays(x): return [b for a in x for b in a]
def mapArray(x, f): return [f(a) for a in x]


def material(name, density):
    if unit(density) != (-3, 0, 1):
        say(f"{name}: a density is wanted, not {density}")
    return kernel.material(name, plain(density))


def point(p, what="a point"):
    if any(unit(c) != LENGTH for c in p):
        say(f"{what} in lengths is wanted, not {list(p)}")
    return plain(p)


def pointing(p):
    if any(isinstance(c, Q) for c in p):
        say(f"a direction has no unit: {list(p)}")
    return plain(p)


def line(origin, way): return kernel.line(point(origin), pointing(way))
def plane(origin, normal, *x): return kernel.plane(point(origin), pointing(normal), *map(pointing, x))
def coordSystem(origin, x, z): return kernel.coordSystem(point(origin), pointing(x), pointing(z))
def transform(by): return kernel.transform(point(by, "a way"))
def rotationAround(axis, by): return kernel.rotationAround(axis, angle(by))
def qClosestTo(q, p): return kernel.qClosestTo(q, point(p))
def qContainsPoint(q, p): return kernel.qContainsPoint(q, point(p))
def qParallelEdges(q, way): return kernel.qParallelEdges(q, pointing(way))
def getVariable(context, name): return Q(kernel.getVariable(context, name), LENGTH)
def evVolume(context, d): return Q(kernel.evVolume(context, d), VOLUME)


def evBox3d(context, d):
    if not d["topology"].find(context):
        say("evBox3d of nothing")
    return {k: Vector(Q(c, LENGTH) for c in v) for k, v in kernel.evBox3d(context, d).items()}


# ---------------------------------------------------------------- the operations
class Used:
    """The names of the operations so far. Onshape wants all that is done under one name in one go."""
    def __init__(self): self.last, self.closed = (), set()

    def add(self, id):
        for name in id:
            if not re.fullmatch(r"\*?[A-Za-z0-9_+/.\-]+", name):
                say(f"{name!r} can't be the name of an operation")
        starts = [tuple(id[:n]) for n in range(1, len(id) + 1)]
        for s in starts:
            if s in self.closed or s == starts[-1] == self.last:
                say(f"{' + '.join(s[1:])}: an operation of that name came before, and others since" if s in self.closed else f"{' + '.join(s[1:])}: twice")
                break
        self.closed |= {tuple(self.last[:n]) for n in range(1, len(self.last) + 1)} - set(starts)
        self.last = tuple(id)


used, names, code = Used(), {}, []
NEEDED = {"opFillet": ("entities",), "opChamfer": ("entities",), "opTransform": ("bodies",), "opExtrude": ("entities",), "opRevolve": ("entities",), "opBoolean": ("tools",)}      # opDeleteBodies may find nothing


def look(d):
    """The units in what an operation is told."""
    for key, x in d.items():
        if key in WANTED and unit(x) != WANTED[key]:
            say(f"{key} has to be a {UNITS[WANTED[key]]}, not {x}")
        if key in POINTS:
            point(x, key)
        if key == "points":
            for p in x:
                point(p)
        if key == "direction":
            pointing(x)


def operation(name):
    def run(context, id, d):
        used.add(id)
        look(d)
        for key in NEEDED.get(name, ()):
            found = d[key].find(context)
            if not found or name == "opBoolean" and d["operationType"] != "BooleanOperationType.SUBTRACTION" and len(found) < 2:
                say(f"{name} with {'nothing' if not found else 'one body'} in {key}")
        if name == "opBoolean" and "targets" in d and not d["targets"].find(context):
            say("opBoolean with nothing in targets")
        return getattr(kernel, name)(context, id, plain(d))
    return run


def newSketchOnPlane(context, id, d):
    used.add(id)
    sk = kernel.newSketchOnPlane(context, id, plain(d))
    names[sk] = set()
    return sk


def drawn(name):
    def run(sk, part, d):
        if part in names[sk]:
            say(f"a sketch with two lines called {part}")
        names[sk].add(part)
        look(d)
        return getattr(kernel, name)(sk, part, plain(d))
    return run


def setProperty(context, d):
    if not d["entities"].find(context):
        say("setProperty of nothing")
    return kernel.setProperty(context, d)


def __getattr__(name):
    if name.startswith("sk") and name != "skSolve":
        return drawn(name)
    if name in ("fCone", "fCuboid", "fCylinder") or name.startswith("op") and hasattr(kernel, name):
        return operation(name)
    return getattr(kernel, name)


def studio(key):
    global code
    text = model.source()
    if "FS" in os.environ:                          # another text, with the lens and the shopping list of today
        text = re.sub(r"const (LENS|SHOP) = .*", lambda m: re.search(rf"const {m[1]} = .*", text)[0], pathlib.Path(os.environ["FS"]).read_text())
    space, context = featurescript.run(text, sys.modules[__name__]), kernel.Context(layout.evaluate())
    code = space["code"].split("\n")
    name, feature, given = model.recipe(key)
    space[feature](context, Id((key.replace(" ", ""),)), given)
    for (at, what), n in said.items():
        print(f"{name:33} {at}: {what}" + (f"   ({n} times)" if n > 1 else ""))
    print(f"{name:33} {len(context.bodies)} parts, {len(said)} faults")
    sys.exit(1 if said else 0)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--studio"]:
        studio(sys.argv[2])
    jobs = [subprocess.Popen([sys.executable, __file__, "--studio", key]) for key in sys.argv[1:] or [*model.STUDIOS, *model.OTHERS]]
    sys.exit(1 if any([job.wait() for job in jobs]) else 0)

FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Fusion goggle, wide layout: the parts to make, with the bought parts and boards they hold.
// Four features, one per part studio: Display pod, Camera module, Sensor head, Battery pack; a fifth that makes one numbered
// part of a board brought in from KiCad by fit.py; and a sixth that gives the helmet's meshes from worn.py their mate
// connectors. Pushed by model.py, which also writes the lens prescription (LENS) and the shopping data (SHOP) into this file
// from the repository.
// The stack-up comes from the "Layout variables" tab, everything else is a constant here.
//
// Frame (as in layout.py): origin midway between the pupils, +X the wearer's left, +Z up, "f" = millimetres ahead of
// the eyes = -Y. The display pod and the camera module are drawn on their own axis (x = 0) and serve both sides.
// Threads are drawn plain, as they are before the thread is cut: tapped holes at the tap drill, the lens cell's outside
// thread at its full diameter. Bought screws are drawn at the thread's root, so that a clash check stays clean.
// The threads and fits themselves are in machining.py, which writes them on the drawings.

export enum PodDraw { annotation { "Name" : "Everything" } ALL, annotation { "Name" : "Made parts only" } MADE }

const mm = millimeter;
const AL = 2.70;      // 6061-T6, g/cm3
const FR4 = 1.90;
const SIL = 1.15;     // silicone, 50 to 60 shore A

const C_AL = [0.40, 0.42, 0.45, 1];
const C_AL2 = [0.62, 0.64, 0.67, 1];
const C_PCB = [0.05, 0.42, 0.20, 1];
const C_CHIP = [0.13, 0.13, 0.14, 1];
const C_CONN = [0.85, 0.80, 0.62, 1];
const C_GLASS = [0.55, 0.72, 0.85, 0.45];
const C_LENS = [0.10, 0.10, 0.11, 1];
const C_THERMAL = [0.80, 0.33, 0.10, 1];
const C_FLEX = [0.80, 0.52, 0.12, 1];
const C_SIL = [0.18, 0.18, 0.19, 1];
const C_STEEL = [0.80, 0.81, 0.83, 1];
const C_CELL = [0.10, 0.42, 0.62, 1];
const C_DARK = [0.27, 0.28, 0.30, 1];               // the battery socket and its plug: dark, matt aluminium

// ---------------------------------------------------------------- helpers: plain numbers in millimetres
function P(x, f, z) returns Vector { return vector(x, -f, z) * mm; }
function V(context is Context, name is string) { return getVariable(context, name) / mm; }
function B(id is Id) returns Query { return qBodyType(qCreatedBy(id, EntityType.BODY), BodyType.SOLID); }

function block(context is Context, id is Id, x0, x1, f0, f1, z0, z1)
{
    fCuboid(context, id, { "corner1" : P(x0, f0, z0), "corner2" : P(x1, f1, z1) });
}

// box with the edges along one axis rounded: axis "f", "z" or "x"
function rbox(context is Context, id is Id, x0, x1, f0, f1, z0, z1, r, axis is string)
{
    block(context, id + "b", x0, x1, f0, f1, z0, z1);
    const dir = axis == "f" ? vector(0, 1, 0) : (axis == "z" ? vector(0, 0, 1) : vector(1, 0, 0));
    opFillet(context, id + "r", { "entities" : qParallelEdges(qCreatedBy(id + "b", EntityType.EDGE), dir), "radius" : r * mm });
}

// box along f with a radius of its own on each long edge: at the left of the top, the right of the top, the left and the right of the bottom
function fbox(context is Context, id is Id, x0, x1, f0, f1, z0, z1, r is array)
{
    block(context, id + "b", x0, x1, f0, f1, z0, z1);
    const at = [[x1, z1], [x0, z1], [x1, z0], [x0, z0]];
    for (var i = 0; i < 4; i += 1)
        opFillet(context, id + ("r" ~ i), { "entities" : qClosestTo(qParallelEdges(qCreatedBy(id + "b", EntityType.EDGE), vector(0, 1, 0)), P(at[i][0], (f0 + f1) / 2, at[i][1])), "radius" : r[i] * mm });
}

function cylF(context is Context, id is Id, x, z, f0, f1, r)
{
    fCylinder(context, id, { "topCenter" : P(x, f1, z), "bottomCenter" : P(x, f0, z), "radius" : r * mm });
}

function cylZ(context is Context, id is Id, x, f, z0, z1, r)
{
    fCylinder(context, id, { "topCenter" : P(x, f, z1), "bottomCenter" : P(x, f, z0), "radius" : r * mm });
}

function cylX(context is Context, id is Id, f, z, x0, x1, r)
{
    fCylinder(context, id, { "topCenter" : P(x1, f, z), "bottomCenter" : P(x0, f, z), "radius" : r * mm });
}

// a turned part: list of [f0, f1, radius] along the axis x = cx, z = cz
function turned(context is Context, id is Id, cx, cz, steps is array)
{
    for (var i = 0; i < size(steps); i += 1)
        cylF(context, id + ("s" ~ i), cx, cz, steps[i][0], steps[i][1], steps[i][2]);
}

// a plate with a drawn outline: axis "x" takes points [f, z], axis "f" points [x, z], axis "z" points [x, f]
function prism(context is Context, id is Id, axis is string, pts is array, from, to)
{
    const along = { "x" : vector(1, 0, 0), "f" : vector(0, -1, 0), "z" : vector(0, 0, 1) }[axis];
    const right = axis == "x" ? vector(0, 1, 0) : vector(1, 0, 0);
    const start = { "x" : P(from, 0, 0), "f" : P(0, from, 0), "z" : P(0, 0, from) }[axis];
    const sk = newSketchOnPlane(context, id + "sk", { "sketchPlane" : plane(start, along, right) });
    var line = mapArray(append(pts, pts[0]), function(q) { return vector(axis == "x" ? -q[0] : q[0], axis == "z" ? -q[1] : q[1]) * mm; });
    skPolyline(sk, "line", { "points" : line });
    skSolve(sk);
    opExtrude(context, id + "ex", { "entities" : qSketchRegion(id + "sk"), "direction" : along, "endBound" : BoundingType.BLIND, "endDepth" : (to - from) * mm });
    opDeleteBodies(context, id + "del", { "entities" : qCreatedBy(id + "sk", EntityType.BODY) });
}

// outline [f, z] of a flex seen from its edge: thickness t, its middle through the points, square corners bent to radius r inside
function bent(mid is array, t, r) returns array
{
    const R = r + t / 2;
    var sides = [[], []];
    for (var i = 0; i < size(mid); i += 1)
    {
        const u = i == 0 ? undefined : normalize(vector(mid[i][0] - mid[i - 1][0], mid[i][1] - mid[i - 1][1]));
        const v = i == size(mid) - 1 ? undefined : normalize(vector(mid[i + 1][0] - mid[i][0], mid[i + 1][1] - mid[i][1]));
        const p = vector(mid[i][0], mid[i][1]);
        const e = u == undefined ? v : u;
        const n = vector(-e[1], e[0]);                          // to the left of the way
        for (var k in [0, 1])
        {
            const s = k == 0 ? 1 : -1;
            if (u == undefined || v == undefined)
                sides[k] = append(sides[k], p + n * s * t / 2);
            else
                for (var j = 0; j <= 6; j += 1)
                {
                    const inside = dot(v, n) * s > 0 ? 1 : -1;
                    sides[k] = append(sides[k], p - u * R + v * R + (-v * cos(j * 15 * degree) + u * sin(j * 15 * degree)) * (R - inside * t / 2));
                }
        }
    }
    return concatenateArrays([sides[0], reverse(sides[1])]);
}

function join(context is Context, id is Id, q is Query)
{
    if (size(evaluateQuery(context, q)) > 1)
        opBoolean(context, id, { "tools" : q, "operationType" : BooleanOperationType.UNION });
}

function cut(context is Context, id is Id, target is Query, tools is Query)
{
    opBoolean(context, id, { "targets" : target, "tools" : tools, "operationType" : BooleanOperationType.SUBTRACTION });
}

// finish a part built from id + "a" (added) and id + "c" (cut away)
function finish(context is Context, id is Id)
{
    join(context, id + "j", B(id + "a"));
    if (size(evaluateQuery(context, B(id + "c"))) > 0)
        cut(context, id + "k", B(id + "a"), B(id + "c"));
}

// name, number, colour, material, and from SHOP: [where to buy or have it made, what to ask for with the price and the link]
function label(context is Context, q is Query, partNo is string, name is string, colour is array, mat is string, density)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.PART_NUMBER, "value" : partNo });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : color(colour[0], colour[1], colour[2], colour[3]) });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.MATERIAL, "value" : material(mat, density * gram / centimeter ^ 3) });
    const s = SHOP[partNo];
    if (s == undefined)
        return;
    const slots = [PropertyType.VENDOR, PropertyType.DESCRIPTION];
    for (var i = 0; i < 2; i += 1)
        if (s[i] != "")
            setProperty(context, { "entities" : q, "propertyType" : slots[i], "value" : s[i] });
}

// a bought part: the density is whatever gives its catalogue mass
function shop(context is Context, q is Query, partNo is string, name is string, colour is array, grams)
{
    const v = evVolume(context, { "entities" : q });
    label(context, q, partNo, name, colour, "As bought", grams / (v / centimeter ^ 3));
}

// Countersunk screws, ISO 7046: radius of the 90 degree countersink, head, thread, thread root, clearance hole
const M16 = { "sink" : 1.75, "head" : 1.5, "thread" : 0.8, "root" : 0.6, "hole" : 0.9 };
const M25 = { "sink" : 2.7, "head" : 2.3, "thread" : 1.25, "root" : 1.0, "hole" : 1.35 };

// a place on a screw's axis, d along it: axis "f" is at (x, z = a), axis "z" at (x, f = a), axis "x" at (f = x, z = a)
function onAxis(axis is string, x, a, d) returns Vector { return axis == "f" ? P(x, d, a) : (axis == "z" ? P(x, a, d) : P(d, x, a)); }

// countersunk hole in a face at d = at, going the way of sign, up to d = to
function sink(context is Context, id is Id, axis is string, x, a, at, sign, to, m is map)
{
    fCone(context, id + "k", { "bottomCenter" : onAxis(axis, x, a, at - sign * 0.2), "topCenter" : onAxis(axis, x, a, at + sign * (m.sink - m.hole)),
                "bottomRadius" : (m.sink + 0.2) * mm, "topRadius" : m.hole * mm });
    fCylinder(context, id + "h", { "bottomCenter" : onAxis(axis, x, a, at), "topCenter" : onAxis(axis, x, a, to), "radius" : m.hole * mm });
}

// the screw for it, its head just below the face; len from the face
function screwSunk(context is Context, id is Id, axis is string, x, a, at, sign, len, m is map)
{
    const h = m.sink - m.head - 0.02;
    const e = h + m.head - m.thread;
    fCylinder(context, id + "a" + "h", { "bottomCenter" : onAxis(axis, x, a, at + sign * 0.1), "topCenter" : onAxis(axis, x, a, at + sign * h), "radius" : m.head * mm });
    fCone(context, id + "a" + "c", { "bottomCenter" : onAxis(axis, x, a, at + sign * h), "topCenter" : onAxis(axis, x, a, at + sign * e),
                "bottomRadius" : m.head * mm, "topRadius" : m.thread * mm });
    fCylinder(context, id + "a" + "s", { "bottomCenter" : onAxis(axis, x, a, at + sign * (e - 0.01)), "topCenter" : onAxis(axis, x, a, at + sign * len), "radius" : m.root * mm });
    finish(context, id);
}

// screw along f, head at f0 on the eye side
function screwF(context is Context, id is Id, x, z, f0, len, headR, headH, r)
{
    cylF(context, id + "a" + "h", x, z, f0 - headH, f0, headR);
    cylF(context, id + "a" + "s", x, z, f0 - 0.01, f0 + len, r);
    finish(context, id);
}

// screw along z, head on top at z0
function screwZ(context is Context, id is Id, x, f, z0, len, headR, headH, r)
{
    cylZ(context, id + "a" + "h", x, f, z0, z0 + headH, headR);
    cylZ(context, id + "a" + "s", x, f, z0 - len, z0 + 0.01, r);
    finish(context, id);
}

const CORNERS = [[1, 1], [1, -1], [-1, 1], [-1, -1]];

// round the inside corners that run along an axis ("x", "f" or "z") between two places on it, to the radius of the cutter
function pocketCorners(context is Context, id is Id, body is Query, axis is string, from, to, r)
{
    const k = { "x" : 0, "f" : 1, "z" : 2 }[axis];
    const lo = axis == "f" ? -to : from;
    const hi = axis == "f" ? -from : to;
    const dir = [vector(1, 0, 0), vector(0, 1, 0), vector(0, 0, 1)][k];
    var n = 0;
    for (var e in evaluateQuery(context, qParallelEdges(qOwnedByBody(body, EntityType.EDGE), dir)))
    {
        if (isQueryEmpty(context, e))               // gone with a corner before it
            continue;
        const b = evBox3d(context, { "topology" : e, "tight" : true });
        if (b.minCorner[k] < (lo - 0.01) * mm || b.maxCorner[k] > (hi + 0.01) * mm)
            continue;
        if (evEdgeConvexity(context, { "edge" : e }) != EdgeConvexityType.CONCAVE)
            continue;
        n += 1;
        try silent                                  // the odd corner has no room for it: the drawing allows any radius up to r there
        {
            opFillet(context, id + ("e" ~ n), { "entities" : e, "radius" : r * mm });
        }
    }
}

// break the outside edges of a body that lie in the plane at d on an axis, with a chamfer of w
function breakEdges(context is Context, id is Id, body is Query, axis is string, d, w)
{
    breakSome(context, id, qOwnedByBody(body, EntityType.EDGE), axis, d, w);
}

function breakSome(context is Context, id is Id, some is Query, axis is string, d, w)
{
    const normal = { "x" : vector(1, 0, 0), "f" : vector(0, 1, 0), "z" : vector(0, 0, 1) }[axis];
    var edges = [];
    for (var e in evaluateQuery(context, qCoincidesWithPlane(some, plane(onAxis(axis, 0, 0, d), normal))))
        if (evEdgeConvexity(context, { "edge" : e }) == EdgeConvexityType.CONVEX)
            edges = append(edges, e);
    opChamfer(context, id, { "entities" : qUnion(edges), "chamferType" : ChamferType.EQUAL_OFFSETS, "width" : w * mm });
}

// round the inside corners of a body that lie in the plane at d on an axis, as far as half to the left and right of the middle
function roundInside(context is Context, id is Id, body is Query, axis is string, d, r, half)
{
    const normal = { "x" : vector(1, 0, 0), "f" : vector(0, 1, 0), "z" : vector(0, 0, 1) }[axis];
    var edges = [];
    for (var e in evaluateQuery(context, qCoincidesWithPlane(qOwnedByBody(body, EntityType.EDGE), plane(onAxis(axis, 0, 0, d), normal))))
    {
        const b = evBox3d(context, { "topology" : e, "tight" : true });
        if (max(b.maxCorner[0], -b.minCorner[0]) < half * mm && evEdgeConvexity(context, { "edge" : e }) == EdgeConvexityType.CONCAVE)
            edges = append(edges, e);
    }
    opFillet(context, id, { "entities" : qUnion(edges), "radius" : r * mm });
}

// ---------------------------------------------------------------- seals: O-rings of 1 mm cord, squeezed by a quarter, metal on metal beside them
// An outline seen along an axis is [from, to, from, to, corner radius]: x and z along "f", x and f along "z", f and z along "x".
// ebox is that outline, bigger all round by g, between two places on the axis
function ebox(context is Context, id is Id, axis is string, m is array, g, d0, d1)
{
    const lo = min(d0, d1);
    const hi = max(d0, d1);
    if (axis == "f")
        rbox(context, id, m[0] - g, m[1] + g, lo, hi, m[2] - g, m[3] + g, m[4] + g, axis);
    else if (axis == "z")
        rbox(context, id, m[0] - g, m[1] + g, m[2] - g, m[3] + g, lo, hi, m[4] + g, axis);
    else
        rbox(context, id, lo, hi, m[0] - g, m[1] + g, m[2] - g, m[3] + g, m[4] + g, axis);
}

const GLAND = 0.76;                                 // floor of an O-ring's groove below the wall it seals against
const RIM = [0.35, 1.65, 2.2, 1.55];                // a cover's rim: its groove from and to, its end, its thickness with the groove
const RING = [0.42, 1.58];                          // where the ring is drawn in that groove

// the rim of a cover, to plug into an opening of outline m, with a groove round it. The cover's inner face is at d0, the rim goes the way of s
function rim(context is Context, id is Id, axis is string, m is array, d0, s)
{
    ebox(context, id + "a" + "root", axis, m, -0.05, d0 - s * 0.1, d0 + s * RIM[0]);
    ebox(context, id + "a" + "neck", axis, m, -GLAND, d0 + s * (RIM[0] - 0.05), d0 + s * (RIM[1] + 0.05));
    ebox(context, id + "a" + "lip", axis, m, -0.05, d0 + s * RIM[1], d0 + s * RIM[2]);
    ebox(context, id + "c" + "in", axis, m, -RIM[3], d0 - s, d0 + s * 3);
    finish(context, id);
}

// the O-ring in it. bore is the inside diameter of the stock ring
function rimRing(context is Context, id is Id, axis is string, m is array, d0, s, partNo is string, name is string)
{
    ebox(context, id + "a" + "o", axis, m, -0.01, d0 + s * RING[0], d0 + s * RING[1]);
    ebox(context, id + "c" + "i", axis, m, 0.02 - GLAND, d0 - s, d0 + s * 3);
    finish(context, id);
    label(context, B(id), partNo, name, C_SIL, "Silicone 70A", SIL);
}

// a round O-ring about an axis: at (a, b) as for cylF, cylZ and cylX, between d0 and d1 along it, from r0 to r1
function roundRing(context is Context, id is Id, axis is string, a, b, d0, d1, r0, r1, partNo is string, name is string)
{
    for (var k in [["a", d0, d1, r1], ["c", d0 - 1, d1 + 1, r0]])
        fCylinder(context, id + k[0] + "r", { "bottomCenter" : onAxis(axis, a, b, k[1]), "topCenter" : onAxis(axis, a, b, k[2]), "radius" : k[3] * mm });
    finish(context, id);
    label(context, B(id), partNo, name, C_SIL, "Silicone 70A", SIL);
}

// written by model.py
const LENS = [];
const SHOP = {};


// ================================================================ lens elements from the ray trace
// LENS is [distance from the pupil, curvature, a4, a6, a8, a10, clear radius] for each surface, conic -1, in mm
function sagAt(s is array, r) returns number
{
    const q = r * r;
    return s[1] * q / 2 + q * q * (s[2] + q * (s[3] + q * (s[4] + q * s[5])));
}

function rimAt(s is array) returns number { return s[0] + sagAt(s, s[6]); }

// one element between surfaces a and b, with flat rims from the clear radius out to radius R
function element(context is Context, id is Id, a is array, b is array, R)
{
    const S = function(f, r) { return vector(f, -r) * mm; };
    const sk = newSketchOnPlane(context, id + "sk", { "sketchPlane" : plane(P(0, 0, 0), vector(1, 0, 0), vector(0, -1, 0)) });
    for (var k in [["a", a], ["b", b]])
    {
        const s = k[1];
        if (abs(s[1]) < 1e-9 && s[2] == 0)
            skLineSegment(sk, k[0] ~ "s", { "start" : S(s[0], 0), "end" : S(s[0], s[6]) });
        else
        {
            var pts = [];
            for (var i = 0; i <= 16; i += 1)
                pts = append(pts, S(s[0] + sagAt(s, s[6] * i / 16), s[6] * i / 16));
            skFitSpline(sk, k[0] ~ "s", { "points" : pts });
        }
        skLineSegment(sk, k[0] ~ "r", { "start" : S(rimAt(s), s[6]), "end" : S(rimAt(s), R) });
    }
    skLineSegment(sk, "axis", { "start" : S(a[0], 0), "end" : S(b[0], 0) });
    skLineSegment(sk, "edge", { "start" : S(rimAt(a), R), "end" : S(rimAt(b), R) });
    skSolve(sk);
    opRevolve(context, id + "a", { "entities" : qSketchRegion(id + "sk"), "axis" : line(P(0, 0, 0), vector(0, -1, 0)), "angleForward" : 2 * PI * radian });
    opDeleteBodies(context, id + "del", { "entities" : qCreatedBy(id + "sk", EntityType.BODY) });
}

// a flat cable folded in the f-z plane: runs = [[f, z from, z to], ...], or with the f of the far end as a fourth number, joined by
// half-turn bends; t = thickness
function folded(context is Context, id is Id, x0, x1, runs is array, t)
{
    const S = function(f, z) { return vector(f, -z) * mm; };
    const sk = newSketchOnPlane(context, id + "sk", { "sketchPlane" : plane(P(x0, 0, 0), vector(1, 0, 0), vector(0, -1, 0)) });
    const n = size(runs);
    for (var side in [1, -1])
    {
        for (var i = 0; i < n; i += 1)
        {
            const r = runs[i];
            const up = r[2] > r[1] ? 1 : -1;
            const last = size(r) > 3 ? r[3] : r[0];
            const o = last - side * up * t / 2;
            skLineSegment(sk, "l" ~ side ~ "n" ~ i, { "start" : S(r[0] - side * up * t / 2, r[1]), "end" : S(o, r[2]) });
            if (i < n - 1)
            {
                const q = runs[i + 1][0];
                const o2 = q + side * up * t / 2;
                const rad = abs(q - last) / 2 + side * up * (q > last ? 1 : -1) * t / 2;
                skArc(sk, "a" ~ side ~ "n" ~ i, { "start" : S(o, r[2]), "mid" : S((o + o2) / 2, r[2] + up * rad), "end" : S(o2, r[2]) });
            }
        }
    }
    const e = runs[n - 1];
    skLineSegment(sk, "e0", { "start" : S(runs[0][0] - t / 2, runs[0][1]), "end" : S(runs[0][0] + t / 2, runs[0][1]) });
    skLineSegment(sk, "e1", { "start" : S(e[0] - t / 2, e[2]), "end" : S(e[0] + t / 2, e[2]) });
    skSolve(sk);
    opExtrude(context, id + "a", { "entities" : qSketchRegion(id + "sk"), "direction" : vector(1, 0, 0), "endBound" : BoundingType.BLIND, "endDepth" : (x1 - x0) * mm });
    opDeleteBodies(context, id + "del", { "entities" : qCreatedBy(id + "sk", EntityType.BODY) });
}

// round cable through a list of [x, f, z] points
function cable(context is Context, id is Id, pts is array, r)
{
    for (var i = 0; i < size(pts) - 1; i += 1)
    {
        const a = pts[i];
        const b = pts[i + 1];
        fCylinder(context, id + "a" + ("s" ~ i), { "bottomCenter" : P(a[0], a[1], a[2]), "topCenter" : P(b[0], b[1], b[2]), "radius" : r * mm });
        if (i > 0)
            opSphere(context, id + "a" + ("b" ~ i), { "center" : P(a[0], a[1], a[2]), "radius" : r * mm });
    }
    finish(context, id);
}

// ================================================================ display pod
const POD = [18.3, -23.0, 15.6];                    // half width, bottom and top of the box around the screen
const PODFLOOR = -16.7;                             // behind board D the box is only as tall as the screen's carrier needs
const PODMOUTH = [-17.25, 17.25, -21.95, 14.4, 3.3];   // its opening, closed by the cover's rim. Its corners just let board D pass
const PODSCR = [[15.2, 11.1], [-15.2, 11.1], [15.2, -13.4], [-15.2, -13.4]];          // carrier and board D to the body
const PODEAR = [[20.2, 9.5], [-20.2, 9.5], [20.2, -15.5], [-20.2, -15.5]];            // cover to the body, outside the seal
// The pod cable's way out, at both ends of its boot: an opening that lets the cable's plug through end first, its wires folded over it.
// Width, height, and half the distance of the two screws of the frame that holds the boot's flange down
const WAY = [7.2, 3.4, 6.8];
const PODWAY = -18.6;                               // its height on the pod cover: the boot runs below the housing to the main board's bay
const FLANGE = 0.8;                                 // the boot's flange, squeezed, and its frame
const FRAME = 1.5;
const BOOT = [32.5, 13.9];                         // the boot's other end, on the housing: x and z, as the housing is drawn

// The carrier's outline, which board D shares down to its lower screws. It has posts, up to f = post, and ribs [x0, x1, z0, z1] that stop
// 0.8 mm short of them, for thermal pads
const PODRIB = [[11.0, 16.7, -13.4, -5.3], [11.0, 16.7, 3.3, 11.1], [-16.7, -11.0, 3.3, 11.1]];
function podPlate(context is Context, id is Id, f0, f1, post)
{
    rbox(context, id + "a" + "p", -16.7, 16.7, f0, f1, -15.1, 12.7, 1.6, "f");
    if (post > f1)
        for (var i = 0; i < size(PODRIB); i += 1)
            block(context, id + "a" + ("r" ~ i), PODRIB[i][0], PODRIB[i][1], f1 - 0.1, post - 0.8, PODRIB[i][2], PODRIB[i][3]);
    if (post > f1)
        for (var i = 0; i < 4; i += 1)
            cylF(context, id + "a" + ("s" ~ i), PODSCR[i][0], PODSCR[i][1], f1 - 0.1, post, 1.4);
    for (var i = 0; i < 4; i += 1)
        cylF(context, id + "c" + ("h" ~ i), PODSCR[i][0], PODSCR[i][1], f0 - 1, max(f1, post) + 1, 0.85);
}

// Board D: below the lower screws it goes on in two legs, for the store and the watch that shut the screen down when a plug is pulled. Between
// them the pod cable turns forward, out of the pod. Lower end, inner edge, radius of the outer corners, which follow the pod's opening
const LEGS = [-21.4, 4.5, 2.75];
function boardD(context is Context, id is Id, f0, f1)
{
    rbox(context, id + "a" + "p", -16.7, 16.7, f0, f1, -15.1, 12.7, 1.6, "f");
    rbox(context, id + "a" + "legs", -16.7, 16.7, f0, f1, LEGS[0], 0, LEGS[2], "f");
    for (var i = 0; i < 4; i += 1)
        cylF(context, id + "c" + ("h" ~ i), PODSCR[i][0], PODSCR[i][1], f0 - 1, f1 + 1, 0.85);
    rbox(context, id + "c" + "tail", -10.9, 10.9, f0 - 1, f1 + 1, 9.0, 16, 1.0, "f");
    rbox(context, id + "c" + "bay", -LEGS[1], LEGS[1], f0 - 1, f1 + 1, LEGS[0] - 4, -15.1, 1.0, "f");
    finish(context, id);
    for (var s in [1, -1])
        opFillet(context, id + ("toe" ~ s), { "entities" : qContainsPoint(qOwnedByBody(B(id), EntityType.EDGE), P(s * LEGS[1], (f0 + f1) / 2, LEGS[0])), "radius" : 1 * mm });
}

// ears for the pod cover's screws, on the body and on the cover
function podEars(context is Context, id is Id, from, to)
{
    for (var i = 0; i < 4; i += 1)
    {
        const x = PODEAR[i][0];
        const z = PODEAR[i][1];
        cylF(context, id + ("e" ~ i), x, z, from, to, 2.0);
        block(context, id + ("eb" ~ i), min(x, x * 0.84), max(x, x * 0.84), from, to, z - 2.0, z + 2.0);
    }
}

annotation { "Feature Type Name" : "Display pod" }
export const displayPod = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show" }
        definition.draw is PodDraw;
    }
    {
        const er = V(context, "eye_relief");        // flat face of the lens
        const scr = V(context, "disp_plane");       // emitting plane of the screen
        const pf = scr - 0.75;                      // front glass of the panel
        const seat = pf + 1.58;                     // back of the panel = eye-side face of the carrier
        const dr = V(context, "d_rear");            // eye-side face of board D
        const df = dr + 0.8;
        const fr = V(context, "pod_front");
        const cv = fr - 1.2;                        // inside of the cover
        const p1 = [V(context, "pin1_f"), V(context, "pin1_z")];
        const p2 = [V(context, "pin2_f"), V(context, "pin2_z")];
        const e2 = rimAt(LENS[2]);                  // where the front pair sits in the cell
        const e3 = rimAt(LENS[3]);                  // where the field lens sits
        const n0 = e2 + 0.7;                        // end of the cell's grip
        // rear end of the body, where the cell's grip stops. With the cover glass in front, -4 dioptres stand 0.68 mm forward and +2 0.70 back;
        // 0.94 forward the field lens would touch the screen
        const c0 = n0 + 0.75;
        const t1 = 33.3;                            // the focus thread ends here in the body, and the bore for the cell's O-ring begins
        const ce = 37.0;                            // forward end of the cell at 0 dioptres
        const be = ce + 1.2;                        // the bore ends here: at -4 dioptres the cell comes within 0.5 mm of it

        // ---- FN-101 pod body
        var p = id + "body";
        cylF(context, p + "a" + "collar", 0, 0, c0, t1 + 0.4, 19.6);
        cylF(context, p + "a" + "collar2", 0, 0, t1, be + 0.9, 18.8);
        rbox(context, p + "a" + "box", -POD[0], POD[0], seat - 3.2, cv, PODFLOOR, POD[2], 3, "f");
        rbox(context, p + "a" + "foot", -POD[0], POD[0], dr - 1.7, cv, POD[1], 0, 3, "f");               // room for board D's legs and the pod cable
        rbox(context, p + "a" + "lug1", -9, 9, p1[0] - 3.1, p1[0] + 3.1, 14, p1[1] + 3.1, 1.5, "x");
        rbox(context, p + "a" + "lug2", -9, 9, p2[0] - 2.9, p2[0] + 2.9, 12, p2[1] + 2.1, 1.2, "x");
        cylF(context, p + "a" + "drag", 0, p1[1], p1[0] - 5.6, p1[0], 2.5);
        podEars(context, p + "a", cv - 5, cv);
        join(context, p + "j0", B(p + "a"));
        pocketCorners(context, p + "eb", B(p + "a"), "f", cv - 5, cv, 1.5);
        cylF(context, p + "c" + "bore", 0, 0, c0 - 1, t1, 18.1);                        // M37 x 0.75 - 6H, minor diameter
        cylF(context, p + "c" + "seal", 0, 0, t1 - 0.1, be, 17.65);                     // the cell's O-ring runs in here
        rbox(context, p + "c" + "window", -12.5, 12.5, be - 0.1, seat + 0.1, -12.0, 13.0, 1.5, "f");        // for the screen
        rbox(context, p + "c" + "fold", -11.4, 11.4, be - 0.1, seat + 1, 9.0, 14.15, 1.5, "f");             // for the first fold of its tail
        rbox(context, p + "c" + "cav", PODMOUTH[0], PODMOUTH[1], seat, cv + 1, PODFLOOR + 1.05, PODMOUTH[3], PODMOUTH[4], "f");
        ebox(context, p + "c" + "cav2", "f", PODMOUTH, 0, dr - 0.5, cv + 1);
        cylX(context, p + "c" + "pin1", p1[0], p1[1], -10, 10, 1.53);
        cylX(context, p + "c" + "pin2", p2[0], p2[1], -10, 10, 1.505);
        rbox(context, p + "c" + "relief1", -4.5, 4.5, p1[0] - 1.8, p1[0] + 6, p1[1] - 1.8, p1[1] + 4, 1.5, "z");
        block(context, p + "c" + "relief2", -4.5, 4.5, p2[0] - 4, p2[0] + 4, POD[2] + 0.1, p2[1] + 4);
        cylF(context, p + "c" + "dragt", 0, p1[1], p1[0] - 7, p1[0], 1.03);             // M2.5 set screw on a nylon pellet
        for (var i = 0; i < 4; i += 1)
        {
            cylF(context, p + "c" + ("t" ~ i), PODSCR[i][0], PODSCR[i][1], seat - 2.6, seat + 1, 0.625);      // M1.6, short of the bore the O-ring runs in
            cylF(context, p + "c" + ("et" ~ i), PODEAR[i][0], PODEAR[i][1], cv - 3.6, cv + 1, 0.625);         // M1.6
        }
        finish(context, p);
        label(context, B(p), "FN-101", "Pod body", C_AL, "Aluminium 6061-T6", AL);

        // ---- FN-102 pod cover: its rim plugs into the body with an O-ring, and the pod cable leaves through it
        p = id + "cover";
        rbox(context, p + "a" + "p", -POD[0], POD[0], cv, fr, POD[1], POD[2], 3, "f");
        rim(context, p + "a" + "rim", "f", PODMOUTH, cv, -1);
        podEars(context, p + "a", cv, fr);
        for (var s in [1, -1])                      // blind threads for the boot's frame, their bosses run into the rim
            cylF(context, p + "a" + ("b" ~ s), s * WAY[2], PODWAY, cv - 1.4, cv + 0.1, 2.0);
        join(context, p + "j0", B(p + "a"));
        pocketCorners(context, p + "eb", B(p + "a"), "f", cv, fr, 1.5);
        breakEdges(context, p + "br", B(p + "a"), "f", fr, 0.4);
        for (var i = 0; i < 4; i += 1)
            sink(context, p + "c" + ("h" ~ i), "f", PODEAR[i][0], PODEAR[i][1], fr, -1, cv - 1, M16);
        for (var s in [1, -1])
            cylF(context, p + "c" + ("t" ~ s), s * WAY[2], PODWAY, cv - 0.75, fr + 1, 0.625);
        rbox(context, p + "c" + "way", -WAY[0] / 2, WAY[0] / 2, cv - 3, fr + 1, PODWAY - WAY[1] / 2, PODWAY + WAY[1] / 2, WAY[1] / 2 - 0.01, "f");
        finish(context, p);
        label(context, B(p), "FN-102", "Pod cover", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-103 lens cell: holds the three lenses and screws in the pod for focus, 0.23 mm per dioptre. The thread is on the wet side,
        // an O-ring behind it
        p = id + "cell";
        cylF(context, p + "a" + "grip", 0, 0, er - 1.2, n0, 20.2);
        cylF(context, p + "a" + "thread", 0, 0, n0 - 0.1, 32.45, 18.45);            // M37 x 0.75 - 6g
        cylF(context, p + "a" + "end", 0, 0, 32.4, 34.4, 17.57);
        cylF(context, p + "a" + "neck", 0, 0, 34.3, 35.85, 16.9);                   // the O-ring's groove
        cylF(context, p + "a" + "end2", 0, 0, 35.75, ce, 17.57);
        cylF(context, p + "c" + "pair", 0, 0, er - 2, e2, 18.95);
        fCone(context, p + "c" + "cone", { "bottomCenter" : P(0, e2 - 0.01, 0), "topCenter" : P(0, e3 + 0.01, 0), "bottomRadius" : 17.65 * mm, "topRadius" : 15.5 * mm });
        cylF(context, p + "c" + "field", 0, 0, e3, ce + 1, 16.15);
        for (var i = 0; i < 30; i += 1)
            cylF(context, p + "c" + ("k" ~ i), 20.75 * cos(i * 12 * degree), 20.75 * sin(i * 12 * degree), er + 5.5, e2 + 1, 1.0);
        finish(context, p);
        label(context, B(p), "FN-103", "Lens cell", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-104 pancake lens, from mechanical/optics/designs/pancake-20.json
        const specs = [["Lens 1, with the polariser film on its flat face", 0, 1, 18.9, "COP", 1.01], ["Lens 2, half mirror on the cemented face", 1, 2, 18.9, "Polycarbonate", 1.20],
                ["Lens 3, field lens", 3, 4, 16.1, "COP", 1.01]];
        for (var i = 0; i < 3; i += 1)
        {
            p = id + ("lens" ~ i);
            element(context, p, LENS[specs[i][1]], LENS[specs[i][2]], specs[i][3]);
            label(context, B(p), "FN-104", specs[i][0], C_GLASS, specs[i][4], specs[i][5]);
        }

        // the glass that the outside touches: laminated on the polariser film with a soft gel, and sealed in the cell with silicone. The lens behind
        // it carries the water's weight
        p = id + "glass";
        cylF(context, p + "a" + "g", 0, 0, er - 0.95, er - 0.01, 18.75);
        label(context, B(p), "FN-104", "Cover glass 0.7 mm on optical gel", C_GLASS, "Strengthened glass", 2.4);

        // ---- FN-107 retaining ring behind the field lens
        p = id + "ring";
        cylF(context, p + "a" + "r", 0, 0, rimAt(LENS[4]) + 0.02, ce, 16.1);
        cylF(context, p + "c" + "b", 0, 0, rimAt(LENS[4]) - 1, ce + 1, 14.5);
        finish(context, p);
        label(context, B(p), "FN-107", "Field lens retaining ring", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-105 eyecup, turns with the cell. It narrows towards the eye: a straight one 9 mm shorter would still press on the side of the
        // nose (mechanical/helmet). At its rim the picture's light is 11.5 mm from the axis at most, with the eye 4 mm off it.
        p = id + "cup";
        cylF(context, p + "a" + "sleeve", 0, 0, er - 1.3, er + 5, 21.5);
        cylF(context, p + "a" + "root", 0, 0, er - 3, er - 1.2, 22.2);
        fCone(context, p + "a" + "cup", { "bottomCenter" : P(0, er - 10, 0), "topCenter" : P(0, er - 3, 0), "bottomRadius" : 17.5 * mm, "topRadius" : 22.2 * mm });
        cylF(context, p + "c" + "s", 0, 0, er - 1.25, er + 6, 20.25);
        cylF(context, p + "c" + "lip", 0, 0, er - 2.4, er, 18.95);
        cylF(context, p + "c" + "r", 0, 0, er - 3.01, er - 2.0, 20.47);
        fCone(context, p + "c" + "v", { "bottomCenter" : P(0, er - 11, 0), "topCenter" : P(0, er - 3, 0), "bottomRadius" : 15.09 * mm, "topRadius" : 20.47 * mm });
        finish(context, p);
        opFillet(context, p + "soft", { "entities" : qCoincidesWithPlane(qOwnedByBody(B(p), EntityType.EDGE), plane(P(0, er - 10, 0), vector(0, 1, 0))), "radius" : 0.6 * mm });
        label(context, B(p), "FN-105", "Eyecup", C_SIL, "Silicone 50A", SIL);

        // ---- FN-106 display carrier: the panel is bonded to it with its tail at the top, and the tail folds over the upper edge
        p = id + "carrier";
        podPlate(context, p, seat, seat + 1, dr);
        rbox(context, p + "c" + "tail", -10.8, 10.8, seat - 1, seat + 2, 12.2, 18, 0.4, "f");
        rbox(context, p + "c" + "lean", -10.8, 10.8, seat + 0.55, seat + 2, 8.6, 18, 0.9, "f");             // the tail leans in here, so its fold stays low
        finish(context, p);
        label(context, B(p), "FN-106", "Display carrier", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
            return;

        // ---- FN-302 screen and its tail. Outline from the seller's page. The screen stands on its head, so that its tail comes
        // over board D's upper edge with the contacts towards the board; its scan direction turns the picture back
        p = id + "panel";
        block(context, p + "a" + "p", -10.545, 10.545, pf, seat, -10.5, 12.1);
        shop(context, B(p), "FN-302", "Screen, 1.03 inch micro-OLED 2560 x 2560", C_CHIP, 2);
        p = id + "active";
        block(context, p + "a" + "p", -9.216, 9.216, pf - 0.04, pf - 0.005, -9.216, 9.216);
        label(context, B(p), "FN-302", "Screen, lit area", [0.15, 0.55, 0.95, 1], "None", 0.01);
        p = id + "tail";
        folded(context, p, -10.2, 10.2, [[seat - 0.8, 12.12, 13.1], [seat + 0.63, 13.1, -13.0, seat + 3.2], [seat + 4.6, -13.0, 9.4], [df + 0.35, 9.4, 4.45]], 0.12);
        for (var s in [1, -1])                      // narrower for its connector
            block(context, p + "c" + ("n" ~ s), s > 0 ? 8.2 : -11, s > 0 ? 11 : -8.2, dr, df + 2, 2, 12);
        finish(context, p);
        label(context, B(p), "FN-302", "Screen tail", C_FLEX, "Polyimide flex", 1.9);

        // ---- FN-202 board D
        p = id + "bd";
        boardD(context, p, dr, df);
        label(context, B(p), "FN-202", "Board D, display", C_PCB, "FR4", FR4);
        p = id + "dparts";
        const dp = [["Screen connector", 0, 2.4, 18.3, 3.3, 1.0, 1], ["Pod cable connector with its plug", 0, -8.4, 19, 6.2, 1.1, 1], ["Screen supply converter", 13.9, 6.6, 2, 2, 0.8, 0],
                ["Supply inductor", 12.4, -6.2, 2.5, 2.0, 1.2, 0]];
        for (var i = 0; i < size(dp); i += 1)
        {
            const c = dp[i];
            block(context, p + "a" + ("u" ~ i), c[1] - c[3] / 2, c[1] + c[3] / 2, df, df + c[5], c[2] - c[4] / 2, c[2] + c[4] / 2);
            label(context, B(p + "a" + ("u" ~ i)), "FN-202", c[0], c[6] == 1 ? C_CONN : C_CHIP, "Mixed", 2.0);
        }

        // three pads take the heat of board D's converters to the carrier's ribs, and from there it goes to the pod
        const pads = [[11.2, 16.5, -11.7, -5.5], [11.2, 16.5, 3.5, 9.1], [-16.5, -11.2, 3.5, 9.1]];
        for (var i = 0; i < size(pads); i += 1)
        {
            p = id + ("dpad" ~ i);
            block(context, p + "a" + "p", pads[i][0], pads[i][1], dr - 0.8, dr, pads[i][2], pads[i][3]);
            label(context, B(p), "FN-115", "Thermal pad, 0.8 mm", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);
        }

        // ---- hardware: one set of screws holds carrier and board D, another the cover, outside its O-ring
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("scr" ~ i);
            cylF(context, p + "a" + "h", PODSCR[i][0], PODSCR[i][1], df, df + 1.3, 1.6);
            cylF(context, p + "a" + "s", PODSCR[i][0], PODSCR[i][1], df - 8, df + 0.01, 0.6);
            finish(context, p);
            shop(context, B(p), "FN-359", "Screw M1.6 x 8, pan head", C_STEEL, 0.14);
            p = id + ("cscr" ~ i);
            screwSunk(context, p, "f", PODEAR[i][0], PODEAR[i][1], fr, -1, 4, M16);
            shop(context, B(p), "FN-336", "Screw M1.6 x 4, countersunk, pod cover", C_STEEL, 0.07);
        }
        rimRing(context, id + "coring", "f", PODMOUTH, cv, -1, "FN-344", "O-ring 41 x 1, pod cover");
        roundRing(context, id + "loring", "f", 0, 0, 34.48, 35.67, 16.92, 17.63, "FN-345", "O-ring 33 x 1, lens cell");
        p = id + "drag";
        cylF(context, p + "a" + "s", 0, p1[1], p1[0] - 5.6, p1[0] - 2.6, 1.0);
        cylF(context, p + "c" + "hex", 0, p1[1], p1[0] - 6, p1[0] - 4.4, 0.65);
        finish(context, p);
        shop(context, B(p), "FN-326", "Set screw M2.5 x 3, drag on the eye-spacing pin", C_STEEL, 0.07);
        p = id + "pellet";
        cylF(context, p + "a" + "s", 0, p1[1], p1[0] - 2.59, p1[0] - 1.55, 0.98);
        label(context, B(p), "FN-337", "Drag pellet, nylon 2 x 1", [0.95, 0.95, 0.92, 1], "Nylon 6/6", 1.14);

        opMateConnector(context, id + "slide", { "owner" : B(id + "body"),
                    "coordSystem" : coordSystem(P(0, p2[0], p2[1]), vector(0, 1, 0), vector(1, 0, 0)) });
    }, { draw : PodDraw.ALL });

// ================================================================ camera module, on its own axis
annotation { "Feature Type Name" : "Camera module" }
export const cameraModule = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show" }
        definition.draw is PodDraw;
    }
    {
        const br = V(context, "b_rear");            // eye-side face of board B
        const bf = br + 1.2;                        // the cell sits on this face
        const tip = V(context, "lens_front");
        const fw = V(context, "front");             // outer face of the housing's front wall
        const sh = fw - 2;                          // the cell's shoulder rests on the inside of that wall
        const back = tip - 24.77;                   // rear end of the lens
        const h = 11.7;

        // ---- FN-121 camera cell: sensor board on its rear face, lens thread. Aligned on the bench as one unit, focused, and closed by a window in
        // front; an O-ring round its tube seals it in the housing, and a nut on the tube holds it there, so no screw goes through the front wall
        var p = id + "cell";
        rbox(context, p + "a" + "rear", -h, h, bf + 0.1, bf + 4.0, -h, h, 2.6, "f");
        turned(context, p + "a" + "tube", 0, 0, [[bf + 3.9, back + 7.6, 9.25], [back + 7.5, sh, 10.2], [sh - 0.1, fw - 1.6, 10.7], [fw - 1.65, fw - 0.35, 9.95], [fw - 0.4, fw, 10.7], [fw - 0.05, tip - 0.45, 10.5]]);
        fbox(context, p + "a" + "front", -h, h, sh - 2.2, sh, -h, h, [11.6, 11.6, 2.6, 2.6]);          // round above, as the housing is there on the wearer's right
        cylF(context, p + "a" + "pinb", 9.7, -9.7, sh - 3.5, sh - 2.1, 2.0);
        rbox(context, p + "c" + "sensor", -10.3, 10.3, bf - 1, bf + 2.6, -8.7, 8.7, 1, "f");
        cylF(context, p + "c" + "trap", 0, 0, bf + 2.5, back + 0.1, 7.4);
        cylF(context, p + "c" + "thread", 0, 0, back - 0.6, back + 8.1, 7.73);          // M16 x 0.5 - 6H, minor diameter
        cylF(context, p + "c" + "head", 0, 0, back + 8.0, tip + 1, 9.1);
        cylF(context, p + "c" + "pin", 9.9, -9.9, sh - 2.75, sh + 1, 0.75);
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("t" ~ i), 9.9 * CORNERS[i][0], 9.9 * CORNERS[i][1], bf - 1, bf + 4.1, 0.625);            // M1.6
        finish(context, p);
        label(context, B(p), "FN-121", "Camera cell", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-123 film between the cell and board B: the board's 1 W goes through it, its live tracks stay insulated
        p = id + "film";
        rbox(context, p + "a" + "f", -h, h, bf + 0.002, bf + 0.098, -h, h, 2.6, "f");
        rbox(context, p + "c" + "w", -10.3, 10.3, bf - 1, bf + 1, -8.7, 8.7, 1, "f");
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("h" ~ i), 9.9 * CORNERS[i][0], 9.9 * CORNERS[i][1], bf - 1, bf + 1, 0.9);
        finish(context, p);
        label(context, B(p), "FN-123", "Insulating thermal film, 0.1 mm", C_FLEX, "Polyimide film", 1.5);

        // ---- FN-122 nut on the cell's tube, M21 x 0.5, against the outside of the housing's front wall
        p = id + "nut";
        cylF(context, p + "a" + "o", 0, 0, fw, fw + 1.6, 11.5);
        cylF(context, p + "c" + "b", 0, 0, fw - 1, fw + 3, 10.51);
        block(context, p + "c" + "k0", -13, 13, fw + 0.9, fw + 3, -0.8, 0.8);                    // slots for a spanner
        block(context, p + "c" + "k1", -0.8, 0.8, fw + 0.9, fw + 3, -13, 13);
        finish(context, p);
        label(context, B(p), "FN-122", "Camera nut", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-129 cap that presses the window on its O-ring, on the same thread. The picture's corners pass it 41.5 degrees off the axis
        p = id + "cap";
        cylF(context, p + "a" + "o", 0, 0, fw + 1.8, tip + 2.0, 11.5);
        cylF(context, p + "c" + "thread", 0, 0, fw + 1, tip - 0.4, 10.51);
        cylF(context, p + "c" + "seat", 0, 0, tip - 0.5, tip + 1.31, 10.1);
        fCone(context, p + "c" + "view", { "bottomCenter" : P(0, tip + 1.3, 0), "topCenter" : P(0, tip + 2.01, 0), "bottomRadius" : 9.25 * mm, "topRadius" : 10.2 * mm });
        for (var i = 0; i < 18; i += 1)
            cylF(context, p + "c" + ("k" ~ i), 11.9 * cos(i * 20 * degree), 11.9 * sin(i * 20 * degree), tip + 0.2, tip + 3, 0.7);
        finish(context, p);
        label(context, B(p), "FN-129", "Camera window cap", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
            return;

        // ---- FN-201 board B
        p = id + "bb";
        rbox(context, p + "a" + "p", -h, h, br, bf, -h, h, 2.1, "f");
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("h" ~ i), 9.9 * CORNERS[i][0], 9.9 * CORNERS[i][1], br - 1, bf + 1, 0.85);
        finish(context, p);
        label(context, B(p), "FN-201", "Board B, low-light sensor", C_PCB, "FR4", FR4);
        p = id + "sensor";
        block(context, p + "a" + "ic", -10, 10, bf, bf + 1.4, -8.4, 8.4);
        shop(context, B(p), "FN-301", "Image sensor IMX585-AAMJ1", C_CHIP, 1.6);
        p = id + "sglass";
        block(context, p + "a" + "g", -8.6, 8.6, bf + 1.41, bf + 2.0, -7, 7);
        label(context, B(p), "FN-301", "Image sensor, cover glass", C_GLASS, "Glass", 2.5);
        p = id + "bparts";
        const bp = [["Camera flex connector FH26-39S", 0, -8.7, 13.2, 3.3, 1.0, 1], ["Sensor regulator", -6, 4, 2.0, 2.0, 0.8, 0], ["Sensor regulator", 0, 4, 2.0, 2.0, 0.8, 0],
                ["Sensor regulator", 6, 4, 2.0, 2.0, 0.8, 0]];
        for (var i = 0; i < size(bp); i += 1)
        {
            const c = bp[i];
            block(context, p + "a" + ("u" ~ i), c[1] - c[3] / 2, c[1] + c[3] / 2, br - c[5], br, c[2] - c[4] / 2, c[2] + c[4] / 2);
            label(context, B(p + "a" + ("u" ~ i)), "FN-201", c[0], c[6] == 1 ? C_CONN : C_CHIP, "Mixed", 2.0);
        }

        // ---- FN-303 lens: 18 mm head, M16 x 0.5 tail, drawn at the thread's minor diameter
        p = id + "lens";
        turned(context, p + "a", 0, 0, [[back, back + 8.7, 7.7], [back + 8.6, tip, 9.0]]);
        cylF(context, p + "c" + "front", 0, 0, tip - 1.6, tip + 1, 8.0);
        cylF(context, p + "c" + "rear", 0, 0, back - 1, back + 0.6, 5.5);
        finish(context, p);
        shop(context, B(p), "FN-303", "Low-light lens, 6 mm f/1.0, M16", C_LENS, 13);
        p = id + "lensg";
        cylF(context, p + "a" + "g", 0, 0, tip - 1.59, tip - 1.0, 7.95);
        label(context, B(p), "FN-303", "Low-light lens, front element", C_GLASS, "Glass", 3);

        p = id + "window";
        cylF(context, p + "a" + "g", 0, 0, tip + 0.3, tip + 1.29, 10.0);
        shop(context, B(p), "FN-346", "Camera window, sapphire 20 x 1", C_GLASS, 1.25);
        roundRing(context, id + "oring", "f", 0, 0, tip - 0.44, tip + 0.29, 9.12, 10.05, "FN-318", "O-ring 18 x 1, camera window");
        roundRing(context, id + "boring", "f", 0, 0, fw - 1.57, fw - 0.42, 9.97, 10.69, "FN-347", "O-ring 19 x 1, camera in the housing");
        p = id + "pin";
        cylF(context, p + "a" + "p", 9.9, -9.9, sh - 2.7, sh + 1.2, 0.745);
        shop(context, B(p), "FN-358", "Dowel pin 1.5 x 4", C_STEEL, 0.05);
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("bscr" ~ i);
            screwF(context, p, 9.9 * CORNERS[i][0], 9.9 * CORNERS[i][1], br, 4, 1.6, 1.3, 0.6);
            shop(context, B(p), "FN-332", "Screw M1.6 x 4, pan head", C_STEEL, 0.09);
        }
        opMateConnector(context, id + "seat", { "owner" : B(id + "cell"),
                    "coordSystem" : coordSystem(P(0, sh, 0), vector(1, 0, 0), vector(0, 0, 1)) });
    }, { draw : PodDraw.ALL });

// ================================================================ the two brackets that fit the sensor head to a face and a helmet
// The housing and everything in it is drawn with its rear cover at HOME ahead of the eyes and its cameras at HOMEZ above them, and then
// moved to where the variables "rear" and "cam_z" want it. Only these two parts, and the pod cables, change with it. Places on the housing
// are given as it is drawn.
const HOME = 38.5;
const HOMEZ = 34;
const ARM = [[15.0, 44.1, 4.2], [13.0, 50.2, 3.4], [-15.0, 44.1, 4.2], [-13.0, 50.2, 3.4]];      // pod carrier to the housing's top, M2.5 x 8: x, f, and its head above that top
const DOWEL = [[17.4, 50.6], [-17.4, 50.6]];                                    // and its two dowel pins, 2 x 6
const FOOT = [[13.7, 55.8], [-13.7, 55.8], [13.7, 66.5], [-13.7, 66.5]];        // mount bridge to the housing's top, M2.5 x 6
// The mount's shoe, Wilcox 51700G01, measured on the seller's two photographs to about half a millimetre: [x, f] from the middle of its four
// screws, right half from the front edge to the tip. Measure the bought shoe and correct these, shoe_pitch, shoe_depth and shoe_screws.
const SHOE_TOP = [[14.7, 0.7], [10.06, -19.5], [4.1, -25.2]];                    // dovetail, its widest outline
const SHOE_NECK = [[11.62, 0.7], [7.34, -17.95], [2.9, -22.2]];                  // the same 3 mm further in, where it stands on the base
const SHOE_BASE = [15.3, -15.1, 14.3, 3.0];                                      // half width, rear edge, front edge, thickness
const SPOT = [15.75, 42.4];                         // axis of the spot light's barrel, which the bridge leaves room for
const FLAP = [78.3, 51.5];                          // pivot of the flaps before the low-light lenses, on the bridge's sides: f and z. In the plane of their rear faces, so that open they lie flat
const FLAP_OPEN = [265, 266.5];                     // degrees from closed to lying on the housing's top, forwards and up: the near lens's flap, the one with the hole
const NEAR = [10.0, 3.0, 88.3, 132.0];              // the near lens, from ../optics/near.py: radius, thickness in its middle, radii of its front and its hollow rear
const NEARLIP = [3.1, 4.0];                         // its flap: the lip before the lens's front edge begins this far ahead of the window cap, and ends the frame here
// The battery cable's plug lies behind the mount bridge's head, right under the helmet mount. Its socket looks back at the wearer: height of its axis,
// the inner face of the panel that holds it and the front end of the chamber behind that, as worn
const SOCKET = [41, 94, 112.7];
const PANEL = 2.0;                                  // the panel's thickness
const CORD = 155;                                   // the plug's cable leaves to the wearer's right and up to the helmet, this many degrees from the left by way of up
const NECK = [76.5, 39.2, 6.2];                     // the way down for its wires: a slot that starts here ahead of the eyes, leans so many degrees, and is this deep
const FOOTRING = [9.9, 54.5, 69.5, 4.0];            // middle of the O-ring's groove round that slot's lower end: half width, from, to, corner radius

// ---- FN-125 pod carrier: holds the eye-spacing pins, on the housing's top. The pods hang before the rear cover: with this part they come off together
function podCarrier(context is Context, id is Id)
{
    const p1 = [V(context, "pin1_f"), V(context, "pin1_z")];
    const p2 = [V(context, "pin2_f"), V(context, "pin2_z")];
    const o = V(context, "rear") - HOME;
    const zt = V(context, "top_z");
    const a0 = o + 40.7;                            // the beam runs across the housing's top, just ahead of the rear cover
    const a1 = a0 + 6.0;
    const h = 6.0;
    const low = p2[1] - 2.3;                        // 0.3 mm above the pods' covers
    block(context, id + "a" + "beam", -50.0, 50.0, a0, a1, zt, zt + h);
    for (var s in [1, -1])
    {
        const n = s > 0 ? "L" : "R";
        for (var k in [["in", 13.2, 17.0], ["out", 47.0, 50.0]])
        {
            const x0 = s > 0 ? k[1] : -k[2];
            const x1 = s > 0 ? k[2] : -k[1];
            // from the rear pin over the front one to the beam, clear of the pods below and of the rear cover, which comes off backwards
            prism(context, id + "a" + (k[0] ~ n), "x", [[p1[0] - 3.0, p1[1] + 3.0], [p1[0] - 3.0, p1[1] - 2.2], [p1[0] - 1.6, p1[1] - 3.2], [p2[0] - 2.4, low], [o + HOME - 1.6, low],
                        [a0 + 0.1, zt + 0.4], [a1 - 0.1, zt + 0.4], [a1 - 0.1, zt + h], [p1[0] + 3.0, p1[1] + 3.0]], x0, x1);
            for (var c in [["a", p1[0] - 3.0, p1[1] + 3.0, 2.9], ["b", a1 - 0.1, zt + h, 3.0], ["c", p1[0] + 3.0, p1[1] + 3.0, 8.0]])
                opFillet(context, id + "a" + (k[0] ~ n ~ c[0]), { "entities" : qClosestTo(qParallelEdges(qOwnedByBody(B(id + "a" + (k[0] ~ n)), EntityType.EDGE), vector(1, 0, 0)), P((x0 + x1) / 2, c[1], c[2])), "radius" : c[3] * mm });
        }
        rbox(context, id + "a" + ("foot" ~ n), s > 0 ? 9.6 : -20.0, s > 0 ? 20.0 : -9.6, a0 + 1, o + 53.0, zt, zt + ARM[1][2], 1.5, "z");
    }
    for (var s in [1, -1])                          // eye-spacing pins, reamed through both lugs in one setup
        for (var q in [p1, p2])
            cylX(context, id + "c" + ((q == p1 ? "p1" : "p2") ~ (s > 0 ? "L" : "R")), q[0], q[1], s > 0 ? 12.0 : -51, s > 0 ? 51 : -12.0, 1.505);
    for (var i = 0; i < 4; i += 1)
    {
        sink(context, id + "c" + ("s" ~ i), "z", ARM[i][0], ARM[i][1] + o, zt + ARM[i][2], -1, zt - 1, M25);
        cylZ(context, id + "c" + ("sb" ~ i), ARM[i][0], ARM[i][1] + o, zt + ARM[i][2] - 0.01, zt + 9, 2.75);
    }
    for (var s in [1, -1])                          // drilled hollow from its ends, with a small hole at the bottom for water to run out
    {
        cylX(context, id + "c" + ("tube" ~ s), a0 + 3.0, zt + 3.4, s > 0 ? 21.5 : -52, s > 0 ? 52 : -21.5, 1.8);
        cylF(context, id + "c" + ("dry" ~ s), s * 22.6, zt + 2.3, a0 - 1, a0 + 3, 0.6);
    }
    block(context, id + "c" + "lid", 42.4, 52, a0 - 1, a1 + 1, zt - 1, zt + 0.7);        // the button bay's frame stands a little higher than the housing
    for (var i = 0; i < 2; i += 1)
        cylZ(context, id + "c" + ("d" ~ i), DOWEL[i][0], DOWEL[i][1] + o, zt - 1, zt + 4, 1.0);
    finish(context, id);
    label(context, B(id), "FN-125", "Pod carrier", C_AL2, "Aluminium 7075-T651", 2.81);
}

// places of the shoe's four screws, [x, f]
function shoeScrews(context is Context) returns array
{
    const g = V(context, "shoe_screws");
    const x = V(context, "shoe_pitch") / 2;
    const f = V(context, "shoe_depth") / 2;
    return [[x, g - f], [-x, g - f], [x, g + f], [-x, g + f]];
}

// ---- FN-126 mount bridge: carries the mount's shoe where the mount reaches it, and the battery cable's socket below that. A plate on the
// housing's top with an O-ring, a hollow neck that leans forward, and a head: a chamber for the socket, closed by a cap in front, with the shoe's seat on it
function mountBridge(context is Context, id is Id)
{
    const o = V(context, "rear") - HOME;
    const zt = V(context, "top_z");
    const zs = V(context, "shoe_z");
    const g = V(context, "shoe_screws");
    const back = g + SHOE_BASE[1] - 0.5;
    const e = g + 12.2;                             // its front edge, 2.4 mm ahead of the front screws
    const seat = zs - 4.0;                          // underside of the plate that the shoe stands on
    const r0 = o + 53.2;                            // the foot, from here
    const r1 = o + FLAP[0];                         // and its arms to here, to the flaps' pivots, so high
    const h1 = V(context, "cam_z") - HOMEZ + FLAP[1];
    const zp = zt + 2.2;                            // top of the foot
    const sr = 8.3;                                 // outside radius of the head, and half the neck's width
    const sz = SOCKET[0];
    const tip = SOCKET[2];
    const k = tan(NECK[1] * degree);
    const at = function(z, off) { return [NECK[0] + (z - zt) / k + off / sin(NECK[1] * degree), z]; };           // on the neck, off its middle line
    const w = NECK[2] / 2 + 1.5;
    rbox(context, id + "a" + "foot", -16.5, 16.5, r0, o + 71.8, zt, zp, 2.5, "z");
    for (var s in [1, -1])
    {
        const n = s > 0 ? "L" : "R";
        cylX(context, id + "a" + ("hub" ~ n), r1, h1, s > 0 ? 11.4 : -16.5, s > 0 ? 16.5 : -11.4, 3.2);
        prism(context, id + "a" + ("hubb" ~ n), "x", [[o + 69.8, zt], [r1 - 5, zt], [r1 + 0.7, h1 - 3.1], [r1 - 1.3, h1 + 2.9], [o + 69.8, zp + 1]], s > 0 ? 11.4 : -16.5, s > 0 ? 16.5 : -11.4);
    }
    prism(context, id + "a" + "neck", "x", [at(zt + 0.5, -w), at(sz, -w), [tip, sz], [tip, zt + (tip - at(zt, w)[0]) * k], at(zt + 0.5, w)], -sr, sr);
    cylF(context, id + "a" + "head", 0, sz, SOCKET[1] - PANEL, tip, sr);
    block(context, id + "a" + "sides", -sr, sr, SOCKET[1] - PANEL, tip, sz, seat + 0.1);
    rbox(context, id + "a" + "seat", -15.3, 15.3, back, e, seat, zs, 2.5, "z");
    rbox(context, id + "a" + "eye", 10, 21.0, back + 0.8, back + 8.8, seat, zs, 3.5, "z");       // an eye for a lanyard to the helmet, under the mount's receiver
    join(context, id + "j0", B(id + "a"));
    const leaning = vector(0, -cos(NECK[1] * degree), sin(NECK[1] * degree));
    opFillet(context, id + "neckr", { "entities" : qParallelEdges(qOwnedByBody(B(id + "a"), EntityType.EDGE), leaning), "radius" : 2.5 * mm });
    for (var k in [["root", zp, 1.5], ["wing", seat, 2.0]])     // its root on the foot, and the head's under the seat, are rounded: they carry the goggle when the mount is knocked
        roundInside(context, id + k[0], B(id + "a"), "z", k[1], k[2], sr + 0.1);
    breakEdges(context, id + "br", B(id + "a"), "z", seat, 0.6);
    const holes = shoeScrews(context);
    // weight taken out: under the shoe's base ahead of the chamber, and at the seat's waist, between the screws
    rbox(context, id + "c" + "front", -9.4, 9.4, tip + 0.9, e - 1.8, seat - 0.5, zs + 1, 1.5, "z");
    for (var s in [1, -1])
        rbox(context, id + "c" + ("waist" ~ s), s > 0 ? 11.0 : -25, s > 0 ? 25 : -11.0, holes[0][1] + 4.0, holes[2][1] - 4.0, seat - 1, zs + 1, 3, "z");
    cylZ(context, id + "c" + "cord", 17.6, back + 4.8, seat - 1, zs + 1, 1.8);
    for (var i = 0; i < 4; i += 1)
    {
        cylZ(context, id + "c" + ("h" ~ i), FOOT[i][0], FOOT[i][1] + o, zt - 1, zt + 5, 1.35);
        cylZ(context, id + "c" + ("t" ~ i), holes[i][0], holes[i][1], seat - 1, zs + 1, 1.15);          // No. 4-40, for the shoe
    }
    cylF(context, id + "c" + "spot", SPOT[0], V(context, "cam_z") - HOMEZ + SPOT[1], V(context, "front") - 1, V(context, "front") + 12, 6.3);
    for (var s in [1, -1])                          // pivots of the lens flaps, M3
        cylX(context, id + "c" + ("fp" ~ s), FLAP[0] + o, V(context, "cam_z") - HOMEZ + FLAP[1], s > 0 ? 11.3 : -18, s > 0 ? 18 : -11.3, 1.25);
    // the chamber from the front, with the seat of its cap, M15 x 0.5; and the wires' slot from below
    cylF(context, id + "c" + "chamber", 0, sz, SOCKET[1], tip + 1, 6.8);
    cylF(context, id + "c" + "thread", 0, sz, tip - 4.4, tip + 1, 7.23);
    prism(context, id + "c" + "slot", "x", [at(zt - 1, -NECK[2] / 2), at(sz - 3, -NECK[2] / 2), at(sz - 6, NECK[2] / 2), at(zt - 1, NECK[2] / 2)], -7.0, 7.0);
    opFillet(context, id + "c" + "slotr", { "entities" : qParallelEdges(qCreatedBy(id + "c" + "slot" + "ex", EntityType.EDGE), vector(0, -cos(NECK[1] * degree), sin(NECK[1] * degree))), "radius" : (NECK[2] / 2 - 0.05) * mm });
    const ring = [-FOOTRING[0], FOOTRING[0], FOOTRING[1] + o, FOOTRING[2] + o, FOOTRING[3]];
    ebox(context, id + "c" + "groove" + "a" + "o", "z", ring, 0.65, zt - 1, zt + GLAND);
    ebox(context, id + "c" + "groove" + "c" + "i", "z", ring, -0.65, zt - 2, zt + 2);
    finish(context, id + "c" + "groove");
    finish(context, id);
    // the socket's hole, with a flat that turns its plug the right way
    cylF(context, id + "h" + "hole", 0, sz, SOCKET[1] - PANEL - 1, SOCKET[1] + 1, 4.55);
    prism(context, id + "e" + "flat", "f", socketFlat([0, sz], CORD, 3.45), SOCKET[1] - PANEL - 2, SOCKET[1] + 2);
    cut(context, id + "hk", B(id + "h"), B(id + "e"));
    cut(context, id + "dk", B(id + "a"), B(id + "h"));
    label(context, B(id), "FN-126", "Mount bridge", C_AL2, "Aluminium 7075-T651", 2.81);
}

// ---- FN-136 cap of a socket's chamber, with an O-ring on its nose: the socket goes in and out here. The same at the goggle and at the pack. Along an
// axis as for onAxis: tip = the chamber's open end, s = the way out of it
function socketCap(context is Context, id is Id, axis is string, at is array, tip, s)
{
    const rod = function(q, d0, d1, r) { fCylinder(context, q, { "bottomCenter" : onAxis(axis, at[0], at[1], tip - s * d0), "topCenter" : onAxis(axis, at[0], at[1], tip - s * d1), "radius" : r * mm }); };
    rod(id + "a" + "nose", 7.3, 4.3, 6.75);
    rod(id + "a" + "thread", 4.38, 0.4, 7.21);
    rod(id + "c" + "in", 8, 2.2, 4.9);
    rod(id + "c" + "groove" + "a" + "o", 6.6, 5.3, 8);
    rod(id + "c" + "groove" + "c" + "i", 7, 5, 6.8 - GLAND);
    finish(context, id + "c" + "groove");
    fCuboid(context, id + "c" + "slot", { "corner1" : onAxis(axis, at[0] - 9, at[1] - 0.8, tip - s * 1.5), "corner2" : onAxis(axis, at[0] + 9, at[1] + 0.8, tip + s) });       // for a wide screwdriver
    finish(context, id);
    label(context, B(id), "FN-136", "Socket chamber cap", C_AL2, "Aluminium 6061-T6", AL);
}

function capRing(context is Context, id is Id, axis is string, at is array, tip, s)
{
    roundRing(context, id, axis, at[0], at[1], min(tip - s * 6.55, tip - s * 5.35), max(tip - s * 6.55, tip - s * 5.35), 6.06, 6.79, "FN-366", "O-ring 12 x 1, socket chamber");
}

// the finished housing with all that is in it to its place, and the brackets to it
function intoPlace(context is Context, id is Id)
{
    opTransform(context, id + "place", { "bodies" : B(id), "transform" : transform(P(0, V(context, "rear") - HOME, V(context, "cam_z") - HOMEZ)) });
    podCarrier(context, id + "carrier");
    mountBridge(context, id + "bridge");
    socketCap(context, id + "socketcap", "f", [0, SOCKET[0]], SOCKET[2], 1);
}

// ================================================================ the battery cable's connector, the same at the goggle and at the pack
// Fischer UltiMate size 07, 4 contacts, along an axis as for onAxis: at = its place, seat = the panel's inner face, s = the way out of the case, turn =
// the way the cable leaves the plug's elbow, degrees from the first of the two directions in at to the second

// what the socket's flat takes away: it turns the plug the way the cable leaves
function socketFlat(at is array, turn, d) returns array
{
    const c = cos(turn * degree);
    const s = sin(turn * degree);
    return mapArray([[-d, -8], [-d, 8], [-d - 8, 8], [-d - 8, -8]], function(q) { return [at[0] + q[0] * c - q[1] * s, at[1] + q[0] * s + q[1] * c]; });
}

// ---- sockets, UR02: from behind through the panel, the ring nut outside. FN-343 in the goggle has pins; FN-367 in the pack, which carries the
// voltage with nothing plugged in, has hidden, female contacts. The lengths before and behind the panel are read from the maker's table, which names
// them without a figure (Q-72); the mass is that of the brass shell, worked out from them
function socketParts(context is Context, id is Id, axis is string, at is array, seat, s, panel, turn, partNo is string, name is string)
{
    var p = id + "socket";
    const rod = function(q, u, v, d0, d1, r)        // d = outwards from the panel's inner face
        {
            fCylinder(context, q, { "bottomCenter" : onAxis(axis, at[0] + u, at[1] + v, seat + s * d0), "topCenter" : onAxis(axis, at[0] + u, at[1] + v, seat + s * d1), "radius" : r * mm });
        };
    rod(p + "a" + "front", 0, 0, 6.5, -0.1, 4.45);
    rod(p + "a" + "flange", 0, 0, 0, -1.5, 6.5);
    rod(p + "a" + "rear", 0, 0, -1.4, -7.4, 4.75);
    for (var i = 0; i < 4; i += 1)
        rod(p + "a" + ("cup" ~ i), 1.2 * CORNERS[i][0], 1.2 * CORNERS[i][1], -7.3, -10.7, 0.6);
    rod(p + "c" + "mouth", 0, 0, 7.5, 1.5, 3.0);
    prism(context, p + "c" + "flat", axis, socketFlat(at, turn, 3.4), min(seat, seat + s * 7.5), max(seat, seat + s * 7.5));
    finish(context, p);
    shop(context, B(p), partNo, name, C_DARK, 6.0);
    p = id + "nut";
    rod(p + "a" + "n", 0, 0, panel, panel + 3.5, 7.0);
    rod(p + "c" + "h", 0, 0, panel - 1, panel + 4, 4.55);
    fCuboid(context, p + "c" + "slot", { "corner1" : onAxis(axis, at[0] - 8, at[1] - 1, seat + s * (panel + 2.3)), "corner2" : onAxis(axis, at[0] + 8, at[1] + 1, seat + s * (panel + 4)) });
    finish(context, p);
    shop(context, B(p), partNo, "Ring nut of the battery socket", C_DARK, 2.8);
}

// ---- FN-314 the plug on the cable, UP01 in the maker's sizes, and the first of the cable: with a moulded elbow [V: drawing 600545], or straight
// with a sleeve that keeps the cable from kinking [E]
function plugParts(context is Context, id is Id, axis is string, at is array, seat, s, turn, straight is boolean, name is string)
{
    const X = function(d) { return seat + s * (6.5 + d); };                    // d = outwards from the socket's front end, where the plug's shell stops
    const rod = function(q, d0, d1, r) { fCylinder(context, q, { "bottomCenter" : onAxis(axis, at[0], at[1], X(d0)), "topCenter" : onAxis(axis, at[0], at[1], X(d1)), "radius" : r * mm }); };
    const along = function(d) { return straight ? onAxis(axis, at[0], at[1], X(21 + d)) : onAxis(axis, at[0] + d * cos(turn * degree), at[1] + d * sin(turn * degree), X(21)); };
    var p = id + "bplug";
    rod(p + "a" + "shell", -5, 1, 2.95);
    rod(p + "a" + "sleeve", 0.1, 12.25, 5.6);
    for (var i = 0; i < 6; i += 1)                  // its grip
        rod(p + "a" + ("g" ~ i), [0.1, 4.4, 6.0, 7.6, 9.2, 10.8][i], [3.6, 5.2, 6.8, 8.4, 10.0, 12.25][i], 6.0);
    finish(context, p);
    shop(context, B(p), "FN-314", "Battery plug", C_DARK, 8.5);
    p = id + "bmould";
    const end = straight ? 23 : 26.2;
    const tip = straight ? 15 : 20;                 // the cable comes out here, from the elbow's middle or from 21 mm
    rod(p + "a" + "body", 12.3, end, 6.0);
    fCone(context, p + "a" + "leg", { "bottomCenter" : along(straight ? 1.9 : 0), "topCenter" : along(tip), "bottomRadius" : (straight ? 4.6 : 5.2) * mm, "topRadius" : (straight ? 3.4 : 3.8) * mm });
    opFillet(context, p + "r", { "entities" : qClosestTo(qCreatedBy(p + "a" + "body", EntityType.EDGE), onAxis(axis, at[0], at[1], X(end))), "radius" : 1.2 * mm });
    fCylinder(context, p + "c" + "core", { "bottomCenter" : along(4), "topCenter" : along(tip + 1), "radius" : 2.41 * mm });
    finish(context, p);
    label(context, B(p), "FN-314", straight ? "Battery plug, moulded sleeve" : "Battery plug, moulded elbow", C_SIL, "TPU", 1.2);
    p = id + "batt";
    fCylinder(context, p + "a" + "c", { "bottomCenter" : along(4), "topCenter" : along(tip + 2), "radius" : 2.4 * mm });       // the rest: ../helmet
    label(context, B(p), "FN-314", name, C_SIL, "Cable", 1.8);
    for (var q in ["bplug", "bmould"])              // they come on the cable
        setProperty(context, { "entities" : B(id + q), "propertyType" : PropertyType.EXCLUDE_FROM_BOM, "value" : true });
}

// ================================================================ sensor head
annotation { "Feature Type Name" : "Sensor head" }
export const sensorHead = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show" }
        definition.draw is PodDraw;
    }
    {
        const cx = V(context, "cam_x");
        const o = V(context, "rear") - HOME;        // how far it is moved at the end, ahead and up: until then every f and z here is as it is drawn
        const up = V(context, "cam_z") - HOMEZ;
        const cz = HOMEZ;
        const tz = V(context, "th_z") - up;
        const f0 = HOME;                            // outer face of the rear cover
        const fb = f0 + 1.2;                        // rear face of the housing
        const fw = V(context, "front") - o;         // outer face of the front wall
        const fc = V(context, "chin_front") - o;
        const zb = V(context, "base_z") - up;            // underside of the housing above the pods = ceiling over board A
        const zt = V(context, "top_z") - up;
        const zc = V(context, "chin_z") - up;            // outer face of the bottom cover
        const zg = zc + 1.2;                        // its inner face
        const mz = V(context, "main_z") - up;            // underside of board A
        const nk = V(context, "boson_rear") - o;
        const p1 = [V(context, "pin1_f"), V(context, "pin1_z")];
        const p2 = [V(context, "pin2_f"), V(context, "pin2_z")];
        const X = 44.5;                             // half width of the upper housing
        const XE = 47;                              // and of the ears for the rear cover's corner screws
        const XC = 48;                              // half width of the chin
        const fr = 50.6;                            // rear face of the chin
        const bay = 11.9;                           // half size of a camera bay
        // The housing's four kinds of opening. Each is closed by a cover whose rim plugs in with an O-ring round it, and every screw of a cover
        // stands outside that ring, or has an O-ring of its own
        const backMouth = [-43.3, 43.3, zb + 1.1, cz + 12.3, 3.5];                  // one for both cameras and the core: the webs between them end at the cover
        const chinMouth = [1.5 - XC, XC - 1.5, fr + 1.5, fc - 1.5, 4.6];
        const keyMouth = [44.0, 71.2, zb + 1.2, 46.7, 3.6];
        const covScr = [[44.9, 45.0], [-44.9, 45.0], [44.9, 22.4], [-44.9, 22.4]];                      // rear cover to housing
        const webScr = [[13.4, 26.9], [-13.4, 26.9]];                   // and in the webs, inside the ring: these have O-rings under their heads
        const midScr = [[19.4, 57.0], [-19.4, 57.0], [19.4, 76.2], [-19.4, 76.2]];                      // bottom cover and board A to housing: these have O-rings under their heads
        const purge = [0, 72.0];                    // one more of them, to fill the housing with dry nitrogen and to test it for leaks
        const podA = [[29.0, 67.8], [-18.6, 67.4]]; // the pod cables' connectors on board A, left and right
        const mainScr = [[27.0, 74.4], [-42.8, 68]];                                                        // hold board A on their own
        const fpga = [-0.4, 68.8, 1.4, 1.0];        // centre on board A, height at most (Efinix packaging guide 5.2, figure 35), boss over it
        const conv = [-22.6, 65.8, 69.8, 0.75];     // an arm of that boss over the converters U7 and U9, 1.6 mm high at most
        const mem = [19.6, 63.4, 74.5, 1.3];        // another over the memory U2, 1.1 mm high at most; behind it the spot light's wires come down
        const lone = [-35.4, 71.5];                 // and a small boss of its own over the converter U11
        const y0 = X + 2.4;                         // board F, inner face
        const y1 = X + 8.9;                         // outer face of the button lid
        const lidIn = y1 - 1.8;                     // its inner face, on the frame round board F
        const pad = 1.3;                            // its middle stands out this far: the keys lie in it, safe from a fall
        const keys = [[50.7, zt - 9.9], [62.7, zt - 9.9], [56.7, zb + 8.4]];
        const lugs = [[41.9, 25.0], [41.9, 43.5], [73.3, 25.0], [73.3, 43.5]];        // the lid's screws, outside its O-ring
        const backScr = [[56.7, 42.8], [49.0, 28.0], [64.4, 28.0]];                   // the plate behind the keys
        const sideScr = [[46.4, zb + 5.2], [46.4, zt - 4.0], [68.8, zt - 4.0], [68.8, zb + 13.0]];
        const flood = [37, 17.4];                  // on the chin's front face, so nothing shades the beam
        const usb = [-27.4, mz - 1.65];             // USB-C socket under board A, for the bench: the housing has no opening for it
        const ab = 78.6;                            // front edge of board A
        const spot = SPOT;

        const ears = function(q, from, to)          // for the rear cover's corner screws, on housing and cover
            {
                for (var s in [1, -1])
                    for (var k in [0, 1])
                        rbox(context, q + ("ear" ~ k ~ s), s > 0 ? 40 : -XE, s > 0 ? XE : -40, from, to, [zb, zt - 4.8][k], [zb + 4.8, zt][k], 1.2, "f");
            };
        const lidLugs = function(q, from, to)       // and round the button frame's screws, on housing and lid
            {
                for (var i = 0; i < 4; i += 1)
                {
                    const c = lugs[i];
                    const wall = i < 2 ? 44.6 : 70.6;
                    cylX(context, q + ("lug" ~ i), c[0], c[1], from, to, 2.1);
                    block(context, q + ("lb" ~ i), from, to, min(c[0], wall), max(c[0], wall), c[1] - 2.1, c[1] + 2.1);
                }
            };

        // ---- FN-111 sensor housing: one piece holds both cameras, the thermal core and board A
        var p = id + "body";
        // behind, a square camera board has to pass; ahead of that the housing is round about the camera on the wearer's right. On the left are the buttons
        fbox(context, p + "a" + "up", -X, X, fb, 53.5, zb, zt, [1.2, 3.7, 1.2, 1.2]);
        fbox(context, p + "a" + "upf", -X, X, 53.5, fw, zb, zt, [1.2, 13.3, 1.2, 1.2]);
        breakEdges(context, p + "a" + "upb", B(p + "a" + "upf"), "f", fw, 0.8);
        rbox(context, p + "a" + "chin", -XC, XC, fr, fc, zg, zb + 1.4, 6.1, "z");
        breakEdges(context, p + "a" + "chinb", B(p + "a" + "chin"), "z", zb + 1.4, 1.1);      // 1.2 would meet the nose just where its flare begins
        ebox(context, p + "a" + "keys", "x", keyMouth, 1.2, X - 1.3, lidIn);                                   // the frame round board F
        lidLugs(p + "a", lidIn - 3.8, lidIn);
        cylF(context, p + "a" + "nose", 0, tz, fw - 0.1, fw + 9.5, 11.8);                         // slim beside the spot light, then as wide as the cameras' picture allows
        fCone(context, p + "a" + "nose0", { "bottomCenter" : P(0, fw - 0.1, tz), "topCenter" : P(0, fw + 1.9, tz), "bottomRadius" : 13.8 * mm, "topRadius" : 11.8 * mm });
        fCone(context, p + "a" + "nose1", { "bottomCenter" : P(0, fw + 9.4, tz), "topCenter" : P(0, fw + 11.4, tz), "bottomRadius" : 11.8 * mm, "topRadius" : 14.3 * mm });
        cylF(context, p + "a" + "nose2", 0, tz, fw + 11.3, fw + 16.4, 14.3);
        fCone(context, p + "a" + "nose3", { "bottomCenter" : P(0, fw + 16.39, tz), "topCenter" : P(0, fw + 17.3, tz), "bottomRadius" : 14.3 * mm, "topRadius" : 13.75 * mm });
        ears(p + "a", fb, fb + 4.4);
        // from the square corner to the round one, at 45 degrees
        block(context, p + "n" + "a" + "b", -X - 1, 13.3 - X, 49.4, 53.5, zt - 13.3, zt + 1);
        fCone(context, p + "n" + "c" + "c", { "bottomCenter" : P(13.3 - X, 53.5, zt - 13.3), "topCenter" : P(13.3 - X, 49.4, zt - 13.3), "bottomRadius" : 13.3 * mm, "topRadius" : 17.4 * mm });
        finish(context, p + "n");
        cut(context, p + "nk", B(p + "a" + "up"), B(p + "n" + "a"));
        join(context, p + "j0", B(p + "a"));
        pocketCorners(context, p + "eb", B(p + "a"), "f", fb, fb + 4.4, 1.5);
        pocketCorners(context, p + "lb", B(p + "a"), "x", lidIn - 3.8, lidIn, 1.5);
        for (var s in [1, -1])
        {
            const n = s > 0 ? "L" : "R";
            // camera bay from the rear, with a window down to board A and a bore for the cell
            const side = [s * (cx - bay), s * backMouth[1]];
            rbox(context, p + "c" + ("bay" ~ n), min(side[0], side[1]), max(side[0], side[1]), fb - 1, s > 0 ? fw - 2 : 49.1, backMouth[2], backMouth[3], 2.5, "f");
            if (s < 0)                              // round ahead of the camera's board
                fbox(context, p + "c" + "bayf", side[1], side[0], 49.0, fw - 2, backMouth[2], backMouth[3], [2.5, 12.3, 2.5, 2.5]);
            rbox(context, p + "c" + ("win" ~ n), s * cx - 7.2, s * cx + 7.2, fr + 1.5, 56, zb - 1, cz - bay + 0.5, 1.5, "z");
            cylF(context, p + "c" + ("bore" ~ n), s * cx, cz, fw - 3, fw + 1, 10.72);
            cylF(context, p + "c" + ("pin" ~ n), s * cx + 9.9, cz - 9.9, fw - 3, fw - 0.6, 0.76);     // the camera cell's pin, which keeps it from turning
            // the web between camera and thermal core is hollow, from the rear; it opens to board A's bay, and the spot light's wires come down the left one
            rbox(context, p + "c" + ("web" ~ n), s > 0 ? 12.1 : -17.8, s > 0 ? 17.8 : -12.1, fb - 1, fw - 2, 28.6, 41.2, 2.5, "f");
            cylF(context, p + "c" + ("wsink" ~ n), webScr[0][0] * s, webScr[0][1], fb - 1, fb + 1.8, 3.4);     // for the cover's boss
            cylF(context, p + "c" + ("wscr" ~ n), webScr[0][0] * s, webScr[0][1], fb, fb + 5.2, 0.8);          // M2
            rbox(context, p + "c" + ("lite" ~ n), s > 0 ? 12.4 : -17.2, s > 0 ? 17.2 : -12.4, 52.6, 62.8, zb - 1, zb + 8.8, 2.2, "z");
            rbox(context, p + "c" + ("way" ~ n), s * BOOT[0] - WAY[0] / 2, s * BOOT[0] + WAY[0] / 2, fr - 1, fr + 3, BOOT[1] - WAY[1] / 2, BOOT[1] + WAY[1] / 2, WAY[1] / 2 - 0.01, "f");
        }
        ebox(context, p + "c" + "mouth" + "a" + "o", "f", backMouth, 0, fb - 1, fb + 2.6);        // a channel for the cover's rim, round the ends of the webs
        ebox(context, p + "c" + "mouth" + "c" + "i", "f", backMouth, -1.75, fb - 2, fb + 3);
        finish(context, p + "c" + "mouth");
        rbox(context, p + "c" + "roof", -6.8, 6.8, fb - 1, nk + 11, 42, 45.9, 1.5, "f");          // over the core: it is guided beside this
        rbox(context, p + "c" + "top", -8.6, 8.6, FOOTRING[1] + 1.4, FOOTRING[2] - 0.8, 45.2, zt + 1, 2.0, "z");      // weight taken out from above, inside the O-ring of the mount bridge
        fCylinder(context, p + "c" + "wires", { "bottomCenter" : P(-15.1, 61.15, 37.0), "topCenter" : P(-5.3, 61.15, 46.8), "radius" : 1.9 * mm });       // the battery's wires go from there down into the right web
        rbox(context, p + "c" + "core", -10.6, 10.6, fb - 1, nk + 11, tz - 10.6, tz + 10.6, 1.25, "f");
        for (var i = 0; i < 4; i += 1)                                                            // corner relief for the square core
            cylF(context, p + "c" + ("rel" ~ i), 9.35 * CORNERS[i][0], tz + 10.35 * CORNERS[i][1], fb - 1, nk + 11, 1.25);
        for (var s in [1, -1])                                                                    // which runs into the channel at the upper corners
            block(context, p + "c" + ("relb" ~ s), s > 0 ? 8.1 : -10.6, s > 0 ? 10.6 : -8.1, fb - 1, fb + 2.6, tz + 9, backMouth[3] - 1.7);
        rbox(context, p + "c" + "chan", -7.2, 7.2, fb - 1, 55.5, tz - 11.5, tz - 8, 1.5, "f");
        rbox(context, p + "c" + "win", -7.2, 7.2, fr + 1.5, 55.5, zb - 1, tz - 10, 1.5, "z");
        cylF(context, p + "c" + "barrel", 0, tz, nk + 10, fw - 2, 10.55);
        cylF(context, p + "c" + "tbore", 0, tz, fw - 3, fw + 12.6, 10.2);
        cylF(context, p + "c" + "oring", 0, tz, nk + 12.9, nk + 14.9, 11.3);                      // round the lens's flange, next to the core, as FLIR asks
        // the thermal window's seat, its O-ring's groove and the thread of its ring, M26 x 0.5
        cylF(context, p + "c" + "seat", 0, tz, fw + 12.5, fw + 18, 12.55);
        cylF(context, p + "c" + "tthread", 0, tz, fw + 15.3, fw + 18, 12.73);
        cylF(context, p + "c" + "groove" + "a" + "o", 0, tz, fw + 11.75, fw + 12.51, 12.1);
        cylF(context, p + "c" + "groove" + "c" + "i", 0, tz, fw + 11, fw + 13, 10.75);
        finish(context, p + "c" + "groove");
        ebox(context, p + "c" + "main", "z", chinMouth, 0, zg - 1, zb);
        cylF(context, p + "c" + "spot", spot[0], spot[1], fw - 1.2, fw + 1, 3.25);
        cylF(context, p + "c" + "spotface", spot[0], spot[1], fw, fw + 3, 5.95);
        cylF(context, p + "c" + "spotw", spot[0], spot[1] - 1.6, 62, fw - 1, 1.0);                // spot light's wires, by way of the relief pocket
        ebox(context, p + "c" + "keybay", "x", keyMouth, 0, X, lidIn + 1);
        rbox(context, p + "c" + "side", X + 0.4, X + 1.9, 55.1, 70.4, zb - 1, zb + 3, 0.74, "z");  // light wires and flat cable of board F
        for (var i = 0; i < 4; i += 1)
        {
            cylZ(context, p + "c" + ("sh" ~ i), FOOT[i][0], FOOT[i][1], zt - 5, zt + 1, 1.025);       // mount bridge, M2.5
            cylZ(context, p + "c" + ("ca" ~ i), ARM[i][0], ARM[i][1], zt - 5, zt + 1, 1.025);         // pod carrier, M2.5
            cylX(context, p + "c" + ("lt" ~ i), lugs[i][0], lugs[i][1], lidIn - 2.8, lidIn + 1, 0.625);     // button lid, M1.6
        }
        for (var i = 0; i < 2; i += 1)
            cylZ(context, p + "c" + ("dw" ~ i), DOWEL[i][0], DOWEL[i][1], zt - 3.3, zt + 1, 1.0);
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("cv" ~ i), covScr[i][0], covScr[i][1], fb - 1, fb + 3.4, 0.625);
        finish(context, p);
        // screw posts, left standing in the main board's bay and tied to the nearest wall. All of it stops above the bottom cover's rim
        const wf = [fr + 1, fc - 1];
        for (var i = 0; i < 4; i += 1)
        {
            const m = midScr[i];
            cylZ(context, p + "p" + ("mb" ~ i), m[0], m[1], mz + 1.6, zb + 0.3, 2.2);
            block(context, p + "p" + ("mf" ~ i), m[0] - 2.2, m[0] + 2.2, i > 1 ? m[1] : wf[0], i > 1 ? wf[1] : m[1], mz + 1.6, zb + 0.3);
        }
        for (var i = 0; i < 2; i += 1)
            cylZ(context, p + "p" + ("bb" ~ i), mainScr[i][0], mainScr[i][1], mz + 1.6, zb + 0.3, 2.2);
        block(context, p + "p" + "bx", -XC + 1, mainScr[1][0], mainScr[1][1] - 2.2, mainScr[1][1] + 2.2, mz + 1.6, zb + 0.3);
        block(context, p + "p" + "fpga", fpga[0] - 9, fpga[0] + 9.4, fpga[1] - 9, fpga[1] + 9, zb - fpga[3], zb + 0.3);      // the FPGA's thermal pad sits on this
        block(context, p + "p" + "conv", conv[0], fpga[0] - 8.9, conv[1], conv[2], zb - conv[3], zb + 0.3);                      // and those of two converters on this
        block(context, p + "p" + "mem", fpga[0] + 9.3, mem[0], mem[1], mem[2], zb - mem[3], zb + 0.3);
        block(context, p + "p" + "lone", lone[0] - 2.1, lone[0] + 2.1, lone[1] - 2.1, lone[1] + 1.0, zb - conv[3], zb + 0.3);          // ends where the flood light's board passes it on its way in
        for (var i = 0; i < 4; i += 1)
            cylX(context, p + "p" + ("sb" ~ i), sideScr[i][0], sideScr[i][1], X - 0.3, y0, i == 0 ? 1.45 : 1.75);      // the first one is beside the light connector
        for (var s in [1, -1])
        {
            block(context, p + "p" + ("fl" ~ s), s * (flood[0] - 3.8), s * (flood[0] + 5.3), fc - 3.85, fc - 1.4, zg + 2.3, zb + 0.3);      // the flood light boards are bonded to these
            for (var k in [1, -1])                  // blind threads for the frame of the pod cable's boot
                cylF(context, p + "p" + ("bt" ~ s ~ k), s * BOOT[0] + k * WAY[2], BOOT[1], fr + 1, fr + 2.6, 1.8);
        }
        join(context, p + "pj", qUnion([B(p + "a"), B(p + "p")]));
        pocketCorners(context, p + "pc", B(p + "a"), "z", zg + 2.3, zb, 1.5);
        for (var i = 0; i < 4; i += 1)
        {
            cylZ(context, p + "d" + ("mb" ~ i), midScr[i][0], midScr[i][1], mz + 1, zb + 0.5, 0.8);              // M2
            cylX(context, p + "d" + ("sb" ~ i), sideScr[i][0], sideScr[i][1], X - 0.6, X + 3, 0.625);            // M1.6
        }
        for (var i = 0; i < 2; i += 1)
            cylZ(context, p + "d" + ("bb" ~ i), mainScr[i][0], mainScr[i][1], mz + 1, mz + 5.5, 0.8);
        for (var i = 0; i < 2; i += 1)              // flats on two posts, 0.6 mm clear of board A's memory
            block(context, p + "d" + ("me" ~ i), midScr[0][0] - 2.5, midScr[0][0] + 2.5, [58.7, 73.5][i], [59.7, 74.5][i], mz + 1, i == 0 ? zb : zb - mem[3]);
        for (var s in [1, -1])
        {
            cylF(context, p + "d" + ("fa" ~ s), s * flood[0], flood[1], fc - 4, fc + 1, 2.8);
            cylF(context, p + "d" + ("fw" ~ s), s * flood[0], flood[1], fc - 1.0, fc + 1, 3.225);      // for a stock 6.35 x 1 mm window
            for (var k in [1, -1])
                cylF(context, p + "d" + ("bt" ~ s ~ k), s * BOOT[0] + k * WAY[2], BOOT[1], fr - 1, fr + 1.95, 0.625);      // M1.6
        }
        cut(context, p + "dk", B(p + "a"), B(p + "d"));
        label(context, B(p), "FN-111", "Sensor housing", C_AL, "Aluminium 6061-T6", AL);

        // ---- FN-112 rear cover: one rim with an O-ring round both camera bays and the core's, two pillars that press on the lower half of the
        // core's rear face and take its heat out, and two bosses for the screws in the webs. Thinner over the camera bays
        p = id + "rear";
        rbox(context, p + "a" + "p", -X, X, f0, fb, zb, zt, 1.2, "f");
        for (var s in [1, -1])
            rbox(context, p + "c" + ("thin" ~ s), s > 0 ? 20.4 : -41.6, s > 0 ? 41.6 : -20.4, fb - 0.3, fb + 1, backMouth[2] + 1.75, backMouth[3] - 1.75, 2.0, "f");
        finish(context, p);
        rim(context, p + "r" + "rim", "f", backMouth, fb, 1);
        ears(p + "r", f0, fb);
        for (var s in [1, -1])
        {
            const n = s > 0 ? "L" : "R";
            block(context, p + "r" + ("pil" ~ n), s > 0 ? 6.8 : -10.2, s > 0 ? 10.2 : -6.8, fb - 0.1, nk - 0.5, tz - 8.2, tz - 0.4);
            cylF(context, p + "r" + ("boss" ~ n), s * webScr[0][0], webScr[0][1], f0 + 0.5, fb + 1.7, 3.3);
        }
        join(context, p + "rj", qUnion([B(p + "a"), B(p + "r")]));
        pocketCorners(context, p + "eb", B(p + "a"), "f", f0, fb, 1.5);
        breakEdges(context, p + "br", B(p + "a"), "f", f0, 0.5);
        for (var i = 0; i < 4; i += 1)
            sink(context, p + "d" + ("h" ~ i), "f", covScr[i][0], covScr[i][1], f0, 1, fb + 1, M16);
        for (var i = 0; i < 2; i += 1)
        {
            cylF(context, p + "d" + ("wh" ~ i), webScr[i][0], webScr[i][1], f0 - 1, fb + 3, 1.18);
            cylF(context, p + "d" + ("wk" ~ i), webScr[i][0], webScr[i][1], f0 - 1, f0 + 1.7, 2.6);
        }
        cut(context, p + "dk", B(p + "a"), B(p + "d"));
        label(context, B(p), "FN-112", "Rear cover", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-113 bottom cover, with a rim, four bosses that clamp board A against the housing, and the purge port
        p = id + "bottom";
        rbox(context, p + "a" + "p", -XC, XC, fr, fc, zc, zg, 6.1, "z");
        rim(context, p + "a" + "rim", "z", chinMouth, zg, 1);
        for (var i = 0; i < 4; i += 1)
        {
            cylZ(context, p + "a" + ("b" ~ i), midScr[i][0], midScr[i][1], zg - 0.1, mz, 2.2);
            cylZ(context, p + "a" + ("w" ~ i), midScr[i][0], midScr[i][1], zg - 0.1, zc + 2.9, 3.3);
        }
        cylZ(context, p + "a" + "pw", purge[0], purge[1], zg - 0.1, zc + 5.2, 3.3);
        join(context, p + "j0", B(p + "a"));
        breakEdges(context, p + "br", B(p + "a"), "z", zc, 0.9);
        ebox(context, p + "c" + "thin" + "a" + "o", "z", chinMouth, -1.75, zg - 0.3, zg + 0.5);           // thinner between the screws' bosses
        for (var i = 0; i < 5; i += 1)
        {
            const c = i < 4 ? midScr[i] : purge;
            cylZ(context, p + "c" + "thin" + "c" + ("b" ~ i), c[0], c[1], zg - 1, zg + 1, 3.9);
        }
        finish(context, p + "c" + "thin");
        for (var i = 0; i < 4; i += 1)
        {
            cylZ(context, p + "c" + ("h" ~ i), midScr[i][0], midScr[i][1], zc - 1, mz + 1, 1.18);
            cylZ(context, p + "c" + ("k" ~ i), midScr[i][0], midScr[i][1], zc - 1, zc + 1.7, 2.6);
        }
        cylZ(context, p + "c" + "ph", purge[0], purge[1], zc - 1, zc + 6, 0.8);                      // M2
        cylZ(context, p + "c" + "pk", purge[0], purge[1], zc - 1, zc + 1.7, 2.6);
        finish(context, p);
        label(context, B(p), "FN-113", "Bottom cover", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-130 ring that holds the thermal window on its O-ring
        p = id + "tring";
        cylF(context, p + "a" + "r", 0, tz, fw + 15.52, fw + 17.3, 12.69);
        cylF(context, p + "c" + "b", 0, tz, fw + 15, fw + 18, 10.0);
        for (var s in [1, -1])                      // for a spanner
            block(context, p + "c" + ("s" ~ s), s > 0 ? 9 : -14, s > 0 ? 14 : -9, fw + 16.5, fw + 18, tz - 0.8, tz + 0.8);
        finish(context, p);
        label(context, B(p), "FN-130", "Thermal window ring", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-118 button lid, on the wearer's left: closes the frame round board F with a rim and an O-ring
        p = id + "side";
        ebox(context, p + "a" + "p", "x", keyMouth, 1.2, lidIn, y1);
        rbox(context, p + "a" + "pad", y1 - 0.1, y1 + pad, 45.6, 67.8, 22.8, 44.8, 4, "x");
        rim(context, p + "a" + "rim", "x", keyMouth, lidIn, -1);
        lidLugs(p + "a", lidIn, y1);
        join(context, p + "j0", B(p + "a"));
        pocketCorners(context, p + "lb", B(p + "a"), "x", lidIn, y1, 1.5);
        breakEdges(context, p + "br", B(p + "a"), "x", y1, 0.5);
        breakEdges(context, p + "bp", B(p + "a"), "x", y1 + pad, 0.8);
        for (var i = 0; i < 4; i += 1)
            sink(context, p + "c" + ("h" ~ i), "x", lugs[i][0], lugs[i][1], y1, -1, lidIn - 1, M16);
        for (var i = 0; i < 3; i += 1)
        {
            cylX(context, p + "c" + ("k" ~ i), keys[i][0], keys[i][1], lidIn - 1, y1 + 3, 4.2);
            cylX(context, p + "c" + ("s" ~ i), keys[i][0], keys[i][1], lidIn - 1, lidIn + 0.6, 5.15);         // the key's flange, squeezed by the plate behind it
            fCone(context, p + "c" + ("f" ~ i), { "bottomCenter" : P(y1 + pad - 0.9, keys[i][0], keys[i][1]), "topCenter" : P(y1 + pad + 0.01, keys[i][0], keys[i][1]), "bottomRadius" : 4.2 * mm, "topRadius" : 5.1 * mm });
            cylX(context, p + "c" + ("t" ~ i), backScr[i][0], backScr[i][1], lidIn - 1, lidIn + 2.3, 0.625);  // M1.6
        }
        finish(context, p);
        label(context, B(p), "FN-118", "Button lid", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-137 plate behind the keys. Under water they come in until they sit on it, 0.4 mm on, so nothing presses the switches harder than a thumb
        p = id + "keyplate";
        ebox(context, p + "a" + "p", "x", keyMouth, -1.7, lidIn - 1.0, lidIn - 0.01);
        for (var i = 0; i < 3; i += 1)
        {
            cylX(context, p + "c" + ("k" ~ i), keys[i][0], keys[i][1], lidIn - 2, lidIn + 1, 2.6);
            cylX(context, p + "c" + ("s" ~ i), keys[i][0], keys[i][1], lidIn - 0.41, lidIn + 1, 4.3);
            sink(context, p + "c" + ("h" ~ i), "x", backScr[i][0], backScr[i][1], lidIn - 1.0, 1, lidIn + 1, M16);
        }
        finish(context, p);
        label(context, B(p), "FN-137", "Key plate", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-116 spot barrel
        p = id + "spotb";
        cylF(context, p + "a" + "shank", spot[0], spot[1], fw - 1.15, fw + 0.1, 3.2);
        cylF(context, p + "a" + "b", spot[0], spot[1], fw, fw + 8.4, 5.7);
        cylF(context, p + "c" + "l", spot[0], spot[1], fw + 1.2, fw + 9, 5.02);
        cylF(context, p + "c" + "w", spot[0], spot[1] - 1.6, fw - 6, fw + 2, 1.0);
        cylF(context, p + "c" + "w2", spot[0], spot[1] - 3.4, fw + 0.4, fw + 2, 1.0);              // the two wires go under the board to its notch
        block(context, p + "c" + "w3", spot[0] - 1, spot[0] + 1, fw + 0.4, fw + 2, spot[1] - 3.4, spot[1] - 1.6);
        finish(context, p);
        label(context, B(p), "FN-116", "Spot light barrel", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
        {
            intoPlace(context, id);
            return;
        }

        // ---- FN-319 LEDs, their boards, windows and the spot lens
        const leds = [[flood[0], flood[1], fc - 4.85, 0, "Flood light", "L"], [-flood[0], flood[1], fc - 4.85, 0, "Flood light", "R"], [spot[0], spot[1], fw + 1.25, 4.5, "Spot light", "S"]];
        for (var i = 0; i < 3; i += 1)
        {
            const c = leds[i];
            p = id + ("led" ~ c[5]);
            if (c[3] > 0)
                cylF(context, p + "a" + "pcb", c[0], c[1], c[2], c[2] + 1.0, c[3]);
            else
                rbox(context, p + "a" + "pcb", c[0] - 3.7, c[0] + 3.7, c[2], c[2] + 1.0, c[1] - 5.55, c[1] + 2.35, 0.5, "f");
            if (c[3] > 0)                           // a notch for the wires
            {
                cylF(context, p + "n" + "r", c[0], c[1] - 3.4, c[2] - 1, c[2] + 2, 1.0);
                block(context, p + "n" + "b", c[0] - 1, c[0] + 1, c[2] - 1, c[2] + 2, c[1] - 6, c[1] - 3.4);
                cut(context, p + "nk", B(p + "a"), B(p + "n"));
            }
            label(context, B(p + "a" + "pcb"), "FN-209", c[4] ~ " board, metal core", C_PCB, "Aluminium-core board", 2.7);
            opSphere(context, p + "b" + "dome", { "center" : P(c[0], c[2] + 1.94, c[1]), "radius" : 1.35 * mm });
            block(context, p + "c" + "half", c[0] - 3, c[0] + 3, c[2] - 2, c[2] + 1.9, c[1] - 3, c[1] + 3);
            cut(context, p + "k", B(p + "b"), B(p + "c"));
            block(context, p + "d" + "pkg", c[0] - 1.875, c[0] + 1.875, c[2] + 1.0, c[2] + 1.94, c[1] - 1.875, c[1] + 1.875);
            join(context, p + "bj", qUnion([B(p + "b"), B(p + "d")]));
            shop(context, B(p + "b"), "FN-319", "Infrared LED, 858 nm", C_CHIP, 0.032);
        }
        for (var s in [1, -1])
        {
            p = id + ("win" ~ (s > 0 ? "L" : "R"));
            cylF(context, p + "a" + "w", s * flood[0], flood[1], fc - 1.0, fc, 3.175);
            shop(context, B(p), "FN-119", "Flood light window, sapphire 6.35 x 1", C_GLASS, 0.126);
        }
        p = id + "tir";
        fCone(context, p + "a" + "c", { "bottomCenter" : P(spot[0], fw + 4.6, spot[1]), "topCenter" : P(spot[0], fw + 7.5, spot[1]), "bottomRadius" : 3.0 * mm, "topRadius" : 4.95 * mm });
        cylF(context, p + "a" + "f", spot[0], spot[1], fw + 7.4, fw + 8.3, 4.95);
        finish(context, p);
        shop(context, B(p), "FN-311", "Spot lens, 10 mm", C_GLASS, 0.3);

        // ---- FN-304 thermal core
        p = id + "boson";
        const face = nk + 11;
        rbox(context, p + "a" + "b", -10.5, 10.5, nk, face - 0.02, tz - 10.5, tz + 10.5, 1, "f");
        cylF(context, p + "a" + "l", 0, tz, face - 0.1, nk + 40, 10.0);                           // the datasheet gives the largest diameter only
        cylF(context, p + "c" + "f", 0, tz, nk + 38.6, nk + 41, 8.0);
        finish(context, p);
        shop(context, B(p), "FN-304", "Thermal core Boson+ 640, 9.2 mm", C_THERMAL, 35);
        p = id + "ge";
        cylF(context, p + "a" + "g", 0, tz, nk + 38.61, nk + 39.2, 7.95);
        label(context, B(p), "FN-304", "Thermal lens front element", [0.30, 0.27, 0.33, 1], "Germanium", 5.3);
        p = id + "plug";
        block(context, p + "a" + "p", -9.2, 9.2, nk - 0.8, nk, tz + 3, tz + 6.4);
        label(context, B(p), "FN-304", "Core connector DF40C-80DP", C_CONN, "LCP", 1.8);
        p = id + "corepad";
        for (var s in [1, -1])
            block(context, p + "a" + (s > 0 ? "L" : "R"), s > 0 ? 6.8 : -10.2, s > 0 ? 10.2 : -6.8, nk - 0.5, nk, tz - 8.2, tz - 0.4);
        label(context, B(p), "FN-115", "Thermal pad, 0.5 mm", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);
        p = id + "toring";
        cylF(context, p + "a" + "o", 0, tz, nk + 13.0, nk + 14.8, 11.28);
        cylF(context, p + "c" + "i", 0, tz, nk + 12, nk + 16, 10.02);
        finish(context, p);
        shop(context, B(p), "FN-315", "O-ring 20 x 1.5", C_SIL, 0.15);

        // ---- FN-205 board C in the goggle: a flex with the core's connector, straight to board A
        p = id + "tflex";
        block(context, p + "a" + "r", -9.4, 9.4, nk - 1.48, nk - 0.82, tz + 2.7, tz + 6.7);
        label(context, B(p + "a" + "r"), "FN-205", "DF40C-80DS receptacle", C_CONN, "LCP", 1.8);
        const low = tz - 11.175;                    // middle of both kinds of flex where they run forward; hw/thermal-flex has the lengths
        const drop = 53.525;
        const into = 56.04;                         // mouth of board A's connectors: 2.15 mm more are inside
        const head = function(z) { return [[9.8, tz + 8.4], [9.8, tz + 1.6], [8.2, tz + 1.6], [6, tz - 0.6], [6, z], [-6, z], [-6, tz - 0.6], [-8.2, tz + 1.6], [-9.8, tz + 1.6], [-9.8, tz + 8.4]]; };
        prism(context, p + "b" + "stiff", "f", head(tz - 4.3), nk - 1.94, nk - 1.64);
        prism(context, p + "b" + "head", "f", head(tz - 1), nk - 1.6405, nk - 1.5);
        prism(context, p + "b" + "strip", "x", bent([[nk - 1.57, tz], [nk - 1.57, low], [drop, low], [drop, mz - 0.5], [into, mz - 0.5]], 0.141, 1.2), -6, 6);
        join(context, p + "bj", B(p + "b"));
        label(context, B(p + "b"), "FN-205", "Board C, thermal flex", C_FLEX, "Polyimide flex", 1.9);

        // ---- FN-207 camera flexes
        const br = V(context, "b_rear") - o;
        for (var s in [1, -1])
        {
            p = id + ("cflex" ~ (s > 0 ? "L" : "R"));
            const u = s * cx;
            prism(context, p + "a" + "strip", "x", bent([[br - 0.5, cz - 10.36], [br - 0.5, low], [drop, low], [drop, mz - 0.5], [into, mz - 0.5]], 0.141, 1.2), u - 6, u + 6);
            finish(context, p);
            label(context, B(p), "FN-207", "Camera flex", C_FLEX, "Polyimide flex", 1.9);
        }

        // ---- FN-204 board A
        p = id + "ba";
        const af0 = fr + 4.0;
        const af1 = ab;
        rbox(context, p + "a" + "mid", -41.7, 41.7, af0, af1, mz, mz + 1.6, 1.5, "z");
        rbox(context, p + "a" + "wide", -46.2, 46.2, 64.9, af1 - 4.5, mz, mz + 1.6, 1.5, "z");
        rbox(context, p + "a" + "left", 30, 46.2, af0 + 2.4, af1 - 4.5, mz, mz + 1.6, 1.5, "z");
        rbox(context, p + "c" + "post", 39.5, 50, af0 - 4, af0 + 2.4, mz - 1, mz + 3, 1, "z");
        for (var s in [1, -1])
            rbox(context, p + "c" + ("fl" ~ s), min(s * (flood[0] - 4.2), s * 50), max(s * (flood[0] - 4.2), s * 50), ab - 3.4, af1 + 3, mz - 1, mz + 3, 1, "z");
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "c" + ("cb" ~ i), midScr[i][0], midScr[i][1], mz - 1, mz + 3, 1.1);
        for (var i = 0; i < 2; i += 1)
            cylZ(context, p + "c" + ("mb" ~ i), mainScr[i][0], mainScr[i][1], mz - 1, mz + 3, 1.1);
        finish(context, p);
        pocketCorners(context, p + "pc", B(p + "a"), "z", mz, mz + 1.6, 1.0);
        label(context, B(p), "FN-204", "Board A, main", C_PCB, "FR4", FR4);
        const t = mz + 1.6;
        // name, x, f, width along x, depth along f, height, 1 = connector
        const top = [["Ti180 FPGA, J484", fpga[0], fpga[1], 18, 18, fpga[2], 0], ["LPDDR4 memory", 14.3, 66.6, 10, 14.5, 1.1, 0], ["Microcontroller", 26.5, 64.0, 7, 7, 0.9, 0], ["Motion sensor", 34, 72.9, 3, 2.5, 0.9, 0],
                ["Battery cable connector", -34, 65.7, 9.0, 4.5, 1.6, 1], ["Board F connector FH12-20S", 35.6, 62.8, 5.6, 13.1, 2.0, 1],
                ["Converter", -12.4, 74.9, 2.8, 3, 1.6, 0], ["Converter", -13, 67.8, 2.8, 3, 1.6, 0], ["Converter", -20.6, 67.8, 2.8, 3, 1.6, 0], ["Converter", -26.9, 75.4, 2.8, 3, 1.6, 0], ["Converter", -35.4, 71.5, 2.8, 3, 1.6, 0], ["Converter", -31.8, 58.9, 2.8, 3, 1.6, 0], ["Converter", -37, 58.9, 2.8, 3, 1.6, 0]];
        const bot = [["Configuration flash", -13.4, 60.85, 6, 5, 0.8, 0], ["Thermal flex connector FH26-39S", 0, 57.7, 13.2, 3.3, 1.0, 1], ["Camera flex connector FH26-39S", cx, 57.7, 13.2, 3.3, 1.0, 1], ["Camera flex connector FH26-39S", -cx, 57.7, 13.2, 3.3, 1.0, 1],
                ["Pod cable connector with its plug", podA[0][0], podA[0][1], 19, 6.2, 1.1, 1], ["Pod cable connector with its plug", podA[1][0], podA[1][1], 19, 6.2, 1.1, 1]];
        for (var side in [["top", top, t], ["bot", bot, mz]])
            for (var i = 0; i < size(side[1]); i += 1)
            {
                const c = side[1][i];
                p = id + (side[0] ~ i);
                block(context, p + "a" + "b", c[1] - c[3] / 2, c[1] + c[3] / 2, c[2] - c[4] / 2, c[2] + c[4] / 2, side[2], side[0] == "top" ? side[2] + c[5] : side[2] - c[5]);
                label(context, B(p), "FN-204", c[0], c[6] == 1 ? C_CONN : C_CHIP, "Mixed", 2.2);
            }
        p = id + "usbsocket";
        rbox(context, p + "a" + "b", usb[0] - 4.47, usb[0] + 4.47, ab - 6.35, ab + 1.0, mz - 3.3, mz, 1.4, "f");
        rbox(context, p + "c" + "in", usb[0] - 4.17, usb[0] + 4.17, ab - 5.2, ab + 2, usb[1] - 1.28, usb[1] + 1.28, 1.2, "f");
        finish(context, p);
        label(context, B(p), "FN-204", "USB-C socket USB4105", C_STEEL, "Mixed", 2.2);
        p = id + "pad";
        block(context, p + "a" + "p", fpga[0] - 9, fpga[0] + 9, fpga[1] - 9, fpga[1] + 9, t + fpga[2], zb - fpga[3]);
        label(context, B(p), "FN-115", "Thermal pad, 0.7 mm", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);
        for (var i = 0; i < 3; i += 1)
        {
            const c = [[-13.0, 67.8], [-20.6, 67.8], lone][i];
            p = id + ("padc" ~ i);
            block(context, p + "a" + "p", c[0] - 1.5, c[0] + 1.5, c[1] - 1.6, c[1] + (i == 2 ? 0.9 : 1.6), t + 1.6, zb - conv[3]);
            label(context, B(p), "FN-115", "Thermal pad, 0.75 mm", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);
        }
        p = id + "padm";
        block(context, p + "a" + "p", 9.5, 19.1, mem[1] + 0.2, 73.6, t + 1.1, zb - mem[3]);
        label(context, B(p), "FN-115", "Thermal pad, 0.7 mm, memory", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);

        // ---- FN-206 board F and the buttons
        p = id + "bf";
        rbox(context, p + "a" + "p", y0, y0 + 1.0, 44.8, 70.4, zb + 2.8, zt - 1.5, 1.2, "x");
        for (var i = 0; i < 4; i += 1)
            cylX(context, p + "c" + ("h" ~ i), sideScr[i][0], sideScr[i][1], y0 - 1, y0 + 2, 0.85);
        finish(context, p);
        label(context, B(p), "FN-206", "Board F, buttons and light drivers", C_PCB, "FR4", FR4);
        // name, f, z, width along f, height along z, how far it stands off, 1 = connector
        const inner = [["Board A connector FH12-20S", 62.5, zb + 6.8, 15.1, 7.4, 2.0, 1], ["Light connector with its plug, 6 way", 49.8, 29.35, 8.8, 4.7, 1.65, 1],
                ["Light driver", 54.35, 41.5, 2.9, 2.8, 1.1, 0], ["Light driver", 62.95, 41.5, 2.9, 2.8, 1.1, 0], ["Driver inductor", 50.85, 42.15, 2.0, 2.5, 1.2, 0], ["Driver inductor", 59.45, 42.15, 2.0, 2.5, 1.2, 0]];
        p = id + "bfi";
        for (var i = 0; i < size(inner); i += 1)
        {
            const c = inner[i];
            const q = p + "a" + ("b" ~ i);
            block(context, q, y0 - c[5], y0, c[1] - c[3] / 2, c[1] + c[3] / 2, c[2] - c[4] / 2, c[2] + c[4] / 2);
            label(context, B(q), "FN-206", c[0], c[6] == 1 ? C_CONN : C_CHIP, "Mixed", 2.0);
        }
        // the light drivers' heat goes to the housing wall through a soft pad, which closes around the parts
        block(context, p + "p" + "pad", X, y0, 48.6, 66.6, 32.2, 45.6);
        opBoolean(context, p + "pk", { "targets" : B(p + "p"), "tools" : B(p + "a"), "operationType" : BooleanOperationType.SUBTRACTION, "keepTools" : true });
        label(context, B(p + "p"), "FN-115", "Thermal pad, 2.4 mm", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);
        // six wires to the lights, down through the slot to board A's bay
        const wk = newSketchOnPlane(context, p + "wsk", { "sketchPlane" : plane(P(X + 0.55, 0, 0), vector(1, 0, 0), vector(0, -1, 0)) });
        const W = function(f, z) { return vector(f, -z) * mm; };
        skPolyline(wk, "w", { "points" : [W(47.0, 26.98), W(52.6, 26.98), W(54.6, 25.0), W(54.6, 22.95), W(57.1, 22.95), W(57.1, 19.0), W(55.4, 19.0), W(55.4, 21.3), W(52.9, 21.3), W(48.4, 26.0), W(47.0, 26.98)] });
        skSolve(wk);
        opExtrude(context, p + "w", { "entities" : qSketchRegion(p + "wsk"), "direction" : vector(1, 0, 0), "endBound" : BoundingType.BLIND, "endDepth" : 1.2 * mm });
        opDeleteBodies(context, p + "wdel", { "entities" : qCreatedBy(p + "wsk", EntityType.BODY) });
        label(context, B(p + "w"), "FN-211", "Light wires, first part", C_SIL, "Cable", 1.8);
        p = id + "bff";
        const xs = X + 1.15;                        // middle of the slot
        // a stock 50 mm cable, 4 mm of it in each connector. The slack that lets board A be plugged outside the housing lies folded above it
        prism(context, p + "s", "f", bent([[xs, zb + 3.08], [xs, 19.7], [27.8, 19.7], [27.8, 19.2], [42.6, 19.2], [42.6, t + 1.0], [39.25, t + 1.0]], 0.12, 0.18), 57.25, 67.75);
        label(context, B(p), "FN-210", "Flat cable to board F, 20 way", C_FLEX, "Polyester and copper", 2.2);
        for (var i = 0; i < 3; i += 1)
        {
            p = id + ("key" ~ i);
            block(context, p + "a" + "sw", y0 + 1.0, y0 + 2.5, keys[i][0] - 2.6, keys[i][0] + 2.6, keys[i][1] - 2.6, keys[i][1] + 2.6);
            label(context, B(p), "FN-206", "Tactile switch", C_CHIP, "Mixed", 2.0);
            p = id + ("cap" ~ i);
            cylX(context, p + "a" + "f", keys[i][0], keys[i][1], lidIn + 0.01, lidIn + 0.59, 5.15);           // flange, with a bead that the plate squeezes
            cylX(context, p + "a" + "k", keys[i][0], keys[i][1], lidIn + 0.3, y1 + pad + 0.6, 3.1);
            cylX(context, p + "a" + "p", keys[i][0], keys[i][1], y0 + 2.55, lidIn + 0.1, 1.9);
            cylX(context, p + "c" + "w" + "a" + "o", keys[i][0], keys[i][1], lidIn + 0.41, lidIn + 1, 4.25);  // 0.4 mm thin round the key, where it bends
            cylX(context, p + "c" + "w" + "c" + "i", keys[i][0], keys[i][1], lidIn, lidIn + 2, 3.1);
            finish(context, p + "c" + "w");
            finish(context, p);
            label(context, B(p), "FN-114", "Key", C_SIL, "Silicone 40A", SIL);
        }

        // ---- hardware
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("rscr" ~ i);
            screwSunk(context, p, "f", covScr[i][0], covScr[i][1], f0, 1, 4, M16);
            shop(context, B(p), "FN-336", "Screw M1.6 x 4, countersunk, rear cover", C_STEEL, 0.07);
        }
        for (var i = 0; i < 2; i += 1)
        {
            p = id + ("wscr" ~ i);                  // its head's O-ring keeps the web's hole tight
            screwF(context, p, webScr[i][0], webScr[i][1], f0 + 1.7, 4, 2.5, 1.6, 0.78);
            shop(context, B(p), "FN-355", "Sealing screw M2 x 4, rear cover", C_STEEL, 0.28);
        }
        const sealed = function(p, x, f, len)       // a screw with an O-ring in a groove under its head, M2: APM Hexseal Seelskrew
            {
                cylZ(context, p + "a" + "h", x, f, zc + 0.1, zc + 1.7, 2.5);
                cylZ(context, p + "a" + "s", x, f, zc + 1.69, zc + 1.7 + len, 0.78);
                finish(context, p);
            };
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("dscr" ~ i);                  // through board A
            sealed(p, midScr[i][0], midScr[i][1], 10);
            shop(context, B(p), "FN-354", "Sealing screw M2 x 10", C_STEEL, 0.4);
        }
        p = id + "purge";
        sealed(p, purge[0], purge[1], 4);
        shop(context, B(p), "FN-355", "Sealing screw M2 x 4, purge port", C_STEEL, 0.28);
        for (var i = 0; i < 2; i += 1)
        {
            p = id + ("mscr" ~ i);
            cylZ(context, p + "a" + "h", mainScr[i][0], mainScr[i][1], mz - 1.6, mz, 2.0);
            cylZ(context, p + "a" + "s", mainScr[i][0], mainScr[i][1], mz - 0.01, mz + 5, 0.78);
            finish(context, p);
            shop(context, B(p), "FN-324", "Screw M2 x 5, pan head", C_STEEL, 0.17);
        }
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("bscr" ~ i);                  // board F
            cylX(context, p + "a" + "h", sideScr[i][0], sideScr[i][1], y0 + 1.0, y0 + 2.3, 1.6);
            cylX(context, p + "a" + "s", sideScr[i][0], sideScr[i][1], y0 - 2.0, y0 + 1.01, 0.6);
            finish(context, p);
            shop(context, B(p), "FN-356", "Screw M1.6 x 3, pan head", C_STEEL, 0.08);
            p = id + ("lscr" ~ i);                  // button lid
            screwSunk(context, p, "x", lugs[i][0], lugs[i][1], y1, -1, 4, M16);
            shop(context, B(p), "FN-336", "Screw M1.6 x 4, countersunk, button lid", C_STEEL, 0.07);
        }
        for (var i = 0; i < 3; i += 1)
        {
            p = id + ("kscr" ~ i);                  // key plate
            screwSunk(context, p, "x", backScr[i][0], backScr[i][1], lidIn - 1.0, 1, 3, M16);
            shop(context, B(p), "FN-357", "Screw M1.6 x 3, countersunk", C_STEEL, 0.06);
        }

        // ---- seals and the thermal window
        rimRing(context, id + "ringback", "f", backMouth, fb, 1, "FN-348", "O-ring 66 x 1, rear cover");
        rimRing(context, id + "ringchin", "z", chinMouth, zg, 1, "FN-349", "O-ring 72 x 1, bottom cover");
        rimRing(context, id + "ringkeys", "x", keyMouth, lidIn, -1, "FN-350", "O-ring 29 x 1, button lid");
        roundRing(context, id + "ringwin", "f", 0, tz, fw + 11.77, fw + 12.49, 10.77, 11.97, "FN-351", "O-ring 21 x 1, thermal window");
        p = id + "twin";
        cylF(context, p + "a" + "g", 0, tz, fw + 12.52, fw + 15.5, 12.5);
        shop(context, B(p), "FN-352", "Thermal window, germanium 25 x 3", [0.30, 0.27, 0.33, 1], 7.8);

        intoPlace(context, id);

        // ---- the battery cable's socket in the mount bridge, and its plug
        const sock = [0, SOCKET[0]];
        socketParts(context, id, "f", sock, SOCKET[1], -1, PANEL, CORD, "FN-343", "Battery socket, 4 pins");
        plugParts(context, id, "f", sock, SOCKET[1], -1, CORD, false, "Battery cable, first part");
        capRing(context, id + "ringsock", "f", sock, SOCKET[2], 1);
        p = id + "ringfoot";
        const loop = [-FOOTRING[0], FOOTRING[0], FOOTRING[1] + o, FOOTRING[2] + o, FOOTRING[3]];
        ebox(context, p + "a" + "o", "z", loop, 0.6, zt + up + 0.01, zt + up + GLAND - 0.01);
        ebox(context, p + "c" + "i", "z", loop, -0.6, zt + up - 1, zt + up + 2);
        finish(context, p);
        label(context, B(p), "FN-347", "O-ring 19 x 1, mount bridge", C_SIL, "Silicone 70A", SIL);

        // ---- FN-212 six wires from it to board A: down the bridge's neck, through a hole in the housing's top into the hollow web beside the core, where
        // their slack lies, and over board A, in two layers of three. Long enough to plug them in with the board outside
        p = id + "bwires";
        const over = t + 1.55 + up;
        const wz = V(context, "top_z");
        const down = function(z, x) { return [x, NECK[0] + (z - wz) / tan(NECK[1] * degree), z]; };
        cable(context, p, [[0, SOCKET[1] + 10.75, SOCKET[0]], [0, SOCKET[1] + 12.4, SOCKET[0] - 1.6], [0, SOCKET[1] + 10.2, SOCKET[0] - 4.2], down(SOCKET[0] - 7.5, -0.8), down(wz + 2.0, -4.2), [-5.6, 61.15 + o, 46.3 + up],
                    [-14.6, 61.15 + o, 37.3 + up], [-15, 64.2 + o, 35.4 + up], [-15, 66.0 + o, 32.6 + up], [-15, 63.4 + o, 31.4 + up], [-15, 61.6 + o, 28.8 + up], [-15, 61.6 + o, over + 0.85]], 1.0);
        block(context, p + "b" + "run", -35, -14, 60.6 + o, 62.6 + o, over, over + 1.3);
        prism(context, p + "b" + "fan", "z", [[-30.9, 61.2 + o], [-30.9, 63.4 + o], [-37.3, 63.4 + o], [-37.3, 62.7 + o], [-35.1, 61.2 + o]], over, over + 0.65);
        block(context, p + "b" + "down", -37.3, -30.9, 62.7 + o, 63.4 + o, over - 1.0, over + 0.1);
        join(context, p + "bj", qUnion([B(p + "a"), B(p + "b")]));
        label(context, B(p), "FN-212", "Battery wires, socket to board A", C_SIL, "Cable", 1.8);

        // ---- FN-203 pod cables, each in a boot, FN-109, between two frames, FN-128: drawn for 64 mm eye spacing. Cable and plug pass through the
        // boot, so nothing is made in place but the silicone that fills both ways in, the second barrier
        const pf = V(context, "pod_front");
        const cf = o + fr;                          // the chin's rear face
        for (var s in [1, -1])
        {
            const n = s > 0 ? "L" : "R";
            const ax = s * V(context, "ipd") / 2;   // the pod's axis
            const bx = s * BOOT[0];
            const bz = BOOT[1] + up;
            const stadium = function(q, x, z, f0, f1, w, h) { rbox(context, q, x - w / 2, x + w / 2, f0, f1, z - h / 2, z + h / 2, h / 2 - 0.01, "f"); };
            const slant = function(q, w, h)         // between the two frames, at a slant that changes with the eye spacing
                {
                    const from = pf + FLANGE + FRAME;
                    const to = cf - FLANGE - FRAME;
                    const sk = newSketchOnPlane(context, q + "sk", { "sketchPlane" : plane(P(ax, from, PODWAY), vector(0, -1, 0), vector(1, 0, 0)) });
                    const r = h / 2;
                    skLineSegment(sk, "t", { "start" : vector(-w / 2 + r, r) * mm, "end" : vector(w / 2 - r, r) * mm });
                    skLineSegment(sk, "b", { "start" : vector(-w / 2 + r, -r) * mm, "end" : vector(w / 2 - r, -r) * mm });
                    skArc(sk, "r", { "start" : vector(w / 2 - r, r) * mm, "mid" : vector(w / 2, 0) * mm, "end" : vector(w / 2 - r, -r) * mm });
                    skArc(sk, "l", { "start" : vector(-w / 2 + r, r) * mm, "mid" : vector(-w / 2, 0) * mm, "end" : vector(-w / 2 + r, -r) * mm });
                    skSolve(sk);
                    const way = P(bx, to, bz) - P(ax, from, PODWAY);
                    opExtrude(context, q + "ex", { "entities" : qSketchRegion(q + "sk"), "direction" : normalize(way), "endBound" : BoundingType.BLIND, "endDepth" : norm(way) });
                    opDeleteBodies(context, q + "del", { "entities" : qCreatedBy(q + "sk", EntityType.BODY) });
                };
            p = id + ("boot" ~ n);
            const W = WAY[0] + 2.2;
            const H = WAY[1] + 2.2;
            rbox(context, p + "a" + "f1", ax - 8.7, ax + 8.7, pf, pf + FLANGE, PODWAY - 4.2, PODWAY + 4.2, 2.5, "f");
            stadium(p + "a" + "t1", ax, PODWAY, pf + 0.1, pf + FLANGE + FRAME, W, H);
            slant(p + "a" + "t", W, H);
            stadium(p + "a" + "t2", bx, bz, cf - FLANGE - FRAME, cf - 0.1, W, H);
            rbox(context, p + "a" + "f2", bx - 8.7, bx + 8.7, cf - FLANGE, cf, bz - 4.2, bz + 4.2, 2.5, "f");
            stadium(p + "c" + "t1", ax, PODWAY, pf - 1, pf + FLANGE + FRAME, WAY[0], WAY[1]);
            slant(p + "c" + "t", WAY[0], WAY[1]);
            stadium(p + "c" + "t2", bx, bz, cf - FLANGE - FRAME, cf + 1, WAY[0], WAY[1]);
            for (var k in [1, -1])
            {
                cylF(context, p + "c" + ("h1" ~ k), ax + k * WAY[2], PODWAY, pf - 1, pf + 2, 0.9);
                cylF(context, p + "c" + ("h2" ~ k), bx + k * WAY[2], bz, cf - 2, cf + 1, 0.9);
            }
            finish(context, p);
            label(context, B(p), "FN-109", "Pod cable boot", C_SIL, "Silicone 40A", SIL);
            for (var e in [0, 1])
            {
                const x = [ax, bx][e];
                const z = [PODWAY, bz][e];
                const face = [pf + FLANGE, cf - FLANGE][e];                    // on the boot's flange
                const out = [1, -1][e];
                p = id + ("frame" ~ n ~ e);
                rbox(context, p + "a" + "p", x - 8.7, x + 8.7, min(face, face + out * FRAME), max(face, face + out * FRAME), z - 4.2, z + 4.2, 2.5, "f");
                stadium(p + "c" + "w", x, z, face - 3, face + 3, W + 0.4, H + 0.4);
                for (var k in [1, -1])
                    sink(context, p + "c" + ("h" ~ k), "f", x + k * WAY[2], z, face + out * FRAME, -out, face - out, M16);
                finish(context, p);
                label(context, B(p), "FN-128", "Pod cable frame", C_AL2, "Aluminium 7075-T651", 2.81);
                for (var k in [1, -1])
                {
                    const q = id + ("fscr" ~ n ~ e ~ k);
                    screwSunk(context, q, "f", x + k * WAY[2], z, face + out * FRAME, -out, 4, M16);
                    shop(context, B(q), "FN-336", "Pod cable frame screw M1.6 x 4, countersunk, " ~ ["pod", "housing"][e], C_STEEL, 0.07);
                }
            }

            p = id + ("pcab" ~ n);
            const to = s > 0 ? podA[0] : podA[1];
            const low = zg + up + 1.25;             // the bundle's middle where it lies on the bottom cover, below everything under board A
            const bd = mz + up;                     // underside of board A
            // the cable is a ready-made one, 100 mm +-5 from plug to plug: the loops take what the way doesn't need
            const lay = s > 0 ? [[37.2, 60.2], [38.6, 64.2], [36.0, 68.4], [29.2, 68.6], [25.6, 65.6], [25.8, 62.0], [29.0, 60.8]]
                : [[-37.2, 60.4], [-38.4, 64.0], [-35.8, 67.2], [-28.8, 67.4], [-25.0, 64.8], [-22.8, 61.6], [-18.6, 61.6]];
            // in the pod the bundle goes round the end of board D's connector and over its small parts, on the wearer's left of each pod, then back
            // below the connector and down between the board's legs, where it turns forward
            const df = V(context, "d_rear") + 0.8;
            const deep = df + 2.5;
            var way = [[ax + 5.6, deep, -1.4], [ax + 9.6, deep, -1.4], [ax + 11.4, deep, -3.2], [ax + 11.4, deep, -9.6], [ax + 8.6, deep, -13.2], [ax + 4.0, deep, -13.9], [ax + 1.2, df + 1.6, -15.4], [ax + 0.2, df + 0.7, -17.6], [ax, pf - 1.9, PODWAY], [ax, pf + 2.6, PODWAY],
                [bx, cf - 2.4, bz], [bx, cf + 2.9, bz - 0.5], [bx, cf + 5.9, low]];
            for (var q in lay)                      // the slack that lets board A and the pods' boards be plugged with their covers off
                way = append(way, [q[0], q[1] + o, low]);
            cable(context, p, way, 1.1);
            // from the bundle the wires fan out and climb to the connector's mouth
            const q = to[1] + o - 3.1;
            const from = lay[size(lay) - 1][1] + o;
            prism(context, p + "f" + "fan", "x", [[q, bd - 0.5], [q - 0.8, bd - 1.3], [from, low + 0.6], [from, low - 0.6], [q - 0.8, bd - 1.8], [q, bd - 0.92]], to[0] - 5.95, to[0] + 5.95);
            // on board D they leave the connector flat, upwards, and gather into the bundle
            block(context, p + "g" + "flat", ax - 5.95, ax + 5.95, df + 0.62, df + 1.09, -5.28, -3.0);
            prism(context, p + "g" + "in", "f", [[ax - 5.95, -3.6], [ax + 5.95, -3.6], [ax + 9.0, -2.4], [ax + 9.0, -0.4], [ax + 5.6, -0.4]], df + 0.62, df + 1.6);
            join(context, p + "fj", qUnion([B(p + "a"), B(p + "f"), B(p + "g")]));
            label(context, B(p), "FN-203", "Pod cable, micro-coax", C_SIL, "Cable", 1.8);
            for (var e in [0, 1])                   // the second barrier: a leaking boot floods neither the pod nor the housing
            {
                const q = id + ("fill" ~ n ~ e);
                stadium(q + "a" + "s", [ax, bx][e], [PODWAY, bz][e], [pf - 1.2, cf - FLANGE][e], [pf + FLANGE, cf + 1.5][e], WAY[0], WAY[1]);
                opBoolean(context, q + "k", { "tools" : B(p), "targets" : B(q + "a"), "operationType" : BooleanOperationType.SUBTRACTION, "keepTools" : true });
                label(context, B(q), "FN-139", "Pod cable seal, silicone filling", [0.86, 0.80, 0.68, 1], "Silicone, soft, two parts", SIL);
            }
        }

        // ---- FN-312 mount shoe
        p = id + "shoe";
        const z0 = V(context, "shoe_z");
        const g = V(context, "shoe_screws");
        const holes = shoeScrews(context);
        const whole = function(half)                // both halves of an outline, at the shoe's place
            {
                return concatenateArrays([mapArray(half, function(q) { return [q[0], g + q[1]]; }), mapArray(reverse(half), function(q) { return [-q[0], g + q[1]]; })]);
            };
        const zd = z0 + SHOE_BASE[3];
        rbox(context, p + "a" + "base", -SHOE_BASE[0], SHOE_BASE[0], g + SHOE_BASE[1], g + SHOE_BASE[2], z0, zd, 2.5, "z");
        prism(context, p + "a" + "neck", "z", whole(SHOE_NECK), zd - 0.1, zd + 1.3);
        prism(context, p + "a" + "dove", "z", whole(SHOE_TOP), zd + 1.2, zd + 5.7);
        const foot = qCoincidesWithPlane(qCreatedBy(p + "a" + "dove" + "ex", EntityType.EDGE), plane(P(0, 0, zd + 1.2), vector(0, 0, 1)));
        opChamfer(context, p + "a" + "flank", { "entities" : qSubtraction(foot, qClosestTo(foot, P(0, g + SHOE_TOP[0][1], zd + 1.2))), "chamferType" : ChamferType.EQUAL_OFFSETS, "width" : 3 * mm });
        for (var i = 0; i < 4; i += 1)
        {
            const s = holes[i][0] > 0 ? 1 : -1;
            const x = holes[i][0];
            const f = holes[i][1];
            cylZ(context, p + "c" + ("h" ~ i), x, f, z0 - 1, zd, 1.45);
            cylZ(context, p + "c" + ("r" ~ i), x, f, z0 + 1.7, zd + 8, 2.9);                          // the screws' heads lie in recesses, open to the edge
            block(context, p + "c" + ("s" ~ i), min(x, s * 16), max(x, s * 16), i < 2 ? f - 2.9 : f - 2.85, i < 2 ? f + 2.9 : f + 6, z0 + 1.7, zd + 8);
        }
        rbox(context, p + "c" + "pocket", -5.4, 5.4, g - 20.9, g - 2.9, zd + 2.7, zd + 8, 1, "z");
        rbox(context, p + "c" + "catch", -6.8, 6.8, g - 21.6, g - 20.2, zd + 2.7, zd + 8, 0.6, "z");
        finish(context, p);
        shop(context, B(p), "FN-312", "Dovetail mount shoe", [0.16, 0.16, 0.17, 1], 14);

        // ---- Flaps before the low-light lenses, one for each camera. FN-140 has a 1.5 mm hole, which gives the camera a depth of focus from a rifle's rear
        // sight to far off. FN-141 holds the near lens, FN-368, for hands and maps at 45 cm. Closed, both cover the window on the way; open, they lie on the
        // housing's top. Each turns on a shoulder screw in the bridge's side and fits on either side: drawn here with the hole on the wearer's right
        const ez = cz + up;                         // the cameras' height
        for (var s in [1, -1])
        {
            const n = s > 0 ? "L" : "R";
            const pivot = [FLAP[0] + o, FLAP[1] + up];
            const x = s * cx;
            const g0 = V(context, "lens_front") + 2.1;                         // closed, on the window's cap
            p = id + ("flap" ~ n);
            const near = s > 0;
            const thick = near ? NEARLIP[1] : 1.4;
            cylF(context, p + "a" + "d", x, ez, g0, g0 + thick - 0.6, 11.5);
            fCone(context, p + "a" + "e", { "bottomCenter" : P(x, g0 + thick - 0.6, ez), "topCenter" : P(x, g0 + thick, ez), "bottomRadius" : 11.5 * mm, "topRadius" : 10.9 * mm });
            const arm = near ? 2.4 : 1.4;
            prism(context, p + "a" + "arm", "x", [[g0, ez + 7], [g0 + arm, ez + 7], [g0 + arm, pivot[1] - 0.5], [pivot[0], pivot[1] + 1], [pivot[0] - 2.4, pivot[1] - 1.4], [g0, pivot[1] - 4]],
                    x - 5.4, x + 5.4);
            cylX(context, p + "a" + "hub", pivot[0], pivot[1], x - 5.4, x + 5.4, 3.2);
            rbox(context, p + "a" + "tab", x - 5, x + 5, g0 + 0.7, g0 + (near ? 6.0 : 5.0), ez - 11.5, ez - 10.0, 0.7, "f");          // for a gloved finger
            for (var k in [1, -1])                  // room for the spot light's barrel, on both sides so that a flap serves left and right
                cylF(context, p + "c" + ("s" ~ k), x + k * (cx - SPOT[0]), SPOT[1] + up, g0 - 1, g0 + 5, 6.0);
            cylX(context, p + "c" + "h", pivot[0], pivot[1], x - 6, x + 6, 2.03);
            if (near)
            {
                cylF(context, p + "c" + "bore", x, ez, g0 - 1, g0 + NEARLIP[0], NEAR[0] + 0.1);
                fCone(context, p + "c" + "lip", { "bottomCenter" : P(x, g0 + NEARLIP[0] - 0.01, ez), "topCenter" : P(x, g0 + NEARLIP[1] + 0.01, ez), "bottomRadius" : 9.5 * mm, "topRadius" : 10.3 * mm });
            }
            else
            {
                cylF(context, p + "c" + "hole", x, ez, g0 - 1, g0 + 3, 0.75);
                fCone(context, p + "c" + "in", { "bottomCenter" : P(x, g0 - 0.01, ez), "topCenter" : P(x, g0 + 0.55, ez), "bottomRadius" : 1.42 * mm, "topRadius" : 0.75 * mm });
                fCone(context, p + "c" + "out", { "bottomCenter" : P(x, g0 + 0.85, ez), "topCenter" : P(x, g0 + 1.41, ez), "bottomRadius" : 0.75 * mm, "topRadius" : 1.42 * mm });
            }
            finish(context, p);
            const open = rotationAround(line(P(x, pivot[0], pivot[1]), vector(1, 0, 0)), -FLAP_OPEN[near ? 0 : 1] * degree);
            opTransform(context, p + "open", { "bodies" : B(p), "transform" : open });
            if (near)
            {
                label(context, B(p), "FN-141", "Lens flap for the near lens", C_DARK, "PA12, black", 1.01);
                const face = function(f, r) { return [f, -1 / r, -1 / (8 * r ^ 3), 0, 0, 0, NEAR[0] - 0.3]; };         // a sphere, hollow towards the camera
                const middle = g0 + NEARLIP[0] - 0.02 + (NEAR[0] - 0.3) ^ 2 / (2 * NEAR[2]);          // of its front, whose edge stands against the lip
                const q = id + "near";
                element(context, q, face(middle - NEAR[1], NEAR[3]), face(middle, NEAR[2]), NEAR[0]);
                opTransform(context, q + "open", { "bodies" : B(q), "transform" : open * transform(P(x, 0, ez)) });
                shop(context, B(q), "FN-368", "Near lens, +2.25, 20 mm", C_GLASS, 1.1);
            }
            else
                label(context, B(p), "FN-140", "Lens flap with a 1.5 mm hole", C_DARK, "PA12, black", 1.01);
            p = id + ("fpin" ~ n);
            cylX(context, p + "a" + "s", pivot[0], pivot[1], s > 0 ? 16.5 : -36.5, s > 0 ? 36.5 : -16.5, 1.99);
            cylX(context, p + "a" + "t", pivot[0], pivot[1], s > 0 ? 12.5 : -16.6, s > 0 ? 16.6 : -12.5, 1.24);
            cylX(context, p + "a" + "h", pivot[0], pivot[1], s > 0 ? 36.49 : -38.5, s > 0 ? 38.5 : -36.49, 3.0);
            finish(context, p);
            shop(context, B(p), "FN-363", "Shoulder screw 4 x 20, M3", C_STEEL, 2.6);
            p = id + ("fspr" ~ n);
            cylX(context, p + "a" + "o", pivot[0], pivot[1], s > 0 ? 16.6 : x + 5.45, s > 0 ? x - 5.45 : -16.6, 2.75);
            cylX(context, p + "c" + "i", pivot[0], pivot[1], s > 0 ? 16 : x + 5, s > 0 ? x - 5 : -16, 2.25);
            finish(context, p);
            shop(context, B(p), "FN-364", "Spring, holds the flap where it is put", C_STEEL, 0.15);
        }

        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("sscr" ~ i);
            screwZ(context, p, holes[i][0], holes[i][1], z0 + 1.7, 4.76, 2.6, 1.25, 1.1);        // no higher than the recess: the mount slides over them
            shop(context, B(p), "FN-329", "Shoe screw", C_STEEL, 0.4);
            p = id + ("ascr" ~ i);
            screwSunk(context, p, "z", ARM[i][0], ARM[i][1] + o, zt + up + ARM[i][2], -1, 8, M25);
            shop(context, B(p), "FN-339", "Screw M2.5 x 8, countersunk", C_STEEL, 0.29);
            p = id + ("fscrew" ~ i);
            screwZ(context, p, FOOT[i][0], FOOT[i][1] + o, zt + up + 2.2, 6, 2.5, 2.1, 1.0);
            shop(context, B(p), "FN-341", "Screw M2.5 x 6, pan head", C_STEEL, 0.36);
        }
        for (var i = 0; i < 2; i += 1)
        {
            p = id + ("dowel" ~ i);
            cylZ(context, p + "a" + "r", DOWEL[i][0], DOWEL[i][1] + o, zt + up - 3.1, zt + up + 2.9, 0.995);
            shop(context, B(p), "FN-342", "Dowel pin 2 x 6", C_STEEL, 0.15);
        }
        for (var s in [1, -1])
            for (var k = 0; k < 2; k += 1)
            {
                p = id + ("pin" ~ (s > 0 ? "L" : "R") ~ k);
                const q = k == 0 ? p1 : p2;
                cylX(context, p + "a" + "r", q[0], q[1], s > 0 ? 13.05 : -49.05, s > 0 ? 49.05 : -13.05, 1.5);
                shop(context, B(p), "FN-313", "Eye-spacing pin, 3 mm ground", C_STEEL, 2.0);
            }

        const at = function(name, owner, x, f, z, xAxis, zAxis)
            {
                opMateConnector(context, id + name, { "owner" : B(id + owner), "coordSystem" : coordSystem(P(x, f, z), xAxis, zAxis) });
            };
        at("slide", "carrier", 0, p2[0], p2[1], vector(0, 1, 0), vector(1, 0, 0));
        at("eyes", "body", 0, 0, 0, vector(1, 0, 0), vector(0, 0, 1));
        at("camL", "body", cx, fw + o - 2, ez, vector(1, 0, 0), vector(0, 0, 1));
        at("camR", "body", -cx, fw + o - 2, ez, vector(1, 0, 0), vector(0, 0, 1));
    }, { draw : PodDraw.ALL });

// ================================================================ battery pack, about its own origin; f = 0 is its middle on the helmet
// Four cells stand side by side, two and two, in an arc round the helmet: the outer pair lies 4.2 mm nearer to the head. Board E hangs below them
annotation { "Feature Type Name" : "Battery pack" }
export const batteryPack = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show" }
        definition.draw is PodDraw;
    }
    {
        const hx = 45;
        const z0 = -47;
        const z1 = 47;
        const w = 1.2;
        const cells = [[-32.8, 7.95], [-11.1, 12.15], [11.1, 12.15], [32.8, 7.95]];     // axes: x and f
        const cr = 10.95;                           // radius of their seats
        const cz0 = z0 + 20.3;                      // from here
        const cz1 = cz0 + 70;                       // to here
        const T = cells[1][1] + cr + w;             // the pack's outer face
        const split = 16;                           // rim of the tray
        const mouth = [w - hx, hx - w, z0 + w, z1 - w, 3.8];                       // its opening, closed by the lid's rim
        const ears = [[hx + 2.4, z0 + 31], [-hx - 2.4, z0 + 31], [hx + 2.4, z1 - 9], [-hx - 2.4, z1 - 9], [22, z0 - 2.4], [-33, z0 - 2.4], [22, z1 + 2.4], [-22, z1 + 2.4]];     // lid screws, outside the O-ring
        const bx = -8;                              // board E's middle: beside it the cable's socket has room for its wires
        const bf = 5.05;                            // its rear face
        const sock = [48.2, -4.3];                  // the socket's axis: x and f. It looks up, in the corner between the pack's side and the helmet: the plug and its cable
                                                    // lie in there, under the strap
        const sz = z0 + 18.7;                       // the inner face of its panel, over a chamber like the one at the goggle, open at the bottom
        const usb = [bx, bf + 2.95];                // the charging socket: x and f
        const hot = [bx - 12.5, bx - 8.7, z0 + 9.3, z0 + 13.2];       // under board E's charger: a raised place of the tray takes its heat through a soft pad, a 1 mm sheet squeezed to 0.8
        const vent = [0, z0 + 11];                  // the umbrella valve in the lid: x and z
        // outlines [x, f] seen from above: the side to the helmet and the outer side, each moved inwards by g. Flat over the inner cells, then along the
        // line that touches an inner and an outer cell
        const lean = atan2(cells[1][1] - cells[0][1], cells[3][0] - cells[2][0]);
        const arc = function(g, out)
            {
                const R = cr + w - g;
                const c1 = cells[2];
                const c2 = cells[3];
                const k = tan(lean);
                const side = hx - g;
                var right = [];
                if (out)
                {
                    const f1 = c2[1] + R / cos(lean) + k * c2[0];               // the leaning line at x = 0
                    const flat = c1[1] + R;
                    right = [[(f1 - flat) / k, flat], [side - 1.2, f1 - k * (side - 1.2)], [side, f1 - k * (side - 1.2) - 1.2], [side, split - 3]];
                }
                else
                {
                    const f1 = c2[1] - R / cos(lean) + k * c2[0];
                    const flat = c1[1] - R;
                    const f2 = c2[1] - R / cos(50 * degree) - tan(50 * degree) * c2[0];        // round the outer cell at 50 degrees
                    const x = (f1 - f2) / (tan(50 * degree) + k);
                    right = [[(f1 - flat) / k, flat], [x, f1 - k * x], [side, f2 + tan(50 * degree) * side], [side, split + 3]];
                }
                return concatenateArrays([right, mapArray(reverse(right), function(q) { return [-q[0], q[1]]; })]);
            };
        const both = function(q, from, to, m, g, d0, d1, pts)      // that outline, with the corners of outline m seen from outside
            {
                prism(context, q + "p", "z", pts, from, to);
                ebox(context, q + "m", "f", m, g, d0, d1);
                opBoolean(context, q + "i", { "tools" : qUnion([B(q + "p"), B(q + "m")]), "operationType" : BooleanOperationType.INTERSECTION });
            };
        const shell = [-hx, hx, z0, z1, 5.2];
        const floorAt = function(x) { return min(0, cells[2][1] - cr - w - tan(lean) * (abs(x) - 9.9)); };        // the tray's outer face towards the helmet, below the cells
        const earAt = function(q, from, to)
            {
                for (var i = 0; i < size(ears); i += 1)
                {
                    const x = ears[i][0];
                    const z = ears[i][1];
                    cylF(context, q + ("b" ~ i), x, z, from, to, 2.9);
                    if (i < 4)
                        block(context, q + ("bb" ~ i), min(x, x * 0.92), max(x, x * 0.92), from, to, z - 2.9, z + 2.9);
                    else
                        block(context, q + ("bb" ~ i), x - 2.9, x + 2.9, from, to, min(z, z * 0.96), max(z, z * 0.96));
                }
            };

        // ---- FN-131 tray
        var p = id + "tray";
        both(p + "o", z0, z1, shell, 0, -12, split, arc(0, false));
        const sr = 8.3;                             // the chamber's outside radius
        const q0 = [hx, 12];                        // from here on the pack's side a face leads round it, so that nothing catches behind it
        const far = sqrt((sock[0] - q0[0]) ^ 2 + (sock[1] - q0[1]) ^ 2);
        const along = sqrt(far ^ 2 - sr ^ 2);
        const course = atan2(sock[1] - q0[1], sock[0] - q0[0]) + asin(sr / far);
        cylZ(context, p + "l" + "sock", sock[0], sock[1], z0, sz + PANEL, sr);
        prism(context, p + "l" + "web", "z", [[hx - 1, q0[1]], q0, [q0[0] + along * cos(course), q0[1] + along * sin(course)], sock, [38.4, sock[1]], [40, 1]], z0 + 1.5, sz + PANEL);
        cylZ(context, p + "l" + "neck", usb[0], usb[1], z0 - 6, z0 + 0.5, 8);      // for the cap over the charging socket, M16 x 1
        earAt(p + "l" + "e", split - 7.4, split);
        for (var s in [1, -1])                      // strap loops for the helmet's rear webbing
            rbox(context, p + "l" + ("loop" ~ s), s > 0 ? hx - 4 : -hx - 5, s > 0 ? hx + 5 : -hx + 4, 4.2, 7.7, 4, 34, 3, "f");
        for (var z in [z0, z1])                     // its ends towards the helmet have no sharp edge; the rim for the lid keeps its own
            breakSome(context, p + ("br" ~ z), qSubtraction(qOwnedByBody(B(p + "o"), EntityType.EDGE), qCoincidesWithPlane(qOwnedByBody(B(p + "o"), EntityType.EDGE), plane(P(0, split, 0), vector(0, 1, 0)))), "z", z, 0.8);
        join(context, p + "lj", qUnion([B(p + "o"), B(p + "l")]));
        breakEdges(context, p + "bs", B(p + "o"), "z", sz + PANEL, 0.8);
        both(p + "i", z0 + w, z1 - w, mouth, 0, -12, split + 1, arc(w, false));
        cut(context, p + "ik", B(p + "o"), B(p + "i"));
        for (var s in [1, -1])                      // posts for board E
            cylF(context, p + "m" + ("p" ~ s), bx + s * 25, z0 + 9.8, floorAt(abs(bx + s * 25) - 2.4) + 0.6, bf, 2.4);
        block(context, p + "m" + "hot", hot[0], hot[1], floorAt(-hot[1]) + 0.3, bf - 0.8, hot[2], hot[3]);       // begins inside the wall, which leans
        rbox(context, p + "m" + "floor", usb[0] - 8.5, usb[0] + 8.5, 0.2, 13.4, z0 + w - 0.1, z0 + 2.0, 1.5, "z");       // under the charging plug
        for (var i = 0; i < 6; i += 1)              // saddles that keep the cells apart
        {
            const x = [-21.95, 0, 21.95][i % 3];
            const z = i < 3 ? cz0 + 8 : cz1 - 14;
            block(context, p + "m" + ("s" ~ i), x - 2.6, x + 2.6, floorAt(abs(x) - 2.6) + 0.4, i % 3 == 1 ? 5.0 : 2.8, z, z + 6);
        }
        join(context, p + "mj", qUnion([B(p + "o"), B(p + "m")]));
        for (var s in [1, -1])
        {
            cylF(context, p + "d" + ("et" ~ s), bx + s * 25, z0 + 9.8, bf - 5.2, bf + 1, 0.8);
            rbox(context, p + "d" + ("sl" ~ s), s > 0 ? hx + 0.8 : -hx - 3.2, s > 0 ? hx + 3.2 : -hx - 0.8, 3, 9, 6, 32, 1.15, "f");
        }
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "d" + ("cell" ~ i), cells[i][0], cells[i][1], cz0 - 0.4, cz1 + 0.4, cr);
        for (var i = 0; i < size(ears); i += 1)
            cylF(context, p + "d" + ("t" ~ i), ears[i][0], ears[i][1], split - 6.2, split + 1, 0.8);
        rbox(context, p + "d" + "usb", usb[0] - 4.8, usb[0] + 4.8, usb[1] - 1.9, usb[1] + 1.9, z0 - 1, z0 + 2.5, 1.5, "z");
        rbox(context, p + "d" + "plug", usb[0] - 6.5, usb[0] + 6.5, usb[1] - 3.75, usb[1] + 3.75, z0 - 7, z0 + 1.0, 2.5, "z");          // so that a plug seats fully
        cylZ(context, p + "d" + "chamber", sock[0], sock[1], z0 - 1, sz, 6.8);
        cylZ(context, p + "d" + "thread", sock[0], sock[1], z0 - 1, z0 + 4.4, 7.23);
        fCylinder(context, p + "d" + "wires", { "bottomCenter" : P(sock[0], sock[1], z0 + 9.4), "topCenter" : P(sock[0] + 13 * cos(130 * degree), sock[1] + 13 * sin(130 * degree), z0 + 9.4), "radius" : 2.0 * mm });       // drilled through the tray's mouth
        cylZ(context, p + "h" + "hole", sock[0], sock[1], sz - 1, sz + PANEL + 1, 4.55);
        prism(context, p + "e" + "flat", "z", socketFlat(sock, 0, 3.45), sz - 2, sz + PANEL + 2);
        cut(context, p + "hk", B(p + "h"), B(p + "e"));
        cut(context, p + "dk", B(p + "o"), qUnion([B(p + "d"), B(p + "h")]));
        label(context, B(p), "FN-131", "Battery tray", C_AL, "Aluminium 6061-T6", AL);

        // ---- FN-132 lid: a rim with an O-ring, ribs between the cells, and a seat for the vent
        p = id + "lid";
        both(p + "o", z0, z1, shell, 0, split, split + 1.8, arc(0, true));
        both(p + "o2", z0, z1, shell, -1.5, split + 1.7, T + 2, arc(0, true));
        join(context, p + "oj", qUnion([B(p + "o"), B(p + "o2")]));
        for (var z in [z0 + 1.5, z1 - 1.5])
            breakEdges(context, p + ("br" ~ z), B(p + "o"), "z", z, 0.8);
        both(p + "i", z0, z1, mouth, -RIM[3], split - 1, T + 2, arc(w, true));
        cut(context, p + "ik", B(p + "o"), B(p + "i"));
        earAt(p + "l" + "e", split, split + 2.4);
        for (var x in [-21.95, 0, 21.95])
            block(context, p + "l" + ("s" ~ x), x - 0.6, x + 0.6, T - w - 4.2 - (abs(x) < 1 ? 0 : 2.0), T - w - (abs(x) < 1 ? -0.3 : 1.2), cz0 + 0.5, cz1 - 0.5);
        cylF(context, p + "l" + "v", vent[0], vent[1], T - 5.5, T - 0.5, 9.6);
        rim(context, p + "l" + "rim", "f", mouth, split, -1);
        join(context, p + "lj", qUnion([B(p + "o"), B(p + "l")]));
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "d" + ("cell" ~ i), cells[i][0], cells[i][1], cz0 - 0.4, cz1 + 0.4, cr);
        for (var i = 0; i < size(ears); i += 1)
        {
            cylF(context, p + "d" + ("s" ~ i), ears[i][0], ears[i][1], split - 1, T + 1, 1.1);
            cylF(context, p + "d" + ("h" ~ i), ears[i][0], ears[i][1], split + 2.4, T + 1, 2.9);
        }
        cylF(context, p + "d" + "v", vent[0], vent[1], T - 4.0, T + 1, 8.0);                                         // the valve lies in here, under its cover
        cylF(context, p + "d" + "vs", vent[0], vent[1], T - 6, T + 1, 1.6);
        for (var i = 0; i < 6; i += 1)
            cylF(context, p + "d" + ("vh" ~ i), vent[0] + 3.8 * cos(i * 60 * degree), vent[1] + 3.8 * sin(i * 60 * degree), T - 6, T + 1, 0.9);
        cut(context, p + "dk", B(p + "o"), B(p + "d"));
        label(context, B(p), "FN-132", "Battery lid", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-138 cover over the vent, pressed in
        p = id + "ventcover";
        cylF(context, p + "a" + "o", vent[0], vent[1], T - 1.0, T - 0.05, 7.98);
        for (var i = 0; i < 5; i += 1)
            block(context, p + "c" + ("s" ~ i), vent[0] - [4.5, 6, 6.5, 6, 4.5][i], vent[0] + [4.5, 6, 6.5, 6, 4.5][i], T - 2, T + 1, vent[1] - 5.2 + i * 2.4, vent[1] - 4.4 + i * 2.4);
        finish(context, p);
        label(context, B(p), "FN-138", "Vent cover", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-135 cap over the charging socket, with an O-ring on the neck's end
        p = id + "cap";
        cylZ(context, p + "a" + "o", usb[0], usb[1], z0 - 8.5, z0 - 0.3, 9.4);
        cylZ(context, p + "c" + "t", usb[0], usb[1], z0 - 6.8, z0 + 1, 8.03);
        for (var i = 0; i < 18; i += 1)
            cylZ(context, p + "c" + ("k" ~ i), usb[0] + 9.8 * cos(i * 20 * degree), usb[1] + 9.8 * sin(i * 20 * degree), z0 - 9, z0 + 1, 0.7);
        finish(context, p);
        label(context, B(p), "FN-135", "Charging cap, battery pack", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
            return;

        rimRing(context, id + "ringlid", "f", mouth, split, -1, "FN-360", "O-ring 107 x 1, battery lid");
        roundRing(context, id + "ringcap", "z", usb[0], usb[1], z0 - 6.79, z0 - 6.01, 6.9, 7.9, "FN-361", "O-ring 14 x 1, charging cap");
        p = id + "valve";
        cylF(context, p + "a" + "u", vent[0], vent[1], T - 3.98, T - 3.0, 6.25);
        cylF(context, p + "a" + "s", vent[0], vent[1], T - 9.0, T - 3.5, 1.55);
        finish(context, p);
        shop(context, B(p), "FN-362", "Umbrella valve 12.5 mm, vent", C_SIL, 0.2);
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("cell" ~ i);
            cylZ(context, p + "a" + "c", cells[i][0], cells[i][1], cz0, cz1, 10.775);
            shop(context, B(p), "FN-316", "Cell 21700 INR21700-P50B", C_CELL, 71);
        }
        // the wearer's left pair stands with its plus up, the right pair with its minus: two strips at the top are the battery's ends, one below joins
        // both pairs and is their middle
        for (var i = 0; i < 3; i += 1)
        {
            p = id + ("strip" ~ i);
            const from = [cells[0], cells[2], cells[0]][i];
            const to = [cells[1], cells[3], cells[3]][i];
            const at = [cz1 + 0.02, cz1 + 0.02, cz0 - 0.22][i];
            var pts = [[from[0] - 4.5, from[1]]];
            for (var c in cells)
                if (c[0] >= from[0] && c[0] <= to[0])
                    pts = append(pts, [c[0], c[1]]);
            pts = append(pts, [to[0] + 4.5, to[1]]);
            const up_ = mapArray(pts, function(q) { return [q[0], q[1] + 4]; });
            const down = mapArray(reverse(pts), function(q) { return [q[0], q[1] - 4]; });
            prism(context, p + "a" + "s", "z", concatenateArrays([up_, down]), at, at + 0.2);
            if (i < 2)                              // a tab for the wire
                block(context, p + "a" + "t", (i == 0 ? -24.2 : 24.2) - 2.5, (i == 0 ? -24.2 : 24.2) + 2.5, 12.5, 18.2, at, at + 0.2);
            finish(context, p);
            label(context, B(p), "FN-317", ["Nickel strip, battery plus", "Nickel strip, battery minus", "Nickel strip, middle of the battery"][i], C_STEEL, "Nickel", 8.9);
        }
        for (var i = 0; i < 2; i += 1)              // insulation over the strips
        {
            p = id + ("fish" ~ i);
            const at = [cz1 + 0.25, cz0 - 0.65][i];
            both(p + "o", at, at + 0.4, [2.1 - hx, hx - 2.1, z0 + 2, z1 - 2, 3], 0, -12, split + 9, concatenateArrays([
                            [[9.93, 1.6], [37.3, -3.6], [42.6, 3.6], [41.4, 13], [38, 17.0], [12.3, 22.4]], [[-12.3, 22.4], [-38, 17.0], [-41.4, 13], [-42.6, 3.6], [-37.3, -3.6], [-9.93, 1.6]]]));
            if (i == 1)
                block(context, p + "h" + "v", vent[0] - 6, vent[0] + 6, 18.2, 25, at - 1, at + 2);                  // the lower one ends before the vent
            for (var h in i == 0 ? [] : [[-24.2, 17.3, 1.2], [24.2, 17.3, 1.2], [-15.5, 9.4, 0.9]])              // and the wires pass it
                cylZ(context, p + "h" + ("w" ~ h[0]), h[0], h[1], at - 1, at + 2, h[2]);
            if (i == 1)
                cut(context, p + "k", B(p + "o"), B(p + "h"));
            label(context, B(p), "FN-365", "Insulating board, battery cells", [0.42, 0.47, 0.40, 1], "Vulcanised fibre", 1.2);
        }
        p = id + "be";
        rbox(context, p + "a" + "p", bx - 28, bx + 28, bf, bf + 1.2, z0 + 2.2, z0 + 17.4, 1.5, "f");
        for (var s in [1, -1])
            cylF(context, p + "c" + ("h" ~ s), bx + s * 25, z0 + 9.8, bf - 1, bf + 2, 1.1);
        finish(context, p);
        label(context, B(p), "FN-208", "Board E, battery", C_PCB, "FR4", FR4);
        p = id + "bep";
        const bt = bf + 1.2;
        block(context, p + "a" + "chg", bx - 14, bx - 10, bt, bt + 1, z0 + 8, z0 + 12);
        block(context, p + "a" + "ind", bx - 20.5, bx - 15.5, bt, bt + 3, z0 + 7.5, z0 + 12.5);
        block(context, p + "a" + "prot", bx + 8, bx + 12, bt, bt + 1, z0 + 9, z0 + 12);
        const names = { "chg" : "Charger", "ind" : "Charger inductor", "prot" : "Protection and gauge" };
        for (var k in ["chg", "ind", "prot"])
            label(context, B(p + "a" + k), "FN-208", names[k], C_CHIP, "Mixed", 2.2);
        p = id + "hotpad";
        block(context, p + "a" + "p", hot[0], hot[1], bf - 0.8, bf, hot[2], hot[3]);
        label(context, B(p), "FN-115", "Thermal pad, 0.8 mm, charger", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);
        p = id + "usbsocket";
        rbox(context, p + "a" + "b", usb[0] - 4.47, usb[0] + 4.47, usb[1] - 1.6, usb[1] + 1.6, z0 + 0.8, z0 + 8.15, 1.4, "z");
        rbox(context, p + "c" + "in", usb[0] - 4.17, usb[0] + 4.17, usb[1] - 1.28, usb[1] + 1.28, z0, z0 + 7.0, 1.2, "z");
        finish(context, p);
        label(context, B(p), "FN-208", "USB-C connector", C_STEEL, "Mixed", 2.2);

        // the cable's other end, as at the goggle, but with the sockets' and the plugs' contacts the other way round: the pack's carry voltage
        // and are the hidden ones
        socketParts(context, id, "z", sock, sz, 1, PANEL, 0, "FN-367", "Battery socket of the pack, 4 female contacts");
        plugParts(context, id, "z", sock, sz, 1, 0, true, "Battery cable, last part");
        socketCap(context, id + "socketcap", "z", sock, z0, -1);
        capRing(context, id + "ringsock", "z", sock, z0, -1);
        p = id + "pwires";
        const way = function(d, z) { return [sock[0] + d * cos(130 * degree), sock[1] + d * sin(130 * degree), z]; };
        cable(context, p, [way(0, sz - 10.75), way(0.4, z0 + 6.6), way(2.4, z0 + 6.4), way(6.0, z0 + 9.4), way(9.4, z0 + 9.4), [36, 5.6, z0 + 8.4], [bx + 30, bt + 1.2, z0 + 6.2], [bx + 24, bt + 1.2, z0 + 6.2], [bx + 21, bt + 0.95, z0 + 7.3]], 1.0);      // past the screw's head to J2
        label(context, B(p), "FN-213", "Battery wires, pack", C_SIL, "Cable", 1.8);
        // plus and minus come down between an inner and an outer cell, on the lid's side; they and the battery's middle go to their pads on board E's rear face
        const pads = [bx - 26, z0 + 15.4, bx - 26, z0 + 4.2, bx - 3.5, z0 + 15.7];         // plus, minus, middle: x and z
        const leads = [["Battery wire, plus", 0.8, [[-24.2, 17.3, cz1], [-24.2, 17.3, cz0 - 1.5], [-38.4, 11.0, pads[1] + 1.6], [-39.0, 4.6, pads[1]], [pads[0], bf - 1.0, pads[1]]]],
            ["Battery wire, minus", 0.8, [[24.2, 17.3, cz1], [24.2, 17.3, cz0 - 1.5], [15.0, 13.0, z0 + 12.5], [-36.5, 13.0, z0 + 8.6], [-40.4, 8.6, z0 + 5.6], [-39.0, 3.8, pads[3]], [pads[2], bf - 1.0, pads[3]]]],
            ["Battery wire, middle", 0.55, [[-15.5, 9.4, cz0 - 0.25], [-15.5, 9.4, cz0 - 1.5], [-13.6, 3.4, z0 + 18.3], [pads[4], bf - 0.8, pads[5]]]]];
        for (var i = 0; i < 3; i += 1)
        {
            p = id + ("lead" ~ i);
            cable(context, p, leads[i][2], leads[i][1]);
            label(context, B(p), "FN-213", leads[i][0], C_SIL, "Cable", 1.8);
        }
        for (var s in [1, -1])
        {
            p = id + ("escr" ~ (s > 0 ? "L" : "R"));
            cylF(context, p + "a" + "h", bx + s * 25, z0 + 9.8, bt, bt + 1.6, 2.0);
            cylF(context, p + "a" + "s", bx + s * 25, z0 + 9.8, bt - 5, bt + 0.01, 0.78);
            finish(context, p);
            shop(context, B(p), "FN-324", "Screw M2 x 5, pan head", C_STEEL, 0.17);
        }
        for (var i = 0; i < size(ears); i += 1)
        {
            p = id + ("scr" ~ i);
            cylF(context, p + "a" + "h", ears[i][0], ears[i][1], split + 2.4, split + 4.0, 2.0);
            cylF(context, p + "a" + "s", ears[i][0], ears[i][1], split - 5.6, split + 2.41, 0.78);
            finish(context, p);
            shop(context, B(p), "FN-333", "Screw M2 x 8, pan head", C_STEEL, 0.22);
        }
        opMateConnector(context, id + "helmet", { "owner" : B(id + "tray"), "coordSystem" : coordSystem(P(0, 0, 0), vector(1, 0, 0), vector(0, 0, 1)) });
    }, { draw : PodDraw.ALL });

// ================================================================ a board from KiCad: everything in the studio becomes one closed part
annotation { "Feature Type Name" : "KiCad board" }
export const kicadBoard = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Part number" }
        definition.partNo is string;
        annotation { "Name" : "Name" }
        definition.title is string;
    }
    {
        const all = qBodyType(qEverything(EntityType.BODY), BodyType.SOLID);
        setProperty(context, { "entities" : all, "propertyType" : PropertyType.MATERIAL, "value" : material("Components, average", 3.0 * gram / centimeter ^ 3) });
        setProperty(context, { "entities" : qLargest(all), "propertyType" : PropertyType.MATERIAL, "value" : material("FR4", FR4 * gram / centimeter ^ 3) });
        // KiCad's file colours the board face by face
        setProperty(context, { "entities" : qOwnedByBody(qLargest(all), EntityType.FACE), "propertyType" : PropertyType.APPEARANCE, "value" : color(C_PCB[0], C_PCB[1], C_PCB[2]) });
        opCreateCompositePart(context, id + "one", { "bodies" : all, "closed" : true });
        const board = qCreatedBy(id + "one", EntityType.BODY);
        setProperty(context, { "entities" : board, "propertyType" : PropertyType.NAME, "value" : definition.title });
        setProperty(context, { "entities" : board, "propertyType" : PropertyType.PART_NUMBER, "value" : definition.partNo });
        const s = SHOP[definition.partNo];
        if (s != undefined)
        {
            setProperty(context, { "entities" : board, "propertyType" : PropertyType.VENDOR, "value" : s[0] });
            setProperty(context, { "entities" : board, "propertyType" : PropertyType.DESCRIPTION, "value" : s[1] });
        }
    });

// ================================================================ the helmet, the head and the mount: meshes brought in by worn.py
annotation { "Feature Type Name" : "Hinge of the helmet mount" }
export const mountHinge = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Ahead of the eyes" }
        isLength(definition.ahead, LENGTH_BOUNDS);
        annotation { "Name" : "Above the eyes" }
        isLength(definition.above, LENGTH_BOUNDS);
        annotation { "Name" : "Battery pack behind the eyes" }
        isLength(definition.packBehind, LENGTH_BOUNDS);
        annotation { "Name" : "Battery pack above the eyes" }
        isLength(definition.packAbove, LENGTH_BOUNDS);
    }
    {
        const one = qNthElement(qBodyType(qEverything(EntityType.BODY), BodyType.SOLID), 0);
        opMateConnector(context, id + "eyes", { "owner" : one, "coordSystem" : coordSystem(P(0, 0, 0), vector(1, 0, 0), vector(0, 0, 1)) });
        opMateConnector(context, id + "hinge", { "owner" : one, "coordSystem" : coordSystem(vector(0 * mm, -definition.ahead, definition.above), vector(0, -1, 0), vector(-1, 0, 0)) });
        opMateConnector(context, id + "pack", { "owner" : one, "coordSystem" : coordSystem(vector(0 * mm, definition.packBehind, definition.packAbove), vector(-1, 0, 0), vector(0, 0, 1)) });
    });

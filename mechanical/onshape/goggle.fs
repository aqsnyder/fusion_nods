FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Fusion goggle, wide layout: the parts to make, with the bought parts and boards they hold.
// Four features, one per part studio: Display pod, Camera module, Sensor head, Battery pack. Pushed by model.py, which
// also writes the lens prescription (LENS) and the shopping data (SHOP) into this file from the repository.
// The stack-up comes from the "Layout variables" tab, everything else is a constant here.
//
// Frame (as in layout.py): origin midway between the pupils, +X the wearer's left, +Z up, "f" = millimetres ahead of
// the eyes = -Y. The display pod and the camera module are drawn on their own axis (x = 0) and serve both sides.
// Threads are drawn plain: tapped holes at the tap drill, screws at the thread's root, so a clash check stays clean.

export enum PodDraw { annotation { "Name" : "Everything" } ALL, annotation { "Name" : "Made parts only" } MADE }

const mm = millimeter;
const AL = 2.70;      // 6061-T6, g/cm3
const PA = 1.01;      // MJF PA12
const FR4 = 1.90;
const SIL = 1.15;     // silicone, 50 to 60 shore A
const GLASS = 3.0;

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

// name, number, colour, material, and from SHOP: [maker, maker's number, where to buy, price and date]
function label(context is Context, q is Query, partNo is string, name is string, colour is array, mat is string, density)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.PART_NUMBER, "value" : partNo });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : color(colour[0], colour[1], colour[2], colour[3]) });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.MATERIAL, "value" : material(mat, density * gram / centimeter ^ 3) });
    const s = SHOP[partNo];
    if (s == undefined)
        return;
    const slots = [PropertyType.VENDOR, PropertyType.TITLE_1, PropertyType.TITLE_2, PropertyType.TITLE_3];
    for (var i = 0; i < 4; i += 1)
        if (s[i] != "")
            setProperty(context, { "entities" : q, "propertyType" : slots[i], "value" : s[i] });
}

// a bought part: the density is whatever gives its catalogue mass
function shop(context is Context, q is Query, partNo is string, name is string, colour is array, grams)
{
    const v = evVolume(context, { "entities" : q });
    label(context, q, partNo, name, colour, "As bought", grams / (v / centimeter ^ 3));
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
        const b = evBox3d(context, { "topology" : e, "tight" : true });
        if (b.minCorner[k] < (lo - 0.01) * mm || b.maxCorner[k] > (hi + 0.01) * mm)
            continue;
        if (evEdgeConvexity(context, { "edge" : e }) != EdgeConvexityType.CONCAVE)
            continue;
        n += 1;
        opFillet(context, id + ("e" ~ n), { "entities" : e, "radius" : r * mm });
    }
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

function rim(s is array) returns number { return s[0] + sagAt(s, s[6]); }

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
        skLineSegment(sk, k[0] ~ "r", { "start" : S(rim(s), s[6]), "end" : S(rim(s), R) });
    }
    skLineSegment(sk, "axis", { "start" : S(a[0], 0), "end" : S(b[0], 0) });
    skLineSegment(sk, "edge", { "start" : S(rim(a), R), "end" : S(rim(b), R) });
    skSolve(sk);
    opRevolve(context, id + "a", { "entities" : qSketchRegion(id + "sk"), "axis" : line(P(0, 0, 0), vector(0, -1, 0)), "angleForward" : 2 * PI * radian });
    opDeleteBodies(context, id + "del", { "entities" : qCreatedBy(id + "sk", EntityType.BODY) });
}

// a flat cable folded in the f-z plane: runs = [[f, z from, z to], ...], joined by half-turn bends; t = thickness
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
            const o = r[0] - side * up * t / 2;
            skLineSegment(sk, "l" ~ side ~ "n" ~ i, { "start" : S(o, r[1]), "end" : S(o, r[2]) });
            if (i < n - 1)
            {
                const q = runs[i + 1][0];
                const o2 = q + side * up * t / 2;
                const rad = abs(q - r[0]) / 2 + side * up * (q > r[0] ? 1 : -1) * t / 2;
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
const POD = [18.3, -16.7, 14.3];                    // half width, bottom and top of the box around the screen
const PODSCR = [[15.2, 11.1], [-15.2, 11.1], [15.2, -13.4], [-15.2, -13.4]];

// carrier and board D share this outline, less their own notches; the carrier also has posts, up to f = post
function podPlate(context is Context, id is Id, f0, f1, post)
{
    rbox(context, id + "a" + "p", -16.7, 16.7, f0, f1, -15.1, 12.7, 2.2, "f");
    if (post > f1)
        for (var i = 0; i < 4; i += 1)
            cylF(context, id + "a" + ("s" ~ i), PODSCR[i][0], PODSCR[i][1], f1 - 0.1, post, 1.4);
    for (var i = 0; i < 4; i += 1)
        cylF(context, id + "c" + ("h" ~ i), PODSCR[i][0], PODSCR[i][1], f0 - 1, max(f1, post) + 1, 0.85);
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
        const e2 = rim(LENS[2]);                    // where the front pair sits in the cell
        const e3 = rim(LENS[3]);                    // where the field lens sits
        const thr = e2 + 3.2;                       // start of the focus thread
        const ce = 37.0;                            // forward end of the cell at mid focus

        // ---- FN-101 pod body
        var p = id + "body";
        cylF(context, p + "a" + "collar", 0, 0, thr - 1, seat - 2.4, 20.0);
        rbox(context, p + "a" + "box", -POD[0], POD[0], seat - 4.7, cv, POD[1], POD[2], 3, "f");
        rbox(context, p + "a" + "lug1", -9, 9, p1[0] - 3.1, p1[0] + 3.1, 14, p1[1] + 3.1, 1.5, "x");
        rbox(context, p + "a" + "lug2", -9, 9, p2[0] - 2.9, p2[0] + 2.9, 12, p2[1] + 2.1, 1.2, "x");
        cylF(context, p + "a" + "drag", 0, p1[1], p1[0] - 5.1, p1[0], 2.5);
        cylF(context, p + "c" + "bore", 0, 0, thr - 2, seat + 0.01, 17.6);              // M36 x 0.75 - 6H, minor diameter
        cylF(context, p + "c" + "lead", 0, 0, thr - 2, thr + 1, 18.65);
        rbox(context, p + "c" + "cav", -16.9, 16.9, seat, cv + 1, -15.3, 12.9, 2.5, "f");
        cylX(context, p + "c" + "pin1", p1[0], p1[1], -10, 10, 1.53);
        cylX(context, p + "c" + "pin2", p2[0], p2[1], -10, 10, 1.505);
        rbox(context, p + "c" + "relief1", -4.5, 4.5, p1[0] - 1.8, p1[0] + 6, p1[1] - 1.8, p1[1] + 4, 1.5, "z");
        cylF(context, p + "c" + "dragt", 0, p1[1], p1[0] - 6, p1[0], 1.03);             // M2.5 set screw with a nylon tip
        cylX(context, p + "c" + "cable", df - 0.2, -1, -19, 19, 2.2);                 // cable notch, closed by the cover
        block(context, p + "c" + "cableb", -19, 19, df - 0.2, cv + 1, -3.2, 1.2);
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("t" ~ i), PODSCR[i][0], PODSCR[i][1], seat - 4.1, seat + 1, 0.625);      // M1.6
        finish(context, p);
        label(context, B(p), "FN-101", "Pod body", C_AL, "Aluminium 6061-T6", AL);

        // ---- FN-102 pod cover
        p = id + "cover";
        rbox(context, p + "a" + "p", -POD[0], POD[0], cv, fr, POD[1], POD[2], 3, "f");
        for (var i = 0; i < 4; i += 1)              // bosses that clamp board D
            cylF(context, p + "a" + ("s" ~ i), PODSCR[i][0], PODSCR[i][1], df, cv + 0.1, 1.4);
        for (var i = 0; i < 4; i += 1)
        {
            cylF(context, p + "c" + ("h" ~ i), PODSCR[i][0], PODSCR[i][1], df - 1, fr + 1, 0.85);
            cylF(context, p + "c" + ("b" ~ i), PODSCR[i][0], PODSCR[i][1], fr - 0.7, fr + 1, 1.55);
        }
        finish(context, p);
        label(context, B(p), "FN-102", "Pod cover", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-103 lens cell: holds the three lenses and screws in the pod for focus, 0.23 mm per dioptre
        p = id + "cell";
        cylF(context, p + "a" + "grip", 0, 0, er - 0.8, e2 + 0.7, 20.6);
        cylF(context, p + "a" + "neck", 0, 0, e2 + 0.6, thr, 18.4);
        cylF(context, p + "a" + "thread", 0, 0, thr - 0.1, ce, 17.55);
        cylF(context, p + "c" + "pair", 0, 0, er - 1, e2, 18.95);
        fCone(context, p + "c" + "cone", { "bottomCenter" : P(0, e2 - 0.01, 0), "topCenter" : P(0, e3 + 0.01, 0), "bottomRadius" : 17.65 * mm, "topRadius" : 15.5 * mm });
        cylF(context, p + "c" + "field", 0, 0, e3, ce + 1, 16.15);
        for (var i = 0; i < 30; i += 1)
            cylF(context, p + "c" + ("k" ~ i), 21.1 * cos(i * 12 * degree), 21.1 * sin(i * 12 * degree), er + 5.5, e2 + 1, 1.0);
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

        // ---- FN-107 retaining ring behind the field lens
        p = id + "ring";
        cylF(context, p + "a" + "r", 0, 0, rim(LENS[4]) + 0.02, ce, 16.1);
        cylF(context, p + "c" + "b", 0, 0, rim(LENS[4]) - 1, ce + 1, 14.5);
        finish(context, p);
        label(context, B(p), "FN-107", "Field lens retaining ring", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-105 eyecup, turns with the cell
        p = id + "cup";
        cylF(context, p + "a" + "sleeve", 0, 0, er - 0.9, er + 5, 21.9);
        cylF(context, p + "a" + "cup", 0, 0, er - 11, er - 0.8, 22.6);
        cylF(context, p + "c" + "s", 0, 0, er - 0.85, er + 6, 20.65);
        cylF(context, p + "c" + "lip", 0, 0, er - 2, er, 18.75);
        cylF(context, p + "c" + "v", 0, 0, er - 9, er - 1.6, 21.2);
        cylF(context, p + "c" + "o", 0, 0, er - 12, er - 8, 19.0);
        finish(context, p);
        label(context, B(p), "FN-105", "Eyecup", C_SIL, "Silicone 50A", SIL);

        // ---- FN-106 display carrier: the panel is bonded to it, its tail folds under the lower edge
        p = id + "carrier";
        podPlate(context, p, seat, seat + 1, dr);
        rbox(context, p + "c" + "tail", -10.8, 10.8, seat - 1, seat + 2, -18, -12.7, 1.0, "f");
        finish(context, p);
        label(context, B(p), "FN-106", "Display carrier", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
            return;

        // ---- FN-302 screen and its tail. Outline from the seller's page; the tail is 64 mm long, folded behind the carrier
        p = id + "panel";
        block(context, p + "a" + "p", -10.545, 10.545, pf, seat, -12.1, 10.5);
        shop(context, B(p), "FN-302", "Screen, 1.03 inch micro-OLED 2560 x 2560", C_CHIP, 2);
        p = id + "active";
        block(context, p + "a" + "p", -9.216, 9.216, pf - 0.04, pf - 0.005, -9.216, 9.216);
        label(context, B(p), "FN-302", "Screen, lit area", [0.15, 0.55, 0.95, 1], "None", 0.01);
        p = id + "tail";
        folded(context, p, -10.2, 10.2, [[seat - 0.2, -12.12, -13.4], [seat + 1.45, -13.4, 0.4], [seat + 3.05, 0.4, -11.0], [seat + 4.65, -11.0, 9.4], [df + 0.75, 9.4, 4.05]], 0.12);
        label(context, B(p), "FN-302", "Screen tail", C_FLEX, "Polyimide flex", 1.9);

        // ---- FN-202 board D
        p = id + "bd";
        podPlate(context, p, dr, df, 0);
        rbox(context, p + "c" + "tail", -10.9, 10.9, dr - 1, df + 1, 9.0, 16, 1.0, "f");
        for (var s in [1, -1])
            rbox(context, p + "c" + ("cable" ~ s), s > 0 ? 13.7 : -20, s > 0 ? 20 : -13.7, dr - 1, df + 1, -5, 3, 1.0, "f");
        finish(context, p);
        label(context, B(p), "FN-202", "Board D, display", C_PCB, "FR4", FR4);
        p = id + "dparts";
        const dp = [["Screen connector, 81 way 0.2 mm", 0, 2.0, 21, 4.0, 1.1, 1], ["Pod cable connector", 0, -4.6, 19, 3.4, 1.0, 1], ["Screen supply converter", -4, -9.5, 3, 3, 0.8, 0],
                ["Supply inductor", 0.5, -9.6, 2.5, 2.0, 1.0, 0], ["Supply inductor", 4.5, -9.6, 2.5, 2.0, 1.0, 0]];
        for (var i = 0; i < size(dp); i += 1)
        {
            const c = dp[i];
            block(context, p + "a" + ("u" ~ i), c[1] - c[3] / 2, c[1] + c[3] / 2, df, df + c[5], c[2] - c[4] / 2, c[2] + c[4] / 2);
            label(context, B(p + "a" + ("u" ~ i)), "FN-202", c[0], c[6] == 1 ? C_CONN : C_CHIP, "Mixed", 2.0);
        }

        // ---- hardware: one set of screws holds carrier, board and cover together, against the posts
        for (var i = 0; i < 4; i += 1)
        {
            const s = PODSCR[i];
            p = id + ("scr" ~ i);
            cylF(context, p + "a" + "h", s[0], s[1], fr - 0.7, fr, 1.5);
            cylF(context, p + "a" + "s", s[0], s[1], fr - 12.7, fr - 0.69, 0.6);
            finish(context, p);
            shop(context, B(p), "FN-321", "Screw M1.6 x 12, low head", C_STEEL, 0.2);
        }
        p = id + "drag";
        cylF(context, p + "a" + "s", 0, p1[1], p1[0] - 4.9, p1[0] - 1.55, 1.0);
        cylF(context, p + "c" + "hex", 0, p1[1], p1[0] - 5, p1[0] - 3.7, 0.6);
        finish(context, p);
        shop(context, B(p), "FN-326", "Drag screw M2.5 x 3, nylon tip", C_STEEL, 0.1);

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

        // ---- FN-121 camera cell: sensor board on its rear face, lens thread, O-ring; aligned on the bench as one unit
        var p = id + "cell";
        rbox(context, p + "a" + "rear", -h, h, bf, bf + 4.0, -h, h, 2.6, "f");
        cylF(context, p + "a" + "tube", 0, 0, bf + 3.9, fw, 10.7);
        rbox(context, p + "a" + "front", -h, h, sh - 3.2, sh, -h, h, 2.6, "f");
        rbox(context, p + "c" + "sensor", -10.3, 10.3, bf - 1, bf + 2.6, -8.7, 8.7, 1, "f");
        cylF(context, p + "c" + "trap", 0, 0, bf + 2.5, back + 0.1, 7.4);
        cylF(context, p + "c" + "thread", 0, 0, back - 0.6, back + 8.1, 7.73);          // M16 x 0.5 - 6H, minor diameter
        cylF(context, p + "c" + "head", 0, 0, back + 8.0, fw + 1, 9.1);
        cylF(context, p + "c" + "oring", 0, 0, fw - 4.4, fw - 2.9, 9.85);
        for (var i = 0; i < 4; i += 1)
        {
            cylF(context, p + "c" + ("t" ~ i), 10.2 * CORNERS[i][0], 10.2 * CORNERS[i][1], bf - 1, bf + 3.4, 0.625);          // M1.6
            cylF(context, p + "c" + ("f" ~ i), 9.9 * CORNERS[i][0], 9.9 * CORNERS[i][1], sh - 3.0, sh + 1, 0.8);               // M2
        }
        finish(context, p);
        label(context, B(p), "FN-121", "Camera cell", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-122 focus ring, clamped on the lens
        p = id + "focus";
        cylF(context, p + "a" + "o", 0, 0, fw + 0.6, tip + 0.8, 11.6);
        cylF(context, p + "c" + "b", 0, 0, fw, tip + 2, 9.03);
        for (var i = 0; i < 24; i += 1)
            cylF(context, p + "c" + ("k" ~ i), 12.0 * cos(i * 15 * degree), 12.0 * sin(i * 15 * degree), fw + 1.4, tip + 2, 0.8);
        cylX(context, p + "c" + "g", (fw + tip) / 2 + 0.6, 0, 8, 13, 0.8);              // M2 grub screw
        finish(context, p);
        label(context, B(p), "FN-122", "Focus ring", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
            return;

        // ---- FN-201 board B
        p = id + "bb";
        rbox(context, p + "a" + "p", -h, h, br, bf, -h, h, 2.6, "f");
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("h" ~ i), 10.2 * CORNERS[i][0], 10.2 * CORNERS[i][1], br - 1, bf + 1, 0.85);
        finish(context, p);
        label(context, B(p), "FN-201", "Board B, low-light sensor", C_PCB, "FR4", FR4);
        p = id + "sensor";
        block(context, p + "a" + "ic", -10, 10, bf, bf + 1.4, -8.4, 8.4);
        shop(context, B(p), "FN-301", "Image sensor IMX585-AAMJ1", C_CHIP, 1.6);
        p = id + "sglass";
        block(context, p + "a" + "g", -8.6, 8.6, bf + 1.41, bf + 2.0, -7, 7);
        label(context, B(p), "FN-301", "Image sensor, cover glass", C_GLASS, "Glass", 2.5);
        p = id + "bparts";
        const bp = [["Camera flex connector", 0, -7.4, 17, 3.6, 1.0, 1], ["Sensor regulator", -6, 4, 2.0, 2.0, 0.8, 0], ["Sensor regulator", 0, 4, 2.0, 2.0, 0.8, 0],
                ["Sensor regulator", 6, 4, 2.0, 2.0, 0.8, 0], ["Oscillator", 7, -1, 2.5, 2.0, 0.8, 0]];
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

        p = id + "oring";
        cylF(context, p + "a" + "o", 0, 0, fw - 4.3, fw - 3.0, 9.82);
        cylF(context, p + "c" + "i", 0, 0, fw - 5, fw - 2, 9.02);
        finish(context, p);
        shop(context, B(p), "FN-318", "O-ring 18 x 1", C_SIL, 0.07);
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("bscr" ~ i);
            screwF(context, p, 10.2 * CORNERS[i][0], 10.2 * CORNERS[i][1], br, 4, 1.4, 0.8, 0.6);
            shop(context, B(p), "FN-332", "Screw M1.6 x 4, low head", C_STEEL, 0.09);
        }
        opMateConnector(context, id + "seat", { "owner" : B(id + "cell"),
                    "coordSystem" : coordSystem(P(0, sh, 0), vector(1, 0, 0), vector(0, 0, 1)) });
    }, { draw : PodDraw.ALL });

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
        const cz = V(context, "cam_z");
        const tz = V(context, "th_z");
        const f0 = V(context, "rear");              // outer face of the rear cover
        const fb = f0 + 1.2;                        // rear face of the housing
        const fw = V(context, "front");             // outer face of the front wall
        const fc = V(context, "chin_front");
        const zb = V(context, "base_z");            // underside of the housing above the pods = ceiling over board A
        const zt = V(context, "top_z");
        const zc = V(context, "chin_z");            // outer face of the bottom cover
        const zg = zc + 1.2;                        // its inner face
        const mz = V(context, "main_z");            // underside of board A
        const nk = V(context, "boson_rear");
        const p1 = [V(context, "pin1_f"), V(context, "pin1_z")];
        const p2 = [V(context, "pin2_f"), V(context, "pin2_z")];
        const shoe = V(context, "shoe_centre");
        const sp = V(context, "shoe_pitch") / 2;
        const X = 44.5;                             // half width of the upper housing
        const XC = 48;                              // half width of the chin
        const fr = 50.6;                            // rear face of the chin
        const bay = 11.9;                           // half size of a camera bay
        const covScr = [[43.2, zt - 1.3], [-43.2, zt - 1.3], [43.2, zb + 1.3], [-43.2, zb + 1.3], [16.5, zt - 3.4], [-16.5, zt - 3.4], [14.9, 29.4], [-14.9, 29.4]];
        const chinScr = [[44.4, fr + 3.7], [-44.4, fr + 3.7], [44.4, fc - 3.7], [-44.4, fc - 3.7]];         // bottom cover to housing
        const midScr = [[19.4, 57.0], [-19.4, 57.0], [19.4, 76.2], [-19.4, 76.2]];                      // through board A as well
        const mainScr = [[24.5, 72.2], [-42.8, 68]];                                                        // hold board A on their own
        const gland = [61.2, 17.0];                 // battery cable
        const s0 = 43.4;                            // button cover, rear and front end
        const s1 = 71.8;
        const y0 = X + 2.4;                         // board F, inner face
        const y1 = X + 7.3;                         // outer face of the button cover
        const keys = [[50.7, zt - 9.9], [62.7, zt - 9.9], [56.7, zb + 8.4]];
        const sideScr = [[46.4, zb + 5.2], [46.4, zt - 4.0], [68.8, zt - 4.0], [68.8, zb + 13.0]];
        const flood = [cx, 17.4];                  // on the chin's front face, so nothing shades the beam
        const spot = [15.3, 42.4];

        // ---- FN-111 sensor housing: one piece holds both cameras, the thermal core, the eye-spacing pins and the mount
        var p = id + "body";
        rbox(context, p + "a" + "up", -X, X, fb, fw, zb, zt, 1.2, "f");
        rbox(context, p + "a" + "chin", -XC, XC, fr, fc, zg, zb + 2.1, 4, "z");
        for (var s in [1, -1])
        {
            const n = s > 0 ? "L" : "R";
            block(context, p + "a" + ("ear" ~ n), s > 0 ? X - 1.5 : -50.4, s > 0 ? 50.4 : -X + 1.5, fb, fr + 1, zb, zb + 2.1);
            rbox(context, p + "a" + ("in1" ~ n), s > 0 ? 12.6 : -17.4, s > 0 ? 17.4 : -12.6, p1[0] - 3.2, fb + 1, zb - 0.1, zb + 6, 1.5, "x");
            rbox(context, p + "a" + ("out1" ~ n), s > 0 ? 46.6 : -50.4, s > 0 ? 50.4 : -46.6, p1[0] - 3.2, fb + 2, zb - 0.1, zb + 6, 1.5, "x");
            rbox(context, p + "a" + ("in2" ~ n), s > 0 ? 12.6 : -17.4, s > 0 ? 17.4 : -12.6, p2[0] - 2.8, p2[0] + 2.9, p2[1] - 2.5, zb + 2, 1.0, "x");
            rbox(context, p + "a" + ("out2" ~ n), s > 0 ? 46.6 : -50.4, s > 0 ? 50.4 : -46.6, p2[0] - 2.8, p2[0] + 2.9, p2[1] - 2.5, zb + 2, 1.0, "x");
        }
        cylF(context, p + "a" + "nose", 0, tz, fw - 0.1, fw + 6, 12.5);
        for (var s in [1, -1])
        {
            const n = s > 0 ? "L" : "R";
            // camera bay from the rear, with a channel for its flex, a window down to board A and a bore for the cell
            rbox(context, p + "c" + ("bay" ~ n), s * cx - bay, s * cx + bay, fb - 1, fw - 2, cz - bay, cz + bay, 2.5, "f");
            rbox(context, p + "c" + ("chan" ~ n), s * cx - 9.4, s * cx + 9.4, fb - 1, 56, cz - bay - 1.0, cz - bay + 3, 1.5, "f");
            rbox(context, p + "c" + ("win" ~ n), s * cx - 8.8, s * cx + 8.8, fr + 1.5, 56, zb - 1, cz - bay + 0.5, 1.5, "z");
            cylF(context, p + "c" + ("bore" ~ n), s * cx, cz, fw - 3, fw + 1, 10.72);
            for (var i = 0; i < 4; i += 1)
            {
                cylF(context, p + "c" + ("cs" ~ n ~ i), s * cx + 9.9 * CORNERS[i][0], cz + 9.9 * CORNERS[i][1], fw - 3, fw + 1, 1.1);
                cylF(context, p + "c" + ("ch" ~ n ~ i), s * cx + 9.9 * CORNERS[i][0], cz + 9.9 * CORNERS[i][1], fw - 1.0, fw + 1, 2.0);
            }
            // weight relief in the web between camera and thermal core, from the rear; the left one also takes the spot light's wires
            rbox(context, p + "c" + ("lite" ~ n), s > 0 ? 12.2 : -17.6, s > 0 ? 17.6 : -12.2, fb - 1, 64, zb + 11, zb + 21, 2.5, "f");
            // eye-spacing pins, reamed through both lugs in one setup
            cylX(context, p + "c" + ("p1" ~ n), p1[0], p1[1], s > 0 ? 12.0 : -51, s > 0 ? 51 : -12.0, 1.505);
            cylX(context, p + "c" + ("p2" ~ n), p2[0], p2[1], s > 0 ? 12.0 : -51, s > 0 ? 51 : -12.0, 1.505);
            cylF(context, p + "c" + ("hh" ~ n), s * 10.4, zb - 4.0, fr - 1, fr + 2, 2.2);         // pod cable notch, closed by the bottom cover
            block(context, p + "c" + ("hb" ~ n), s * 10.4 - 2.2, s * 10.4 + 2.2, fr - 1, fr + 2, zg - 1, zb - 4.0);
        }
        rbox(context, p + "c" + "core", -10.6, 10.6, fb - 1, nk + 11, tz - 10.6, tz + 10.6, 1.5, "f");
        for (var i = 0; i < 4; i += 1)                                                            // corner relief for the square core
            cylF(context, p + "c" + ("rel" ~ i), 9.6 * CORNERS[i][0], tz + 10.1 * CORNERS[i][1], fb - 1, nk + 11, 1.5);
        rbox(context, p + "c" + "chan", -7.2, 7.2, fb - 1, 55.5, tz - 11.5, tz - 8, 1.5, "f");
        rbox(context, p + "c" + "win", -7.2, 7.2, fr + 1.5, 55.5, zb - 1, tz - 10, 1.5, "z");
        cylF(context, p + "c" + "barrel", 0, tz, nk + 10, fw - 2, 10.55);
        cylF(context, p + "c" + "tbore", 0, tz, fw - 3, fw + 7, 10.2);
        cylF(context, p + "c" + "oring", 0, tz, fw + 2.4, fw + 4.4, 11.3);
        rbox(context, p + "c" + "main", -XC + 1.5, XC - 1.5, fr + 1.5, fc - 1.5, zg - 1, zb, 3, "z");
        cylF(context, p + "c" + "spot", spot[0], spot[1], fw - 2.1, fw + 1, 3.25);
        cylF(context, p + "c" + "spotw", spot[0], spot[1] - 1.5, 63, fw - 2, 1.0);                // spot light's wires, by way of the relief pocket
        cylZ(context, p + "c" + "spotd", 16.4, 61.5, zb - 1, zb + 12, 1.1);                       // and down to board A
        rbox(context, p + "c" + "side", X + 0.4, X + 1.9, 57.0, 70.4, zb - 1, zb + 3, 0.74, "z");  // flat cable and light wires of board F
        cylX(context, p + "c" + "gland", gland[0], gland[1], -XC - 1, -XC + 2, 3.0);              // battery cable, open to the bottom cover
        block(context, p + "c" + "glandb", -XC - 1, -XC + 2, gland[0] - 3.0, gland[0] + 3.0, zg - 1, gland[1]);
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "c" + ("sh" ~ i), sp * CORNERS[i][0], shoe + sp * CORNERS[i][1], zt - 5.5, zt + 1, 1.15);
        for (var i = 0; i < 8; i += 1)
            cylF(context, p + "c" + ("cv" ~ i), covScr[i][0], covScr[i][1], fb - 1, fb + 4, 0.625);
        finish(context, p);
        // screw posts, left standing in the main board's bay and tied to the nearest wall
        const wf = [fr + 1, fc - 1];
        for (var i = 0; i < 4; i += 1)
        {
            const c = chinScr[i];
            const sx = c[0] > 0 ? 1 : -1;
            const front = c[1] > 60;
            cylZ(context, p + "p" + ("cb" ~ i), c[0], c[1], zg, zb + 0.3, 2.2);
            block(context, p + "p" + ("cx" ~ i), c[0], sx * (XC - 1), c[1] - 2.2, c[1] + 2.2, zg, zb + 0.3);
            block(context, p + "p" + ("cf" ~ i), c[0] - 2.2, c[0] + 2.2, front ? c[1] : wf[0], front ? wf[1] : c[1], zg, zb + 0.3);
            const m = midScr[i];
            cylZ(context, p + "p" + ("mb" ~ i), m[0], m[1], mz + 1.6, zb + 0.3, 2.2);
            block(context, p + "p" + ("mf" ~ i), m[0] - 2.2, m[0] + 2.2, i > 1 ? m[1] : wf[0], i > 1 ? wf[1] : m[1], mz + 1.6, zb + 0.3);
        }
        for (var i = 0; i < 2; i += 1)
            cylZ(context, p + "p" + ("bb" ~ i), mainScr[i][0], mainScr[i][1], mz + 1.6, zb + 0.3, 2.2);
        block(context, p + "p" + "bx", -XC + 1, mainScr[1][0], mainScr[1][1] - 2.2, mainScr[1][1] + 2.2, mz + 1.6, zb + 0.3);
        for (var i = 0; i < 4; i += 1)
            cylX(context, p + "p" + ("sb" ~ i), sideScr[i][0], sideScr[i][1], X - 0.3, y0, 1.75);
        for (var s in [1, -1])                                                                    // the flood light boards are bonded to these
            block(context, p + "p" + ("fl" ~ s), s * flood[0] - 4.6, s * flood[0] + 4.6, fc - 3.85, fc - 1.4, zg + 0.1, zb + 0.3);
        join(context, p + "pj", qUnion([B(p + "a"), B(p + "p")]));
        pocketCorners(context, p + "pc", B(p + "a"), "z", zg, zb, 1.5);
        for (var i = 0; i < 4; i += 1)
        {
            cylZ(context, p + "d" + ("cb" ~ i), chinScr[i][0], chinScr[i][1], zg - 1, zg + 5, 0.8);              // M2
            cylZ(context, p + "d" + ("mb" ~ i), midScr[i][0], midScr[i][1], mz + 1, mz + 5.4, 0.8);
            cylX(context, p + "d" + ("sb" ~ i), sideScr[i][0], sideScr[i][1], X - 0.7, X + 3, 0.625);            // M1.6
        }
        for (var i = 0; i < 2; i += 1)
            cylZ(context, p + "d" + ("bb" ~ i), mainScr[i][0], mainScr[i][1], mz + 1, mz + 5.2, 0.8);
        for (var s in [1, -1])
        {
            cylF(context, p + "d" + ("fa" ~ s), s * flood[0], flood[1], fc - 4, fc + 1, 3.0);
            cylF(context, p + "d" + ("fw" ~ s), s * flood[0], flood[1], fc - 0.8, fc + 1, 3.45);
        }
        cut(context, p + "dk", B(p + "a"), B(p + "d"));
        label(context, B(p), "FN-111", "Sensor housing", C_AL, "Aluminium 6061-T6", AL);

        // ---- FN-112 rear cover: two pillars press on the lower half of the core's rear face and take its heat out
        p = id + "rear";
        rbox(context, p + "a" + "p", -X, X, f0, fb, zb, zt, 1.2, "f");
        for (var s in [1, -1])
        {
            const n = s > 0 ? "L" : "R";
            block(context, p + "a" + ("pil" ~ n), s > 0 ? 6.8 : -10.2, s > 0 ? 10.2 : -6.8, fb - 0.1, nk - 0.5, tz - 8.2, tz - 0.4);
        }
        for (var s in [1, -1])
            rbox(context, p + "c" + ("lug" ~ s), s > 0 ? 12.3 : -17.7, s > 0 ? 17.7 : -12.3, f0 - 1, fb + 1, zb - 3, zb + 7.0, 1.5, "f");
        for (var i = 0; i < 8; i += 1)
        {
            cylF(context, p + "c" + ("h" ~ i), covScr[i][0], covScr[i][1], f0 - 1, fb + 1, 0.85);
            cylF(context, p + "c" + ("b" ~ i), covScr[i][0], covScr[i][1], f0 - 1, f0 + 0.6, 1.5);
        }
        finish(context, p);
        label(context, B(p), "FN-112", "Rear cover", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-113 bottom cover, with four bosses that clamp board A against the housing
        p = id + "bottom";
        rbox(context, p + "a" + "p", -XC, XC, fr, fc, zc, zg, 4, "z");
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "a" + ("b" ~ i), midScr[i][0], midScr[i][1], zg - 0.1, mz, 2.2);
        const allScr = concatenateArrays([chinScr, midScr]);
        for (var i = 0; i < 8; i += 1)
        {
            cylZ(context, p + "c" + ("h" ~ i), allScr[i][0], allScr[i][1], zc - 1, mz + 1, 1.1);
            cylZ(context, p + "c" + ("b" ~ i), allScr[i][0], allScr[i][1], zc - 1, zc + 0.8, 1.95);
        }
        finish(context, p);
        label(context, B(p), "FN-113", "Bottom cover", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-118 button cover, on the wearer's left
        p = id + "side";
        rbox(context, p + "a" + "p", X, y1, s0, s1, zb + 2.1, zt, 2, "x");
        rbox(context, p + "c" + "i", X - 1, y1 - 1.2, s0 + 1.2, s1 - 1.2, zb + 1, zt - 1.2, 1.2, "x");
        finish(context, p);
        for (var i = 0; i < 4; i += 1)
        {
            const c = sideScr[i];                   // posts that press on board F, tied to the nearest walls
            cylX(context, p + "l" + ("b" ~ i), c[0], c[1], y0 + 1.0, y1 - 0.5, 2.2);
            block(context, p + "l" + ("f" ~ i), y0 + 1.0, y1 - 0.5, i < 2 ? s0 + 0.5 : c[0], i < 2 ? c[0] : s1 - 0.5, c[1] - 2.2, c[1] + 2.2);
            if (c[1] > zt - 6)
                block(context, p + "l" + ("t" ~ i), y0 + 1.0, y1 - 0.5, c[0] - 2.2, c[0] + 2.2, c[1], zt - 0.5);
        }
        join(context, p + "lj", qUnion([B(p + "a"), B(p + "l")]));
        pocketCorners(context, p + "pc", B(p + "a"), "x", y0, y1 - 1.2, 1.0);
        for (var i = 0; i < 4; i += 1)
        {
            cylX(context, p + "d" + ("h" ~ i), sideScr[i][0], sideScr[i][1], y0, y1 + 1, 0.85);
            cylX(context, p + "d" + ("s" ~ i), sideScr[i][0], sideScr[i][1], y1 - 1.5, y1 + 1, 1.55);
        }
        for (var i = 0; i < 3; i += 1)
            cylX(context, p + "d" + ("k" ~ i), keys[i][0], keys[i][1], y1 - 2, y1 + 1, 4.1);
        cut(context, p + "dk", B(p + "a"), B(p + "d"));
        label(context, B(p), "FN-118", "Button cover", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-116 spot barrel
        p = id + "spotb";
        cylF(context, p + "a" + "shank", spot[0], spot[1], fw - 2.05, fw + 0.1, 3.2);
        cylF(context, p + "a" + "b", spot[0], spot[1], fw, fw + 8.4, 5.5);
        cylF(context, p + "c" + "l", spot[0], spot[1], fw + 1.2, fw + 9, 5.02);
        cylF(context, p + "c" + "w", spot[0], spot[1] - 1.5, fw - 6, fw + 2, 1.0);
        finish(context, p);
        label(context, B(p), "FN-116", "Spot light barrel", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
            return;

        // ---- FN-319 LEDs, their boards, windows and the spot lens
        const leds = [[flood[0], flood[1], fc - 4.85, 0, "Flood light", "L"], [-flood[0], flood[1], fc - 4.85, 0, "Flood light", "R"], [spot[0], spot[1], fw + 1.25, 4.5, "Spot light", "S"]];
        for (var i = 0; i < 3; i += 1)
        {
            const c = leds[i];
            p = id + ("led" ~ c[5]);
            if (c[3] > 0)
                cylF(context, p + "a" + "pcb", c[0], c[1], c[2], c[2] + 1.0, c[3]);
            else
                rbox(context, p + "a" + "pcb", c[0] - 4.5, c[0] + 4.5, c[2], c[2] + 1.0, zg + 0.2, zb - 0.1, 0.5, "f");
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
            cylF(context, p + "a" + "w", s * flood[0], flood[1], fc - 0.8, fc, 3.42);
            shop(context, B(p), "FN-119", "Flood light window", C_GLASS, 0.08);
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
        turned(context, p + "a", 0, tz, [[face - 0.1, face + 24, 9.6], [face + 23.9, nk + 40, 10.0]]);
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
        cylF(context, p + "a" + "o", 0, tz, fw + 2.5, fw + 4.3, 11.28);
        cylF(context, p + "c" + "i", 0, tz, fw + 2, fw + 5, 10.02);
        finish(context, p);
        shop(context, B(p), "FN-315", "O-ring 20 x 1.5", C_SIL, 0.15);

        // ---- FN-205 board C in the goggle: a flex with the core's connector, straight to board A
        p = id + "tflex";
        block(context, p + "a" + "r", -9.4, 9.4, nk - 1.48, nk - 0.82, tz + 2.7, tz + 6.7);
        label(context, B(p + "a" + "r"), "FN-205", "DF40C-80DS receptacle", C_CONN, "LCP", 1.8);
        block(context, p + "b" + "stiff", -9.8, 9.8, nk - 1.95, nk - 1.5, tz + 1.6, tz + 8.4);
        block(context, p + "b" + "down", -6.0, 6.0, nk - 1.65, nk - 1.5, tz - 11.25, tz + 2);
        block(context, p + "b" + "along", -6.0, 6.0, nk - 1.65, 53.6, tz - 11.25, tz - 11.1);
        block(context, p + "b" + "drop", -6.0, 6.0, 53.45, 53.6, mz - 0.75, tz - 11.1);
        block(context, p + "b" + "in", -6.0, 6.0, 53.45, 56.0, mz - 0.75, mz - 0.6);
        join(context, p + "bj", B(p + "b"));
        label(context, B(p + "b"), "FN-205", "Board C, thermal flex", C_FLEX, "Polyimide flex", 1.9);

        // ---- FN-207 camera flexes
        const br = V(context, "b_rear");
        for (var s in [1, -1])
        {
            p = id + ("cflex" ~ (s > 0 ? "L" : "R"));
            const u = s * cx;
            block(context, p + "a" + "down", u - 8, u + 8, br - 0.65, br - 0.5, cz - bay - 0.55, cz - 9.25);
            block(context, p + "a" + "along", u - 8, u + 8, br - 0.65, 53.6, cz - bay - 0.55, cz - bay - 0.4);
            block(context, p + "a" + "drop", u - 8, u + 8, 53.45, 53.6, mz - 0.75, cz - bay - 0.4);
            block(context, p + "a" + "in", u - 8, u + 8, 53.45, 56.0, mz - 0.75, mz - 0.6);
            finish(context, p);
            label(context, B(p), "FN-207", "Camera flex", C_FLEX, "Polyimide flex", 1.9);
        }

        // ---- FN-203 pod cables with their grommets, and plugs for the pods' other notches: drawn for 64 mm eye spacing
        const cf = V(context, "d_rear") + 0.6;      // the pods' notches: ahead of the eyes, and at z = -1
        const cc = V(context, "pod_front") - 1.22;  // up to the pod cover
        for (var s in [1, -1])
        {
            const n = s > 0 ? "L" : "R";
            const e = V(context, "ipd") / 2 - POD[0];
            const o = V(context, "ipd") / 2 + POD[0];
            p = id + ("pcab" ~ n);
            cable(context, p, [[s * (e + 3), cf, -1], [s * (e - 2.8), cf, -1], [s * 10.4, 46.6, 8], [s * 10.4, 47.6, zb - 4.0], [s * 10.4, 53.0, zb - 4.0]], 1.6);
            label(context, B(p), "FN-203", "Pod cable, micro-coax", C_SIL, "Cable", 1.8);
            for (var k in ["grom", "plug"])
            {
                const x0 = k == "grom" ? s * e : s * o;            // outer face of the pod's wall, and the way into the pod
                const inw = k == "grom" ? s : -s;
                p = id + (k ~ n);
                cylX(context, p + "a" + "s", cf, -1, min(x0, x0 + inw * 1.38), max(x0, x0 + inw * 1.38), 2.15);
                block(context, p + "a" + "b", x0, x0 + inw * 1.38, cf, cc, -3.15, 1.15);
                cylX(context, p + "a" + "h", cf, -1, min(x0 - inw * 0.8, x0), max(x0 - inw * 0.8, x0), 2.9);
                if (k == "grom")
                    cylX(context, p + "c" + "h", cf, -1, x0 - 3, x0 + 3, 1.62);
                finish(context, p);
                label(context, B(p), k == "grom" ? "FN-109" : "FN-108", k == "grom" ? "Pod cable grommet" : "Pod plug", C_SIL, "Silicone 50A", SIL);
            }
            p = id + ("cgrom" ~ n);
            cylF(context, p + "a" + "s", s * 10.4, zb - 4.0, fr, fr + 1.48, 2.15);
            block(context, p + "a" + "b", s * 10.4 - 2.15, s * 10.4 + 2.15, fr, fr + 1.48, zg + 0.02, zb - 4.0);
            cylF(context, p + "a" + "h", s * 10.4, zb - 4.0, fr - 0.8, fr, 2.9);
            cylF(context, p + "c" + "h", s * 10.4, zb - 4.0, fr - 2, fr + 3, 1.62);
            finish(context, p);
            label(context, B(p), "FN-109", "Pod cable grommet", C_SIL, "Silicone 50A", SIL);
        }

        // ---- FN-204 board A
        p = id + "ba";
        const af0 = fr + 4.0;
        const af1 = fc - 1.9;
        rbox(context, p + "a" + "mid", -41.7, 41.7, af0, af1, mz, mz + 1.6, 1.5, "z");
        rbox(context, p + "a" + "wide", -46.2, 46.2, gland[0] + 3.7, af1 - 4.5, mz, mz + 1.6, 1.5, "z");
        rbox(context, p + "a" + "left", 30, 46.2, af0 + 2.4, af1 - 4.5, mz, mz + 1.6, 1.5, "z");
        for (var s in [1, -1])
            rbox(context, p + "c" + ("fl" ~ s), s * flood[0] - 5.2, s * flood[0] + 5.2, fc - 5.3, af1 + 3, mz - 1, mz + 3, 1, "z");
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "c" + ("cb" ~ i), midScr[i][0], midScr[i][1], mz - 1, mz + 3, 1.1);
        for (var i = 0; i < 2; i += 1)
            cylZ(context, p + "c" + ("mb" ~ i), mainScr[i][0], mainScr[i][1], mz - 1, mz + 3, 1.1);
        finish(context, p);
        pocketCorners(context, p + "pc", B(p + "a"), "z", mz, mz + 1.6, 1.0);
        label(context, B(p), "FN-204", "Board A, main", C_PCB, "FR4", FR4);
        const t = mz + 1.6;
        const fpga = [-7.7, 64.6];
        // name, x, f, width along x, depth along f, height, 1 = connector
        const top = [["Ti180 FPGA, J484", fpga[0], fpga[1], 18, 18, 2.4, 0], ["LPDDR4 memory", 10.7, 65.0, 10, 14.5, 1.1, 0], ["Microcontroller", 28.5, 64.0, 7, 7, 0.9, 0], ["Motion sensor", 31, 71.5, 3, 2.5, 0.9, 0],
                ["Configuration flash", 11, 75.4, 6, 5, 0.8, 0], ["Battery cable connector", -32, 68, 13, 6, 2.0, 1], ["Board F connector", 37.8, 62.5, 7.4, 15.1, 2.0, 1]];
        const bot = [["Thermal flex connector", 0, 57.8, 14, 3.6, 1.1, 1], ["Camera flex connector", cx, 57.8, 18, 3.6, 1.1, 1], ["Camera flex connector", -cx, 57.8, 18, 3.6, 1.1, 1],
                ["Pod cable connector", 14.6, 62.6, 19, 3.6, 1.0, 1], ["Pod cable connector", -14.6, 62.6, 19, 3.6, 1.0, 1], ["Core rail inductor", -24, 68, 4, 4, 1.5, 0],
                ["Core rail converter", -28.5, 68, 3, 3, 0.9, 0], ["1.8 V rail inductor", 30, 66, 2.5, 2, 1.0, 0], ["3.3 V rail inductor", 34, 66, 2.5, 2, 1.0, 0], ["1.1 V rail inductor", 38, 66, 2.5, 2, 1.0, 0]];
        for (var side in [["top", top, t], ["bot", bot, mz]])
            for (var i = 0; i < size(side[1]); i += 1)
            {
                const c = side[1][i];
                p = id + (side[0] ~ i);
                block(context, p + "a" + "b", c[1] - c[3] / 2, c[1] + c[3] / 2, c[2] - c[4] / 2, c[2] + c[4] / 2, side[2], side[0] == "top" ? side[2] + c[5] : side[2] - c[5]);
                label(context, B(p), "FN-204", c[0], c[6] == 1 ? C_CONN : C_CHIP, "Mixed", 2.2);
            }
        p = id + "pad";
        block(context, p + "a" + "p", fpga[0] - 9, fpga[0] + 9, fpga[1] - 9, fpga[1] + 9, t + 2.4, zb);
        label(context, B(p), "FN-115", "Thermal pad, 0.7 mm", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);

        // ---- FN-206 board F and the buttons
        p = id + "bf";
        rbox(context, p + "a" + "p", y0, y0 + 1.0, s0 + 1.4, s1 - 1.4, zb + 2.8, zt - 1.5, 1.2, "x");
        for (var i = 0; i < 4; i += 1)
            cylX(context, p + "c" + ("h" ~ i), sideScr[i][0], sideScr[i][1], y0 - 1, y0 + 2, 0.85);
        finish(context, p);
        label(context, B(p), "FN-206", "Board F, buttons and light drivers", C_PCB, "FR4", FR4);
        p = id + "bfc";
        block(context, p + "a" + "b", y0 - 2.0, y0, 62.5 - 7.55, 62.5 + 7.55, zb + 3.1, zb + 10.5);
        label(context, B(p), "FN-206", "Board A connector", C_CONN, "Mixed", 1.6);
        p = id + "bff";
        const xs = X + 1.15;                        // middle of the slot
        block(context, p + "a" + "down", xs - 0.1, xs + 0.1, 57.25, 67.75, t + 0.9, zb + 3.08);
        block(context, p + "a" + "in", 41.55, xs + 0.1, 57.25, 67.75, t + 0.9, t + 1.1);
        finish(context, p);
        label(context, B(p), "FN-210", "Side flex, 20 way", C_FLEX, "Polyimide flex", 1.9);
        for (var i = 0; i < 3; i += 1)
        {
            p = id + ("key" ~ i);
            block(context, p + "a" + "sw", y0 + 1.0, y0 + 2.5, keys[i][0] - 2.6, keys[i][0] + 2.6, keys[i][1] - 2.6, keys[i][1] + 2.6);
            label(context, B(p), "FN-206", "Tactile switch", C_CHIP, "Mixed", 2.0);
            p = id + ("cap" ~ i);
            cylX(context, p + "a" + "c", keys[i][0], keys[i][1], y1 - 1.25, y1 + 0.9, 3.9);
            cylX(context, p + "a" + "f", keys[i][0], keys[i][1], y0 + 2.55, y1 - 1.22, 4.9);
            finish(context, p);
            label(context, B(p), "FN-114", "Button cap", C_SIL, "Silicone 50A", SIL);
        }

        // ---- FN-312 mount shoe. Shape approximate: buy it, measure it, then set shoe_pitch
        p = id + "shoe";
        const z0 = zt;
        rbox(context, p + "a" + "base", -16, 16, shoe - 16, shoe + 16, z0, z0 + 2.6, 3, "z");
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "c" + ("h" ~ i), sp * CORNERS[i][0], shoe + sp * CORNERS[i][1], z0 - 1, z0 + 9, 1.45);
        const sk = newSketchOnPlane(context, p + "sk", { "sketchPlane" : plane(P(0, shoe - 14.5, 0), vector(0, -1, 0), vector(1, 0, 0)) });
        skPolyline(sk, "d", { "points" : [vector(-7, z0 + 2.5) * mm, vector(-7, z0 + 3.4) * mm, vector(-10, z0 + 6.4) * mm, vector(-10, z0 + 7.6) * mm,
                        vector(10, z0 + 7.6) * mm, vector(10, z0 + 6.4) * mm, vector(7, z0 + 3.4) * mm, vector(7, z0 + 2.5) * mm, vector(-7, z0 + 2.5) * mm] });
        skSolve(sk);
        opExtrude(context, p + "e" + "dove", { "entities" : qSketchRegion(p + "sk"), "direction" : vector(0, -1, 0),
                    "endBound" : BoundingType.BLIND, "endDepth" : 29 * mm });
        opDeleteBodies(context, p + "del", { "entities" : qCreatedBy(p + "sk", EntityType.BODY) });
        join(context, p + "j", qUnion([B(p + "a"), B(p + "e")]));
        cut(context, p + "k", B(p + "a"), B(p + "c"));
        shop(context, B(p), "FN-312", "Dovetail mount shoe (shape approximate)", [0.16, 0.16, 0.17, 1], 14);

        // ---- hardware
        for (var i = 0; i < 8; i += 1)
        {
            p = id + ("rscr" ~ i);
            screwF(context, p, covScr[i][0], covScr[i][1], f0 + 0.6, 4, 1.4, 0.6, 0.6);
            shop(context, B(p), "FN-332", "Screw M1.6 x 4, low head", C_STEEL, 0.09);
            p = id + ("cscr" ~ i);
            const long = i > 3 ? 8 : 6;             // the four inner ones go through board A
            cylZ(context, p + "a" + "h", allScr[i][0], allScr[i][1], zc, zc + 0.8, 1.85);
            cylZ(context, p + "a" + "s", allScr[i][0], allScr[i][1], zc + 0.79, zc + long, 0.78);
            finish(context, p);
            shop(context, B(p), i > 3 ? "FN-333" : "FN-327", "Screw M2 x " ~ long ~ ", countersunk", C_STEEL, i > 3 ? 0.21 : 0.17);
            p = id + ("fscr" ~ i);
            const c = CORNERS[i % 4];
            const u = (i < 4 ? cx : -cx) + 9.9 * c[0];
            cylF(context, p + "a" + "h", u, cz + 9.9 * c[1], fw - 1.0, fw, 1.9);
            cylF(context, p + "a" + "s", u, cz + 9.9 * c[1], fw - 4.9, fw - 0.99, 0.78);
            finish(context, p);
            shop(context, B(p), "FN-334", "Screw M2 x 5, countersunk", C_STEEL, 0.15);
        }
        for (var i = 0; i < 2; i += 1)
        {
            p = id + ("mscr" ~ i);
            cylZ(context, p + "a" + "h", mainScr[i][0], mainScr[i][1], mz - 1.3, mz, 1.9);
            cylZ(context, p + "a" + "s", mainScr[i][0], mainScr[i][1], mz - 0.01, mz + 5, 0.78);
            finish(context, p);
            shop(context, B(p), "FN-324", "Screw M2 x 5", C_STEEL, 0.17);
        }
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("sscr" ~ i);
            screwZ(context, p, sp * CORNERS[i][0], shoe + sp * CORNERS[i][1], z0 + 2.6, 7.0, 2.6, 1.6, 1.1);
            shop(context, B(p), "FN-329", "Shoe screw (comes with the shoe)", C_STEEL, 0.4);
            p = id + ("bscr" ~ i);
            cylX(context, p + "a" + "h", sideScr[i][0], sideScr[i][1], y1 - 1.5, y1 - 0.7, 1.5);
            cylX(context, p + "a" + "s", sideScr[i][0], sideScr[i][1], y1 - 7.5, y1 - 1.49, 0.6);
            finish(context, p);
            shop(context, B(p), "FN-335", "Screw M1.6 x 6, low head", C_STEEL, 0.11);
        }
        for (var s in [1, -1])
            for (var k = 0; k < 2; k += 1)
            {
                p = id + ("pin" ~ (s > 0 ? "L" : "R") ~ k);
                const q = k == 0 ? p1 : p2;
                cylX(context, p + "a" + "r", q[0], q[1], s > 0 ? 13.05 : -49.05, s > 0 ? 49.05 : -13.05, 1.5);
                shop(context, B(p), "FN-313", "Eye-spacing pin, 3 mm ground", C_STEEL, 2.0);
            }
        p = id + "batt";
        cable(context, p, [[-XC + 3.6, gland[0], gland[1]], [-XC - 5, gland[0], gland[1]], [-XC - 5, 52, 34], [-XC - 5, 46, 52]], 2.4);
        label(context, B(p), "FN-314", "Battery cable, first part", C_SIL, "Cable", 1.8);
        p = id + "boot";                            // a grommet with a groove for the wall; the bottom cover holds it in
        cylX(context, p + "a" + "out", gland[0], gland[1], -XC - 2.4, -XC - 0.02, 4.0);
        cylX(context, p + "a" + "neck", gland[0], gland[1], -XC - 0.1, -XC + 1.6, 2.95);
        block(context, p + "a" + "neckb", -XC - 0.1, -XC + 1.6, gland[0] - 2.95, gland[0] + 2.95, zg + 0.02, gland[1]);
        rbox(context, p + "a" + "in", -XC + 1.55, -XC + 2.8, gland[0] - 3.3, gland[0] + 3.3, zg + 0.02, zb - 0.05, 1.5, "x");
        cylX(context, p + "c" + "b", gland[0], gland[1], -XC - 4, -XC + 4, 2.42);
        finish(context, p);
        label(context, B(p), "FN-117", "Cable strain relief", C_SIL, "Silicone 50A", SIL);

        const at = function(name, x, f, z, xAxis, zAxis)
            {
                opMateConnector(context, id + name, { "owner" : B(id + "body"), "coordSystem" : coordSystem(P(x, f, z), xAxis, zAxis) });
            };
        at("slide", 0, p2[0], p2[1], vector(0, 1, 0), vector(1, 0, 0));
        at("eyes", 0, 0, 0, vector(1, 0, 0), vector(0, 0, 1));
        at("camL", cx, fw - 2, cz, vector(1, 0, 0), vector(0, 0, 1));
        at("camR", -cx, fw - 2, cz, vector(1, 0, 0), vector(0, 0, 1));
    }, { draw : PodDraw.ALL });

// ================================================================ battery pack, about its own origin; f = 0 is the face on the helmet
annotation { "Feature Type Name" : "Battery pack" }
export const batteryPack = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show" }
        definition.draw is PodDraw;
    }
    {
        const hx = 38;
        const z0 = -34;
        const z1 = 33;
        const T = 27;
        const w = 1.8;
        const split = 19;
        const cells = [20, -2];

        // ---- FN-131 tray
        var p = id + "tray";
        rbox(context, p + "a" + "o", -hx, hx, 0, split, z0, z1, 6, "f");
        rbox(context, p + "c" + "i", -hx + w, hx - w, w, split + 1, z0 + w, z1 - w, 4.2, "f");
        finish(context, p);
        for (var x in [-30, -10, 10, 30])       // saddles under the cells
            block(context, p + "l" + ("s" ~ x), x - 1, x + 1, w - 0.5, 8, -12, 30);
        for (var s in [1, -1])
            cylF(context, p + "l" + ("b" ~ s), s * 31.5, z0 + 5, w - 0.5, split, 2.6);
        for (var s in [1, -1])                  // posts for board E
            cylF(context, p + "l" + ("e" ~ s), s * 25, z0 + 9.8, w - 0.5, 9.6, 2.4);
        for (var s in [1, -1])                  // strap loops for the helmet's rear webbing
            block(context, p + "l" + ("loop" ~ s), s > 0 ? hx - 1 : -hx - 5, s > 0 ? hx + 5 : -hx + 1, 0, 3.5, -15, 15);
        join(context, p + "lj", qUnion([B(p + "a"), B(p + "l")]));
        for (var i = 0; i < 2; i += 1)
            cylX(context, p + "d" + ("cell" ~ i), T / 2, cells[i], -hx + w, hx - w, 10.95);
        for (var s in [1, -1])
        {
            cylF(context, p + "d" + ("t" ~ s), s * 31.5, z0 + 5, 6, split + 1, 0.8);
            cylF(context, p + "d" + ("et" ~ s), s * 25, z0 + 9.8, 4, 10, 0.8);
            block(context, p + "d" + ("sl" ~ s), s > 0 ? hx + 0.8 : -hx - 3.2, s > 0 ? hx + 3.2 : -hx - 0.8, -1, 5, -13, 13);
            block(context, p + "d" + ("hook" ~ s), s * 20 - 5.1, s * 20 + 5.1, split - 3.6, split - 1.9, z1 - w - 1, z1 - 0.7);
        }
        rbox(context, p + "d" + "usb", -4.8, 4.8, 10.65, 14.45, z0 - 1, z0 + w + 0.5, 1.5, "z");
        rbox(context, p + "d" + "plug", -6.5, 6.5, 8.8, 16.3, z0 - 1, z0 + 1.0, 2.5, "z");           // so that a plug seats fully
        cylZ(context, p + "d" + "cable", 20, 13.2, z0 - 1, z0 + w + 1, 2.6);
        cut(context, p + "dk", B(p + "a"), B(p + "d"));
        label(context, B(p), "FN-131", "Battery tray", [0.23, 0.24, 0.25, 1], "MJF PA12", PA);

        // ---- FN-132 lid: hooks at the top, two screws at the bottom
        p = id + "lid";
        rbox(context, p + "a" + "o", -hx, hx, split + 0.4, T, z0, z1, 6, "f");
        rbox(context, p + "c" + "i", -hx + w, hx - w, split - 1, T - w, z0 + w, z1 - w, 4.2, "f");
        finish(context, p);
        for (var s in [1, -1])
        {
            block(context, p + "l" + ("arm" ~ s), s * 20 - 5, s * 20 + 5, split - 3.5, split + 3, z1 - w - 1.4, z1 - w - 0.1);
            block(context, p + "l" + ("root" ~ s), s * 20 - 5, s * 20 + 5, split + 0.5, split + 3, z1 - w - 1.4, z1 - w + 0.5);
            block(context, p + "l" + ("tooth" ~ s), s * 20 - 5, s * 20 + 5, split - 3.5, split - 2, z1 - w - 0.2, z1 - 0.9);
            cylF(context, p + "l" + ("b" ~ s), s * 31.5, z0 + 5, split + 0.4, T - 0.5, 3.5);
        }
        join(context, p + "lj", qUnion([B(p + "a"), B(p + "l")]));
        for (var i = 0; i < 2; i += 1)
            cylX(context, p + "d" + ("cell" ~ i), T / 2, cells[i], -hx + w, hx - w, 10.95);
        for (var s in [1, -1])
        {
            cylF(context, p + "d" + ("s" ~ s), s * 31.5, z0 + 5, split - 1, T + 1, 1.1);
            cylF(context, p + "d" + ("h" ~ s), s * 31.5, z0 + 5, T - 1.5, T + 1, 2.1);
        }
        cut(context, p + "dk", B(p + "a"), B(p + "d"));
        label(context, B(p), "FN-132", "Battery lid", [0.30, 0.31, 0.32, 1], "MJF PA12", PA);

        // ---- FN-133 gasket
        p = id + "gasket";
        rbox(context, p + "a" + "o", -hx, hx, split, split + 0.4, z0, z1, 6, "f");
        rbox(context, p + "c" + "i", -hx + w, hx - w, split - 1, split + 1, z0 + w, z1 - w, 4.2, "f");
        finish(context, p);
        label(context, B(p), "FN-133", "Battery gasket", C_SIL, "Silicone 50A", SIL);

        if (definition.draw == PodDraw.MADE)
            return;

        for (var i = 0; i < 2; i += 1)
        {
            p = id + ("cell" ~ i);
            cylX(context, p + "a" + "c", T / 2, cells[i], -35.0, 35.0, 10.775);
            shop(context, B(p), "FN-316", "Cell 21700 INR21700-P50B", C_CELL, 71);
            for (var s in [1, -1])
            {
                p = id + ("tab" ~ i ~ (s > 0 ? "L" : "R"));
                block(context, p + "a" + "t", s > 0 ? 35.02 : -35.2, s > 0 ? 35.2 : -35.02, T / 2 - 4, T / 2 + 4, cells[i] - 6, cells[i] + 6);
                label(context, B(p), "FN-317", "Nickel tab", C_STEEL, "Nickel", 8.9);
            }
        }
        p = id + "be";
        rbox(context, p + "a" + "p", -28, 28, 9.6, 10.8, z0 + 2.2, z0 + 17.4, 1.5, "f");
        for (var s in [1, -1])
            cylF(context, p + "c" + ("h" ~ s), s * 25, z0 + 9.8, 9, 12, 1.1);
        finish(context, p);
        label(context, B(p), "FN-208", "Board E, battery", C_PCB, "FR4", FR4);
        p = id + "bep";
        rbox(context, p + "a" + "usb", -4.47, 4.47, 10.95, 14.15, z0 + 0.8, z0 + 8.15, 1.4, "z");
        block(context, p + "a" + "chg", -14, -10, 10.8, 11.8, z0 + 8, z0 + 12);
        block(context, p + "a" + "ind", -20.5, -15.5, 10.8, 13.8, z0 + 7.5, z0 + 12.5);
        block(context, p + "a" + "prot", 8, 12, 10.8, 11.8, z0 + 9, z0 + 12);
        const names = { "usb" : "USB-C connector", "chg" : "Charger", "ind" : "Charger inductor", "prot" : "Protection and gauge" };
        for (var k in ["usb", "chg", "ind", "prot"])
            label(context, B(p + "a" + k), "FN-208", names[k], k == "usb" ? C_STEEL : C_CHIP, "Mixed", 2.2);
        for (var s in [1, -1])
        {
            p = id + ("escr" ~ (s > 0 ? "L" : "R"));
            cylF(context, p + "a" + "h", s * 25, z0 + 9.8, 10.8, 12.1, 1.9);
            cylF(context, p + "a" + "s", s * 25, z0 + 9.8, 5.8, 10.81, 0.78);
            finish(context, p);
            shop(context, B(p), "FN-324", "Screw M2 x 5", C_STEEL, 0.17);
            p = id + ("scr" ~ (s > 0 ? "L" : "R"));
            cylF(context, p + "a" + "h", s * 31.5, z0 + 5, T - 1.5, T - 0.2, 1.9);
            cylF(context, p + "a" + "s", s * 31.5, z0 + 5, T - 13.5, T - 1.49, 0.78);
            finish(context, p);
            shop(context, B(p), "FN-331", "Screw M2 x 12", C_STEEL, 0.3);
        }
    }, { draw : PodDraw.ALL });

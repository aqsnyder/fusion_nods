FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Fusion goggle: the parts to make, with the bought parts and boards they hold.
// Four features, one per part studio: Eye pod, Bridge, Thermal core, Battery pack. Pushed by model.py.
// The stack-up comes from the "Layout variables" tab, everything else is a constant here.
//
// Frame (as in layout.py): origin midway between the pupils, +X the wearer's left, +Z up, "f" = millimetres ahead of
// the eyes = -Y. The eye pod is drawn on its own optical axis (x = 0) and is the same part for both eyes.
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

function label(context is Context, q is Query, partNo is string, name is string, colour is array, mat is string, density)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.PART_NUMBER, "value" : partNo });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : color(colour[0], colour[1], colour[2], colour[3]) });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.MATERIAL, "value" : material(mat, density * gram / centimeter ^ 3) });
}

// a bought part: the density is whatever gives its catalogue mass
function bought(context is Context, q is Query, partNo is string, name is string, colour is array, maker is string, makerNumber is string, grams)
{
    const v = evVolume(context, { "entities" : q });
    label(context, q, partNo, name, colour, "As bought", grams / (v / centimeter ^ 3));
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.VENDOR, "value" : maker });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.TITLE_1, "value" : makerNumber });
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

// ================================================================ eye pod
annotation { "Feature Type Name" : "Eye pod" }
export const eyePod = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show" }
        definition.draw is PodDraw;
    }
    {
        const h = V(context, "pod") / 2;            // half outside
        const w = V(context, "wall");
        const ci = h - w;                           // half cavity
        const er = V(context, "eye_relief");
        const dp = V(context, "disp_plane");        // emitting plane
        const df = V(context, "d_front");           // forward face of board D
        const br = V(context, "b_rear");            // eye-side face of board B
        const bf = br + 1.2;                        // forward face of board B: the pod's posts stop here
        const fl = V(context, "flange");
        const hb = V(context, "board_bd") / 2;
        const rear = dp - 6;                        // rear edge of the pod body
        const plate = fl - 4.5;                     // inside of the C-mount plate
        const sc = 11.5;                            // board screws
        const dw = 11.9;                            // board dowels, on z = 0
        const rz = V(context, "rod_z");
        const rods = [V(context, "rod_rear"), V(context, "rod_front")];
        const carTop = V(context, "bridge_z") - 0.3;

        // ---- FN-101 pod body: one piece from the lens flange to the eyepiece ring, so sensor and lens cannot move apart
        var p = id + "body";
        rbox(context, p + "a" + "tube", -h, h, rear, fl, -h, h, 3, "f");
        rbox(context, p + "a" + "car", -10, 10, rods[0] - 3.2, rods[1] + 3.3, h - 1, carTop, 1.5, "z");
        rbox(context, p + "c" + "cav", -ci, ci, rear - 1, plate, -ci, ci, 2, "f");
        cylF(context, p + "c" + "mount", 0, 0, plate - 1, fl + 1, 12.25);               // 1"-32 UN-2B, tap drill
        cylF(context, p + "c" + "lead", 0, 0, fl - 0.8, fl + 1, 12.9);                  // thread relief at the flange
        block(context, p + "c" + "flex", -7.8, 7.8, df - 0.3, df + 2.2, ci - 1, h + 1);
        cylX(context, p + "c" + "rod0", rods[0], rz, -11, 11, 1.52);
        cylX(context, p + "c" + "rod1", rods[1], rz, -11, 11, 1.52);
        block(context, p + "c" + "light", -11, 11, rods[0] + 3.2, rods[1] - 3.2, h + 1.2, carTop + 1);
        cylF(context, p + "c" + "lock", 6.5, rz, rods[1], rods[1] + 5, 1.03);           // M2.5 lock screw onto the front rod
        for (var i = 0; i < 4; i += 1)                                                  // M2 screws into the eyepiece ring
        {
            const s = CORNERS[i];
            cylX(context, p + "c" + ("ring" ~ i), rear + 2.2, 8 * s[1], s[0] > 0 ? ci - 1 : -h - 1, s[0] > 0 ? h + 1 : -ci + 1, 1.1);
        }
        finish(context, p);
        // posts and dowel ribs go in after the cavity is cut
        for (var i = 0; i < 4; i += 1)
        {
            const s = CORNERS[i];
            block(context, p + "p" + ("post" ~ i), s[0] > 0 ? 9.3 : -ci - 0.5, s[0] > 0 ? ci + 0.5 : -9.3, bf, plate + 0.5,
                s[1] > 0 ? 9.3 : -ci - 0.5, s[1] > 0 ? ci + 0.5 : -9.3);
        }
        block(context, p + "p" + "rib0", 10.7, ci + 0.5, bf, plate + 0.5, -2, 2);
        block(context, p + "p" + "rib1", -ci - 0.5, -10.7, bf, plate + 0.5, -2, 2);
        join(context, p + "pj", qUnion([B(p + "a"), B(p + "p")]));
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "d" + ("tap" ~ i), sc * CORNERS[i][0], sc * CORNERS[i][1], bf - 0.1, bf + 5, 0.625);    // M1.6
        cylF(context, p + "d" + "dowel0", dw, 0, bf - 0.1, bf + 6, 0.75);
        cylF(context, p + "d" + "dowel1", -dw, 0, bf - 0.1, bf + 6, 0.75);
        cylF(context, p + "d" + "clear", 0, 0, fl - 7, fl - 3.9, 12.9);               // room for the lens's rear barrel
        cut(context, p + "dk", B(p + "a"), B(p + "d"));
        label(context, B(p), "FN-101", "Eye pod body", C_AL, "Aluminium 6061-T6", AL);

        // ---- FN-102 eyepiece ring: closes the pod and carries the focus thread
        p = id + "ring";
        rbox(context, p + "a" + "spig", -ci + 0.1, ci - 0.1, rear - 0.1, rear + 4.2, -ci + 0.1, ci - 0.1, 2, "f");
        rbox(context, p + "a" + "plate", -h, h, rear - 1.5, rear, -h, h, 3, "f");
        cylF(context, p + "a" + "collar", 0, 0, rear - 8, rear - 1, 18.7);
        cylF(context, p + "c" + "thread", 0, 0, rear - 9, rear - 1.5, 16.5);            // M34 x 1, tap drill; stops at the plate, which is narrower
        cylF(context, p + "c" + "bore", 0, 0, rear - 1, rear + 5, 12.5);
        for (var i = 0; i < 4; i += 1)
        {
            const s = CORNERS[i];
            cylX(context, p + "c" + ("tap" ~ i), rear + 2.2, 8 * s[1], s[0] > 0 ? 10 : -ci - 1, s[0] > 0 ? ci + 1 : -10, 0.8);
        }
        finish(context, p);
        label(context, B(p), "FN-102", "Eyepiece ring", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-103 eyepiece cell: screws in the ring for focus, about 1.8 mm of travel for -4 to +2 dioptre
        p = id + "cell";
        const ce = rear - 2.5;                      // forward end of the cell, mid focus
        cylF(context, p + "a" + "thread", 0, 0, rear - 7.6, ce, 16.4);
        cylF(context, p + "a" + "barrel", 0, 0, er - 0.6, rear - 7.5, 16.2);
        cylF(context, p + "a" + "grip", 0, 0, rear - 16.5, rear - 9.6, 18.7);
        cylF(context, p + "c" + "bore", 0, 0, er + 0.6, ce + 1, 14.6);
        cylF(context, p + "c" + "lip", 0, 0, er - 1, er + 1, 13.9);
        for (var i = 0; i < 24; i += 1)
        {
            const a = i * 15 * degree;
            cylF(context, p + "c" + ("k" ~ i), 19.2 * cos(a), 19.2 * sin(a), rear - 17, rear - 9, 1.0);
        }
        finish(context, p);
        label(context, B(p), "FN-103", "Eyepiece cell", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-104 eyepiece optics: glass volume and position only; the prescription comes from a ray trace (Q-21)
        p = id + "optics";
        const glass = [[er + 0.65, 5.0], [er + 6.4, 7.5], [er + 14.6, 5.0]];
        for (var i = 0; i < 3; i += 1)
        {
            cylF(context, p + ("g" ~ i) + "a", 0, 0, glass[i][0], glass[i][0] + glass[i][1], 14.5);
            try silent { opFillet(context, p + ("g" ~ i) + "r", { "entities" : qCreatedBy(p + ("g" ~ i) + "a", EntityType.EDGE), "radius" : 1.2 * mm }); }
            label(context, B(p + ("g" ~ i)), "FN-104", "Eyepiece lens " ~ (i + 1) ~ " (placeholder)", C_GLASS, "Optical glass, mean", GLASS);
        }

        // ---- FN-105 eyecup
        p = id + "cup";
        cylF(context, p + "a" + "sleeve", 0, 0, er - 0.5, er + 7, 17.6);
        cylF(context, p + "a" + "cup", 0, 0, er - 11, er - 0.4, 19.0);
        cylF(context, p + "c" + "s", 0, 0, er - 0.6, er + 8, 16.2);
        cylF(context, p + "c" + "v", 0, 0, er - 9, er - 0.5, 17.6);
        cylF(context, p + "c" + "o", 0, 0, er - 12, er - 8, 15.5);
        finish(context, p);
        label(context, B(p), "FN-105", "Eyecup", C_SIL, "Silicone 50A", SIL);

        // ---- FN-106 display carrier: the panel is bonded to it and it sits on the same two dowels as the sensor board
        p = id + "carrier";
        const ca = dp + 0.775;
        rbox(context, p + "a" + "p", -hb, hb, ca, ca + 1, -hb, hb, 2, "f");
        block(context, p + "c" + "notch", -8.4, 8.4, ca - 1, ca + 2, 8.9, hb + 1);
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("h" ~ i), sc * CORNERS[i][0], sc * CORNERS[i][1], ca - 1, ca + 2, 0.85);
        cylF(context, p + "c" + "d0", dw, 0, ca - 1, ca + 2, 0.75);
        cylF(context, p + "c" + "d1", -dw, 0, ca - 1, ca + 2, 0.75);
        finish(context, p);
        label(context, B(p), "FN-106", "Display carrier", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
            return;

        // ---- FN-201 board B, low-light sensor
        p = id + "bb";
        rbox(context, p + "a" + "p", -hb, hb, br, bf, -hb, hb, 2, "f");
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("h" ~ i), sc * CORNERS[i][0], sc * CORNERS[i][1], br - 1, bf + 1, 0.85);
        cylF(context, p + "c" + "d0", dw, 0, br - 1, bf + 1, 0.75);
        cylF(context, p + "c" + "d1", -dw, 0, br - 1, bf + 1, 0.75);
        finish(context, p);
        label(context, B(p), "FN-201", "Board B, low-light sensor", C_PCB, "FR4", FR4);
        p = id + "sensor";
        block(context, p + "a" + "ic", -10, 10, bf, bf + 1.4, -8.4, 8.4);
        bought(context, B(p), "FN-301", "Image sensor IMX585-AAMJ1", C_CHIP, "Sony", "IMX585-AAMJ1", 1.6);
        p = id + "sglass";
        block(context, p + "a" + "g", -8.6, 8.6, bf + 1.41, bf + 2.0, -7, 7);
        label(context, B(p), "FN-301", "Image sensor cover glass", C_GLASS, "Glass", 2.5);
        p = id + "bparts";
        block(context, p + "a" + "plug", -7.1, 7.1, br - 0.8, br, -4.5, -1.6);
        label(context, B(p), "FN-201", "DF40C-60DP plug", C_CONN, "LCP", 1.8);
        p = id + "bldo";
        block(context, p + "a" + "u0", -9, -6, br - 0.9, br, 3, 6);
        block(context, p + "a" + "u1", -3, 0, br - 0.9, br, 3, 6);
        block(context, p + "a" + "u2", 4, 7.2, br - 1.0, br, 3, 5.5);
        for (var i = 0; i < 3; i += 1)
            label(context, B(p + "a" + ("u" ~ i)), "FN-201", i == 2 ? "Oscillator" : "Sensor regulator", C_CHIP, "Epoxy", 1.9);

        // ---- FN-202 board D, display
        p = id + "bd";
        rbox(context, p + "a" + "p", -hb, hb, df - 0.8, df, -hb, hb, 2, "f");
        for (var i = 0; i < 4; i += 1)
            cylF(context, p + "c" + ("h" ~ i), sc * CORNERS[i][0], sc * CORNERS[i][1], df - 2, df + 1, 0.85);
        cylF(context, p + "c" + "d0", dw, 0, df - 2, df + 1, 0.95);                      // clearance: board D is not located by the dowels
        cylF(context, p + "c" + "d1", -dw, 0, df - 2, df + 1, 0.95);
        finish(context, p);
        label(context, B(p), "FN-202", "Board D, display", C_PCB, "FR4", FR4);
        p = id + "dparts";
        block(context, p + "a" + "recept", -7.4, 7.4, df, br - 0.85, -4.9, -1.2);
        label(context, B(p + "a" + "recept"), "FN-202", "DF40HC(4.0)-60DS receptacle", C_CONN, "LCP", 1.8);
        block(context, p + "a" + "tail", -8.2, 8.2, df, df + 1.1, 7.4, 10.8);
        label(context, B(p + "a" + "tail"), "FN-202", "Pod flex connector", C_CONN, "LCP", 1.8);
        block(context, p + "a" + "ind", -8.5, -5.5, df, df + 1.5, 1, 4);
        label(context, B(p + "a" + "ind"), "FN-202", "10 V boost inductor", C_CHIP, "Ferrite", 4.5);
        block(context, p + "a" + "boost", -4, -1.5, df, df + 0.8, 1.2, 3.7);
        label(context, B(p + "a" + "boost"), "FN-202", "10 V boost converter", C_CHIP, "Epoxy", 1.9);
        block(context, p + "a" + "oled", -10.3, 10.3, ca + 1.45, df - 0.8, -9.8, -6.5);
        label(context, B(p + "a" + "oled"), "FN-202", "Panel connector, 81 way 0.2 mm", C_CONN, "LCP", 1.8);

        // ---- FN-302 display panel and its tail, folded behind the carrier into board D
        p = id + "panel";
        block(context, p + "a" + "p", -10.7215, 10.7215, dp - 0.7, ca, -7.1615, 8.4615);
        bought(context, B(p), "FN-302", "Display panel ECX335SN-6", C_CHIP, "Sony", "ECX335SN-6", 1.25);
        p = id + "active";
        block(context, p + "a" + "p", -5.925, 5.925, dp - 0.74, dp - 0.705, -4.495, 4.495);
        label(context, B(p), "FN-302", "Display window used, 1440 x 1080", [0.15, 0.55, 0.95, 1], "None", 0.01);
        p = id + "tail";
        const rb = 1.16;                            // fold radius to the inside; Sony's minimum is 1.0
        const fb = dp + rb + 0.12;
        block(context, p + "a" + "top", -7.85, 7.85, dp, dp + 0.12, 8.47, 9.32);
        cylX(context, p + "a" + "bend", fb, 9.3, -7.85, 7.85, rb + 0.12);
        cylX(context, p + "c" + "in", fb, 9.3, -8, 8, rb);
        block(context, p + "c" + "half", -8, 8, fb - 2, fb + 2, 7, 9.3);
        // the lower half of the bend is cut away before the straight runs are added
        cut(context, p + "k", B(p + "a" + "bend"), B(p + "c"));
        block(context, p + "e" + "down", -7.85, 7.85, fb + rb, fb + rb + 0.12, -6.4, 9.32);
        join(context, p + "j", qUnion([B(p + "a"), B(p + "e")]));
        label(context, B(p), "FN-302", "Display panel tail", C_FLEX, "Polyimide flex", 1.9);

        // ---- FN-203 pod flex: up through the roof of the pod to board A, with slack for the eye-spacing slide
        p = id + "flex";
        const ff = df + 0.6;
        const za = V(context, "main_z") - 0.55;
        block(context, p + "a" + "up", -7, 7, ff, ff + 0.15, 10.9, za - 1.14);
        cylX(context, p + "b" + "bend", ff + 1.15, za - 1.15, -7, 7, 1.15);
        cylX(context, p + "c" + "in", ff + 1.15, za - 1.15, -8, 8, 1.0);
        block(context, p + "c" + "h0", -8, 8, ff - 1, ff + 4, za - 3, za - 1.15);
        block(context, p + "c" + "h1", -8, 8, ff + 1.15, ff + 4, za - 3, za + 1);
        cut(context, p + "k", B(p + "b"), B(p + "c"));
        block(context, p + "e" + "over", -7, 7, ff + 1.14, ff + 2.65, za - 0.15, za);
        join(context, p + "j", qUnion([B(p + "a"), B(p + "b"), B(p + "e")]));
        label(context, B(p), "FN-203", "Pod flex", C_FLEX, "Polyimide flex", 1.9);

        // ---- FN-303 low-light lens, from Kowa's drawing
        p = id + "lens";
        const L = fl + 37;
        turned(context, p + "a", 0, 0, [[fl - 4.1, fl + 0.1, 12.2], [fl - 6.2, fl - 4, 11.0], [fl, L - 35.9, 15.2], [L - 36, L - 26.3, 16.25],
                    [L - 26.4, L - 25.8, 15.6], [L - 25.9, L - 18.3, 17.0], [L - 18.4, L - 17.3, 14.8], [L - 17.4, L - 14.5, 15.25], [L - 14.6, L - 13.7, 14.6],
                    [L - 13.8, L - 9.5, 15.25], [L - 9.6, L - 7.4, 14.6], [L - 7.5, L - 4.7, 15.25], [L - 4.8, L, 14.25]]);
        cylF(context, p + "c" + "front", 0, 0, L - 2.5, L + 1, 12.7);
        cylF(context, p + "c" + "back", 0, 0, fl - 7, fl - 5.8, 7.4);
        finish(context, p);
        bought(context, B(p), "FN-303", "Low-light lens LM12JCM, 12 mm f/1.4", C_LENS, "Kowa", "LM12JCM", 73);
        p = id + "lensg";
        cylF(context, p + "a" + "g", 0, 0, L - 2.49, L - 2.0, 12.6);
        label(context, B(p), "FN-303", "Low-light lens front element", C_GLASS, "Glass", 3);

        // ---- hardware
        for (var i = 0; i < 4; i += 1)
        {
            const s = CORNERS[i];
            p = id + ("scr" ~ i);
            screwF(context, p, sc * s[0], sc * s[1], ca, 12, 1.5, 1.0, 0.6);
            bought(context, B(p), "FN-321", "Screw M1.6 x 12, low head", C_STEEL, "Any", "M1.6x0.35x12", 0.22);
            p = id + ("spa" ~ i);
            cylF(context, p + "a" + "s", sc * s[0], sc * s[1], ca + 1, df - 0.8, 1.5);
            cylF(context, p + "c" + "h", sc * s[0], sc * s[1], ca, df, 0.85);
            finish(context, p);
            label(context, B(p), "FN-322", "Spacer 1.5 mm", C_STEEL, "Aluminium 6061-T6", AL);
            p = id + ("spb" ~ i);
            cylF(context, p + "a" + "s", sc * s[0], sc * s[1], df, br, 1.5);
            cylF(context, p + "c" + "h", sc * s[0], sc * s[1], df - 1, br + 1, 0.85);
            finish(context, p);
            label(context, B(p), "FN-323", "Spacer 4.0 mm", C_STEEL, "Aluminium 6061-T6", AL);
            p = id + ("scs" ~ i);
            const x = s[0] * (h + 0.0);
            cylX(context, p + "a" + "h", rear + 2.2, 8 * s[1], s[0] > 0 ? x : x - 1.3, s[0] > 0 ? x + 1.3 : x, 1.9);
            cylX(context, p + "a" + "s", rear + 2.2, 8 * s[1], s[0] > 0 ? x - 4.5 : x - 0.01, s[0] > 0 ? x + 0.01 : x + 4.5, 0.78);
            finish(context, p);
            bought(context, B(p), "FN-324", "Screw M2 x 5", C_STEEL, "Any", "M2x0.4x5", 0.17);
        }
        for (var i = 0; i < 2; i += 1)
        {
            p = id + ("dow" ~ i);
            cylF(context, p + "a" + "d", i == 0 ? dw : -dw, 0, ca + 0.1, ca + 14.1, 0.75);
            bought(context, B(p), "FN-325", "Dowel pin 1.5 x 14", C_STEEL, "Any", "ISO 2338 1.5m6x14", 0.19);
        }
        p = id + "lock";
        cylF(context, p + "a" + "s", 6.5, rz, rods[1] + 1.55, rods[1] + 4.5, 1.0);
        cylF(context, p + "a" + "h", 6.5, rz, rods[1] + 4.4, rods[1] + 8.4, 2.6);
        finish(context, p);
        bought(context, B(p), "FN-326", "Eye-spacing lock screw M2.5, nylon tip", C_STEEL, "Any", "M2.5x0.45 thumb screw", 0.6);

        opMateConnector(context, id + "slide", { "owner" : B(id + "body"),
                    "coordSystem" : coordSystem(P(0, (rods[0] + rods[1]) / 2, rz), vector(0, 1, 0), vector(1, 0, 0)) });
    }, { draw : PodDraw.ALL });

// ================================================================ bridge
annotation { "Feature Type Name" : "Bridge" }
export const bridge = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show" }
        definition.draw is PodDraw;
    }
    {
        const zb = V(context, "bridge_z");
        const zt = zb + V(context, "bridge_h");         // top of the lid
        const hw = V(context, "bridge_w") / 2;
        const f0 = V(context, "bridge_rear");
        const f1 = f0 + V(context, "bridge_len");
        const w = V(context, "wall");
        const rz = V(context, "rod_z");
        const rods = [V(context, "rod_rear"), V(context, "rod_front")];
        const df = V(context, "d_front");
        const nk = V(context, "boson_rear");            // rear face of the thermal core
        const mz = V(context, "main_z");                // underside of board A
        const mw = V(context, "main_w") / 2;
        const m0 = V(context, "main_rear");
        const m1 = m0 + V(context, "main_len");
        const lid = 1.8;
        const gas = 0.4;
        const rim = zt - lid - gas;                     // top edge of the tray
        const shoe = V(context, "shoe_centre");
        const lug0 = rods[0] - 3.5;
        const lug1 = rods[1] + 3.5;
        const ix = 12.3;                                // inner lugs, beside the thermal core's neck
        const ox = V(context, "rod_out");               // outer face of the bridge's rod lugs
        const fpga = m0 + 21;                           // centre of the FPGA
        const lidScrews = [[1, f0 + 5], [-1, f0 + 5], [1, f0 + 30], [-1, f0 + 30], [1, f1 - 5], [-1, f1 - 5]];

        // ---- FN-111 bridge body: tray for board A, rod lugs for the pods, seat for the thermal core
        var p = id + "body";
        rbox(context, p + "a" + "tray", -hw, hw, f0, f1, zb, rim, 5, "z");
        rbox(context, p + "c" + "in", -hw + w, hw - w, f0 + w, f1 - w, zb + w, rim + 1, 3.5, "z");
        finish(context, p);
        for (var s in [1, -1])
        {
            const n = s > 0 ? "R" : "L";
            block(context, p + "l" + ("in" ~ n), s > 0 ? ix : -ix - 6.2, s > 0 ? ix + 6.2 : -ix, lug0, lug1, rz - 2.6, zb + 0.5);
            block(context, p + "l" + ("out" ~ n), s > 0 ? ox - 3.2 : -ox, s > 0 ? ox : -ox + 3.2, lug0, lug1, rz - 2.6, zb + 3);
            block(context, p + "l" + ("web" ~ n), s > 0 ? hw - 1 : -ox, s > 0 ? ox : -hw + 1, lug0, lug1, zb, zb + 3);
        }
        for (var i = 0; i < size(lidScrews); i += 1)
            block(context, p + "l" + ("boss" ~ i), lidScrews[i][0] > 0 ? hw - 6 : -hw + 1, lidScrews[i][0] > 0 ? hw - 1 : -hw + 6,
                lidScrews[i][1] - 2.4, lidScrews[i][1] + 2.4, zb + 0.5, rim);
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "l" + ("st" ~ i), CORNERS[i][0] * (mw - 3), CORNERS[i][1] > 0 ? m1 - 3 : m0 + 3, zb + 0.5, mz, 2.4);
        cylF(context, p + "l" + "ill", 0, zb + 5.2, f1 - 3, f1 + 1.5, 6.0);
        cylF(context, p + "l" + "gland", 36, zb + 6.2, f0 - 2, f0 + 2.5, 4.4);
        join(context, p + "lj", qUnion([B(p + "a"), B(p + "l")]));
        for (var s in [1, -1])
        {
            const n = s > 0 ? "R" : "L";
            for (var k = 0; k < 2; k += 1)
                cylX(context, p + "d" + ("rod" ~ n ~ k), rods[k], rz, s > 0 ? ix + 0.4 : -ox - 1, s > 0 ? ox + 1 : -ix - 0.4, 1.505);
            block(context, p + "d" + ("flex" ~ n), s > 0 ? 21.8 : -hw + w, s > 0 ? hw - w : -21.8, df - 0.6, df + 3.0, zb - 1, zb + w + 0.01);
        }
        block(context, p + "d" + "neck", -10.5, 10.5, nk - 8.8, nk - 0.8, zb - 1, zb + w + 1);
        for (var x in [-7, 7])
        {
            cylZ(context, p + "d" + ("ts0" ~ x), x, nk - 12, zb - 1, zb + w + 1, 1.1);
            cylZ(context, p + "d" + ("ts1" ~ x), x, nk + 2.7, zb - 1, zb + w + 1, 1.1);
        }
        for (var i = 0; i < size(lidScrews); i += 1)
            cylZ(context, p + "d" + ("ls" ~ i), lidScrews[i][0] * (hw - 3.8), lidScrews[i][1], rim - 7, rim + 1, 0.8);
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "d" + ("ms" ~ i), CORNERS[i][0] * (mw - 3), CORNERS[i][1] > 0 ? m1 - 3 : m0 + 3, zb + 0.7, mz + 1, 0.8);
        cylF(context, p + "d" + "ill", 0, zb + 5.2, f1 - 5, f1 + 3, 4.55);
        cylF(context, p + "d" + "gland", 36, zb + 6.2, f0 - 3, f0 + 4, 2.6);
        cut(context, p + "dk", B(p + "a"), B(p + "d"));
        label(context, B(p), "FN-111", "Bridge body", C_AL, "Aluminium 6061-T6", AL);

        // ---- FN-112 lid: carries the mount shoe and is the FPGA's heat sink
        p = id + "lid";
        rbox(context, p + "a" + "p", -hw, hw, f0, f1, zt - lid, zt, 5, "z");
        rbox(context, p + "a" + "pad", -17, 17, shoe - 17, shoe + 17, zt - 0.1, zt + 1, 3, "z");
        rbox(context, p + "a" + "ped", -10, 10, fpga - 10, fpga + 10, mz + 1.6 + 2.5 + 0.5, zt - lid + 0.1, 2, "z");
        const sp = V(context, "shoe_pitch") / 2;
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "a" + ("b" ~ i), sp * CORNERS[i][0], shoe + sp * CORNERS[i][1], zt - lid - 2.4, zt, 3.2);
        for (var s in [1, -1])                        // board F hangs from these
            cylZ(context, p + "a" + ("f" ~ s), s * 23.4, f1 - 8.3, zt - lid - 2.4, zt - lid + 0.5, 2.2);
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "c" + ("t" ~ i), sp * CORNERS[i][0], shoe + sp * CORNERS[i][1], zt - lid - 1.6, zt + 2, 1.15);
        for (var i = 0; i < size(lidScrews); i += 1)
        {
            cylZ(context, p + "c" + ("s" ~ i), lidScrews[i][0] * (hw - 3.8), lidScrews[i][1], zt - lid - 1, zt + 1, 1.1);
            cylZ(context, p + "c" + ("h" ~ i), lidScrews[i][0] * (hw - 3.8), lidScrews[i][1], zt - 1.0, zt + 1, 2.05);
        }
        for (var x in [-16, 0, 16])
            cylZ(context, p + "c" + ("k" ~ x), x, f1 - 8, zt - lid - 1, zt + 1, 4.1);
        for (var s in [1, -1])
            cylZ(context, p + "c" + ("ft" ~ s), s * 23.4, f1 - 8.3, zt - lid - 3, zt - 0.6, 0.8);
        finish(context, p);
        label(context, B(p), "FN-112", "Bridge lid and heat sink", C_AL2, "Aluminium 6061-T6", AL);

        // ---- FN-113 gasket
        p = id + "gasket";
        rbox(context, p + "a" + "o", -hw, hw, f0, f1, rim, rim + gas, 5, "z");
        rbox(context, p + "c" + "i", -hw + w, hw - w, f0 + w, f1 - w, rim - 1, rim + 1, 3.5, "z");
        finish(context, p);
        label(context, B(p), "FN-113", "Lid gasket", C_SIL, "Silicone 50A", SIL);

        if (definition.draw == PodDraw.MADE)
            return;

        // ---- FN-114 button caps
        for (var x in [-16, 0, 16])
        {
            p = id + ("cap" ~ x);
            cylZ(context, p + "a" + "c", x, f1 - 8, zt - lid - 0.4, zt + 0.9, 3.9);
            cylZ(context, p + "a" + "f", x, f1 - 8, zt - lid - 0.9, zt - lid, 5.0);
            finish(context, p);
            label(context, B(p), "FN-114", "Button cap", C_SIL, "Silicone 50A", SIL);
            p = id + ("sw" ~ x);
            block(context, p + "a" + "s", x - 2.6, x + 2.6, f1 - 10.6, f1 - 5.4, zt - lid - 2.4, zt - lid - 0.92);
            label(context, B(p), "FN-206", "Tactile switch", C_CHIP, "Mixed", 2.0);
        }

        // ---- FN-204 board A
        p = id + "ba";
        rbox(context, p + "a" + "p", -mw, mw, m0, m1, mz, mz + 1.6, 2, "z");
        block(context, p + "a" + "ears", -40, 40, m0 + 11, m0 + 19, mz, mz + 1.6);      // carry the pod flex connectors
        for (var i = 0; i < 4; i += 1)
            cylZ(context, p + "c" + ("h" ~ i), CORNERS[i][0] * (mw - 3), CORNERS[i][1] > 0 ? m1 - 3 : m0 + 3, mz - 1, mz + 3, 1.1);
        finish(context, p);
        label(context, B(p), "FN-204", "Board A, main", C_PCB, "FR4", FR4);
        const t = mz + 1.6;
        const top = [["Ti180 FPGA, J484", 0, fpga, 18, 18, 2.5], ["LPDDR4 memory", 18.5, fpga - 1, 10, 14.5, 1.1], ["Microcontroller", -20, fpga + 6, 7, 7, 0.9],
                ["Motion sensor", -24, fpga - 13, 3, 2.5, 0.9], ["Configuration flash", -14.5, fpga + 13, 6, 5, 0.8], ["Core rail inductor", -17.5, fpga - 7, 5, 5, 2.4],
                ["Core rail converter", -23.5, fpga - 6, 3, 3, 1.0], ["1.8 V rail inductor", 8, fpga + 13.5, 3, 3, 1.6], ["3.3 V rail inductor", -5, fpga + 13.5, 3, 3, 1.6],
                ["1.1 V rail inductor", 19.5, fpga + 11.5, 3, 3, 1.6], ["Battery cable connector", 22.5, m0 + 4.5, 7.5, 4.5, 3.0], ["Board F connector", 0, m1 - 2.2, 8, 3, 1.5]];
        for (var i = 0; i < size(top); i += 1)
        {
            const c = top[i];
            p = id + ("top" ~ i);
            block(context, p + "a" + "b", c[1] - c[3] / 2, c[1] + c[3] / 2, c[2] - c[4] / 2, c[2] + c[4] / 2, t, t + c[5]);
            label(context, B(p), "FN-204", c[0], isIn(c[0], ["Battery cable connector", "Board F connector"]) ? C_CONN : C_CHIP, "Epoxy", c[0] == "Ti180 FPGA, J484" ? 2.4 : 2.0);
        }
        const ipd = V(context, "ipd") / 2;
        const bot = [["Pod flex connector, left", ipd, df + 5.0, 15, 3.4, 1.1], ["Pod flex connector, right", -ipd, df + 5.0, 15, 3.4, 1.1],
                ["Thermal flex connector", 0, nk - 11.5 + 13, 12, 3.4, 1.1]];
        for (var i = 0; i < size(bot); i += 1)
        {
            const c = bot[i];
            p = id + ("bot" ~ i);
            block(context, p + "a" + "b", c[1] - c[3] / 2, c[1] + c[3] / 2, c[2] - c[4] / 2, c[2] + c[4] / 2, mz - c[5], mz);
            label(context, B(p), "FN-204", c[0], C_CONN, "LCP", 1.8);
        }
        p = id + "pad";
        block(context, p + "a" + "p", -9, 9, fpga - 9, fpga + 9, t + 2.5, t + 3.0);
        label(context, B(p), "FN-115", "Thermal pad 0.5 mm", [0.75, 0.55, 0.75, 1], "Gap filler", 2.6);

        // ---- FN-206 board F
        p = id + "bf";
        rbox(context, p + "a" + "p", -26, 26, f1 - 12.2, f1 - 4.4, zt - lid - 3.2, zt - lid - 2.4, 1.5, "z");
        for (var s in [1, -1])
            cylZ(context, p + "c" + ("h" ~ s), s * 23.4, f1 - 8.3, zt - lid - 4, zt - lid - 2, 1.1);
        finish(context, p);
        label(context, B(p), "FN-206", "Board F, buttons", C_PCB, "FR4", FR4);

        for (var s in [1, -1])
        {
            p = id + ("fscr" ~ s);
            cylZ(context, p + "a" + "h", s * 23.4, f1 - 8.3, zt - lid - 4.5, zt - lid - 3.2, 1.9);
            cylZ(context, p + "a" + "s", s * 23.4, f1 - 8.3, zt - lid - 3.21, zt - 1.1, 0.78);
            finish(context, p);
            bought(context, B(p), "FN-328", "Screw M2 x 4", C_STEEL, "Any", "M2x0.4x4", 0.15);
        }

        // ---- FN-311 infrared illuminator
        p = id + "ill";
        cylF(context, p + "a" + "b", 0, zb + 5.2, f1 - 3.6, f1 + 6.5, 4.5);
        cylF(context, p + "a" + "h", 0, zb + 5.2, f1 + 1.5, f1 + 6.5, 5.6);
        cylF(context, p + "c" + "l", 0, zb + 5.2, f1 + 4.5, f1 + 8, 4.4);
        finish(context, p);
        label(context, B(p), "FN-116", "Illuminator barrel", C_AL2, "Aluminium 6061-T6", AL);
        p = id + "illg";
        cylF(context, p + "a" + "g", 0, zb + 5.2, f1 + 4.5, f1 + 6.2, 4.35);
        label(context, B(p), "FN-311", "Illuminator lens, 850 nm", C_GLASS, "PMMA", 1.2);

        // ---- FN-312 mount shoe. Shape approximate: buy it, measure it, then set shoe_pitch
        p = id + "shoe";
        const z0 = zt + 1;
        rbox(context, p + "a" + "base", -16, 16, shoe - 16.5, shoe + 16.5, z0, z0 + 2.6, 3, "z");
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
        bought(context, B(p), "FN-312", "Dovetail mount shoe (shape approximate)", [0.16, 0.16, 0.17, 1], "Wilcox", "51700G01", 14);

        // ---- hardware
        for (var i = 0; i < size(lidScrews); i += 1)
        {
            p = id + ("lscr" ~ i);
            screwZ(context, p, lidScrews[i][0] * (hw - 3.8), lidScrews[i][1], zt - 1.0, 6, 1.9, 0.9, 0.78);
            bought(context, B(p), "FN-327", "Screw M2 x 6, countersunk", C_STEEL, "Any", "M2x0.4x6", 0.17);
        }
        for (var i = 0; i < 4; i += 1)
        {
            p = id + ("mscr" ~ i);
            screwZ(context, p, CORNERS[i][0] * (mw - 3), CORNERS[i][1] > 0 ? m1 - 3 : m0 + 3, t, 4, 1.9, 1.3, 0.78);
            bought(context, B(p), "FN-328", "Screw M2 x 4", C_STEEL, "Any", "M2x0.4x4", 0.15);
            p = id + ("sscr" ~ i);
            screwZ(context, p, sp * CORNERS[i][0], shoe + sp * CORNERS[i][1], z0 + 2.6, 5.0, 2.6, 1.6, 1.1);
            bought(context, B(p), "FN-329", "Shoe screw (comes with the shoe)", C_STEEL, "Wilcox", "in 51700G01", 0.4);
        }
        for (var s in [1, -1])
            for (var k = 0; k < 2; k += 1)
            {
                p = id + ("rod" ~ (s > 0 ? "R" : "L") ~ k);
                cylX(context, p + "a" + "r", rods[k], rz, s > 0 ? ix + 0.45 : -ox + 0.05, s > 0 ? ox - 0.05 : -ix - 0.45, 1.5);
                bought(context, B(p), "FN-313", "Eye-spacing rod, 3 mm ground pin", C_STEEL, "Any", "ISO 2338 3m6x36", 2.0);
            }
        for (var x in [-7, 7])
            for (var k = 0; k < 2; k += 1)
            {
                p = id + ("tscr" ~ x ~ "k" ~ k);
                screwZ(context, p, x, k == 0 ? nk - 12 : nk + 2.7, zb + w, 5, 1.9, 1.2, 0.78);
                bought(context, B(p), "FN-324", "Screw M2 x 5", C_STEEL, "Any", "M2x0.4x5", 0.17);
            }
        p = id + "cable";
        cylF(context, p + "a" + "c", 36, zb + 6.2, f0 - 14, f0 + 3, 2.4);
        label(context, B(p), "FN-314", "Battery cable (first 14 mm)", C_SIL, "Cable", 1.8);
        p = id + "boot";
        cylF(context, p + "a" + "b", 36, zb + 6.2, f0 - 8, f0 - 2, 4.0);
        cylF(context, p + "c" + "b", 36, zb + 6.2, f0 - 9, f0, 2.42);
        finish(context, p);
        label(context, B(p), "FN-117", "Cable strain relief", C_SIL, "Silicone 50A", SIL);

        opMateConnector(context, id + "slide", { "owner" : B(id + "body"),
                    "coordSystem" : coordSystem(P(0, (rods[0] + rods[1]) / 2, rz), vector(0, 1, 0), vector(1, 0, 0)) });
        opMateConnector(context, id + "eyes", { "owner" : B(id + "body"),
                    "coordSystem" : coordSystem(P(0, 0, 0), vector(1, 0, 0), vector(0, 0, 1)) });
        opMateConnector(context, id + "seat", { "owner" : B(id + "body"),
                    "coordSystem" : coordSystem(P(0, nk, zb), vector(1, 0, 0), vector(0, 0, 1)) });
    }, { draw : PodDraw.ALL });

// ================================================================ thermal core
annotation { "Feature Type Name" : "Thermal core" }
export const thermalCore = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show" }
        definition.draw is PodDraw;
    }
    {
        const nk = V(context, "boson_rear");
        const zb = V(context, "bridge_z");
        const h = V(context, "keel") / 2;
        const ci = 10.6;                                // cavity for the 21 mm core
        const face = nk + 11;                           // front face of the core, where its lens starts
        const tip = V(context, "thermal_front") - 9.3;  // the lens stands 9 mm proud of the housing
        const back = nk - 9;                            // joint between housing and rear cover

        // ---- FN-121 housing: a sleeve over the core, a nose with the O-ring on the lens barrel, and a neck to the bridge
        var p = id + "body";
        rbox(context, p + "a" + "sq", -h, h, back, face + 1.8, -h, h, 1.5, "f");
        cylF(context, p + "a" + "nose", 0, 0, face + 1, tip - 5, h);
        cylF(context, p + "a" + "ringwall", 0, 0, tip - 5.2, tip, 12.7);
        block(context, p + "a" + "neck", -h, h, back, nk + 0.2, h - 1.5, zb);
        block(context, p + "a" + "ear", -9.6, 9.6, nk, nk + 5.2, h - 0.5, zb);
        block(context, p + "c" + "core", -ci, ci, back - 1, face + 0.05, -ci, ci);
        cylF(context, p + "c" + "bore", 0, 0, face - 1, tip + 1, 10.2);
        cylF(context, p + "c" + "oring", 0, 0, tip - 3.6, tip - 1.6, 11.3);
        block(context, p + "c" + "neck", -ci, ci, back - 1, nk - 0.8, ci - 1, zb + 1);
        for (var x in [-7, 7])
            cylZ(context, p + "c" + ("t" ~ x), x, nk + 2.7, zb - 6, zb + 1, 0.8);
        finish(context, p);
        label(context, B(p), "FN-121", "Thermal core housing", C_AL, "Aluminium 6061-T6", AL);

        // ---- FN-122 rear cover: its block presses on the lower half of the core's rear face and takes the heat out
        p = id + "cover";
        rbox(context, p + "a" + "p", -h, h, back - 1.6, back, -h, zb, 1.2, "f");
        rbox(context, p + "a" + "block", -ci + 0.2, ci - 0.2, back - 0.1, nk - 0.15, -ci + 0.2, -0.4, 1, "f");
        block(context, p + "a" + "ear", -9.6, 9.6, nk - 14.6, back - 0.1, zb - 5.5, zb);
        block(context, p + "a" + "rib0", 8.3, 10.3, back - 0.1, nk - 5.1, 13, 19);      // keep board C seated on the core
        block(context, p + "a" + "rib1", -10.3, -8.3, back - 0.1, nk - 5.1, 13, 19);
        for (var x in [-7, 7])
        {
            cylZ(context, p + "c" + ("t" ~ x), x, nk - 12, zb - 5, zb + 1, 0.8);
            cylF(context, p + "c" + ("b" ~ x), x, -7, back - 3, nk + 1, 0.85);
            cylF(context, p + "c" + ("bh" ~ x), x, -7, back - 3, nk - 3, 1.6);
        }
        finish(context, p);
        label(context, B(p), "FN-122", "Thermal core rear cover and heat block", C_AL2, "Aluminium 6061-T6", AL);

        if (definition.draw == PodDraw.MADE)
            return;

        // ---- FN-304 the core, from the Boson+ datasheet
        p = id + "boson";
        rbox(context, p + "a" + "b", -10.5, 10.5, nk, face, -10.5, 10.5, 1, "f");
        turned(context, p + "a", 0, 0, [[face - 0.1, face + 24, 9.6], [face + 23.9, nk + 40, 10.0]]);
        for (var x in [-7, 7])
            cylF(context, p + "c" + ("t" ~ x), x, -7, nk - 1, nk + 3.5, 0.625);          // M1.6; positions to be confirmed on the core (Q-28)
        cylF(context, p + "c" + "f", 0, 0, nk + 38.6, nk + 41, 8.0);
        finish(context, p);
        bought(context, B(p), "FN-304", "Thermal core Boson+ 640, 9.2 mm", C_THERMAL, "Teledyne FLIR", "22640AS50", 35);
        p = id + "ge";
        cylF(context, p + "a" + "g", 0, 0, nk + 38.61, nk + 39.2, 7.95);
        label(context, B(p), "FN-304", "Thermal lens front element", [0.30, 0.27, 0.33, 1], "Germanium", 5.3);
        p = id + "plug";
        block(context, p + "a" + "p", -9.2, 9.2, nk - 0.8, nk, 3, 6.4);
        label(context, B(p), "FN-304", "Core connector DF40C-80DP", C_CONN, "LCP", 1.8);

        // ---- FN-205 board C, final form
        p = id + "bc";
        rbox(context, p + "a" + "p", -10.4, 10.4, nk - 5, nk - 4, 0.4, zb - 1.5, 1, "f");
        label(context, B(p), "FN-205", "Board C, thermal interface", C_PCB, "FR4", FR4);
        p = id + "bcp";
        block(context, p + "a" + "r", -9.4, 9.4, nk - 4, nk - 0.85, 2.7, 6.7);
        label(context, B(p + "a" + "r"), "FN-205", "DF40HC(4.0)-80DS receptacle", C_CONN, "LCP", 1.8);
        block(context, p + "a" + "u0", -8, -3, nk - 6.1, nk - 5, 8, 12);
        block(context, p + "a" + "u1", -1.5, 3.5, nk - 6.1, nk - 5, 8, 12);
        block(context, p + "a" + "u2", 5, 8, nk - 6.1, nk - 5, 8.5, 11.5);
        for (var i = 0; i < 3; i += 1)
            label(context, B(p + "a" + ("u" ~ i)), "FN-205", i == 2 ? "3.3 V regulator" : "Bus buffer", C_CHIP, "Epoxy", 1.9);
        block(context, p + "a" + "fc", -6.4, 6.4, nk - 6.2, nk - 5, 14.5, 18);
        label(context, B(p + "a" + "fc"), "FN-205", "Thermal flex connector", C_CONN, "LCP", 1.8);

        // ---- FN-207 thermal flex to board A
        p = id + "flex";
        const za = V(context, "main_z") - 0.55;
        const ff = nk - 5.75;
        block(context, p + "a" + "up", -5.6, 5.6, ff, ff + 0.15, 18.05, za - 1.14);
        cylX(context, p + "b" + "bend", ff + 1.15, za - 1.15, -5.6, 5.6, 1.15);
        cylX(context, p + "c" + "in", ff + 1.15, za - 1.15, -7, 7, 1.0);
        block(context, p + "c" + "h0", -7, 7, ff - 1, ff + 4, za - 3, za - 1.15);
        block(context, p + "c" + "h1", -7, 7, ff + 1.15, ff + 4, za - 3, za + 1);
        cut(context, p + "k", B(p + "b"), B(p + "c"));
        block(context, p + "e" + "over", -5.6, 5.6, ff + 1.14, nk - 0.25, za - 0.15, za);
        join(context, p + "j", qUnion([B(p + "a"), B(p + "b"), B(p + "e")]));
        label(context, B(p), "FN-207", "Thermal flex", C_FLEX, "Polyimide flex", 1.9);

        p = id + "oring";
        cylF(context, p + "a" + "o", 0, 0, tip - 3.5, tip - 1.7, 11.28);
        cylF(context, p + "c" + "i", 0, 0, tip - 4, tip - 1, 10.02);
        finish(context, p);
        bought(context, B(p), "FN-315", "O-ring 20 x 1.5", C_SIL, "Any", "20x1.5 NBR70", 0.15);
        for (var x in [-7, 7])
        {
            p = id + ("scr" ~ x);
            screwF(context, p, x, -7, nk - 3, 6, 1.5, 1.0, 0.6);
            bought(context, B(p), "FN-330", "Screw M1.6 x 6, zinc plated", C_STEEL, "Any", "M1.6x0.35x6", 0.12);
        }
        opMateConnector(context, id + "seat", { "owner" : B(id + "body"),
                    "coordSystem" : coordSystem(P(0, nk, zb), vector(1, 0, 0), vector(0, 0, 1)) });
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
        rbox(context, p + "d" + "usb", -4.8, 4.8, 11.4, 15.2, z0 - 1, z0 + w + 0.5, 1.5, "z");
        cylZ(context, p + "d" + "cable", 20, 11.5, z0 - 1, z0 + w + 1, 2.6);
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
            bought(context, B(p), "FN-316", "Cell 21700 INR21700-P50B", C_CELL, "Molicel", "INR21700-P50B", 71);
            for (var s in [1, -1])
            {
                p = id + ("tab" ~ i ~ (s > 0 ? "R" : "L"));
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
        rbox(context, p + "a" + "usb", -4.5, 4.5, 11.75, 14.95, z0 + 0.6, z0 + 8, 1.4, "z");
        block(context, p + "a" + "chg", -14, -10, 10.8, 11.8, z0 + 8, z0 + 12);
        block(context, p + "a" + "ind", -20.5, -15.5, 10.8, 13.8, z0 + 7.5, z0 + 12.5);
        block(context, p + "a" + "prot", 8, 12, 10.8, 11.8, z0 + 9, z0 + 12);
        const names = { "usb" : "USB-C connector", "chg" : "Charger", "ind" : "Charger inductor", "prot" : "Protection and gauge" };
        for (var k in ["usb", "chg", "ind", "prot"])
            label(context, B(p + "a" + k), "FN-208", names[k], k == "usb" ? C_STEEL : C_CHIP, "Mixed", 2.2);
        for (var s in [1, -1])
        {
            p = id + ("escr" ~ (s > 0 ? "R" : "L"));
            cylF(context, p + "a" + "h", s * 25, z0 + 9.8, 10.8, 12.1, 1.9);
            cylF(context, p + "a" + "s", s * 25, z0 + 9.8, 5.8, 10.81, 0.78);
            finish(context, p);
            bought(context, B(p), "FN-324", "Screw M2 x 5", C_STEEL, "Any", "M2x0.4x5", 0.17);
            p = id + ("scr" ~ (s > 0 ? "R" : "L"));
            cylF(context, p + "a" + "h", s * 31.5, z0 + 5, T - 1.5, T - 0.2, 1.9);
            cylF(context, p + "a" + "s", s * 31.5, z0 + 5, T - 13.5, T - 1.49, 0.78);
            finish(context, p);
            bought(context, B(p), "FN-331", "Screw M2 x 12", C_STEEL, "Any", "M2x0.4x12", 0.3);
        }
    }, { draw : PodDraw.ALL });

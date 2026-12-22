FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Fusion goggle layout: one feature per bought part, board or housing, as a named, coloured body with a set mass.
// Pushed by layout.py; edit the dimensions in the "Layout variables" tab or in the feature dialogs.
//
// Frame: origin midway between the eyes' pupils. +X is right in the Front view (the wearer's left), +Z is up and
// forward is -Y, so the Front view shows the front of the goggle. "Forward" below is the distance ahead of the eyes.

export enum EnvShape
{
    annotation { "Name" : "Box" }
    BOX,
    annotation { "Name" : "Cylinder along the line of sight" }
    CYLINDER,
    annotation { "Name" : "Cylinder across (X)" }
    CYLINDER_X
}

export enum EnvLook
{
    annotation { "Name" : "Optics" }
    OPTICS,
    annotation { "Name" : "Circuit board" }
    BOARD,
    annotation { "Name" : "Parts height on a board" }
    PARTS,
    annotation { "Name" : "Structure" }
    STRUCTURE,
    annotation { "Name" : "Thermal core" }
    THERMAL,
    annotation { "Name" : "Display" }
    DISPLAY,
    annotation { "Name" : "Battery" }
    BATTERY,
    annotation { "Name" : "Metal" }
    METAL
}

const POSITION = { (millimeter) : [-500, 0, 500] } as LengthBoundSpec;
const SIZE = { (millimeter) : [0.01, 10, 500] } as LengthBoundSpec;
const THICKNESS = { (millimeter) : [0, 0, 50] } as LengthBoundSpec;
const GRAMS = { (unitless) : [0, 1, 5000] } as RealBoundSpec;

annotation { "Feature Type Name" : "Layout part", "Feature Name Template" : "#partName" }
export const layoutPart = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Part name", "Default" : "Part" }
        definition.partName is string;
        annotation { "Name" : "Shape" }
        definition.shape is EnvShape;
        annotation { "Name" : "Look" }
        definition.look is EnvLook;
        annotation { "Name" : "Centre X" }
        isLength(definition.cx, POSITION);
        annotation { "Name" : "Forward of the eyes, near face" }
        isLength(definition.fwd, POSITION);
        annotation { "Name" : "Centre height Z" }
        isLength(definition.cz, POSITION);
        annotation { "Name" : "Length along the line of sight" }
        isLength(definition.len, SIZE);
        annotation { "Name" : "Width or diameter" }
        isLength(definition.w, SIZE);
        if (definition.shape == EnvShape.BOX)
        {
            annotation { "Name" : "Height" }
            isLength(definition.h, SIZE);
        }
        annotation { "Name" : "Wall (0 = solid)" }
        isLength(definition.wall, THICKNESS);
        annotation { "Name" : "Open at both ends" }
        definition.openEnds is boolean;
        annotation { "Name" : "One per eye (mirror in X)" }
        definition.pair is boolean;
        annotation { "Name" : "Mass, grams each" }
        isReal(definition.grams, GRAMS);
    }
    {
        makeOne(context, id + "a", definition, definition.cx, definition.pair ? definition.partName ~ " (+X)" : definition.partName);
        if (definition.pair)
            makeOne(context, id + "b", definition, -definition.cx, definition.partName ~ " (-X)");
    });

function makeOne(context is Context, id is Id, d is map, cx is ValueWithUnits, name is string)
{
    solid(context, id + "outer", d, cx, 0 * millimeter, 0 * millimeter);
    if (d.wall > 0.001 * millimeter)
    {
        solid(context, id + "inner", d, cx, d.wall, d.openEnds ? -1 * millimeter : d.wall);
        opBoolean(context, id + "hollow", {
                    "tools" : qCreatedBy(id + "inner", EntityType.BODY),
                    "targets" : qCreatedBy(id + "outer", EntityType.BODY),
                    "operationType" : BooleanOperationType.SUBTRACTION
                });
    }
    const body = qBodyType(qCreatedBy(id + "outer", EntityType.BODY), BodyType.SOLID);
    const volume = evVolume(context, { "entities" : body });
    setProperty(context, { "entities" : body, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : body, "propertyType" : PropertyType.APPEARANCE, "value" : lookColor(d.look, d.wall) });
    // The density is whatever gives the stated mass, so Onshape's mass properties give the real total and centre of mass.
    setProperty(context, { "entities" : body, "propertyType" : PropertyType.MATERIAL,
                "value" : material("Layout mass", max(d.grams, 0.001) * gram / volume) });
}

// inset shrinks the section, endInset the ends (negative cuts through them)
function solid(context is Context, id is Id, d is map, cx is ValueWithUnits, inset is ValueWithUnits, endInset is ValueWithUnits)
{
    const near = -d.fwd - endInset;
    const far = -d.fwd - d.len + endInset;
    if (d.shape == EnvShape.BOX)
    {
        fCuboid(context, id, {
                    "corner1" : vector(cx - d.w / 2 + inset, far, d.cz - d.h / 2 + inset),
                    "corner2" : vector(cx + d.w / 2 - inset, near, d.cz + d.h / 2 - inset)
                });
    }
    else if (d.shape == EnvShape.CYLINDER)
    {
        fCylinder(context, id, {
                    "topCenter" : vector(cx, far, d.cz),
                    "bottomCenter" : vector(cx, near, d.cz),
                    "radius" : d.w / 2 - inset
                });
    }
    else
    {
        // len is the diameter along the line of sight, w the length across
        fCylinder(context, id, {
                    "topCenter" : vector(cx + d.w / 2 - endInset, -d.fwd - d.len / 2, d.cz),
                    "bottomCenter" : vector(cx - d.w / 2 + endInset, -d.fwd - d.len / 2, d.cz),
                    "radius" : d.len / 2 - inset
                });
    }
}

function lookColor(look is EnvLook, wall is ValueWithUnits) returns Color
{
    const alpha = wall > 0.001 * millimeter ? 0.35 : 1;
    const table = {
            (EnvLook.OPTICS) : color(0.20, 0.23, 0.30, alpha),
            (EnvLook.BOARD) : color(0.05, 0.45, 0.22, alpha),
            (EnvLook.PARTS) : color(0.62, 0.80, 0.62, 0.45),
            (EnvLook.STRUCTURE) : color(0.55, 0.58, 0.62, alpha),
            (EnvLook.THERMAL) : color(0.85, 0.33, 0.10, alpha),
            (EnvLook.DISPLAY) : color(0.10, 0.45, 0.85, alpha),
            (EnvLook.BATTERY) : color(0.90, 0.68, 0.10, alpha),
            (EnvLook.METAL) : color(0.75, 0.76, 0.78, alpha)
        };
    return table[look];
}

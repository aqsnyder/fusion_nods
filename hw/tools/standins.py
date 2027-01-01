#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""standins.py: our own 3D models for the parts whose makers' models may not be passed on: hw/lib/3d_models/*_standin.step.

    python3 hw/tools/standins.py                  write all of them
    python3 hw/tools/standins.py --check          no writing: is every stand-in in hw/lib/3d_models drawn here, and as large as it says?

Each one is as large as the part in its maker's drawing, never larger, and has the shape and the colours that tell the part apart: a
moulded body, a metal shell, rows of contacts. They are for pictures and for the check that everything fits, not for the maker's detail.
Origin: the middle of the body, underside at z = 0, y away from the reader, as in the footprint. Needs cadquery-ocp-novtk 7.9.
"""
import pathlib
import re
import sys

OUT = pathlib.Path(__file__).resolve().parents[2] / 'hw' / 'lib' / '3d_models'
MOULD, CERAMIC, SUBSTRATE = (0.10, 0.10, 0.11), (0.20, 0.20, 0.22), (0.07, 0.24, 0.15)
SILVER, STEEL, DARK, GOLD = (0.80, 0.80, 0.82), (0.60, 0.61, 0.64), (0.40, 0.41, 0.44), (0.86, 0.67, 0.26)
CREAM, WHITE, BLACK, MARK, SILICONE = (0.80, 0.76, 0.64), (0.93, 0.93, 0.90), (0.06, 0.06, 0.07), (0.62, 0.62, 0.64), (0.55, 0.58, 0.62)


def box(x0, x1, y0, y1, z0, z1):
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.gp import gp_Pnt
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Solid()


def drum(x, y, z0, z1, r):
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1)), r, z1 - z0).Solid()


def dome(z0, z1, r):
    """A lens on a flat foot: the part of a ball that stands z1 - z0 high on a circle of radius r."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    from OCP.gp import gp_Pnt
    h = z1 - z0
    ball = (r * r + h * h) / (2 * h)
    both = BRepAlgoAPI_Common(BRepPrimAPI_MakeSphere(gp_Pnt(0, 0, z1 - ball), ball).Solid(), box(-r, r, -r, r, z0, z1)).Shape()
    return TopoDS.Solid(TopExp_Explorer(both, TopAbs_SOLID).Current())


def comb(x0, pitch, n, width, y0, y1, z0, z1, along='x'):
    """n equal contacts in a row, as one solid: joined by a strip 0.01 mm wide at y0."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
    from OCP.TopoDS import TopoDS
    from OCP.gp import gp_Pnt, gp_Vec
    strip = y0 + (0.01 if y1 > y0 else -0.01)
    line = [(x0 - width / 2, y0), (x0 + (n - 1) * pitch + width / 2, y0)]
    for i in reversed(range(n)):
        x = x0 + i * pitch
        line += [(x + width / 2, strip)] * (i < n - 1) + [(x + width / 2, y1), (x - width / 2, y1)] + [(x - width / 2, strip)] * (i > 0)
    around = BRepBuilderAPI_MakePolygon()
    for a, b in line:
        around.Add(gp_Pnt(a, b, z0) if along == 'x' else gp_Pnt(b, a, z0))
    around.Close()
    return TopoDS.Solid(BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(around.Wire()).Face(), gp_Vec(0, 0, z1 - z0)).Shape())


def bga(w, h, z, rows, columns, pitch_x, pitch_y):
    """Moulded body on its substrate, on balls. Only the outer rows are drawn, the others can't be seen."""
    x0, y0 = -(columns - 1) * pitch_x / 2, -(rows - 1) * pitch_y / 2
    balls = [comb(x0, pitch_x, columns, 0.34, s * (-y0 - 0.17), s * (-y0 + 0.17), 0, 0.26) for s in (1, -1)]
    balls += [comb(y0 + pitch_y, pitch_y, rows - 2, 0.34, s * (-x0 - 0.17), s * (-x0 + 0.17), 0, 0.26, 'y') for s in (1, -1)]
    return ([(b, SILVER) for b in balls] + [(box(-w / 2, w / 2, -h / 2, h / 2, 0.25, 0.48), SUBSTRATE), (box(-w / 2, w / 2, -h / 2, h / 2, 0.48, z - 0.01), MOULD),
                                            (drum(-w / 2 + 1.0, h / 2 - 1.0, z - 0.02, z, 0.35), MARK)])


def qfn(w, h, z, rows, dot=0.15):
    """rows: contacts on the two sides across x or y: first place, pitch, number, width, length."""
    out = [(box(-w / 2, w / 2, -h / 2, h / 2, 0.02, z - 0.005), MOULD), (drum(-w / 2 + 2.2 * dot, h / 2 - 2.2 * dot, z - 0.01, z, dot), MARK)]
    for side, first, pitch, n, width, length in rows:
        end = (h if side == 'y' else w) / 2
        out += [(comb(first, pitch, n, width, s * (end - length), s * end, 0, 0.12, 'x' if side == 'y' else 'y'), SILVER) for s in (1, -1)]
    return out


# name: size in x, y and z, and what it is made of
PARTS = {
    'Efinix_J484': ((18, 18, 1.4), lambda w, h, z: bga(w, h, z, 22, 22, 0.8, 0.8)),
    'LPDDR4_BGA-200': ((10, 14.5, 1.1), lambda w, h, z: bga(w, h, z, 22, 12, 0.8, 0.65)),
    'QFN-48_7x7mm': ((7, 7, 0.6), lambda w, h, z: qfn(w, h, z, [('y', -2.75, 0.5, 12, 0.25, 0.4), ('x', -2.75, 0.5, 12, 0.25, 0.4)], 0.25)),
    'Texas_SIS0011A': ((2.8, 3.0, 1.6), lambda w, h, z: qfn(w, h, z, [('x', -1.0, 0.5, 5, 0.25, 0.4)], 0.2)),
    'Texas_RUX0012A': ((2.0, 2.5, 0.9), lambda w, h, z: qfn(w, h, z, [('x', -1.0, 0.5, 5, 0.25, 0.35)])),
    'Texas_RSW0010A': ((1.4, 1.8, 0.55), lambda w, h, z: qfn(w, h, z, [('x', -0.6, 0.4, 4, 0.2, 0.3)], 0.1)),
    'Texas_RPW0010A': ((2.0, 2.0, 1.0), lambda w, h, z: qfn(w, h, z, [('x', -0.7, 0.4667, 4, 0.25, 0.4), ('y', -0.25, 0.5, 2, 0.3, 0.3)], 0.12)),
    # the hole in its lid lets the air in
    'Sensirion_SHT4x': ((1.5, 1.5, 0.54), lambda w, h, z: qfn(w, h, z, [('x', -0.4, 0.8, 2, 0.3, 0.3)], 0.08) + [(drum(0, 0, z - 0.012, z, 0.3), WHITE)]),
    'Texas_DQN0004A': ((1.0, 1.0, 0.4), lambda w, h, z: qfn(w, h, z, [('x', -0.25, 0.5, 2, 0.2, 0.25)], 0.08)),
    'VSON-12_4x2.5x1.0mm': ((4.0, 2.5, 1.0), lambda w, h, z: qfn(w, h, z, [('y', -1.25, 0.5, 6, 0.25, 0.4)])),
    'SOT-523': ((0.8, 1.6, 0.85), lambda w, h, z: [(box(-0.4, 0.4, -0.8, 0.8, 0.1, z), MOULD)] + [(box(x0, x1, y - 0.11, y + 0.11, 0, 0.12), SILVER)
                                                    for x0, x1, y in ((-0.4, -0.2, 0.5), (-0.4, -0.2, -0.5), (0.2, 0.4, 0))]),
    'ECS-2520MV': ((2.5, 2.0, 0.9), lambda w, h, z: [(box(-1.25, 1.25, -1, 1, 0, 0.55), CERAMIC), (box(-1.1, 1.1, -0.85, 0.85, 0.55, z - 0.01), STEEL), (drum(-0.85, 0.6, z - 0.02, z, 0.12), MARK)]),
    # a tub under a glass that covers it but for 0.3 mm all round; in its middle the picture, as it shows through
    'Sony_IMX585': ((20, 16.8, 2.62), lambda w, h, z: [(box(-10, 10, -8.4, 8.4, 0, 2.1), CERAMIC), (box(-5.6, 5.6, -3.15, 3.15, 2.12, z), (0.10, 0.16, 0.22))]
                    + [(box(*q, 2.12, z), (0.16, 0.20, 0.24)) for q in ((-9.7, 9.7, -8.1, -3.15), (-9.7, 9.7, 3.15, 8.1), (-9.7, -5.6, -3.15, 3.15), (5.6, 9.7, -3.15, 3.15))]),
    'OSLON_Black': ((3.75, 3.75, 2.29), lambda w, h, z: [(box(-w / 2, w / 2, -h / 2, h / 2, 0, 0.9), BLACK), (dome(0.9, z - 0.01, 1.55), SILICONE), (drum(0, 0, z - 0.03, z, 0.12), SILICONE)]),
    'Littelfuse_NANO2_451': ((6.1, 2.69, 2.69), lambda w, h, z: [(box(-1.65, 1.65, -1.25, 1.25, 0.08, 2.61), WHITE)] + [(box(*sorted((s * 1.65, s * 3.05)), -h / 2, h / 2, 0, z), SILVER) for s in (1, -1)]),
    'Hirose_DF40C_80DS': ((18.6, 3.38, 1.4), lambda w, h, z: [(box(-w / 2, w / 2, -1.45, 1.45, 0, z - 0.02), BLACK)]
                          + [(c, GOLD) for s in (1, -1) for c in (comb(-7.8, 0.4, 40, 0.15, s * 1.44, s * h / 2, 0, 0.12), comb(-7.8, 0.4, 40, 0.18, s * 0.75, s * 1.05, z - 0.03, z))]),
    'Hirose_DF40HC_4.0_80DS': ((18.6, 2.9, 3.6), lambda w, h, z: [(box(-w / 2, w / 2, -1.2, 1.2, 0, z - 0.02), BLACK)]
                               + [(c, GOLD) for s in (1, -1) for c in (comb(-7.8, 0.4, 40, 0.15, s * 1.19, s * h / 2, 0, 0.12), comb(-7.8, 0.4, 40, 0.18, s * 0.6, s * 0.9, z - 0.03, z))]),
    'Samtec_QTE-020-01-x-D-A': ((20, 5.96, 4.27), lambda w, h, z: [(box(-10, 10, -2.5, 2.5, 0, 1.6), BLACK), (box(-9.2, 9.2, -1.55, 1.55, 1.6, z - 0.02), BLACK), (box(-8, 8, -0.2, 0.2, z - 0.03, z), GOLD)]
                                + [(c, GOLD) for s in (1, -1) for c in (comb(-7.6, 0.8, 20, 0.3, s * 2.49, s * h / 2, 0, 0.2), comb(-7.6, 0.8, 20, 0.35, s * 1.54, s * 1.65, 1.6, z - 0.4))]),
    # a coax connector with its plug: a steel shell round a strip of plastic, the cable's mouth at y > 0
    'IPEX_CABLINE-CA-II_20682-030E-02': ((19, 6.2, 0.95), lambda w, h, z: [(box(-9.5, 9.5, -3.1, 3.1, 0, 0.3), BLACK), (box(-8.9, 8.9, -2.5, 3.0, 0.3, z), STEEL)]
                                         + [(box(*sorted((s * 8.9, s * 9.5)), -1.6, 1.6, 0.3, 0.8), DARK) for s in (1, -1)] + [(comb(-5.8, 0.4, 30, 0.2, -2.49, -3.1, 0.3, 0.36), GOLD)]),
    'JAE_FF0881SA1': ((3.3, 18.3, 1.0), lambda w, h, z: [(box(-1.65, 0.75, -9.15, 9.15, 0, 0.92), CREAM), (box(0.75, 1.65, -8.6, 8.6, 0.12, z), BLACK)]
                      + [(comb(-8.0, 0.4, 41, 0.16, -1.45, -0.55, 0.9, 0.94, 'y'), GOLD)]),
    'Molex_Pico-EZmate_78171-0006': ((9.0, 4.5, 1.65), lambda w, h, z: [(box(-4.5, 4.5, -2.25, 1.2, 0, 1.3), CREAM), (box(-3.9, 3.9, -1.7, 2.25, 1.3, z), CREAM)]
                                     + [(comb(-3.0, 1.2, 6, 0.4, 1.19, 1.9, 0, 0.3), SILVER)]),
}


def size(path):
    """The box round the points in a STEP file. That is the box round the part here, because every curved face stays inside it."""
    p = [tuple(float(x) for x in m) for m in re.findall(r"CARTESIAN_POINT\('[^']*',\(([-\d.E+]+),([-\d.E+]+),([-\d.E+]+)\)\)", path.read_text())]
    return tuple(max(q[i] for q in p) - min(q[i] for q in p) for i in range(3))


def write(name, solids):
    from OCP.Message import Message, Message_PrinterOStream
    Message.DefaultMessenger_s().RemovePrinters(Message_PrinterOStream.get_type_descriptor_s())
    from OCP.BRep import BRep_Builder
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.Interface import Interface_Static
    from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDocStd import TDocStd_Document
    from OCP.TopoDS import TopoDS_Compound
    from OCP.XCAFDoc import XCAFDoc_ColorSurf, XCAFDoc_DocumentTool
    doc = TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
    shapes, colours = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    whole, make = TopoDS_Compound(), BRep_Builder()
    make.MakeCompound(whole)
    for solid, _ in solids:
        make.Add(whole, solid)
    top = shapes.AddShape(whole, False)
    TDataStd_Name.Set_s(top, TCollection_ExtendedString(name))
    for solid, colour in solids:
        colours.SetColor(shapes.AddSubShape(top, solid), Quantity_Color(*colour, Quantity_TOC_sRGB), XCAFDoc_ColorSurf)
    writer, path = STEPCAFControl_Writer(), OUT / f'{name}_standin.step'
    Interface_Static.SetIVal_s('write.surfacecurve.mode', 0)            # edges as curves in space only: a third of the size
    writer.SetColorMode(True)
    writer.Transfer(doc)
    if writer.Write(str(path)) != IFSelect_RetDone:
        sys.exit(f'{path.name} could not be written')
    # the header carries the time it was written: fix it, so a second run writes the same bytes
    text = re.sub(r"FILE_NAME\('[^']*','[^']*'", f"FILE_NAME('{path.name}','2026-12-22T00:00:00'", path.read_text(), count=1)
    path.write_text(text, newline='\n')
    return path


def main():
    bad = 0
    for path in sorted(OUT.glob('*_standin.step')):
        if path.name.removesuffix('_standin.step') not in PARTS:
            print(f'{path.name}: not drawn here')
            bad += 1
    for name, (want, draw) in PARTS.items():
        path = OUT / f'{name}_standin.step' if '--check' in sys.argv else write(name, draw(*want))
        got = size(path) if path.exists() else (0, 0, 0)
        ok = all(g <= w + 0.002 and g > 0.93 * w for g, w in zip(got, want))
        bad += not ok
        print(f"{'ok ' if ok else 'NO '} {path.name:52} {' x '.join(f'{g:.2f}' for g in got)} mm, {path.stat().st_size / 1000 if path.exists() else 0:.0f} KB")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

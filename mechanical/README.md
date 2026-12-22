# Mechanical

**Source of truth: the Onshape model**
([document](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/46ec84ef49291b50b29a1805)).
It holds the head unit and battery pack as real parts (v0.2, 2026-12-22) and the space layout they grew from; how it is organised and the version log are in
[ONSHAPE.md](ONSHAPE.md). This folder holds what is exported from it, with the Onshape version id each export
came from. Constraints and the mass budget: [docs/mechanical.md](../docs/mechanical.md).

## Folders

`stl/`, `optics/` and `rig/` are planned; the rest exist.

```text
mechanical/
  ONSHAPE.md      how the model is organised: part studios, assemblies, variables, version log
  onshape/        the scripts and FeatureScript that build the parts, the assembly, the layout, the drawings and the board files
  ecad/           board outlines (DXF) and interface files (JSON) for KiCad, one set per board
  stl/            printable parts, exported from a named Onshape version
  optics/         eyepiece and lens prescriptions, ray-trace files
  rig/            bench fixtures: latency rig, calibration target, prototype mount
```

## Assemblies to model

| Assembly | Stage | Contents |
|---|---|---|
| Bench mount | Prototype | One pod (lens, sensor, display, eyepiece on one axis) with the Boson beside it |
| Latency rig | Prototype | LED and hot resistor in front, photodiode on the eyepiece |
| Calibration target | Prototype | Metal plate with a hole grid over a warm backing |
| Eye pod (modelled, v0.2) | Final | Rigid carrier for lens, sensor board, display board, eyepiece, dioptre adjustment |
| Bridge (modelled, v0.2) | Final | Two pods with 58-72 mm interpupillary adjustment, thermal core on the centreline, main board, helmet shoe |
| Battery pack (modelled, v0.2) | Final | Cells, board E, rear helmet mount |

## Rules

- Every change is a new Onshape version, and exports here name that version.
- Bought parts (core, lenses, panels, cells, fasteners) are in the model with part number and source.
- Each KiCad board's STEP goes back into the assembly for an interference check before the board is released.

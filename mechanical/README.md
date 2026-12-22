# Mechanical

**Source of truth: the Onshape model**
([document](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/46ec84ef49291b50b29a1805)).
It holds the head unit and battery pack as real parts, and the helmet they are worn on (v0.10, 2026-12-22); how it is organised and the version log are in
[ONSHAPE.md](ONSHAPE.md). This folder holds what is exported from it, with the Onshape version id each export
came from. Constraints and the mass budget: [docs/mechanical.md](../docs/mechanical.md).

## Folders

`rig/` is planned; the rest exist.

```text
mechanical/
  ONSHAPE.md      how the model is organised: part studios, assemblies, variables, version log
  onshape/        the scripts and FeatureScript that build and check the parts, the assembly and the board files
  ecad/           board outlines (DXF) and interface files (JSON) for KiCad, one set per board
  parts/          STEP files of the parts to make, with drawings for the metal ones
  helmet/         the head, the helmet and the mount in 3D, and the check of the room around the goggle
  optics/         eyepiece designs, the ray-trace scripts, the illuminator's beam, and the results
  views/          draws the exploded views, the pictures of the building steps and the films from docs/viewer/goggle.glb
  rig/            bench fixtures: latency rig, calibration target, prototype mount
```

## Assemblies to model

| Assembly | Stage | Contents |
|---|---|---|
| Bench mount | Prototype | One camera, the Boson beside it, and one ready-made screen module behind them |
| Latency rig | Prototype | LED and hot resistor in front, photodiode on the eyepiece |
| Calibration target | Prototype | Metal plate with a hole grid over a warm backing |
| Sensor head (modelled, v0.10) | Final | One housing for both cameras, the thermal core, main board, buttons and lights; under it the carrier for the pods, on top the bridge with the helmet shoe |
| Display pod, two (modelled, v0.10) | Final | Screen, pancake lens with focus, board D. Slides from 58 to 72 mm eye spacing |
| Battery pack (modelled, v0.10) | Final | Cells, board E, rear helmet mount |
| Goggle on the helmet (modelled, v0.10) | Final | The goggle on a Wilcox G24 and an Ops-Core FAST SF, for looks and clearance; it flips up |

## Rules

- Every change is a new Onshape version, and exports here name that version.
- Bought parts (core, lenses, panels, cells, fasteners) are in the model with part number and source.
- Each KiCad board goes through `onshape/fit.py` before it is released: checked against every part around it, then placed in the assembly.

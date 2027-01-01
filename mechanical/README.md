# Mechanical

**Source of truth: the Onshape model**
([document](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/46ec84ef49291b50b29a1805)).
It holds the head unit and battery pack as real parts, and the helmet they are worn on (v0.15.5 of 2027-01-01); how it is organised and the version log are in
[ONSHAPE.md](ONSHAPE.md). This folder holds what is exported from it, with the Onshape version id each export
came from. Constraints and the mass budget: [docs/mechanical.md](../docs/mechanical.md).

## Folders

`rig/` is planned; the rest exist.

```text
mechanical/
  ONSHAPE.md      how the model is organised: part studios, assemblies, variables, version log
  onshape/        the scripts and FeatureScript that build and check the parts, the assembly and the board files
  ecad/           board outlines (DXF) and interface files (JSON) for KiCad, one set per board
  parts/          STEP files of the parts to make, with drawings for the metal ones and the eyepiece's lens
  helmet/         the head, the helmet and the mount in 3D, and the check of the room around the goggle
  try-on/         a goggle to print and try on before any metal is cut: STL files, a project for the printer
  camera-stand/   printed parts that hold the first camera, its lens and a Raspberry Pi for the trial at night
  optics/         eyepiece designs, the ray-trace scripts, the illuminator's beam, and the results
  strength/       finite elements: water, an aircraft's hold, knocks, falls, vibration; how hard soft pads and seals are squeezed, whether the screws clamp, and a jet of hot water
  heat/           how warm everything gets, in cells of 0.5 mm; what a battery cell that fails does to the pack; the battery's hours in the cold; fog before the eyes, and freezing rain
  radio/          a radio beside the goggle: its waves in small cells, what they drive along the screens' cables, and what the goggle sends; and where a spark goes
  aiming/         a rifle with a red dot sight in front of the goggle, and the check of posture and room
  views/          draws the exploded views, the pictures of the building steps and the films from docs/viewer/goggle.glb
  rig/            bench fixtures: latency rig, calibration target, prototype mount
```

## Assemblies to model

| Assembly | Stage | Contents |
|---|---|---|
| Bench mount | Prototype | One camera, the Boson beside it, and one ready-made screen module behind them |
| Latency rig | Prototype | LED and hot resistor in front, photodiode on the eyepiece |
| Calibration target | Prototype | Metal plate with a hole grid over a warm backing |
| Sensor head (modelled, v0.15) | Final | One housing for both cameras, the thermal core, main board, buttons and lights; on top of it the carrier for the pods and the bridge with helmet shoe and battery socket |
| Display pod, two (modelled, v0.15) | Final | Screen, pancake lens with focus, board D. Slides from 58 to 72 mm eye spacing |
| Battery pack (modelled, v0.15) | Final | Four cells, board E, metal case along the back of the helmet, with two plates that blow out if a cell fails |
| Goggle on the helmet (modelled, v0.15) | Final | The goggle on a Wilcox G24 and an Ops-Core FAST SF, for looks and clearance; it flips up |

## Rules

- Every change is a new Onshape version, and exports here name that version.
- Bought parts (core, lenses, panels, cells, fasteners) are in the model with part number and source.
- Each KiCad board goes through `onshape/fit.py` before it is released: checked against every part around it, then placed in the assembly.

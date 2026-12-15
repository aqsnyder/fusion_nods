---
title: Mechanical
nav_order: 10
---

# Mechanical

The model lives in [Onshape](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/1422b3c69d62edbcfb09f954),
which is the source of truth for geometry. Exports and the board interface files go in
[`mechanical/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical). Reasoning is in sections 8.1 and
10 of the [study](01-architecture-study.md). Requirements: MEC-1 to MEC-7, DSP-3 to DSP-5.

## Architecture

- **Per eye, one rigid pod:** eyepiece axis, display centre and low-light lens axis are collinear.
- **Two pods on a bridge** with 58-72 mm interpupillary adjustment.
- **Thermal core fixed on the bridge centreline,** axis parallel, as low as the lens barrels allow. At 64 mm
  the gap between two 33 mm barrels is about 31 mm; at 58 mm the thermal axis has to sit 20-30 mm above (Q-19).
- **Battery pack at the rear of the helmet,** cabled to the head unit.

The prototype is a printed bench mount: one pod, with the Boson directly above or beside the lens, 28-32 mm
away.

## Constraints for the model

| Area | Constraint |
|---|---|
| Eye | Eye relief 20-25 mm from the last eyepiece surface; exit pupil 8 mm or more; dioptre travel about 1.8 mm |
| Low-light lens | C or CS mount (Q-22); focus reachable from outside, or fixed at hyperfocal (about 5 m at f/1.4) |
| Thermal lens | Protrudes through the housing; seal on its barrel; no window |
| Balance | Centre of mass under 80 mm forward of the mount |
| Mount | Dovetail shoe for Wilcox G24-pattern mounts, or the PVS-14 J-arm screw interface (Q-20) |
| Heat | FPGA on a thermal pad to the housing wall; 2 W in a sealed plastic shell needs an aluminium spreader |
| Registration | Sensor boards on dowel pins, not screws alone |
| Sealing | Splash level: O-rings on lens barrels, gasketed lid; purge port optional |

## Mass budget (head unit)

{: .guess }
Estimates, to be replaced by Onshape mass properties and then by a scale.

| Item | Monocular prototype | Final binocular |
|---|---|---|
| Thermal core with lens | 30-45 g | about 70 g |
| IMX585 board | 8-12 g | 16-24 g |
| Low-light lens 12 mm f/1.4 | 60-110 g | 120-220 g |
| Display and eyepiece | 100-200 g | 60-90 g |
| Boards | 35-45 g, plus the kit off-head | 50-60 g |
| Housing | 100-140 g | 160-220 g with bridge |
| Mount shoe, fasteners, cabling, buttons | 40-50 g | 50-60 g |
| **Total** | **about 340-480 g if packaged** | **about 570-700 g** |

## MCAD and ECAD stay in step

Onshape fixes each board's outline, mounting holes, connector positions and height limits. Those are exported
into `mechanical/ecad/` and applied to the KiCad board. Each board's STEP goes back into the Onshape assembly
for an interference check. Record the Onshape version id with every export.

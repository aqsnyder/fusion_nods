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
- **Thermal core fixed on the bridge centreline, between the lenses and at eye height** (D-24). It fits at every
  setting from 58 to 72 mm with the 34 mm lenses. With the SiOnyx core and its 43 mm lenses it has to go 26 mm up.
- **Battery pack at the rear of the helmet,** cabled to the head unit.

The prototype is a printed bench mount: one pod, with the Boson directly above or beside the lens, 28-32 mm
away.

## Layout v0.1, 2026-12-22

![Side section through one eye and front view, with distances ahead of the eye](assets/img/layout.svg)

![The head unit from the front and from behind, and the battery pack](assets/img/layout-render.png)

Every bought part, board and housing is a sized block with its mass, in the Onshape tabs *Head unit layout* and
*Battery pack layout* (version `v0.1 layout`). It is a space claim, not a design of the housings. The numbers
come from one table that also drives Onshape: see
[`mechanical/ONSHAPE.md`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/ONSHAPE.md).

| Result | IMX585, 12 mm f/1.4 | SiOnyx XRB-1350S, 16 mm f/1.4 |
|---|---|---|
| Front of the lenses, ahead of the eye | 119 mm | 141 mm |
| Height of the thermal axis above the eye axis | 0 mm | 26 mm |
| Smallest gap from thermal housing to a lens, at 58 mm | 0.5 mm | 1.2 mm |
| Head-unit mass as drawn | *528 g* | *667 g* |
| With 10-15% growth | *580-610 g* | *730-770 g* |
| Balance point, ahead of the eye | 72 mm (12 mm ahead of the mount shoe) | 86 mm |
| Battery pack, two cells, without cable | *192 g* | *192 g* |

Checked at 58, 64 and 72 mm, by the script and by Onshape's own interference check: no unplanned overlaps, and
the low-light lenses block none of the thermal lens's 50 x 39 degree view.

What it settles, as proposals:

- **Thermal core between the lenses (D-24).** The parallax between thermal and low light is then horizontal only,
  which the brain reads as depth. At 58 mm the thermal housing clears the lenses by 0.5 mm, so the lenses' locking
  thumb screws have to be replaced with set screws.
- **Boards B and D stack at 4.0 mm (D-25),** on the connector the FRAMOS FSM-IMX585 module uses. That module can
  then stand in for board B in the real pod.
- **Board A lies flat in the bridge,** 64 x 42 mm. The FPGA's heat goes up through a spreader into the lid under
  the mount shoe.

What is still a guess, largest effect first:

| Guess | Value used | What replaces it |
|---|---|---|
| Eyepiece: length to the display, diameter, mass | 32 mm, 32 mm, 40 g | A ray trace (Q-21). Every millimetre here moves everything ahead of it |
| Mount shoe | 25 x 24 x 12 mm block, 25 g | Aaron's helmet mount (Q-20) |
| Clearance to the helmet brim and forehead | Bridge starts 44 mm ahead of the eye, 22 mm above it | A measurement on the helmet |
| Pod flex across the IPD slide | 14 mm wide tail, about 60 ways | Q-31 |
| Housing masses | Printed nylon, 2 mm walls | Modelled housings |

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
The final column is layout v0.1. Unsourced figures are estimates, to be replaced by modelled housings and then by a scale.

| Item | Monocular prototype | Final binocular |
|---|---|---|
| Thermal core with lens | 30-45 g | 36 g (Boson+ datasheet rev 114) |
| IMX585 board | 8-12 g | 14 g |
| Low-light lens 12 mm f/1.4 | 60-110 g | 150 g (Kowa LM12JCM catalogue, 75 g each) |
| Display and eyepiece | 100-200 g | 95 g |
| Boards | 35-45 g, plus the kit off-head | 42 g with heat plates |
| Housing | 100-140 g | 103 g with bridge |
| Mount shoe, fasteners, cabling, buttons | 40-50 g | 88 g with IPD slides and illuminator |
| **Total** | **about 340-480 g if packaged** | **528 g as drawn; 580-610 g with 10-15% growth** |

## MCAD and ECAD stay in step

Onshape fixes each board's outline, mounting holes, connector positions and height limits. Those are exported
into `mechanical/ecad/` and applied to the KiCad board. Each board's STEP goes back into the Onshape assembly
for an interference check. Record the Onshape version id with every export.

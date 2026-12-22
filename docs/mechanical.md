---
title: Mechanical
nav_order: 10
---

# Mechanical

The model lives in [Onshape](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/46ec84ef49291b50b29a1805),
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

## The model, v0.2, 2026-12-22

![The goggle from the front, from behind and from below, and the battery pack](assets/img/goggle-render.png)

The head unit and the battery pack are modelled as real parts with materials, part numbers, screws, dowels and seals: 181
parts in one Onshape assembly, *Goggle*. The pods slide on their rods and stop at 58 and 72 mm. How it is built and
changed: [`mechanical/ONSHAPE.md`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/ONSHAPE.md).

![Sections through one eye and through the thermal core, with distances ahead of the eye](assets/img/section.svg)

| Unit | How it is made |
|---|---|
| Eye pod, the same part for both eyes | One machined 6061 body from the C-mount thread to the eyepiece, so the sensor, display and lens cannot move apart. Boards B and D and the display carrier stack on four M1.6 screws. Two 1.5 mm dowels locate the sensor board and the display (MEC-6). The eyepiece cell focuses on an M34 x 1 thread |
| Bridge | Machined tray and lid with a gasket. Holds board A, buttons and illuminator. Each pod slides on two 3 mm ground pins and is locked by a nylon-tipped M2.5 screw. The lid is the FPGA's heat sink: chip, 0.5 mm pad, lid, mount shoe (MEC-7) |
| Thermal core | Aluminium sleeve with an O-ring on the lens barrel, screwed to the bridge from inside. A block on the rear cover takes the heat from the lower half of the core's rear face; board C sits behind the upper half |
| Battery pack | MJF nylon tray and lid, two hooks and two screws, gasket, USB-C at the bottom, loops for the helmet's webbing |
| Helmet mount | Wilcox G24 on an Ops-Core helmet (D-27), through a bought dovetail shoe on the lid |

| Result | IMX585, 12 mm f/1.4 |
|---|---|
| Head-unit mass, every modelled part | *535 g* |
| With wiring, adhesive, coatings and small components | *560-590 g* |
| Balance point | 71 mm ahead of the eye, 7 mm ahead of the mount shoe's centre (MEC-3 allows 80 mm) |
| Size | 102 mm wide at 64 mm eye spacing, 63 mm high, front of the lenses 119 mm ahead of the eye |
| Smallest gap from thermal housing to a lens, at 58 mm | 0.5 mm |
| Battery pack, two cells, without cable | *179 g*, 76 x 67 x 27 mm |
| Overlaps between solids, inside each unit and at 58, 64 and 72 mm | None |

What modelling it settled or changed:

- **Board A needs two ears.** The pod flexes land above the pods, 32 mm from the centreline, exactly where the 64 mm board
  ended. It is now 80 mm wide over an 8 mm strip.
- **Board C's final form is 21 x 20 mm,** not 21 x 34, so the lower half of the core's rear face is free for the heat
  block.
- **A flat pod flex, as drawn, does not work across the slide.** It is wide in the direction the pod moves, and a flat
  flex cannot shear sideways. It needs micro-coax, or a different routing (Q-31). The slots it passes through are also
  the last unsealed openings (MEC-5).
- **The Kowa lens's locking thumb screws have to be replaced with set screws,** because of the 0.5 mm gap.

What is still a guess, largest effect first:

| Guess | Value used | What replaces it |
|---|---|---|
| Eyepiece optics | Three plain discs, 34 g, 32 mm from last surface to display | A ray trace (Q-21). Every millimetre here moves everything ahead of it |
| Clearance to the helmet brim and forehead | Bridge starts 44 mm ahead of the eye, 22 mm above it | A measurement on the helmet (Q-32) |
| Mount shoe | Screw holes on a 25.4 mm square, about 8 mm high, 14 g | The shoe in hand (Q-32). `shoe_pitch` moves the holes |
| Rear mounting holes of the Boson+ | M1.6 at 7 mm either side, 7 mm below the axis | FLIR's mechanical drawing, or the core (Q-28) |
| Battery pack position on the helmet | 210 mm behind the eyes, 40 mm above them | The helmet |

Not modelled yet: thread forms (threads are drawn at tap-drill or clear diameter), tolerances, and drawings for a machine shop.

### Space layout and the SiOnyx option

![Side section through one eye and front view, with distances ahead of the eye](assets/img/layout.svg)

The sized-block layout stays in the tabs *Head unit layout* and *Battery pack layout*. It is where a sensor or lens change is
tried first, and the only place the SiOnyx core is modelled.

| Result | IMX585, 12 mm f/1.4 | SiOnyx XRB-1350S, 16 mm f/1.4 |
|---|---|---|
| Front of the lenses, ahead of the eye | 119 mm | 141 mm |
| Height of the thermal axis above the eye axis | 0 mm | 26 mm |
| Smallest gap from thermal housing to a lens, at 58 mm | 0.5 mm | 1.2 mm |
| Head-unit mass as drawn | *527 g* | *667 g* |
| With 10-15% growth | *580-610 g* | *730-770 g* |
| Balance point, ahead of the eye | 73 mm | 86 mm |

The low-light lenses block none of the thermal lens's 50 x 39 degree view at any setting. Boards B and D stack at 4.0 mm
(D-25), on the connector the FRAMOS FSM-IMX585 module uses, so that module can stand in for board B in the real pod.

## Constraints for the model

| Area | Constraint |
|---|---|
| Eye | Eye relief 20-25 mm from the last eyepiece surface; exit pupil 8 mm or more; dioptre travel about 1.8 mm |
| Low-light lens | C or CS mount (Q-22); focus reachable from outside, or fixed at hyperfocal (about 5 m at f/1.4) |
| Thermal lens | Protrudes through the housing; seal on its barrel; no window |
| Balance | Centre of mass under 80 mm forward of the mount |
| Mount | Dovetail shoe for the Wilcox G24 (D-27) |
| Heat | FPGA on a thermal pad to the housing wall; 2 W in a sealed plastic shell needs an aluminium spreader |
| Registration | Sensor boards on dowel pins, not screws alone |
| Sealing | Splash level: O-rings on lens barrels, gasketed lid; purge port optional |

## Mass budget (head unit)

{: .guess }
The final column is model v0.2: volumes times density for made parts, catalogue masses for bought ones. The prototype column is an estimate. A scale replaces both.

| Item | Monocular prototype | Final binocular |
|---|---|---|
| Thermal core with lens | 30-45 g | 36 g (Boson+ datasheet rev 114) |
| Thermal housing, heat block, board C | with the housing | 25 g |
| Low-light lens 12 mm f/1.4 | 60-110 g | 147 g for two (Kowa LM12JCM drawing) |
| Pod bodies, eyepiece rings and cells, eyecups | 100-200 g with the display | 122 g |
| Eyepiece optics | with the above | 68 g, placeholder |
| Boards, sensors, displays, screws in the pods | 45-55 g, plus the kit off-head | 20 g |
| Bridge body and lid | 100-140 g | 75 g |
| Board A and F, rods, illuminator, buttons, fasteners, cable | 20-30 g | 27 g |
| Mount shoe and screws | 20 g | 16 g |
| **Total** | **about 340-480 g if packaged** | **535 g as modelled; 560-590 g with wiring, coatings and small parts** |

## MCAD and ECAD stay in step

Onshape fixes each board's outline, mounting holes, connector positions and height limits. Those are exported
into `mechanical/ecad/` and applied to the KiCad board. Each board's STEP goes back into the Onshape assembly
for an interference check. Record the Onshape version id with every export.

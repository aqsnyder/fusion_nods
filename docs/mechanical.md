---
title: Mechanical
nav_order: 10
---

# Mechanical

The model lives in [Onshape](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/46ec84ef49291b50b29a1805),
which is the source of truth for geometry. Exports and the board interface files go in
[`mechanical/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical). Requirements: MEC-1 to MEC-7, DSP-3 to
DSP-5. Sections 8.1 and 10 of the [study](01-architecture-study.md) reason about the earlier two-tube layout.

## Architecture

- **One machined housing on the brow** holds both low-light cameras, 62 mm apart, with the thermal core between them
  (D-29, D-41). The three can't move against each other, so one calibration holds at every eye spacing.
- **Two display pods hang under it,** one per eye, each with a screen and its pancake lens. They slide on two 3 mm pins
  from 58 to 72 mm eye spacing. The same pod serves both sides.
- **The main board lies in a bay under the cameras,** and gives its heat to the housing.
- **The battery pack sits at the rear of the helmet,** cabled to the head unit.

## The model, v0.8, 2026-12-22

![The goggle from the front, from behind and from below, and the battery pack](assets/img/goggle-render.png)

226 parts in one Onshape assembly, *Goggle*, with materials, part numbers, screws, pins, cables and seals. The pods slide on
their pins and stop at 58 and 72 mm. All five boards in it are the real ones: the KiCad layouts with every component on them. How it is
built and changed: [`mechanical/ONSHAPE.md`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/ONSHAPE.md). Where to buy each of the 65
part numbers, or who can make it:
[`bom/goggle-parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/goggle-parts.csv), which is also in the
*Vendor* and *Description* columns of the assembly's BOM table.

![Sections through one eye with its camera and through the thermal core, with distances ahead of the eye](assets/img/section.svg)

| Unit | How it is made |
|---|---|
| Sensor housing | One piece of 6061. Two camera bays, the thermal core's square bay and lens bore, the lugs for the eye-spacing pins, the seat of the mount shoe and the main board's bay, so everything that must stay aligned is cut in one part |
| Camera module, two alike | Board B screwed to the rear of a machined cell, the M16 lens threaded into its front. Focused and squared on the bench as one unit, then slid into the housing from behind and held by M2 screws from the front (MEC-6) |
| Thermal core | Slides in from behind. An O-ring in the housing seals round its lens, next to the core. Two pillars on the rear cover press on the lower half of its rear face through 0.5 mm pads and carry its heat out; the flex to board A plugs into the upper half |
| Display pod, two alike | Machined body and cover. The screen is bonded to a carrier. The three lenses sit in a cell that turns in an M36 x 0.75 thread to focus. A set screw on a nylon pellet gives the slide its drag |
| Covers | Rear, bottom and button cover, 1.2 mm aluminium. M1.6 screws all round; four M2 screws through the bottom cover clamp the main board |
| Battery pack | MJF nylon tray and lid, four screws in ears outside a foam gasket, USB-C at the bottom, loops for the helmet's webbing |
| Helmet mount | Wilcox G24 on an Ops-Core helmet (D-27), through a bought dovetail shoe on top of the housing |

| Result | |
|---|---|
| Head-unit mass, every modelled part | *370 g* |
| With wiring, adhesive, coatings and small components | *385-410 g* |
| Balance point | *51 mm ahead of the eyes and 22 mm above them, 5 mm behind the middle of the mount shoe* (MEC-3) |
| Pull on the neck against the two-tube model, v0.2 | *About half: 370 g at 51 mm, was 535 g at 71 mm* |
| Size at 64 mm eye spacing | 109 mm wide, 78 mm high, front of the thermal lens 84 mm ahead of the eyes |
| Battery pack, two cells, without cable | *181 g*, 76 x 67 x 27 mm plus the strap loops; 88 mm wide at the ears |

| Check on v0.8 | Result |
|---|---|
| Overlaps between solids, inside each unit and at 58, 64 and 72 mm | None |
| All five KiCad boards against every part around them | 482 components, none touches a part it shouldn't. The closest are 0.18 mm from the metal, and 0.10 mm from a pod cable, which bends |
| Thinnest walls | 0.40-0.50 mm in five small places: beside the USB socket, under the wire groove of the spot light, and around the screw heads of the button, bottom and pod covers. The rest is 0.55 mm or more |
| Ways in for water wider than 0.6 mm (MEC-5) | None into the housing, a pod or the battery pack |
| Putting it together, step by step, with a straight screwdriver for every screw | Every part gets in, and all three covers come off again with the pods in place |
| Focus travel of the lens cell | 1.3 mm to the screen's glass; -4 dioptres needs 0.92 mm |

The joints between the machined parts are closed with liquid gasket, and the pins are bonded in. Nothing has been put
under water yet.

## Making the parts

[`mechanical/parts/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/parts) holds what a shop needs: a STEP file
for each of the 23 parts to make, and a drawing for each of the 12 metal ones with threads, fits, tolerances, finish and the
faces to keep bare. Every hole in the STEP files is named on its drawing. The cast silicone and printed nylon parts need no drawing.

The fits that decide whether the goggle works:

| What | Fit | Why |
|---|---|---|
| Pod on its front pin | 3.010 +0.008/0 mm holes, reamed, on ground 3 mm pins; the two holes parallel within 0.02 mm | A pod must not tilt its picture by more than 3 arcminutes (MEC-2) |
| Camera modules in the housing | Seats in one plane within 0.03 mm, bores 62.00 ±0.03 mm apart | What is left is taken out by calibration (REG-1) |
| Lens thread to the sensor's seat | Square within 0.02 mm over 23.4 mm | A tilted sensor is sharp on one side only (MEC-6) |
| Lens bores to the focus thread | Coaxial within 0.05 mm | So that the picture does not wander while focusing |

Two things to do first: print a set and try it on the helmet, and measure the bought parts in the table below.

## Putting it together

![The sensor head taken apart, every part named](assets/img/exploded/head.png)

Every part is pulled out the way it is put in. The other units, the cables and a film of all steps are on
[Inside the goggle](inside.md). The boards in these pictures are the KiCad layouts with all their components.

[`together.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/onshape/together.py) takes the model apart in the
reverse of this order and reports every part and every screwdriver that is in the way. Working through the order showed four
faults that a check for overlaps can't see, all corrected in v0.6: the thermal lens's O-ring sat where the lens is too thin to touch it, the cable to
board F had no slack to be plugged in, the battery lid could not be unhooked with the cells in place, and its solid rubber gasket
needed more force than nylon can take.

**Each camera module.** Film FN-123 and board B on the rear of the cell, lens from the front. Focus and square it on the bench.

**Each pod.**

1. The carrier goes in from the front with the screen bonded to it and a thermal pad on each of its three ribs. The screen stands
   on its head: its tail leaves at the top. The electronics turn the picture back.
2. Plug the pod cable into board D. Lead the tail down behind the carrier, up again behind the board and over the board's upper
   edge, and plug it in from above; it has to lie with its contacts towards the board. Then put the board on its posts and the
   cover on. The cover's screws hold both.
3. Turn the lens cell in from the eye's side. The set screw on its nylon pellet comes last.

**The head unit.**

1. Bond the light windows in from the front. Fit the light boards from below, the spot light from the front, the shoe on top.
2. Grease the O-ring and lay it in its groove. Plug the thermal flex into the core and push both in from behind, the flex first
   through its slot. Then pull the lens gently forward: nothing may stay pressing it towards the core.
3. Slide the camera modules in from behind, flexes plugged in. Their screws come from the front.
4. Lay the five heat pads on board A: FPGA, memory and three converters. Hold it below its bay and plug the battery cable and the
   flat cable into its upper side. The flat cable folds twice above its connector; the spare length is what lets the board hang
   outside while it is plugged. Fix the board with its two screws.
5. Plug the flat cable and the light wires into board F, put it on its posts, and close the button cover.
6. Close the rear cover with its pads.
7. Hold each pod under the housing and push its two pins in from the side.
8. Plug the three flexes and the two pod cables into board A from below, then close the bottom cover.
9. Turn each camera lens to infinity and clamp its focus ring where it touches the housing. The ring is then the stop.

To get at the core later, the rear cover comes off with the pods in place: 2 mm back, 7 mm up, then out.

**The battery pack.** Slide board E down until its USB socket is in the wall, then its two screws. The cells go in welded together,
the foam gasket goes on the tray's rim, and the lid's four screws squeeze it from 1.6 to 1.0 mm.

## How warm it gets

{: .guess }
Worked out, not measured: natural convection and radiation from the model's black outside, 178 cm2 for the housing and 68 cm2 for
each pod. The faces towards the forehead and the mount could make it 15% more.

| | Heat inside | Above the air, standing still | Above the air, 1 m/s of wind |
|---|---|---|---|
| Housing, lights off | 4.4-6.2 W | *20-27 °C* | *11-16 °C* |
| Housing, flood and spot at full power | 7.4-9.2 W | *31-38 °C* | *19-23 °C* |
| Each pod, screen at night brightness | 0.6-1.2 W | *8-15 °C* | *4-8 °C* |
| Each pod, all white at full brightness | 2.1 W | *24 °C* | *14 °C* |

On a still night at 20 °C the housing sits near 45 °C, which every part inside can take: the core's rear face may reach 80 °C. With
both lights at full power it comes close to 60 °C, too hot to keep a hand on, so the firmware should dim the lights by the
thermistor beside the left flood light. Before the boards go in, 6 W of resistors in the machined housing and a thermocouple
replace this table.

**The cameras.** Board B gives off about 1 W, most of it in the sensor. The camera cell bears on the whole front face of the board
round the sensor, 189 mm2, through a thin polyimide film that keeps the board's live tracks off the metal (FN-123). *About 1 K* is lost
along the cell and *1 to 3 K* at the flange where it meets the housing, with thermal grease there. With the cell at 45 °C the
sensor is simulated at *55 °C*. Its dark noise at that temperature is still to be measured (Q-52).

**The screens' supplies.** With an all-white picture board D gives off *about 0.5 W* of the pod's 2.1 W. Cooled by air alone it was
simulated *54 °C* above its surroundings, with a soft pad on its bare back *19 °C*. Three pads behind its converters now carry
*about 0.7 W/K* to the display carrier, more than the pad in that simulation.

**The main board.** With the housing at 57 °C, the warmest it gets in air of 30 °C with the lights off, the converter for the
FPGA's core was simulated at *114 °C* when only the FPGA lay on a pad. The housing now reaches down to five parts: the FPGA, the
memory and three converters. The hottest place left on the board is another converter at *85 °C*, or *96 °C* with both lights at
full power. 105 °C is allowed (Q-60).

## What is still a guess

{: .guess }
Largest effect first.

| Guess | Value used | What replaces it |
|---|---|---|
| Clearance to the helmet brim and forehead | Housing starts 40 mm ahead of the eye and 20 mm above it. *A first 3D model of a head and an Ops-Core FAST SF, size L, says on 2026-12-22 that this is about 10 mm too far back when the brim sits 13 mm above the eyebrow, as the manuals ask. The next version of the model moves the housing forward* | A measurement on the helmet (Q-32) |
| Low-light lens | 18 mm head, 30 mm from the image to its front rim, 13 g, from the maker's drawing of a shorter lens in the same series | The lens in hand (Q-34) |
| Thermal lens | A plain 20.0 mm cylinder, from the core's front to the lens's end. The O-ring sits 1.9 to 3.9 mm ahead of the core | FLIR's mechanical drawing, before the housing is cut (Q-28) |
| Temperature of the housing | 20 to 27 °C above still air with the lights off | Resistors and a thermocouple in the machined housing |
| Pancake lens | Its traced prescription, 15 g per eye, without the maker's edge shapes | A lens maker's drawing (Q-21) |
| Mount shoe | Screw holes on a 25.4 mm square, about 8 mm high, 14 g | The shoe in hand (Q-32). `shoe_pitch` moves the holes |
| Mass of the boards' small parts | A few percent of the total | A scale |
| Battery pack position on the helmet | 210 mm behind the eyes, 40 mm above them | The helmet |

The SiOnyx core does not fit this head unit: the 16 mm f/1.4 lens found for its 1" sensor weighs about 150 g per eye. It
stays a candidate for the bench comparison (D-21, Q-27).

## Constraints for the model

| Area | Constraint |
|---|---|
| Eye | Eye relief 20 mm from the lens's flat face; pods from 58 to 72 mm; the lens moves 0.23 mm per dioptre |
| Low-light lens | M16 x 0.5, 6H thread in the cell; focus by turning the lens from the front, locked by the focus ring |
| Thermal lens | Through the front wall, sealed round the lens next to the core, as the datasheet asks for small lenses; no window, because glass blocks long-wave infrared |
| Registration | Cameras and core in one part (REG-1 calibrates what is left). A pod must not tilt its picture by more than 3 arcminutes as it slides (MEC-2), so its two pins are ground and run in reamed holes |
| Balance | Centre of mass under 80 mm forward of the mount |
| Mount | Dovetail shoe for the Wilcox G24 (D-27) |
| Heat | FPGA and memory on 0.7 mm pads to bosses under the housing's ceiling, three converters beside them on 0.75 mm pads, light drivers on a 2.4 mm pad to its side, thermal core on the rear cover, each screen's supplies on three 0.8 mm pads to the display carrier (MEC-7) |
| Sealing | Splash level (MEC-5): O-rings on the three lenses, silicone seals on every cable and USB socket, liquid gasket in the joints |

## Mass budget (head unit)

{: .guess }
Model v0.8: volume times density for made parts, catalogue masses for bought ones. A scale replaces both.

| Item | Mass |
|---|---|
| Sensor housing | 92 g |
| Rear, bottom and button covers, spot light barrel | 22 g |
| Thermal core with lens | 36 g ([Boson+ datasheet rev 114](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf)) |
| Two camera modules: cell 12 g, lens 13 g, focus ring, board, sensor and screws 6 g each | 62 g |
| Two pods: body, cover, carrier and cell 31 g, lens 15 g, eyecup 4 g, screen, board, pads and screws 5 g each | 111 g |
| Eye-spacing pins | 8 g |
| Boards A, C, F, flexes, cables, lights, pads, buttons, seals | 20 g |
| Housing screws | 4 g |
| Mount shoe with its screws | 16 g |
| **Total** | **370 g as modelled; 385-410 g with wiring, coatings and small parts** |

## MCAD and ECAD stay in step

Onshape fixes each board's outline, mounting holes, connector positions and height limits.
[`boards.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/onshape/boards.py) reads them out of the model
into `mechanical/ecad/`, with the Onshape version they came from, and the KiCad board starts from those files.

[`fit.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/onshape/fit.py) brings the finished board back. It checks
each component's 3D model against every part of the goggle around it, then puts the board with all its components into the
Onshape assembly. Its first run on the real boards found the corners of board B 0.9 mm too square for the camera bay and a
connector of board F resting on a housing post; both are fixed.

| Board | Components checked | Closest to a part it must not touch |
|---|---|---|
| A, main | 232 | 0.15 mm, U16 to a pod cable, which bends; 0.18 mm, USB-C socket to the housing |
| B, camera sensor | 67 | More than 0.5 mm |
| D, screen | 71 | 0.10 mm, capacitors to the pod cable, which bends |
| E, battery | 61 | 0.30 mm, USB-C socket to the tray |
| F, buttons and light drivers | 51 | 0.28 mm, light connector to the housing |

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

- **One machined housing ahead of the helmet's brim** holds both low-light cameras, 62 mm apart, with the thermal core between
  them (D-29, D-41). The three can't move against each other, so one calibration holds at every eye spacing.
- **Two display pods hang behind and under it,** one per eye, each with a screen and its pancake lens. They slide on two 3 mm pins
  from 58 to 72 mm eye spacing. The pins sit in a carrier of their own, which is screwed under the housing (D-56). The same pod
  serves both sides.
- **The main board lies in a bay under the cameras,** and gives its heat to the housing.
- **The helmet mount holds it from above,** by a bought dovetail shoe on a small bridge.
- **The battery pack sits at the rear of the helmet.** Its cable unplugs at the goggle (D-57).

## The model

![The goggle from the front, from behind and from below, and the battery pack](assets/img/goggle-render.png)

Version v0.10 of 2026-12-22: 247 parts in one Onshape assembly, *Goggle*, with materials, part numbers, screws, pins, cables and seals. The pods slide on
their pins and stop at 58 and 72 mm. All five boards in it are the real ones: the KiCad layouts with every component on them. A second
assembly, *Goggle on the helmet*, hangs the goggle on its mount and lets it flip up. How it is
built and changed: [`mechanical/ONSHAPE.md`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/ONSHAPE.md). Where to buy each of the 72
part numbers, or who can make it:
[`bom/goggle-parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/goggle-parts.csv), which is also in the
*Vendor* and *Description* columns of the assembly's BOM table.

![Sections through one eye with its camera and through the thermal core, with distances ahead of the eye](assets/img/section.svg)

| Unit | How it is made |
|---|---|
| Sensor housing | One piece of 6061. Two camera bays, the thermal core's square bay and lens bore and the main board's bay, so everything that must stay aligned is cut in one part |
| Pod carrier | A bar behind the housing with four lugs for the eye-spacing pins. Two dowel pins set it square to the cameras and four M2.5 screws from below hold it |
| Mount bridge | A plate on top of the housing that carries the mount shoe forward, its middle 37 mm ahead of the housing's rear face, over the lenses |
| Camera module, two alike | Board B screwed to the rear of a machined cell, the M16 lens threaded into its front. Focused and squared on the bench as one unit, then slid into the housing from behind and held by M2 screws from the front (MEC-6) |
| Thermal core | Slides in from behind. An O-ring in the housing seals round its lens, next to the core. Two pillars on the rear cover press on the lower half of its rear face through 0.5 mm pads and carry its heat out; the flex to board A plugs into the upper half |
| Display pod, two alike | Machined body and cover. The screen is bonded to a carrier. The three lenses sit in a cell that turns in an M36 x 0.75 thread to focus. A set screw on a nylon pellet gives the slide its drag |
| Covers | Rear, bottom and button cover, 1.2 mm aluminium. M1.6 screws all round; four M2 screws through the bottom cover clamp the main board |
| Battery socket | Four contacts, bolted into an end plate of 17 x 17 mm that closes a short tube on the housing's right side. Six wires go on to board A. Another connector needs only another plate (D-58) |
| Battery pack | MJF nylon tray and lid, four screws in ears outside a foam gasket, USB-C at the bottom, loops for the helmet's webbing |
| Helmet mount | Wilcox G24 on an Ops-Core FAST SF, size L (D-27), through a bought dovetail shoe on the bridge |

| Result | |
|---|---|
| Head-unit mass, every modelled part | *414 g with the battery plug in it, 408 g without* |
| With wiring, adhesive, coatings and small components | *430-455 g* |
| Balance point | *67 mm ahead of the eyes and 23 mm above them, 4 mm ahead of the mount's hinge* (MEC-3) |
| Pull on the neck | *414 g at 67 mm: about 27% less than an AN/PVS-31A, and as much less than the two-tube model, v0.2, with 535 g at 71 mm* |
| Size at 64 mm eye spacing | 119 mm wide, 145 mm with the battery plug in, 84 mm high with the shoe. The front of the thermal lens stands 104 mm and of the shoe 123 mm ahead of the eyes |
| Battery pack, two cells, without cable | *181 g*, 76 x 67 x 27 mm plus the strap loops; 88 mm wide at the ears |

| Check on v0.10 | Result |
|---|---|
| Overlaps between solids, inside each unit and at 58, 64 and 72 mm | None |
| All five KiCad boards against every part around them | 485 components, none touches a part it shouldn't. The closest are 0.18 mm from the metal, and 0.10 mm from a pod cable, which bends |
| Thinnest walls | 0.40-0.50 mm in five small places: beside the USB socket, under the wire groove of the spot light, and around the screw heads of the button, bottom and pod covers. The rest is 0.55 mm or more |
| Ways in for water wider than 0.6 mm (MEC-5) | None into the housing, a pod or the battery pack |
| Putting it together, step by step, with a straight screwdriver for every screw | Every part gets in, and all three covers come off again with the pods in place |
| Focus travel of the lens cell | 1.3 mm to the screen's glass; -4 dioptres needs 0.92 mm |

The joints between the machined parts are closed with liquid gasket, and the pins are bonded in. Nothing has been put
under water yet.

## On the helmet

![The goggle on a head with an Ops-Core FAST SF and a Wilcox G24, every part named](assets/img/exploded/worn.png)

The gear is what U.S. special operations forces wear: an Ops-Core FAST SF, size L, with a Wilcox L4 G24. The head is the medium
test head of the NIOSH, scaled to 57.8 cm. Neither maker publishes a drawing, so the helmet is laid over the head with the maker's
shell thickness, area and pads, and the mount is measured on photographs. Every number with its source:
[`mechanical/helmet/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/helmet). A photograph of an AN/PVS-31A being worn
puts the brim within 2 mm of this model's.

**The helmet moved the goggle.** Up to v0.8 the housing began 40 mm ahead of the eyes and the shoe stood at 56 mm. With the brim
where the manuals ask for it, half an inch above the eyebrow, brim and housing ran into each other. The mount was the bigger fault: a G24
reaches no closer than about 92 mm ahead of the eyes. In v0.9 the housing begins at 60 mm and the shoe stands at 97 mm. The pods stay
where they were, on a carrier of their own, and the mount bridge reaches forward over the lenses. No board changed.

![Cut through the left eye: eye, lenses, brim, mount](assets/img/exploded/cut-worn.png)

{: .guess }
Checked in 3D by [`helmet.py --check`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/helmet/helmet.py) on one head
of medium size. Helmet and mount are known to 2 or 3 mm.

| Room | Result |
|---|---|
| Goggle to the brim | *12 mm* |
| Goggle to the face, but for the soft eyecups | *2.4 mm at 64 mm eye spacing*, beside the nose. At 58 mm a lens cell just touches this head, whose own eyes are about 62 mm apart |
| Low-light cameras past the mount | Free over the whole 72 x 49° by *3 mm*. Past goggle and helmet the edge of the picture just clears the shoe's screws |
| Thermal camera | Free by *3 mm* |
| Brim 13, 19 or 25 mm above the eyebrow | The mount reaches the goggle at all three. At 25 mm it is fully back and the lenses stand 0.3 mm further from the eye |
| Flipping up, 130° | The nearest it comes to face, helmet or mount is *5 mm* at the start and *21 mm* at the top |

![Flipped up, seen from the wearer's right](assets/img/exploded/worn-up.png)

**The battery cable** plugs into the goggle on the wearer's right, points up beside the eyepiece, runs over the helmet under three
clips and ends at the bottom of the pack: *0.49 m* in all, *100 mm* of it loose beside the mount's hinge. When the goggle flips up the
loose end bends along, never tighter than *20 mm*. The clips can be hook and loop, as sold for the battery cables of other goggles.

![The battery plug, the screws, ring nut and end plate of its socket, the socket with its wires, the housing and board A, pulled apart](assets/img/exploded/plug.png)

**The plug** sits where an AN/PVS-31A has its own (D-57), so the goggle comes off the helmet clean. That goggle's cable has an
[angled Fischer UltiMate plug with four contacts](https://spartanat.com/en/review-l3-pvs-31-battery-pack) at
[both ends](https://www.customnightvision.com/product/nocturn-industries-bat-pack-battery-pack-with-cable/). Ours is the smallest of the
same series with four contacts (D-58):

- **Its key is another one,** so our 8.4 V can't reach a PVS-31A, and that goggle's pack can't reach ours.
- **The live contacts are the female ones,** in the plug on the cable. The pins stand in the goggle, which has no voltage of its own there.
- **It is watertight either way:** the [socket](https://rodantech.com/product/fischer-connectors-ur02w07-m004s-bk1-e2ab/) is sealed
  by itself, and the plug seals on it.
- **It looks sideways, and the elbow turns the cable up.** That needs the shortest loose cable. A socket that looks up needs 140 to 180 mm,
  one that looks back 180 mm or more.
- **It stands out:** 90 mm to the right of the middle, 36 mm further than the eyepiece and *15 mm* less than the helmet.

**The balance.** An AN/PVS-31A weighs [less than 450 g](https://www.l3harris.com/sites/default/files/2020-09/cs-ivs-an-pvs-31a-bnvd-datasheet_0.pdf),
and *its middle stands about 84 mm ahead of the eyes*, read off side photographs. This goggle's 414 g
at 67 mm pull *about 27% less*, and still a fifth less with wiring and coatings. The battery pack hangs 213 mm behind the eyes and pulls the other way, as the PVS-31A's does.

## Making the parts

[`mechanical/parts/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/parts) holds what a shop needs: a STEP file
for each of the 25 parts to make, and a drawing for each of the 15 metal ones with threads, fits, tolerances, finish and the
faces to keep bare. Every hole in the STEP files is named on its drawing. The cast silicone and printed nylon parts need no drawing.

The fits that decide whether the goggle works:

| What | Fit | Why |
|---|---|---|
| Pod on its front pin | 3.010 +0.008/0 mm holes, reamed, on ground 3 mm pins; the two holes parallel within 0.02 mm | A pod must not tilt its picture by more than 3 arcminutes (MEC-2) |
| Camera modules in the housing | Seats in one plane within 0.03 mm, bores 62.00 ±0.03 mm apart | What is left is taken out by calibration (REG-1) |
| Lens thread to the sensor's seat | Square within 0.02 mm over 23.4 mm | A tilted sensor is sharp on one side only (MEC-6) |
| Lens bores to the focus thread | Coaxial within 0.05 mm | So that the picture does not wander while focusing |
| Pod carrier on the housing | Two 2 mm dowel pins, pressed into the carrier, loose by 0.04 to 0.07 mm in the housing; flat faces, screwed together | It comes off and goes back without force, and turns by no more than *7 arcminutes*. That moves both eyes' pictures alike, by 4 pixels at most |

Two things to do first: print a set and try it on the helmet, and measure the bought parts in the table below. The mount shoe comes
first of these: the bridge's four threads follow its holes.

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

1. Hang both pods on the carrier: each from below, then its two pins from the side.
2. Bond the light windows into the housing from the front. Fit the light boards from below and the spot light from the front.
3. Grease the O-ring and lay it in its groove. Plug the thermal flex into the core and push both in from behind, the flex first
   through its slot. Then pull the lens gently forward: nothing may stay pressing it towards the core.
4. Slide the camera modules in from behind, flexes plugged in. Their screws come from the front.
5. Solder the six wires to the battery socket on the bench and bolt it into its plate. Push it into the housing from the side, wires
   first, and fix the plate with its four screws.
6. Lay the five heat pads on board A: FPGA, memory and three converters. Hold it below its bay and plug the battery wires and the
   flat cable into its upper side. Both have spare length, so that the board can hang outside while it is plugged, and fold up beside
   it. Fix the board with its two screws.
7. Plug the flat cable and the light wires into board F, put it on its posts, and close the button cover.
8. Close the rear cover with its pads.
9. Bring the carrier with both pods up from below. Its two dowels find the housing, its four screws hold it.
10. Plug the three flexes and the two pod cables into board A from below, then close the bottom cover.
11. Screw the mount bridge on top of the housing, and the shoe onto the bridge.
12. Turn each camera lens to infinity and clamp its focus ring where it touches the housing. The ring is then the stop.

To get at the core later, the rear cover comes off with the pods in place: 2 mm back, 7 mm up, then out. Or both pods come off
first with their carrier, by four screws; the dowels put it back in the same place.

**The battery pack.** Slide board E down until its USB socket is in the wall, then its two screws. The cells go in welded together,
the foam gasket goes on the tray's rim, and the lid's four screws squeeze it from 1.6 to 1.0 mm.

## How warm it gets

{: .guess }
Worked out, not measured: natural convection and radiation from the model's black outside, 178 cm2 for the housing and 68 cm2 for
each pod. The faces towards the helmet and the mount could make it 15% more. The carrier, the bridge and the battery socket's seat
are newer than this estimate; they cool a little too and are not counted.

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
| Mount shoe | Screw holes *25.4 mm apart across and 19.5 mm front to back*, read off a seller's photographs to 0.5 mm. The four threads of the bridge follow them | The shoe in hand, before the bridge is cut (Q-32) |
| Clearance to helmet, mount and face | *12 mm to the brim, 2.4 mm to the nose*, from a modelled helmet on one medium head | A printed goggle on the real helmet (Q-32) |
| Low-light lens | 18 mm head, 30 mm from the image to its front rim, 13 g, from the maker's drawing of a shorter lens in the same series | The lens in hand (Q-34) |
| Thermal lens | A plain 20.0 mm cylinder, from the core's front to the lens's end. The O-ring sits 1.9 to 3.9 mm ahead of the core | FLIR's mechanical drawing, before the housing is cut (Q-28) |
| Temperature of the housing | 20 to 27 °C above still air with the lights off | Resistors and a thermocouple in the machined housing |
| Battery socket and plug | Lengths and masses by the maker's tables, whose letters no public page explains. Behind its plate the socket could be 1.5 mm longer than modelled | The maker's drawings, before the housing and the plate are cut (Q-72) |
| Pancake lens | Its traced prescription, 15 g per eye, without the maker's edge shapes | A lens maker's drawing (Q-21) |
| Mass of the boards' small parts | A few percent of the total | A scale |
| Battery pack position on the helmet | 213 mm behind the eyes, its bottom level with them | The helmet |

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
| Mount | Dovetail shoe for the Wilcox G24 (D-27), its dovetail *91 to 124 mm ahead of the eyes and 53 mm above them*: what the mount reaches |
| Helmet | *Nothing solid behind 60 mm ahead of the eyes and above 27 mm*: there is the brim |
| Heat | FPGA and memory on 0.7 mm pads to bosses under the housing's ceiling, three converters beside them on 0.75 mm pads, light drivers on a 2.4 mm pad to its side, thermal core on the rear cover, each screen's supplies on three 0.8 mm pads to the display carrier (MEC-7) |
| Sealing | Splash level (MEC-5): O-rings on the three lenses, silicone seals on every fixed cable and USB socket, a battery socket that is sealed by itself, liquid gasket in the joints |

## Mass budget (head unit)

{: .guess }
Model v0.10: volume times density for made parts, catalogue masses for bought ones. A scale replaces both. The rows are rounded and add
up to 2 g more.

| Item | Mass |
|---|---|
| Sensor housing | 92 g |
| Pod carrier | 20 g |
| Mount bridge | 13 g |
| Rear, bottom and button covers, spot light barrel, socket plate | 24 g |
| Thermal core with lens | 36 g ([Boson+ datasheet rev 114](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf)) |
| Two camera modules: cell 12 g, lens 13 g, focus ring, board, sensor and screws 6 g each | 62 g |
| Two pods: body, cover, carrier and cell 31 g, lens 15 g, eyecup 4 g, screen, board, pads and screws 5 g each | 110 g |
| Eye-spacing pins | 8 g |
| Boards A, C, F, flexes, cables, lights, pads, buttons, seals | 19 g |
| Battery socket with its wires 3 g, battery plug 6 g | 9 g |
| Housing screws | 7 g |
| Mount shoe with its screws | 16 g |
| **Total** | **414 g as modelled; 430-455 g with wiring, coatings and small parts** |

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
| A, main | 235 | 0.15 mm, U16 to a pod cable, which bends; 0.18 mm, USB-C socket to the housing |
| B, camera sensor | 67 | More than 0.5 mm |
| D, screen | 71 | 0.10 mm, capacitors to the pod cable, which bends |
| E, battery | 61 | 0.30 mm, USB-C socket to the tray |
| F, buttons and light drivers | 51 | 0.28 mm, light connector to the housing |

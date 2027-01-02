---
title: Mechanical
nav_order: 10
---

# Mechanical

The model lives in [Onshape](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/46ec84ef49291b50b29a1805),
which is the source of truth for geometry. Exports and the board interface files go in
[`mechanical/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical). Requirements: MEC-1 to MEC-7, DSP-3 to
DSP-5, ENV-1 to ENV-18. What it has to survive is on its own page, [Toughness](toughness.md). Sections 8.1 and 10 of the
[study](01-architecture-study.md) reason about the earlier two-tube layout.

## Architecture

- **The cameras stand level with the eyes** and look out ahead of them (D-59), so what you see appears where it is, and a red dot works on
  [ordinary mounts](aiming.md).
- **One machined housing holds both low-light cameras,** 62 mm apart, with the thermal core between them (D-29, D-41). The three can't move against
  each other, so one calibration holds at every eye spacing.
- **Two display pods hang behind it,** one per eye, each with a screen and its pancake lens. They slide on two 3 mm pins
  from 58 to 72 mm eye spacing. The pins sit in a carrier of their own, which is screwed to the housing's top (D-56). The same pod serves both sides.
- **The main board lies in a bay under the cameras,** and gives its heat to the housing.
- **The helmet mount holds it from above,** by a bought dovetail shoe on a bridge. The battery cable plugs into that bridge, under the mount's arm (D-65).
- **The battery pack sits at the rear of the helmet:** four cells in a metal case that follows the helmet's curve (D-60, D-67).

## The model

![The goggle from the front, from behind and from below, and the battery pack](assets/img/goggle-render.png)

Version v0.15 of 2026-12-31: 294 parts in one Onshape assembly, *Goggle*, with materials, part numbers, screws, pins, cables and seals. The pods slide on
their pins and stop at 58 and 72 mm. All five boards in it are the real ones: the KiCad layouts with every component on them. A second
assembly, *Goggle on the helmet*, hangs the goggle on its mount and lets it flip up. How it is
built and changed: [`mechanical/ONSHAPE.md`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/ONSHAPE.md). Where to buy each of the 112
part numbers, or who can make it (three only for the [other pod](#the-pod-for-the-ready-made-eyepiece)):
[`bom/goggle-parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/goggle-parts.csv), which is also in the
*Vendor* and *Description* columns of the assembly's BOM table.

In v0.14 seals, screws, threads and pads fitted as drawn, but not at every size that the drawings allowed. v0.15 cures that. Where a section below has the older numbers beside the new ones, they say why a
part looks as it does. The low-light lens still has its maker's sizes, not measured ones, so **no metal is cut yet** (Q-34).

![Sections through one eye with its camera and through the thermal core, with distances ahead of the eye](assets/img/section.svg)

| Unit | How it is made |
|---|---|
| Sensor housing | One piece of 6061. Two camera bays, the thermal core's square bay and lens bore and the main board's bay, so everything that must stay aligned is cut in one part |
| Pod carrier | 7075. A hollow bar on the housing's top with lugs behind it for the eye-spacing pins. Two dowel pins set it square to the cameras. Four titanium screws from above hold it: two M3 behind, where [a fall](toughness.md#what-gives-in-a-fall) pulls hardest, and two M2.5 in front |
| Mount bridge | 7075. It carries the mount shoe forward and up, its middle 99 mm ahead of the eyes and 50 mm above them. Its neck and head are hollow: the battery socket sits in the head, its wires run down the neck. Its foot leans on a low ridge of the housing, for a [fall onto the shoe](toughness.md#what-gives-in-a-fall) (D-147) |
| Camera module, two alike | Board B screwed to the rear of a machined cell, the M16 lens threaded into its front. Focused at 12 m and squared on the bench as one unit (MEC-6), then slid into the housing from behind and held by one nut from the front. Its sapphire window sits in a cap of its own |
| Thermal core | Slides in from behind. An O-ring closes round its lens, behind the germanium window. Two pillars on the rear cover press on the lower half of its rear face through soft pads, 1 mm thick in 0.7 mm of room, and carry its heat out; the flex to board A plugs into the upper half |
| Display pod, two alike | Machined body and cover. The screen sits on a carrier, in heat paste. The three lenses sit in a cell that turns in an M37 x 0.75 thread to focus, with an O-ring behind it. The soft eyecup is the ring for the fingers, and its lip [keeps sand out](toughness.md#in-dust-and-sand) of the thread (D-138). A set screw on rubber and a nylon pellet gives the slide its drag |
| Covers | Rear, bottom and pods 1.2 mm, thinner between their ribs, buttons 1.8 mm. Each plugs into its opening with a rim that carries an O-ring; the screws stand outside the ring |
| Lens flaps | Nylon, one before each camera: the right one with a 1.5 mm hole for [iron sights](aiming.md#iron-sights-and-the-flaps), the left one with a [near lens](low-light.md#close-work) for hands and maps (D-83). Either fits either side. They turn on shoulder screws, a spring holds them where they are put, and open they lie flat over the housing's front |
| Battery pack | Tray and lid milled from 6061, bent along the helmet. Four 21700 cells, each in a sleeve of mica paper, board E, a USB-C socket under a screw cap, a valve that lets air out, and two plates that fly off when [a cell fails](power.md#if-a-cell-fails). Hook and loop holds it on the helmet |
| Helmet mount | Wilcox G24 on an Ops-Core FAST SF, size L (D-27), through a bought dovetail shoe on the bridge |

| Result | |
|---|---|
| Head-unit mass, every modelled part | *438 g with the battery plug in it, 426 g without* |
| With glue, solder and grease | *about 441 g* (MEC-1) |
| Balance point | *66 mm ahead of the eyes and 5 mm above them, 2 mm ahead of the mount's hinge* (MEC-3) |
| Pull on the neck | *438 g at 66 mm: nearly a quarter less than an [AN/PVS-31A](pvs-31a.md)* |
| Size at 64 mm eye spacing | 110 mm wide, 115 mm long, 84 mm high with the shoe. The camera windows stand 92 mm, the thermal window 104 mm and the front of the shoe 125 mm ahead of the eyes |
| Battery pack with its plug | *437 g*, 108 mm wide, 108 mm high, 37 mm deep |

| Check on v0.15 | Result |
|---|---|
| Overlaps between solids, at 58, 64 and 72 mm, flaps open to closed | None |
| All five KiCad boards against every part around them | 527 components, none touches a part it shouldn't ([the closest](#mcad-and-ecad-stay-in-step)) |
| Thinnest walls | 0.40 mm under the spot light's wire groove, 0.42 mm or more at some low lands and thin edges, 0.5 mm or more everywhere else |
| Ways in for water wider than 0.6 mm (MEC-5) | None into the housing, a pod or the battery pack |
| Putting it together step by step, a straight driver at every screw | Every part gets in, and all three covers come off again with the pods in place |
| Cutters of real length at every face of the 25 metal parts | They get everywhere but to 14 small spots, and none of these is in another part's way ([more](#can-a-cutter-get-everywhere)) |
| 20 m of water, an aircraft's hold, knocks at the mount | [Every part holds](toughness.md#strength), the battery case with the least to spare, 2.6 times, and so does [every screw](#how-tight-is-each-screw-turned) |

### The pod for the ready-made eyepiece

Until somebody makes the custom lens, the goggle can begin with [an eyepiece that can be bought](display-optics.md#the-eyepiece-that-can-be-bought) (D-152). The model draws its pod too, by one tick in the same script.

![Both pods cut open at the height of the eye, seen from above](assets/img/section-pods.svg)

| | For the custom lens | For the ready-made eyepiece |
|---|---|---|
| Body | [FN-101](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/parts/FN-101.pdf), 13.8 g | [FN-145](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/parts/FN-145.pdf), 15.4 g |
| What holds the eyepiece | A thread, M37 x 0.75, in which it turns to focus | A ledge all round its flange, 0.6 mm deep, and two screws from behind into two of its three feet. It focuses by itself |
| Against rain and dust | An O-ring behind the thread, *20 m deep* | Silicone round the flange. Not for a dive |
| Heat out of the screen | Heat paste on the carrier | *1.65 mm* of heat gel between its fins and the carrier. That adds *1 to 2 °C* |
| A pod weighs | *57.6 g* | *61.8 g*, with an eyepiece of 30 g |
| Only in this pod | The screen, the lenses with their cell and two rings, an O-ring, and the line that stops the focus | The eyepiece and the two screws |

The same in both: cover, carrier, board D, cable, seals and eyecup, and the pins, holes and slots of the slide. No part runs into another one, at any eye spacing. [Usual drills and mills](#can-a-cutter-get-everywhere) get to every face of the new body, and leave nothing standing.

- **Only the flange is held.** Between it and the tube the maker's drawing shows a gap of 0.05 mm: the tube may turn with the ring. So nothing else is clamped or glued, and the eyecup sits on the ring's knurl with a few dots of silicone.
- **The third foot gets no screw,** because no screwdriver passes the screen's tail. The ledge carries the flange there.
- **It isn't made for a fall.** At the *1,280 g* at which [the pods' carrier gives way](toughness.md#what-gives-in-a-fall), two thin screws in plastic would have to hold *380 N*.

{: .guess }
All of it goes by a drawing of ±0.3 mm. So no metal is cut before one has been measured (Q-119).

## The shape

Aaron, 2026-12-23: the design is "very blocky. this is not a bad thing necessarily but could the design be made sleeker with decisions that improve function as well? Never
sacrifice function for form" (D-63). So an edge was only rounded where that also does something: takes away what catches on a branch, spares the shop a set-up, or makes a part stronger.

| | Before | After, as of v0.14 |
|---|---|---|
| Width with the battery cable plugged in | 146 mm | *110 mm* |
| What stands out on the wearer's right | The battery plug, 36 mm beyond the pod | Nothing |
| Battery cable, in all, and loose at the hinge | 579 mm, 125 mm | *390 mm, 95 mm* |
| Sides the housing is machined from | Six | Five |
| Width of the block it is cut from | 109 mm | 100 mm |
| Load downwards at which the mount bridge starts to bend | 271 g | *360 g* |
| Weight with the plug | 447 g | *445 g* |

**What is still a box, and why:**

- **The parts inside are boxes.** The main board, 92 x 24 mm, goes in through the bottom, the thermal core is 21 mm square and the camera boards 23 mm. A round housing would be larger.
- **Seals and windows need flat faces.** The cover screws stand outside the O-rings, in the corners, so the corners have to be there.
- **A vise needs two flat sides.** Round ones need a fixture of their own for every set-up.
- **There is little left to take away.** Most walls are 0.9 to 1.2 mm thick. Rounding every outer edge saved 4 g, and [10 g](#where-the-last-10-g-came-off) came off inside.

## On the helmet

![The goggle on a head with an Ops-Core FAST SF and a Wilcox G24, every part named](assets/img/exploded/worn.png)

The gear is what U.S. special operations forces wear: an Ops-Core FAST SF, size L, with a Wilcox L4 G24. The head is the medium
test head of the NIOSH, scaled to 57.8 cm. Neither maker publishes a drawing, so the helmet is laid over the head with the maker's
shell thickness, area and pads, and the mount is measured on photographs. Every number with its source:
[`mechanical/helmet/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/helmet). A photograph of an AN/PVS-31A being worn
puts the brim within 2 mm of this model's.

**The helmet decides where the goggle can be.** The mount reaches no closer than about 92 mm ahead of the eyes, and the brim ends 48 mm ahead of them, 39 mm above. With the cameras on
the brow the housing had to stay in front of the brim. At eye height it moves in under it, 6 mm closer to the face.

![Cut through the left eye: eye, lenses, brim, mount](assets/img/exploded/cut-worn.png)

{: .guess }
Checked in 3D by [`helmet.py --check`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/helmet/helmet.py) on one head
of medium size. Helmet and mount are known to 2 or 3 mm. A [goggle to print and try on](try-on.md) finds out the rest.

| Room | Result |
|---|---|
| Goggle to the brim | *13 mm* |
| Goggle to the face, but for the soft eyecups | *2.3 mm at 64 mm eye spacing*, beside the nose. At 58 mm a lens cell just touches this head, whose own eyes are about 62 mm apart |
| Low-light cameras | Free over the whole 72 x 50° that the shorter of the [two lenses](low-light.md#the-lens) shows: *26 mm* to the mount. The picture's edge clears the goggle's own housing by *0.1 mm* |
| Thermal camera | Free by *36 mm* to the mount and *1.3 mm* to the housing |
| Brim 13, 19 or 25 mm above the eyebrow | The mount reaches the goggle at all three. At 25 mm it is nearly all the way back, 0.2 mm from its stop |
| Flipping up, 130° | The nearest it comes to face, helmet or mount is *5 mm* at the start and *16 mm* at the top |

![Flipped up, seen from the wearer's right](assets/img/exploded/worn-up.png)

**The balance.** An AN/PVS-31A weighs [less than 450 g](https://www.l3harris.com/sites/default/files/2020-09/cs-ivs-an-pvs-31a-bnvd-datasheet_0.pdf),
and *its middle stands about 84 mm ahead of the eyes*, read off side photographs. This goggle's 438 g at 66 mm pull *nearly a quarter less*. The battery pack hangs about 222 mm behind
the eyes and pulls the other way. Its 437 g take the place of dead weight: Ops-Core's own [counterweight kit](https://tnvc.com/shop/ops-core-counterweight-kit/) holds up to 385 g.

### The battery cable

The plug sits in the hollow of the mount bridge, under the mount's arm (D-65). From there the cable runs up behind the mount, over the helmet under three clips to the pack: *390 mm*
in all, *95 mm* of it loose beside the mount's hinge. When the goggle flips up the loose end bends along, never tighter than *20 mm*. The clips can be hook and loop, or the
[tube of the same stuff](https://soldiersystems.net/2017/03/24/spiritus-systems-lid-snake-v2-battery-cable-routing-tubes/) that covers the whole cable. A strip of the magnetic foil that keeps [a radio's
waves](toughness.md#in-a-radios-waves) out, 60 x 49 mm, goes three times round the cable between its first two clips. [Self-fusing silicone tape](https://www.zoro.com/i/G8512095/) over it keeps salt water off. The cable is *7 mm* thick there. Its jacket is of polyurethane on a polyether base, which bears [fuel](toughness.md#what-fuel-and-cleaners-do) and the bending at -40 °C (D-142).

![The battery plug, its socket with ring nut, wires and cap, the mount bridge and the housing, pulled apart](assets/img/exploded/plug.png)

- **Nothing stands out.** The mount's arm is above it, housing and pods are below it, the brim is behind it, and it ends 20 mm from the middle.
- **It locks.** A pull on the cable doesn't open it, a pull on its sleeve does (Q-74 asks whether it should rather let go): two fingers from the side, 6.5 mm of travel, 12 mm of room behind it.
  *With thick gloves, flip the goggle up first.*
- **The socket is changed from the front:** a screw cap, a ring nut, out it comes. The housing stays closed.
- **The smallest plug of its kind with four contacts** (D-58), a Fischer UltiMate like the
  [AN/PVS-31A's](https://spartanat.com/en/review-l3-pvs-31-battery-pack). Its key is another one, so our 8.4 V can't reach that goggle, and that goggle's pack can't reach ours.
- **The live contacts are the hidden ones.** Pins stand only where there is no voltage once the plug is out: in the goggle's socket and in the cable's end at the pack.
- **It is watertight either way:** the [socket](https://rodantech.com/product/fischer-connectors-ur02w07-m004s-bk1-e2ab/) is sealed by itself, and the plug seals on it. Its maker states
  2 m of water and leaves 20 to the application ([what falls short](toughness.md#what-falls-short)).

## Making the parts

[`mechanical/parts/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/parts) holds what a shop needs: a STEP file
for each of the 30 parts to make, and a drawing for the eyepiece's lens and each of the 25 metal ones with threads, fits, tolerances, finish and the
faces to keep bare. Every hole in the STEP files is named on its drawing. The cast silicone and the printed flaps need no drawing.

The fits that decide whether the goggle works:

| What | Fit | Why |
|---|---|---|
| Pod on its pins | Holes of 3.012 +0.015/0 mm for the front one, reamed, on ground 3 mm pins. For the rear one slots of 3.025 ±0.010 that point at the front holes, parallel to them within 0.01 mm | A pod must not tilt its picture by more than 3 arcminutes (MEC-2), nor [jam](#do-the-eyepieces-slide) |
| Camera modules in the housing | Seats in one plane within 0.03 mm, bores 62.00 ±0.03 mm apart | What is left is taken out by calibration (REG-1) |
| Lens thread to the sensor's seat | Square within 0.02 mm over 23.4 mm | A tilted sensor is sharp on one side only (MEC-6) |
| Each camera, turned about its own axis | Within 1°, its sensor's place on board B included. A dowel pin 14 mm from the axis leaves *0.3°*, the sensor on its board *0.4°* | The FPGA's memory holds only the camera rows that a straight camera needs ([picture path](picture-path.md#what-it-means-for-the-design)) |
| Lens bores to the focus thread | Coaxial within 0.05 mm | So that the picture wanders little while focusing. The lenses are smaller than their bores by up to 0.18 mm, which counts for more: photographs [push them to the middle](calibration.md#first-the-lenses-in-the-middle-of-their-eyepiece) before their glass is sealed (D-127) |
| Focus stop | Pod body: 10.34 ±0.03 mm from the display carrier's seat to its rear end. Lens cell: 3.13 ±0.03 mm from its grip to the seat of the field lens | The lens cell stops *0.22 mm* before its last lens would reach the screen |
| Pod carrier on the housing | Two 2 mm dowel pins, pressed into the carrier, loose by 0.04 to 0.07 mm in the housing; flat faces, screwed together | It comes off and goes back without force, and turns by no more than *7 arcminutes*. That moves both eyes' pictures alike, by 4 pixels at most |
| O-rings of the covers | Groove 1.40 wide and 0.70 mm deep for a 1 mm ring, +0.04 or -0.04 for each of the sizes that make it, Ra 0.8 | Squeezed by a quarter, with room to swell, and still squeezed when every size is at its worst ([why](toughness.md#how-hard-the-seals-are-squeezed)) |

Two things to do first: try the [printed goggle](try-on.md) on the helmet, and measure the bought parts in the table below. The mount shoe comes
first of these: the bridge's four threads follow its holes.

## Putting it together

![The sensor head taken apart, every part named](assets/img/exploded/head.png)

Every part is pulled out the way it is put in. All 50 steps with a picture each, and as a film: [Inside the goggle](inside.md).
[`together.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/onshape/together.py) takes the model apart in the
reverse of the same order, [opens it again](#opening-it-again), and reports every part and every screwdriver that is in the way. It finds none. What the pictures don't show:

**Every screw** gets a drop of low-strength threadlocker, [Loctite 222](https://www.henkel-adhesives.com/ca/en/product/threadlockers/loctite_222.html) or its like, so that [vibration](toughness.md#vibration) can't
turn it out. A screwdriver still can. It needs an activator, and every screw has [its torque](#how-tight-is-each-screw-turned). Not the set screw on its nylon pellet, and none near the plastic lenses: it [can crack them](https://docs.rs-online.com/dd60/0900766b801e03b5.pdf).

**Every O-ring** is measured before it goes in: one that is thinner than 0.95 mm is put aside ([why](toughness.md#how-hard-the-seals-are-squeezed)). It gets a little [grease](#glue-sealant-and-grease). **The three keys are glued to their plate by their rims,** a week before the lid goes on, with a film as thin as a finger wipes it, for its thickness adds to the [room between key and switch](#do-the-buttons-click). What comes out beside a rim is wiped off at once: the lid fits round it with *0.05 mm* to spare. From then on plate and keys are one piece. **A cable boot** whose rim, flange and bead together, is thinner than 0.85 mm is put aside (D-145).

**Each camera module.** Film FN-123 and board B on the rear of the cell, lens from the front. Focus it on the bench at 12 m and square it, then [three dots of glue](#glue-sealant-and-grease) beside the lens's head.

**Each pod.**

1. The screen stands on its head: its tail leaves at the top. The electronics turn the picture back.
2. Lead the tail down behind the carrier, up again behind board D and over the board's upper edge, and plug it in from above; it has to lie with its contacts towards the board.
3. Plug in the pod cable before the cover goes on. The cable leaves through the cover's opening. Last of all the tape comes off the sensor for damp on board D ([why](#glue-sealant-and-grease)).
4. Turn the lens cell in from the eye's side with grease on its O-ring. The set screw on its nylon pellet comes last.

**The head unit.**

1. Hang both pods on the carrier first: each from below, then its two pins from the side. Slide each along before any glue goes in: it may get tight nowhere. The glue sets with each pod in the middle of its way and [its drag screw tightened](#do-the-eyepieces-slide).
2. Windows, light boards and the spot light are bonded into the empty housing, a week before anything else goes in.
3. Grease the core's O-ring and lay it in its groove. Plug the thermal flex into the core and push both in from behind, the flex first through its slot.
4. Slide the camera modules in from behind, flexes plugged in. Their nuts come from the front.
5. Solder the six wires to the battery socket on the bench. It goes into the bridge's head from the front, wires first; its ring nut comes from behind, then the cap. Both go
   straight in, because the bridge's plate is [open ahead of them](#can-a-cutter-get-everywhere). Then the bridge goes on the housing: push it back until its foot stands against the
   ridge behind it, and only then tighten its four screws ([why](toughness.md#what-gives-in-a-fall)).
6. Measure how high the FPGA, the memory and the converters stand on board A, and cut their soft pads by it ([why](#how-the-soft-pads-are-squeezed)). Hold the board below its bay and plug the battery wires and the flat cable into its upper side. Both have spare length, so that the board can hang outside while it is plugged, and fold up beside it.
7. Fill both ends of each pod cable's boot with silicone and let it cure. *40 mm* of wire stay between it and the plug for the screen board, or a pod couldn't be drawn off its cover again. Between the fillings the wires are left *2 mm* longer than the boot, or they would pull when an eyepiece slides or a pod is [folded down](#opening-it-again). Put a bead of silicone round the face of each flange, outside the seal ([why](toughness.md#do-the-soft-seals-stay-in-their-seats)), and screw the boots to the pod covers and, from behind, to the housing while the pods lie beside it. Then lower the carrier with both pods onto the housing. The eyepieces stand in the middle of their way until the silicone has cured.
8. The bottom cover comes last. First two strips of [magnetic foil](toughness.md#in-a-radios-waves), 7 x 25 mm, go three times round each pod cable, where it will lie flat on the cover. Then plug the three flexes and the two pod cables into board A, a drop of silicone over each connector, a [bag of drying agent](#bags-of-drying-agent) beside them.
9. Leak test through the port in the bottom cover ([how](toughness.md#how-it-will-be-tested)).

**Opening it again** is described [below](#opening-it-again).

**The flaps.** The near lens goes into its flap from behind, its hollow side to the camera, bedded in silicone. Each flap then takes its shoulder screw and spring. Decide first which eye aims: the flap with the hole belongs before that one.

**The battery pack.** Slide board E down until its USB socket is in the wall, then its three screws. The cells go in welded together, each in its sleeve of mica paper, on beads of silicone, with foam at their upper ends. The two blow-out plates go in with grease and two drops of silicone. The lid's seven screws draw it onto its O-ring.

### Opening it again

The drying bags behind the screens are changed every two months, and the pods' covers look at the housing, 2 mm away. So the pods have to move. Their cables' boots are glued at both ends (D-145) and stay on, and both covers stay on the boots:

1. Pull the battery plug, and push both eyepieces to the middle of their way. Take out the four screws of the pod carrier and lift it *3 mm*, until its dowels are out.
2. Fold it back and down with both pods, like a book, a little further than a right angle (*105°*). The two boots are its spine and show the way: give in where they pull, down and towards the chin. Their ends get no more than *0.7 mm* further apart than they are, and their glue is pulled about *half as hard* as by 20 m of water ([calculated](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-boots-and-the-keys)). Nothing else holds the pods now, so keep a hand under them.
3. **For the bags:** now the screws of both covers look up. Take them out, four in each, and draw the carrier with both pods off the covers at once, the ends at the boots first, because the other ones are under the carrier's arms. The *40 mm* of cable behind each cover are just enough for that.
4. **For the thermal core or a camera** the pods stay closed. The rear cover comes off over them, and the core after it.
5. Back the same way. The dowels put the pods where they were. A look at every O-ring, a new screw for each sealing screw that was out, then the [leak test](toughness.md#how-it-will-be-tested). The pods have no port for it (Q-81).

![One pod and its boot cut through while the goggle is opened: folded down about the boot, and with the pod drawn off its cover](assets/img/opened.svg)

The bag in the housing only asks for the bottom cover, the one in the battery pack for its lid. Only a new cable asks for the boots: their frames are unscrewed and the rims cut free with a plastic blade.

## Glue, sealant and grease

{: .guess }
Chosen from the makers' data sheets on 2026-12-25 (D-115). None of it has been tried on a part of this goggle.

| Joint | What goes in | Why this one |
|---|---|---|
| **All that has to be tight:** windows, the glass in front of each eyepiece, the spot light with its lens and its wires' hole, both ends of the pod cables' boots, and the rims of boots and keys on what they lie on (D-145) | [DOWSIL 3145](https://assets.testequity.com/te1/Documents/pdf/dow-corning/Dow-Corning_DC-3145-MS-GY-10.3_Datasheet.pdf), a grey silicone from a tube | Sticks to clean metal, ceramics and glass without a primer, to silicone rubber too by [another maker's word](https://conro.com/downloads/Manuals/Momentive-RTV162-White-Electronics-Silicone-%28MIL-A-46146B%29-310ML-Cartridge-TDS.pdf) for the same kind (Q-115), gives off no acid, gives way to 670 % before it tears. Made for -45 to 200 °C |
| **What only has to stay where it is:** near lens, the ring behind each field lens, the valve's cover, two edges of each screen and of each light board, every closed connector | The same, in dots or a bead | Can be cut free again |
| Behind each screen and under the three light boards | [THERM-A-GAP GEL 30](https://datasheet.chipsfind.com/65-00-GEL30-0010-582823.pdf), a paste that conducts heat, 0.1 mm thick | It never hardens, so a screen can be changed. It holds nothing: the silicone at the edges does. Silicone alone would take weeks to cure behind a screen 21 mm wide, and make it *2 to 3 °C* warmer, a light board *9 °C* |
| Each camera's lens, once it is sharp | Three dots of [Norland NOA 61](https://shop.amstechnologies.com/media/17/ee/71/1720711611/NOA-61-TDS-Datasheet.pdf) between the lens's head and its cell | An ultraviolet lamp sets it while the test picture is still watched. Aged for a week, it bears -150 to 125 °C. Three nicks are filed into the rim of that head first, 1 mm wide and 0.4 deep, with its glass covered, so that the room behind the window [dries](toughness.md#does-it-fog-inside) |
| The four eye-spacing pins and the two dowels, in the pod carrier | [Loctite 641](https://www.silmid.com/Documents/Brochures/Loctite%20Retaining%20Compounds%202022%20(1).pdf) | Made for parts that come out again: *about 300 N* push a pin out |
| Every screw but the drag screw | Loctite 222 on a screw wiped with its activator, SF 7649 or 7240, as described [below](#how-tight-is-each-screw-turned) | A screwdriver still opens it. Without the activator it sets slowly on stainless steel, titanium and chem-filmed aluminium. It fills the whole thread, and [keeps salt water out of it](toughness.md#where-salt-water-gets-to) (D-129) |
| O-rings, and every thread that is opened again: eyepieces, caps, the cameras' ring nuts, the thermal window's ring. The pins in the pods, the dowels in the housing | [Krytox GPL 203](https://cdn.shopify.com/s/files/1/0519/4733/9937/files/Chemours_Krytox_Typical_Properties_Greases.pdf), a PFPE grease | Soft down to -60 °C. The usual GPL 205 only to -36 |
| The battery's cells (D-117) | DOWSIL 3145 again, a bead along each cell in its saddle, and three short pieces of firm [silicone foam](https://rogerscorp.com/elastomeric-material-solutions/bisco-silicones/bisco-ht-820-firm-silicone-foam), 3.2 mm thick, squeezed to 2, between their upper ends and the case, beside the way out for a [failing cell's gas](power.md#if-a-cell-fails) | Nothing else holds them lengthwise. The foam bears -55 to 200 °C and doesn't feed a fire (UL 94 V-0) |
| The FPGA and the memory, once the main board has proven itself | [Zymet UA-2605](https://www.ibselectronics.biz/datasheet/UA-2605.pdf) along their edges, cured at 130 °C | Makes a chip bear [about ten times as many falls](https://core.ac.uk/download/19159986.pdf). It stays hard up to 134 °C: a glue that softens at 30 °C [shortens the joints' life](https://nepp.nasa.gov/files/23820/12_139_JPL_Ghaffarian_BOK%20Underfill%20Optimization%20for%20FPGA%20Package%20Assembly%20jpl%20pub%2012_13%20rec%209_29_12.pdf) in heat and cold. A chip still comes off at 130 to 180 °C |

- **Clean first, grease last.** Every face that takes silicone is wiped with isopropyl alcohol and left to dry, moulded silicone too: its mould leaves a film on it. What grease has touched takes no glue any more.
- **Two threads are turned by hand all the time:** those of the eyepieces and of the charging cap. Bare aluminium [seizes on itself](https://machining-custom.com/blog/hard-anodizing-helicoid-threads.html) there, grease or not, so both sides are
  hard anodised (D-128). Before any lens goes in, turn each lens cell in and out of its pod *a hundred times* with grease. No dark dust, no rough place: then it is good.
- **Bonded parts lie for a week, the last day in a warm place, before they go in.** What silicone gives off while it cures would settle on the lenses.
- **The sensor for damp on board D has a hole on its top** (U11, D-144). Solvents can [shift what it reads, or ruin it](https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf), and DOWSIL 3145 gives off [methanol](https://www.farnell.com/datasheets/2673986.pdf) while it cures.
  So a piece of polyimide tape, 4 x 4 mm, covers it from the day on which the board arrives until the pod is closed for good. No alcohol, no varnish, no washing beside it, and its solderer has to know that too.
- **No glue on the plastic lenses of an eyepiece.** Heat makes them grow more than the metal round them, and pressure on them shows in polarised light. Only the glass in front of them is sealed, at its rim.
- **The wires of the pod cables are the weak place.** Wires this thin mostly have [a jacket of PFA](https://www.digikey.com/en/products/detail/alpha-wire/9440-WH033/6003381), and nothing sticks to PFA unless it is [etched](https://wiringharnessnews.com/?p=2486). I-PEX doesn't say what theirs is made of. If it is PFA, the filling only
  lies against the wires, and slows water down more than it stops it.
- **Colder than -45 °C,** the goal of ENV-1 and ENV-5, the silicone's maker asks for a test. Both this and the wires can be tried on two small samples, before a real part is bonded (Q-103).

All of it together costs *about $295*, without the last two rows.

## Bags of drying agent

A bag of molecular sieve lies in every closed room, or it would [fog inside](toughness.md#does-it-fog-inside) (D-135). Bags this small are only sold by the thousand, so they are made by hand.

| Where | Beads in it | Size of the bag |
|---|---|---|
| On the bottom cover, under the main board | 1 g | 27 x 13.5 x 4 mm |
| In each pod, behind the screen's board, above the upper rib of the cover | 0.3 g | 23 x 8.5 x 3 mm |
| In the battery pack, in the hollow between the two inner cells and the tray | 0.8 g | 40 x 13 x 3 mm |

- **What is in them:** [molecular sieve 3A](https://www.thermofisher.com/order/catalog/product/L05335.30), beads of 1 to 2 mm, $51 for 250 g. That is enough for *a hundred* changes.
- **The bag:** two pieces cut from a Tyvek envelope, three sides sewn or sealed with a hot iron, filled, then the fourth. Vapour goes through it, dust doesn't.
- **Bake the beads first,** spread flat, three hours at 250 °C, and let them cool in a closed jar. They take water out of the room's air at once, so a bag goes from the jar into the goggle *within ten minutes*. Its weight is written on it.
- **Dry what goes in with them.** Boards and flexes take up [0.1 to 0.9 %](https://jlcpcb.com/blog/pcb-moisture-absorption-guide) of their weight in water: finished ones lie *a day at 60 °C*. The eyepieces' lenses, plastic too, lie *a week* in a closed jar with drying agent.
- **How to get at them:** [opening it again](#opening-it-again).
- **After two weeks** the first bags are changed, because what boards and lenses still held is in them. After that every two months. Old beads are baked again, without the bag.
- **The bead round the buttons' cable** belongs to it. It goes into its slot from below, before board A comes in, and after the empty housing has passed its leak test with the button lid on. From then on the pump at the port no longer reaches the buttons' chamber, so the lid stays closed.
  Board F gets its two coats of silicone varnish by brush before it goes in.

## The case it travels in

Goggle and pack have to bear 26 falls in their closed case (ENV-8), and what they feel hangs on [how its foam is cut](toughness.md#in-its-case). So case and foam belong to the goggle like any other part (D-136).

![Goggle and battery pack standing in the foam of their case, seen from the front and above, without the lid](assets/img/case/packed.png)

- **The case:** [Nanuk T20](https://nanuk.com/products/nanuk-t20), opened at the top, 274 x 180 x 229 mm inside, 1.7 kg, watertight with a valve for the air, made for -55 to +70 °C. It costs $70 to 100 [without foam](https://www.bhphotovideo.com/c/product/1822699-REG/nanuk_t20s_000bk_0a0_t20_top_loader_hard.html/overview).
- **The foam:** closed-cell polyethylene of 2.2 lb per cubic foot, an inch thick. A [sheet of 24 x 27 inches](https://www.zoro.com/zoro-select-foamsheet-220-poly-bluecharcoal-1x24x27-5gda2/i/G0848057/), $16.39, gives six pieces of 274 x 180 mm. Nine are needed, so two sheets do.
- **The pattern:** [case-foam.pdf](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/case-foam.pdf), seven pages to print at 100 % on letter paper. The piece on the floor stays whole, the six above it get holes. Two lie glued together in the lid, and two small ones under them.

![The nine sheets of foam side by side, each with its holes, the lid turned over](assets/img/case/sheets.png)

- **Cutting:** along a ruler, with a long sharp blade. The first piece is fitted into the case before the others are cut, because a real case is rounded in its corners. Stacked, all nine have to fill its 229 mm. Contact glue or spray glue holds them, [hot glue](https://www.gluegun.com/blogs/tips-tutorials/polyethylene-foam-adhesives) only if it isn't too hot for the foam.
- **Packing:** the goggle stands on its eyepieces, flaps closed, its mount away from the latches. The pack stands beside it on its charging spout, its bulging side towards the goggle. The cable is unplugged, the caps are on battery and cable. Those for the day come off, or the eyepieces don't go into their holes. The pocket at the front takes a spare carrier for the pods, a small bag with its four screws and four for the mount's shoe, beside them a
  [canister of silica gel](https://www.luckygunner.com/silica-gel-aluminum-canister-40-gram-1), $12.50, that turns green when it wants to be baked again, and on top of all that the cable, rolled up. In a dry case the goggle's own bags last longer.
- **All together** it weighs *2.9 kg*.

## How warm it gets

The whole outside is the heat sink. In still air the housing and the screens stand *25 °C* above the air around them with a night picture, *16 °C* in a light breeze. The whole table, with
what each part allows, is on [Toughness](toughness.md#cold-and-heat). It comes from a [calculation of the whole head unit](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/heat/README.md)
in 2.3 million cells; a 9.3 W heater in the machined housing and a few thermocouples will replace it.

- **The main board** presses eight parts on the housing's ceiling through soft pads: the FPGA, the memory and six converters. On the hottest day, with the housing at 74 °C, the board's warmest place is then at *87 °C*, and every part within
  what its maker allows (Q-60). With three converters fewer, as in v0.14, it was at *103 °C*, and with a pad on the FPGA alone it would be at *117 °C*.
- **The cameras** give off about 1 W each, and their sensors stand *5 °C* above the housing. The camera cell bears on the whole front face of board B round the sensor, 189 mm², through a thin polyimide film that keeps the board's live tracks off the metal (FN-123).
- **The screens' supplies** give off *up to 0.5 W* in each pod. Three pads behind them carry it to the display carrier.
- **The infrared lights** add *5 °C* at the screens and *8 °C* in the housing, in still air. The firmware dims them by the thermistor beside the left flood light when the air is hot (ENV-1).
- **To the touch.** [US guidance](https://hf.tc.faa.gov/hfds/download-hfds/hfds_pdfs/Ch12_Personnel_safety.pdf) lets a bare hand hold metal of up to 49 °C, and touch 60 °C for a moment. With a night picture the housing gets there when still air has
  *24* and *35 °C*, or a light breeze *33* and *44 °C*. On such nights, and in frost, the goggle is handled with gloves. What touches the face is soft rubber.

## How the soft pads are squeezed

A soft pad has to touch its chip, and it must not press on it too hard. But chips don't come in one height: Efinix lets the FPGA be [1.19 to 1.40 mm](https://www.efinixinc.com/docs/titanium-packaging-ug-v6.5.pdf) high (figure 50), and for the memory and the converters only the greatest
height is known. A sheet is *10 %* thicker or thinner than it is called, and the metal is milled to 0.05 mm. A [small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-soft-pads) takes every pad at
its tightest, as usual, and at its widest, by the curves of the pads' maker. *Calculated on 2026-12-31, nothing has been squeezed yet:*

![How far each soft pad is squeezed, from the widest room to the tightest, and how hard it presses](assets/img/pads.svg)

| Pads | In v0.14 | In v0.15 (D-119) |
|---|---|---|
| FPGA, memory | A 1 mm sheet in 0.7 mm. Over a low chip *0.1 mm* of air was left. A high FPGA got *68 N*, *14 g* on each of its balls, where Intel allows [12 g](https://www.intel.com/content/www/us/en/support/programmable/articles/000077198.html) for years | The softer 2.5 mm sheet of the button board in 1.7 mm: no boss over the FPGA, a lower one over the memory. It touches the lowest chip, and a high FPGA gets *51 N*, *11 g* a ball |
| Converters | A 1 mm sheet in 0.75 mm. Over a low one *0.07 mm* of air was left | The same in 0.6 mm: always squeezed, with *4 N* at most |
| Thermal core | A 0.5 mm sheet in 0.5 mm, not squeezed at all. The core could sit loose by *up to 0.17 mm*, and tilt by as much: *six* of its pixels | A 1 mm sheet in 0.7 mm. It holds the core against its seat with *7 N* |
| Light drivers, screens' supplies, battery charger | Always squeezed, with *6 N* at most | The same |

Had all chips of a main board come out low and its sheet thin, its warmest place would have reached *118 °C* on the hottest day instead of 103, and the inside of the FPGA *99* of its 100 °C. Now the warmest place is at *87 °C* and the FPGA at *82*,
and the height of the chips hardly matters any more. The thick sheets spread as they are squeezed, so they are cut smaller than the chips: 16 x 16 mm for the FPGA, 8.5 x 9 mm for the memory.

## Does every screw clamp?

A screw that stands on the bottom of its hole feels tight and clamps nothing: its part sits loose, and the seal under it may not be pressed. In the model every screw has room before its tip. A real one has less. A countersunk head is
[smaller than its countersink](https://cdn.standards.iteh.ai/samples/57373/eec1f81ca47845038a18aa4c66b91e22/ISO-7046-1-2011.pdf) and sits deeper, a screw may be 0.2 to 0.3 mm longer than it is called, and no tap cuts to the
[bottom of a hole](https://fr.abrams-industries.com/tools/specifications/). A [small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-screws) finds 75 of the 83 in the 3D file and counts that in; the other eight, in the mount shoe, the flaps and the pods' slides, have no bottom to reach. *Calculated on 2026-12-31:*

![Room left before the tip of each kind of screw, from the worst case to what the model draws](assets/img/reach.svg)

- **Every screw clamps** as usual (D-121). At the very worst those of the boots' frames and the key plate touch the bottom, by *less than 0.1 mm*.
- **In v0.14** they reached the bottom before they clamped, or just as they did, at *6* of 16 places, and with every size at its worst at *5* more. The pod carrier and the frames of the cable boots were *0.4 to 0.5 mm* short of clamping. So the covers' screws are 3 mm long in place of 4 now,
  the battery lid's 6 in place of 8, and the holes for pod carrier, key plate and screens go deeper.
- **The thread left** is short, *0.9 mm* at the least, at the boots' frames. Even there it holds as much as the screw itself, about *640 N*.
- **Behind most holes** stands only *0.6 to 1.4 mm* of metal, and a drill's point goes *0.2 to 0.4 mm* deeper than the depth on a drawing. The drawings say how far it may.
- **The ring nut of each camera** had the same fault: it could come to rest on the end of the camera's own tube, which lies level with the housing's wall, in place of the wall. Now the nut is hollow there.

## How tight is each screw turned?

No drawing and no page said so. And these screws are small: an ordinary M1.6 one [breaks at 0.15 N·m](https://www.trfastenings.com/knowledge-base/metric-screws/stainless-steel-mechanical-properties), *which a hand reaches without noticing*. Some of them carry both eyepieces, or the whole goggle.
A [small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-screws-under-load) asks of ten joints what their screws have to bear, what they can bear, and how hard they clamp at a given torque. *Calculated on 2027-01-01:*

| Joint | Its screws (D-126) | The most that one has to bear | It stretches for good at | In v0.14, with ordinary steel |
|---|---|---|---|---|
| Pod carrier, both eyepieces hang on it | Behind two M3 of titanium | *1,360 N*, in a knock of 500 g back and up | *4,160 N* | Four M2.5, countersunk: *1,540 N* on one that stretches at *710* and whose head tears off at *1,360* |
| | In front two M2.5 of titanium, countersunk | *580 N*, a knock from below | Its head tears off at *2,430 N* | |
| Mount shoe, the whole goggle hangs on it | Four No. 4-40 of A286 steel | *820 N*, the mount stopped dead, 75 g sideways | *2,550 N* | Those that come with it: *820 N* |
| Mount bridge | Four M2.5 of titanium | *270 N*, the same | Their heads tear off at *2,430 N* | *710 N* |
| Battery lid | Seven M2 of titanium | *1,230 N*, while [a cell fails](power.md#if-a-cell-fails) (D-131) | *1,710 N* | Eight, *440 N* each |
| Rear cover | Four M1.6, and two M2 that seal by themselves | *105 N* on an M2, in an aircraft's hold | *440 N* | The same |
| Bottom cover, button lid, pod covers | M1.6 and M2 | *98 N* at most, the same | *270 N* or more | The same |

- **The metal gives before its screws,** as it should in a fall ([what gives](toughness.md#what-gives-in-a-fall)): the pod carrier begins to stretch at *820 g* on the eyepieces, its screws at *1,530*. In v0.14 an ordinary screw under it stretched at *230 g* and tore at *440*. Those of the shoe had nothing to spare.
- **Three torques do for all of them:** M1.6 *0.06 N·m*, M2 *0.12*, the twelve screws of carrier, bridge and shoe *0.45*. One small [torque screwdriver](https://uk.rs-online.com/web/p/torque-screwdrivers/2805868), 0.04 to 0.46 N·m, does that.
  Go crosswise in two rounds, then once more all round, because a cover's O-ring gives way while the last ones are turned.
- **Their clamp is not counted on.** Tight, screws as short as these are only *1 to 12 µm* longer than before, and the [faces settle](https://www.boltscience.com/pages/embedding.htm) by as much. The thread locker is what keeps them.
- **The locker needs help.** The metal of the thread sets it, and stainless steel, titanium and chem-filmed aluminium do that [only slowly](https://dm.henkel-dam.com/is/content/henkel/LOCTITE-Threadlocker-Manual). So the screw is wiped with an activator first,
  [Loctite SF 7649](https://www.zoro.com/loctite-primer-175-oz-light-green-7649tm-primertm-135286/i/G6123896) or 7240. The locker goes in drops into the bottom third of the hole, what comes out is wiped off, and it cures before the housing is closed.
- **A dab of matt black paint on each head,** once it is tight. Titanium doesn't take a black oxide, and with paint on all of them no screw has to go to a plating shop (D-129). If the paint has cracked, the screw has turned.

## Do the rings reach their stops?

Rings, nuts and caps that are screwed on have a fault of their own. No tool cuts a full thread right up to a shoulder. The last [1.25 to 2.5 turns](https://saolamfg.com/guides/thread-relief-groove) get shallower and shallower, and what is
screwed on [jams there](https://www.ekinsun.com/custom-fasteners/thread-undercut/) before it touches its stop. A free groove between thread and shoulder cures that. A
[small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-rings) measures in the 3D file where each of these threads ends. *Calculated on 2026-12-31:*

| Screwed on | Jammed before its stop by, in v0.14 | So | Free groove in v0.15 (D-122) |
|---|---|---|---|
| Caps over the camera windows | *0.3 to 0.9 mm* | nothing pressed the window's O-ring | 0.55 mm on the tube, 0.61 in the cap |
| Ring over the thermal window | *0.1 to 0.7 mm* | the same | 0.80 mm |
| Cap over the pack's charging socket | *0.35 to 1.6 mm* | the same | 1.00 mm on the spout, 1.10 in the cap |
| Nuts of the cameras | *0.3 to 0.9 mm* | the camera modules sat loose in the housing | the one on the tube, 0.55 mm |
| Eyepieces | *0.4 to 1.35 mm* | they focused to *-2 dioptres* at best, and with a thread that runs out as usual not even for good eyes (DSP-5) | 0.70 mm at the grip, 1.40 in the pod |
| Caps of the battery sockets | *0.3 to 0.9 mm* | they stood out by that much, and their O-rings sealed all the same | 0.80 mm |

![The edge of an eyepiece cut through, in v0.14 and v0.15: thread, free groove, nylon line and O-ring](assets/img/eyepiece-stop.svg)

**At its other end nothing stopped an eyepiece.** A little more than a turn past +2 dioptres its O-ring left its bore, and after three it came off in the wearer's hand. Now a nylon line, 1.28 mm thick, lies in the
free groove, much like the [spline that locks a pipe joint](https://www.westlakepipe.com/en-ca/technical-faqs/what-westlake-pipe-fittings-certa-lokr). Once the cell is in, it is pushed in from below through a window in the pod body, and a drop of
silicone closes that. The cell's edge meets it *0.19 ±0.13 mm* behind +2 dioptres. It weighs *0.2 g*, and pulled out it lets the cell go.

**The files a shop gets** show every thread as the part is before it is cut, inside at the drill for its tap, outside at its full diameter, and every drawing says so. In v0.14 five threads were drawn otherwise: a shop that went by the file would have bored the camera window's cap FN-129 too wide and turned the
thermal window's ring FN-130 and the socket cap FN-136 too small.

## Can a cutter get everywhere?

A model can have a shape that no tool can cut, and nothing in it says so. So a [small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-cutters) lets drills, mills and side cutters of real length down on each of the 25 metal
parts, from six sides and from those between, and looks what they leave standing. *Calculated on 2026-12-31:*

*97 %* of the metal's surface is in reach of usual tools. Another *3 %*, most of it deep in the housing and in the mount bridge, needs mills that stand out 8 to 12 times their diameter: from 6 on a shop takes [special ones](https://www.hubs.com/knowledge-base/how-design-parts-cnc-machining/).
A tap gets into every threaded hole, and every large thread can be cut all round. In 14 spots a little metal stays. None of them is in another part's way: only a bead of silicone, which is laid in soft, meets one of them. In v0.14 there were 39, and a shop would have asked about them:

| Where | In v0.14 | In v0.15 (D-123) |
|---|---|---|
| Housing FN-111, between the thermal camera's nose and the chin under it | *17 mm³* stayed, in a wedge that dirt and salt water got into too | the nose stands on the chin |
| Mount bridge FN-126, end of the slot for the wires | *8 mm³* | square to the way it leans, as a mill leaves it |
| Beside bosses, posts and ears of the housing, its covers, the battery's tray and its lid | *30 slits, 0.05 to 0.6 mm³ each* | most of them grow out of the wall beside them, *11 slits* are left, *0.1 to 0.6 mm³ each* |
| Mount bridge, upper half of the battery socket's round chamber | nothing stayed, but no usual mill got there. A side cutter of 10 mm on a neck of 5 just passed under the front edge of the plate that carries the mount shoe: *0.7 mm* to spare, and none at the cap's thread | the plate is open ahead of the chamber |

![Mount bridge and housing, each spot in the colour of the tool that gets to it, in v0.14 and v0.15](assets/img/cutters.png)

**The cap of that chamber didn't go straight in either:** the plate's front edge stood in its way too. It had to come from below, between edge and chamber, with *0.8 mm* to spare on both sides. The check of the assembly had not seen it,
because it left out all that happens between two parts which screw into each other. Now it leaves out their threads alone, and the cap goes straight in.

## Do the buttons click?

Between a finger and the click lie a rubber key, which keeps the water out as well, and five parts whose thicknesses add up: the housing's frame, the circuit board, its solder, the switch and the key's own plunger.
A [small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-buttons) presses such a key at every size that drawings and makers allow, by a finger, in the cold, on a mountain and under water. *Calculated on 2026-12-31:*

| | In v0.14 | In v0.15 (D-124) |
|---|---|---|
| Room between key and switch | 0.04 mm as drawn, *-0.61 to 0.54* | 0.14 mm as drawn, *-0.36 to 0.49* |
| What a finger needs | *1.4 N* as drawn, *0.8 to 12* | *3.6 N* as drawn, *2.8 to 4.9* |
| The same at 4,572 m | *2.6 N to more than 12* | *4.6 to 6.7 N* |
| After a night at -46 °C | in *one goggle in six* a key pressed itself | none does |
| Under water, a key presses itself from | *1.9 m* on, or never | *7 to 12 m* on |
| At 20 m the switch carries | up to *4.0 N*, the plate under the key *4.6 to 8.9* | *3.0 to 5.9 N*, the plate up to *2.5* |

![How hard a finger has to press at every room between key and switch, and how near the cold comes to closing the switch, in v0.14 and v0.15](assets/img/keys.svg)

**What is asked for.** The US military's standard for controls, MIL-STD-1472G, wants [2.8 to 11 N](https://hfcc.dot.gov/publications/docs/GeneralGuidance/zz_FAA_GeneralGuidanceDoc_Chapter_06_Section_04.html) on a button for one finger. Five in six of v0.14's keys took less, and in the widest room one took more.

**Why the cold presses them.** The housing is closed for good (D-66). At -46 °C the air in it is down to *79 kPa*, and outside the air of a winter's high has up to *104*. That difference pushes the keys in like 2.6 m of water.
On a mountain it is the other way round: they bulge outwards, and a finger has to press against that too.

**Why its force spread so far.** The key came to rest on its plate after 0.4 mm. Where the parts were thick the switch had closed before that. Where they were thin a finger had to squeeze the rubber against the plate until the key's middle got there.

**The cure** is a recess in the plate that is 1.0 mm deep, so that the key rests only after the switch has closed, a switch of the same size that takes 2.55 N in place of 0.98, slightly harder silicone, and a frame milled to ±0.05 mm.
That switch belongs to the new plate. Behind the older one a finger would need *10 N* with it, and up to *14*.

**What only a hand can say:** whether one finds them blind and hits one at a time. The caps are 6.2 mm wide and 12 mm apart, where [guidance for cockpits](https://hfcc.dot.gov/publications/docs/GeneralGuidance/zz_FAA_GeneralGuidanceDoc_Chapter_06_Section_04.html) asks for 9.5 mm, and for 16 to 19 from middle to middle.
The [printed goggle](try-on.md) has them where the real one will (Q-95).

## Do the eyepieces slide?

Each eyepiece slides on two pins to the width of your eyes, 58 to 72 mm, and its picture may tilt by *3 arcminutes* at most on the way (MEC-2), about two pixels. A [small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-slide) puts 400 of them together, every size
somewhere between the limits that the drawings allow, lets the pins' glue set and slides them. *Calculated on 2026-12-31:*

| | In v0.14 | In v0.15 (D-137) |
|---|---|---|
| Jam on their way | *2 of 100*, and *19* if every size was at one of its limits | none, not at the limits either |
| The picture tilts up or down by | *0.9 arcminutes* in half of them, up to *2.3* in nine of ten, *4.5* at most | *0.5*, *1.1*, *2.8* |
| Friction may hold it off by another | *0.9*, *2.8*, *7.3* | *0.8*, *0.9*, *1.2* |
| Stay within the 3 arcminutes, friction counted | *73 of 100* | *99 of 100* |
| What keeps it there | A screw on a disc of nylon. When new, a knock of *3.5 g* or a push of *1.3 N* from below at the eyecup lifted the eyepiece out of its place | The same with a slice of rubber behind the nylon: *3.2 g* or *1.1 N* |
| The same after years, in the cold and dry air | Nothing. Look up by more than 29°, and the picture tipped by *21 arcminutes* | *2.3 g* or *0.8 N* |

![Both pins of an eyepiece, cut across, in v0.14 and v0.15, and how many eyepieces keep their picture within how many arcminutes](assets/img/slide.svg)

**Why it jammed.** The distance between the pins was fixed twice, by the holes in the carrier and by those in the eyepiece. Each may be off by 0.02 mm in both directions, and only the play in the rear hole, 0.06 mm, made up for it.

**The cure** is as old as pins in holes: one round hole and one slot. The rear pin runs in a slot, 0.3 mm longer than wide, that points at the front pin. So the distance no longer matters, and the slot's width can be made close. The front lug has grown from 18 to 20 mm. The holes that run on the pins are
hard anodised like the rest of the metal, with sizes that allow for the coat. And the glue of the pins sets while the drag screw pulls on them, so that they lie at the same side in every lug.

**Why the screw let go.** Nylon is hard: the screw squeezed the disc by only *0.008 mm*. A night at -40 °C makes the disc *0.004 mm* thinner than the metal round it, dry air another *0.006*. The rubber, cut from the cord of an O-ring that is on the list anyway, is squeezed by *0.56 mm*, a turn and a quarter of the
screw after it touches.

**Push the eyepiece, not its eyecup.** To slide it takes *2 to 7 N*. Like a drawer that is pushed at one corner it can jam under a push far from its pins, whatever the force. At the eyecup's rim that begins at a friction of *0.26*, on the eyepiece's side at *0.46*. With grease it should be *0.15*.

## What is still a guess

{: .guess }
Largest effect first.

| Guess | Value used | What replaces it |
|---|---|---|
| Mount shoe | Screw holes *25.4 mm apart across and 19.5 mm front to back*, read off a seller's photographs to 0.5 mm. The four threads of the bridge follow them | The shoe in hand, before the bridge is cut (Q-32) |
| Clearance to helmet, mount and face | *13 mm to the brim, 2.3 mm to the nose*, from a modelled helmet on one medium head | The [printed goggle](try-on.md) on the real helmet (Q-32) |
| Thermal lens | A plain 20.0 mm cylinder, from the core's front to the lens's end. The O-ring sits 1.9 to 3.9 mm ahead of the core | FLIR's mechanical drawing, before the housing is cut (Q-28) |
| Low-light lens | 20 mm head, 29.95 mm from the picture to its front rim, 13 g, from the maker's drawing of the [two that are bought](low-light.md#the-lens) | The lens in hand, before the camera cell, its nut, its window's cap and the housing are cut (Q-34) |
| Pancake lens | Its traced prescription with its films, 13 g per eye, and our own [drawing](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/parts/FN-104.pdf) | What a lens maker says he can hold (Q-21) |
| Battery socket and plug | Lengths and masses by the maker's tables, whose letters no public page explains | The maker's drawings, before the bridge and the battery tray are cut (Q-72) |
| Temperatures | Calculated | A heater and thermocouples in the machined housing |
| Mass of the boards' small parts | A few percent of the total | A scale |

**The focus.** Turned all the way towards the screen, the lens cell meets its stop while *0.22 mm* of air are left between the last lens and the
screen's glass. The stop lies 0.14 mm behind the -4 dioptre setting, and at the other end the line stops it 0.19 mm behind +2. Up to v0.15.4 the first of them came too early, at *-3.2 dioptres*, because the
screen's own cover glass was missing in the ray trace (D-148).

**Another low-light camera.** SiOnyx sells its night sensor with a small 65° lens, as long and as heavy as our camera module ([what is known](low-light.md#the-one-that-comes-with-a-lens)).
If the night test speaks for it (D-81, Q-27), the housing keeps its outside, and the camera's fastening, its window cap and the opening in the front wall are drawn again from SiOnyx's drawing
(Q-89). The bare core does not fit: a C-mount lens for it weighs about 150 g per eye.

## Constraints for the model

| Area | Constraint |
|---|---|
| Eye | Eye relief 20 mm from the lens's flat face; pods from 58 to 72 mm; the lens moves 0.23 mm per dioptre |
| Low-light lens | M16 x 0.5, 6H thread in the cell; its pupil level with the eye, so that a sight lines up (AIM-1) |
| Thermal lens | Behind a window of germanium, the one common glass that passes long-wave infrared and takes the water's weight at 3 mm |
| Registration | Cameras and core in one part (REG-1 calibrates what is left). A pod must not tilt its picture by more than 3 arcminutes as it slides (MEC-2), so its two pins are ground, one of them runs in reamed holes and the other [in slots](#do-the-eyepieces-slide) |
| Balance | Centre of mass under 80 mm forward of the mount |
| Mount | Dovetail shoe for the Wilcox G24 (D-27), its dovetail *86 to 125 mm ahead of the eyes and 50 to 59 mm above them*: what the mount reaches |
| Helmet | *Nothing solid within 10 mm of the brim*, whose trim ends 48 mm ahead of the eyes and 39 mm above them |
| Heat | FPGA and memory by soft pads, 2.5 mm thick in 1.7 mm of room, to the housing's ceiling, six converters beside them by 1 mm pads in 0.6 mm, light drivers on a 2.4 mm pad to its side, thermal core on two 1 mm pads in 0.7 mm to the rear cover, each screen's supplies on three 0.8 mm pads to the display carrier (MEC-7) |
| Sealing | 20 m of water for 2 hours (ENV-2): an O-ring in every joint, a window before every camera, filled boots on the pod cables, a battery socket that is sealed by itself |

## Mass budget (head unit)

{: .guess }
Model v0.15: volume times density for made parts, catalogue masses for bought ones. A scale replaces both. The rows are rounded.

| Item | Mass |
|---|---|
| Sensor housing | 77 g |
| Pod carrier | 15 g |
| Mount bridge | 19 g |
| Rear, bottom and button covers, key plate, spot light barrel, thermal window ring, socket cap, cable frames | 31 g |
| Thermal core with lens | 36 g ([Boson+ datasheet rev 114](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf)) |
| Thermal window, light windows, spot lens | 8 g |
| Two camera modules: cell 9 g, lens 13 g, window with its cap 3 g, board, sensor and screws 4 g each | 57 g |
| Two pods: body, cover, carrier and cell 31 g, lens with films and glass 17 g, eyecup 3 g, screen, board, pads, rings and screws 7 g each | 115 g |
| Eye-spacing pins | 8 g |
| Boards A, C, F, flexes, cables, boots, lights, pads, keys, seals, foil, drying bag | 22 g |
| Lens flaps with their screws and the near lens | 7 g |
| Battery socket with its nut and wires | 9 g |
| Battery plug with its elbow | 12 g |
| Mount shoe with its screws | 16 g |
| Housing screws and dowels | 7 g |
| **Total** | **438 g as modelled; *about 441 g* with glue, solder and grease** |

What one turns to focus, lenses, glass, cell, rings and eyecup, weighs *29 g* for each eye (DSP-7 allows 40).

Glue, solder and grease aren't drawn and bring *2 to 3 g*. The hard coat brings nothing. The drawings' sizes hold with it, and it is hardly lighter or heavier than the metal in its place.

The battery pack: four cells 284 g, tray 69 g, lid with its two blow-out plates 45 g, socket and plug 20 g, the rest 19 g, together 437 g.

### Where the last 10 g came off

![Cuts through the housing, a camera cell and an eyepiece, with what came off in orange, the thicker corners in blue, and the parts' weights before and now](assets/img/lighter.svg)

Until v0.15.2 the goggle weighed 449 g, so with glue and solder it would have missed its goal by a little. Seven parts are drawn anew (D-146):

| Part | Before | Now | What came off |
|---|---|---|---|
| Sensor housing | 82.0 g | 77.1 g | The two webs beside the thermal core are hollow down to the floor. The walls of the main board's bay are 1.2 mm thick in place of 1.5, and only in its four corners 1.8, because the goggle [may land on one](toughness.md#when-a-corner-lands-first) |
| Two camera cells | 18.5 g | 16.6 g | The tube round the lens has a wall of 1.2 mm in place of 1.5, and widens with the lens. The front is round, where it had corners |
| Two pod covers | 12.3 g | 11.2 g | 0.9 mm in place of 1.2, between ribs and threads |
| Two display carriers | 7.3 g | 6.5 g | The ribs that carry the soft pads are hollow, with walls of 1.1 mm |
| Two pod bodies | 28.2 g | 27.5 g | The rear corners |

Rear and bottom cover follow the housing, and weigh what they did. What it costs: under 20 m of water the goggle's metal now bears *5.2 times* the load at its weakest, a pod's cover, where it was *6.5*, the bottom cover ([strength](toughness.md#strength)). The goggle gets *0.2 °C* warmer at most, and cutters still [get everywhere](#can-a-cutter-get-everywhere).

**What stays, and why:**

- **The middle of the pod carrier's bar,** *0.75 g*. Without it the two rear screws, which decide how a [fall](toughness.md#what-gives-in-a-fall) ends, would be pushed *18 %* harder to the side.
- **The camera cell's rear face,** *1 g*. It takes the image sensor's heat away, whose solder joints get as warm as *84 °C* of the 85 they may.
- **The ceiling under the cameras,** *0.5 g*. It is 1.4 mm thick, because under each camera's nose only *0.50* are left.
- **The battery plug,** *9 g* in aluminium. Its maker doesn't recommend that one at sea (D-58).

**On a kitchen scale** each part tells whether its walls are right. Where they come out 0.05 mm too thick, the housing weighs *2 g* more and the whole goggle *9 g*, and then it would just miss its goal.

## MCAD and ECAD stay in step

Onshape fixes each board's outline, mounting holes, connector positions and height limits.
[`boards.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/onshape/boards.py) reads them out of the model
into `mechanical/ecad/`, with the Onshape version they came from, and the KiCad board starts from those files.

[`fit.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/onshape/fit.py) brings the finished board back. It checks
each component's 3D model against every part of the goggle around it, then puts the board with all its components into the
Onshape assembly. On v0.15:

| Board | Components checked | Closest to a part it must not touch |
|---|---|---|
| A, main | 238 | 0.18 mm, two capacitors to the battery's wires; 0.30 mm, USB-C socket to the bottom cover |
| B, camera sensor | 70 | More than 0.5 mm |
| D, screen | 94 | Capacitors to the pod cable, which bends |
| E, battery | 64 | 0.13 mm, the socket's plug to the battery's wires; 0.32 mm, USB-C socket to the tray |
| F, buttons and light drivers | 51 | 0.10 mm, connector to the light's wires; 0.28 mm, light connector to the housing |

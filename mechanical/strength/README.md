# Strength under water, in an aircraft's hold, in a fall and in a truck

Finite elements on every machined part that keeps water out or carries a load, a formula for the windows, what a fall does to the circuit boards inside, how hard the
soft heat pads press on their chips, how hard every seal is squeezed, whether every screw clamps, whether every threaded ring reaches its stop, whether a cutter gets to every face, and whether the buttons click. Results and what they mean for the goggle: [docs/toughness.md](../../docs/toughness.md#strength). The levels are ENV-2, ENV-4 and ENV-8 to ENV-10 in [the requirements](../../docs/requirements.md#toughness).

## Run it

```bash
python3 -m venv ~/fem && ~/fem/bin/pip install gmsh scikit-fem pypardiso manifold3d numpy scipy matplotlib pillow requests
~/fem/bin/python mechanical/strength/strength.py                     # everything, about seven minutes: results.json and docs/assets/img/strength.png
~/fem/bin/python mechanical/strength/strength.py housing "pod body"  # some of them, printed only
~/fem/bin/python mechanical/strength/vibration.py                    # what rings, and how hard it is shaken: "Vibration" below
~/fem/bin/python mechanical/strength/fall.py                         # how far the boards bend when the goggle falls: "A fall, for what is inside" below
~/fem/bin/python mechanical/strength/pads.py                         # how far the soft pads are squeezed, and bend their boards: "The soft pads" below
python3 mechanical/strength/squeeze.py                               # how hard every seal is squeezed at the worst sizes: "The seals" below
python3 mechanical/strength/reach.py                                 # does every screw clamp before it stands on the bottom of its hole: "The screws" below
python3 mechanical/strength/rings.py                                 # does every threaded ring, nut and cap reach its stop: "The rings" below
~/fem/bin/python mechanical/strength/cutters.py                      # do drills, mills and taps get to every face and thread of the metal parts: "The cutters" below
~/fem/bin/python mechanical/strength/keys.py                         # do the three buttons click at every size of their parts, in the cold and under water: "The buttons" below
```

The first two read the shapes from `mechanical/parts/*.step` and the units around them from Onshape, with the same access as `mechanical/onshape/`, or from the
[model built without it](../ONSHAPE.md#without-onshape). The others need only what is in the repository; `squeeze.py` reads the drawings with pdftotext (`poppler-utils`). gmsh needs `libGLU.so.1` (`libglu1-mesa`).
`strength.py` works on two parts at a time; four need more than 16 GB of memory.

## The loads

| Load | Value | From |
|---|---|---|
| 20 m of water | 0.2 MPa from outside on everything it reaches | ENV-2 |
| Aircraft's hold | 0.0825 MPa from inside: 18.8 kPa outside at 12,192 m, and the 101.3 kPa the goggle was closed with inside | ENV-4 |
| A fall | 500 g on the mass of both pods, 117 g, from twelve directions, with the pod carrier's screws held | *Estimate* for a stop within a millimetre or two |
| Mount stopped dead | 75 g on the whole goggle, 445 g, with the mount shoe held | ENV-8 |

## How it works

- **Where the water gets to is not marked by hand.** The whole unit is drawn into cells of 0.3 mm, a ball of 0.45 mm radius rolls round it from outside, and every face it reaches gets the pressure. A forgotten
  hole would show up as a wet inside. A cell belongs to the part its middle is in, so it makes no difference in which order Onshape lists the parts.
- **Neighbours hand on what they catch.** The water on a window, a plug or a cover pushes the part it leans on, where the two touch.
- **Only what touches carries.** How far each face stands from its neighbour is measured in the model. A cover's rim stands 0.05 mm from the wall and leans on it only once it has moved that far.
- **Faces may lift off.** A cover rests on the housing's edge without being glued to it: where it would be pulled, it lets go. In an aircraft's hold it hangs on its screws, and its edges press on the housing.
- **Quadratic tetrahedra** from gmsh, 1 to 1.8 mm, finer at fillets, solved by scikit-fem.
- **The stress in the tables** leaves out the highest thousandth of the metal. A sharp inner edge has no highest stress in this kind of sum: the finer the mesh, the higher it gets.
- **"Times"** is the yield stress divided by that stress: 276 MPa for 6061-T6, 503 MPa for 7075-T6. For the windows it is the stress glass may carry for good: 25 MPa for germanium, 100 MPa for sapphire, *a third to
  a fifth* of what breaks it.

## Results, model v0.14

`results.json` holds all of them, with the place of the highest stress printed on the way. The weakest is the battery tray, 2.4 times, calculated without the help of its lid. Next are the bottom cover, 3.2 times, and
the battery lid, 4.8 times, both in an aircraft's hold. The mount bridge starts to bend at 360 g downwards.

## Vibration

`vibration.py`, about four minutes, asks at which frequencies the goggle rings and how hard its thermal core and its metal are then shaken (ENV-10). It writes `vibration.json` and `docs/assets/img/vibration.png`.

| | |
|---|---|
| Bodies | The sensor head with both cameras, 328 g, and two pods, 58.5 g each. Mass, centre and inertia from Onshape. Bridge and mount shoe count as if they moved along, which makes the frequencies a little too low |
| Springs | The mount bridge, held at its shoe. The pod carrier, held at its screws and pressed on the housing. The housing where the bridge stands on it. Each loaded with 1 N and 1 N mm in every direction |
| Boards | Plates of *22 GPa* with *2.5 mg/mm²* of components, held flat for 2 mm round each screw. Outline and screws from `mechanical/ecad`, thickness from `hw/tools/stackups.py`. Soft pads would only help and are left out |
| Truck | 0.015 g²/Hz from 10 to 40 Hz, falling to 0.00015 at 500 Hz, 1.04 g rms: method 514.8, category 4, US highway truck, up and down. Used for all three directions. The bends of the curve are from memory; the total agrees with [a test report](https://www.EAC.gov/sites/default/files/voting_system/files/TR-PR075783-02_Environmental_Testing_Report.pdf) |
| Shaker | 0.04 g²/Hz from 20 to 1000 Hz, then 6 dB less per octave up to 2000 Hz, 7.7 g rms: category 24, [general minimum integrity](https://www.desolutions.com/?p=2651), the bends from memory too |
| Night sights | 5 to 55 Hz with 0.381 mm to each side: [MIL-PRF-49064](https://NightVisionEquipmentEmittedReflec.emilspec.com/MIL-PRF-49064/page5.html), for the AN/TVS-5 |
| Damping | *Each resonance rises to 25 times*, the worse end of what bolted metal does. At 10 times the core gets *15 to 18 g* on the shaker in place of 24 to 28, and hardly less in a truck |

The helmet mount and the helmet are left out, both far softer than the goggle; so are the play of the pods on their pins, and that the bodies bend a little themselves, above some 1000 Hz.

## A fall, for what is inside

`fall.py`, a quarter of a minute, asks how far the circuit boards bend when the goggle falls from 1.5 m onto concrete without its case (ENV-9), what would hold them better (D-117), and how such a fall
compares with what the thermal core is tested with. It writes `fall.json` and `docs/assets/img/fall.png`.

| | |
|---|---|
| The stop | The goggle arrives at 5.4 m/s and *bounces back with 30 %* of that. Nobody knows how it will land, so there are three stops, each half a sine wave: *0.3 ms* flat on a face or an edge, *0.8 ms* on a corner, *0.5 ms* between the two. That makes 3,760, 1,410 and 2,260 g. By hand, with *400 MPa* where metal and concrete meet, a corner of the housing gives way by *2.7 mm* and an edge of 40 mm by *0.6 mm* |
| The boards | Plates as above. Each is followed in its 20 slowest shapes through the stop and until it has rung out, with *3 %* of the critical damping |
| What counts | How far a board's face stretches under a part, in millionths, because solder joints and capacitors have to follow. A part longer than 7 mm counts by the worst of its corners, a ceramic capacitor by the stretch along its length |
| What is added | A screw holds the board flat like the others. A soft strip is a bed of *5 N/mm³*: *a millimetre of silicone rubber that can't get out of the way so quickly*. Here it pulls too, while a real one only pushes. Followed that way by hand, with *2 to 3 N/mm³*, it still takes *60 to 70 %* away when the goggle falls on its front. On its back the soft eyecups land first |
| The thermal core | Whatever rings inside it between 100 and 5,000 Hz is followed through our three stops, and through the jolts that [its maker](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf) tests it with: 250 g for 1.5 ms, 500 g for 0.8 ms, 1,500 g for 0.5 ms |

Two boards that others have dropped and measured go through the same calculation. By the second one its stretch may come out a third too high:

| | Jolt | Rings at | Its middle stretches by |
|---|---|---|---|
| The standard's test board, 132 x 77 x 1 mm | 1,500 g, 0.5 ms | *198 Hz*, [measured](https://www.lamar.edu/engineering/_files/documents/mechanical/dr.-fan-publications/2009/Fan_2009_6_Routal%20Drop%20ICEPT%202009%20GP-25%20Final.pdf) 230 | *2,860 millionths* |
| One as large as a phone's, 100 x 48 x 1.65 mm | 4,200 g, 0.4 ms | *559 Hz*, [measured](https://core.ac.uk/download/48632523.pdf) 450 | *5,310 millionths*, measured 4,000 |

Our boards, with one number for each stop, from flat to corner:

| Board | Rings at | Swings by, mm | Worst chip or connector, millionths | Worst ceramic capacitor, millionths |
|---|---|---|---|---|
| Main board | *1,490 Hz* | *1.08, 0.77, 0.45* | U5, motion sensor: *4,350, 3,030, 1,760* | C92, 0402: *4,010, 2,850, 1,690* |
| with a seventh screw | *2,720 Hz* | *0.28, 0.15, 0.07* | U19, beside a screw: *3,750, 2,020, 980* | C9, 0402: *3,780, 2,040, 980* |
| Battery board | *1,080 Hz* | *1.21, 1.00, 0.68* | U5, beside the cable's plug: *5,160, 4,330, 2,950* | C21, 0402: *7,060, 5,990, 4,130* |
| with a third screw | *2,410 Hz* | *0.52, 0.28, 0.14* | L1, charger's coil: *2,350, 1,310, 630* | C21: *3,180, 1,850, 930* |
| Screen board | *1,580 Hz* | *0.83, 0.57, 0.33* | Q2, beside a screw: *7,650, 5,390, 3,120* | C11, 0603: *6,180, 4,070, 2,340* |
| with two soft strips | *2,920 Hz* | *0.30, 0.15, 0.07* | L1, beside a screw: *3,060, 1,580, 740* | C8, 0402: *2,220, 1,140, 530* |
| Camera board | *6,090 Hz* | *0.05, 0.03, 0.02* | U1, image sensor: *1,420, 740, 440* | C66, 0402: *770, 400, 240* |
| Button board | *3,980 Hz* | *0.16, 0.08, 0.04* | J1, flat cable: *2,660, 1,260, 710* | C4, 0402: *1,620, 740, 420* |

The screen boards hang in the pods, and the pods' carrier gives way at 1,300 g ahead and back. So the last of the three numbers comes nearest to theirs.

What others found when they bent and dropped boards:

- **Chips.** On that phone-sized board none to two of ten chips had lost a joint after 20 falls, in the worst batch four. Of chips of 12 mm with balls 0.5 mm apart [eight had failed after seven](https://smtnet.com/library/files/upload/Drop-Impact-Reliability.pdf) at
  2,900 g; with glue along their edges the first one went after 36. In [another test](https://core.ac.uk/download/19159986.pdf) such glue raised 3 to 11 falls to 33 to 292.
- **Ceramic capacitors.** Bent as fast as in a fall, by 500 to 1,000 millionths, [92 to 202 of 296](https://drum.lib.umd.edu/handle/1903/8861) of size 1206 lost more than a tenth of their capacitance, of size 0402 two to six, of size 0603 none. The same size 1206 with flexible
  ends, which are made for boards that bend slowly, did worse: 286 of 296.
- **Factories** keep their boards below [500 millionths](https://pcbsync.com/ipc-jedec-9704/) while they screw, plug and test them. That is a careful limit for many times and not for one fall.

## The soft pads

`pads.py`, ten seconds, asks of every soft heat pad whether it touches its chip, how hard it presses on it, and how far the pads bend their board (D-119). It writes `pads.json` and `docs/assets/img/pads.svg`. What it means for the goggle:
[docs/mechanical.md](../../docs/mechanical.md#how-the-soft-pads-are-squeezed).

| | |
|---|---|
| Three states | Tightest: the chip as high as its maker allows, the sheet *10 %* thicker than it is called, as [Parker](https://www.parker.com/content/dam/Parker-com/Literature/Chomerics/datasheets/Parker-Chomerics-THERM-A-GAP-HCS10-Datasheet-CHODS1148.pdf) says of its own, the room *0.05 to 0.12 mm* smaller than drawn. Widest: the other way round. Usual: all of it as it is called |
| Heights | The FPGA's by Efinix's [drawing](https://www.efinixinc.com/docs/titanium-packaging-ug-v6.5.pdf) (figure 50), *0.05 mm* less once it is soldered. For the memory and the converters only the greatest height is known; the lowest is taken *0.2* and *0.15 mm* below it, as chips of their size vary elsewhere |
| The sheets | By their maker's curves: TG-A6200 gives way by 21 % under 10 psi and by 38 % under 30 ([t-Global](https://hkjdwchip.com/image//files/tglobaltechnology-tga6200552-datasheets-7261.pdf)), TG-A3500 by 30 and 42 % ([t-Global](https://www.farnell.com/datasheets/2877878.pdf)). Between and beyond, an exponential through both points |
| On a solder ball | [Intel](https://www.intel.com/content/www/us/en/support/programmable/articles/000077198.html) allows 12 g for years on each ball of tin, silver and copper 0.8 mm apart, like the FPGA's, and 7 g at 0.5 mm. The memory's stand 0.65 mm apart: *9.5 g* |
| The boards | The plates of `fall.py`. The pads give way as the board bends, turn by turn until it rests. How thick a board comes, ±10 %, doesn't matter to a pad: each lies on the face that rests on the posts |
| The thermal core | 36 g between its seat in front and its two pads. A knock is half a sine wave, and nothing brakes the core, so a real one moves less |

At its tightest, as usual, and at its widest:

| Pad | Squeezed by, % | Presses with, N | On one ball, g |
|---|---|---|---|
| FPGA | *38, 12, none* | *68, 10, 0* | *14, 2, 0* |
| in the next version | *39, 25, 10* | *51, 14, 2* | *11, 3, 0.5* |
| Memory | *39, 16, none* | *21, 4, 0* | *11, 2, 0* |
| in the next version | *39, 26, 11* | *16, 5, 1* | *8, 2, 0.4* |
| Each converter | *38, 17, none* | *1.8, 0.4, 0* | |
| in the next version | *52, 32, 9* | *3.7, 1.2, 0.2* | |
| Each of the core's two | *31, 0, none* | *3.6, 0, 0* | |
| in the next version | *47, 30, 9* | *9.2, 3.4, 0.6* | |
| Each light driver, 2.5 mm | *55, 44, 30* | *5.5, 2.0, 0.6* | |
| Each of a screen's three | *32, 20, 6* | *4.3, 1.9, 0.4* | |
| Battery charger | *32, 20, 6* | *2.3, 1.0, 0.2* | |

Under them the main board bends by *0.07 mm* at the tightest, today as in the next version, and stretches by *1,000 to 1,100 millionths* at one resistor; as usual by *200 to 300*. The screen board bends by *0.02 mm*.

Up to *19 g* the next version's pads hold the core against its seat, today's not at all. Then a knock of 40 g for 11 ms drives it *0.18 mm* into them, today *0.28*, and one of 75 g for 6 ms *0.37 mm* in both.

## The seals

`squeeze.py`, a second, asks of every seal how hard it is squeezed when ring, groove and wall all come out at the worst that the shop drawings allow (D-120). It writes `squeeze.json` and `docs/assets/img/squeeze.svg`. What it means for the
goggle: [docs/toughness.md](../../docs/toughness.md#how-hard-the-seals-are-squeezed).

| | |
|---|---|
| Sizes | Written in the program as they stand on the drawings in `mechanical/parts`, and looked up there at each run. It stops when a drawing says something else |
| Three states | Tightest: the thickest ring in the shallowest groove, at the side to which the cover is pushed. Usual: every size in the middle, the cover too. Only the lens cells lie at one side then: they turn in their threads with play, and the face pushes on them through the eyecup. Widest: the thinnest ring in the deepest groove, at the far side |
| Rings | 1 mm, *±0.08* by [ISO 3601-1](https://www.polymax.co.uk/o-ring-tolerance-guide). Stretched round their grooves by up to 5 % they get up to 3 % thinner ([Trelleborg](https://www.trelleborg.com/-/media/tss-media-repository/tss_website/pdf-and-other-literature/catalogs/o_ring_gb_en.pdf)) |
| Walls | A ring of 70 Shore pushes with *0.3 to 1.2 N* on each millimetre as usual, and up to *3.4*, by *Lindley's formula*. How far a thin wall gives way to that comes from the finite elements of `strength.py` (`--walls`, two minutes): *0.07 mm* for 1 N/mm at the battery tray, held by its lid's eight screws, and *0.02 mm* or less elsewhere |
| Cold | Fluorosilicone shrinks by [0.0002 a degree](https://parker.com/promotionsite/oring-ehandbook/us/en/ehome/Coefficient-of-Thermal-Expansion). The metal holds a ring lengthwise, so all of it goes into its thickness: *0.02 mm* from 20 to -46 °C |
| Years | A ring doesn't spring back from *30 %* of its squeeze any more. Fluorosilicone takes [decades](https://www.sandia.gov/research/publications/details/predicting-the-lifetime-of-fluorosilicone-o-rings-2008-11-01/) to get there at room temperature |
| By chance | 200,000 goggles, every size anywhere between its limits with the same likelihood, the rings of one kind from one bag |

At its tightest, as usual, and at its widest, in percent of the ring's thickness:

| Seal | Today | In the next version |
|---|---|---|
| Covers of pods, housing and buttons | *34, 19, none* | *36, 25, 8* |
| Battery lid | *29, 16, none* | *31, 22, 7* |
| Lens cells | *40, 11, none* | *40, 22, 10* |
| Camera cells | *32, 18, 1* | *38, 26, 9* |
| Caps of the battery sockets | *38, 21, none* | *40, 27, 9* |
| Charging cap | on a thread | *41, 28, 10* |
| Camera windows, between two faces | *42, 29, 14* | *30, 20, 8* |
| Thermal window, mount bridge, between two faces | *33, 23, 10* | *36, 26, 13* |
| Keys | *22, none, none* | *37, 25, 10* |
| Cable boots | nothing presses on them | *38, 26, 9* |

Of the goggles made up by chance *1.2 %* have a ring today that misses its wall at one side, *35 %* one squeezed there by less than 5 %, *91 %* one below 10 %. In the next version none is below 10 %. Its makers ask for
[10 to 35 %](https://www.trelleborg.com/-/media/tss-media-repository/tss_website/pdf-and-other-literature/catalogs/o_ring_gb_en.pdf) between walls that don't move, and by an old rule for [0.18 mm](https://o-ring.info/en/o-ring/Technical%20Handbook/07%20-%20ERIKS%20nv%20-%20O-ring%20Technical%20handbook%20-%20Designing%20with%20Rubber%20-%20New%20-%20.pdf)
with any ring. As usual it is *0.20 to 0.28 mm* in the next version, at the widest *0.06 to 0.14*. That is why every ring is measured before it goes in, and every closed goggle tested for leaks.

At the tightest the groove is full, today as in the next version. Then the ring itself keeps its cover from going all the way to that side.

## The screws

`reach.py`, ten seconds, asks of every screw whether it clamps its part before it stands on the bottom of its hole (D-121). It writes `reach.json` and `docs/assets/img/reach.svg`. What it means for the goggle:
[docs/mechanical.md](../../docs/mechanical.md#does-every-screw-clamp).

| | |
|---|---|
| Room | From the 3D file: along the axis of each screw from its tip to the next metal, and the metal behind that |
| Countersunk heads | Really [2.7 to 3.0 mm](https://cdn.standards.iteh.ai/samples/57373/eec1f81ca47845038a18aa4c66b91e22/ISO-7046-1-2011.pdf) wide with M1.6 and 4.4 to 4.7 with M2.5, in countersinks of 3.5 and 5.4 mm. So the screw goes *0.25 to 0.5 mm* farther in than drawn |
| Length | *±0.20 mm* at 3 mm, *±0.24* at 4 to 6, *±0.29* at 8 and 10, by the same standard. The next version's sealing screws are shortened by hand, +0/-0.3 |
| Hole | The last thread before the bottom isn't there: taps leave [1.5 to 2](https://fr.abrams-industries.com/tools/specifications/) uncut, and the pointed end of a screw takes up to one of them back. The hole may be 0.1 mm too shallow, the clamped part 0.05 too thin, a circuit board [a tenth of its thickness](https://jlcpcb.com/capabilities/pcb-capabilities), at least 0.1 |
| Thread | Counted every tenth of a millimetre where metal lies round the screw. Aluminium 6061-T6 shears off at 207 MPa, over *0.7* of the cylinder round the thread. The screws count as class 50, which most of them exceed |

Room left as usual and at the worst, mm; below nothing the screw stands on the bottom first:

| Place | Today | In the next version |
|---|---|---|
| Pod carrier | *-0.47, -0.99* | *0.73, 0.21* |
| Frames of the cable boots | *-0.43, -0.90* | *0.37, -0.06* |
| Key plate | *-0.37, -0.80* | *0.42, -0.01* |
| Rear cover, button lid | *-0.08, -0.55* | *0.92, 0.49* |
| Bottom cover, sealing screws | *-0.01, -0.45* | *0.49, 0.34* |
| Pod covers | *0.12, -0.35* | *1.12, 0.69* |
| Main board | *0.09, -0.30* | *1.09, 0.70* |
| Screens and their boards | *0.17, -0.27* | *0.51, 0.07* |
| Battery lid | *0.19, -0.25* | *2.19, 1.80* |
| Rear cover, sealing screws | *0.29, -0.10* | *0.29, 0.14* |
| Battery board | *0.99, 0.60* | *0.45, 0.06* |

The button board, the mount bridge, the camera boards and the purge port have *0.3 mm* or more at the worst in both.

`--next OTHER.glb` takes the numbers of the next version from its own 3D file, which isn't in the repository yet, and keeps them in `reach.json`.

## The rings

`rings.py`, a second, asks of every ring, nut and cap that is screwed on, and of the eyepieces, whether it comes to its stop before its thread runs out (D-122). It writes `rings.json`, and with `--next OTHER.glb`, the 3D file of the next version,
also `docs/assets/img/eyepiece-stop.svg`. What it means for the goggle: [docs/mechanical.md](../../docs/mechanical.md#do-the-rings-reach-their-stops).

| | |
|---|---|
| Where a thread ends | From the 3D file, which draws threads plain. A thin sleeve pushed along the thread from its middle finds the first metal that stands in the way. Where there is none, a second one, as deep as the cutting tool goes, finds how wide the free groove is |
| Run-out | *1.25 pitches* where a shop keeps it short, *2.5* as usual, by [ISO 3508](https://saolamfg.com/guides/thread-relief-groove) |
| The other part | Its first full turn stands *0.6 of a pitch* back from its end, because its edge is broken as deep as the thread |
| Free grooves | A groove needs at least the width of the tool's own profile, *0.87 of a pitch* inside and *0.83* outside. ISO 4755 asks for 1.6 to 3 pitches. In the next version those of the thermal window, the socket chambers and the pod's body have that, the others *0.93 to 1.4*, because there is no more room. So the threads are milled, or cut from the groove outwards, and the drawings say it |
| Eyepiece | From where the model shows it, it moves 0.70 mm towards the eye for +2 dioptres and 0.68 away for -4. The O-ring counts as lying at the rear end of its groove. The stop line touches the edge of the pod's thread and the edge of the cell |

| Thread | Room at the stop today | Turns that hold today | In the next version | Free groove there |
|---|---|---|---|---|
| Camera nuts | 0.00 mm | 3.2 | 1.8 | 0.55 mm |
| Caps over the camera windows | 0.05 mm | 3.9 | 2.0 | 0.55 mm |
| Ring over the thermal window | 0.22 mm | 3.6 | 3.6 | 0.80 mm |
| Caps of the battery sockets | 0.02 mm | 8.0 | 6.5 | 0.80 mm |
| Cap over the charging socket | 0.30 mm | 5.7 | 2.1 | 1.00 mm |
| Eyepieces | 0.07 mm | 2.9 | 2.9 | 0.70 mm |
| Rings before the eyepieces | | | 1.6 | 0.70 mm |

A turn and a half is little, but even the ring before the eyepiece, on 1.6 turns of M39 x 0.5, would let go at *several thousand newtons*. The air in the pod pushes on it with 93.

## The cutters

`cutters.py`, four minutes, asks of every metal part whether drills, mills and taps of real length get to all of it, and how much metal stays where they don't (D-123). It writes `cutters.json`, and with `--next OTHER.glb`, the 3D file of the next version, also
`docs/assets/img/cutters.png`. What it means for the goggle: [docs/mechanical.md](../../docs/mechanical.md#can-a-cutter-get-everywhere).

| | |
|---|---|
| The part | From the 3D file, laid into cells of 0.12 to 0.2 mm |
| End mills | 10, 6, 4, 3, 2, 1.5, 1, 0.8 and 0.5 mm. As usual one stands out of its holder by 4 of its diameters, a long one by 8, a very long one by 12, none by more than 70 mm. Those under 3 mm have a shank of 3 mm, which begins behind 4, 8 or 12 of their own diameters. The holder is 20 mm wide. Shops call a pocket deep [from 6 diameters on](https://www.hubs.com/knowledge-base/how-design-parts-cnc-machining/) |
| Where a mill may stand | Wherever cutter, shank and holder clear all metal above them, as it is in the finished part: from each of the six sides, from the twelve halfway between two of them, and with the mount bridge also along its leaning arm |
| Drills | Round holes up to 7 mm, 12 diameters deep |
| Side cutters | 2 to 16 mm wide, 0.3 to 0.5 mm thick, on a neck half as wide, 5 to 40 mm out of the holder. They come down beside the metal and move in at one height. They stand for thread mills and for the groove tool of a lathe too |
| Taps | M1.6, M2 and M2.5 with the usual sizes of [DIN 371](https://voelkel.com/en/machine-tap-din-371-form-b-hsse-6g-m-2.5-x-0.45/32522): thin over 8 or 9 mm, then a shank of 2.5 or 2.8, 22 to 32 mm out of the holder |
| Large threads | Those of `rings.py`, by a side cutter that stands along their axis |
| What stays | Where all of them fail, cell by cell: how many mm³, and whether another part of the goggle would stand in it. Spots of less than 0.05 mm³ aren't listed |

| Part | Surface | In reach of long mills only, today | In the next version | Metal that stays today | In the next version |
|---|---|---|---|---|---|
| FN-111 Sensor housing | 338 cm² | 6.3 % | 5.7 % | 17.5 mm³ in 6 spots | 1.2 mm³ in 3 spots |
| FN-126 Mount bridge | 78 cm² | 9.2 % | 8.9 % | 8.4 mm³ in 5 spots | 0.6 mm³ in 1 spot |
| FN-132 Battery lid | 244 cm² | 0.4 % | 0.3 % | 2.5 mm³ in 7 spots | 0.3 mm³ in 2 spots |
| FN-131 Battery tray | 342 cm² | 1.3 % | 2.6 % | 2.2 mm³ in 9 spots | 3.0 mm³ in 5 spots |
| FN-113 Bottom cover | 82 cm² | 0.0 % | 0.0 % | 1.2 mm³ in 4 spots | none |
| FN-112 Rear cover | 68 cm² | 0.0 % | 0.0 % | 1.1 mm³ in 4 spots | 1.1 mm³ in 4 spots |
| FN-102 Pod cover | 39 cm² | 0.0 % | 0.0 % | 0.3 mm³ in 4 spots | none |

Every tap gets in, 61 in one of each part, and every large thread can be cut all round, today and in the next version. A mill at any other angle, as five axes allow, would reach half of the metal that stays under the housing's nose and next to nothing of the rest: tried once, in steps of 15°.

A worker process once hung for good inside manifold3d, which starts threads of its own. So the parts are laid into cells by numpy, and manifold3d is only asked outside the workers.

## The buttons

`keys.py`, a good minute, presses a button at every size that drawings and makers allow (D-124): by a finger, after a cold night, on a mountain and under water. It writes `keys.json`, and with `--next OTHER.glb`, the 3D file of the next version, also
`docs/assets/img/keys.svg`. What it means for the goggle: [docs/mechanical.md](../../docs/mechanical.md#do-the-buttons-click). `--test` holds the calculation against two cases with a known answer: it meets a cylinder that is squeezed without
friction to 0.1 %, and a flat round stem in a thick block to 1 %.

| | |
|---|---|
| The shapes | Key, key plate and the lid's hole, from the 3D file, cut along the key's axis |
| The rubber | Moves far and keeps its volume, the same all round its axis: a neo-Hookean solid in triangles of 0.1 to 0.35 mm. Its stiffness follows from its hardness by *Gent's formula*. The flange is held fast from 4.25 mm off the axis on |
| In the cold | *1.4 times* as stiff, as [silicone is](https://www.electronics.org/system/files/technical_resource/E14&S05-04.pdf) below about -35 °C |
| The switch | Its stem, 2 mm wide, goes down by 0.25 mm. The dome under it gives way after *0.15 mm* and then pushes back with *0.6* of its force |
| Plate and stem | Don't give way, and the rubber slides on them |
| The air | 101.3 kPa at 20 °C when the housing was closed. Outside 101.3 at -40 °C, 104 at -46, 57.2 at 4,572 m, 18.8 in an aircraft's hold |
| Room between key and switch | The frame 4.70 ±0.15 mm above the posts of board F, in the next version ±0.05. Board F 1.00 ±0.10. Up to *0.05* of solder. The switch [1.5 +0.2/-0.1](https://www.lcsc.com/product-detail/C202424.html). The key's plunger ±0.15, class M2 of ISO 3302-1 for [moulded rubber](https://www.martins-rubber.co.uk/wp-content/uploads/2021/08/standard-tolerance-guide-sheet.pdf), in the next version ±0.10, M1 |
| How often | 200,000 goggles, every size evenly spread between its limits. *A good shop keeps closer to the middle* |

| What a finger needs, N | Today | In the next version |
|---|---|---|
| From the tightest room to the widest | *0.8 to 12* | *2.8 to 4.9* |
| With rubber 5 points softer or harder | *0.7 to more than 12* | *2.7 to 5.1* |
| With a switch a fifth lighter or heavier | *0.5 to more than 12* | *2.2 to 6.1* |

In an aircraft's hold the nitrogen pushes a cap out by *1.2 mm* today and *0.9* in the next version, and stretches its web to *2.0* and *1.7* times its length. Silicone tears at *four times* and more.

## What it leaves out

- **What time does to a pad.** It relaxes, so it presses less as the years go by. The shape of a sheet is left out too: a wide thin one is harder than its maker's sample, and one that is cut smaller than its chip is softer.
- **Glue,** and the bow of a cover: at most 0.2 mm, along the wall that its ring presses on, not away from it.
- **The rings that come with bought parts,** under the heads of the sealing screws, in the battery sockets and at the pack's valve, and the second ring round the thermal core's lens, whose size waits for FLIR's drawing (Q-28).
- **Fatigue, corrosion and faults in the metal.** Each load comes once.
- **A real fall, for the metal.** 500 g is a steady push, not a blow. How far the goggle may fall is worked out from it by hand: until its metal yields the carrier takes up *0.34 to 0.87 J*, depending on the direction, and that much both pods bring along after
  0.3 to 0.75 m. Straight onto an eyepiece it is everything but that pod that has to be stopped, 386 g, and by one side of the carrier: *0.4 J* or 0.1 m. From 0.3 m on the pod then closes its gap of 2 mm and strikes the rear cover.
  That blow is not calculated.
- **The cells in the pack** only as a stop for the lid, 0.18 mm away from it.
- **What else a shop has to think of:** how a part is clamped, the raw metal that is still in the way at the start, thin walls that chatter, and how fine a face gets. `cutters.py` knows no lathe, and doesn't count circuit boards among the parts that could stand in the metal that stays.
- **Ice and dirt round a button,** and what years do to its rubber. The switch's maker gives neither a tolerance for its force nor a load that it bears at rest.
- **Any test.** Nothing has been built.

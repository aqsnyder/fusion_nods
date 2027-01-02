# Strength under water, in an aircraft's hold, in a fall and in a truck

Finite elements on every machined part that keeps water out or carries a load, a formula for the windows, what a fall does to the circuit boards inside, what goggle and pack feel when they fall in their case, how hard the
soft heat pads press on their chips, how hard every seal is squeezed, where water creeps to, how much damp goes through the rubber, whether every screw clamps, how tight it is turned and what it bears, whether every threaded ring reaches its stop, whether a cutter gets to every face, whether the buttons click, how the eyepieces slide, whether cable boots and keys stay tight deep in water, and what a jet of hot water does. Results and what they mean for the goggle: [docs/toughness.md](../../docs/toughness.md#strength). The levels are ENV-2, ENV-4, ENV-8 to ENV-10 and ENV-13 in [the requirements](../../docs/requirements.md#toughness).

## Run it

```bash
python3 -m venv ~/fem && ~/fem/bin/pip install gmsh scikit-fem pypardiso manifold3d numpy scipy matplotlib pillow requests
~/fem/bin/python mechanical/strength/strength.py                     # everything, half an hour: results.json and docs/assets/img/strength.png
~/fem/bin/python mechanical/strength/strength.py housing "pod body"  # some of them: their rows take the place of the old ones
~/fem/bin/python mechanical/strength/tight.py                        # how tight every screw is turned, and whether it holds what hangs on it: "The screws under load" below
~/fem/bin/python mechanical/strength/bend.py                         # what gives when the goggle falls, the metal or a screw: "A fall, for the metal" below
~/fem/bin/python mechanical/strength/vibration.py                    # what rings, and how hard it is shaken: "Vibration" below
~/fem/bin/python mechanical/strength/fall.py                         # how far the boards bend when the goggle falls: "A fall, for what is inside" below
~/fem/bin/python mechanical/strength/case.py                         # what goggle and pack feel when their case falls, and how its foam is cut: "The case" below
~/fem/bin/python mechanical/strength/pads.py                         # how far the soft pads are squeezed, and bend their boards: "The soft pads" below
python3 mechanical/strength/squeeze.py                               # how hard every seal is squeezed at the worst sizes: "The seals" below
~/fem/bin/python mechanical/strength/water.py                        # does every O-ring touch metal all the way round, and where does water creep to: "The water" below
~/fem/bin/python mechanical/strength/damp.py                         # how much damp goes through the seals, and how long a bag of drying agent lasts: "The damp" below
python3 mechanical/strength/reach.py                                 # does every screw clamp before it stands on the bottom of its hole: "The screws" below
python3 mechanical/strength/rings.py                                 # does every threaded ring, nut and cap reach its stop: "The rings" below
~/fem/bin/python mechanical/strength/cutters.py                      # do drills, mills and taps get to every face and thread of the metal parts: "The cutters" below
~/fem/bin/python mechanical/strength/keys.py                         # do the three buttons click at every size of their parts, in the cold and under water: "The buttons" below
~/fem/bin/python mechanical/strength/slide.py                        # do the eyepieces slide on their pins, and how far does the picture tilt on the way: "The slide" below
~/fem/bin/python mechanical/strength/sand.py                         # what sand jams, and what it does to the windows: "The sand" below
~/fem/bin/python mechanical/strength/boots.py                        # do the cable boots and the keys stay tight deep in water and under a jet: "The boots and the keys" below
python3 -m venv ~/jets && ~/jets/bin/pip install numpy scipy numba manifold3d pillow
~/jets/bin/python mechanical/strength/jets.py                        # what a jet of hot water hits, how hard, and what comes of it: "The jet" below
~/jets/bin/python mechanical/strength/dent.py                        # a fall onto a corner of the main board's bay: how deep is the dent, and does the ring beside it still seal: "The dent" below
```

`strength.py`, `tight.py`, `bend.py` and `vibration.py` read the shapes from `mechanical/parts/*.step` and the units around them from Onshape, with the same access as `mechanical/onshape/`, or from the
[model built without it](../ONSHAPE.md#without-onshape). The others need only what is in the repository; `squeeze.py` reads the drawings with pdftotext (`poppler-utils`). gmsh needs `libGLU.so.1` (`libglu1-mesa`).
`strength.py` takes one part after the other, half an hour for all of them: two at a time can need more than 16 GB of memory.

**Two versions of the model.** Called plainly, every program calculates the version in this repository, v0.15. Beside it most records and pictures keep v0.14, because the difference says why something was changed. `--before OLDER.glb` calculates that one again from its own 3D file:
`git show d7bce23:docs/viewer/goggle.glb > OLDER.glb` brings it back. `tight.py` and `bend.py` need its STEP files as well, so they do that only in a checkout of `d7bce23`. The names of the two versions stand in `mechanical/onshape/layout.py`.

## The loads

| Load | Value | From |
|---|---|---|
| 20 m of water | 0.2 MPa from outside on everything it reaches | ENV-2 |
| Aircraft's hold | 0.0825 MPa from inside: 18.8 kPa outside at 12,192 m, and the 101.3 kPa the goggle was closed with inside | ENV-4 |
| A fall | 500 g on the mass of both pods, 117 g, in twelve directions. Here the metal is asked: the screws' heads hold it as stiffly as a neighbour would. What the screws bear is asked [below](#the-screws-under-load) | *Estimate* for a stop within a millimetre or two |
| Mount stopped dead | 75 g on the whole goggle, 440 g, held at its mount shoe | ENV-8 |
| The battery pack stopped on one of its ends | 500 g on its four cells, 290 g with their strips and boards: half of each cell's load on the tray's ledge there, half on the lid's, whose screws are held | *Estimate*. "Holds" is what counts: `fall.py` asks for up to 3,760 g |

## How it works

- **Where the water gets to is not marked by hand.** The whole unit is drawn into cells of 0.3 mm, a ball of 0.45 mm radius rolls round it from outside, and every face it reaches gets the pressure. A forgotten
  hole would show up as a wet inside. A cell belongs to the part its middle is in, so it makes no difference in which order Onshape lists the parts.
- **Neighbours hand on what they catch.** The water on a window, a plug or a cover pushes the part it leans on, where the two touch.
- **Only what touches carries.** How far each face stands from its neighbour is measured in the model. A cover's rim stands 0.05 mm from the wall and leans on it only once it has moved that far.
- **Faces may lift off.** A cover rests on the housing's edge without being glued to it: where it would be pulled, it lets go. In an aircraft's hold it hangs on its screws, and its edges press on the housing.
  Each edge of each small face touches or doesn't, and that is looked for until no more than one part in 200 of the force stands on edges that turn out not to touch. Until 2026-12-26 the search ended sooner, and in one of twelve directions the pod carrier came out *1.6 times* as strong as it is, in its weakest *1.1 times*.
- **Quadratic tetrahedra** from gmsh, 1 to 1.8 mm, finer at fillets, solved by scikit-fem.
- **The stress in the tables** leaves out the highest thousandth of the metal. A sharp inner edge has no highest stress in this kind of sum: the finer the mesh, the higher it gets.
- **"Times"** is the yield stress divided by that stress: 276 MPa for 6061-T6, 503 MPa for 7075-T6. For the windows it is the stress glass may carry for good: 25 MPa for germanium, 100 MPa for sapphire, *a third to
  a fifth* of what breaks it.

## Results, model v0.15

`results.json` holds all of them, with the place of the highest stress printed on the way. The weakest is the battery tray, 2.6 times, calculated without the help of its lid. Next are the bottom cover, 3.4 times in an
aircraft's hold, the battery lid, 4.5 times there and under water, and the pod cover, 4.9 times in the hold. The mount bridge starts to bend at 360 g downwards.

## Vibration

`vibration.py`, about four minutes, asks at which frequencies the goggle rings and how hard its thermal core and its metal are then shaken (ENV-10). It writes `vibration.json` and `docs/assets/img/vibration.png`.

| | |
|---|---|
| Bodies | The sensor head with both cameras, 323 g, and two pods, 57.6 g each. Mass, centre and inertia from Onshape. Bridge and mount shoe count as if they moved along, which makes the frequencies a little too low |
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
| The stop | The goggle arrives at 5.4 m/s and *bounces back with 30 %* of that. Nobody knows how it will land, so there are three stops, each half a sine wave: *0.3 ms* flat on a face or an edge, *0.8 ms* on a corner, *0.5 ms* between the two. That makes 3,760, 1,410 and 2,260 g. By hand, with *400 MPa* where metal and concrete meet, a corner of the housing gives way by *2.7 mm* and an edge of 40 mm by *0.6 mm*. The front corners of the underside are round, and [worked out step by step](#the-dent) they give way by only *1.3 mm*, with *2,100 g*: near the middle one of the three stops |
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
| Main board of v0.14, with six screws | *1,490 Hz* | *1.08, 0.77, 0.45* | U5, motion sensor: *4,380, 3,050, 1,770* | C92, 0402: *4,030, 2,870, 1,700* |
| Main board, with a seventh screw | *2,720 Hz* | *0.28, 0.15, 0.07* | U19, beside a screw: *3,730, 2,010, 970* | C9, 0402: *3,770, 2,030, 980* |
| Battery board of v0.14, with two screws | *1,080 Hz* | *1.21, 1.00, 0.68* | U5, beside the cable's plug: *5,160, 4,330, 2,950* | C21, 0402: *7,060, 5,990, 4,130* |
| Battery board, with a third screw | *2,400 Hz* | *0.52, 0.29, 0.14* | L1, charger's coil: *2,370, 1,330, 640* | C21: *3,250, 1,890, 960* |
| Screen board of v0.14, without strips | *1,580 Hz* | *0.83, 0.57, 0.33* | Q2, beside a screw: *7,650, 5,390, 3,120* | C11, 0603: *6,180, 4,070, 2,340* |
| Screen board, with two soft strips | *2,920 Hz* | *0.30, 0.15, 0.07* | L1, beside a screw: *3,060, 1,580, 740* | C8, 0402: *2,220, 1,140, 530* |
| Camera board | *6,090 Hz* | *0.05, 0.03, 0.02* | U1, image sensor: *1,420, 740, 440* | C66, 0402: *770, 400, 240* |
| Button board | *3,980 Hz* | *0.16, 0.08, 0.04* | J1, flat cable: *2,660, 1,260, 710* | C4, 0402: *1,620, 740, 420* |

The screen boards hang in the pods, and the pods' carrier gives way at 1,400 g ahead and 1,280 back. So the last of the three numbers comes nearest to theirs.

What others found when they bent and dropped boards:

- **Chips.** On that phone-sized board none to two of ten chips had lost a joint after 20 falls, in the worst batch four. Of chips of 12 mm with balls 0.5 mm apart [eight had failed after seven](https://smtnet.com/library/files/upload/Drop-Impact-Reliability.pdf) at
  2,900 g; with glue along their edges the first one went after 36. In [another test](https://core.ac.uk/download/19159986.pdf) such glue raised 3 to 11 falls to 33 to 292.
- **Ceramic capacitors.** Bent as fast as in a fall, by 500 to 1,000 millionths, [92 to 202 of 296](https://drum.lib.umd.edu/handle/1903/8861) of size 1206 lost more than a tenth of their capacitance, of size 0402 two to six, of size 0603 none. The same size 1206 with flexible
  ends, which are made for boards that bend slowly, did worse: 286 of 296.
- **Factories** keep their boards below [500 millionths](https://pcbsync.com/ipc-jedec-9704/) while they screw, plug and test them. That is a careful limit for many times and not for one fall.

## A fall, for the metal

`bend.py`, half an hour, follows a fall from 1.5 m without the case until it is used up, and asks what it bends and whether a screw tears before (D-126). It writes `bend.json` and `docs/assets/img/bend.svg`. What it means for the goggle:
[docs/toughness.md](../../docs/toughness.md#what-gives-in-a-fall).

| | |
|---|---|
| The chain | The housing is stopped dead and both eyepieces want to go on: 117 g, *1.72 J*. They hang on their pins, the pins in the lugs of the pod carrier, the carrier on its four screws, those in the housing. The rear pin lies in a slot (D-137), so the front one alone bears what goes along the line between the two. All of them feel the same knock, so for every knock the work that they take up is added. Where it comes to that of the fall, the fall is over |
| Carrier and pods | Loaded in steps of 300 g past their yield stress, by von Mises. From there on they harden evenly up to their tensile strength: 7075-T6 from 503 to 572 MPa, over [11 %](https://asm.matweb.com/search/specificmaterial.asp?bassnum=ma7075t6) of stretch, 6061-T6 from 276 to 310 over *12 %*, where [a shop](https://www.protolabs.com/media/h54d0gnp/2026-026-cnc-material-data-sheet_aluminum-6061-t651_t6.pdf) gives 17 |
| Pins | Beams of 440C, 56 HRC, which [yield at 1,740 MPa](https://www.azom.com/article.aspx?ArticleID=1024), in lugs that give way a little. The eye spacing that is hardest on them counts |
| Screws | As in `tight.py`. They stay elastic here, so their numbers say what they'd have to hold until the fall is over |
| Housing | With the pull of the carrier's rear screws at their threads, and the toes of the carrier's feet on it, at the end of the hardest fall |
| Left out | What the pods rub on their pins, the give of the housing, and of the floor. All of it makes the knock softer |
| Check | `--test`: a hollow ball that yields under pressure up to seven tenths of its radius. Its skin moves *0.5 %* less than by Hill's formula for a metal that doesn't harden |

v0.14's carrier on ordinary screws, if these held, one row for each direction in which the goggle is stopped:

| The pods want to go | The fall is over at | Taken up by the carrier, the pods and their pins, J | Metal of the carrier, of the pods stretched by at most | Pull and push across on the worst screw, N | An eyepiece moves by, and stays bent by, mm | Pins, MPa |
|---|---|---|---|---|---|---|
| ahead | *1,272 g* | *0.96, 0.23, 0.54* | *1.2, 1.4 %* | *852, 434* | *2.7, 0.0* | *1,699* |
| ahead, 60° up | more than *1,500 g* | | | | |
| up | *1,257 g* | *1.62, 0.03, 0.06* | *13.4, 0.0 %* | *3,324, 748* | *4.1, 0.3* | *738* |
| back, 60° up | *1,041 g* | *1.44, 0.08, 0.20* | *7.0, 0.1 %* | *2,996, 668* | *3.9, 0.1* | *1,092* |
| back, 30° up | *1,032 g* | *1.23, 0.14, 0.35* | *2.7, 0.7 %* | *2,492, 547* | *3.5, 0.1* | *1,269* |
| back | *1,261 g* | *0.96, 0.23, 0.53* | *1.5, 1.4 %* | *1,772, 397* | *3.0, 0.0* | *1,683* |
| ahead, 60° down | *1,179 g* | *1.37, 0.10, 0.25* | *3.6, 0.2 %* | *1,251, 492* | *3.0, 0.0* | *1,237* |

v0.15's, front and rear screws:

| The pods want to go | The fall is over at | Taken up by the carrier, the pods and their pins, J | Metal of the carrier, of the pods stretched by at most | Pull and push across on the worst screw, N | An eyepiece moves by, and stays bent by, mm | Pins, MPa |
|---|---|---|---|---|---|---|
| ahead | *1,271 g* | *0.97, 0.27, 0.48* | *0.8, 1.1 %* | *773, 368* and *774, 184* | *2.8, 0.0* | *1,656* |
| ahead, 60° up | *1,807 g* | *1.53, 0.08, 0.11* | *5.1, 0.2 %* | *0, 262* and *3,039, 445* | *4.0, 0.3* | *1,045* |
| up | *1,263 g* | *1.59, 0.06, 0.07* | *4.1, 0.0 %* | *0, 90* and *3,113, 506* | *4.1, 0.2* | *717* |
| back, 60° up | *1,033 g* | *1.41, 0.12, 0.19* | *2.9, 0.3 %* | *0, 69* and *2,721, 444* | *3.9, 0.1* | *1,046* |
| back, 30° up | *1,039 g* | *1.20, 0.19, 0.33* | *1.9, 0.6 %* | *0, 129* and *2,228, 361* | *3.5, 0.1* | *1,239* |
| back | *1,289 g* | *0.94, 0.28, 0.50* | *1.0, 1.2 %* | *0, 194* and *1,572, 256* | *3.1, 0.0* | *1,678* |
| ahead, 60° down | *1,177 g* | *1.31, 0.16, 0.25* | *2.1, 0.4 %* | *1,225, 328* and *1,174, 337* | *3.1, 0.0* | *1,191* |

**Onto the mount's shoe.** In *24 %* of all falls a flat floor meets the shoe first, mostly one of its front corners ([why](#the-dent)). If all of the fall goes straight into that corner, the floor pushes towards the goggle's centre of mass, *0.78* of it back along the bridge's foot and *0.63* down.
So `bend.py` loads the mount bridge there, one of its two joints with real screws, the other one stiff (D-147):

| Joint of the mount bridge | Its worst screw tears at | That comes of a fall from |
|---|---|---|
| Foot on the housing, as in v0.15.3 | *1,248 g* | *0.5 m* |
| Foot on the housing, leaning on the ridge behind it | more than *3,000 g* | more than *2.4 m* |
| Shoe on the bridge, four No. 4-40 of A286 | *1,377 g* | *0.5 m* |

At *3,000 g* the ridge takes *6,419 N*. The housing yields beside it at *2,200 g*, asked once with the same tools. The height counts what bridge, carrier and pods take up, in the harder one of the two directions on either side. What the parts rub on each other isn't counted, nor the shoe's own corner, which is crushed, and that most falls turn the goggle as well.

## The dent

`dent.py`, ten minutes, lets the goggle fall from 1.5 m onto concrete so that a front corner of its underside lands first (ENV-9), and asks how deep the dent gets, whether the ring of the bottom cover still seals beside it, and whether the metal tears (D-146). It writes `dent.json` and
`docs/assets/img/dent.png`. `--test`, a minute, holds it against sums by hand. It needs numba, like `jets.py`. What it means for the goggle: [docs/toughness.md](../../docs/toughness.md#when-a-corner-lands-first).

| | |
|---|---|
| Why this corner | In 20,000 directions, evenly spread, a flat floor touches an eyecup first in *37 %* of all falls, the mount's shoe in *24*, the bottom cover in *21*, the pod carrier in *6*, the button cover in *3*. Under an eyecup rubber gives way first, then [what holds the eyepieces](#a-fall-for-the-metal). Of the shoe [the same section](#a-fall-for-the-metal) says what it does. The bottom cover only has itself, and mostly lands on a front corner |
| What is followed | 24 mm of housing and cover to both sides, cut out of `docs/viewer/goggle.glb` in cells of 0.3 mm with one point each, in steps of 54 ns until the corner has left the floor again. They yield, harden and move far. Housing and cover are two parts: the wall's end slides on the cover, and both lean on each other where they meet |
| Metal | 6061-T6 as in `bend.py`: it yields at 276 MPa and breaks at 310, stretched by *12 %*. Where it is squeezed it goes further, and hardens by *100 MPa* for each time that it gets twice as long |
| When it tears | By Johnson and Cook's measure, in which metal bears less the more it is pulled to all sides, with the numbers for 6061-T6 that [are handed on](https://imechanica.org/node/10269): *47 %* of stretch when it is pulled one way, *33 %* in the bend of a wide sheet |
| The rest of the goggle | One stiff piece with its centre of mass right above the corner. Every other way to land turns the goggle and leaves less for the dent. The pods, 115 g, hang on their carrier, which gives way by *1 mm* for 580 N and bends at *1,650 N* |
| Floor | Stiff. Aluminium rubs on it with *0.3* |
| Left out | The rubber ring and the coat, the screws of the cover, and that the rest of the goggle gives way a little too |
| Check | `--test`: a bar pressed by 3 to 10 % resists as by hand within *2 %*. A plate two or four cells thick springs within *11 %* and folds at *8 %* more. A bar that stops 100 g gets *0.50 mm* shorter, by hand 0.52, and no work is lost |

| A fall from 1.5 m onto a front corner | v0.14: walls of 1.5 mm | v0.15: 1.2 mm, in the corners 1.8 |
|---|---|---|
| The dent, and what stays of it | *1.30 mm, 1.20* | *1.27 mm, 1.18* |
| The floor pushes with up to | *6,900 N* | *6,900 N* |
| It stands still after | *0.38 ms* | *0.38 ms* |
| The ring's room gets narrower and wider by at most | *−0.23, +0.07 mm* | *−0.25, +0.06 mm* |
| Squeezed by, where that is widest, at the tightest, the usual and the loosest sizes | *27, 12, −11 %*; before the fall 34, 19, −3 | *31, 20, 3 %*; before the fall 36, 25, 9 |
| Used up of what the metal bears before it tears, housing and cover | *64 %, 87 %* | *69 %, 97 %* |

**How far to trust it.** Everything hangs on how a few dozen cells fold, so nearly the same calculation was done again: with cells of 0.24 mm, and from a second 3D file of the same shape that is made of other triangles, in which 80 of 51,000 cells differ.

| | The dent, mm | The ring's room gets wider by, mm | So today's ring, squeezed by 25 %, is left with |
|---|---|---|---|
| Corners of 1.8 mm, as drawn: cells of 0.3 mm, of 0.24, the second file | *1.27, 1.28, 1.31* | *0.05, 0.06, 0.12* | *20, 19, 12 %* |
| Walls of 1.2 mm in the corners too (v0.15.3): cells of 0.3 mm, of 0.24 | *1.39, 1.37* | *0.20, 0.12* | *4, 12 %* |
| Walls of 1.5 mm all round (v0.14): cells of 0.3 mm, of 0.24 | *1.30, 1.30* | *0.07, 0.02* | *17, 24 %* |

So the dent is known to *0.04 mm*, but the ring's room only to about *0.05*. What the thick corners are for still shows: with the same cells the room gets wider by only a quarter to a half of what it does where they are thin. In the skin of the cover's lower edge *97 to 101 %* of what it bears is used up, so it may crack there, outside of the ring.

## The case

`case.py`, half a minute, lets the closed case fall from 1.22 m onto each face, edge and corner, 26 times in all (ENV-8), and follows what lies in it (D-136). It writes `case.json`, `docs/assets/img/case.svg`, [`case-foam.pdf`](case-foam.pdf), the sheets of foam at their true size, and `docs/viewer/case-foam.glb` for the
[pictures](../ONSHAPE.md#one-3d-file-of-everything) that `draw.mjs --case` makes. `--test` holds it against what others measured and what can be worked out by hand. What it means for the goggle: [docs/toughness.md](../../docs/toughness.md#in-its-case).

| | |
|---|---|
| The case | It arrives at 4.9 m/s and either stops dead or springs back within *3 ms*, with *0.3* of that speed. How a real one does is not known. An [army report](https://apps.dtic.mil/sti/pdfs/AD0668838.pdf) saw boxes spring back only after their load had felt the most, which speaks for the first |
| Goggle and pack | Two stiff bodies, in cells of 1 mm from the 3D file, with the weights and centres that `strength.py` finds. Each can move and turn |
| The foam | From every 4 mm of their surface a column reaches in each of the case's six directions to its wall, or to the other body. It pushes once the air in it is used up, so a wall of foam with air behind it counts for nothing until it has crossed that air |
| How hard it pushes | Closed-cell polyethylene of 32 kg/m³. Its stress goes by the energy that each volume of it has taken up, as the US Air Force [measured](https://www.aflcmc.af.mil/Portals/79/Documents/AFPTEF/PE-temperature-curves-Type1.pdf) at -40, 23 and 60 °C with blocks of 2 and 4 inches. On the way back it pushes with *35 %* of that |
| What they bear | The pods' carrier in its weakest direction and the mount's screws in each, from `tight.json`. For thermal core and cells, whatever rings inside them between 100 and 5,000 Hz is followed through the falls and through the jolts of their tests, as in `fall.py` |

| Held against | Measured or worked out | Here |
|---|---|---|
| The Air Force's falls from 36 inches on 2 inches of foam, at -40, 23, 60 °C | 83, 64, 70 g | 86, 71, 72 |
| On 4 inches | 47, 36, 36 g | 47, 37, 36 |
| On 6 inches, which the foam's law was not fitted to | 33, 26, 27 g | 29, 25, 25 |
| A cube of 449 g on 12 cm² of foam 50 mm thick, by the energy that the foam has to take up | 113 g | 111 |
| The same hit 20 mm beside its middle, so that it turns: pushes like a cube of 270 g | 58 g | 56 |
| Half a wave of 100 g for 8.1 ms, on a part that rings at 100 Hz | 171 g | 170 |

The first number holds if the case stops dead, the second if it springs back. v0.14 came within 6 g, 1 mm and 1° of all this:

| | -40 °C | 23 °C | 60 °C |
|---|---|---|---|
| Goggle, the hardest of the 26 falls, g | *130, 169* | *107, 146* | *102, 156* |
| Half of its falls stay below, g | *106, 122* | *60, 76* | *58, 79* |
| Pack, the hardest, g | *160, 202* | *113, 176* | *117, 198* |
| Half of its falls stay below, g | *129, 153* | *62, 78* | *56, 81* |
| Room that is left between them and the wall, mm | *12, 11* | *8, 8* | *6, 5* |
| Goggle and pack lean by at most, degrees | *16, 26* and *17, 26* | *23, 35* and *26, 37* | *28, 38* and *36, 38* |

What the numbers turn on, at any temperature and with both ways to stop, v0.14 and v0.15:

| | Goggle, g | Pack, g | Room, mm |
|---|---|---|---|
| As it should be | *170, 169* | *196, 202* | *4.1, 4.6* |
| Without the cable's plugs. The 3D file has them, in the case they are pulled out | *165, 163* | *197, 201* | *4.0, 4.0* |
| Foam a fifth harder | *175, 175* | *210, 212* | *5.6, 6.1* |
| A fifth softer | *178, 174* | *218, 226* | *2.5, 2.9* |
| 2 mm of play all round | *171, 170* | *199, 204* | *2.1, 2.6* |
| Every hole cut 2 mm wider | *176, 173* | *234, 243* | *2.1, 2.7* |
| Every hole cut 2 mm narrower | *180, 179* | *196, 198* | *5.1, 5.4* |
| Foam all round, against both everywhere | *417, 421* | *427, 427* | *9.7, 8.8* |

When goggle or pack change their shape, the holes are drawn again by three rules. Where foam is to hold, the cut lies up to 3 mm inside the outline, everywhere else 20 mm away. What stops a body stands at the height of its centre of mass, or it turns over: with the pack one sheet higher it leant by *72°* in the heat. And
the foam that holds is 30 mm thick or more, because a thinner wall is squeezed flat.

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
| FPGA, in v0.14 | *38, 12, none* | *68, 10, 0* | *14, 2, 0* |
| in v0.15 | *39, 25, 10* | *51, 14, 2* | *11, 3, 0.5* |
| Memory, in v0.14 | *39, 16, none* | *21, 4, 0* | *11, 2, 0* |
| in v0.15 | *39, 26, 11* | *16, 5, 1* | *8, 2, 0.4* |
| Each converter, in v0.14 | *38, 17, none* | *1.8, 0.4, 0* | |
| in v0.15 | *52, 32, 9* | *3.7, 1.2, 0.2* | |
| Each of the core's two, in v0.14 | *31, 0, none* | *3.6, 0, 0* | |
| in v0.15 | *47, 30, 9* | *9.2, 3.4, 0.6* | |
| Each light driver, 2.5 mm | *55, 44, 30* | *5.5, 2.0, 0.6* | |
| Each of a screen's three | *32, 20, 6* | *4.3, 1.9, 0.4* | |
| Battery charger | *32, 20, 6* | *2.3, 1.0, 0.2* | |

Under them the main board bends by *0.07 mm* at the tightest and stretches by *1,000 to 1,100 millionths* at one resistor; as usual by *200 to 300*. The screen board bends by *0.02 mm*.

Up to *19 g* the pads hold the core against its seat, v0.14's didn't at all. Then a knock of 40 g for 11 ms drives it *0.18 mm* into them, in v0.14 *0.28*, and one of 75 g for 6 ms *0.37 mm* in both.

## The seals

`squeeze.py`, a second, asks of every seal how hard it is squeezed when ring, groove and wall all come out at the worst that the shop drawings allow (D-120). It writes `squeeze.json` and `docs/assets/img/squeeze.svg`. What it means for the
goggle: [docs/toughness.md](../../docs/toughness.md#how-hard-the-seals-are-squeezed).

| | |
|---|---|
| Sizes | Written in the program as they stand on the drawings in `mechanical/parts`, and looked up there at each run. It stops when a drawing says something else |
| Three states | Tightest: the thickest ring in the shallowest groove, at the side to which the cover is pushed. Usual: every size in the middle, the cover too. Only the lens cells lie at one side then: they turn in their threads with play, and the face pushes on them through the eyecup. Widest: the thinnest ring in the deepest groove, at the far side |
| Rings | 1 mm, *±0.08* by [ISO 3601-1](https://www.polymax.co.uk/o-ring-tolerance-guide). Stretched round their grooves by up to 5 % they get up to 3 % thinner ([Trelleborg](https://www.trelleborg.com/-/media/tss-media-repository/tss_website/pdf-and-other-literature/catalogs/o_ring_gb_en.pdf)) |
| Walls | A ring of 70 Shore pushes with *0.3 to 1.2 N* on each millimetre as usual, and up to *3.4*, by *Lindley's formula*. How far a thin wall gives way to that comes from the finite elements of `strength.py` (`--walls`, two minutes): *0.06 mm* for 1 N/mm at the battery tray, held by its lid's seven screws, and *0.02 mm* or less elsewhere |
| Cold | Fluorosilicone, of which v0.14's rings were, shrinks by [0.0002 a degree](https://parker.com/promotionsite/oring-ehandbook/us/en/ehome/Coefficient-of-Thermal-Expansion). The metal holds a ring lengthwise, so all of it goes into its thickness: *0.02 mm* from 20 to -46 °C |
| Years | A ring doesn't spring back from *30 %* of its squeeze any more. Fluorosilicone takes [decades](https://www.sandia.gov/research/publications/details/predicting-the-lifetime-of-fluorosilicone-o-rings-2008-11-01/) to get there at room temperature |
| By chance | 200,000 goggles, every size anywhere between its limits with the same likelihood, the rings of one kind from one bag |

At its tightest, as usual, and at its widest, in percent of the ring's thickness:

| Seal | In v0.14 | In v0.15 |
|---|---|---|
| Covers of pods, housing and buttons | *34, 19, none* | *36, 25, 8* |
| Battery lid | *29, 16, none* | *31, 22, 7* |
| Lens cells | *40, 11, none* | *40, 22, 10* |
| Camera cells | *32, 18, 1* | *38, 26, 9* |
| Caps of the battery sockets | *38, 21, none* | *40, 27, 9* |
| Charging cap | lay on a thread | *41, 28, 10* |
| Camera windows, between two faces | *42, 29, 14* | *30, 20, 8* |
| Thermal window, mount bridge, between two faces | *33, 23, 10* | *36, 26, 13* |
| Keys | *22, none, none* | *37, 25, 10* |
| Cable boots | nothing pressed on them | *38, 26, 14* |

Of v0.14's goggles made up by chance *1.2 %* had a ring that misses its wall at one side, *35 %* one squeezed there by less than 5 %, *91 %* one below 10 %. Of v0.15's none is below 10 %. The rings' makers ask for
[10 to 35 %](https://www.trelleborg.com/-/media/tss-media-repository/tss_website/pdf-and-other-literature/catalogs/o_ring_gb_en.pdf) between walls that don't move, and by an old rule for [0.18 mm](https://o-ring.info/en/o-ring/Technical%20Handbook/07%20-%20ERIKS%20nv%20-%20O-ring%20Technical%20handbook%20-%20Designing%20with%20Rubber%20-%20New%20-%20.pdf)
with any ring. As usual it is *0.20 to 0.28 mm*, at the widest *0.06 to 0.14*. That is why every ring is measured before it goes in, and every closed goggle tested for leaks.

At the tightest the groove is full. Then the ring itself keeps its cover from going all the way to that side.

## The water

`water.py`, a minute and 3 GB of memory, asks two things of the 3D file that no other check here does (D-129). It writes `water.json` and `docs/assets/img/rings-all-round.svg`. What it
means for the goggle: [docs/toughness.md](../../docs/toughness.md#do-the-rings-touch-all-the-way-round).

**Does every O-ring touch metal all the way round?** `squeeze.py` takes the walls as straight and whole. Here each ring is followed at steps of 0.1 mm, and at each it has to touch one part on one side and *another* part on the other.

| | |
|---|---|
| Between two walls | The ring and all that lies beside it are cut through in the ring's middle plane. The model draws rings squeezed, so more than 0.06 mm to the nearest metal is a gap |
| Between two faces | 0.06 mm before and behind the ring, on its middle line, there has to be metal |

**Where does water creep to?** Each unit is drawn into cells of 0.15 mm, 260 million for the sensor head. Water goes from outside through air and along every joint, however tight the model draws it.

| | |
|---|---|
| What holds it | Rubber and glue, by their names at the top of the program. Rubber swells by 0.3 mm into the room beside it, glue fills what is nearer than 0.45 mm to both of its parts, a sealing screw has a ring of its own under its head |
| What doesn't | Any two parts that only touch, so every thread too, though there is locker or grease in it |
| Dry | A place between the electronics isn't joined to the outside. If it is, the way in is printed, joint by joint |

| | v0.14 | v0.15 |
|---|---|---|
| Rings that touch on their whole length | 16 of 18. The rear cover's on 85 %, up to 0.42 mm from its wall. The one behind the battery socket in the mount bridge on 80 %, 0.75 mm | 20 of 20 |
| Sensor head | Wet, along the rear cover | Dry |
| Eyepieces, battery pack | Dry | Dry |
| What it reaches outside the seals | | 53 screws and pins, and for each eyepiece *490 mm²* of thread |

The areas in `water.json` are counted by cells: on slopes and round shapes *up to a third* too much.

## The damp

`damp.py`, a minute and 4 GB of memory, asks what goes through a seal that is tight: rubber lets water's vapour through (D-135). It writes `damp.json` and `docs/assets/img/damp.svg`, `--test` holds it
against what can be worked out by hand. What it means for the goggle: [docs/toughness.md](../../docs/toughness.md#does-it-fog-inside).

| | |
|---|---|
| What lets how much through | At 25 °C, in millionths of a cm³ of vapour that a second drives through a cube of 1 cm for each cm of mercury: 1.37 for fluorosilicone, 0.038 for EPDM and 1.8 for silicone, the means of what [Sandia measured](https://www.osti.gov/servlets/purl/6884480). DOWSIL 3145 counts like another [silicone with 30 % of silica](https://av.cmd2.avantorsciences.com/pub/rq/ddl?ddl_k=moisture_permeability_of_silicone_systems_part_1), 2.1, the spot light's lens like [polycarbonate](https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-26070.pdf), 0.14. In the heat EPDM lets more through, 5 kcal/mol, the others hardly |
| Keys, boots, valve, beads, glued joints | Cells of 0.15 mm, as in `water.py`. The vapour spreads through the soft ones from room to room, and the rooms between two seals settle where as much goes in as out |
| O-rings | Their length, times 0.82 for a round cord squeezed by 28 %. That number comes from a plane picture of the cord. A sealing screw counts as a ring 9.1 mm round, *a guess*, because its maker gives no size |
| Wires and flat cables | Left out, but for the two that go through the bead of the buttons' chamber. What creeps along between the strands inside six wires, *about a tenth* of the rest, is left out too |
| The drying agent | Molecular sieve 3A by the [formula of a laboratory of the Department of Energy](https://www.osti.gov/servlets/purl/1179788). A bag is full when at 49 °C it gives off as much vapour as ice at -40 °C. It then holds 11 % of its weight, and 3 % were in it from the start, because it was baked in ordinary air |
| The air outside | A room of 22 °C and 50 %. A jungle of 29.8 °C and 88 %, the mean of cycle B2 in MIL-STD-810H. The chamber of its method 507.6, every day from 30 to 60 °C and back at 95 % |

| Held against | Worked out or measured | Here |
|---|---|---|
| Two plugs round a pin with a room between them, by hand, in the same millionths | 1.48 | 1.48 |
| A flat ring, from its rim to its hole, by hand | 1.46 | 1.48 |
| 1 cm of an O-ring squeezed by 20 %, by [Parker's rule of thumb](https://engineersedge.com/fluid_flow/oring_leak_rate_13605.htm), good to a half | 0.98 | 1.09 |
| Molecular sieve at 30 °C under air with a frost point of -40 °C, measured | 14.6 % | 15.1 % |

| What gets in, millionths of a cm³ a second for each cm of mercury | v0.14 | v0.15, were its rings of fluorosilicone and without the bead | v0.15 |
|---|---|---|---|
| Sensor head | Two rings without a whole wall, nothing to calculate | 165 | 12.4: fillings of the pod cables 30 %, rings 24 %, bead 21 %, glued windows 20 % |
| Eyepiece | 33 | 32 | 5.8: silicone round the glass 51 %, filling of the cable 36 %, two rings 13 % |
| Battery pack | 54 | 74 | 7.3: valve 74 %, rings 26 %. With a valve of EPDM *2* |

The leaks of a goggle that has passed its test for leaks don't count beside that. In a missile's housing [Raytheon reckoned](https://core.ac.uk/download/357338036.pdf) with 4.6 g through the rubber and 0.09 g through leaks in 15 years, and found such sums right to a factor of two or three.

## The screws

`reach.py`, ten seconds, asks of every screw whether it clamps its part before it stands on the bottom of its hole (D-121). It writes `reach.json` and `docs/assets/img/reach.svg`. What it means for the goggle:
[docs/mechanical.md](../../docs/mechanical.md#does-every-screw-clamp).

| | |
|---|---|
| Room | From the 3D file: along the axis of each screw from its tip to the next metal, and the metal behind that |
| Countersunk heads | Really [2.7 to 3.0 mm](https://cdn.standards.iteh.ai/samples/57373/eec1f81ca47845038a18aa4c66b91e22/ISO-7046-1-2011.pdf) wide with M1.6 and 4.4 to 4.7 with M2.5, in countersinks of 3.5 and 5.4 mm. So the screw goes *0.25 to 0.5 mm* farther in than drawn |
| Length | *±0.20 mm* at 3 mm, *±0.24* at 4 to 6, *±0.29* at 8 and 10, by the same standard. The sealing screws are shortened by hand, +0/-0.3 |
| Hole | The last thread before the bottom isn't there: taps leave [1.5 to 2](https://fr.abrams-industries.com/tools/specifications/) uncut, and the pointed end of a screw takes up to one of them back. The hole may be 0.1 mm too shallow, the clamped part 0.05 too thin, a circuit board [a tenth of its thickness](https://jlcpcb.com/capabilities/pcb-capabilities), at least 0.1 |
| Thread | Counted every tenth of a millimetre where metal lies round the screw. Aluminium 6061-T6 shears off at 207 MPa, over *0.7* of the cylinder round the thread. The screws count as class 50, which most of them exceed |

Room left as usual and at the worst, mm; below nothing the screw stands on the bottom first:

| Place | In v0.14 | In v0.15 |
|---|---|---|
| Pod carrier | *-0.47, -0.99* | *0.73, 0.21* |
| Pod carrier, rear screws | the same | *0.49, 0.05* |
| Frames of the cable boots | *-0.43, -0.90* | *0.37, -0.06* |
| Key plate | *-0.37, -0.80* | *0.42, -0.01* |
| Rear cover, button lid | *-0.08, -0.55* | *0.92, 0.49* |
| Bottom cover, sealing screws | *-0.01, -0.45* | *0.49, 0.34* |
| Pod covers | *0.12, -0.35* | *1.12, 0.69* |
| Main board | *0.09, -0.41* | *1.09, 0.59* |
| Screens and their boards | *0.17, -0.32* | *0.51, 0.02* |
| Battery lid | *0.19, -0.25* | *2.19, 1.80* |
| Rear cover, sealing screws | *0.29, -0.10* | *0.29, 0.14* |
| Battery board | *0.99, 0.53* | *0.65, 0.19* |

The button board, the mount bridge, the camera boards and the purge port have *0.2 mm* or more at the worst in both.

## The screws under load

`tight.py`, five minutes, asks of the nine joints that something pulls at whether their screws bear it, and how tight they are turned (D-126). It writes `tight.json`. What it means for the goggle:
[docs/mechanical.md](../../docs/mechanical.md#how-tight-is-each-screw-turned).

| | |
|---|---|
| A screw | A spring as stiff as a shank twice as long as it is thick. It pulls on the faces under its head and can't push; sideways it holds *a third* as stiffly. So every screw gets its own share. A head taken as a stiff plate on a shank that bends gets *5 to 8 %* more |
| Its clamp | Isn't counted on. An M1.6 screw turned tight is only *1 to 2 µm* longer than before, one of M3 titanium *3 to 8*, and [faces settle](https://www.boltscience.com/pages/embedding.htm) by 1 to 7. So the numbers are what a screw has to hold alone |
| The part | The shop's own file in quadratic tetrahedra of 2 mm. It leans on its neighbour where the two touch and may lift off. What it rubs isn't counted: all that goes sideways goes to screws and dowels |
| The loads | 500 g on both pods in twelve directions, 75 g on the whole goggle in five, and on every cover the air that stays inside in an aircraft's hold |
| What a screw bears | Where it stretches for good and where it tears, at the least. Stainless steel of [class 50](https://www.trfastenings.com/knowledge-base/metric-screws/stainless-steel-mechanical-properties) 210 and 500 MPa: a shop that names no class doesn't promise more. [Titanium, grade 5](https://www.smithmetal.com/pdf/titanium/ti-6al-4v-grade-5.pdf), 828 and 895. [A286](https://aircraftmaterials.com/data/alstst/A286.html) 655 and 1,103. A countersunk or low head [tears off at four fifths](https://cdn.hobson.com.au/documents/article-reduced-loadability-screws-220222.pdf) of that |
| The torque | By VDI 2230, with *0.12 to 0.30* of friction in the thread and under the head, wet with thread locker, and a driver that turns 6 % too much or too little. However little it rubs, no screw gets more than 95 % of what stretches it. [Bossard's table](https://bossard.com.cn/-/media/bossard-group/website/documents/technical-resources/en/f-047-en.pdf) comes out *0 to 7 %* lower |

| Joint | Screws | Its hardest load | Pull, push across, N | Stretches for good, tears at, N | So many times the load |
|---|---|---|---|---|---|
| Pod carrier of v0.14 | 4 x M2.5, stainless | 500 g, back, 60° up | *1,444, 302* | *712, 1,356* | *0.5, 0.9* |
| Mount bridge of v0.14 | 4 x M2.5, stainless | 75 g, sideways | *189, 134* | *712, 1,695* | *2.4, 5.7* |
| Mount shoe of v0.14 | 4 x No. 4-40, stainless | 75 g, sideways | *504, 369* | *819, 1,950* | *1.0, 2.4* |
| Rear cover | 4 x M1.6, stainless | aircraft's hold | *43, 10* | *267, 508* | *5.8, 11.0* |
| Rear cover, sealing screws | 2 x M2, stainless | aircraft's hold | *101, 17* | *435, 1,035* | *4.1, 9.8* |
| Bottom cover, sealing screws | 4 x M2, stainless | aircraft's hold | *96, 10* | *435, 1,035* | *4.5, 10.6* |
| Button lid | 4 x M1.6, stainless | aircraft's hold | *27, 3* | *267, 508* | *9.7, 18.5* |
| Pod covers | 8 x M1.6, stainless | aircraft's hold | *47, 8* | *267, 508* | *5.4, 10.4* |
| Battery lid of v0.14 | 8 x M2, stainless | aircraft's hold | *292, 87* | *435, 1,035* | *1.3, 3.1* |
| Pod carrier, rear screws | 2 x M3, titanium | 500 g, back, 60° up | *1,317, 204* | *4,165, 4,502* | *3.1, 3.3* |
| Pod carrier, front screws | 2 x M2.5, titanium | 500 g, ahead, 60° down | *525, 137* | *2,807, 2,427* | *4.2, 4.2* |
| Mount bridge | 4 x M2.5, titanium | 75 g, sideways | *177, 120* | *2,807, 2,427* | *8.9, 8.9* |
| Mount shoe | 4 x No. 4-40, A286 | 75 g, sideways | *504, 373* | *2,554, 4,302* | *3.1, 5.3* |
| Battery lid | 7 x M2, titanium | A cell fails, 3.5 bar | *1,090, 327* | *1,714, 1,853* | *1.4, 1.5* |

Pull and push across are taken together, a push across counting 1.7 times.

| Screw | Torque | Clamps with | Uses at most, of what stretches it |
|---|---|---|---|
| M1.6, stainless, countersunk | 0.06 N·m | *70 to 179 N* | *79 %* |
| M2, stainless, pan head | 0.12 N·m | *138 to 349 N* | *93 %* |
| M2, titanium, cylinder head | 0.12 N·m | *138 to 349 N* | *24 %* |
| M2.5, stainless, countersunk | 0.24 N·m | *182 to 472 N* | *76 %* |
| M2.5, stainless, pan head | 0.24 N·m | *224 to 570 N* | *92 %* |
| No. 4-40, stainless, cylinder head | 0.30 N·m | *251 to 624 N* | *90 %* |
| M2.5, titanium, countersunk | 0.45 N·m | *341 to 886 N* | *36 %* |
| M2.5, titanium, low head | 0.45 N·m | *419 to 1,068 N* | *44 %* |
| M3, titanium, cylinder head | 0.45 N·m | *354 to 907 N* | *25 %* |
| No. 4-40, A286, cylinder head | 0.45 N·m | *377 to 936 N* | *43 %* |

## The rings

`rings.py`, a second, asks of every ring, nut and cap that is screwed on, and of the eyepieces, whether it comes to its stop before its thread runs out (D-122). It writes `rings.json` and
`docs/assets/img/eyepiece-stop.svg`. What it means for the goggle: [docs/mechanical.md](../../docs/mechanical.md#do-the-rings-reach-their-stops).

| | |
|---|---|
| Where a thread ends | From the 3D file, which draws threads plain. A thin sleeve pushed along the thread from its middle finds the first metal that stands in the way. Where there is none, a second one, as deep as the cutting tool goes, finds how wide the free groove is |
| Run-out | *1.25 pitches* where a shop keeps it short, *2.5* as usual, by [ISO 3508](https://saolamfg.com/guides/thread-relief-groove) |
| The other part | Its first full turn stands *0.6 of a pitch* back from its end, because its edge is broken as deep as the thread |
| Free grooves | A groove needs at least the width of the tool's own profile, *0.87 of a pitch* inside and *0.83* outside. ISO 4755 asks for 1.6 to 3 pitches. Those of the thermal window, the socket chambers, the pod's body and the ring before the eyepiece have that, the others *0.93 to 1.4*, because there is no more room. So the threads are milled, or cut from the groove outwards, and the drawings say it |
| Eyepiece | From where the model shows it, it moves 0.66 mm towards the eye for +2 dioptres and 0.71 away for -4. The O-ring counts as lying at the rear end of its groove. The stop line touches the edge of the pod's thread and the edge of the cell |

| Thread | Room at the stop in v0.14 | Turns that held in v0.14 | In v0.15 | Free groove there |
|---|---|---|---|---|
| Camera nuts | 0.00 mm | 3.2 | 1.8 | 0.55 mm |
| Caps over the camera windows | 0.05 mm | 3.9 | 2.0 | 0.55 mm |
| Ring over the thermal window | 0.22 mm | 3.6 | 3.6 | 0.80 mm |
| Caps of the battery sockets | 0.02 mm | 8.0 | 6.5 | 0.80 mm |
| Cap over the charging socket | 0.30 mm | 5.7 | 2.1 | 1.00 mm |
| Eyepieces | 0.07 mm | 2.9 | 2.9 | 0.70 mm |
| Rings before the eyepieces | | | 1.9 | 1.06 mm |

Two turns are little, but even the ring before the eyepiece, on 1.9 turns of M39 x 0.5, would let go at *several thousand newtons*. The air in the pod pushes on it with 93.

## The cutters

`cutters.py`, four minutes, asks of every metal part whether drills, mills and taps of real length get to all of it, and how much metal stays where they don't (D-123). It writes `cutters.json` and
`docs/assets/img/cutters.png`. What it means for the goggle: [docs/mechanical.md](../../docs/mechanical.md#can-a-cutter-get-everywhere).

| | |
|---|---|
| The part | From the 3D file, laid into cells of 0.12 to 0.2 mm. FN-145, which only the pod for the ready-made eyepiece has, from its STEP file: that needs OCP besides |
| End mills | 10, 6, 4, 3, 2, 1.5, 1, 0.8 and 0.5 mm. As usual one stands out of its holder by 4 of its diameters, a long one by 8, a very long one by 12, none by more than 70 mm. Those under 3 mm have a shank of 3 mm, which begins behind 4, 8 or 12 of their own diameters. The holder is 20 mm wide. Shops call a pocket deep [from 6 diameters on](https://www.hubs.com/knowledge-base/how-design-parts-cnc-machining/) |
| Where a mill may stand | Wherever cutter, shank and holder clear all metal above them, as it is in the finished part: from each of the six sides, from the twelve halfway between two of them, and with the mount bridge also along its leaning arm |
| Drills | Round holes up to 7 mm, 12 diameters deep |
| Side cutters | 2 to 16 mm wide, 0.3 to 0.5 mm thick, on a neck half as wide, 5 to 40 mm out of the holder. They come down beside the metal and move in at one height. They stand for thread mills and for the groove tool of a lathe too |
| Taps | M1.6, M2 and M2.5 with the usual sizes of [DIN 371](https://voelkel.com/en/machine-tap-din-371-form-b-hsse-6g-m-2.5-x-0.45/32522): thin over 8 or 9 mm, then a shank of 2.5 or 2.8, 22 to 32 mm out of the holder |
| Large threads | Those of `rings.py`, by a side cutter that stands along their axis |
| What stays | Where all of them fail, cell by cell: how many mm³, and whether another part of the goggle would stand in it. Spots of less than 0.05 mm³ aren't listed |

| Part | Surface in v0.15 | In reach of long mills only, in v0.14 | In v0.15 | Metal that stayed in v0.14 | Stays in v0.15 |
|---|---|---|---|---|---|
| FN-111 Sensor housing | 338 cm² | 6.3 % | 6.6 % | 17.5 mm³ in 6 spots | 1.5 mm³ in 4 spots |
| FN-126 Mount bridge | 76 cm² | 9.2 % | 8.7 % | 8.4 mm³ in 5 spots | 0.6 mm³ in 3 spots |
| FN-132 Battery lid | 257 cm² | 0.4 % | 0.3 % | 2.5 mm³ in 7 spots | 0.3 mm³ in 2 spots |
| FN-131 Battery tray | 362 cm² | 1.3 % | 2.9 % | 2.2 mm³ in 9 spots | 1.3 mm³ in 5 spots |
| FN-113 Bottom cover | 82 cm² | 0.0 % | 0.0 % | 1.2 mm³ in 4 spots | none |
| FN-112 Rear cover | 68 cm² | 0.0 % | 0.0 % | 1.1 mm³ in 4 spots | none |
| FN-102 Pod cover | 41 cm² | 0.0 % | 0.0 % | 0.3 mm³ in 4 spots | none |

Every tap gets in, 64 of them in one of each part (63 in v0.14), and every large thread can be cut all round, in both versions. A mill at any other angle, as five axes allow, would reach half of the metal that stays under the housing's nose and next to nothing of the rest: tried once, in steps of 15°.

A worker process once hung for good inside manifold3d, which starts threads of its own. So the parts are laid into cells by numpy, and manifold3d is only asked outside the workers.

## The buttons

`keys.py`, a good minute, presses a button at every size that drawings and makers allow (D-124): by a finger, after a cold night, on a mountain and under water. It writes `keys.json` and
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
| Room between key and switch | The frame 4.70 ±0.05 mm above the posts of board F, in v0.14 ±0.15. Board F 1.00 ±0.10. Up to *0.05* of solder. The switch [1.5 +0.2/-0.1](https://www.lcsc.com/product-detail/C202424.html). The key's plunger ±0.10, class M1 of ISO 3302-1 for [moulded rubber](https://www.martins-rubber.co.uk/wp-content/uploads/2021/08/standard-tolerance-guide-sheet.pdf), in v0.14 ±0.15, M2 |
| How often | 200,000 goggles, every size evenly spread between its limits. *A good shop keeps closer to the middle* |

| What a finger needs, N | In v0.14 | In v0.15 |
|---|---|---|
| From the tightest room to the widest | *0.8 to 12* | *2.8 to 4.9* |
| With rubber 5 points softer or harder | *0.7 to more than 12* | *2.7 to 5.1* |
| With a switch a fifth lighter or heavier | *0.5 to more than 12* | *2.2 to 6.1* |

In an aircraft's hold the air inside pushes a cap out by *0.9 mm*, and stretches its web to *1.7* times its length; in v0.14 it was *1.2 mm* and *2.0*. Silicone tears at *four times* and more.

## The slide

`slide.py`, a minute, asks whether an eyepiece goes on its two pins and slides on them at every size that the drawings allow, and how far its picture tilts on the way (MEC-2, D-137). It writes `slide.json` and `docs/assets/img/slide.svg`. `--test` holds it against ten sums by hand.
What it means for the goggle: [docs/mechanical.md](../../docs/mechanical.md#do-the-eyepieces-slide).

| | |
|---|---|
| Sizes | Written in the program as they stand on the drawings in `mechanical/parts`, and looked up there at each run. It stops when a drawing says something else |
| The pins | [2.992 to 2.998 mm](https://us.misumi-ec.com/pdf/fa/2019/2019_US_0202_003.pdf), bowed by up to *0.009*: their maker lets a [longer shaft](https://th.c.misumi-ec.com/book/THA_EconomySeries_e-catalog2025/files/basic-html/page430.html) of 3 mm be 0.05 off a straight line for each 100. They lie in the carrier's lugs as their glue has set. In v0.14 that was against the wall of each hole, on whichever side chance leaves them, if only the eyepiece goes on. In v0.15 the drag screw draws both pins together while it sets |
| The eyepiece | Stiff. It touches each pin at four edges, the ends of two short bearings. Weight and screw push it as far as these let it: a linear programme with five unknowns, at five places of its way |
| Friction | *0.15* between hard coat and greased chrome, *0.17* for nylon, which has [0.17 to 0.43](https://formerra.com/sites/default/files/2021-07/minlon-and-zytel-design-info.pdf) on dry steel. After a push from any side it holds the eyepiece a little off its place |
| The drag screw | Under load nylon has [six tenths](https://quickparts.com/wp-content/uploads/2023/04/zytel®-101l-nc010-gb.pdf) of its stiffness left after a thousand hours, and it gets [0.6 %](https://formerra.com/sites/default/files/2021-07/minlon-and-zytel-design-info.pdf) shorter from ordinary to dry air. The rubber is counted by *Gent's formula*, and after years as *30 %* set |
| By chance | 400 eyepieces, every size anywhere between its limits with the same likelihood, and 400 more with each size at one of its limits |

Half of the eyepieces stay below the first number, nine of ten below the second, all below the third, in arcminutes:

| | v0.14 | Every size at a limit | v0.15 | Every size at a limit |
|---|---|---|---|---|
| Don't go on their pins, or jam on the way | *2 %* | *19 %* | none | none |
| The picture tilts up or down on the way | *0.9, 2.3, 4.5* | *1.3, 3.3, 9.1* | *0.5, 1.1, 2.8* | *0.9, 1.6, 3.1* |
| It leans to one side | *0.4, 1.0, 2.7* | *0.8, 1.4, 2.6* | *0.3, 0.9, 1.7* | *0.7, 1.3, 1.8* |
| It turns to one side | *0.3, 0.9, 1.9* | *0.8, 1.3, 2.7* | *0.3, 0.9, 1.8* | *0.8, 1.4, 1.8* |
| Friction holds it off its height by another | *0.9, 2.8, 7.3* | *0.8, 2.9, 8.8* | *0.8, 0.9, 1.2* | *0.8, 1.1, 1.5* |
| Up or down by 3 arcminutes at most, without and with friction | *93, 73 %* | *71, 50 %* | *100, 99 %* | *99, 96 %* |
| It tips when the screw doesn't press | *21, 28, 33* | *18, 30, 35* | *16, 20, 23* | *15, 22, 25* |

| | v0.14 | v0.15 |
|---|---|---|
| The screw presses with, when new, after years, then at -40 °C, and in dry air too | *8.0, 4.7, 0.5, 0 N* | *7.1, 5.0, 4.8, 4.7 N* |
| So the eyepiece keeps its place up to a knock of, at first and in the end | *3.5 and 0.5 g* | *3.2 and 2.3 g* |
| And up to a push from below at its eyecup of | *1.3 and 0.2 N* | *1.1 and 0.8 N* |
| To slide it, a finger at its side needs | *2.5 to 7.9 N* | *2.1 to 6.5 N* |
| However hard one pushes, it jams from a friction of, at its side and at the eyecup | *0.42 and 0.23* | *0.46 and 0.26* |

Tried and dropped: finer sizes alone. With every one of them within 0.01 mm *9 of 400* eyepieces still jam on two round holes. A slot for the front pin in place of the rear one: then neither the weight nor the screw keeps the picture level. And with round holes the screw must not be tightened while
the glue sets: *77 of 400* eyepieces would be stuck, because it draws the pins together by more than the play in the rear hole.

## The sand

`sand.py`, ten seconds, asks what dust and sand do outside the seals (ENV-3, D-138). A gap that stays narrower than a grain never sees one, and a gap that is always wider lets it fall out again. What jams is a gap that opens, takes a grain in and closes. So the program moves each part along its way
in the 3D file and looks for the thickest grain that gets in. Then it counts the sand that the test blows at each window. It writes `sand.json` and `docs/assets/img/sand.svg`. `--test` holds it against ten sums by hand.
What it means for the goggle: [docs/toughness.md](../../docs/toughness.md#in-dust-and-sand).

| | |
|---|---|
| The test | [Method 510.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-510.7-Sand-and-Dust.pdf). Sand of 0.15 to 0.85 mm, nine tenths of it below 0.6, at 18 m/s and in gusts at 29, 90 minutes on each side. A cubic metre of air holds 0.18 g of it in nature, 1.1 beside vehicles, 2.2 under a helicopter |
| A grain's way | Flat cuts through the axis, one every 15° round an eyepiece. The grain is a ball, so its middle stays half its thickness away from everything. The thickest one whose way from outside to inside is still in one piece gets in |
| What a grain bears | Silica sand of 2 mm breaks at [37.5 MPa](https://nottingham-repository.worktribe.com/OutputFile/982424), that is 167 N. A thinner grain is stronger, by *its thickness to the power -0.9*: 0.3 mm bears *21 N* |
| What a hand presses with | A knob should ask for [3.3 N](https://hfcc.dot.gov/publications/docs/GeneralGuidance/zz_FAA_GeneralGuidanceDoc_Chapter_06_Section_04.html) at its edge at most. The greased thread, 0.75 mm a turn and a friction of *0.2*, makes *15 N* along the axis of it |
| Glass in the wind | Mirrors in a wind channel at 20 m/s lost [0.6 %](https://elib.dlr.de/136735/1/2020%20Wiesinger%20Sandstorm%20erosion%20on%20solar%20reflectors.pdf) of their light to 0.073 g/cm² of this sand, and it passes their face twice. Taken as going on *in step with the sand*, and with *the speed to the power 1.6*: the chip that a grain knocks out of glass grows with [the power 2.37](https://elib.dlr.de/120298/1/Assessment%20of%20Sandstorms%20final.pdf), its face with two thirds of that |
| Germanium | *Counted as glass.* It is [as brittle](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/20160012342.pdf) and softer than quartz. Its diamond-like coat bears [5,000 wipes with sand slurry](https://www.edmundoptics.com/p/25mm-dia-x-3mm-thick-8-12mum-ar-coated-dlc-coated-ge-window/42393/); what it does against flying grains nobody says. The thermal camera hardly notices the smallest chips, which do most to a mirror, so this is on the safe side |
| Sapphire | Quartz of 0.15 mm at [168 m/s](https://telaztec.com/wp-content/uploads/2023/04/SPIE_7302-0J_Sapph-ARMs_WD2009a.pdf), 0.01 and 0.03 g/cm² of it, left it clear to the eye, with single marks under the microscope. How hard a round grain hits, beside [what starts a crack](https://scispace.com/pdf/indentation-of-ceramics-with-spheres-a-century-after-hertz-2szox8gto3.pdf) under it, goes with *its size times its speed to the power 1.2*. In mm and m/s that was 59 there. Here it is *48* at the most, *17* as a rule |
| A film before the window | Polyethylene of 0.06 mm lets [79 %](https://www.mdpi.com/1996-1073/15/22/8340) of the light from 7 to 14 µm through, tears at 24 MPa and stretches to 8.6 times its length. Flying grains stretch it faster, so *by less than half as much*. The test's largest grain at 29 m/s then brings *a tenth to a fifth* of the work that tears the piece under it |
| Sliding | Hard anodise on hard anodise loses *2.0 to 5.8* thousandths of a cubic millimetre for each newton and metre with [grains of 0.19 mm](https://etd.auburn.edu/handle/10415/4390) between, *0.03 to 0.4* without. That is worked out from the weights lost there, right only to within *a factor of three*, because two distances are named. 8 N on an eyepiece's rear pin, 3 mm out and back every day for ten years |

| | v0.14 | v0.15 |
|---|---|---|
| Thickest grain that gets to the focus thread at -4, -3, -2, -1, 0, +1, +2 dioptres | *0.07, 0.29, 0.52, 0.75, 0.98, 1.22, 1.45 mm* | none |
| One grain of 0.3, 0.6, 0.85 mm in there stops the eyepiece at | *-3.0, -1.7, -0.6 dioptres* | |
| At the ring's edge it takes, to crush one of 0.15, 0.3, 0.6, 0.85 mm | *2.1, 4.6, 9.7, 14 N* | |
| The rubber lip reaches over the pod's collar by, at -4 and at +2 dioptres | | *1.7 and 0.3 mm* |
| It presses on it with, and the wind at 29 m/s gets under it with | | *2.1 and 0.5 kPa* |
| On the slide: pod to its pins, pod to the carrier above it | *0.00, 0.30 mm* | *0.01, 0.30 mm* |
| Lens flaps to their screw, to the housing, to the spot light's barrel | *0.03, 0.52, 0.79 mm* | *0.04, 0.61, 0.73 mm* |
| The ring of air round each button's key is wide, deep | *1.08, 2.5 mm* | *1.10, 2.3 mm* |
| Dried mud in it (*0.05 to 0.10 MPa*) holds a key with | *2.5 to 5.0 N* | *2.2 to 4.5 N* |
| Thickest grain that gets to the rubber of the battery's valve | *0.80 mm* | *0.10 mm*, through a [wire cloth](https://www.twpinc.com/150-mesh-t316-stainless-0026-wire-dia) |

| In 90 minutes of the test, at 18 and at 29 m/s | As nature blows | Beside vehicles | Under a helicopter |
|---|---|---|---|
| Sand on each square centimetre | 1.7, 2.8 g | 10.7, 17.2 g | 21.4, 34.5 g |
| Light that glass still lets through, and germanium counted as glass | *94, 81 %* | *69, 28 %* | *48, 8 %* |
| One minute takes | *0.1, 0.2 %* | *0.4, 1.4 %* | *0.8, 2.8 %* |

Ten years of sliding take *1 to 3 µm* off the bores of a pod's rear pin, with coarse sand always between them *13 to 38*. Their coat is 25 thick.

Tried and dropped: wipers on the slide's pins. They rub, and take away from the length of the bores that keeps a picture level. A porous membrane in place of the battery's valve, which would hold back dust as well: it lets damp in (D-135).

## The boots and the keys

`boots.py`, an hour in the background, asks whether the silicone boots of the pods' cables stay tight deep in water and under a jet, wherever the eyepieces stand, and whether the three keys do (ENV-2, ENV-13). And whether the boots bear it when the pods are folded down about them, to open the goggle again. It writes `boots.json` and `docs/assets/img/boots.png`. `--test`,
half a minute, holds the rubber against a pulled block, whose answer is exact (within *2 %*), and a squeezed cord, whose force *Lindley's formula* gives (within *9 %*). What it means for the goggle: [docs/toughness.md](../../docs/toughness.md#how-hard-the-seals-are-squeezed).

| | |
|---|---|
| The shapes | Boot, frames, key, plate and lid from the 3D file, how hard they are squeezed from `squeeze.json`. Radii that a mould has anyway are added: 0.12 mm at the foot of a boot's bead, 0.17 mm where its tube leaves the flange, 0.2 mm where a key's web meets its cap. The boot's flange is 0.35 mm wider, or there would be no room for a cell beside the bead |
| The rubber | Moves far and hardly changes its volume: a neo-Hookean solid with a Poisson's ratio of *0.49*, in tetrahedra with ten nodes, 0.3 mm long at a boot's beads. Its stiffness follows from its hardness by *Gent's formula* |
| The metal | Doesn't give way, and the rubber slides on it. The edge of a frame's hole, which would hold the tube as well, is left out, but for a pod that is folded down |
| What holds a rim in its seat | Glue on one side, the wall's or the key plate's (D-145): there it can't slip. On the other side friction of *0.1*, and where more is pulled the rim slips. Dry silicone of 60A on bare aluminium was [measured](https://www.mdpi.com/2075-4442/5/4/45) at 0.45 under 0.07 N/mm², 0.23 under 0.7 and 0.16 under 1.4, and a bead presses with 0.5 to 1.5. Ours is softer, lies on hard anodise and gets wet on the outside, so half of that is taken. Beside a boot's flange stand the two feet of its frame, 0.1 mm away, beside a key's the round wall of its pocket in the lid, 0.05 mm away. In a boot's ends there is the silicone round the wires (FN-139), which reaches into the openings of both walls and pushes back with *2.5 N/mm³*. Five rows of the table show what friction alone would do, two what the glue does without that silicone. By hand it comes to the same: a boot's bead presses with *4 N* in all at the widest sizes, so friction on both sides of the rim holds *0.8* of the *2.6 N* with which 20 m of water pull at it. The rest falls to that silicone |
| Deep water | Presses on all that lies outside the beads, as it lies then and not as it was made: its work is the volume that it gains. The two walls of a flat tube fold in until they lie on each other. The wires, which would stop them earlier, are left out |
| The rim of a key | Calculated once more as a ring that is the same all round, glued and with less and less friction instead. The water pushes the web into the recess of the plate, 1 mm deep, and that pulls the rim inwards |
| The jet | 0.6 N on each millimetre of a stripe 1.33 mm thick ([below](#the-jet)). On the boot from below, across and along it. From the side with the softest jet that the test allows, 0.45 N, because the hardest would push the narrow side of the tube onto the far one, which isn't a stop here. On a key across its cap, where it tips it most |
| A pod folded down | By the way that [`together.py`](../onshape/together.py) tries, at most 5 degrees and 1 mm at a time. The tube bends over the edges of the holes in its two frames. The 30 wires lie in its middle as an oval bundle of *4.4 x 1.4 mm*, which its walls can't squeeze any flatter. Where the rubber is pulled most it gets *1.9 times* as long |
| How hard the glue is pulled | On each millimetre of a rim, where it is most: a boot 20 m under water by *0.5 N*, under the jet by *0.4 N*, with its pod folded down by *0.3 N*, a key under the jet by *0.3 N* |
| What counts | How hard the bead presses where it does so least, all round, beside the pressure of the water |

| The least pressure round the seal, bar, and how far its rim slips, mm | Tightest sizes | Usual sizes | Widest sizes |
|---|---|---|---|
| Boot with 64 mm between the eyes, as it is made |  | *11.0*, *0.00* |  |
| 20 m of water |  | *11.6*, *0.24* |  |
| the jet from below, along the tube |  | *10.3*, *0.11* |  |
| its pod folded down by 90 degrees |  | *9.2*, *0.06* | *4.3*, *0.07* |
| by 105 degrees |  | *8.9*, *0.07* | *4.1*, *0.07* |
| Boot with 72 mm, both ends 4 mm aside | *16.8*, *0.04* | *9.9*, *0.04* | *4.5*, *0.05* |
| 20 m of water |  | *11.1*, *0.28* | *6.5*, *0.07* |
| the jet from below, along the tube |  | *9.2*, *0.11* | *3.9*, *0.13* |
| across its middle |  | *9.4*, *0.04* |  |
| across, beside the pod's frame |  | *8.6*, *0.12* | *3.0*, *0.14* |
| from the side, along the tube |  | *9.4*, *0.11* |  |
| Key | *20.9*, *0.02* | *11.8*, *0.01* | *3.9*, *0.00* |
| the jet across its cap | *20.0*, *0.10* | *10.6*, *0.11* | *3.7*, *0.30* |
| the same, held by friction alone |  | *0.0*, *2.80* |  |
| Boot with 72 mm, held by friction alone, 20 m of water |  |  | *7.9*, *1.32* |
| Boot with 72 mm, glued, but no silicone in its ends, 20 m of water |  |  | *6.6*, *0.08* |
| the jet across, beside the pod's frame |  |  | *2.9*, *0.15* |
| Key's rim under 20 m of water, glued |  | *11.9*, *0.00* | *3.4*, *0.01* |
| Key's rim under 20 m of water, not glued, a friction of 0.2 |  | *11.8*, *0.00* | *3.3*, *0.01* |
| Key's rim under 20 m of water, not glued, a friction of 0.1 |  | *11.9*, *0.00* | *3.6*, *0.00* |
| Key's rim under 20 m of water, not glued, a friction of 0.05 |  | *12.2*, *0.01* | comes out |

## The jet

`jets.py`, a minute on four cores, asks what a flat jet of hot water at 80 to 100 bar does to the closed goggle (ENV-13): what it can reach, how hard it pushes there, and what windows, rings and cells make of that. It writes `jets.json` and `docs/assets/img/jets.png`; `--test` holds the search
against two blocks whose answer is known. What it means for the goggle: [docs/toughness.md](../../docs/toughness.md#under-a-hot-jet). It needs numba, which `boots.py` and the others do without.

| | |
|---|---|
| The test | IPX9 by [IEC 60529, amendment 2](https://cdn.standards.iteh.ai/samples/15713/811423a7681f4b22bf176a4e6435e5d0/IEC-60529-1989-AMD2-2013.pdf): a hole of 2.34 x 1.33 mm, 14 to 16 litres a minute of 75 to 85 °C from 150 to 200 mm away, at 0, 30, 60 and 90° above the level, 30 s each, while the goggle turns five times a minute |
| How hard it pushes | The test sets that by a scale: 0.9 to 1.2 N on a plate 2 mm wide, over at least 50 mm. So *0.45 to 0.6 N* on each millimetre of a stripe. [A nozzle maker's rule](https://www.spray.com/applications/descaling-impact) gives *0.57*, the water that is stopped *0.55* |
| How thick the stripe is | No page says. *4 to 5 mm* where it hits, and the nozzle's own 1.33 mm at the worst |
| What it reaches | The 3D file in parallel light from 400 sides, 0.22 mm a pixel. For each part the longest piece of a stripe 1.33 mm thick that lies on it, at 12 angles. The lens flaps stand open in the file. The flexes are left out, because their meshes aren't closed |
| O-rings | By *Hertz's formula* for a cylinder on a flat, with the least and the usual push from `squeeze.json`, before any water presses them on |
| Windows | The stripe across the middle, as on a beam that only its two ends hold. For the heat, as if the face were at 80 °C at once and the rest still at 20. Strength and expansion of [germanium](https://www.crystran.co.uk/optical-materials/germanium-ge) and [sapphire](https://www.crystran.co.uk/optical-materials/sapphire-al2o3) by their maker. The glass before each eye, 0.7 mm on its gel, isn't in the program: if nothing lay behind it, it would come to *66 MPa*, and strengthened glass of that thickness has [about 600](https://agc-electronics.com/cms/agc/Document/en/AS2_catalog.pdf) of pressure locked into its faces |
| Warmth | Nothing gets warmer than the water. The cells of the pack warm up through *0.3 to 1 W/K* for two minutes |

| What came out | |
|---|---|
| It reaches | 53 kinds of parts of the goggle and 15 of the pack. None belongs inside. Of two O-rings of the pack it sees *1.0 and 0.7 mm²*, through the slits round a blow-out plate and the charging cap |
| Force on one part | *36 N* on housing, covers and pack, *34* on a pod, *28* on an eyecup, *21 and 18* on the flaps, *22* on a blow-out plate, *21* on the glass before an eye, *18* on the plug's elbow, *13* on a window, *9* on a cable's boot, *5* on a key |
| O-rings | *7.4 to 9.8 bar* with their sizes at the worst, *18 to 23* as usual |
| Windows | *2.3 MPa* of 25 in the germanium, *17* of 100 in the sapphire. By the sudden heat at most *52* and *150*, where their maker calls them elastic up to 90 and 300 |
| Warmth | The water's *75 to 85 °C* everywhere but in the pack's cells, which get *5 to 15 °C* warmer. The air inside presses *0.2 bar* harder than before |

## What it leaves out

- **What time does to a pad.** It relaxes, so it presses less as the years go by. The shape of a sheet is left out too: a wide thin one is harder than its maker's sample, and one that is cut smaller than its chip is softer.
- **Glue,** and the bow of a cover: at most 0.2 mm, along the wall that its ring presses on, not away from it.
- **The rings that come with bought parts,** under the heads of the sealing screws, in the battery sockets and at the pack's valve, and the second ring round the thermal core's lens, whose size waits for FLIR's drawing (Q-28).
- **Fatigue, corrosion and faults in the metal.** Each load comes once. `water.py` says where salt water gets to, not how fast, nor what it does there.
- **How a fall goes on in time.** `bend.py` only adds up work, and what lands is the housing. If both pods land first, all the rest hangs on them, 322 g in place of 117, and everything in its tables comes from *2.8 times* less height. Straight onto one eyepiece it is 380 g on one
  side of the carrier: *6.5 times* less. The soft eyecups aren't counted. From *0.12 m* on the pod then closes its gap of 2 mm and strikes the rear cover, both together from *0.25 m*. That blow is not calculated. Of a fall onto the mount's shoe the program only says from which height on a screw would tear, not what comes after.
- **In the case:** foam that rubs and shears along a body, sheets that slide on each other, what goggle and pack give way by themselves, what lies in the pocket, and foam that has been squeezed 25 times before. Angles count as small, so what comes after the hardest jolt is only good to a few
  millimetres: until then goggle and pack lean by less than *26°*, later by up to 39.
- **The cells in the pack** only as a stop for the lid, 0.18 mm away from it.
- **What else a shop has to think of:** how a part is clamped, the raw metal that is still in the way at the start, thin walls that chatter, and how fine a face gets. `cutters.py` knows no lathe, and doesn't count circuit boards among the parts that could stand in the metal that stays.
- **Ice and dirt round a button,** and what years do to its rubber. The switch's maker gives neither a tolerance for its force nor a load that it bears at rest.
- **On the slide:** dirt, wear, the film of grease, and what eyepiece, pins and carrier give way by themselves.
- **In sand:** grains aren't round and come in crowds, and dust finer than all of them, mixed with grease, grinds. Nobody has blown sand at a germanium window with our coat and said how much of the heat it still lets through.
- **Of boots and keys:** whether the glue holds (Q-115), the wires in a boot, which would stop its walls earlier, and what years do to the rubber.
- **Under the jet:** water that swirls under the lip of the pack's valve, the glue round the windows, and whether a jet on the battery plug's sleeve opens its lock.
- **Any test.** Nothing has been built.

# The Onshape model

[Document](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/46ec84ef49291b50b29a1805)
(private to Aaron). Results and open guesses: [docs/mechanical.md](../docs/mechanical.md).

## Tabs

| Tab | What it is |
|---|---|
| **Goggle** | The assembly: sensor head at the eyes, two camera modules fixed in it, two display pods on slider mates (29 to 36 mm each side), battery pack |
| BOM : Goggle | Its parts list, with where to buy each part or who can make it |
| **Goggle on the helmet** | The goggle on its mount, the battery pack at the back of the helmet. Drag the goggle up, or give the mate *Flip up* an angle from 0 to 130 degrees |
| Helmet, head and mount (meshes), Mount arm (meshes) | The head, the Ops-Core FAST SF and the Wilcox G24 from [`helmet/`](helmet/README.md), to look at and to measure against |
| Display pod assembly, Camera module assembly, Sensor head assembly, Battery pack assembly | One subassembly per unit, its parts grouped |
| Display pod, Camera module, Sensor head, Battery pack | Part studios with the real parts, one custom feature in each. Their boards are simplified: outline, holes and large parts |
| Display pod, ready-made eyepiece | The same feature with its tick *Ready-made eyepiece* set: the [other pod](../docs/mechanical.md#the-pod-for-the-ready-made-eyepiece) (D-152). It isn't in the assemblies. The scripts call it `"ready pod"` |
| Board B from KiCad, and one tab for each other finished board | The KiCad board with every component, as one part. The assemblies use these instead of the simplified boards |
| Goggle parts (features) | Feature studio with the features of those tabs, from `onshape/goggle.fs` |
| Layout variables | Variable studio with the stack-up that drives every part: eye relief, screen, pins, camera and thermal axes, housing, walls, shoe |
| Part Studio 1, Assembly 1, BOM : Assembly 1 | Aaron's, untouched |

The two-tube layout and its part studios are gone from the workspace. They are in versions v0.1 to v0.2.1.

Frame: the origin is midway between the pupils, +X is the wearer's left, +Z is up, and the goggle points along -Y so
that Onshape's Front view shows its front. In the feature and in the scripts, "forward" is the distance ahead of the
eyes. The display pod and the camera module are drawn on their own axis and serve both sides.

Part numbers: FN-1xx are parts to make, FN-2xx boards and cables, FN-3xx bought parts. *Vendor* and *Description* come from
[`bom/goggle-parts.csv`](../bom/goggle-parts.csv). A bought part's density is set to give its catalogue mass.

**Onshape counts what programs ask of it,** and allows [so many calls a year](https://onshape-public.github.io/docs/auth/limits). How many are left stands in Onshape under My account, Developer. When they are used up, every call for the document is answered
with `402`, until the account's own year starts over ([Onshape's forum](https://forum.onshape.com/discussion/31371/api-request-count-reset-date)) or more are bought. From 2026-12-25 to 31 that was so. Work in the browser isn't counted. A new version of the model takes some 450 calls.

So the scripts ask through [`calls.py`](onshape/calls.py). What one of them has read of the model is kept for the others until somebody changes the model, for the three newest states, and each script says at its end how many calls it took. `ONSHAPE_KEPT=FOLDER` lets the scripts that only read go by such answers put
aside in a folder. `machining.py` fetches only the parts that have changed. Everything that reads the model can go by a copy that is built [without Onshape](#without-onshape) too, and what works on the exported files needs neither: `helmet.py`, `tryon.py`, `aim.py`, the pictures, `export.py --values`, `export.py --copper` and every
`--check`.

## Trying a change

- **Eye spacing:** drag a pod in *Goggle*, or run `model.py pose 58`.
- **A size:** edit the value in *Layout variables*, and the parts follow. Thirteen changes of 1 to 2 mm were tried on v0.6 and twelve
  rebuilt cleanly; moving the cameras (`cam_x`) can break the housing, which then shows as an empty *Sensor head*. `layout.py set`
  on its own puts every value back.
- **To keep it:** put the change into the table in `onshape/layout.py` or the part in `onshape/goggle.fs`, try it [without Onshape](#without-onshape),
  which takes none of the counted calls, look with `strict.py` for what only Onshape would refuse, then run the steps below. A push writes the repository's version over the variables and features of the same name. It touches no other tab.

```bash
cd mechanical/onshape
python3 layout.py                              # the stack-up with its values; no Onshape needed
python3 strict.py                              # what Onshape would refuse in goggle.fs: units, names, missing keys; no Onshape needed
python3 model.py push                          # variables and the five part studios; "push head" for one
python3 model.py clash                         # solid overlaps inside each unit, at 58, 64 and 72 mm, and on the way of the two lens flaps
python3 model.py walls 0.55                    # walls of made parts thinner than this, mm
python3 seal.py head 0.6                       # ways in for water wider than this, mm; also pod, pack
python3 together.py                            # can it be put together, and opened again: parts and screwdrivers in the way, step by step. Draws docs/assets/img/opened.svg
python3 model.py assemble                      # subassemblies, mates, eye spacing back to 64 mm
python3 model.py mass                          # parts, masses and the centre of mass (MEC-3)
python3 export.py                              # the 3D file, which the next two read: see below
python3 ../helmet/helmet.py --check            # does it fit on the helmet? helmet/README.md
python3 ../aiming/aim.py --check               # a rifle with a red dot in front of it: aiming/README.md
python3 ../try-on/tryon.py                     # the printed goggle's files; then ../try-on/bambu.py: try-on/README.md
python3 ../strength/strength.py                # does it hold? strength/README.md, half an hour
python3 ../heat/heat.py                        # how warm does it get? heat/README.md, a quarter of an hour; then ../heat/fog.py: does it fog outside?
python3 layout.py version "v0.15" "what changed" # then put its name into NOW and SAVED in layout.py, and the older one into BEFORE; a correction ("v0.15.1") only into SAVED
python3 boards.py v0.15                        # outlines and part positions for KiCad, in mechanical/ecad/
python3 section.py                             # docs/assets/img/section.svg and section-pods.svg; "section.py pods" only the second
python3 lighter.py OLDER.glb                   # docs/assets/img/lighter.svg: what came off since an older 3D file
python3 fit.py check                           # the KiCad boards against the goggle, component by component
python3 fit.py edges                           # the room beside each board's edges, in mechanical/ecad/edges.json; then hw/tools/tabs.py
python3 machining.py                           # STEP files and drawings of the parts to make that have changed, in mechanical/parts/
python3 fit.py place ui-board                  # a KiCad board into the assembly; again after a change to it
python3 worn.py                                # the assembly "Goggle on the helmet"; "worn.py flip 130" turns it up
python3 photo.py                               # docs/assets/img/goggle-render.png, and goggle-open.png with the covers off
```

`push`, `assemble`, `pose`, `fit.py place`, `worn.py` and `photo.py` change the model, if only for a picture. All that run between two of these share what they have read, so run the others in a row.

`clash`, `walls`, `seal.py`, `together.py`, `section.py`, `lighter.py` and `fit.py` need `manifold3d` and `numpy`; `seal.py` also needs `scipy` and `Pillow`,
`fit.py` KiCad 10, `machining.py` `cadquery-ocp-novtk==7.9.3.1` and Chromium, and `photo.py` `Pillow` and the Liberation fonts. All but
`layout.py` on its own needs Onshape access: a cloud session with Onshape connected adds the credentials.

## Without Onshape

[`local.py`](onshape/local.py) builds the four part studios from `goggle.fs` and `layout.py` on your own machine, in about a minute, and gives Onshape's answers to the scripts that only read the model. So a change
is tried here, without a single call, and Onshape gets it when it has passed:

```bash
cd mechanical/onshape
python3 local.py                               # build it, and compare the made parts with those in mechanical/parts/, which came from Onshape
python3 local.py model.py clash                # any script that only reads the model, with its arguments: model.py clash, walls and mass, seal.py,
python3 local.py seal.py head 0.6              #   together.py, section.py, fit.py check and edges, export.py
python3 local.py ../heat/heat.py               #   and the calculations in strength/ and heat/
python3 local.py --parts                       # its own files over those in mechanical/parts/, for a try with strength.py or a look at a drawing by machining.py --keep. Don't commit them
```

[`featurescript.py`](onshape/featurescript.py) turns as much of Onshape's language as `goggle.fs` uses into Python, and [`kernel.py`](onshape/kernel.py) does with Open CASCADE what Onshape's own library does there. When
`goggle.fs` calls a function that is new to it, that has to be added in `kernel.py`. It needs what `machining.py` needs, except Chromium.

**How far to trust it:** v0.14 and v0.15 were built both ways. 26 of v0.15's 30 made parts have the same volume to 0.2 mm³, the others differ by 0.09 % at most, all together by 15 of 118,199 mm³. Most of that are a few inner corners that
stay sharp here, where Onshape gives them their radius of 1.5 mm. No part's centre of mass is more than 0.012 mm off, and all units weigh the same. `clash`, `walls`, `seal.py`, `together.py` and `fit.py check`
find the same, the section drawing is the same to the pixel, and the 258 bodies of the 3D file have the same outlines to 0.005 mm. The temperatures agree to 0.1 °C, the frequencies at which the goggle rings to 1 %.

**What it can't do:** assemblies and their pictures (`model.py assemble`, `worn.py`, `photo.py`), boards from KiCad as parts (`fit.py place`), and the drawings and outlines, which want to know every hole (`machining.py` without
`--keep`, `boards.py`). So a version of the model is still made in Onshape, and its files come from there.

## One 3D file of everything

`docs/viewer/goggle.glb` holds the whole goggle: every part of the model by name and number, and the KiCad boards with every
component. `docs/viewer/helmet.glb` holds the head, the helmet and the mount ([`helmet/`](helmet/README.md)), `rifle.glb` a rifle with a red dot sight
([`aiming/`](aiming/README.md)), `try-on.glb` the printed goggle ([`try-on/`](try-on/README.md)). `camera-stand.glb` isn't made from the model: it is the
stand for the first camera ([`camera-stand/`](camera-stand/README.md)). The 3D viewer, the exploded views and the films are drawn from these, so they need neither Onshape nor KiCad.

```bash
python3 mechanical/onshape/export.py           # the 3D file, from the Onshape model and the KiCad boards (KICAD_CLI as for fit.py)
python3 mechanical/onshape/export.py --values  # after other values or part numbers on a board, or another row in bom/goggle-parts.csv, and nothing else: writes them into the file as it is. Needs only git's history
python3 mechanical/onshape/export.py --copper  # after new tracks, when every part is where it was: puts new pictures on the board's faces too. Needs KiCad
python3 mechanical/onshape/export.py --check   # is it about the parts and boards as they are now? Needs neither
cd mechanical/views && npm ci                  # once
node draw.mjs                                  # exploded and cut views, docs/assets/img/exploded/, half a minute
node draw.mjs --steps                          # one picture for each step of building, docs/assets/img/steps/
node draw.mjs --views                          # what the wearer sees through a red dot sight, docs/assets/img/views/
node draw.mjs --sets                           # the printed goggle, docs/assets/img/try-on/
node draw.mjs --stands                         # the stand for the first camera, docs/assets/img/bench/
node draw.mjs --case                           # goggle and battery pack in their case, docs/assets/img/case/. Its foam comes from mechanical/strength/case.py
node draw.mjs --films                          # the five films and the README's moving picture, docs/assets/video/, about 40 minutes on four cores
node draw.mjs --films --same                   # does the change show in a film at all? Films that still look the same count as up to date
node draw.mjs --films --mend                   # after another sentence or two: compares in the same way, then draws only the stretches that look different now, in a minute or two
node draw.mjs --check                          # which pictures and films are older than what they are drawn from
```

| File in `docs/viewer/` | What it decides |
|---|---|
| `moves.js` | How far each group of parts moves when a unit is taken apart, and which parts are electronics |
| `views.js` | The exploded views: what is shown, from where, and the names beside it |
| `build-order.json` | The order of assembly with its texts. `together.py` checks it against the model, the films and pictures show it |
| `films.js` | The films |
| `worn.js` | How the goggle flips up on its mount, how the cable bends along, and the pulses that show the battery's power |
| `aiming.js` | How the rifle is held in front of the goggle |
| `stage.js`, `labels.js` | How everything is drawn |
| `index.html`, `viewer.js`, `viewer.css` | The viewer page |

After a change to the model or a board: run `export.py` (`--values` or `--copper` where that is enough), `helmet.py --check`, `tryon.py`, `bambu.py try-on`, `draw.mjs`, `draw.mjs --steps` and `draw.mjs --sets`, and look at the result.
`draw.mjs` ends with an error where a name in a picture points at nothing that can be seen, or sticks out of it. For the films
`draw.mjs --films --same` first: it names those that have to be drawn again (`draw.mjs --films signals`, for example, or `draw.mjs --films build --mend` when only a sentence in it has changed).

## Left for the next version

Everything that this list held until v0.14 is drawn in v0.15. What is left waits for something in hand, and **no metal is cut before the lens has been measured.**

- **Low-light lens FN-303:** both kinds are drawn after their maker's drawing (D-97), 20 mm wide at the head and 29.95 mm from the picture to the front rim. Measure one (Q-34). Its sizes stand in `CAMLENS` in `goggle.fs`, radius first, then the distance from the picture.
  The camera cell FN-121, its nut FN-122, the window's cap FN-129 and the O-rings FN-318 and FN-351 go with them. A lens with a knurled rim needs no nicks (D-135).
- **Four screws M1.6 x 0.35** from the rear cover FN-112 into the core's back, once FLIR's drawing shows where (Q-28).
- **The shoe's screws FN-329,** of A286 steel: whether their heads fit, and where the holes really are, shows on the shoe (Q-32). Then the top of the mount bridge FN-126 follows. It should get a step behind the shoe,
  1.5 mm high, for the shoe to lean on like the bridge's foot on its ridge: in a fall onto the shoe these four screws are [what gives first](../docs/toughness.md#what-gives-in-a-fall).
- **The battery sockets** may be longer behind their panel than Fischer's catalogue tells (Q-72): look before FN-126 and FN-131 are cut.
- **The thermal core's frame** isn't joined to the housing: it touches anodised faces, soft pads and an O-ring. FLIR wants its magnesium on the chassis, against radio (section 4.2 of its
  [data sheet](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf)). A ring of wire under one of its four rear screws would do, to a spot of bare metal on the rear cover (Q-85).
- **The covers against sparks.** None of them is joined to the housing, because they and their screws' heads lie on a hard coat (D-129). Nothing behind them stands so near that it matters, since board D was laid out again (D-144). A groove for a copper braid, as between mount bridge and housing, would join them all, and could be drawn together with the next change.
- **The near lens FN-368** is of Trivex since 2027-01-01 (D-142). Its hollow side may then have a radius of 139.7 mm instead of 132: 0.02 mm at its rim, nothing to draw.
- **The battery pack's case,** 0.8 mm taller, if cells of 6.5 Ah shall fit as well (Q-118): up to 70.9 mm long, where `cz1` and the ledges above it in `goggle.fs` leave room for 70.15. They also need more than 1.1 mm between them, for a failing one brings its neighbour to *159 °C*. Then `strength/strength.py` for lid and tray, `strength/seal.py`, `heat/cell.py` and the pack's drawings again.
- **The mouths of all threads** want a chamfer of 45°, as deep as the thread. No drawing asks for it yet, so it becomes a line of the general notes in `machining.py`. It matters most for the ring FN-130 before the thermal window, whose
  thread begins right at the face of the housing's nose.
- **0.1 mm of heat paste behind each screen** (D-115) isn't drawn. Put it in together with the screen's measured thickness: `seat` in the display pod, the length 10.34 on the drawing of the pod body, and the carrier's faces in `machining.py`.
- **No soft pad on the image sensor,** which this list asked for until 2026-12-25. By the same drawing the cover glass is 19.4 x 16.2 mm on a package of 20.0 x 16.8, so there is no bare rim beside it: the pad would have to press on the glass.
  Calculated as in `heat/`, a frame of 122 mm² there makes the sensor *1.7 °C* cooler. That takes away a fifth of the electrons that the warmth adds (Q-87), and *4 %* of the noise on a night of 35 °C. For that it would push on
  the sensor with about *10 N*, which bends board B by some *thousandths of a millimetre*, and let go a little every month. At f/1.0 that is as much as the focus bears.

## Version log

| Version | Id | Date | What changed |
|---|---|---|---|
| v0.1 layout | `e51699586bfd95eba478f5dd` | 2026-12-22 | First space layout, two tubes. 528 g head unit with the IMX585, 667 g with the SiOnyx core |
| v0.2 parts | `3d3000f34c1fc065996c4b39` | 2026-12-22 | Eye pod, bridge, thermal core housing and battery pack as real parts, with the *Goggle* assembly |
| v0.2.1 parts | `0529d858ca836542afe7ceb6` | 2026-12-22 | Board A gains two ears for the pod flex connectors. 535 g head unit, no overlaps |
| v0.3 wide goggle | `bd875c779555f699204c288d` | 2026-12-22 | New layout (D-29): cameras on the brow, pancake lenses. Real connectors and screws, walls checked, vendors in the parts list. 365 g |
| v0.4 wide goggle | `9334f5e61f4231c88b9e2d03` | 2026-12-22 | Board A's large parts moved as its layout needs them, pod cables drawn to their plugs, button cover closed from below, battery pack with cable seal and USB plug, housings checked for ways in for water. 365 g |
| v0.5 wide goggle | `e687bdc1d6d304b68f461d97` | 2026-12-22 | KiCad boards B, E and F placed with all their components. Film between the camera cell and board B, flexes as laid out, bottom cover on M2 x 8 pan head screws, parts ready for the drawings in `parts/`. 367 g |
| v0.5.1 wide goggle | `9e66711bbd093d878e10b9a5` | 2026-12-22 | Pod cables drawn up to board D, large parts of board D where its layout has them, one part number per shape for the grommets, strain reliefs and USB plugs. No metal part changed |
| v0.6 wide goggle | `67d1eb350bb72be007d4cf8e` | 2026-12-22 | It goes together now: the thermal lens's O-ring moved to where it touches the lens, a stock flat cable with slack to board F, battery lid on four screws with a foam gasket. Housing, battery tray and lid changed. 367 g |
| v0.7 wide goggle | `649bcf8b3e8a2a1650a6598f` | 2026-12-22 | KiCad board D placed with all its components, on three thermal pads to ribs on the display carrier. Only the display carrier changed. 370 g |
| v0.8 | `512ee1db513739980ebcda78` | 2026-12-22 | KiCad board A placed with all its components, board D again with its screen connector turned round, so all five boards are the real ones. The screens stand on their heads and their tails come over board D's upper edge. The housing reaches down to the FPGA, the memory and three converters through pads. Housing, pod body, pod cover and display carrier changed. 370 g |
| v0.9 | `a10f52646f532205ecab137c` | 2026-12-22 | It fits on a helmet now (D-56). The housing begins 60 mm ahead of the eyes, clear of the brim. The pods hang on their own carrier, FN-125, the shoe on a bridge, FN-126, where a Wilcox G24 reaches it. Shoe drawn from photographs of the real one, tapered eyecups that clear the nose, longer pod cables. New assembly *Goggle on the helmet*. No board changed. 400 g |
| v0.10 | `81b53e281d693b667c54ff75` | 2026-12-22 | The battery cable unplugs at the goggle, on the wearer's right, as on an AN/PVS-31A (D-57). The housing's rear right corner ends in a short tube, closed by the socket's end plate, FN-127, with four M1.6 screws; the strain relief FN-117 is gone. Socket, its six wires to board A, and the plug with its elbow and the first part of the cable are parts of their own. Board A again, with three parts that guard the battery's data lines. Housing changed, no other part. 414 g with the plug, 408 g without |
| v0.11 | `611d80b024c41e5bf05e5c2b` | 2026-12-23 | The cameras stand level with the eyes, in front of the screens (D-59). Everything is sealed for 20 m of water: O-rings in place of liquid gasket, windows before all cameras, silicone boots on the pod cables, a port for the leak test (D-66). The battery pack holds four cells in a metal case that follows the helmet (D-60, D-67). The battery cable plugs in under the mount's arm, in the hollow bridge (D-65), and the goggle's outer edges are rounded where that helps (D-63). Pod carrier and bridge in 7075, hardened pins (D-68), lens flaps (D-69). Every made part changed. 443 g with the plug, 431 g without |
| v0.12 | `4bcd464f59c4cfe48d59e200` | 2026-12-23 | Not used. Like v0.13, but a corner of the raised place under board E's charger stood 0.3 mm out of the battery tray's outside |
| v0.13 | `a0ffc8b08d86ae9e75e50794` | 2026-12-23 | The lens cell meets its focus stop before the glass reaches the screen, with 0.19 mm of air left. All five boards placed again with their changes: board D takes its screen down in the right order when the plug is pulled (D-71), board E charges four cells at 1.5 A over a soft pad to a raised place in the tray (D-72), new battery connectors, no part that is ending. Pod body and battery tray changed. 444 g with the plug, 432 g without |
| v0.14 | `f1cec1304f6e59c44e51e1c9` | 2026-12-23 | Two kinds of lens flap (D-83): the left one, FN-141, holds a near lens for hands and maps, FN-368, the right one keeps its 1.5 mm hole for iron sights, and either fits either side. Their hinge moved 2.6 mm forward and 0.8 mm up, so that both lie flat over the housing when open, clear of the pod carrier. Mount bridge and flaps changed, no other part and no board. `model.py clash` turns both flaps from open to closed as well. 445 g with the plug, 433 g without. On 2026-12-25 board A was placed again in the workspace, with its stronger supply for the thermal core (D-100). No metal part changed, so there is no new version yet |
| v0.15 | `53a1b0256661ee1b242df2c9` | 2026-12-31 | All that calculation had asked for since v0.14 (D-117 to D-124, D-126, D-128, D-129, D-131, D-135, D-137 to D-139): seals, screws, threads, keys and soft pads that do their work at every size the drawings allow, every O-ring with its wall all the way round, metal that a cutter gets to, no bare aluminium in salt water. The soft eyecup is the focus ring, the eyepieces slide on a slot and stop at both ends, a ring holds their front glass. Boards A and E have one more screw, the battery's cells ledges at both ends and two plates above them that blow out. Rubber of EPDM and drying bags, foil round the pod cables. The low-light lens is drawn by its maker's drawing, still not measured. Every made part changed. 450 g with the plug, 437 g without, pack 437 g |
| v0.15.1 | `1886e50e7d477d919c8dc4d7` | 2026-12-31 | A notch in the rim of the bottom cover FN-113 under board A's USB-C socket, 0.35 mm deep: they stood 0.03 mm apart, and a socket that sits a little high on its solder would have touched the cover. No other part changed |
| Boards of 2027-01-01 | `6a36172075f13f3236ea0c93` | 2027-01-01 | v0.15.1 with the newest boards: three capacitors more on board A, 23 others closer to the FPGA's balls, board D laid out again for a switch that limits its current and a thermometer (D-144). In the table the new texts of five bought or moulded parts (D-142, D-145). No other part changed, so the drawings keep the name v0.15.1 |
| v0.15.2 | `cc4b3bc3207b9ce2854d7a9c` | 2027-01-01 | Two steps in the lower edge of the rear cover FN-112, 0.35 mm deep. The frames that hold the cable boots to the pods reach 0.1 mm past the cover's outer face, just below its edge, so they would have scraped along it each time the pods are put on or lifted off. `together.py` had counted these frames among the soft parts and left them out; now it moves them with the pods, and it opens the goggle again as well, as [the manual](../docs/mechanical.md#opening-it-again) says. No other part changed |
| v0.15.3 | `a4af5877b96bc0dc9694144f` | 2027-01-01 | 10 g lighter (D-146). The webs beside the thermal core are hollow down to the floor, and the rear cover's two screws in them stand 0.9 mm further in. Walls of 1.2 mm round the main board's bay, so the bottom cover's rim grew with its opening. Thinner camera cells, pod covers and display carriers, the pods' rear corners cut off. Seven made parts changed: FN-101, 102, 106, 111, 112, 113 and 121. 439 g with the plug, 427 g without, pack 437 g |
| v0.15.4 | `9ae25cd2ea86a1235c0f9a9e` | 2027-01-01 | Two changes of the housing FN-111 for a fall, 0.7 g. The main board's bay is 1.8 mm thick in the round of its four corners, 1.2 in between, and the bottom cover FN-113 follows: with 1.2 all round a fall on a corner would have opened the groove of its O-ring twice as far as in v0.14. A ridge 2 mm high stands behind the foot of the mount bridge, which leans on it when the goggle lands on its shoe (D-147). The bridge kept its shape, its drawing says how far its foot may be from its holes. The recess under it is drawn a little narrower at its sides, where Open CASCADE had passed over two cuts without a word; now the build stops when it does. 440 g with the plug, 428 g without |
| v0.15.5 | `4aea6c4e8ee0920ad850dcf8` | 2027-01-01 | The new eyepiece (D-148): three lenses of one plastic with a second stack of films, calculated with the screen's own cover glass in the light's way. The lens cell FN-103, the field lens's ring FN-107 and the front ring FN-142 follow, and the eyecup FN-105 by a tenth of a millimetre. The focus ring reaches from -4 to +2 dioptres, where it stopped at -3.2 before. The films are two bodies more in each pod, 294 in all. 1.5 g lighter. The pod body FN-101 stays as it was, only its drawing names the new version |
| v0.15.6 | `ab5b97cf5441eceb0394aca0` | 2027-01-02 | A second display pod in a tab of its own, for the eyepiece that can be bought (D-152): its own body FN-145, the eyepiece FN-382 as its maker draws it, and two screws FN-383. The same feature draws both pods, by a tick. The goggle itself is as in v0.15.5, to the last face. With that pod on both sides it would weigh 447 g |

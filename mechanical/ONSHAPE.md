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

**Onshape counts what programs ask of it,** and allows [so many calls a year](https://onshape-public.github.io/docs/auth/limits). On 2026-12-25 the scripts here had used them up: since then every call for the document
is answered with `402`. How many are left stands in Onshape under My account, Developer. The count starts over with the account's own year, not with the calendar's
([Onshape's forum](https://forum.onshape.com/discussion/31371/api-request-count-reset-date)). Until then nothing can be changed in Onshape or fetched from there. Everything that only reads the model can go by a
copy that is built [without Onshape](#without-onshape), and what works on the exported files goes on as before: `helmet.py`, `tryon.py`, `aim.py`, the pictures, `export.py --values`, `export.py --copper` and every
`--check`. Work in the browser isn't counted.

Since then the scripts ask through [`calls.py`](onshape/calls.py). What one of them has read of the model is kept for the others until somebody changes the model, `machining.py` fetches only the parts that have
changed, and each script says at its end how many calls it took. That was tried on a made-up Onshape only, because the real one didn't answer any more.

## Trying a change

- **Eye spacing:** drag a pod in *Goggle*, or run `model.py pose 58`.
- **A size:** edit the value in *Layout variables*, and the parts follow. Thirteen changes of 1 to 2 mm were tried on v0.6 and twelve
  rebuilt cleanly; moving the cameras (`cam_x`) can break the housing, which then shows as an empty *Sensor head*. `layout.py set`
  on its own puts every value back.
- **To keep it:** put the change into the table in `onshape/layout.py` or the part in `onshape/goggle.fs`, try it [without Onshape](#without-onshape),
  which takes none of the counted calls, then run the steps below. A push writes the repository's version over the variables and features of the same name. It touches no other tab.

```bash
cd mechanical/onshape
python3 layout.py                              # the stack-up with its values; no Onshape needed
python3 model.py push                          # variables and the four part studios; "push head" for one
python3 model.py clash                         # solid overlaps inside each unit, at 58, 64 and 72 mm, and on the way of the two lens flaps
python3 model.py walls 0.55                    # walls of made parts thinner than this, mm
python3 seal.py head 0.6                       # ways in for water wider than this, mm; also pod, pack
python3 together.py                            # can it be put together: parts and screwdrivers in the way, step by step
python3 model.py assemble                      # subassemblies, mates, eye spacing back to 64 mm
python3 model.py mass                          # parts, masses and the centre of mass (MEC-3)
python3 export.py                              # the 3D file, which the next two read: see below
python3 ../helmet/helmet.py --check            # does it fit on the helmet? helmet/README.md
python3 ../aiming/aim.py --check               # a rifle with a red dot in front of it: aiming/README.md
python3 ../try-on/tryon.py                     # the printed goggle's files; then ../try-on/bambu.py: try-on/README.md
python3 ../strength/strength.py                # does it hold? strength/README.md, seven minutes
python3 ../heat/heat.py                        # how warm does it get? heat/README.md, a quarter of an hour
python3 layout.py version "v0.14" "what changed"
python3 boards.py v0.14                        # outlines and part positions for KiCad, in mechanical/ecad/
python3 section.py                             # docs/assets/img/section.svg
python3 fit.py check                           # the KiCad boards against the goggle, component by component
python3 fit.py edges                           # the room beside each board's edges, in mechanical/ecad/edges.json; then hw/tools/tabs.py
python3 machining.py                           # STEP files and drawings of the parts to make that have changed, in mechanical/parts/
python3 fit.py place ui-board                  # a KiCad board into the assembly; again after a change to it
python3 worn.py                                # the assembly "Goggle on the helmet"; "worn.py flip 130" turns it up
python3 photo.py                               # docs/assets/img/goggle-render.png, and goggle-open.png with the covers off
```

`push`, `assemble`, `pose`, `fit.py place`, `worn.py` and `photo.py` change the model, if only for a picture. All that run between two of these share what they have read, so run the others in a row.

`clash`, `walls`, `seal.py`, `together.py`, `section.py` and `fit.py` need `manifold3d` and `numpy`; `seal.py` also needs `scipy` and `Pillow`,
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

**How far to trust it:** v0.14 was built both ways (2026-12-25). 16 of its 28 made parts have the same volume to 0.005 mm³, the others differ by 0.09 % at most, all together by 12 of 112,968 mm³. Most of that are ten inner corners that
stay sharp here, where Onshape gives them their radius of 1.5 mm (seven in the housing, two in the pod body, one in the button lid). Both units weigh the same. `clash`, `walls`, `seal.py`, `together.py` and `fit.py check`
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

After a change to the model or a board: run `export.py` (`--values` or `--copper` where that is enough), `helmet.py --check`, `tryon.py`, `bambu.py try-on`, `draw.mjs`, `draw.mjs --steps` and `draw.mjs --sets`, and look at the result. For the films
`draw.mjs --films --same` first: it names those that have to be drawn again (`draw.mjs --films signals`, for example, or `draw.mjs --films build --mend` when only a sentence in it has changed).

## Left for the next version

- **Pod carrier FN-125:** the rooms for the heads of the two rear screws, at x ±15, break through the beam's front face by 0.15 mm and leave a knife edge there. Open them to the front, or make the beam a millimetre deeper.
  Found while the carrier was made ready for printing (2026-12-24).
- **Low-light lens FN-303:** the head is 18 mm wide here and 20 mm on both lenses that are bought (D-97). The camera cell FN-121, its nut FN-122, the window's cap FN-129 and the O-rings FN-318 and FN-347 have to
  grow by about 2 mm, once a lens has been measured (Q-34). There is room for it, tried on the 3D file with the head as its maker draws it (2026-12-25). All radii in mm:
  - The cell's bore gets 10.15, its tube 11.2 in the bay and 11.7 in the front wall, the thread M23 x 0.5, nut and cap 12.5. Its shoulder needs a round part of 12.1 behind the wall, because the bore takes away most of what it
    rests on, and each bay a channel of 12.3 for that. 1.6 mm of wall are left round the bore, and 0.9 mm of the web beside the bay.
  - The spot light stands in the way of the left camera's cap: `SPOT` = [14.7, 42.7] gets it out. The nose of the thermal lens then hides 7 % of its beam instead of 2.
  - The left nut meets the edge of the button frame at x 43.2. Take 0.3 mm off there.
  - The lens flaps get discs of 12.5. They swing and lie as they do now.
  - O-rings 20 x 1 and 21 x 1. Coated sapphire is sold with 20 and [25 mm](https://www.edmundoptics.com/p/25mm-dia-1mm-thick-vis-nir-ar-coated-sapphire-window/47483/), not with 22. So the window stays as it is and is bonded into its cap, from the front
    onto a ledge 0.5 mm thick, where water only presses it on. The ledge's opening of 8.9 leaves the picture's corners as free as the cap does now, but hold it against the front glass of the lens in hand. Outdoors the cap is
    changed with its window.

  The lens is also still called "6 mm f/1.0" in `goggle.fs`, `section.py`, `bom/goggle-parts.csv`, `docs/viewer/views.js` and `docs/viewer/build-order.json`.
- **Image sensor on board B:** by the package drawing in Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf) (page 54, read 2026-12-24) it is 2.62 ±0.2 mm high, here 2.0. The camera cell's
  room for it ends 2.6 mm above the board, so the cell would stand on the cover glass. Make it 3.2 mm: 0.8 mm of the cell's rear plate are left behind the lens. The picture falls 0.92 ±0.1 mm above the board, where
  `lens_front` in `layout.py` assumes 1.5, so the lens stands 0.6 mm further back. Board B's stand-in in `hw/tools/standins.py` gets the same height.
- **A ring in front of each eyepiece's glass,** FN-142, because in an aircraft's hold without pressure the air in the pod pushes the front pair of lenses outwards with 93 N, and nothing but the silicone round the glass holds it. 7075, thread
  M39 x 0.5, 0.8 mm thick, hole 36.2 mm, two notches for a spanner, on 0.25 mm of silicone. The lens cell and the eyecup's root come 0.8 mm nearer to the eye for it, the cell's front edge gets 0.3 x 45°: *0.2 mm* less room beside the
  model head's nose. The front pair lies loose in the cell.
- **Round each camera window 0.25 mm of silicone,** so that heat and cold neither squeeze nor tear it: with a seat of 20.5 mm for the 20 mm window.
- **0.1 mm of heat paste behind each screen** (D-115) isn't drawn. Put it in together with the screen's measured thickness: `seat` in the display pod, the length 10.34 on the drawing of the pod body, and the carrier's faces in `machining.py`.
- **No soft pad on the image sensor,** which this list asked for until 2026-12-25. By the same drawing the cover glass is 19.4 x 16.2 mm on a package of 20.0 x 16.8, so there is no bare rim beside it: the pad would have to press on the glass.
  Calculated as in `heat/`, a frame of 122 mm² there makes the sensor *1.7 °C* cooler. That takes away a fifth of the electrons that the warmth adds (Q-87), and *4 %* of the noise on a night of 35 °C. For that it would push on
  the sensor with about *10 N*, which bends board B by some *thousandths of a millimetre*, and let go a little every month. At f/1.0 that is as much as the focus bears.
- **Three more soft pads on board A,** for the converters U6 (3.3 V) at x -37.0 and U12 (3.8 V) at x -31.8, both 58.9 mm ahead, and U10 (1.1 V) at x -26.9, 75.4 mm ahead, as `goggle.fs` draws them. They want bosses like the one of U11. Without them
  four small parts of the board stand up to *7 °C* above their makers' 85 °C on the hottest day, with them all are at *82 °C* or below (Q-60). There is room for all three (looked up in the 3D file), but the wires from the battery's socket pass
  0.1 mm ahead of the first two pads, as high as their bosses: lay them 1 mm further ahead.
- **Pads that touch every chip** (D-119, [why](../docs/mechanical.md#how-the-soft-pads-are-squeezed)). The boss over the FPGA goes (`fpga[3]` = 0), which leaves 1.7 mm over the highest one. The memory's boss gets 0.3 mm high in place of 1.3, and those of the
  converters 0.9 in place of 0.75. The pillars of the rear cover FN-112 end 0.7 mm behind the core in place of 0.5, 3.3 mm high on its drawing. FN-115: TG-A3500 of 2.5 mm for FPGA and memory, 16 x 16 and 8.5 x 9 mm, from the same sheet as the button
  board's, and TG-A6200 of 1 mm for the core. Then bring the lists at the top of `strength/pads.py` up to date, and give the two pads 3.5 W/mK in `heat/heat.py`.
- **Posts that touch board A only on bare rings** (D-118, [why](../docs/boards.md#where-the-boards-ground-meets-the-housing)): the posts of the housing and the bosses of the bottom cover end 3.8 mm wide for the last 0.3 mm, and the
  webs that tie the posts to the walls end there too. The shoulder of each camera cell and the face of the housing that it rests on stay bare, like the posts.
- **Seals that stay squeezed** (D-120, [why](../docs/toughness.md#how-hard-the-seals-are-squeezed)). All sizes in mm:
  - Every groove round a cover or a round nose 0.70 deep below the wall that its ring seals on, and 1.40 wide, the metal beside it 0.03 below that wall. On the drawings: openings +0.04/0, floors of the grooves 0/-0.04, the metal beside them
    0/-0.03. Between two faces 0.72 deep, at the cameras' windows 0.79. The edge over which a ring goes in is rounded by 0.5.
  - Keys FN-114: rim 0.45 thick, with a round bead 0.35 high, in the recess of 0.60. Boots FN-109: flange 0.50, bead 0.40. Their frames FN-128, 2.1 thick, stand on the metal with both ends and hold the flange in a slot 0.65 deep.
  - Charging cap FN-135: 19 wide. It closes over a groove of 16.0 at the root of the spout, with a ring 16 x 1, and stops on the spout's end.
  - Then `NEXT_PLUGS` and `NEXT_FACES` in `strength/squeeze.py` take the place of `PLUGS` and `FACES`, with the drawings' numbers in front.
- **Screws that clamp** (D-121, [why](../docs/mechanical.md#does-every-screw-clamp)). M1.6 x 3 countersunk in all covers, the key plate and the frames of the boots, M2 x 6 in the battery lid, M2 x 4 on boards A and E, sealing screws of 9.5 and
  4 mm, +0/-0.3. Threads 5.4 deep for the pod carrier, whose front feet get as thick as the rear ones, 2.95 for the screens, 2.5 for the key plate. The cameras' nut FN-122 is hollow where it would touch the camera's tube.
  The drawings say how far a drill's point may go below a blind hole.
- **Rings that reach their stops** (D-122, [why](../docs/mechanical.md#do-the-rings-reach-their-stops)). All sizes in mm, a groove's diameter first, then its width:
  - A free groove beside every thread that something is turned on: camera cell FN-121 22.30 x 0.55, cap FN-129 23.20 x 0.61, housing FN-111 at the thermal window 26.20 x 0.80, both socket chambers 15.20 x 0.80, charging spout on FN-131
    14.70 x 1.00, cap FN-135 16.30 x 1.10, lens cell FN-103 35.90 x 0.70 beside its grip and 39.20 x 0.70 behind the ring FN-142. The spout gets 7.0 long.
  - The eyepiece's stop: the pod body's thread ends in a groove of 37.04 x 1.40, with a window of 10 mm from below, and a cone of 45° leads on into the bore. The lens cell has 34.20 x 2.73 ahead of its thread, and the far wall of that comes to the
    line. FN-370 is two pieces of nylon line, 1.28 thick and 107 long.
  - Threads outside at the full diameter, inside at the tap drill, so `model.py clash` has to allow each pair the ring of its thread and nothing else.
- **Metal that a cutter gets to** (D-123, [why](../docs/mechanical.md#can-a-cutter-get-everywhere)). All sizes in mm:
  - Mount bridge FN-126: the pocket under the shoe, ahead of the chamber, goes on through the plate's front edge, 18.8 wide. The slot for the wires ends square to the way it leans.
  - Housing FN-111: the thermal camera's nose stands on the chin, with a foot as wide as itself that begins at the front wall and is 11.4 long.
  - Bosses, posts and ears reach the wall beside them: on the camera cell FN-121 the boss of its pin, on the covers FN-102 and FN-113 the bosses of the screws, on the battery tray FN-131 posts, saddles and ears, on the lid FN-132 ears and the vent's seat.
  - Then the cap goes straight in, `OTHER_WAYS` in `together.py` can go, and `THREADS` there needs a row for every pair whose threads are drawn as before they are cut.
- **Keys that click** (D-124, [why](../docs/mechanical.md#do-the-buttons-click)). All sizes in mm:
  - Key plate FN-137: the three recesses 1.00 ±0.03 deep in place of 0.40, so 0.59 of the plate stay under the keys.
  - Keys FN-114: silicone 50A, the plunger ends 2.06 ±0.10 below the flange in place of 2.16 ±0.15, the cap stands 1.4 out of the lid's pad in place of 0.6.
  - Housing FN-111: the frame round the keys' opening 4.70 ±0.05 above the posts of board F, measured from them.
  - Board F: SKQGADE010 in place of SKQGAFE010 for SW1 to SW3, on the same footprint. It belongs to the new plate, so it comes with this version and not before.
- **Screws that hold** (D-126, [why](../docs/mechanical.md#how-tight-is-each-screw-turned)). All sizes in mm:
  - Pod carrier FN-125, behind: two M3 x 8 cylinder heads of titanium, FN-371, at x ±15, 58.6 ahead, holes of 3.2, rooms of 5.8 for their heads, open to the front above the foot. Under each head 3.6 of metal. Housing: M3, drill 2.5, 5.4 deep.
  - In front: two M2.5 x 8 countersunk of titanium, FN-339, at x ±12.6, 64.2 ahead. The feet are 4.2 thick, and where they meet the beam goes a round of R1.0: a sharp corner there would tear in a fall.
  - Mount bridge: FN-341 with a low head, of titanium. Mount shoe: FN-329 of A286 steel, once the shoe shows what fits it (Q-32).
- **Threads that a hand turns** (D-128): the focus thread M37 x 0.75 of FN-101 and FN-103, and the charging cap's M16 x 1 of FN-131 and FN-135, are hard anodised on both parts. Nothing changes in the model, only the notes on four drawings and three rows of the parts list.
- **Seals with a whole wall, and no bare metal in the sea** (D-129, [why](../docs/toughness.md#do-the-rings-touch-all-the-way-round)). All sizes in mm:
  - Housing FN-111: the rear opening's corners R3.2 in place of 3.5, so that the cameras' boards still pass, and the outer corners of the two camera bays the same in place of 2.5. The corner reliefs of the thermal core and the channel under it go no deeper
    than the opening's lower wall. The groove of FN-112 follows with R2.5 at its floor.
  - Mount bridge FN-126: the slot for the wires ends 1.6 lower, so that it opens the chamber's bore 0.9 behind the groove of the cap's O-ring.
  - Ground: FN-126 is bare only inside its O-ring's groove. There the housing's top has a groove 1.6 wide, 13 long and 0.4 deep, 69.95 to 71.55 ahead, for FN-372, a strip of desoldering braid without flux that is pressed flat until it stands out by 0.05 to 0.1.
    The pocket beside it begins at 72.35. In the chambers of FN-126 and FN-131 only the floor round the socket is bare, not what lies under the ring nut outside.
  - Pod carrier FN-125: its dowel holes 2.010 +0.008/0, for pins that are glued in. The plate that it is cut from lies flat, its thickness up and down, and so does that of FN-126.
  - Drawings: the hard coat is sealed after dyeing.
  - Parts list: FN-326 and FN-342 of A4 steel, and no black oxide on any screw.
- **A way out for the gas of a failing cell** (D-131, [why](../docs/power.md#if-a-cell-fails)). All sizes in mm, in the pack's own frame, x to the wearer's right:
  - All four cells stand with their vents up, at x ±11.35 and ±33.6, so that 1.1 is left between the largest of them. The case gets 1.6 wider for it, the lid's O-ring FN-360 108 x 1. Seven screws hold the lid,
    FN-333, M2 x 6 with cylinder heads, of titanium: the gas pulls on them with up to 1,200 N, and ordinary ones stretch at 440.
  - Above the cells the tray's end wall has two openings of 36.9 x 10.5 with corners of R4.2, from 4.3 to 41.2 on either side of the middle, each closed by a plate FN-144 of 36.84 x 10.44, 2.65 thick and hollowed to 0.9 from inside. It carries an O-ring
    26 x 1, FN-373, and rests on a frame with two windows of 15.5 and 16.0 x 8.1, a bar of 3 between them. Two drops of DOWSIL 3145 keep it from rattling out. Nothing may stand before it.
  - FN-375, fibre paper of 1 mm, 13.4 x 69, in each of the three gaps. FN-374, mica paper of 0.1 round each cell and a disc over its vent, cut crosswise so that it can't lie on a window. FN-365 of mica in place of fish paper.
    The strips FN-317 above the cells have a neck of 0.5 x 0.2 on the way to each.
  - Then [`cell.py`](heat/cell.py) runs again. At its top stand the sizes that it can't read from the 3D file: valve, neck, the lid with its screws, and the pressure at which the metal stays bent.
- **Eyepieces that slide without jamming** (D-137, [why](../docs/mechanical.md#do-the-eyepieces-slide)). All sizes in mm, after the hard coat, which makes a hole 0.025 narrower:
  - Pod body FN-101: the rear pin holes become slots along the line to the front pin, 3.025 ±0.010 wide and 3.30 ±0.05 long, their flats from x ±4.5 to ±9 and parallel to the front holes' axis within 0.01 over 18. The front lug
    gets 20 wide, its holes 3.012 +0.015/0, two of 5.5. None of them is masked any more. A gauge pin of 3.010 goes through them, one of 3.04 doesn't.
  - Behind the nylon disc FN-337 lies FN-377, 1.5 of the cord of a second O-ring FN-315, squeezed to 0.94. The drag screw FN-326 stands that much further back and gets a dot of silicone over its end.
  - The glue of the pins sets with each pod in the middle of its way and its drag screw a turn and a quarter in from where it touches.
  - Then the sizes at the top of [`slide.py`](strength/slide.py) get the drawings' numbers in front. Along the line between the pins the front one bears a pod alone from then on: `SLOT` in `strength/strength.py` becomes `True`, `POD` in `strength/bend.py` has the new lugs under `next` already.
- **The eyecup as focus ring, and sand kept out** (D-138, [why](../docs/toughness.md#in-dust-and-sand)), drawn on 2026-12-27:
  - FN-105: its root is 43.6 across, so that a hex key still gets past it to the drag screw. Behind it a sleeve of 41.9 with 20 grooves for the fingers, 40.0 inside. That is 0.2 narrower all round than the knurled grip of FN-103, on which it sits with ten ribs in the grip's grooves. Behind the grip
    0.9 of rubber, then the lip, 38.4 inside and 40.0 outside, 0.4 narrower all round than the pod's collar. It opens towards its end, so that it finds back on the collar. At -1 dioptre it ends 30.5 ahead of the eyes. At -4 it stays 0.2 clear of the pod's rear lug, at +2 it still lies 0.3 on the collar.
  - FN-101: a flat under the boss of the drag screw, 4.95 ±0.05 below the top of the lug. The lip turns through under it.
  - FN-378: a disc of wire cloth 15 across, 150 mesh, behind the vent cover FN-138 of the pack.
  - `THREADS` in `model.py` allows the two places where the rubber lies stretched on metal. Then [`sand.py`](strength/sand.py) runs again.
- **No ring for a radio's waves** (D-139, [why](../docs/toughness.md#in-a-radios-waves)), drawn on 2026-12-27. All sizes in mm:
  - The loops of both pod cables FN-203 lie 1.6 above the bottom cover in place of 1.25, and each has two straight stretches of 7.2 to 7.6.
  - Round each stretch goes FN-379, a strip of magnetic foil of 7 x 25, three turns of 0.10 with 0.03 of adhesive each.
  - A strip of 60 x 49 goes round the battery cable FN-314 between its first two clips on the helmet, under self-fusing silicone tape. `helmet.py` draws it, and the cable lies 1.1 higher there.
  - Then [`radio.py`](radio/radio.py) runs again, with `--face` and `--inside` too. The holes at its top, `HOLES`, are those of the drawing of FN-101.
- **What holds the inside in a fall** (D-117, [why](../docs/toughness.md#a-fall-and-what-is-inside)), looked up in the 3D file on 2026-12-25:
  - Board A's seventh screw, M2 like the others, at (-43.4, 5.0) of its interface file, x 43.4 and 85.8 mm ahead as worn. A post comes down to it from the housing's ceiling, from z -14.0 to -17.1. Nothing stands in its way.
  - Board E's third screw at (4.4, 6.0) of its interface file, x -3.6 and z -31.2 in the pack, on a post of the tray. M1.6, because M2 would leave only 0.5 mm of board beside its hole.
  - Two low ribs inside each pod's cover FN-102, over the connectors J1 and J2 of board D, and a strip of silicone rubber, 1 mm thick, on each. The strips also keep the plugs from coming out.
  - Ledges along the floor of the battery tray FN-131 and the roof of its lid FN-132, at both ends of the cells, 3.6 mm high: they bear the rim of each cell and stay off its plus pole. The thin floor alone would bend, so
    the lower ones stand on ribs to the end wall, past the fuse and the transistors on board E's back. Between the cells and the upper end wall a strip of silicone foam, 3.2 mm squeezed to 2.1.
  - Four screws M1.6 x 0.35 from the rear cover FN-112 into the core's back, once FLIR's drawing shows where (Q-28).
- **The thermal core's frame** isn't joined to the housing: it touches anodised faces, soft pads and an O-ring. FLIR wants its magnesium on the chassis, against radio (section 4.2 of its
  [data sheet](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf)). A ring of wire under one of its four rear screws would do, to a spot of bare metal on the rear cover (Q-85).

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

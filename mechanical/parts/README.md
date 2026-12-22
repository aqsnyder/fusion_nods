# Files for making the parts

A STEP file for every part that has to be made, and a drawing for each metal one. The STEP file is the geometry; the drawing adds
what a STEP file can't carry: threads, fits, the sizes that matter with their tolerances, the finish and what to keep bare. Both
come from the Onshape model v0.10 through [`onshape/machining.py`](../onshape/machining.py), so don't edit them here.

**Revision 0.1, 2026-12-22. Nothing has been ordered.** Before the metal parts are ordered, print a set, try it on the helmet, and
measure the mount shoe and the bought lenses: Q-28, Q-32 and Q-34 in [open questions](../../docs/open-questions.md) can still move
holes and faces. Compare the housing's square pocket, lens bore and O-ring groove with Teledyne FLIR's mechanical drawing of the
core (Q-28).

## Metal, 6061-T6, black anodised

| Part | Per goggle | Drawing | Model | The size that matters most |
|---|---|---|---|---|
| FN-101 Pod body | 2 | [PDF](FN-101.pdf) | [STEP](FN-101.step) | Front pin hole 3.010 +0.008/0 mm, parallel to the rear one within 0.02 mm: the pod slides on it (MEC-2) |
| FN-102 Pod cover | 2 | [PDF](FN-102.pdf) | [STEP](FN-102.step) | Bosses that clamp board D |
| FN-103 Lens cell | 2 | [PDF](FN-103.pdf) | [STEP](FN-103.step) | The two lens bores, 0.05 mm coaxial with the focus thread |
| FN-106 Display carrier | 2 | [PDF](FN-106.pdf) | [STEP](FN-106.step) | The bare face the screen is bonded to, flat within 0.02 mm |
| FN-107 Field lens retaining ring | 2 | [PDF](FN-107.pdf) | [STEP](FN-107.step) | Outside diameter |
| FN-111 Sensor housing | 1 | [PDF](FN-111.pdf), A1 | [STEP](FN-111.step) | Camera seats in one plane within 0.03 mm, bores 62.00 ±0.03 mm apart, underside for the pod carrier square to them within 0.03 mm (REG-1, MEC-2) |
| FN-112 Rear cover | 1 | [PDF](FN-112.pdf) | [STEP](FN-112.step) | Pillars that cool the thermal core, bare |
| FN-113 Bottom cover | 1 | [PDF](FN-113.pdf) | [STEP](FN-113.step) | Bosses that clamp board A |
| FN-116 Spot light barrel | 1 | [PDF](FN-116.pdf) | [STEP](FN-116.step) | Bore for the lens, square to the shank |
| FN-118 Button cover | 1 | [PDF](FN-118.pdf) | [STEP](FN-118.step) | Posts that press on board F |
| FN-121 Camera cell | 2 | [PDF](FN-121.pdf) | [STEP](FN-121.step) | Lens thread square to the sensor's seat, 0.02 mm (MEC-6) |
| FN-122 Focus ring | 2 | [PDF](FN-122.pdf) | [STEP](FN-122.step) | Bore on the lens's head |
| FN-125 Pod carrier | 1 | [PDF](FN-125.pdf) | [STEP](FN-125.step) | Pin holes 3.010 +0.008/0 mm through all four lugs in one setup, parallel within 0.02 mm (MEC-2) |
| FN-126 Mount bridge | 1 | [PDF](FN-126.pdf) | [STEP](FN-126.step) | The mount shoe's four threads: measure the bought shoe first (Q-32) |
| FN-127 Battery socket plate | 1 | [PDF](FN-127.pdf) | [STEP](FN-127.step) | The socket's hole, 9.10 +0.10/0 mm, with one flat that keeps it from turning: compare with the maker's drawing first (Q-72) |

General tolerance ±0.1 mm. A mill and a lathe can cut every one of them. The few inside corners that no cutter reaches are on
outside faces, where a radius up to 1.5 mm does no harm, and the drawings say so.

## Cast in black silicone, shore 50A

Print the first samples in TPU. General tolerance ±0.2 mm.

| Part | Per goggle | Model |
|---|---|---|
| FN-105 Eyecup | 2 | [STEP](FN-105.step) |
| FN-108 Pod plug | 2 | [STEP](FN-108.step) |
| FN-109 Pod cable grommet, pod end | 2 | [STEP](FN-109.step) |
| FN-114 Button cap | 3 | [STEP](FN-114.step) |
| FN-120 USB plug, head unit | 1 | [STEP](FN-120.step) |
| FN-124 Pod cable grommet, housing end | 2 | [STEP](FN-124.step) |
| FN-134 Cable strain relief, battery pack | 1 | [STEP](FN-134.step) |
| FN-135 USB plug, battery pack | 1 | [STEP](FN-135.step) |

## Printed in PA12 nylon, MJF

General tolerance ±0.3 mm. Dye black and seal.

| Part | Per goggle | Model | After printing |
|---|---|---|---|
| FN-131 Battery tray | 1 | [STEP](FN-131.step) | Tap M2 x 0.4 in the six 1.6 mm holes: four in the ears for the lid, two for board E |
| FN-132 Battery lid | 1 | [STEP](FN-132.step) | |

Not here: the pancake lens (FN-104) is in [`optics/designs/pancake-20.json`](../optics/designs/pancake-20.json); the
battery gasket (FN-133) follows the edge of the battery tray and is cut 2.6 mm wide from 1.6 mm silicone foam; the thermal pads and
the film (FN-115, FN-123) are cut by hand. Who can make each part: [`bom/goggle-parts.csv`](../../bom/goggle-parts.csv).

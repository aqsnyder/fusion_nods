# Files for making the parts

A STEP file for every part that has to be made, and a drawing for each metal one. The STEP file is the geometry; the drawing adds
what a STEP file can't carry: threads, fits, the sizes that matter with their tolerances, the finish and what to keep bare. Both
come from the Onshape model v0.15.6 through [`onshape/machining.py`](../onshape/machining.py), so don't edit them here.

**Revision 0.1, 2027-01-01. Nothing has been ordered and no shop has seen them.** **No metal is cut before a low-light lens has been measured.** Try the [printed goggle](../try-on/README.md) on the helmet first too, and
measure the bought parts: Q-28, Q-32, Q-34 and Q-72 in [open questions](../../docs/open-questions.md) can still move holes and faces.

| Measure or compare first | Before cutting |
|---|---|
| Teledyne FLIR's mechanical drawing of the core: its rear, its lens (Q-28) | FN-111, FN-112 |
| The mount shoe's four holes (Q-32) | FN-126 |
| The low-light lens: thread, head, length (Q-34) | FN-121, FN-122, FN-129, and with another width of its head FN-111 |
| Fischer's drawings of socket and plug (Q-72) | FN-126, FN-131, FN-136 |
| The eyepiece's lenses, once a maker has said what he can hold (Q-21) | FN-101, FN-103, FN-106, FN-107 |
| The ready-made eyepiece in hand: flange, feet, tail (Q-119) | FN-145 |

## Metal

All get a fine bead blast and black hard anodise, MIL-A-8625 type III, class 2, 0.025 mm thick. Threads, reamed holes and the faces called bare are masked and get a chemical film.
Not masked are the two threads that are turned by hand, the focus thread and the charging cap's (D-128), and the holes and slots that the eyepieces slide with (D-137). General tolerance ±0.1 mm.

**6061-T6**

| Part | Per goggle | Drawing | Model | Mass | The size that matters most |
|---|---|---|---|---|---|
| FN-101 Pod body | 2 | [PDF](FN-101.pdf) | [STEP](FN-101.step) | 13.8 g | Front pin holes 3.012 +0.015/0 mm and the rear slots' flats, parallel to them within 0.01 mm (MEC-2, D-137). Focus thread M37 x 0.75 |
| FN-102 Pod cover | 2 | [PDF](FN-102.pdf) | [STEP](FN-102.step) | 5.6 g | O-ring groove round its rim, which plugs into an opening of 34.50 x 36.35 mm |
| FN-103 Lens cell | 2 | [PDF](FN-103.pdf) | [STEP](FN-103.step) | 8.1 g | The two lens bores, 0.05 mm coaxial with the focus thread. Grip to the field lens's seat 3.13 ±0.03 mm, which keeps the glass off the screen |
| FN-106 Display carrier | 2 | [PDF](FN-106.pdf) | [STEP](FN-106.step) | 3.2 g | The bare face the screen lies on, flat within 0.02 mm |
| FN-107 Field lens retaining ring | 2 | [PDF](FN-107.pdf) | [STEP](FN-107.step) | 0.4 g | Outside diameter |
| FN-111 Sensor housing | 1 | [PDF](FN-111.pdf), A1 | [STEP](FN-111.step) | 77.1 g | Camera seats in one plane within 0.03 mm, bores 62.00 ±0.03 mm apart, top face square to them within 0.03 mm (REG-1, MEC-2) |
| FN-112 Rear cover | 1 | [PDF](FN-112.pdf) | [STEP](FN-112.step) | 9.1 g | O-ring groove round its rim, for an opening of 86.60 x 25.20 mm. Pillars that cool the thermal core, bare. Two steps that clear the cables' frames |
| FN-113 Bottom cover | 1 | [PDF](FN-113.pdf) | [STEP](FN-113.step) | 10.3 g | O-ring groove round its rim, for an opening of 93.60 x 28.90 mm. Bosses that clamp board A |
| FN-116 Spot light barrel | 1 | [PDF](FN-116.pdf) | [STEP](FN-116.step) | 0.8 g | Bore for the lens, square to the shank |
| FN-118 Button lid | 1 | [PDF](FN-118.pdf) | [STEP](FN-118.step) | 4.6 g | Recesses for the keys' flanges, 0.60 ±0.03 mm deep: they are the seal |
| FN-121 Camera cell | 2 | [PDF](FN-121.pdf) | [STEP](FN-121.step) | 8.3 g | Lens thread square to the sensor's seat, 0.02 mm (MEC-6). Front end that the window cap's O-ring lies on |
| FN-122 Camera nut | 2 | [PDF](FN-122.pdf) | [STEP](FN-122.step) | 0.3 g | Face on the housing |
| FN-129 Camera window cap | 2 | [PDF](FN-129.pdf) | [STEP](FN-129.step) | 1.6 g | Seat of the window, coaxial with the thread, and the ledge that water presses the window on |
| FN-130 Thermal window ring | 1 | [PDF](FN-130.pdf) | [STEP](FN-130.step) | 1.0 g | Its face on the germanium: flat within 0.01 mm, no burr |
| FN-131 Battery tray | 1 | [PDF](FN-131.pdf), A1 | [STEP](FN-131.step) | 68.9 g | Opening of 89.20 x 91.60 mm for the lid's O-ring, the seats of the two blow-out plates, the ledges under the cells, and the socket's chamber |
| FN-132 Battery lid | 1 | [PDF](FN-132.pdf), A1 | [STEP](FN-132.step) | 42.5 g | O-ring groove round its rim, the ledges for the cells, and the seat of the valve, flat within 0.02 mm |
| FN-135 Charging cap | 1 | [PDF](FN-135.pdf) | [STEP](FN-135.step) | 2.6 g | Skirt ⌀17.40 +0.04/0 mm that the O-ring on the tray's spout seals in |
| FN-136 Socket chamber cap | 2 | [PDF](FN-136.pdf) | [STEP](FN-136.step) | 1.8 g | O-ring groove and thread M15 |
| FN-137 Key plate | 1 | [PDF](FN-137.pdf) | [STEP](FN-137.step) | 1.6 g | Thickness 1.59 ±0.03 mm: it squeezes the keys. Three hollows that they come to rest in under water |
| FN-138 Vent cover | 1 | [PDF](FN-138.pdf) | [STEP](FN-138.step) | 0.4 g | Thickness |
| FN-144 Blow-out plate | 2 | [PDF](FN-144.pdf) | [STEP](FN-144.step) | 1.4 g | O-ring groove round it, for a seat of 36.90 x 10.50 mm: with it the plate lets go when a cell has burst (D-131) |

**7075**

| Part | Per goggle | Drawing | Model | Mass | The size that matters most |
|---|---|---|---|---|---|
| FN-125 Pod carrier | 1 | [PDF](FN-125.pdf) | [STEP](FN-125.step) | 15.2 g | Eight pin holes 3.010 +0.008/0 mm, all in one set-up, parallel within 0.02 mm (MEC-2) |
| FN-126 Mount bridge | 1 | [PDF](FN-126.pdf), A2 | [STEP](FN-126.step) | 19.4 g | The mount shoe's four threads: measure the bought shoe first (Q-32). The socket's chamber |
| FN-128 Pod cable frame | 4 | [PDF](FN-128.pdf) | [STEP](FN-128.step) | 0.4 g | Slot of 0.65 ±0.03 mm that squeezes the boot's bead |
| FN-142 Eyepiece front ring | 2 | [PDF](FN-142.pdf) | [STEP](FN-142.step) | 0.4 g | Thread M39 x 0.5, and the hole of 36.2 mm: smaller, it would cut into the picture |

**For a goggle with [the eyepiece that can be bought](../../docs/display-optics.md#the-eyepiece-that-can-be-bought)** (D-152), 6061-T6, in place of FN-101

| Part | Per goggle | Drawing | Model | Mass | The size that matters most |
|---|---|---|---|---|---|
| FN-145 Pod body for the ready-made eyepiece | 2 | [PDF](FN-145.pdf) | [STEP](FN-145.step) | 15.4 g | Seat of 37.95 mm, 0.6 deep, for its flange: measure the eyepiece first (Q-119) |

Drills, mills and a lathe [get to nearly every face](../../docs/mechanical.md#can-a-cutter-get-everywhere) of them, and what they leave standing is in no other part's way (D-123).
In the few inside corners that are drawn sharp a radius up to 1.5 mm does no harm, and the drawings say so. The covers' O-ring grooves are 1.40 mm wide and leave a ring of 1 mm a gap of 0.70 mm, with Ra 0.8 where the ring runs
([D-120](../../docs/decisions.md)). Threads of rings, nuts and caps end in a [free groove](../../docs/mechanical.md#do-the-rings-reach-their-stops), without which they would jam before their stops (D-122).
In the STEP files threads stand as the part is before they are cut, outside at the full diameter and inside at the tap drill.

## Cast in black silicone

Print the first samples in TPU, for the shape only. General tolerance ±0.2 mm, no flash where a part seals.

| Part | Per goggle | Shore | Model |
|---|---|---|---|
| FN-105 Eyecup, which is the focus ring too | 2 | 50A | [STEP](FN-105.step) |
| FN-109 Pod cable boot | 2 | 40A | [STEP](FN-109.step) |
| FN-114 Key | 3 | 50A | [STEP](FN-114.step) |

## Printed in PA12 nylon, MJF

| Part | Per goggle | Model | After printing |
|---|---|---|---|
| FN-140 Lens flap with a 1.5 mm hole | 1 | [STEP](FN-140.step) | Dye black. Ream the hub to 4.05 mm |
| FN-141 Lens flap for the near lens | 1 | [STEP](FN-141.step) | The same. Then bed the lens FN-368 in it from behind, its hollow side to the camera, in DOWSIL 3145. Its edge has to lie on the lip all round |

The eyepieces' lenses with their films, two sets, are for a lens maker: [drawing FN-104](FN-104.pdf) on four sheets, and a STEP file of each, [1](FN-104-1.step), [2](FN-104-2.step) and [3](FN-104-3.step), out of
[`optics/designs/pancake-21.json`](../optics/designs/pancake-21.json). 13.4 g a set.

Not here: the thermal pads and the film, the cells' boards, paper and foam, the drying bags, the slices behind the drag pellets, the wire cloth over the vent and the magnetic foil
(FN-115, FN-123, FN-365, FN-369, FN-374 to FN-379) are cut by hand,
and the silicone filling of the pod cables (FN-139) and the strips in the pod covers (FN-143) come from a tube. Who can make each part: [`bom/goggle-parts.csv`](../../bom/goggle-parts.csv).

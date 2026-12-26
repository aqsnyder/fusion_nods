# Files for making the parts

A STEP file for every part that has to be made, and a drawing for each metal one. The STEP file is the geometry; the drawing adds
what a STEP file can't carry: threads, fits, the sizes that matter with their tolerances, the finish and what to keep bare. Both
come from the Onshape model v0.14 through [`onshape/machining.py`](../onshape/machining.py), so don't edit them here.

**Revision 0.1, 2026-12-23. Nothing has been ordered and no shop has seen them.** Before the metal parts are ordered, try the [printed goggle](../try-on/README.md) on the helmet, and
measure the bought parts: Q-28, Q-32, Q-34 and Q-72 in [open questions](../../docs/open-questions.md) can still move holes and faces.

| Measure or compare first | Before cutting |
|---|---|
| Teledyne FLIR's mechanical drawing of the core: its rear, its lens (Q-28) | FN-111, FN-112 |
| The mount shoe's four holes (Q-32) | FN-126 |
| The low-light lens: thread, head, length (Q-34) | FN-121, FN-129 |
| Fischer's drawings of socket and plug (Q-72) | FN-126, FN-131, FN-136 |
| The eyepiece's lenses, once a maker has drawn them (Q-21) | FN-101, FN-103, FN-106, FN-107 |

## Metal

All get a fine bead blast and black hard anodise, MIL-A-8625 type III, class 2, 0.025 mm thick. Threads, reamed holes and the faces called bare are masked and get a chemical film. General tolerance ±0.1 mm.

**6061-T6**

| Part | Per goggle | Drawing | Model | Mass | The size that matters most |
|---|---|---|---|---|---|
| FN-101 Pod body | 2 | [PDF](FN-101.pdf) | [STEP](FN-101.step) | 14.3 g | Front pin hole 3.010 +0.008/0 mm, parallel to the rear one within 0.02 mm: the pod slides on it (MEC-2). Focus thread M37 x 0.75 |
| FN-102 Pod cover | 2 | [PDF](FN-102.pdf) | [STEP](FN-102.step) | 5.5 g | O-ring groove round its rim, which plugs into an opening of 34.50 x 36.35 mm |
| FN-103 Lens cell | 2 | [PDF](FN-103.pdf) | [STEP](FN-103.step) | 7.9 g | The two lens bores, 0.05 mm coaxial with the focus thread. Grip to the field lens's seat 5.20 ±0.03 mm: the focus stop, which keeps the glass off the screen |
| FN-106 Display carrier | 2 | [PDF](FN-106.pdf) | [STEP](FN-106.step) | 3.7 g | The bare face the screen lies on, flat within 0.02 mm |
| FN-107 Field lens retaining ring | 2 | [PDF](FN-107.pdf) | [STEP](FN-107.step) | 0.4 g | Outside diameter |
| FN-111 Sensor housing | 1 | [PDF](FN-111.pdf), A1 | [STEP](FN-111.step) | 82.7 g | Camera seats in one plane within 0.03 mm, bores 62.00 ±0.03 mm apart, top face square to them within 0.03 mm (REG-1, MEC-2) |
| FN-112 Rear cover | 1 | [PDF](FN-112.pdf) | [STEP](FN-112.step) | 9.1 g | O-ring groove round its rim, for an opening of 86.60 x 25.20 mm. Pillars that cool the thermal core, bare |
| FN-113 Bottom cover | 1 | [PDF](FN-113.pdf) | [STEP](FN-113.step) | 10.1 g | O-ring groove round its rim, for an opening of 93.00 x 28.30 mm. Bosses that clamp board A |
| FN-116 Spot light barrel | 1 | [PDF](FN-116.pdf) | [STEP](FN-116.step) | 0.8 g | Bore for the lens, square to the shank |
| FN-118 Button lid | 1 | [PDF](FN-118.pdf) | [STEP](FN-118.step) | 4.6 g | Recesses for the keys' flanges, 0.60 ±0.03 mm deep: they are the seal |
| FN-121 Camera cell | 2 | [PDF](FN-121.pdf) | [STEP](FN-121.step) | 9.2 g | Lens thread square to the sensor's seat, 0.02 mm (MEC-6). Front end that the window's O-ring lies on |
| FN-122 Camera nut | 2 | [PDF](FN-122.pdf) | [STEP](FN-122.step) | 0.3 g | Face on the housing |
| FN-129 Camera window cap | 2 | [PDF](FN-129.pdf) | [STEP](FN-129.step) | 1.0 g | Seat of the window, coaxial with the thread |
| FN-130 Thermal window ring | 1 | [PDF](FN-130.pdf) | [STEP](FN-130.step) | 0.9 g | Its face on the germanium: flat within 0.01 mm, no burr |
| FN-131 Battery tray | 1 | [PDF](FN-131.pdf), A1 | [STEP](FN-131.step) | 61.7 g | Opening of 87.60 x 91.60 mm that the lid's O-ring runs in, and the socket's chamber |
| FN-132 Battery lid | 1 | [PDF](FN-132.pdf), A1 | [STEP](FN-132.step) | 39.1 g | O-ring groove round its rim, and the seat of the valve, flat within 0.02 mm |
| FN-135 Charging cap | 1 | [PDF](FN-135.pdf) | [STEP](FN-135.step) | 2.5 g | Floor the O-ring seals on |
| FN-136 Socket chamber cap | 2 | [PDF](FN-136.pdf) | [STEP](FN-136.step) | 1.7 g | O-ring groove and thread M15 |
| FN-137 Key plate | 1 | [PDF](FN-137.pdf) | [STEP](FN-137.step) | 1.1 g | Thickness 0.99 ±0.03 mm: it squeezes the keys |
| FN-138 Vent cover | 1 | [PDF](FN-138.pdf) | [STEP](FN-138.step) | 0.4 g | Thickness |

**7075**

| Part | Per goggle | Drawing | Model | Mass | The size that matters most |
|---|---|---|---|---|---|
| FN-125 Pod carrier | 1 | [PDF](FN-125.pdf) | [STEP](FN-125.step) | 15.0 g | Eight pin holes 3.010 +0.008/0 mm, all in one set-up, parallel within 0.02 mm (MEC-2) |
| FN-126 Mount bridge | 1 | [PDF](FN-126.pdf), A2 | [STEP](FN-126.step) | 19.6 g | The mount shoe's four threads: measure the bought shoe first (Q-32). The socket's chamber |
| FN-128 Pod cable frame | 4 | [PDF](FN-128.pdf) | [STEP](FN-128.step) | 0.3 g | The face on the boot, flat within 0.03 mm |

Drills, mills and a lathe [get to nearly every face](../../docs/mechanical.md#can-a-cutter-get-everywhere) of them. What they leave standing today is in no other part's way, and most of it is gone in the next version (D-123).
In the few inside corners that are drawn sharp a radius up to 1.5 mm does no harm, and the drawings say so. O-ring grooves are 1.30 mm wide and 0.76 mm deep, with Ra 0.8 where the ring runs.
The model's next version makes them shallower, and the screws of the covers shorter ([D-120, D-121](../../docs/decisions.md)): wait for it before any metal is cut.
It also gives the threads of rings, nuts and caps a [free groove](../../docs/mechanical.md#do-the-rings-reach-their-stops), without which they jam before their stops (D-122). In today's STEP files threads stand as the part is before they are cut,
outside at the full diameter and inside at the tap drill, but for five: FN-122, FN-129 and FN-135 are as wide inside as the finished thread, FN-130 and FN-136 as thin outside as its root.

## Cast in black silicone

Print the first samples in TPU, for the shape only. General tolerance ±0.2 mm, no flash where a part seals.

| Part | Per goggle | Shore | Model |
|---|---|---|---|
| FN-105 Eyecup | 2 | 50A | [STEP](FN-105.step) |
| FN-109 Pod cable boot | 2 | 40A | [STEP](FN-109.step) |
| FN-114 Key | 3 | 40A | [STEP](FN-114.step) |

## Printed in PA12 nylon, MJF

| Part | Per goggle | Model | After printing |
|---|---|---|---|
| FN-140 Lens flap with a 1.5 mm hole | 1 | [STEP](FN-140.step) | Dye black. Ream the hub to 4.05 mm |
| FN-141 Lens flap for the near lens | 1 | [STEP](FN-141.step) | The same. Then bed the lens FN-368 in it from behind, its hollow side to the camera, in DOWSIL 3145. Its edge has to lie on the lip all round |

Not here: the pancake lens (FN-104) is in [`optics/designs/pancake-20.json`](../optics/designs/pancake-20.json); the thermal pads, the film and the cells' insulating boards (FN-115, FN-123, FN-365) are cut by hand,
and the silicone filling of the pod cables (FN-139) is poured. Who can make each part: [`bom/goggle-parts.csv`](../../bom/goggle-parts.csv).

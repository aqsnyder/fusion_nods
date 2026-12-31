---
title: Toughness
nav_order: 10.6
---

# Toughness
{: .no_toc }

What the goggle has to survive, where each level comes from, what the design does about it, and what still falls short. Aaron, 2026-12-22: "it
needs to survive the most austere environments in any temperature and climate". Requirements: [ENV-1 to ENV-14](requirements.md#toughness).

{: .guess }
**Nothing here has been tested.** The goggle exists on paper. *Simulated* means calculated on the drawn parts, *estimated* a hand calculation.

1. TOC
{:toc}

## The levels, and whose they are

The yardstick for water is the [AN/PVS-31A](https://www.l3harris.com/sites/default/files/2020-09/cs-ivs-an-pvs-31a-bnvd-datasheet_0.pdf): 66 ft for 2 hours. For the rest its sheets
state nothing, so the levels are those of MIL-STD-810H for equipment that a person carries.

| What | Level | Source | What the design does | State |
|---|---|---|---|---|
| Water (ENV-2) | 20 m for 2 hours, fresh or salt, plug in or out | AN/PVS-31A; [method 512.6](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-512.6-Immersion.pdf) | An O-ring in every joint, a window before every camera | Metal simulated: holds 2.4 times that load or more. Seals calculated: [good in the next version](#how-hard-the-seals-are-squeezed). Battery socket, and its contacts in salt water: [open](#what-falls-short) |
| Dust and sand (ENV-3) | 10.6 g/m³ at 8.9 m/s for 12 h; sand at 18 to 29 m/s | [Method 510.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-510.7-Sand-and-Dust.pdf) | The same seals. In the next version a rubber lip before the focus thread and a wire cloth before the battery's valve. Sapphire before the cameras | Calculated: [below](#in-dust-and-sand). The focus of today's model, and the thermal window, [fall short](#what-falls-short) |
| Aircraft's hold (ENV-4) | 12,192 m, reached within 15 s; works at 4,572 m | [Method 500.6](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-500.6-Low-Pressure-Altitude.pdf) | Goggle and pods keep their inside pressure, 82 kPa outwards. The pack lets it out through its valve | Simulated: metal 3.1 times or more. The front of each eyepiece [falls short](#what-falls-short) |
| Heat (ENV-1, 5) | Works at 49 °C, stored at 71 °C | [Method 501.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-501.7-High-Temperature.pdf), climate A1 | The whole outside is the heat sink | Simulated: [below](#cold-and-heat) |
| Sun (ENV-14) | 1,120 W/m² at 47 °C | Method 505.7, climate A1 ([how](https://apps.dtic.mil/sti/trecms/pdf/AD1178528.pdf)) | The metal spreads the heat, caps close the eyepieces, and what gets too hot goes dark by itself | Simulated: [below](#in-the-sun) |
| Cold (ENV-1, 5) | Works and is stored at -40 °C; goals -46 and -51 | [Method 502.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-502.7-Low-Temperature.pdf), C2 and C3 | Seals that stay soft, parts for -40 °C | The screens are [open](#what-falls-short). The battery gives [*5.7 h*](power.md#in-the-cold) at -40 °C |
| Hot to cold (ENV-6) | Within a minute, three times, no fog | [Method 503.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-503.7-Temperature-Shock.pdf) | Rubber that lets little damp through, bags of drying agent that are changed, every window loose in its O-ring | Calculated: [below](#does-it-fog-inside) |
| Rain, damp, salt (ENV-7) | 1.7 mm/min in an 18 m/s wind; ten days at up to 60 °C and 95%; salt fog, two cycles | Methods [506.6](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-506.6-Rain.pdf), [507.6](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-507.6-Humidity.pdf), [509.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-509.7-Salt-Fog.pdf) | Hard anodise, screws of A4 steel and titanium in filled threads, brass plugs; the core's magnesium case is behind a window | Calculated: [where salt water gets to](#where-salt-water-gets-to). What it does there is only read up |
| Knocks (ENV-8, 9) | Works through 40 g for 11 ms, stays in one piece at 75 g; 26 falls from 1.22 m in its case | [Method 516.8](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-516.8-Shock.pdf) | 7075 where the load goes, hardened pins, a hard case with foam cut for it | Simulated: [the metal](#strength) holds, and [in its case](#in-its-case) all of it bears the 26 falls. On bare concrete [its screws](#what-gives-in-a-fall) and [what is inside](#a-fall-and-what-is-inside) fall short |
| Vibration (ENV-10) | Vehicles, boats, helicopters | [Method 514.8](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-514.8-Vibration.pdf) | Short stiff parts. The [thermal core](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf) allows 4.3 g rms | Simulated: [below](#vibration) |

An AN/PVS-14, the older single tube, is sold for [1 m for 30 minutes](https://cdn.shopify.com/s/files/1/1664/1057/files/l3harris_anpvs-14_12_20.pdf) and for
[-51 to 49 °C](https://www.flir.com/products/pvs-14/).

## How the water stays out

![The head unit as a ghost, with every seal and window named](assets/img/exploded/seals.png)

- **Every joint has an O-ring that can be changed,** 1 mm thick in a groove 0.76 mm deep, 0.70 in the [next version](#how-hard-the-seals-are-squeezed). Today all are fluorosilicone, [soft from -73 to 177 °C](https://www.canyoncomponents.com/product/fs70bu00-or-1x9).
  In the next version they are EPDM, [soft from -55 to 150 °C](https://www.canyoncomponents.com/product/ep70bk36-or-1x1), because that [lets far less damp through](#does-it-fog-inside).
- **The ring sits in a groove round the cover's rim and seals against the wall of the opening,** 1 mm inside. A cover may bulge by a few tenths of a millimetre, as they do under water and in an
  aircraft: the ring slides along the wall and stays as squeezed as it was. The cover screws stand outside the ring. Where one has to pass inside it, it is a sealing screw with a ring of its own.
- **A window takes the outside.** Sapphire, 1 mm, before each low-light lens, held by a cap that a gloved hand can change. Germanium, 3 mm, before the thermal lens, coated with
  diamond-like carbon. FLIR [recommends germanium](https://flir.eu/support-center/oem/for-protection-is-a-special-window-needed-in-front-of-my-flir-camera-that-wont-interfere-with-the-thermal-imaging). The core's own lens is only rated for 1 m of water, and
  its magnesium case doesn't like salt. The small sapphire windows of the lights are bonded in, and so is the strengthened glass in front of each eyepiece.
- **Two barriers at the thermal window.** Behind it a second O-ring closes round the core's lens, so a cracked window doesn't flood the housing.
- **Pods and housing are separate rooms.** The 30 wires of each pod's cable run through a silicone boot, and the gaps between the wires are filled with silicone at both ends. A leak in one
  shouldn't reach the other, as far as the silicone [seals on the wires](mechanical.md#glue-sealant-and-grease) (Q-103).
- **The port.** A small sealing screw in the bottom cover opens into the housing. Through it the closed housing, with the mount bridge and the back of the battery socket, is pumped out and watched for
  leaks. It holds *51 cm³* of air. The pods have no port: each, with *10 cm³*, is tested through the seat of its cable boot before the boot goes on (Q-81).
- **The battery pack has a valve,** a silicone umbrella that opens outwards at a few millibars. High up and in the heat it lets air out, and water presses it shut. For the gas of a failing cell it is [far too small](power.md#if-a-cell-fails).
- **The buttons** are three silicone keys on a plate. At 20 m the water presses each with *11 N*: plate and switch carry that between them, and the firmware ignores all three pressed at once. One that stays down, from dirt or a broken switch, is left out after ten
  seconds (D-125). In the cold the closed housing pulls the keys in: today *one goggle in six* would press a button itself after a night at -46 °C, in the model's next version [none does](mechanical.md#do-the-buttons-click) (D-124).

![Cut through the pod's cable boot, between housing and pod](assets/img/exploded/cut-cable.png)

A search through the model with a ball of 0.6 mm (`seal.py`) finds no way in, neither to the housing, nor to a pod, nor to the pack. A finer one [found two](#do-the-rings-touch-all-the-way-round).

## How hard the seals are squeezed

An O-ring seals only as long as it is squeezed, and 1 mm of rubber forgives little. The ring itself may be [0.08 mm](https://www.polymax.co.uk/o-ring-tolerance-guide) thicker or thinner, groove and opening leave the mill a few
hundredths larger or smaller, a cover can lie to one side, and in the cold rubber shrinks more than metal. A [small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-seals) reads the tolerances from
the shop drawings and takes every seal at its tightest, as usual, and at its widest. *Calculated on 2026-12-26, nothing has been squeezed yet:*

![How hard each seal is squeezed, from the widest groove to the tightest](assets/img/squeeze.svg)

| Seals | As drawn today | In the model's next version (D-120) |
|---|---|---|
| Covers, lens and camera cells, caps of the battery sockets | As usual squeezed by *11 to 21 %*. Rings between walls want [10 to 35 %](https://www.trelleborg.com/-/media/tss-media-repository/tss_website/pdf-and-other-literature/catalogs/o_ring_gb_en.pdf). With every size at its worst a ring misses its wall by up to *0.04 mm* | Grooves 0.70 mm deep in place of 0.76, covers that fit closer, finer tolerances: *22 to 27 %* as usual, *7 to 10 %* at the worst |
| Windows, mount bridge | Between two faces, *10 %* or more at the worst | *8 %* or more |
| The three keys | Their rims are 0.58 mm thick, in a recess of 0.60: nothing presses on them, and there is no second seal behind | A round bead on each rim. *25 %*, and *10 %* at the worst |
| The boots of the pod cables | The frame that should press the boot has no stop, and its screws reach the bottom of their holes first. The silicone round the wires is a second barrier | A frame that stands on the metal with both ends, and a bead in the slot under it. *26 %*, and *9 %* at the worst |
| The cap over the pack's charging socket | Its ring lies half on the end of the spout's thread, where it can't seal | The ring sits in a groove at the root of the spout and seals on the side of the cap. *28 %*, and *10 %* at the worst |

All sizes at their worst at once is rare. Of 200,000 goggles made up by chance *1 %* would have a ring today that misses its wall at one side, and *35 %* one that is squeezed there by less than 5 %. In the next version none has one below 10 %, and at
the worst, at -46 °C and after years, *0.03 mm* of squeeze are left. Rings that measure less than 0.95 mm are put aside when the goggle is [put together](mechanical.md#putting-it-together): then the worst is *10 %* too.

All of this counts on caps and rings that reach their stops. As drawn today those over the camera windows, the thermal window and the charging socket [jam on their threads before that](mechanical.md#do-the-rings-reach-their-stops) and press nothing.

## Do the rings touch all the way round?

And it takes for granted that there is metal to press on. A [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-water) goes once round each of the 18 O-rings in the 3D file and measures how far the
metal stands from it. *Found on 2026-12-26: as drawn today two of them have no wall in some places, and the goggle would let water in there.*

![The two rings, cut through along the ring, today and in the next version](assets/img/rings-all-round.svg)

| Ring | Where its wall is missing | In the model's next version (D-129) |
|---|---|---|
| Rear cover, 66 x 1 mm | At all four corners, *0.4 mm*: the rooms for the two cameras have sharper corners than the opening and cut into its wall. At three places of the lower side, *0.1 to 0.2 mm*: the room for the thermal core. It touches on *85 %* of its length | The same corner, R3.2, for the opening and the rooms. Nothing cuts its wall any more |
| Cap behind the battery socket in the mount bridge, 12 x 1 mm | Below, *0.7 mm*: the slot for the battery's wires comes up right under the ring. It touches on *80 %* | The slot ends 0.9 mm behind the ring |

In the next version all of them touch on their whole length, with two more on the [plates that blow out](power.md#if-a-cell-fails) of the battery's case. No older check could see it. The search for ways in rolls a ball of 0.6 mm through the model, and the squeeze was worked out for straight walls. The shop drawing even asks for the right corner, R3.5.
But a shop cuts by the STEP file, and that has R2.5.

## Where salt water gets to

An O-ring keeps water out of the goggle, not away from the metal outside it. Two parts that are screwed together are no seal: water creeps along the thread, under the screw's head and between the faces. The same program lets it creep through every
joint that has neither rubber nor glue. *Even so the next version stays dry inside: sensor head, eyepieces and battery pack.* Outside the seals the water reaches 53 screws and pins, the threads of the eyepieces and of nearly every cap and ring nut,
and the face under the mount bridge.

Threads and fitted holes are masked when the metal is anodised. So bare aluminium lies there on steel or titanium, which in salt water is a battery that uses the aluminium up. Others have measured it. A coated plate of 7075 with screws of 316 steel had
pits [almost 0.5 mm deep](https://apps.dtic.mil/sti/pdfs/AD1036803.pdf) after three weeks of salt spray; with epoxy between screw and hole the current was a thousandth. Titanium draws
[about a thousandth](https://www.sto.nato.int/publications/STO%20Meeting%20Proceedings/STO-MP-AVT-373/MP-AVT-373-09.pdf) of what A286 steel does. *So the two days of salt fog in ENV-7 should do no harm that a screwdriver notices, but years by the sea would
seize the screws.* What keeps it off, in the next version (D-129):

| Where | What is done |
|---|---|
| 46 screws that stay in | Thread locker over the whole thread and under the head. Once hard it [fills the thread](https://next.henkel-adhesives.com/at/en/applications/threadlockers.html). What wells out all round the head shows that it is full |
| What is opened or turned again: the eyepieces, the caps over the windows and behind the battery sockets, the cameras' ring nuts, the thermal window's ring, the pins on which the eyepieces slide, their two drag screws, the dowels | Grease, enough to fill it, and new grease after the sea. The eyepieces' threads (D-128) and the holes that run on the pins (D-137) aren't bare any more either. The pins stay of 440C, because nothing softer bears a fall, and that steel [rusts within a week of salt spray](https://blog.misumiusa.com/low-temperature-black-chrome-plating/) |
| Bare places for the ground of boards and cable | Only inside a seal. The mount bridge, which carries the cable's braid, was to lie on the housing with its whole face bare. Now both are anodised there, and inside the O-ring a strip of copper braid joins them. Faces that are only kept bare would stay *0.025 mm* apart, because the coat round them [grows by half its thickness](https://fiveflute.com/guide/how-to-design-and-manufacture-anodized-aluminum-parts). An ohmmeter has to show less than 0.1 Ω from the battery socket's shell to the housing |
| The hard coat itself | Sealed after dyeing. A hard coat is [left open unless the order says so](https://www.ibiblio.org/apollo/Documents/assist.dla.mil/MIL_A_8625F.pdf), and a sealed one [stands salt far better](https://www.finishing.com/459/53.shtml) |
| Screws, dowels, drag screws | A4 or A286 steel, or titanium. Eight on the battery lid, two dowels and both drag screws were ordinary stainless steel |
| The pod carrier, of 7075 | Its dowels are glued in like its pins, not pressed. Under a steady pull across the thickness of its plate this metal [cracks in sea water](https://ntrs.nasa.gov/api/citations/19770019328/downloads/19770019328.pdf), so its drawing and that of the mount bridge say which way the plate lies |

## Does it fog inside?

Rubber keeps water out, but not its vapour. It takes damp up on the outside and gives it off on the inside, so after some time the air behind the tightest O-ring is as damp as the air before it. ENV-6 takes the goggle from 49 °C into -40 °C within a minute.
Its glass only stays clear if the air inside holds less than *a hundredth* of the damp in a living room.

How fast the damp gets in, a [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-damp) works out from the 3D file, ring by ring, with what [Sandia measured](https://www.osti.gov/servlets/purl/6884480) on such rubbers. *Found on 2026-12-27: with rings of fluorosilicone, as planned so far,
dry nitrogen is as damp as the room after some hours, and a bag of drying agent beside it is full after one to two weeks.*

![Below which temperature the sensor head fogs inside, over the days in a room](assets/img/damp.svg)

| The next version, in a room of 22 °C and 50 % unless it says otherwise | Sensor head | Each eyepiece | Battery pack |
|---|---|---|---|
| Air inside | 57 cm³ | 12 cm³ | 62 cm³ |
| Damp that gets in, were its rings of fluorosilicone | *11 mg a day* | *2.2* | *5.1* |
| Damp that gets in with what is done below | *0.8 mg a day* | *0.4* | *0.5* |
| Drying agent | 1 g | 0.3 g | 0.8 g |
| It lasts | *3 months* | *2 months* | *4 months* |
| In a jungle, 30 °C and 88 % | *1 month* | *3 weeks* | *6 weeks* |
| In the damp chamber of ENV-7, up to 60 °C and 95 % | *10 days* | *1 week* | *13 days* |

What is done, in the next version (D-135):

- **Rings of EPDM.** It lets *a 36th* as much vapour through as fluorosilicone. Its enemy is petroleum: gun oil and fuel make it swell. The PFPE grease on every ring keeps them off, and a ring that has lain in oil is changed. Only the ring between the thermal window and the core stays
  fluorosilicone, on purpose: the small room between them dries through it.
- **A bead of silicone round the buttons' cable.** The three silicone keys would let in *fifteen times* as much as all those rings together. So their chamber stays as damp as the air outside, and the bead shuts it off from the rest. A torn key then floods this chamber and no other. The board in it
  gets two thin coats of [silicone varnish](https://azcus.digikey.com/en/products/detail/mg-chemicals/422C-55MLCA/11617902), but not on its switches and connectors. The bead goes in after the first leak test, or that would miss the keys.
- **Less silicone at the eyepieces' glass.** Its bed is 0.12 mm thin, and the thread of the ring before it is filled with silicone as well.
- **Three nicks in the rim of each camera's lens,** 0.4 mm deep. The lens touches the ring of the window before it, and that shut the small room between them off: whatever damp got in there stayed there.
- **Bags of molecular sieve 3A** under the main board, behind each screen and between the battery's cells ([how they are made](mechanical.md#bags-of-drying-agent)). Silica gel wouldn't do: in air as dry as this it holds next to nothing.
- **What goes in is dry.** Boards and plastic lenses bring as much water with them as gets in during weeks. So they are dried first, and the first bags are changed after two weeks.

Nitrogen is no longer needed. The air of a room that is shut in with the bags holds only *half a milligram* of water. Pumping the housing out stays, as the test for leaks.

**When to change the bags:** every two months, in the tropics every three weeks, and whenever a cover has been off. Weigh the old one: if it has gained more than a twelfth of its weight, change the next one sooner. That is worth more than this sum,
because others who [compared such sums with trials](https://core.ac.uk/download/357338036.pdf) found them right only to a factor of two or three. A trial with the empty, closed metal comes first (Q-106).

## In dust and sand

What keeps water out keeps dust out too. But sand also meets what moves outside the seals, and the windows. In the test (ENV-3) it is 0.15 to 0.85 mm thick and flies at 18 to 29 m/s, 90 minutes on each side. A [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-sand) moves
each part of the 3D file along its way and looks for the thickest grain that gets in beside it. A gap that stays narrow never sees sand, and a wide one lets it fall out again. What jams is a gap that opens, takes a grain in and closes.

![Grains of sand at the slit behind an eyepiece's focus ring, today and in the next version](assets/img/sand.svg)

*Found on 2026-12-27: as drawn today, sand stops the eyepieces.* Behind the ring that one turns to focus is a slit. It is *1.5 mm* wide for a far-sighted eye and closes on the way to a near-sighted one. One grain of 0.3 mm in it bears *21 N*, and an ordinary turn presses on it with *15*.
Turned harder, the ring crushes it, and the splinters go into the thread.

In the next version (D-138) the soft eyecup is the ring that one turns. It reaches back over the metal one like a sleeve, 9 mm wide and with grooves for gloved fingers, and ends in a lip that lies on the pod at every setting. No grain gets in.

| What else it meets | What happens |
|---|---|
| The slide of the eyepieces | The pins fill their holes to *0.01 mm*. Between a pod and the carrier above it are *0.3 mm*, so a grain can wedge there: slide back, rinse. Ten years of sliding take *1 to 3 µm* off the holes, with coarse sand always in them *13 to 38*. Their coat is 25 thick |
| The lens flaps | *0.04 mm* of play on their screw, elsewhere *0.6 mm* and more to the next part. Nothing jams |
| The three buttons | Sand falls out of the ring of air round each key, *1.1 mm* wide. Mud that dries in it can hold a key down: rinse it. After ten seconds the goggle says KEY STUCK and leaves that key out |
| The battery's valve | Today grains of *0.8 mm* get to its rubber lip, and one under it would let water in. In the next version a wire cloth with openings of *0.1 mm* lies before it |
| Sapphire: the windows of the cameras and the flood lights | Harder than sand. Fine sand at [six times the speed](https://telaztec.com/wp-content/uploads/2023/04/SPIE_7302-0J_Sapph-ARMs_WD2009a.pdf) left it clear to the eye |
| Germanium: the thermal window | As brittle as glass and softer than sand, under a thin hard coat. If it fares like glass, it still lets *94 to 81 %* of the light through after 90 minutes of sand as nature blows it, *69 to 28 %* beside vehicles and *48 to 8 %* under a helicopter. There a minute takes *1 to 3 %* |
| Plastic: the lens of the spot light | Goes dull first. A new one costs [$2.32](https://www.digikey.com/en/products/detail/carclo-technical-plastics/10412/2641658) |

**While sand blows,** a piece of a freezer bag goes over the thermal nose, pulled flat and held by a rubber band. Polyethylene of 0.06 mm lets [79 %](https://www.mdpi.com/1996-1073/15/22/8340) of the heat's light through, and the test's largest grain brings *a tenth to a fifth* of the work that tears it.
The lens flaps lie back, because the near lens in one of them is of plastic. The US Army does the same: in dust and sand its older goggles get a [window that may be scratched](https://ia601500.us.archive.org/28/items/MManuals/UsArmyTm11-5855-262-10-2NightVisionGoggles2000.pdf) before the lens, and nobody holds them into the wind.

## In a radio's waves

A 5 W hand-held radio 0.3 m away may not disturb the picture, nor the goggle the radio (ENV-12). At that distance it makes about 50 V/m, as much as the Army's test RS103 brings onto [equipment on the ground](https://apps.dtic.mil/sti/pdfs/AD1065509.pdf). A
[program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/radio/README.md) lets such waves run against the goggle on its helmet, with battery cable, pack and head, from 30 to 960 MHz and from 26 directions.

*Found on 2026-12-27: the metal keeps the waves out well, but each eyepiece closes a ring that resonates.* It hangs on its pins, and hard coats lie between them and the housing: under the pod carrier, and from the next version on in the pins' holes too. To radio waves a coat is a capacitor. The
other way from eyepiece to housing leads along the thirty shields of the screen's cable. Together they are a tuned circuit. To which frequency it is tuned depends on hundredths of a millimetre, and the Army's radios, aircraft and radio amateurs send in that range. The battery cable makes it worse:
with the pack at its other end the goggle is an antenna that is tuned to about *100 MHz* itself. The head damps it, the more, the nearer the goggle sits to the face. On a table the next version's ring gets *3 times* as much as on the head.

![Current on the shields of a screen's cable in waves of 50 V/m, over their frequency, with and without the foil](assets/img/radio.svg)

| In waves of 50 V/m, the worst direction | Today | Next version | Next version, with the foil |
|---|---|---|---|
| The ring resonates at | *50 to 113 MHz* | *70 to 148 MHz* | no more |
| Current along the cable's shields | *up to 1.6 A* | *up to 1.5 A* | *up to 45 mA* |
| What it brings to the screens' inputs, of [what they bear](https://www.ti.com/lit/pdf/sllseo9) | *0.2 to 4.4 times* | *0.2 to 4.3 times* | *at most 0.2 times* |
| The same on a table | *0.2 to 2.6 times* | *0.2 to 15.3 times* | *at most 0.3 times* |

Today's model may be spared by chance, where a screw of the carrier bites through its coat. Otherwise the picture may flicker or tear while somebody close by talks on the wrong channel. The cure is part of the next version (D-139): **magnetic foil round three cables,** 0.1 mm thick and wound three times. It turns the swing into a little warmth, like the
lump on a monitor's cable. Two strips, 7 mm wide, go round each screen's cable where it lies on the bottom cover, and one of 60 mm round the battery cable between its first two clips on the helmet, under [self-fusing silicone tape](https://www.zoro.com/i/G8512095/). All come from [one sheet for $24](https://www.digikey.com/en/products/detail/tdk/IFF08-100ND300X200/9490983). Those in the goggle weigh 0.3 g. Without the third
strip *0.6 times* what the inputs bear would be left on a table, too close for a calculation with guesses in it.

- **What gets inside.** Of the 50 V/m *at most 6* are left at the main board and at the boards behind screens and cameras, but *14 to 63* at the faces of the screens: the lenses before them are no obstacle. What a screen bears there, no maker says. Industrial electronics is tested with
  [10](https://onlinedocs.microchip.com/g/GUID-52972CAB-8C1D-44E1-99A1-4899C2769960-en-US-2/GUID-ED784367-354B-44A3-AE44-96EF6A22FAB9.html).
- **The battery cable** still carries *up to 320 mA* on a table. Its braid lets *at most 55 mV* of that through to the six wires together, which harms nothing.
- **What the goggle sends.** The ring works the other way round too. A good radio 0.3 m away would hear the edges of the screens' signals *up to 34 dB* above the faintest voice that it still understands, so it would lose stations far away on some channels. With the foil *4 dB* are left. What the
  Army allows (RE102) lies *4 dB* above the first and *35 dB* above the second. On a table the goggle without foil would send *6 dB* more than the Army allows. The screens' clock near 445 MHz stays *7 to 9 dB* below that, a single line that a
  radio only meets if it listens just there.
- **One clock needs an eye:** the ninth harmonic of 27 MHz, on which the thermal core sends its picture, is 243.0 MHz, the distress channel of military aircraft. Its lines run inside the closed housing, and *no more than -114 dBm* get to a radio 0.3 m away.

How it is tried (Q-85): the ring shows on a small [network analyser for $100](https://www.nooelec.com/store/test-equipment/analyzers.html?mode=list) as soon as the first pod hangs on its pins, and with the foil it has to be gone. Then a radio is held beside the finished goggle, once on the head and once on a table. One of 2 W
[without a licence](https://www.fcc.gov/wireless/bureau-divisions/mobility-division/multi-use-radio-service-murs), such as [this one for $65](https://baofengtech.com/product/murs-v2/), makes the same 50 V/m 0.19 m away.

## Strength

Finite elements on every machined part that keeps water out or carries a load, from the same files the shop gets
([how](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md)). The number is how many times the load could grow before the metal stays bent.

![Stress in eight parts: housing, covers, pod body, battery case under water; pod carrier and mount bridge under a knock](assets/img/strength.png)

| Part | 20 m of water | Moves | Aircraft's hold | Moves |
|---|---|---|---|---|
| Sensor housing | *16 times* | 0.02 mm | *38 times* | 0.01 mm |
| Rear cover | *13 times* | 0.03 mm | *5.9 times* | 0.11 mm |
| Bottom cover | *6.3 times* | 0.08 mm | *3.1 times* | 0.20 mm |
| Button cover | *20 times* | 0.01 mm | *19 times* | 0.01 mm |
| Mount bridge, hollow | *116 times* | 0.00 mm | *179 times* | 0.00 mm |
| Pod body | *16 times* | 0.02 mm | *39 times* | 0.01 mm |
| Pod cover | *7.6 times* | 0.08 mm | *4.7 times* | 0.07 mm |
| Battery case | *2.4 times* | 0.47 mm | *5.8 times* | 0.20 mm |
| Battery lid | *5.2 times* | 0.20 mm | *4.2 times* | 0.10 mm |
| Thermal window, germanium | *7.0 times* | 0.001 mm | | |
| Low-light window, sapphire | *4.4 times* | 0.004 mm | | |

The battery case is the weakest, because it is large, flat and follows the helmet's curve. It is calculated without the help of its lid, and without the valve in the aircraft's hold, so it is better than this.

**Knocks.** On a mount that is stopped dead the metal bears far more than is asked for. Its screws don't, as long as they are the ordinary ones of today's parts list ([how tight each is turned](mechanical.md#how-tight-is-each-screw-turned), D-126):

| Load | The metal yields at | Today's screws stretch at | In the model's next version | Wanted |
|---|---|---|---|---|
| Whole goggle, 445 g, on its mount: down | *360 g* | *84 g* | *260 g* | 75 g (ENV-8) |
| Ahead or back | *424 g* | *88 g* | *270 g* | 75 g |
| Sideways | *540 g* | *75 g* | *230 g* | 75 g |
| Both pods on their carrier: down, up, ahead, back | *1,180, 860, 1,250, 1,240 g* | *680, 250, 800, 470 g* | *2,640, 1,620, 3,040, 3,170 g* | 500 g for a fall |
| The same in its weakest direction | *800 g* | *230 g* | *1,490 g* | 500 g |

### What gives in a fall

On earth that gives way by a centimetre a fall of 1 m brings some *200 g*, and nothing gives. On concrete the housing is stopped dead and both eyepieces want to go on. From 1.5 m (ENV-9) they bring *1.7 J* with them, and what holds them has to take that up.
[Calculated](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#a-fall-for-the-metal), in seven directions:

![What each rear screw of the bracket has to hold, by the height of the fall](assets/img/bend.svg)

- **As drawn today the screws go first.** Each of the two rear ones would have to hold up to *3,600 N* until the fall is over, and the head of an ordinary one tears off at *1,360*. In the worst direction that is so from *0.2 m* on.
  Where the carrier is pulled up, its metal would crack at a sharp corner before 1.5 m as well.
- **In the next version the carrier gives, as it should** (D-126). Its two M3 of titanium have to hold *3,300 N* at most and stretch at *4,160*. Its own metal stretches by *5 %* in its worst corner, and bears 11.
  Up to *0.3 mm* of that stay. Then it is changed, with its four screws, and the FPGA lines the pictures up again. Pins, lugs and housing hold, although an eyepiece's front pin alone then bears what goes ahead, because the rear one
  [runs in a slot](mechanical.md#do-the-eyepieces-slide) (D-137).
- **If the pods land first, all the rest hangs on them,** 2.8 times as much, and on one alone 6.6 times. In the next version the carrier bears that from at least *0.8 m* onto both and *0.3 m* onto one. The soft eyecups, which make it gentler, aren't counted.
- **A pod pushed ahead strikes the housing** behind it: when the housing lands from *0.8 m* on, when both pods do from *0.2*, one alone from *0.1*. That blow isn't calculated. A lanyard and a [hard case](#in-its-case) are part of the outfit.

## A fall, and what is inside

The housing stops within a millisecond, and what is in it swings on. From 1.5 m onto concrete, without the case (ENV-9), that is *1,400 g* on a corner, which gives way, and up to *3,800 g* flat on a face
([how](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#a-fall-for-what-is-inside)). Three things inside aren't held well enough for that.

![Three circuit boards, coloured by how far their faces stretch in a fall: on the left as drawn today, on the right with one more screw or two soft strips](assets/img/fall.png)

**The circuit boards** bend between their screws, and the solder joints have to follow. In a stop between those two, at *2,300 g*:

| Board | Held by | Swings by | Its worst chip stretches by | With the model's next version (D-117) |
|---|---|---|---|---|
| Main board | Six screws, but its left end stands free | *0.8 mm* | *3,000 millionths* | One more screw at the free end: *0.2 mm*, *2,000 millionths* |
| Battery board | Two screws, 50 mm apart | *1.0 mm* | *4,300* | A third screw: *0.3 mm*, *1,300* |
| Screen boards | Four screws at their corners | *0.6 mm* | *5,400* | Soft strips between their plugs and the pod's cover: *0.2 mm*, *1,600* |
| Camera boards, button board | Four screws each | *0.1 mm* at most | *1,300* at most | As they are |

Flat on a face it is up to twice as much, but not for the screen boards: the carrier of their pods gives way at 1,250 g.

- **Chips bear that a few dozen times.** A board as large as a phone's stretched by 4,000 millionths when it was [dropped on purpose](https://core.ac.uk/download/48632523.pdf). After 20 falls none to two of ten chips had
  lost a joint, in the worst batch four. Glue along the edges of the two largest chips makes [about ten times as many falls](https://core.ac.uk/download/19159986.pdf) of it. It goes on once the main board has proven itself.
- **Large ceramic capacitors crack early.** A [test](https://drum.lib.umd.edu/handle/1903/8861) bent boards as fast as a fall does, by 500 to 1,000 millionths. A third to two thirds of the capacitors 3.2 mm long were damaged, and one in
  fifty at most of those 1.6 and 1 mm long. The goggle has four of the long ones, all on the battery board, which stretches by *700 to 2,200* there. A cracked one can short the battery. Shorter ones take their place.

**The battery's cells.** Saddles hold the four of them, 284 g, sideways. Lengthwise nothing does: there are *2 mm* of air at either end. A fall would drive them against the edge of the battery board with *several kilonewtons*, and on
a rough road they could rattle and work at their wires. In the model's next version ledges along tray and lid bear them at both ends, silicone foam presses them onto the lower ones, and a bead of silicone holds each in its
saddle. *Calculated by finite elements, the ledges bear them up to the hardest of the three stops*, half of each cell's load on the tray, half on the lid. That adds *8 g*.

**The thermal core.** Its maker tests it with [1,500 g for 0.5 ms](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf) at most. What is inside it gets *1.5 to 3.4 times* as much when the goggle lands flat, and *0.7 to
1.5 times* on a corner. A fall from *0.66 m* would equal that test. Behind it there are only two soft pads of 53 mm² together, and as drawn they [aren't squeezed at all](mechanical.md#how-the-soft-pads-are-squeezed): the knocks of ENV-8 drive the core
*0.3 to 0.55 mm* into them. Thicker pads in the model's next version press it against its seat with *7 N* (D-119), but the harder knock still moves it by *0.4 mm*, and a hard fall on the goggle's back presses any pad flat. Only screws into the
four threads in its back hold it still, once FLIR's drawing shows where they are (Q-28).

## In its case

ENV-8 lets the closed case fall 26 times from 1.22 m, once onto each of its faces, edges and corners, on [steel over concrete](https://ruggedpcreview.com/wp/?p=518). The case stops. Goggle and battery pack go on into the foam, and how that is cut decides what they feel.

*Found on 2026-12-27: no case had been chosen, and foam that fits all round, as it is usually cut, would stop the goggle in the cold with over 400 g.* So a [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-case) let both fall in a small hard case, in all 26 directions, until the foam had the right shape (D-136, [how it is cut and packed](mechanical.md#the-case-it-travels-in)):

![The case cut open from above and from the front, and what goggle and battery pack feel in each of the 26 falls](assets/img/case.svg)

| The hardest of the 26 falls | At -40 °C | At 23 °C | At 60 °C |
|---|---|---|---|
| Goggle | *130 to 170 g* | *105 to 150 g* | *100 to 160 g* |
| Battery pack | *160 to 200 g* | *110 to 170 g* | *115 to 190 g* |
| Pods on their carrier as drawn today, of what stretches its screws | *64 to 78 %* | *44 to 62 %* | *41 to 58 %* |
| The same in the next version, of what bends the carrier for good | *19 to 23 %* | *13 to 18 %* | *12 to 16 %* |
| Thermal core, of the shocks that its maker tests it with | *73 to 82 %* | *42 to 64 %* | *43 to 68 %* |
| Battery cells, of the [United Nations' shock test](https://www.tuvsud.com/-/jssmedia/regions/us/pdf-files/infographics/tuvsud-un-dot-38-3-tests-infographic.pdf) for lithium batteries | *150 %* | *80 to 120 %* | *80 to 135 %* |

The lower number holds if the case stops dead, the higher one if it springs back from the floor with *three tenths* of its speed while what lies in it still goes down. How a real case springs back is not known.

- **The goggle bears all of that.** Its circuit boards bend less than *a tenth* as far as [on bare concrete](#a-fall-and-what-is-inside).
- **The battery's cells** get half as much again in the cold as the 150 g of that test. But bare cells are also [dropped from 1 m onto concrete or metal](https://www.batterydesign.net/testing/drop-test/), and if their steel gives way by a millimetre, that is *1,000 g*.
- **Pads, not a nest.** This foam is at its stiffest in the cold. So it touches goggle and pack only where a push does no harm, and stands 20 mm back everywhere else.
- **The pack stands level with what stops it.** An inch higher, and in the heat it turned over in its place.
- **It forgives sloppy cutting.** With foam a fifth harder or softer, with holes 2 mm too wide or too narrow, or with 2 mm of play, the goggle gets at most *180 g* and the pack *240*, and at least *2 mm* are left between them and the wall.

A trial with the [printed goggle](try-on.md) and a $25 sensor will show how far that is right, long before any metal lies in the case (Q-107).

## Vibration

Everything has frequencies at which it rings, and shaken there it swings many times as far as what shakes it. Worked out from the stiffness of the mount bridge and the pod carrier
([how](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#vibration)), the goggle nods on its mount at *140 Hz*, tilts at *194 Hz* and turns at *216 Hz*. The circuit boards ring
from *1,080 Hz* up.

![How much harder the thermal core is shaken than the goggle's mount, by frequency](assets/img/vibration.png)

| Shaken | Mount | Thermal core | Screens | Mount bridge |
|---|---|---|---|---|
| As [night sights are tested](https://NightVisionEquipmentEmittedReflec.emilspec.com/MIL-PRF-49064/page5.html): 5 to 55 Hz, 0.38 mm to each side | Up to 4.6 g | *Up to 4.8 g* | | |
| In a truck, strapped down without its case | 1.04 g rms | *1.2 to 1.4 g rms* | *2.2 to 2.4 g rms* | *12 MPa* |
| The standard's [general test](https://www.desolutions.com/?p=2651), an hour in each direction | 7.7 g rms | *24 to 28 g rms* | *28 to 32 g rms* | *61 MPa* |

The core allows [4.3 g rms](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf), and the bridge's metal [159 MPa](https://quickparts.com/wp-content/uploads/2024/05/Aluminum-7075.pdf), however often. The bridge's stress is three times its rms value.

- **On the head it moves as one solid piece.** A seated head follows its seat most strongly at [about 5 Hz](https://www.jniosh.johas.go.jp/en/indu_hel/doc/IH_48_5_565.pdf), and up to 55 Hz the core gets only 4% more
  than the mount. How much the helmet mount itself nods, which is far softer, shows on the [printed goggle](try-on.md).
- **In a truck** the core stays under a third of what it allows, even without the case and its foam.
- **The general test is too much for the core,** whatever holds it: 7.7 g rms is more than it allows to begin with. The metal would stand it. So a dummy goes on the shaker in the core's place, and the goggle
  travels in its case and is never screwed to a vehicle.
- **Screws work loose long before metal breaks.** Each gets a drop of low-strength threadlocker, [made for small screws in aluminium](https://www.henkel-adhesives.com/ca/en/product/threadlockers/loctite_222.html),
  -55 to 150 °C. A screwdriver still opens them. Every closed flex connector gets a drop of silicone.

## Cold and heat

![The goggle cut open, coloured by how much warmer than the air it is](assets/img/heat.png)

The whole head unit in 2.3 million cells ([how](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/heat/README.md)). Degrees above the air around it, once everything is warm:

| | Heat inside | Screens | Housing | Image sensors | FPGA | Converters |
|---|---|---|---|---|---|---|
| Night picture, still air | 9.3 W | *24.6 °C* | *24.6 °C* | *29.5 °C* | *25.9 °C* | *29.1 °C* |
| Night picture, 1 m/s of wind | 9.3 W | *15.4 °C* | *15.5 °C* | *20.4 °C* | *16.8 °C* | *20.0 °C* |
| All white picture, still air | 11.1 W | *32.7 °C* | *27.2 °C* | *32.2 °C* | *28.5 °C* | *31.8 °C* |
| Night picture, both infrared lights on, still air | 12.5 W | *29.2 °C* | *32.6 °C* | *37.4 °C* | *33.9 °C* | *37.2 °C* |

What limits it are the parts, not the metal:

| Part | Works at | Stored at | In the goggle |
|---|---|---|---|
| [Screens](https://displaymodule.com/products/1-03-2560x2560-rgb-micro-oled) | -20 to 70 °C | -40 to 80 °C | *74 °C* in still air of 49 °C, so the firmware dims them there; 64 °C in a breeze. *-15 °C* in still air of -40 °C, *-25 °C* in a breeze |
| [Thermal core](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf) | -40 to 80 °C | -50 to 85 °C | *74 °C* at 49 °C. With both infrared lights at full power it would be 82 °C, but the firmware dims them [long before](firmware.md#what-it-does-by-itself) |
| [Image sensors](https://mouser.com/datasheet/2/1051/FSM_IMX585_Datasheet-3367767.pdf) | -30 to 85 °C, best picture from -10 to 60 °C | -40 to 85 °C | *79 °C* at 49 °C, its warmest solder joints *84*: more noise. On a night of 20 °C it is 50 °C ([what that costs](low-light.md#what-to-expect-at-night)) |
| [FPGA](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf), grade I3 (D-70) | -40 to 100 °C | | *81 °C* inside at 49 °C |
| [Pod cables](https://www.i-pex.com/sites/default/files/downloads/pdf/2D_CABLINE-CA_II_30P_HARNESS_82287.pdf) | up to 80 °C | | *73 °C* at 49 °C |
| [Battery cells](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf) | -40 to 60 °C; charged only from 0 °C up | Not on the sheet | In the air's temperature |
| [Battery plug and cable](https://www.fischerconnectors.com/sites/default/files/specifications/tech_specs_vol2_ultimate_v.2.9.pdf) | -40 to 125 °C | | |

The small parts hold the climate. All 149 part numbers on the boards were looked up one by one: every one is made for -40 to 85 °C or more, except the image sensor
([list and check](https://github.com/aqsnyder/fusion_nods/blob/main/order/climate.csv)). But the boards are warmer than the air, so each part was also looked at where it sits,
in still air of 49 °C. All are within what their makers allow, except [four on the main board](#what-falls-short):

| Board | Warmest place | Part nearest to its maker's limit |
|---|---|---|
| Main board | *103 °C*, a converter | The right camera's flex connector, *92 °C* where 85 are allowed |
| The same with pads on three more converters | *87 °C*, a converter | The USB switch, *82* of 85 °C |
| Camera board, at the highest currents that Sony gives | *89 °C*, the 3.3 V regulator | The image sensor, *83* of 85 °C |
| Screen board, a night picture | *85 °C*, the 1.8 V converter | The converter for -4.5 V, *77* of 85 °C |
| Button board, both infrared lights on, held back by the program | *91 °C*, a light's driver | The drivers' capacitors, *84.4* of 85 °C |
| Battery board, giving the most it can | *75 °C*, the current limiter | The red light, *67* of 85 °C |
| Battery board, charging | *76 °C*, the charger | The charger, *75* of 85 °C |

[`padheat.py`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/tools/padheat.py) works that out from the finished boards, and `hw/toolcheck.py` asks for it again after every change of one.

49 °C is the hottest hour of the hot dry day in method 501.7. In the dark hours of that day it is 42 to 32 °C, and the screens stand at 67 to 57 °C. Both infrared lights
warm the housing too, but the program holds them back: to *70 %* at 42 °C, so that it stays at *72 °C*, cooler than at noon. Switched on at noon they would come to about half their power
and add *4 °C* to all that is said above. Then the image sensors, and the smallest parts of the main board even with three pads more, could pass their limits by *1 to 3 °C*.

### In the sun

At noon of that day the sun sends 1,120 W/m², and the air has 47 °C ([the US Army's test procedure](https://apps.dtic.mil/sti/trecms/pdf/AD1178528.pdf), section 4.2). Black metal takes up nine tenths of it. For the whole head unit that makes *8.6 W*,
nearly as much as its own electronics give off. Degrees above the air, once everything is warm:

| In full sun | Screens | Housing | Thermal core | Image sensors | Converters |
|---|---|---|---|---|---|
| Switched off, still air | *23 °C* | *19 °C* | *19 °C* | *19 °C* | *19 °C* |
| Switched off, 1 m/s of wind | *14 °C* | *11 °C* | *11 °C* | *11 °C* | *11 °C* |
| Night picture, still air | *43 °C* | *39 °C* | *40 °C* | *44 °C* | *43 °C* |
| All white picture, still air | *51 °C* | *41 °C* | *42 °C* | *46 °C* | *46 °C* |
| All white picture, 1 m/s of wind | *36 °C* | *27 °C* | *28 °C* | *32 °C* | *32 °C* |

- **Switched off it bears that day.** The screens come to *70 °C* and may be stored at 80, everything else stays cooler. Its metal has *66 °C* then: take hold of it with gloves.
- **Switched on it would get too hot,** the screens *90 °C* in still air. So the program [goes dark by itself](firmware.md#what-it-does-by-itself) before that (D-134), in the simulated sun when they have *80 °C*.
- **The light alone** harms neither the [cameras](low-light.md#the-lens) nor the [thermal core](thermal.md#things-that-do-not-change-with-electronics). In an eyepiece it doesn't burn the screen either, but it
  [ages it](display-optics.md#the-sun-in-an-eyepiece). So by day two caps belong on the eyecups (D-133).

## What falls short

| Gap | How bad | What is planned |
|---|---|---|
| **The screens at -40 °C.** Their makers allow -20 °C, one seller [-30](https://www.panoxdisplay.com/micro-display/1inch-microoled2560x2560.html). Switched on cold, they gain less than 1 °C in the first three minutes | Decides how far below -20 °C the goggle can be switched on | A cold test of the first bought screen (Q-77). Until then: switch it on under a jacket, and it keeps itself warm enough in still air |
| **The battery socket at 20 m.** Its maker states [2 m for 24 hours](https://www.fischerconnectors.com/sites/default/files/specifications/tech_specs_vol2_ultimate_v.2.9.pdf), with the plug in or out | Unknown. The AN/PVS-31A has a plug of the same series and is sold for 20 m | A pressure test of the bare socket before anything else. If it leaks, the chamber behind it is filled with silicone |
| **The front of each eyepiece in an aircraft's hold.** The air in the pod pushes its two front lenses outwards with *93 N*, and only the silicone round their glass holds them. That is *1.1 MPa*, a sixth of what [tears it](https://assets.testequity.com/te1/Documents/pdf/dow-corning/Dow-Corning_DC-3145-MS-GY-10.3_Datasheet.pdf). For hours *a tenth* is a careful limit, because silicone creeps | It could come loose on a long flight, and the pod would leak from then on. Under water it is pressed on | A ring screwed in front of the glass, 0.93 mm thick, in the model's next version. It bears *4.5 times* that push, and stops no light that the lens lets through |
| **The focus of the low-light cameras** may drift by *6 to 15 µm* at either end of the climate, a blur of *one to two and a half pixels* of the night picture | Far things look softer, nothing breaks | The first lens is tried cold and hot (Q-84). If it drifts, a plastic sleeve of *1 to 3 mm* between lens and metal cancels it |
| **Four small parts of the main board on the hottest day.** They are made for 85 °C. In still air of 49 °C a camera's flex connector comes to *92 °C*, the USB socket to *89*, the USB switch to *88*, and the FPGA's flash just to 85 | It begins in still air of *42 °C*, and a light breeze prevents it. They age faster; whether one fails is unknown | Soft pads on three more converters, in the model's next version. Then all of them stay at *82 °C* or below (Q-60) |
| **A soft pad that doesn't touch.** A chip may come *0.26 mm* lower than the model draws it and the sheet *0.1 mm* thinner, but the main board's pads are squeezed by only 0.3 mm | At the worst the board's warmest place would reach *118 °C* on the hottest day | Softer, thicker pads with more room, in the next version ([how they are squeezed](mechanical.md#how-the-soft-pads-are-squeezed), D-119) |
| **The battery pack in a hot car.** Its cells are made for 60 °C at most, ENV-5 asks for 71 °C | Shortens their life, or worse | Take the pack out of a car in the sun, as with any lithium-ion battery |
| **The battery pack in the sun of the hottest day.** Black, it gets *about 20 °C* warmer than the air in a breeze and *nearly 40* in still air, so *70 to 87 °C* at 49. Its gauge switches it off at 75 °C (D-109); the cells' maker stops at [80](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf) | The line warns from 60 °C on, BATTERY HOT. Then the goggle goes dark until the pack is below 70 °C again. ENV-1 speaks of the air and not of the sun | Shade. A light coat would keep *a third to a half* of the warming away |
| **The sun in an open eyepiece** ages the screen: after some days with the sun on them [a line stays in the picture](display-optics.md#the-sun-in-an-eyepiece) | It gets no worse at night, and nothing breaks | Two soft caps for the day, [printed](try-on.md#what-to-print) of TPU (D-133), or the goggle lies with its eyepieces down |
| **A fall on concrete** without the case tears off the screws under the pod carrier, in the worst direction from *0.2 m* on. In the next version [the carrier bends instead](#what-gives-in-a-fall) | The goggle loses its eyepieces, or needs a spare part | Stronger screws in the next version (D-126), and a spare carrier in the case (ENV-9) |
| **The battery's cells can slide lengthwise** by *2 mm*, against the edge of the battery board | In a hard fall a crushed board or a shorted cell | Ledges, foam and silicone in the model's next version ([above](#a-fall-and-what-is-inside)). No pack is built before |
| **A battery cell that fails.** Its gas would tear the lid off today's case, and the cell beside it would get too hot | The lid flies off behind the head, and the pack burns. Rare, but nothing else here is as dangerous | Plates that blow out, paper between the cells and necks in their strips in the next version, then a pack that is made to fail (D-131, Q-104). [What to do then](power.md#if-a-cell-fails). No pack is built before |
| **The thermal core in a hard fall** gets *up to 3.4 times* what its maker tests it with, and only two soft pads stand behind it | It is the dearest part and has no spare | A lanyard and [the case](#in-its-case), in which it stays within its maker's tests. Screws into the four threads in its back, as its maker prefers, once their places are known (Q-28). Rubber round the housing would have to be *6 mm* thick to help |
| **Three boards bend far in a hard fall,** and the battery board carries four large ceramic capacitors | The chips bear it a few dozen times, those capacitors perhaps not once | More screws, soft strips and shorter capacitors (D-117), in the next version |
| **Seals that may not seal.** Keys, cable boots, the caps over the windows and the charging socket, two O-rings [without a whole wall](#do-the-rings-touch-all-the-way-round), and any O-ring with all sizes at their worst | As drawn today the goggle would not pass its leak test | New grooves, walls, beads, caps and threads before any metal is cut ([how hard they are squeezed](#how-hard-the-seals-are-squeezed), D-120, D-122, D-129) |
| **The battery pack's contacts in salt water.** With the plug out, 8.4 V stand open to the water: in the pack's socket, or at the loose end of the cable | *3 to 15 mA* flow through sea water from contact to contact. *Within minutes* that takes the gold off the plus contact, and within the two hours of ENV-2 a good part of its brass. In fresh water it is a hundredth | A [soft cap](https://www.fischerconnectors.com/sites/default/files/specifications/tech_specs_vol2_ultimate_v.2.9.pdf) on a cord for each open end, by the plug's own maker (D-130). They are tight at 2 m, not at 20, but behind them only a film of water is left. They have to be on before it gets wet |
| **Sand stops the eyepieces.** As drawn today, grains fall into the slit behind each focus ring | A near-sighted eye gets no sharp picture until the slit has been rinsed. Forced, the thread wears | The eyecup as focus ring, with a lip over the slit, in the next version ([above](#in-dust-and-sand), D-138). Tried at home with the first pod (Q-108) |
| **Blowing sand frosts the thermal window,** the dearest one ([£1,388](https://edmundoptics.co.uk/p/25mm-dia-x-3mm-thick-8-12mum-ar-coated-dlc-coated-ge-window/42393)). What its coat does against that, nobody has measured | Under a helicopter *1 to 3 %* of its light a minute | A piece of a freezer bag over it for as long as sand blows ([above](#in-dust-and-sand)). It comes out with its ring |
| **Damp creeps in through the rubber.** With today's rings the goggle would fog inside in the cold, one to two weeks after it was closed | Nothing breaks, but it can't be used in the cold until it has been opened | Rings of EPDM, a bead at the buttons and bags of drying agent in the next version ([above](#does-it-fog-inside), D-135) |
| **Germanium is brittle.** A stone or a corner can crack the window | Thermal picture gone, housing still tight | The window comes out with its ring; a spare is [expensive](open-questions.md) (Q-76) |
| **The thermal core on a test shaker.** The standard's general test shakes harder than the core allows (ENV-10) | Matters only on a test bench, or screwed to a vehicle | The test is run with a dummy core. The goggle travels in its case |
| **A radio beside the goggle.** Each eyepiece's pins and cable are a ring that resonates somewhere between *50 and 150 MHz* | On the wrong channel it brings up to *4.4 times* what the screens' inputs bear: the picture may flicker or tear while somebody close by talks | Magnetic foil round the screens' cables and the battery cable in the next version ([above](#in-a-radios-waves), D-139), a braid round the battery cable, the boards' ground joined to the metal [at their screws](boards.md#where-the-boards-ground-meets-the-housing) (D-118). Then a try with a real radio (Q-85) |

## How it will be tested

In this order, so that nothing expensive gets wet, frozen or dropped before the cheap parts have shown that they hold.

1. **Leak test of the empty metal,** and later at every closing: pump the housing through its port to 200 mbar and watch it for 15 minutes. *A rise of 1 mbar, at the same temperature, stands for about a drop of water in
   2 hours at 20 m.*
2. **Pressure pot.** Empty housing, pods and pack with dry paper inside, 2 bar above the air's pressure in salt water for 2 hours, with the battery plug in, then out. Then 24 hours of salt fog and 24 of drying, twice (ENV-7). After that every screw, cap and ring
   has to come out with hand tools.
3. **Sand,** at home, on the first pod's metal before its lenses go in, and on the three buttons (Q-108). Then the leak test again.
4. **Cold and hot chamber** with a 9.3 W heater in place of the electronics and thermocouples where the table above gives numbers. Then three times from -40 to 49 °C within a minute, with fresh bags of drying agent, looking for fog on the windows.
   And a clear summer noon in the open, heater off and on, against the [table for the sun](#in-the-sun).
5. **Falls.** First the [printed goggle](try-on.md) in the case, 26 from 1.22 m, with a shock sensor in it (Q-107). Then the metal one, with a steel dummy in place of the thermal core and dead boards: the same 26, some from 1.5 m without the case, and the leak test again. A shock sensor for 5,000 g on the dummy shows how hard a fall
   really is, and after each one the largest capacitors of every board are measured.
6. **Shaker,** 7.7 g rms for an hour in each direction, with the same dummy and dead boards. Then every screw and connector is looked at, and the leak test comes again.
7. **A screen, a camera and board A in the cold and hot chamber** on their own, the camera with a far chart to look at.
8. **The finished goggle with the Boson 320** through steps 1, 2 and 4, then a [radio beside it](#in-a-radios-waves) (Q-85).
9. Only then the Boson+.

## Care

- After salt water: rinse the closed goggle in fresh water, plug in, then let it dry before opening anything. An open battery plug without its cap comes first, because [it is live](#what-falls-short). Once dry, wipe the eyepieces' threads and the pins on which they slide, and
  grease them anew. From the next version on pull the soft eyecups off before you rinse: their lip keeps sand out, but it also holds back salt water that has crept in behind it.
- After dust and sand: rinse first, wipe after. A dry cloth drags the grains over the windows. Then wipe the pins on which the eyepieces slide and grease them anew. Open caps, battery and covers only when all of it is clean, because one grain under an O-ring is a leak.
- Every opening costs the sealing screws: new ones, and a look at the O-ring. A little PFPE grease ([Krytox GPL 203](mechanical.md#glue-sealant-and-grease)) on the ring, none on the windows.
- Close it with fresh bags of drying agent and test it through the port. Bags are changed [every two months](#does-it-fog-inside), in the tropics every three weeks.
- Wipe gun oil and fuel off at once. From the next version on its rings are of a rubber that swells in them.
- The cap on the pack's charging socket has to be screwed down before the pack gets wet.
- On the way: in [its case](mechanical.md#the-case-it-travels-in), eyepieces down, flaps closed, the cable unplugged, the caps on battery and cable.
- In the cold: warm hands and the goggle's own heat, never a stove. By day: caps on both eyecups, or the eyepieces turned down, never to the sky.

---
title: Toughness
nav_order: 10.6
---

# Toughness
{: .no_toc }

What the goggle has to survive, where each level comes from, what the design does about it, and what still falls short. Aaron, 2026-12-22: "it
needs to survive the most austere environments in any temperature and climate". Requirements: [ENV-1 to ENV-18](requirements.md#toughness).

{: .guess }
**Nothing here has been tested.** The goggle exists on paper. *Simulated* means calculated on the drawn parts, *estimated* a hand calculation.

1. TOC
{:toc}

## The levels, and whose they are

The yardstick for water is the [AN/PVS-31A](https://www.l3harris.com/sites/default/files/2020-09/cs-ivs-an-pvs-31a-bnvd-datasheet_0.pdf): 66 ft for 2 hours. For the rest its sheets
state nothing, so the levels are those of MIL-STD-810H for equipment that a person carries.

| What | Level | Source | What the design does | State |
|---|---|---|---|---|
| Water (ENV-2) | 20 m for 2 hours, fresh or salt, plug in or out | AN/PVS-31A; [method 512.6](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-512.6-Immersion.pdf) | An O-ring in every joint, a window before every camera | Metal simulated: holds 2.6 times that load or more. Seals calculated: [good at every size](#how-hard-the-seals-are-squeezed) that the drawings allow. Battery socket, and its contacts in salt water: [open](#what-falls-short) |
| Dust and sand (ENV-3) | 10.6 g/m³ at 8.9 m/s for 12 h; sand at 18 to 29 m/s | [Method 510.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-510.7-Sand-and-Dust.pdf) | The same seals, a rubber lip before the focus thread, a wire cloth before the battery's valve. Sapphire before the cameras | Calculated: [below](#in-dust-and-sand). The thermal window [falls short](#what-falls-short) |
| Aircraft's hold (ENV-4) | 12,192 m, reached within 15 s; works at 4,572 m | [Method 500.6](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-500.6-Low-Pressure-Altitude.pdf) | Goggle and pods keep their inside pressure, 82 kPa outwards. The pack lets it out through its valve | Simulated: metal 3.4 times or more, the ring before the glass of each eyepiece *4.5 times* |
| Heat (ENV-1, 5) | Works at 49 °C, stored at 71 °C | [Method 501.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-501.7-High-Temperature.pdf), climate A1 | The whole outside is the heat sink | Simulated: [below](#cold-and-heat) |
| Sun (ENV-14) | 1,120 W/m² at 47 °C | Method 505.7, climate A1 ([how](https://apps.dtic.mil/sti/trecms/pdf/AD1178528.pdf)) | The metal spreads the heat, caps close the eyepieces, and what gets too hot goes dark by itself | Simulated: [below](#in-the-sun) |
| Cold (ENV-1, 5) | Works and is stored at -40 °C; goals -46 and -51 | [Method 502.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-502.7-Low-Temperature.pdf), C2 and C3 | Seals that stay soft, parts for -40 °C | The screens are [open](#what-falls-short). The battery gives [*6.3 h*](power.md#in-the-cold) at -40 °C |
| Hot to cold (ENV-6) | Within a minute, three times, no fog | [Method 503.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-503.7-Temperature-Shock.pdf) | Rubber that lets little damp through, bags of drying agent that are changed, every window loose in its O-ring | Calculated: [below](#does-it-fog-inside) |
| Rain, damp, salt (ENV-7) | 1.7 mm/min in an 18 m/s wind; ten days at up to 60 °C and 95%; salt fog, two cycles | Methods [506.6](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-506.6-Rain.pdf), [507.6](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-507.6-Humidity.pdf), [509.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-509.7-Salt-Fog.pdf) | Hard anodise, screws of A4 steel and titanium in filled threads, brass plugs; the core's magnesium case is behind a window | Calculated: [where salt water gets to](#where-salt-water-gets-to). What it does there is only read up |
| A hot jet (ENV-13) | 80 °C, 80 to 100 bar, 15 to 20 cm away (IPX9) | [IEC 60529](https://cdn.standards.iteh.ai/samples/15713/811423a7681f4b22bf176a4e6435e5d0/IEC-60529-1989-AMD2-2013.pdf) | The same seals, the soft ones glued down (D-145) | Calculated: [below](#under-a-hot-jet). A test for the empty housing, no way to wash it |
| Knocks (ENV-8, 9) | Works through 40 g for 11 ms, stays in one piece at 75 g; 26 falls from 1.22 m in its case | [Method 516.8](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-516.8-Shock.pdf) | 7075 where the load goes, hardened pins, a hard case with foam cut for it | Simulated: [the metal](#strength) holds, and [in its case](#in-its-case) all of it bears the 26 falls. On bare concrete [the pod carrier bends](#what-gives-in-a-fall), and the [thermal core](#a-fall-and-what-is-inside) falls short |
| Vibration (ENV-10) | Vehicles, boats, helicopters | [Method 514.8](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-514.8-Vibration.pdf) | Short stiff parts. The [thermal core](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf) allows 4.3 g rms | Simulated: [below](#vibration) |
| Fog before the eyes (ENV-15) | Clear before a sweating face down to -5 °C, before a dry one to -40 | No sheet states one, and [soldiers complain](https://apps.dtic.mil/sti/pdfs/ADA453392.pdf) | Its own heat warms the glass, and the eyecups let air through | Calculated: [below](#does-it-fog-outside). While it is still cold [it fogs](#what-falls-short) |
| Freezing rain (ENV-16) | 6 mm of ice at -10 °C | [Method 521.4](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-521.4-Icing-Freezing-Rain.pdf) | Soft keys and eyecups, its own heat | Calculated: [below](#in-freezing-rain) |
| Sparks (ENV-17) | 8,000 V by touch, 15,000 V through the air | [CS118 of MIL-STD-461G](https://www.atecorp.com/compliance-standards/mil/cs118) | Metal all round, a guard at each socket, parts that stand back from the covers | Calculated, the battery socket simulated: [below](#when-a-spark-jumps-over) |
| Fuel, oil, cleaners (ENV-18) | Ten minutes each | [Method 504.3](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-504.3-Contamination-by-Fluids.pdf) | Glass, sapphire and Trivex before the lenses, grease before each ring | Only read up: [below](#what-fuel-and-cleaners-do) |

An AN/PVS-14, the older single tube, is sold for [1 m for 30 minutes](https://cdn.shopify.com/s/files/1/1664/1057/files/l3harris_anpvs-14_12_20.pdf) and for
[-51 to 49 °C](https://www.flir.com/products/pvs-14/). MIL-STD-810H has 29 tests in all: [what the others ask](#all-29-tests-of-mil-std-810h).

## How the water stays out

![The head unit as a ghost, with every seal and window named](assets/img/exploded/seals.png)

- **Every joint has an O-ring that can be changed,** 1 mm thick in a groove [0.70 mm deep](#how-hard-the-seals-are-squeezed). They are of EPDM, [soft from -55 to 150 °C](https://www.canyoncomponents.com/product/ep70bk36-or-1x1).
  In v0.14 they were of fluorosilicone, [soft from -73 to 177 °C](https://www.canyoncomponents.com/product/fs70bu00-or-1x9), but that [lets far more damp through](#does-it-fog-inside).
- **The ring sits in a groove round the cover's rim and seals against the wall of the opening,** 1 mm inside. A cover may bulge by a few tenths of a millimetre, as they do under water and in an
  aircraft: the ring slides along the wall and stays as squeezed as it was. The cover screws stand outside the ring. Where one has to pass inside it, it is a sealing screw with a ring of its own.
- **A window takes the outside.** Sapphire, 1 mm, before each low-light lens, held by a cap that a gloved hand can change. Germanium, 3 mm, before the thermal lens, coated with
  diamond-like carbon. FLIR [recommends germanium](https://flir.eu/support-center/oem/for-protection-is-a-special-window-needed-in-front-of-my-flir-camera-that-wont-interfere-with-the-thermal-imaging). The core's own lens is only rated for 1 m of water, and
  its magnesium case doesn't like salt. The small sapphire windows of the lights are bonded in, and so is the strengthened glass in front of each eyepiece.
- **Two barriers at the thermal window.** Behind it a second O-ring closes round the core's lens, so a cracked window doesn't flood the housing.
- **Pods and housing are separate rooms.** The 30 wires of each pod's cable run through a silicone boot, and the gaps between the wires are filled with silicone at both ends. A leak in one
  shouldn't reach the other, as far as the silicone [seals on the wires](mechanical.md#glue-sealant-and-grease) (Q-103).
- **The port.** A small sealing screw in the bottom cover opens into the housing. Through it the closed housing, with the mount bridge and the back of the battery socket, is pumped out and watched for
  leaks. It holds *60 cm³* of air. The pods have no port: each, with *13 cm³*, is tested through the seat of its cable boot before the boot goes on (Q-81).
- **The battery pack has a valve,** a silicone umbrella that opens outwards at a few millibars. High up and in the heat it lets air out, and water presses it shut. For the gas of a failing cell it is [far too small](power.md#if-a-cell-fails).
- **The buttons** are three silicone keys on a plate. At 20 m the water presses each with *11 N*: plate and switch carry that between them, and the firmware ignores all three pressed at once. One that stays down, from dirt or a broken switch, is left out after ten
  seconds (D-125). In the cold the closed housing pulls the keys in: *one in six* of v0.14's goggles would have pressed a button itself after a night at -46 °C, of v0.15's [none does](mechanical.md#do-the-buttons-click) (D-124).

![Cut through the pod's cable boot, between housing and pod](assets/img/exploded/cut-cable.png)

A search through the model with a ball of 0.6 mm (`seal.py`) finds no way in, neither to the housing, nor to a pod, nor to the pack. A finer one [found two in v0.14](#do-the-rings-touch-all-the-way-round) and finds none now.

## How hard the seals are squeezed

An O-ring seals only as long as it is squeezed, and 1 mm of rubber forgives little. The ring itself may be [0.08 mm](https://www.polymax.co.uk/o-ring-tolerance-guide) thicker or thinner, groove and opening leave the mill a few
hundredths larger or smaller, a cover can lie to one side, and in the cold rubber shrinks more than metal. A [small program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-seals) reads the tolerances from
the shop drawings and takes every seal at its tightest, as usual, and at its widest. *Calculated on 2026-12-31, nothing has been squeezed yet:*

![How hard each seal is squeezed, from the widest groove to the tightest](assets/img/squeeze.svg)

| Seals | In v0.14 | In v0.15 (D-120) |
|---|---|---|
| Covers, lens and camera cells, caps of the battery sockets | As usual squeezed by *11 to 21 %*. Rings between walls want [10 to 35 %](https://www.trelleborg.com/-/media/tss-media-repository/tss_website/pdf-and-other-literature/catalogs/o_ring_gb_en.pdf). With every size at its worst a ring missed its wall by up to *0.04 mm* | Grooves 0.70 mm deep in place of 0.76, covers that fit closer, finer tolerances: *22 to 27 %* as usual, *7 to 10 %* at the worst |
| Windows, mount bridge | Between two faces, *10 %* or more at the worst | *8 %* or more |
| The three keys | Their rims were 0.58 mm thick, in a recess of 0.60: nothing pressed on them, and there was no second seal behind | A round bead on each rim. *25 %*, and *10 %* at the worst |
| The boots of the pod cables | The frame that should press the boot had no stop, and its screws reached the bottom of their holes first. The silicone round the wires was a second barrier | A frame that stands on the metal with both ends, and a bead in the slot under it. *26 %*, and *14 %* at the worst |
| The cap over the pack's charging socket | Its ring lay half on the end of the spout's thread, where it couldn't seal | The ring sits in a groove at the root of the spout and seals on the side of the cap. *28 %*, and *10 %* at the worst |

All sizes at their worst at once is rare. Of 200,000 goggles made up by chance *1 %* would have had a ring in v0.14 that misses its wall at one side, and *35 %* one that is squeezed there by less than 5 %. In v0.15 none has one below 10 %, and at
the worst, at -46 °C and after years, *0.03 mm* of squeeze are left. Rings that measure less than 0.95 mm are put aside when the goggle is [put together](mechanical.md#putting-it-together): then the worst is *10 %* too.

All of this counts on caps and rings that reach their stops. In v0.14 those over the camera windows, the thermal window and the charging socket [jammed on their threads before that](mechanical.md#do-the-rings-reach-their-stops) and pressed nothing.

### Do the soft seals stay in their seats?

An O-ring lies in a groove. The boots of the pods' cables and the three keys are thin rubber that bends, and what shuts them are rims that get squeezed. So on 2027-01-01 a [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-boots-and-the-keys) let deep water and [a jet](#under-a-hot-jet) pull at them, with rubber that moves as far as it wants. *With their rims glued down on one side (D-145) all five stay tight:*

![A boot slid aside, a boot 20 m under water and under a jet, and a key under a jet, each cut through](assets/img/boots.png)

| The least pressure anywhere round the seal, bar | Usual sizes | Widest sizes that the drawings allow |
|---|---|---|
| Cable boot, the eyepiece at the end of its way | *9.9* | *4.5* |
| the same, 20 m under water, which are *2 bar* | *11.1* | *6.5* |
| the same, under a hot jet of at most *4.5 bar* | *8.6* | *3.0* |
| Key | *11.8* | *3.9* |
| the same, 20 m under water | *11.9* | *3.4* |
| the same, under the jet, which tips it | *10.6* | *3.7* |

Under water the flat walls of a boot fold in, from *3 m* on until they lie on each other, and that pulls at its rims. The water pushes the keys down, and a jet tips them.

**Why glue.** Until now only friction was to hold the rims. How well silicone grips metal was [measured](https://www.mdpi.com/2075-4442/5/4/45) once, dry and on bare aluminium: under such a pressure with *0.15 to 0.25*. Ours gets wet and lies on hard anodise, so we count on *0.1*. With that a hard jet would pull one side of a key's rim *2.8 mm* inwards, and the seal would stand open.
20 m of water would pull the rim of a boot with the widest sizes *1.3 mm* inwards, up to the edge of the opening in its wall. Only the silicone in its ends would stop it there. The [same silicone as everywhere](mechanical.md#glue-sealant-and-grease) holds both. It does so without the silicone that fills a boot's ends, which stays what it was, a second barrier. Whether it sticks as well as its maker says, a strip of rubber and a luggage scale can show (Q-115).

## Do the rings touch all the way round?

And it takes for granted that there is metal to press on. A [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-water) goes once round each of the 20 O-rings in the 3D file and measures how far the
metal stands from it. *All 20 touch it on their whole length. In v0.14 two of 18 had no wall in some places, found on 2026-12-26, and the goggle would have let water in there.*

![The two rings, cut through along the ring, in v0.14 and v0.15](assets/img/rings-all-round.svg)

| Ring | Where its wall was missing in v0.14 | In v0.15 (D-129) |
|---|---|---|
| Rear cover, 66 x 1 mm | At all four corners, *0.4 mm*: the rooms for the two cameras had sharper corners than the opening and cut into its wall. At three places of the lower side, *0.1 to 0.2 mm*: the room for the thermal core. It touched on *85 %* of its length | The same corner, R3.2, for the opening and the rooms. Nothing cuts its wall any more |
| Cap behind the battery socket in the mount bridge, 12 x 1 mm | Below, *0.7 mm*: the slot for the battery's wires came up right under the ring. It touched on *80 %* | The slot ends 0.9 mm behind the ring |

The two new rings lie round the [plates that blow out](power.md#if-a-cell-fails) of the battery's case. No older check could see such a gap: the search for ways in rolls a ball of 0.6 mm through the model, and the squeeze was worked out for straight walls. v0.14's shop drawing even asked for the right corner, R3.5.
But a shop cuts by the STEP file, and that had R2.5.

## Where salt water gets to

An O-ring keeps water out of the goggle, not away from the metal outside it. Two parts that are screwed together are no seal: water creeps along the thread, under the screw's head and between the faces. The same program lets it creep through every
joint that has neither rubber nor glue. *Even so it stays dry inside: sensor head, eyepieces and battery pack.* Outside the seals the water reaches 53 screws and pins, the threads of the eyepieces and of nearly every cap and ring nut,
and the face under the mount bridge.

Threads and fitted holes are masked when the metal is anodised. So bare aluminium lies there on steel or titanium, which in salt water is a battery that uses the aluminium up. Others have measured it. A coated plate of 7075 with screws of 316 steel had
pits [almost 0.5 mm deep](https://apps.dtic.mil/sti/pdfs/AD1036803.pdf) after three weeks of salt spray; with epoxy between screw and hole the current was a thousandth. Titanium draws
[about a thousandth](https://www.sto.nato.int/publications/STO%20Meeting%20Proceedings/STO-MP-AVT-373/MP-AVT-373-09.pdf) of what A286 steel does. *So the two days of salt fog in ENV-7 should do no harm that a screwdriver notices, but years by the sea would
seize the screws.* What keeps it off (D-129):

| Where | What is done |
|---|---|
| 46 screws that stay in | Thread locker over the whole thread and under the head. Once hard it [fills the thread](https://next.henkel-adhesives.com/at/en/applications/threadlockers.html). What wells out all round the head shows that it is full |
| What is opened or turned again: the eyepieces, the caps over the windows and behind the battery sockets, the cameras' ring nuts, the thermal window's ring, the pins on which the eyepieces slide, their two drag screws, the dowels | Grease, enough to fill it, and new grease after the sea. The eyepieces' threads (D-128) and the holes that run on the pins (D-137) aren't bare any more either. The pins stay of 440C, because nothing softer bears a fall, and that steel [rusts within a week of salt spray](https://blog.misumiusa.com/low-temperature-black-chrome-plating/) |
| Bare places for the ground of boards and cable | Only inside a seal. The mount bridge, which carries the cable's braid, was to lie on the housing with its whole face bare. Now both are anodised there, and inside the O-ring a strip of copper braid joins them. Faces that are only kept bare would stay *0.025 mm* apart, because the coat round them [grows by half its thickness](https://fiveflute.com/guide/how-to-design-and-manufacture-anodized-aluminum-parts). An ohmmeter has to show less than 0.1 Ω from the battery socket's shell to the housing |
| The hard coat itself | Sealed after dyeing. A hard coat is [left open unless the order says so](https://www.ibiblio.org/apollo/Documents/assist.dla.mil/MIL_A_8625F.pdf), and a sealed one [stands salt far better](https://www.finishing.com/459/53.shtml) |
| Screws, dowels, drag screws | A4 or A286 steel, or titanium. Eight on the battery lid, two dowels and both drag screws were ordinary stainless steel |
| The pod carrier, of 7075 | Its dowels are glued in like its pins, not pressed. Under a steady pull across the thickness of its plate this metal [cracks in sea water](https://ntrs.nasa.gov/api/citations/19770019328/downloads/19770019328.pdf), so its drawing and that of the mount bridge say which way the plate lies |

## Under a hot jet

Mud and blood get washed off with whatever is at hand. So ENV-13 asks for the hardest test of water there is, [IPX9](https://cdn.standards.iteh.ai/samples/15713/811423a7681f4b22bf176a4e6435e5d0/IEC-60529-1989-AMD2-2013.pdf): a flat jet of 80 °C and 80 to 100 bar from 15 to 20 cm away, half a minute each from four heights, while the goggle turns under it. *Worked out on 2027-01-01, by one
[program for the jet](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-jet) and one [for the soft parts](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-boots-and-the-keys): water gets in nowhere, and nothing breaks. But the screens get as warm as they may be stored. So it stays a test for the empty housing and is no way to wash a goggle.*

![The goggle as the nozzle sees it in the four parts of the test, with the jet's stripe drawn to scale](assets/img/jets.png)

The test sets its jet by how hard it pushes: *0.45 to 0.6 N* on each millimetre of a stripe 50 to 60 mm long. That is *1.2 to 1.5 bar* where the stripe has widened to 4 or 5 mm, and at most *4.5 bar* if it is still as thin as its nozzle. 20 m of water are 2 bar.
Seen from 400 sides it can reach 53 kinds of parts of the goggle and 15 of the pack, and none that belongs inside.

| What it hits | What comes of it |
|---|---|
| O-rings behind covers, caps and windows | Squeezed as little as their sizes allow they press on their walls with *7.4 bar* or more, as usual with *18 to 23*, before any water helps them |
| Silicone boots of the pods' cables | The tube gives way, and its seals go on pressing with *8.6 bar* or more. At the widest sizes it is *3.0*: more than the usual jet, less than one that hasn't widened at all. But the seal lies behind the frame, where no jet strikes it straight |
| The three keys | The jet pushes a key's cap *1.9 mm* aside, until it leans on the lid. The seal round it goes on pressing with *10.6 bar*, at the widest sizes with *3.7* |
| Windows | *2.3* of 25 MPa in the germanium, *17* of 100 in the sapphire. The sudden heat brings them at most *52* of [90 MPa](https://www.crystran.co.uk/optical-materials/germanium-ge) and *150* of [300](https://www.crystran.co.uk/optical-materials/sapphire-al2o3), germanium of -20 °C *87* of its 90 |
| The germanium's face | [Bare germanium](https://open.metu.edu.tr/bitstream/handle/11511/21089/index.pdf) is hurt by drops as fine as this jet's from *260 m/s* on, and the jet has *136* at most |
| Lens flaps, eyepieces, eyecups | The flaps swing open, the eyepieces slide as far as they go, an eyecup may come off. None of them keeps water out |
| Cover over the pack's valve | *53* of 276 MPa in its bars, *144* of 205 in the wire cloth behind it. The water presses the valve shut |
| Battery plug | Its maker names [IP69](https://fischerconnectors.com/en/circular-connectors/ultimate-series/), the same jet, for plug and socket, joined or with their caps on |
| What is inside | The metal is as hot as the water within seconds, the screens within *half a minute*. They may be [stored at 80 °C](#cold-and-heat), and the test allows its water 85. Thermal core and cameras bear 85, the pack's cells get only *5 to 15 °C* warmer |

## Does it fog inside?

Rubber keeps water out, but not its vapour. It takes damp up on the outside and gives it off on the inside, so after some time the air behind the tightest O-ring is as damp as the air before it. ENV-6 takes the goggle from 49 °C into -40 °C within a minute.
Its glass only stays clear if the air inside holds less than *a hundredth* of the damp in a living room.

How fast the damp gets in, a [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-damp) works out from the 3D file, ring by ring, with what [Sandia measured](https://www.osti.gov/servlets/purl/6884480) on such rubbers. *Found on 2026-12-27: with rings of fluorosilicone, as v0.14 had them,
dry nitrogen is as damp as the room after some hours, and a bag of drying agent beside it is full after one to two weeks.*

![Below which temperature the sensor head fogs inside, over the days in a room](assets/img/damp.svg)

| In a room of 22 °C and 50 % unless it says otherwise | Sensor head | Each eyepiece | Battery pack |
|---|---|---|---|
| Air inside | 60 cm³ | 13 cm³ | 62 cm³ |
| Damp that gets in, were its rings of fluorosilicone | *11 mg a day* | *2.2* | *5.1* |
| Damp that gets in with what is done below | *0.8 mg a day* | *0.4* | *0.5* |
| Drying agent | 1 g | 0.3 g | 0.8 g |
| It lasts | *3 months* | *2 months* | *4 months* |
| In a jungle, 30 °C and 88 % | *1 month* | *3 weeks* | *6 weeks* |
| In the damp chamber of ENV-7, up to 60 °C and 95 % | *10 days* | *1 week* | *13 days* |

What is done (D-135):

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

**The goggle says DAMP when a bag is full.** On the board behind each screen sits a sensor for damp (D-144). If it finds more than *10 %* of relative humidity in its pod, the word stands in the line with the signs for the first minute after switching on. Behind a fresh bag there is
less than 1 %. So the word means a full bag, a leak or a bag that was forgotten. Housing and battery pack have no such sensor, but by the sum above their bags last *half as long again* and *twice as long* as a pod's. It doesn't replace the calendar: at how many percent a bag is really full has to be tried (Q-114), and the scales tell sooner, because a bag that has gained a twelfth of its weight still keeps its pod dry. Just after a cover was closed it may stand there until the bag has dried the air.

## Does it fog outside?

Glass fogs when it is colder than the dew point of the air before it. That meets the glass before each eye, with warm, damp skin right behind it, and every window when the goggle comes out of a cooled car into a hot, damp night. Goggles with image tubes are known
for it. Soldiers who tried the Army's first fusion goggle beside an AN/PVS-14 [complained about both](https://apps.dtic.mil/sti/pdfs/ADA453392.pdf), [a tester](https://www.dhs.gov/sites/default/files/2024-01/24_0119_st_nightvisiondevicesassessmentreport_0.pdf) of the AN/PVS-31D saw it, and the Marines in the Gulf
war found that [the eyecups make it worse](https://gulflink.health.mil/declassdocs/marines/19960917/082696_d50030_079.html), because they keep the air from moving.

An image tube gives off next to no heat, so its eyepiece gets as cold as the air. Ours hangs on a goggle that turns *6.2 to 9.3 W* into heat. A [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/heat/README.md#fog-before-the-eyes) takes the warmth of the glass from the same
cells as [further down](#cold-and-heat), and the air in each eyecup as a small room with skin, eye, glass and rubber in it, whose window is the gap between cup and face.

*Found on 2027-01-01: its own heat keeps our glass clear where a tube's fogs.* With nothing but cold air before it, it stands *14.5 °C* above that air, *9.5* when its wearer walks and *6* when they run.

![How much warmer than the dew point of the air before it the eyepiece's glass is, over the temperature outside](assets/img/fog.svg)

| Before a face that drips with sweat it stays clear down to | Standing | Walking | Running |
|---|---|---|---|
| Switched on, at 9.3 W | *-29 °C* | *-13 °C* | *-12 °C* |
| Switched on, at 6.2 W | *-18 °C* | *-5 °C* | *-7 °C* |
| Switched off, as cold as a tube's | *23 °C* | *17 °C* | *6 °C* |

Before a dry face nothing fogs as long as it runs, however cold it is. How much water skin gives off and how the air moves are guesses, and each of these numbers may be *10 °C* off, either way.

- **Nothing is added against fog** (D-141): no heated glass, no second pane, no film.
- **The eyecups stand open on purpose.** Outwards *17 mm* are left between cup and face, below *5.6*, and through those *7 cm²* the damp gets away. Pressed on all round, the glass would fog from *8 °C* down, at 6.2 W from *17*, before a dry face too. For the AN/PVS-31A Ops-Core sells [shields in place of the eyecups](https://tnvc.com/?p=173411), for the same reason.
- **Breath is worse than sweat.** At -20 °C it is enough if *a tenth to a sixth* of the air in the cup is breath, at 0 °C *a third to a half*. So a scarf or a mask leads it down and away from the eyes. With a tube's cold glass it would be *a hundredth* and *a tenth*.
- **The weak spot is a cold goggle before a wet face.** Switched on only then, its glass is clear after *18 minutes* at 10 °C and after *27* at 0 °C. At -10 °C the face has to dry first. So in the cold it is switched on *10 to 20 minutes* before hard work. For the
  first minutes there are [wipes that keep glass from fogging](https://www.rei.com/product/825631), $10 for twelve.
- **A halt does no harm if it isn't too long.** Flipped up, the goggle runs on for five minutes (D-85). Then it cools, and a dripping face would fog it after another *23 minutes* at 0 °C and *13* at -10 °C. Whoever walks on with it flipped up has only *8 minutes* and *one*.
- **Out of a cooled car** of 20 °C into a night of 30 °C and 88 %, everything is wet at once. Switched on then, the windows before cameras, lights and thermal core are clear after *10 minutes* and the eyepieces after *19*. Left off, the windows take *almost two hours*. So it is
  switched on before one gets out.

What it does before a real face, and whether the wipes are needed, can be tried at home this winter with a glass disc in the [printed goggle](try-on.md) (Q-110).

## In dust and sand

What keeps water out keeps dust out too. But sand also meets what moves outside the seals, and the windows. In the test (ENV-3) it is 0.15 to 0.85 mm thick and flies at 18 to 29 m/s, 90 minutes on each side. A [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-sand) moves
each part of the 3D file along its way and looks for the thickest grain that gets in beside it. A gap that stays narrow never sees sand, and a wide one lets it fall out again. What jams is a gap that opens, takes a grain in and closes.

![Grains of sand at the slit behind an eyepiece's focus ring, in v0.14 and v0.15](assets/img/sand.svg)

*Found on 2026-12-27: sand would have stopped v0.14's eyepieces.* Behind the ring that one turned to focus was a slit, *1.5 mm* wide for a far-sighted eye, that closed on the way to a near-sighted one. One grain of 0.3 mm in it bears *21 N*, and an ordinary turn presses on it with *15*.
Turned harder, the ring crushes it, and the splinters go into the thread.

Now the soft eyecup is the ring that one turns (D-138). It reaches back over the metal one like a sleeve, 9 mm wide and with grooves for gloved fingers, and ends in a lip that lies on the pod at every setting. No grain gets in.

| What else it meets | What happens |
|---|---|
| The slide of the eyepieces | The pins fill their holes to *0.01 mm*. Between a pod and the carrier above it are *0.3 mm*, so a grain can wedge there: slide back, rinse. Ten years of sliding take *1 to 3 µm* off the holes, with coarse sand always in them *13 to 38*. Their coat is 25 thick |
| The lens flaps | *0.04 mm* of play on their screw, elsewhere *0.6 mm* and more to the next part. Nothing jams |
| The three buttons | Sand falls out of the ring of air round each key, *1.1 mm* wide. Mud that dries in it can hold a key down: rinse it. After ten seconds the goggle says KEY STUCK and leaves that key out |
| The battery's valve | A grain under its rubber lip would let water in, and in v0.14 grains of *0.8 mm* got there. Now a wire cloth with openings of *0.1 mm* lies before it |
| Sapphire: the windows of the cameras and the flood lights | Harder than sand. Fine sand at [six times the speed](https://telaztec.com/wp-content/uploads/2023/04/SPIE_7302-0J_Sapph-ARMs_WD2009a.pdf) left it clear to the eye |
| Germanium: the thermal window | As brittle as glass and softer than sand, under a thin hard coat. If it fares like glass, it still lets *94 to 81 %* of the light through after 90 minutes of sand as nature blows it, *69 to 28 %* beside vehicles and *48 to 8 %* under a helicopter. There a minute takes *1 to 3 %* |
| Plastic: the lens of the spot light | Goes dull first. A new one costs [$2.32](https://www.digikey.com/en/products/detail/carclo-technical-plastics/10412/2641658) |

**While sand blows,** a piece of a freezer bag goes over the thermal nose, pulled flat and held by a rubber band. Polyethylene of 0.06 mm lets [79 %](https://www.mdpi.com/1996-1073/15/22/8340) of the heat's light through, and the test's largest grain brings *a tenth to a fifth* of the work that tears it.
The lens flaps lie back, because the near lens in one of them is of plastic. The US Army does the same: in dust and sand its older goggles get a [window that may be scratched](https://ia601500.us.archive.org/28/items/MManuals/UsArmyTm11-5855-262-10-2NightVisionGoggles2000.pdf) before the lens, and nobody holds them into the wind.

## In freezing rain

Method 521.4 lets water of 0 to 3 °C rain onto a goggle of -10 °C until 6 mm of ice stand on it. Four hours later it has to work again, once the ice is off by means that its wearer has at hand (ENV-16). The same [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/heat/README.md#fog-before-the-eyes)
says when ice settles at all, and when it lets go again:

| | Still air | Walking, 1 m/s | Running, 3 m/s |
|---|---|---|---|
| Switched on, no ice settles down to, at 9.3 W | *-14 °C* | *-8 °C* | *-5 °C* |
| The same at 6.2 W | *-9 °C* | *-5 °C* | *-3 °C* |
| Switched off, at -10 °C: ice in an hour | *1.7 mm* | *3.0 mm* | *5.0 mm* |
| Switched on under 6 mm of ice at -10 °C, at 9.3 W: it comes loose after | *22 min* | *35 min* | Never |

The first two rows stand for a rain of 2.5 mm an hour. Five of six hours of freezing rain [bring less](https://repository.library.noaa.gov/view/noaa/15309/noaa_15309_DS1.pdf).

- **A goggle that is on keeps itself free** of most of it, or thaws itself free. The crust weighs *214 g* on the head unit alone.
- **One that is off has its keys frozen in.** Six millimetres over a key bear *about 100 N*, more than a finger presses. Knock the ice off beside them with the handle of a knife. Keys and eyecups are of silicone, which bends under it, and ice grips silicone
  [with about 150 kPa](https://pmc.ncbi.nlm.nih.gov/articles/PMC10342894), bare aluminium [with 490](https://www.nature.com/articles/srep42181). One that only dozes needs no key: it wakes when it is flipped down.
- **Never scrape the thermal window.** Germanium is brittle, and the goggle's own heat does it.
- **The battery pack, its cable and the helmet mount give off next to no heat** and ice over. The pack's valve and its two [blow-out plates](power.md#if-a-cell-fails) come first when it is knocked free, or the gas of a failing cell finds no way out.
- **Water that has crept in behind an eyecup's lip** freezes there. Then focus and slide are stuck until the goggle has thawed them.

A trial needs no metal either: the printed goggle with soft keys, a spray bottle and a freezer (Q-111).

## In a radio's waves

A 5 W hand-held radio 0.3 m away may not disturb the picture, nor the goggle the radio (ENV-12). At that distance it makes about 50 V/m, as much as the Army's test RS103 brings onto [equipment on the ground](https://apps.dtic.mil/sti/pdfs/AD1065509.pdf). A
[program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/radio/README.md) lets such waves run against the goggle on its helmet, with battery cable, pack and head, from 30 to 960 MHz and from 26 directions.

*Found on 2026-12-27: the metal keeps the waves out well, but each eyepiece closes a ring that resonates.* It hangs on its pins, and hard coats lie between them and the housing: under the pod carrier and, since v0.15, in the pins' holes too. To radio waves a coat is a capacitor. The
other way from eyepiece to housing leads along the thirty shields of the screen's cable. Together they are a tuned circuit. To which frequency it is tuned depends on hundredths of a millimetre, and the Army's radios, aircraft and radio amateurs send in that range. The battery cable makes it worse:
with the pack at its other end the goggle is an antenna that is tuned to about *100 MHz* itself. The head damps it, the more, the nearer the goggle sits to the face. On a table v0.15's ring gets *3 times* as much as on the head.

![Current on the shields of a screen's cable in waves of 50 V/m, over their frequency, with and without the foil](assets/img/radio.svg)

| In waves of 50 V/m, the worst direction | v0.14 | v0.15, were the foil left out | v0.15 |
|---|---|---|---|
| The ring resonates at | *50 to 113 MHz* | *70 to 148 MHz* | no more |
| Current along the cable's shields | *up to 1.6 A* | *up to 1.5 A* | *up to 45 mA* |
| What it brings to the screens' inputs, of [what they bear](https://www.ti.com/lit/pdf/sllseo9) | *0.2 to 4.4 times* | *0.2 to 4.3 times* | *at most 0.2 times* |
| The same on a table | *0.2 to 2.6 times* | *0.2 to 15.2 times* | *at most 0.3 times* |

v0.14 may have been spared by chance, where a screw of the carrier bites through its coat. Otherwise the picture may flicker or tear while somebody close by talks on the wrong channel. The cure is part of v0.15 (D-139): **magnetic foil round three cables,** 0.1 mm thick and wound three times. It turns the swing into a little warmth, like the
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

## When a spark jumps over

Whoever slides off a car's seat in dry, cold air carries several thousand volts, and what they touch first gets them. ENV-17 asks for 8,000 V by touch and 15,000 V through the air, as [CS118 of MIL-STD-461G](https://www.atecorp.com/compliance-standards/mil/cs118) does: *30 A* for
a few billionths of a second. What hits the housing runs off on its outside. But the metal wears a coat that insulates, and what only lies on that coat isn't joined to it. A [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/radio/README.md#a-spark) follows the spark from there:

| It hits | Where it goes | What it does |
|---|---|---|
| An eyepiece | Its pod stands on coats (D-137), and to a spark these are a capacitor. *26 to 31 A* take the other way, along the thirty shields of the screen's cable | *1 to 3 V* are left in the cable's plugs for *15 to 30 billionths of a second*: a row or two of one picture may be wrong. A line gets *22 to 60 mA*, and even a chip that is only good for 500 V in the human body test bears 330. Without the foil of D-139 it would ring on for *1 to 2 millionths* |
| A cover, a cap, a ring | They lie on a coat, and so do the heads of their screws. At *750 to 1,000 V* the spark breaks through the coat under one of them, outside the seals | Nothing, if nothing inside stands nearer than that |
| A contact of the battery socket | Over its guard to the ground of the main board | *0.25 A* for the chip behind it, which bears 1.3 ([simulated](https://github.com/aqsnyder/fusion_nods/blob/main/hw/main-board/main-board.spice/a-spark-on-the-battery-socket/report.md) with the board's own copper) |
| A key or an eyecup | 6 mm of silicone hold it off | Nothing |
| A window | It insulates, and the metal round it takes the spark | Nothing |

![At how many volts a spark jumps from each cover to what stands nearest behind it, beside the volts at which the coat under its screws gives way](assets/img/spark.svg)

*Found on 2027-01-01: two capacitors stood too near.* C60 and C61 on each screen's board were only 0.20 and 0.34 mm behind the cover of their pod. From *1,340 V* on a spark would have jumped over to them, and that is too close to the 1,000 at which the coat gives way. So the board
was laid out again with smaller ones (D-144). The nearest stands *0.47 mm* behind the cover now, which takes *2,470 V*. Everything else stood back far enough before: the wires behind the battery socket would take *2,060 V*, the button board *2,910*, a camera's board *3,080*.

A gas lighter's spark on each outside part shows it, dead boards first (Q-112).

## What fuel and cleaners do

Method 504.3 pours on a goggle what its wearer meets, and asks afterwards whether it still works. ENV-18 takes its first step, five to ten minutes, as when something is spilled. None of it has been tried. This is what makers and testers say of the same materials:

| What gets on it | What that does | So |
|---|---|---|
| Petrol, diesel, jet fuel | Silicone drinks it: [a thin sheet grows by a quarter in five minutes](https://www.ledil.com/dow_corning_fluid_resistance_guide), and shrinks back when it has dried. In ten minutes it gets *half a millimetre* deep into keys and eyecups. The rings of EPDM swell too, behind a narrow gap full of grease. Polycarbonate [doesn't bear it at all](https://solutions.covestro.com/-/media/covestro/solution-center/whitepapers/makrolon---the-chemical-resistance.pdf) | Wipe, wash, air it for a day. The near lens is of Trivex now (D-142) |
| Gun oil, bore cleaner, hydraulic oil | The same, in days | Off on the same day |
| Alcohol, antifreeze of glycol, sea water | Nothing that matters | Rinse |
| Acetone | Silicone grows by [15 %](https://www.ledil.com/dow_corning_fluid_resistance_guide), polycarbonate goes white. Trivex lay in it [for ten days](https://www.hoyavision.com/en-us/phoenix-white-paper) without a change | Not for cleaning |
| Insect repellent with DEET | Attacks [some rubbers, plastics and paints](https://www.npic.orst.edu/factsheets/archive/DEETtech.html) | Wipe your hands first, or take one with [picaridin](https://ask.ifas.ufl.edu/en/publication/IN1486) |
| Bleach, soda and other strong cleaners | Eats the coat of the metal, which bears [pH 4 to 8.5](https://mdpi.com/2624-5558/3/4/40) | Rinse at once. Never let it [dry on](https://amicoarchitectural.com/wp-content/uploads/2024/01/AAMA-609_10-09-Cleaning-and-Maintenance-Guide.pdf) |
| Hydrogen peroxide, as in the Army's newer decontaminant | Dissolves germanium, [2.5 µm an hour](https://pmc.ncbi.nlm.nih.gov/articles/PMC10753562) at 30 %, wherever the window's coat has a scratch | Keep it off the thermal window |

- **A key that has soaked through** would be *0.16 mm* longer, and to its switch there are *0.10 mm*. Then the goggle says KEY STUCK and leaves it out (D-125) until it has dried.
- **The battery cable's jacket** is polyurethane on a polyether base (D-142). It [bears](https://www.sab-cable.com/cables-wires-harnessing-temperature-measurement/technical-data/cables-and-wires/polyurethane-pur.html) oil and petrol, damp heat and microbes, and -40 °C while it is bent.
- **It can't be decontaminated** of chemical weapons. What the Army does that with is in the last two rows.

Q-113 tries it on offcuts, for the price of some petrol.

## Strength

Finite elements on every machined part that keeps water out or carries a load, from the same files the shop gets
([how](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md)). The number is how many times the load could grow before the metal stays bent.

![Stress in eight parts: housing, covers, pod body, battery case under water; pod carrier and mount bridge under a knock](assets/img/strength.png)

| Part | 20 m of water | Moves | Aircraft's hold | Moves |
|---|---|---|---|---|
| Sensor housing | *14 times* | 0.03 mm | *33 times* | 0.01 mm |
| Rear cover | *12 times* | 0.03 mm | *6.0 times* | 0.11 mm |
| Bottom cover | *6.3 times* | 0.09 mm | *3.4 times* | 0.19 mm |
| Button cover | *19 times* | 0.01 mm | *20 times* | 0.01 mm |
| Mount bridge, hollow | *94 times* | 0.01 mm | *154 times* | 0.00 mm |
| Pod body | *11 times* | 0.03 mm | *27 times* | 0.01 mm |
| Pod cover | *5.2 times* | 0.09 mm | *4.9 times* | 0.06 mm |
| Battery case | *2.6 times* | 0.45 mm | *6.4 times* | 0.19 mm |
| Battery lid | *4.5 times* | 0.20 mm | *4.5 times* | 0.10 mm |
| Thermal window, germanium | *7.0 times* | 0.001 mm | | |
| Low-light window, sapphire | *4.6 times* | 0.003 mm | | |

The battery case is the weakest, because it is large, flat and follows the helmet's curve. It is calculated without the help of its lid, and without the valve in the aircraft's hold, so it is better than this.

In an aircraft's hold the air in a pod pushes its two front lenses outwards with *93 N*. In v0.14 only the silicone round their glass held them, at a sixth of what [tears it](https://assets.testequity.com/te1/Documents/pdf/dow-corning/Dow-Corning_DC-3145-MS-GY-10.3_Datasheet.pdf), and silicone creeps.
Now a ring is screwed in front of the glass, 0.93 mm thick. It bears *4.5 times* that push, and stops no light that the lens lets through.

**Knocks.** On a mount that is stopped dead the metal bears far more than is asked for. So do its screws, since they are of titanium and A286 steel ([how tight each is turned](mechanical.md#how-tight-is-each-screw-turned), D-126). The ordinary ones of v0.14 didn't:

| Load | The metal yields at | Its screws stretch at | v0.14's did at | Wanted |
|---|---|---|---|---|
| Whole goggle, 440 g, on its mount: down | *360 g* | *260 g* | *84 g* | 75 g (ENV-8) |
| Ahead or back | *420 g* | *270 g* | *88 g* | 75 g |
| Sideways | *540 g* | *230 g* | *75 g* | 75 g |
| Both pods on their carrier: down, up, ahead, back | *1,210, 890, 1,400, 1,280 g* | *2,700, 1,630, 3,070, 3,290 g* | *680, 250, 800, 470 g* | 500 g for a fall |
| The same in its weakest direction | *820 g* | *1,530 g* | *230 g* | 500 g |

### What gives in a fall

On earth that gives way by a centimetre a fall of 1 m brings some *200 g*, and nothing gives. On concrete the housing is stopped dead and both eyepieces want to go on. From 1.5 m (ENV-9) they bring *1.7 J* with them, and what holds them has to take that up.
[Calculated](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#a-fall-for-the-metal), in seven directions:

![What each rear screw of the bracket has to hold, by the height of the fall](assets/img/bend.svg)

- **In v0.14 the screws went first.** Each of the two rear ones would have had to hold up to *3,600 N* until the fall is over, and the head of an ordinary one tears off at *1,360*. In the worst direction that was so from *0.2 m* on.
  Where the carrier is pulled up, its metal would have cracked at a sharp corner before 1.5 m as well.
- **Now the carrier gives, as it should** (D-126). Its two M3 of titanium have to hold *3,200 N* at most and stretch at *4,160*. Its own metal stretches by *5 %* in its worst corner, and bears 11.
  Up to *0.3 mm* of that stay. Then it is changed, with its four screws, and the FPGA lines the pictures up again. Pins, lugs and housing hold, although an eyepiece's front pin alone then bears what goes ahead, because the rear one
  [runs in a slot](mechanical.md#do-the-eyepieces-slide) (D-137).
- **If the pods land first, all the rest hangs on them,** 2.8 times as much, and on one alone 6.5 times. The carrier bears that from at least *0.8 m* onto both and *0.3 m* onto one. The soft eyecups, which make it gentler, aren't counted.
- **A pod pushed ahead strikes the housing** behind it: when the housing lands from *0.8 m* on, when both pods do from *0.2*, one alone from *0.1*. That blow isn't calculated. A lanyard and a [hard case](#in-its-case) are part of the outfit.
- **The mount's shoe meets the floor first in one fall of four,** and the floor then pushes the mount bridge back. Its four screws had all of that to hold, right beside the O-ring under its foot, and would have torn at *1,250 g*.
  Now the foot leans on a ridge of the housing, and they bear more than *3,000* (D-147). What gives first are the shoe's own four screws, at *1,400 g*. That is what comes of *half a metre*, if all of the fall goes straight into the shoe and only
  the bridge and the pod carrier give. Most falls turn the goggle as well, and crush the shoe's corner. So it may come off its mount, but it stays whole and tight.

### When a corner lands first

In another fifth of all falls the cover of the underside meets the floor first, mostly with one of its two front corners. Nothing soft is there, the main board's bay has thin walls, and the cover's O-ring runs 2.4 mm behind the edge.
So [this landing](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-dent) is followed step by step, from 1.5 m onto concrete with all of the goggle's weight right behind the corner, the worst case:

![The corner after the landing, cut at the height of the O-ring and along its diagonal, coloured by how far the metal was stretched](assets/img/dent.png)

- **The dent is *1.3 mm* deep,** and *1.2* of them stay. Inside, the nearest thing stands 6.8 mm behind it. The metal is pressed together. At the cover's lower edge it is stretched to its limit and may crack, outside of the O-ring.
- **The O-ring holds, but with less to spare.** For a few millimetres beside the corner its groove is *0.05 to 0.12 mm* wider afterwards. There the ring is still squeezed by *12 to 20 %*, where it was 25. At the loosest sizes that the drawings allow it may not touch any more.
  So after a fall onto something hard a dented corner gets a new ring and a [leak test](#how-it-will-be-tested).
- **That is why the corners are thicker.** The bay's walls are 1.2 mm thick, since the goggle [got lighter](mechanical.md#where-the-last-10-g-came-off). In its corners, too, that would have made the groove *0.12 to 0.20 mm* wider, two to four times as much in the same calculation, and left the ring squeezed by only *4 to 12 %*.
  With 1.8 mm there and nowhere else it comes close to walls of 1.5 mm all round, *0.02 to 0.09*, for 0.4 g.

## A fall, and what is inside

The housing stops within a millisecond, and what is in it swings on. From 1.5 m onto concrete, without the case (ENV-9), that is *1,400 to 2,100 g* on a corner, which gives way, and up to *3,800 g* flat on a face
([how](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#a-fall-for-what-is-inside)). In v0.14 three things inside weren't held well enough for that. Two now are, the thermal core isn't.

![Three circuit boards, coloured by how far their faces stretch in a fall: on the left in v0.14, on the right in v0.15 with one more screw or two soft strips](assets/img/fall.png)

**The circuit boards** bend between their screws, and the solder joints have to follow. In a stop between those two, at *2,300 g*:

| Board | Held by (D-117) | Swings by | Its worst chip stretches by | In v0.14 |
|---|---|---|---|---|
| Main board | Seven screws, one of them at its left end | *0.2 mm* | *2,000 millionths* | No screw at that end: *0.8 mm*, *3,000 millionths* |
| Battery board | Three screws | *0.3 mm* | *1,300* | Two, 50 mm apart: *1.0 mm*, *4,300* |
| Screen boards | Four screws at their corners, soft strips between their plugs and the pod's cover | *0.2 mm* | *1,600* | No strips: *0.6 mm*, *5,400* |
| Camera boards, button board | Four screws each | *0.1 mm* at most | *1,300* at most | The same |

Flat on a face it is up to twice as much, but not for the screen boards: the carrier of their pods gives way at 1,280 g.

- **Chips bear that a few dozen times.** A board as large as a phone's stretched by 4,000 millionths when it was [dropped on purpose](https://core.ac.uk/download/48632523.pdf). After 20 falls none to two of ten chips had
  lost a joint, in the worst batch four. Glue along the edges of the two largest chips makes [about ten times as many falls](https://core.ac.uk/download/19159986.pdf) of it. It goes on once the main board has proven itself.
- **Large ceramic capacitors crack early.** A [test](https://drum.lib.umd.edu/handle/1903/8861) bent boards as fast as a fall does, by 500 to 1,000 millionths. A third to two thirds of the capacitors 3.2 mm long were damaged, and one in
  fifty at most of those 1.6 and 1 mm long. The goggle had four of the long ones, all on the battery board, which stretched by *700 to 2,200* there. A cracked one can short the battery, so shorter ones took their place.

**The battery's cells.** Saddles hold the four of them, 284 g, sideways. Lengthwise nothing did in v0.14: with *2 mm* of air at either end a fall would have driven them against the edge of the battery board with *several kilonewtons*, and on
a rough road they could have rattled and worked at their wires. Now ledges along tray and lid bear them at both ends, silicone foam presses them onto the lower ones, and a bead of silicone holds each in its
saddle. *Calculated by finite elements, the ledges bear them up to the hardest of the three stops*, half of each cell's load on the tray, half on the lid. That added *8 g*.

**The thermal core.** Its maker tests it with [1,500 g for 0.5 ms](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf) at most. What is inside it gets *1.5 to 3.4 times* as much when the goggle lands flat, and *0.7 to
1.5 times* on a corner. A fall from *0.66 m* would equal that test. Behind it there are only two soft pads of 53 mm² together. They press it against its seat with *7 N* (D-119), while v0.14's
[weren't squeezed at all](mechanical.md#how-the-soft-pads-are-squeezed). The harder knock of ENV-8 still moves it by *0.4 mm*, and a hard fall on the goggle's back presses any pad flat. Only screws into the
four threads in its back hold it still, once FLIR's drawing shows where they are (Q-28).

## In its case

ENV-8 lets the closed case fall 26 times from 1.22 m, once onto each of its faces, edges and corners, on [steel over concrete](https://ruggedpcreview.com/wp/?p=518). The case stops. Goggle and battery pack go on into the foam, and how that is cut decides what they feel.

*Found on 2026-12-27: no case had been chosen, and foam that fits all round, as it is usually cut, would stop the goggle in the cold with over 400 g.* So a [program](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#the-case) let both fall in a small hard case, in all 26 directions, until the foam had the right shape (D-136, [how it is cut and packed](mechanical.md#the-case-it-travels-in)):

![The case cut open from above and from the front, and what goggle and battery pack feel in each of the 26 falls](assets/img/case.svg)

| The hardest of the 26 falls | At -40 °C | At 23 °C | At 60 °C |
|---|---|---|---|
| Goggle | *130 to 170 g* | *105 to 145 g* | *100 to 155 g* |
| Battery pack | *160 to 200 g* | *115 to 175 g* | *115 to 200 g* |
| Pods on their carrier, of what bends it for good | *18 to 22 %* | *13 to 17 %* | *12 to 16 %* |
| Thermal core, of the shocks that its maker tests it with | *74 to 82 %* | *43 to 63 %* | *43 to 66 %* |
| Battery cells, of the [United Nations' shock test](https://www.tuvsud.com/-/jssmedia/regions/us/pdf-files/infographics/tuvsud-un-dot-38-3-tests-infographic.pdf) for lithium batteries | *150 %* | *80 to 120 %* | *80 to 140 %* |

The lower number holds if the case stops dead, the higher one if it springs back from the floor with *three tenths* of its speed while what lies in it still goes down. How a real case springs back is not known.

- **The goggle bears all of that.** Its circuit boards bend less than *a tenth* as far as [on bare concrete](#a-fall-and-what-is-inside).
- **The battery's cells** get half as much again in the cold as the 150 g of that test. But bare cells are also [dropped from 1 m onto concrete or metal](https://www.batterydesign.net/testing/drop-test/), and if their steel gives way by a millimetre, that is *1,000 g*.
- **Pads, not a nest.** This foam is at its stiffest in the cold. So it touches goggle and pack only where a push does no harm, and stands 20 mm back everywhere else.
- **The pack stands level with what stops it.** An inch higher, and in the heat it turned over in its place.
- **It forgives sloppy cutting.** With foam a fifth harder or softer, with holes 2 mm too wide or too narrow, or with 2 mm of play, the goggle gets at most *180 g* and the pack *245*, and at least *2.5 mm* are left between them and the wall.

A trial with the [printed goggle](try-on.md) and a $25 sensor will show how far that is right, long before any metal lies in the case (Q-107).

## Vibration

Everything has frequencies at which it rings, and shaken there it swings many times as far as what shakes it. Worked out from the stiffness of the mount bridge and the pod carrier
([how](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/strength/README.md#vibration)), the goggle nods on its mount at *141 Hz*, tilts at *197 Hz* and turns at *219 Hz*. The circuit boards ring
from *1,580 Hz* up.

![How much harder the thermal core is shaken than the goggle's mount, by frequency](assets/img/vibration.png)

| Shaken | Mount | Thermal core | Screens | Mount bridge |
|---|---|---|---|---|
| As [night sights are tested](https://NightVisionEquipmentEmittedReflec.emilspec.com/MIL-PRF-49064/page5.html): 5 to 55 Hz, 0.38 mm to each side | Up to 4.6 g | *Up to 4.8 g* | | |
| In a truck, strapped down without its case | 1.04 g rms | *1.3 to 1.4 g rms* | *2.1 to 2.4 g rms* | *12 MPa* |
| The standard's [general test](https://www.desolutions.com/?p=2651), an hour in each direction | 7.7 g rms | *24 to 28 g rms* | *27 to 32 g rms* | *61 MPa* |

The core allows [4.3 g rms](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf), and the bridge's metal [159 MPa](https://quickparts.com/wp-content/uploads/2024/05/Aluminum-7075.pdf), however often. The bridge's stress is three times its rms value.

- **On the head it moves as one solid piece.** A seated head follows its seat most strongly at [about 5 Hz](https://www.jniosh.johas.go.jp/en/indu_hel/doc/IH_48_5_565.pdf), and up to 55 Hz the core gets only 5% more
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
| Night picture, still air | 9.3 W | *24.9 °C* | *24.9 °C* | *29.7 °C* | *27.7 °C* | *27.5 °C* |
| Night picture, 1 m/s of wind | 9.3 W | *15.6 °C* | *15.7 °C* | *20.5 °C* | *18.5 °C* | *18.3 °C* |
| All white picture, still air | 11.1 W | *32.9 °C* | *27.6 °C* | *32.5 °C* | *30.3 °C* | *30.1 °C* |
| Night picture, both infrared lights on, still air | 12.5 W | *29.5 °C* | *33.0 °C* | *37.7 °C* | *35.8 °C* | *35.6 °C* |

What limits it are the parts, not the metal:

| Part | Works at | Stored at | In the goggle |
|---|---|---|---|
| [Screens](https://displaymodule.com/products/1-03-2560x2560-rgb-micro-oled) | -20 to 70 °C | -40 to 80 °C | *74 °C* in still air of 49 °C, so the firmware dims them there; 65 °C in a breeze. *-15 °C* in still air of -40 °C, *-25 °C* in a breeze |
| [Thermal core](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf) | -40 to 80 °C | -50 to 85 °C | *75 °C* at 49 °C. With both infrared lights at full power it would be 83 °C, but the firmware dims them [long before](firmware.md#what-it-does-by-itself) |
| [Image sensors](https://mouser.com/datasheet/2/1051/FSM_IMX585_Datasheet-3367767.pdf) | -30 to 85 °C, best picture from -10 to 60 °C | -40 to 85 °C | *79 °C* at 49 °C, its warmest solder joints *84*: more noise. On a night of 20 °C it is 50 °C ([what that costs](low-light.md#what-to-expect-at-night)) |
| [FPGA](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf), grade I3 (D-70) | -40 to 100 °C | | *82 °C* inside at 49 °C |
| [Pod cables](https://www.i-pex.com/sites/default/files/downloads/pdf/2D_CABLINE-CA_II_30P_HARNESS_82287.pdf) | up to 80 °C | | *73 °C* at 49 °C |
| [Battery cells](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf) | -40 to 60 °C; charged only from 0 °C up | Not on the sheet | In the air's temperature |
| [Battery plug and cable](https://www.fischerconnectors.com/sites/default/files/specifications/tech_specs_vol2_ultimate_v.2.9.pdf) | -40 to 125 °C | | |

The small parts hold the climate. All 149 part numbers on the boards were looked up one by one: every one is made for -40 to 85 °C or more, except the image sensor
([list and check](https://github.com/aqsnyder/fusion_nods/blob/main/order/climate.csv)). But the boards are warmer than the air, so each part was also looked at where it sits,
in still air of 49 °C. All are within what their makers allow:

| Board | Warmest place | Part nearest to its maker's limit |
|---|---|---|
| Main board | *87 °C*, a converter | The USB switch, *82* of 85 °C |
| The same in v0.14, with soft pads on three converters fewer | *103 °C*, a converter | The right camera's flex connector, *92 °C* where 85 are allowed |
| Camera board, at the highest currents that Sony gives | *89 °C*, the 3.3 V regulator | The image sensor, *83* of 85 °C |
| Screen board, a night picture | *85 °C*, the 1.8 V converter | The converter for -4.5 V, *77* of 85 °C |
| Button board, both infrared lights on, held back by the program | *91 °C*, a light's driver | The drivers' capacitors, *84.4* of 85 °C |
| Battery board, giving the most it can | *77 °C*, the current limiter | The red light, *67* of 85 °C |
| Battery board, charging | *76 °C*, the charger | The charger, *75* of 85 °C |

[`padheat.py`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/tools/padheat.py) works that out from the finished boards, and `hw/toolcheck.py` asks for it again after every change of one.

49 °C is the hottest hour of the hot dry day in method 501.7. In the dark hours of that day it is 42 to 32 °C, and the screens stand at 67 to 57 °C. Both infrared lights
warm the housing too, but the program holds them back: to *70 %* at 42 °C, so that it stays at *73 °C*, cooler than at noon. Switched on at noon they would come to about half their power
and add *4 °C* to all that is said above. Then the image sensors and the smallest parts of the main board could pass their limits by *1 to 3 °C*.

### In the sun

At noon of that day the sun sends 1,120 W/m², and the air has 47 °C ([the US Army's test procedure](https://apps.dtic.mil/sti/trecms/pdf/AD1178528.pdf), section 4.2). Black metal takes up nine tenths of it. For the whole head unit that makes *8.6 W*,
nearly as much as its own electronics give off. Degrees above the air, once everything is warm:

| In full sun | Screens | Housing | Thermal core | Image sensors | Converters |
|---|---|---|---|---|---|
| Switched off, still air | *23 °C* | *19 °C* | *19 °C* | *19 °C* | *19 °C* |
| Switched off, 1 m/s of wind | *14 °C* | *11 °C* | *11 °C* | *11 °C* | *11 °C* |
| Night picture, still air | *44 °C* | *40 °C* | *40 °C* | *44 °C* | *42 °C* |
| All white picture, still air | *51 °C* | *42 °C* | *43 °C* | *47 °C* | *44 °C* |
| All white picture, 1 m/s of wind | *36 °C* | *28 °C* | *28 °C* | *33 °C* | *30 °C* |

- **Switched off it bears that day.** The screens come to *70 °C* and may be stored at 80, everything else stays cooler. Its metal has *66 °C* then: take hold of it with gloves.
- **Switched on it would get too hot,** the screens *91 °C* in still air. So the program [goes dark by itself](firmware.md#what-it-does-by-itself) before that (D-134), in the simulated sun when they have *75 °C*. A thermometer beside each tells it (D-144). Without them it would be *80 °C*.
- **The light alone** harms neither the [cameras](low-light.md#the-lens) nor the [thermal core](thermal.md#things-that-do-not-change-with-electronics). In an eyepiece it doesn't burn the screen either, but it
  [ages it](display-optics.md#the-sun-in-an-eyepiece). So by day two caps belong on the eyecups (D-133).

## All 29 tests of MIL-STD-810H

Aaron asked for the highest level there is, so here is the whole standard. Fourteen of its tests stand with their levels [at the top](#the-levels-and-whose-they-are). Of the other fifteen three concern something that is worn on the head:

| Test | What it asks | The goggle |
|---|---|---|
| [508.8](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-508.8-Fungus.pdf), fungus | 28 days at 30 °C and over 90 % humidity, with spores | Metal, glass, silicone and polyimide feed none, and inside it is [too dry](#does-it-fog-inside). Sweat, skin grease and dust on its outside do: wash it with mild soap and let it dry |
| [518.2](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-518.2-Acidic-Atmosphere.pdf), acid air | pH 4.17, three or four times two hours | The coat on the metal bears [pH 4 to 8.5](https://mdpi.com/2624-5558/3/4/40). Beside a plant for sulphuric acid such coats lost 0.4 µm a year |
| [524.1](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-524.1-Freeze-Thaw.pdf), freezing and thawing | Twenty times from -10 to 4 °C. And from -10 °C into a warm room with 95 % humidity | Outside the seals water finds open gaps only, out of which ice can grow. The caps on battery and charging socket close a room, so they go on dry. In the warm room the windows stay fogged for *half an hour* |

The other twelve are for aircraft, ships, tanks and trains, or are only other ways to shake:

| Test | For whom | And here |
|---|---|---|
| [511.7](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-511.7-Explosive-Atmosphere.pdf), explosive air | What runs among fuel vapour | **Not claimed.** Nobody has worked it out. Don't plug or unplug the battery where it smells of fuel |
| [513.8](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-513.8-Acceleration.pdf), steady acceleration | What is built into an aircraft: up to 20 g in a crash | The metal bears [*350 g*](#strength) on its mount |
| [519.8](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-519.8-Gunfire-Shock.pdf), gunfire | What sits on a gun, or in its blast | At the shooter's head a rifle's blast is [157 dB, a Carl Gustaf's 190](https://www.nrc.gov/docs/ML0701/ML070120304.pdf). That is *1.4 and 63 kPa*. 20 m of water press with 200 |
| [528.1](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-528.1-Mechanical-Vibrations-of-Shipboard-Materiel.pdf), ships | What is built into a ship: *1.3 g* at most | ENV-10 asks for more |
| [515.8](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-515.8-Acoustic-Noise.pdf), noise | What has to live with over 130 dB, as beside a jet engine | No |
| [517.3](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-517.3-Pyroshock.pdf), [522.2](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-522.2-Ballistic-Shock.pdf), [523.4](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-523.4-Vibro-Acoustic-Temperature.pdf), [526.2](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-526.2-Rail-Impact.pdf) | What stands beside explosive bolts, in an armoured vehicle that is hit, under an aircraft's wing, on a railway wagon | No |
| [520.5](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-520.5-Combined-Environments.pdf), several at once | Electronics in aircraft | Each has been worked out by itself, never all together |
| [525.2](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-525.2-Time-Waveform-Replication.pdf), [527.2](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-527.2-Multi-Exciter-Testing.pdf) | Ways to shake: a recorded shock played back, several axes at once | Nothing of their own |

## What falls short

What v0.14 fell short in besides, and what cures it now, stands in the sections above and in the [decisions](decisions.md) D-117 to D-139.
All of this page is about the goggle with its custom lens. With [the eyepiece that can be bought](display-optics.md#the-eyepiece-that-can-be-bought) it bears neither depth nor hard frost: that one works from -20 to 55 °C, and its data sheet says nothing of water.

| Gap | How bad | What is planned |
|---|---|---|
| **The screens at -40 °C.** Their makers allow -20 °C, one seller [-30](https://www.panoxdisplay.com/micro-display/1inch-microoled2560x2560.html). Switched on cold, they gain less than 1 °C in the first three minutes | Decides how far below -20 °C the goggle can be switched on | A cold test of the first bought screen (Q-77). Until then: switch it on under a jacket, and it keeps itself warm enough in still air |
| **The battery socket at 20 m.** Its maker states [2 m for 24 hours](https://www.fischerconnectors.com/sites/default/files/specifications/tech_specs_vol2_ultimate_v.2.9.pdf), plugged in or out. It [tested](https://fischerconnectors.com/en/technologies/sealing/) its sealed connectors at 20 m and calls that [dependent on the application](https://fischerconnectors.com/en/circular-connectors/ultimate-series/) | Likely good. The AN/PVS-31A has a plug of the same series and is sold for 20 m | 20 m are asked for with the order (Q-73). Then a pressure test of the bare socket before anything else. If it leaks, the chamber behind it is filled with silicone |
| **The focus of the low-light cameras** may drift by *6 to 15 µm* at either end of the climate, a blur of *one to two and a half pixels* | Far things look softer, nothing breaks | The first lens is tried cold and hot (Q-84). If it drifts, a plastic sleeve of *1 to 3 mm* between lens and metal cancels it |
| **The battery pack in a hot car.** Its cells are made for 60 °C at most, ENV-5 asks for 71 °C | Shortens their life, or worse | Take the pack out of a car in the sun, as with any lithium-ion battery |
| **The battery pack in the sun of the hottest day.** Black, it gets *about 20 °C* warmer than the air in a breeze, *nearly 40* in still air, so *70 to 87 °C* at 49. Its gauge switches off at 75 °C (D-109); the cells are allowed [80](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf) | The line warns from 60 °C on, BATTERY HOT. Then the goggle goes dark until the pack is below 70 °C again. ENV-1 speaks of the air and not of the sun | Shade. A light coat would keep *a third to a half* of the warming away |
| **The sun in an open eyepiece** ages the screen: after some days with the sun on them [a line stays in the picture](display-optics.md#the-sun-in-an-eyepiece) | It gets no worse at night, and nothing breaks | Two soft caps for the day, [printed](try-on.md#what-to-print) of TPU (D-133), or the goggle lies with its eyepieces down |
| **A fall on concrete** without the case [bends the pod carrier](#what-gives-in-a-fall), or tears the screws of the mount's shoe | It holds, but has to be changed with its four screws, and the pictures lined up again | In the case a spare carrier, and screws for both (ENV-9) |
| **A battery cell that fails.** Plates that blow out, paper between the cells and necks in their strips (D-131) are to keep the case whole and the other cells out of it, but nobody has tried that | At the worst the pack burns behind the head. Rare, but nothing else here is as dangerous | A pack that is made to fail (Q-104). [What to do then](power.md#if-a-cell-fails). Nobody wears a pack before |
| **The thermal core in a hard fall** gets *up to 3.4 times* what its maker tests it with, and only two soft pads stand behind it | It is the dearest part and has no spare | A lanyard and [the case](#in-its-case), in which it stays within its maker's tests. Screws into the four threads in its back, as its maker prefers, once their places are known (Q-28). Rubber round the housing only helps if it is *6 mm* thick |
| **The battery pack's contacts in salt water.** With the plug out, 8.4 V stand open to the water: in the pack's socket, or at the loose end of the cable | *3 to 15 mA* flow through sea water between them. *Within minutes* that takes the gold off the plus contact, and within the two hours of ENV-2 a good part of its brass. In fresh water it is a hundredth | A [soft cap](https://www.fischerconnectors.com/sites/default/files/specifications/tech_specs_vol2_ultimate_v.2.9.pdf) on a cord for each open end, by the plug's own maker (D-130). They are tight at 2 m, not at 20, but behind them only a film of water is left. They have to be on before it gets wet |
| **Blowing sand frosts the thermal window,** the dearest one ([£1,388](https://edmundoptics.co.uk/p/25mm-dia-x-3mm-thick-8-12mum-ar-coated-dlc-coated-ge-window/42393)). What its coat does against that, nobody has measured | Under a helicopter *1 to 3 %* of its light a minute | A piece of a freezer bag over it for as long as sand blows ([above](#in-dust-and-sand)). It comes out with its ring |
| **Germanium is brittle.** A stone or a corner can crack the window | Thermal picture gone, housing still tight | The window comes out with its ring; a spare is [expensive](open-questions.md) (Q-76) |
| **The thermal core on a test shaker.** The standard's general test shakes harder than the core allows (ENV-10) | Matters only on a test bench, or screwed to a vehicle | The test is run with a dummy core. The goggle travels in its case |
| **A cold goggle before a sweating face** [fogs](#does-it-fog-outside): for *18 minutes* at 10 °C, for *28* at 0 °C, below that until the face has dried | Until then one looks through a haze. A tube's eyepiece stays fogged | It is switched on 10 to 20 minutes before hard work, and for the first minutes there are wipes. To be tried on a real face (Q-110) |
| **The screens under the hot jet.** Its water has 75 to 85 °C, and [after a minute so has the whole goggle](#under-a-hot-jet). Screens may be stored at 80 | Matters only in that test | It is done on the empty housing. Mud comes off with cool water from a tap |
| **Ice over the keys** of a goggle that is [off](#in-freezing-rain) | It can't be switched on before they are knocked free | In freezing rain it stays on, or under the coat (Q-111) |
| **A radio's waves at the screens.** Foil shields their cables (D-139), but their faces get [up to *63 V/m*](#in-a-radios-waves), and no maker says if they bear it | The picture may flicker or tear while somebody close by talks | A try with a real radio (Q-85) |

## How it will be tested

In this order, so that nothing expensive gets wet, frozen or dropped before the cheap parts have shown that they hold.

1. **Leak test of the empty metal,** and later at every closing: pump the housing through its port to 200 mbar and watch it for 15 minutes. *A rise of 1 mbar, at the same temperature, stands for about a drop of water in
   2 hours at 20 m.*
2. **Pressure pot.** Empty housing, pods and pack with dry paper inside, 2 bar above the air's pressure in salt water for 2 hours, with the battery plug in, then out. Then 24 hours of salt fog and 24 of drying, twice (ENV-7). After that every screw, cap and ring
   has to come out with hand tools.
3. **At home.** Fog and ice on the printed goggle (Q-110, Q-111), fuel and repellent on offcuts (Q-113). Sand on the first pod's metal before its lenses go in, and on the three buttons (Q-108). Then the leak test again.
4. **Cold and hot chamber** with a 9.3 W heater in place of the electronics and thermocouples where the table above gives numbers. Then three times from -40 to 49 °C within a minute, with fresh bags of drying agent, looking for fog on the windows.
   And a clear summer noon in the open, heater off and on, against the [table for the sun](#in-the-sun).
5. **Falls.** First the [printed goggle](try-on.md) in the case, 26 from 1.22 m, with a shock sensor in it (Q-107). Then the metal one, with a steel dummy in place of the thermal core and dead boards: the same 26, some from 1.5 m without the case, one of them onto a front corner of the underside and one onto the mount's shoe, and the leak test again. A shock sensor for 5,000 g on the dummy shows how hard a fall
   really is, and after each one the largest capacitors of every board are measured.
6. **Shaker,** 7.7 g rms for an hour in each direction, with the same dummy and dead boards. Then every screw and connector is looked at, and the leak test comes again. Last of all a pressure washer with hot water, or a test house's [jet](#under-a-hot-jet), on all sides of the empty housing (ENV-13).
7. **A screen, a camera and board A in the cold and hot chamber** on their own, the camera with a far chart to look at.
8. **The finished goggle with the Boson 320** through steps 1, 2 and 4, then a [radio beside it](#in-a-radios-waves) (Q-85) and [sparks](#when-a-spark-jumps-over) on every part that a hand can touch (Q-112).
9. Only then the Boson+.

## Care

- After salt water: rinse the closed goggle in fresh water, plug in, then let it dry before opening anything. An open battery plug without its cap comes first, because [it is live](#what-falls-short). Once dry, wipe the eyepieces' threads and the pins on which they slide, and
  grease them anew. Pull the soft eyecups off before you rinse: their lip keeps sand out, but it also holds back salt water that has crept in behind it.
- Mud comes off under a tap or a garden hose, with cool water. Never with a pressure washer: [it wouldn't leak](#under-a-hot-jet), but the screens would get as warm as they may be stored. Never hot water on a goggle that has lain in the frost: the germanium window could crack.
- After dust and sand: rinse first, wipe after. A dry cloth drags the grains over the windows. Then wipe the pins on which the eyepieces slide and grease them anew. Open caps, battery and covers only when all of it is clean, because one grain under an O-ring is a leak.
- After a fall onto something hard: look at the corners of the underside, at the mount's shoe and at its four screws. A dented corner gets [a new O-ring](#when-a-corner-lands-first) behind it.
- Every opening costs the sealing screws: new ones, and a look at the O-ring. A little PFPE grease ([Krytox GPL 203](mechanical.md#glue-sealant-and-grease)) on the ring, none on the windows.
- Close it with fresh bags of drying agent and test it through the port. Bags are changed [every two months](#does-it-fog-inside), in the tropics every three weeks ([how to get at them](mechanical.md#opening-it-again)).
- Wipe gun oil, fuel and insect repellent off at once and wash with mild soap: rubber and plastic [swell in them](#what-fuel-and-cleaners-do). No bleach, no strong cleaner.
- The cap on the pack's charging socket has to be screwed down before the pack gets wet.
- On the way: in [its case](mechanical.md#the-case-it-travels-in), eyepieces down, flaps closed, the cable unplugged, the caps on battery and cable.
- In the cold: switch it on 10 to 20 minutes before hard work, and lead your breath away from it ([fog](#does-it-fog-outside)). Warm hands and its own heat thaw it, never a stove. Knock ice off beside the keys, and never scrape the thermal window.
- By day: caps on both eyecups, or the eyepieces turned down, never to the sky.

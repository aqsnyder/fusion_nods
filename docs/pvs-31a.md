---
title: Against the AN/PVS-31A
nav_order: 10.8
---

# Against the AN/PVS-31A

Aaron, 2026-12-23: "we need to meet or exceed the PVS-31A" ([D-61](decisions.md)). It is the binocular that [US Special Operations Command
buys](https://www.militaryaerospace.com/communications/article/16719447/l-3-to-provide-binocular-night-vision-devices-to-us-special-operations-command), and this
goggle hangs on the same helmet and mount (D-27). This page goes through every point its maker states, and a few that matter although no sheet states them.

{: .guess }
Theirs are the maker's figures for a goggle that has been in the field for years. Ours are calculated for a goggle that doesn't exist yet. *Met* here means met on paper.

Theirs, unless another source is linked: L3Harris's sheets of [2020](https://www.l3harris.com/sites/default/files/2020-09/cs-ivs-an-pvs-31a-bnvd-datasheet_0.pdf) and
[2025](https://l3harris.com/sites/default/files/2025-01/l3harris-binocular-night-vision-device-bnvd-an-pvs-31a-sell-sheet-ps-cs-ivs.pdf).

## Point by point

| | AN/PVS-31A | Ours, model v0.15 | |
|---|---|---|---|
| Weight before the eyes | Under 450 g, with its AA cell | *438 g* as modelled, *about 441 g* with glue and solder | **Met,** by *9 g* |
| Weight on the helmet in all | The same, plus a battery pack if one is worn | *437 g* more: the battery pack at the back, which balances the goggle | Heavier |
| Pull on the neck | *84 mm* ahead of the eyes, read off photographs | *66 mm*, with about the same weight | **Better,** nearly a quarter less |
| Size, long, wide, high | 119 x 107 x 86 mm | *115 x 110 x 84 mm* | **Met,** within 3 mm |
| Time on a battery | At least 8 h, 16 h on average, from one AA cell | *7.3 to 10.5 h*, the least if every load is at its highest. About *two hours* more while only the low light or only the heat [is shown](power.md#what-isnt-shown-sleeps) | **Met** up to *8.0 W*, not the average |
| Time with a battery pack | At least 24 h, 50 h on average, from four AA cells | The same *7.3 to 10.5 h* | Not met |
| Field of view | 40°, round | *72 x 45°*, or 72 x 50° with the [shorter lens](low-light.md#the-lens) | **Better,** 2.4 to 2.6 times |
| Magnification | 1x | 1.00x | **Met** |
| Sharpness | [64 line pairs/mm behind a 26 mm lens](https://www.flir.com/products/pvs-14/), about *58 pixels per degree* | *37, or 21 to 25 on a dark night* | [Not met](#sharpness) |
| Seeing in the dark | *A picture in starlight, even under clouds* | *Clean at a quarter moon and grainy in clear starlight, both with noise reduction,* below that heat and its own infrared light | [Not met](#in-the-dark) |
| Seeing heat | No | 640 x 512, 60 Hz, 50 x 40° | **Better** |
| Focus | 45 cm to infinity, turned by hand | *6 m* to infinity without a hand; *42 to 45 cm* through the left flap's lens | [**Met** at both ends](#near-and-far), not between |
| Setting for the wearer's eyes | -0.5, or +2 to -2 with extra lenses | -4 to +2, turned by hand | **Better** |
| Water | 20 m for 2 hours | The same, as designed | **Open** until it is [tested](toughness.md#how-it-will-be-tested) |
| Fog before the eyes | Its eyepieces are as cold as the air. Before a sweating face such glass [fogs below *6 to 23 °C*](toughness.md#does-it-fog-outside) | Warmed by the goggle itself: clear down to *-5 °C* or further. A cold one fogs for up to *half an hour* | **Better** |
| Finish | Matte black, corrosion resistant | Hard anodised black, black screws, sapphire windows | **Met** |
| Off when stowed, on again | By itself | By itself, within *0.7 s* and *0.24 s* ([how](firmware.md#what-it-does-by-itself)) | **Met** |
| Low battery warning | A light, at least 10 minutes before | Hours left, always in the picture below the middle, from the pack's gauge. For the last 30 minutes the battery's sign blinks | **Met** |
| A battery cell that fails | AA cells, for which the US Navy asks [no test](https://railroads.dot.gov/sites/fra.dot.gov/files/2023-06/Safety%20Testing%20of%20Lithium-Ion%20Batteries%20for%20Military%20Applications.pdf) | Four large cells, in a [case made for it](power.md#if-a-cell-fails) | Not met until tested (Q-104) |
| By day | Its tubes want their caps on. An older goggle of the US Army [switches itself off](https://ia601500.us.archive.org/28/items/MManuals/UsArmyTm11-5855-262-10-2NightVisionGoggles2000.pdf) after about 70 seconds of daylight | A picture by day as well. The sun harms neither its [cameras](low-light.md#the-lens) nor its thermal core, but its eyepieces want [two caps](display-optics.md#the-sun-in-an-eyepiece) when it is off | **Better** |
| Used with one eye | One side turns out of the way | No: both pods stay down | Not met |
| Helmet mount | Dovetail | The same dovetail, for the Wilcox G24 | **Met** |
| Delay of the picture | None | *Under 5 ms*, heat *8 to 10 ms* | Not met; too short to notice |
| Temperature, shock, eye spacing, eye relief | On none of the sheets | [-40 to 49 °C](toughness.md), 75 g, 58 to 72 mm, 20 mm | Can't be compared |

So it beats the AN/PVS-31A in what you see at once, in heat, and in balance, and weighs about the same before the eyes. It falls short in fine detail, in the darkest nights and in battery life. Fine detail is the
price of the wide picture, and so is a small part of what is missing in the darkest nights, because a lens that shows it gathers less light. Most of that is the camera sensor's own noise, which an image tube doesn't have.

## Sharpness

An image tube resolves 64 to 72 line pairs per millimetre. Behind the usual 26 mm lens that is as fine as *58 to 65 pixels per degree*. Our screens show 37 at their middle, because they spread 2,560 pixels over 72 degrees, and on a dark night the
camera joins its pixels in fours to gather light, which leaves *21 to 25*. Reading a sign at a distance, the AN/PVS-31A wins by a factor of 1.6 in moonlight, and by *2.3 to 2.8* in the dark, where a tube loses some of its own sharpness too.
That is with the custom lens. The [eyepiece that can be bought](display-optics.md#the-eyepiece-that-can-be-bought), with which the goggle may start, is softer than a tube by itself.

Size trades against sharpness on the same screen. It also trades against light at night, because a longer lens with the same f-number has a wider opening:

| Picture | Pixels per degree | Light from the same thing, at f/1.0 | What it takes |
|---|---|---|---|
| 72 x 50° | *27 to 31*, and *14 to 15* at night | 1 | The 5.1 mm lens |
| **72 x 45°, as planned** | 37, and *21 to 25* at night | *2.7 times* | The 8.45 mm lens |
| 60 x 37° | *45*, and *25 to 30* at night | *4 times* | A lens of about 10 mm and another eyepiece |
| 47 x 30° | *58*, as sharp as the tube, and *31 to 38* at night | *6 times* | One of about 12.5 mm, another eyepiece, and the picture is hardly wider than the tube's |

The first two differ only in the lens, so a night outside can decide between them before any metal is cut (Q-34). Aaron was asked on 2026-12-23 about a narrower one and has not chosen it (Q-78). What helps without giving up width: the
FPGA joins pixels only at night, and keeps all pixels of the camera as long as there is light enough.

## In the dark

A third-generation tube makes a picture from starlight under clouds. Ours is [clean at a quarter moon and grainy in clear starlight](low-light.md#what-to-expect-at-night), and only because the FPGA averages several pictures
([how that looks](picture-path.md#by-starlight)). Under clouds without a moon it sees next to nothing by itself. There the thermal picture stands in, which needs no light at all, and the goggle's own infrared light, which another goggle can see.

How many times as much light a tube makes use of, for the same piece of the scene. At 1 both are level, and below that ours is ahead:

| | | Quarter moon | Clear, no moon | Clouds, no moon |
|---|---|---|---|---|
| **As planned,** behind the 8.45 mm lens | What moves | *2.1 to 2.3* | *4* | *15* |
| | What holds still | *0.7* | *1.1* | *4* |
| **While the head is still,** cameras exposed for two pictures (D-82) | What moves | *2* | *2.6* | *8* |
| | What holds still | not simulated | *0.4* | *1.3* |
| **The same, for four pictures** | What moves | *1.8* | *2* | *5* |
| | What holds still | not simulated | *0.4* | *0.8* |
| **Behind the [5.1 mm lens](low-light.md#the-lens),** which shows the higher picture | What moves | *6* | *11* | *40* |
| | What holds still | *1.9* | *3* | *11* |
| **SiOnyx's camera** with its own 65° lens (D-81) | What moves | *2 to 3* | *2 to 3* | *5 to 10* |
| | What holds still | *0.7 to 0.9* | *0.5 to 1* | *1.3 to 2.7* |

{: .guess }
Worked out in [`night.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/night.py) and [`sensors.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/sensors.py)
from the signal to noise ratio of the tube, [33, which is what they are said to have at least](https://miltechguy.substack.com/p/first-blog-on-substack),
and [how that is measured](https://wydawnictwo.pan.pl/index.php/mms/article/download/1035/848/4096), behind a 26 mm lens at f/1.2.
The method was tried on [what people of the US Air Force could read](https://apps.dtic.mil/sti/pdfs/ADA416335.pdf) through an older goggle, in light from 0.9 to 14 mlx. By it the smallest gap they
saw stood *1.3 to 2.1 times* above the noise in the darkest two, and 2 is what these pages call just visible.

**Two things make the difference.**

- **The noise that our sensor adds each time it is read.** It costs a factor of *1.4* at a quarter moon, *3* in clear starlight and *11* under clouds. A tube has nothing like it.
- **The lens.** Behind 26 mm at f/1.2 *6.6 times* as much light comes together from the same piece of the scene as behind our 8.45 mm at f/1.0, and only a short lens shows 72 degrees on
  this sensor. Of the light that arrives our sensor makes better use, so a factor of *1.3 to 1.6* is left. With the 5.1 mm lens it would be *about 4*.

The second is the price of the wide picture. The first can be brought down. For what holds still the noise reduction already does, because it averages for longer than the eye. The other
ways are in the table:

- **Longer exposures while the head is still.** The camera is read half or a quarter as often, so it adds less noise, and it costs no part. The FPGA fills the pictures between from its memory
  ([how it works, and what it can't do](picture-path.md#longer-exposures-while-the-head-is-still)). It is written and simulated, and has to be tried on the camera (Q-90).
- **A sensor with larger, quieter pixels.** The one that would fit is [SiOnyx's camera with its own 65° lens](low-light.md#the-one-that-comes-with-a-lens). It would halve the sharpness by day.

## Near and far

An AN/PVS-31A shows one distance at a time. Focused far, it is sharp *from 27 m on* by the measure that is used here for ours, a pixel of our night picture, and the wearer turns both its lenses for anything nearer.
Our lens is so much shorter that it is sharp *from 6 m on* and is never turned. For hands and maps a [near lens in a flap](low-light.md#close-work) swings before one camera.

Between *half a metre and 4 m* ours has no answer in full light: there is only the small hole in the other flap, with *a thirtieth* of the light. The infrared light makes up for that, but another goggle can see it.

## The wide one

L3Harris's panoramic goggle, the [GPNVG](https://l3harris.com/sites/default/files/2025-01/cs-ivs-white-phosphor-ground-panoramic-night-vision-gpnvg-spec-sheet.pdf), shows 97 x 40° with four tubes, weighs under 800 g and runs 14 hours. It is wider than ours by 25°, ours is taller by *5 to 10°*,
and ours is *about 360 g* lighter before the eyes. Turning our two cameras and pods *12.5° outwards* would make about 97° too, with both eyes seeing the middle 47°. It would need another housing, but the same lenses, screens and boards. An idea, not a plan.

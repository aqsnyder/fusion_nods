---
title: Calibration
nav_order: 7.6
---

# Calibration
{: .no_toc }

No two goggles come out alike. A camera looks a third of a degree to the side, a screen sits a tenth of a millimetre too low, one lens draws 1 % larger than its twin. Together that is
up to *2 degrees* between your two eyes, where the Army's AN/PVS-5 may have half a degree up and down. So each finished goggle is photographed through its own eyepieces, a program finds out from the
photographs what is off, and the goggle takes it out of its picture (DSP-6, REG-1, D-94).

![A boar and a deer as both eyes see them, before and after. Before, the outline of the heat lies beside the boar, and the right eye sees everything tilted and further to the right. Afterwards all of it fits](assets/img/calibration/before-after.jpg)

*What each eye sees of a made-up goggle. Orange is the heat's outline. The blue lines stand in the same place for both eyes.*

{: .guess }
Tried only on goggles that exist in the computer. Nothing has been built, and how crooked their parts sit is a guess.

1. TOC
{:toc}

## What comes out

Six made-up goggles, each photographed and corrected once. Degrees, root of the mean square over the whole picture:

| | Before | After | At most, anywhere | Good enough |
|---|---|---|---|---|
| Between the eyes, up and down | 0.25 to 1.66 | **0.02 to 0.05** | 0.18 | *0.1* |
| Between the eyes, sideways | 0.28 to 1.21 | **0.03 to 0.07** | 0.21 | *0.15* |
| Heat, from what is warm | 0.36 to 1.31 | **0.04 to 0.07** | 0.20 | *0.1* |
| Battery, mode and cross, between the eyes | 0.45 to 0.87 | **0.01 to 0.06** | 0.07 | *0.05* |
| Things, from where they really are | 0.57 to 1.38 | **0.05 to 0.08** | 0.17 | |

Why that is good enough:

- **Between the eyes** the AN/PVS-5 may have [at most half a degree up and down and 1 degree sideways](https://nightvisionequipmentemittedreflec.emilspec.com/MIL-PRF-49065/page5.html). In [a test with three observers](https://www.academia.edu/76538537/Comprehensive_Guidelines_for_Binocular_Display_Alignment)
  a quarter of a degree up and down was still comfortable.
- **Signs** lie over the picture, and there the eye is stricter: in the same test 0.05° didn't disturb and 0.1° did. One of the six goggles came out at 0.06, because the two small cameras stood a little beside their places in the stand. No photograph shows that.
- **Heat:** 0.1° is a little more than one of the core's pixels.

Both screens come out equally bright as well. In the made-up goggles one was up to 1.4 times as bright as the other.

## What it takes

![The stand from above: two small cameras 64 mm apart, 20 mm behind the eyepieces, and the board 1.3 m before them. The board from the front: 15 by 9 dots, 130 mm from one to the next](assets/img/calibration/stand.svg)

| | Price | |
|---|---|---|
| Two small cameras, Raspberry Pi Camera Module 3 **Wide** | [$45.05 each](https://www.sparkfun.com/raspberry-pi-camera-module-3-wide-angle.html) | They show 102 degrees across, and their focus and exposure stay as set. [Made until 2030 at least](https://raspberrypi.com/products/camera-module-3) |
| Raspberry Pi 5 with 2 GB, card, supply, two 22-to-15-pin cables | [$77.50](https://www.omgubuntu.co.uk/2026/10/raspberry-pi-2gb-costs-how-much-now/amp) and *$30* | It has two camera sockets. [PiShop's kit](https://www.pishop.us/product/raspberry-pi-5-starter-kit-4gb/) with 4 GB holds all of it for $171.45, the one with 2 GB was sold out on 2026-12-31 |
| Insulation board with [aluminium foil on one side](https://www.lowes.com/pd/Johns-Manville-R-6-1-in-x-4-ft-x-8-ft-AP-Foil-Faced-Polyisocyanurate-Foam-Board-Insulation/5013061199), 1 in x 4 x 8 ft | *$25 to 40* | Or [sheet aluminium](https://www.zoro.com/zoro-select-aluminum-sheet-8-ft-l-4-ft-w-ash3003032-48x96/i/G414561583/): $226, flatter, stays warm longer |
| 132 round removable labels of 1.5 in and three of 2.5 in, a can of matt black paint | *$20 to 25* | |
| Polyester film, seven sheets of 0.013 to 0.127 mm | [$36.65](https://www.zoro.com/precision-brand-shim-stock-assortment-5-x-20-pk14-44905/i/G0396654/) | Strips of it [push an eyepiece's lenses to the middle](#first-the-lenses-in-the-middle-of-their-eyepiece) |
| A stand for goggle and cameras | printed | To be drawn when there is a goggle to stand in it |

About *$290* in all. Any other two small cameras do as well that show 100 degrees and hold their focus.

### The board

Cameras tell bare metal from black paint by its brightness, and the thermal core by its warmth: paint shows how warm the board is, metal mirrors the room.

1. Cut it to 1.95 x 1.17 m and rub the foil dull with fine steel wool. Shiny dots would mirror the lamp.
2. Draw a grid of 130 mm and put a label on each crossing, 15 across and 9 down. The three big ones: the middle one, the next to its right and the next above it. A dot may sit 1 mm beside its place.
3. Paint it black, and pull the labels off before the paint is hard.
4. Hang it upright and level, its middle as high as the goggle's lenses, lit evenly.

For the heat it has to be **1 °C warmer than the room, or colder.** Go over it with a hair dryer, as unevenly as you like. In the trial one board was 3 °C warmer here and 20 °C there, one was 1 °C warmer and one 2 °C colder,
and all did as well as the others. At 0.3 °C the program doesn't find the dots any more. Foil is cold again after *half a minute*, sheet metal after *a few minutes*.

### The stand

| | How exact | Why |
|---|---|---|
| The small cameras 64 mm apart | *0.3 mm* | 0.01° in the signs |
| Each behind the middle of its eyepiece | *1 mm* | Up to *0.05°* in the outer parts of the picture, and 0.06° for every dioptre that the eyepiece isn't set to infinity ([ray trace](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/README.md#when-an-eyepiece-is-turned)) |
| The stand level with the board | *half a degree* | That puts 0.03° between your eyes, up and down |
| 1.3 m to the board | *3 mm* | Hardly matters |

These sizes are in [`calibration/board.toml`](https://github.com/aqsnyder/fusion_nods/blob/main/calibration/board.toml). Set the eyepieces 64 mm apart and take the eyecups off.
**Both rings go to infinity:** screw each in as far as it goes, then back by one turn and 13 of the 30 grooves of its grip. The picture then stands as far away as the real things do, and it doesn't matter that a small camera never stands quite behind the middle. Afterwards you can turn them to your eyes, and slide them to the width of your eyes: that [tilts a picture](mechanical.md#do-the-eyepieces-slide) by *one arcminute* as a rule, less than a pixel.

## First: the lenses in the middle of their eyepiece

Turn an eyepiece to make it sharp, and its lenses turn with it. They never sit quite in the middle of what they turn in, so the picture runs on a small circle, for each eye on another one. And a calibration holds only for the place at which both eyepieces stood.
[Worked out](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/README.md#when-an-eyepiece-is-turned) from the sizes on the drawings, for 100,000 goggles:

| Up and down between the eyes, when both eyepieces were turned by | As drawn: half of all goggles, nine in ten | With the lenses pushed to their place |
|---|---|---|
| 1 dioptre, a third of a turn | *0.24, 0.58°* | *0.03, 0.07°* |
| 2 dioptres | *0.28, 0.65°* | *0.03, 0.08°* |
| 3 dioptres, nearly a whole turn | *0.07, 0.17°* | *0.01, 0.02°* |

For goggles in aircraft [the limit is 0.3°](https://inframet.com/Data_sheets/NCER.pdf), for this one 0.1 (DSP-6). What counts is the front pair of lenses, more than ten times as much as the one behind it, and it lies in a bore that is up to 0.18 mm wider than its edge.
Those who mount lenses [do this about it](https://wp.optics.arizona.edu/optomech/wp-content/uploads/sites/53/2016/08/26-Mounting-of-lenses-1.pdf): turn, see how far the picture wanders, push, turn again, and only then glue (D-127).

1. The goggle is together and runs. Only the front pair of each eyepiece, with the glass that lies on it in optical gel, has no silicone round it yet. Three strips of
   [polyester film](https://www.zoro.com/precision-brand-shim-stock-assortment-5-x-20-pk14-44905/i/G0396654/), as thick as just go in, hold it at its rim, a third of the circle from one to the next: *0.05 to 0.09 mm*.
2. Lay the goggle on its front, so that the eyepieces look up, on a thick cloth that covers its lenses. A small camera looks into the eyepiece from above, as in the stand. The setting HEAT ACROSS shows the cross.
3. Screw the eyepiece in as far as it goes and photograph the cross: `left-0.jpg`. Turn it anticlockwise by 6 of the 30 grooves of its grip: `left-6.jpg`, and so on to `left-24.jpg`. Neither goggle nor camera may move meanwhile.
   The small camera's focus stays at 3.3 dioptres (`--lens-position 3.3`), in the middle of what the ring goes through.
4. `python3 calibration/centre.py PHOTOS` says, of the first made-up eyepiece: *left: the lenses sit 0.125 mm off, and the picture moves by up to 0.88°. With the ring as it stands in left-24, push them that far to where an hour hand stands at 4:20, as you look into the eyepiece*.
5. Set the three strips so that one of them lies right across from there. That one gets thicker by so much, the other two thinner by half of it. Then once more from 3, until the program says good:
   0.015 mm or less.
6. Silicone round the glass, between the strips. When it has set, the strips come out, their three places are filled, and the eyepiece is unscrewed again and lies for a week, like
   [everything that is bonded](mechanical.md#glue-sealant-and-grease). No silicone on the plastic lenses themselves: in the heat they grow more than the cell.

In the trial six made-up eyepieces sat *0.04 to 0.14 mm* off. One push, as far and to where the program says, leaves *0.001 to 0.009 mm*. The small camera stood *0.4 to 1.4 mm* beside the eyepiece's middle. For such a camera
the cross doesn't only run on a circle, it also drifts, because the ring moves the picture nearer or further away. The program takes that out, and it notices when two grooves were miscounted.

## How it goes

First comes the thermal core's [own calibration](thermal.md#its-own-calibration-behind-the-window), once, behind its window: it makes the heat even. What follows here puts it in its place.

### Five photographs for each eye

![Four of the photographs for the left eye: the board alone, through the goggle in low light, its heat alone, and the cross with the lenses covered](assets/img/calibration/photographs.jpg)

| | The goggle | Files |
|---|---|---|
| 1 | Not in the stand yet | `left-bare.jpg`, `right-bare.jpg` |
| 2 | In the stand, set to NO HEAT, screens at their darkest | `left-light.jpg`, `right-light.jpg` |
| 3 | THERMAL. The board has to be [a little warmer than the room](#the-board) | `left-heat.jpg`, `right-heat.jpg` |
| 4 | The setting HEAT ACROSS, which shows a cross. A black cloth covers the goggle's lenses | `left-cross.jpg`, `right-cross.jpg` |
| 5 | Out of the stand | `left-after.jpg`, `right-after.jpg` |

HEAT ACROSS and HEAT DOWN have to stand on 0, and the near setting has to be off. Touch neither the small cameras nor their focus from the first photograph to the last: the program notices 0.03 degrees.

On the Raspberry Pi, `shoot bare`, then `shoot light` and so on takes both at the same time ([its manual](https://www.raspberrypi.com/documentation/computers/camera_software.html)). Not tried on a real one yet:

```bash
shoot() {
  for n in 0 1; do
    side=(left right)
    rpicam-still --camera $n -n -t 1000 --lens-position 0.4 --shutter 100000 --gain 1 --awbgains 2,2 -o ${side[n]}-$1.jpg &
  done; wait
}
```

Choose `--shutter` so that the brightest dots don't turn white, the same for both cameras and at least 100000: that is a tenth of a second, six pictures of the screen.
Photographs of half the size do as well, with `--width 2304 --height 1296`: the trial used them for all goggles but one.

### Then the computer

```bash
pip install -r calibration/requirements.txt
python3 calibration/align.py PHOTOS --out aligned.toml                                      # what is off, and what the goggle needs
python3 firmware/tools/calibration.py calibration.bin --goggle firmware/tools/goggle.toml aligned.toml
python3 firmware/build.py                                                                   # the program, which goes in together with it
python3 firmware/tools/update.py make goggle.zip --calibration calibration.bin
python3 firmware/tools/update.py send goggle.zip                                            # through the battery's socket
```

**Then take photographs 2 to 5 once more,** to see what is left. This time tell the program what the goggle has in it: `--goggle firmware/tools/goggle.toml aligned.toml`. It says of the first made-up goggle:

| | First photographs | Second photographs |
|---|---|---|
| Between the eyes, up and down | 0.920° TOO MUCH: 0.1° would be good | 0.025° good |
| Between the eyes, sideways | 0.280° TOO MUCH: 0.15° would be good | 0.024° good |
| Signs, between the eyes | 0.876° TOO MUCH: 0.05° would be good | 0.009° good |
| Left: heat from what is warm | 0.285° TOO MUCH: 0.1° would be good | 0.032° good |
| Right: heat from what is warm | 0.476° TOO MUCH: 0.1° would be good | 0.034° good |

One round was enough for all six, of which four have the [longer lens](low-light.md#the-lens) and two the shorter one, and for a seventh whose data belonged to the other kind of lens, so that things appeared 9 degrees from where they are.
An eighth was the bench, with its [Boson 320 behind a 6.3 mm lens](thermal.md#which-lens-the-stand-in-should-have), which sees 15 of the dots and not 50, and with the [ready-made eyepiece](display-optics.md#the-eyepiece-that-can-be-bought). Its heat still came out within 0.07° of what is warm (rms), 0.24 at most.

### What it refuses

| What went wrong | What the program says |
|---|---|
| The goggle's lens turns the picture round, and nobody turned it back | left-light: the picture is mirrored and upside down. Change turn_columns_round or turn_rows_round in goggle.toml |
| A small camera stands on its head | left-bare: the picture is mirrored and upside down. Turn the small camera round |
| A small camera was knocked by a tenth of a degree | The right small camera has moved by 0.12° between right-bare and right-after. Take all photographs again |
| A hand before the goggle's lens | right-light: the three big dots are not to be found |
| The cross wasn't switched on | left-cross: no cross to be seen |
| Left and right were mixed up | The photographs called left seem to be the right eye's, and the other way round |

It also says how crooked cameras and core sit, how far up and down the picture will reach, and how much of its memory the FPGA needs for that. If the FPGA hasn't got that much, turn a camera straight, or take two lenses that [draw more alike](picture-path.md#which-lens-fits).

### On the bench, with one eye

The prototype has one camera, one eyepiece and the Boson 320. The left photographs alone do for it: things came out within 0.08° of where they are and heat within 0.07° (rms), 0.25 and 0.24 at most.

## What only a real goggle can show

[Q-99](open-questions.md) has the list. Two of its points matter most:

- **Heat far away.** The board stands 1.3 m before the goggle, and from there to the horizon the heat shifts by 1.4 degrees. How much exactly follows from where the lenses look from. If that place is *5 mm* wrong,
  the heat lies up to *0.1 degrees* beside the low light, 30 degrees from the middle. So look at a chimney or a street lamp 100 m away afterwards, and trim with the buttons (REG-2).
- **Blur.** The board is so near that no camera of the goggle sees it sharply. The program takes the middle of each blurred dot, and a real lens may blur it to one side.

## How it works

The housing is sealed and no picture comes out of it but through the eyepieces. That is where the photographs are taken, so lens, camera, screen and eyepiece are measured all at once, as you see them.

The photograph of the board alone tells which direction each place on it stands for. So one through the goggle tells in which direction every dot appears. Where it should appear follows from the sizes of board and stand.
The goggle's old data say which camera pixel was shown in the wrong direction, and that pixel belongs in the right one. From 80 to 110 dots in low light and about 50 in the heat the program works out for each eye:

- how the camera is turned, where it looks, and how its lens draws, in ten numbers for each direction,
- the same for the thermal core,
- how much further out or in the eyepiece shows red and blue than green,
- where cross and signs have to stand, and how much the brighter screen has to be dimmed.

[`gateware/model/tables.py`](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/model/tables.py) turns that into the tables that the FPGA draws with ([Picture path](picture-path.md)).

[`calibration/sim.py`](https://github.com/aqsnyder/fusion_nods/blob/main/calibration/sim.py) makes the goggles for the trial and photographs them, with the FPGA's own way of drawing. Their parts are off by this much, as a standard deviation:

| Part | Off by |
|---|---|
| Low-light cameras and thermal core | 0.3° turned, 0.3° to the side, 0.3° up or down |
| Low-light lenses | 1.5 % from the design, 1 % from each other |
| Screens | 0.1 mm from the middle, 0.3° turned |
| Eyepieces | 0.7 % too large or small |
| Where the goggle's lenses look from | 1.5 mm ahead or back |
| Dots on the board | 1 mm. The board's edges stand 4 mm back |
| The goggle in its stand | 0.9° in each direction, 0.7 mm beside its place |
| The small cameras | 0.3 mm from their place, 0.7 mm beside the eyepiece's middle, 1.1° turned |

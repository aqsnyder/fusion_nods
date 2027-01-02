---
title: Picture path simulation
nav_order: 7.5
---

# Picture path simulation
{: .no_toc }

**The FPGA's picture path is written for both eyes and runs in simulation, at full size and in real time** (2026-12-25), by day and by starlight. The simulated cameras,
thermal core, screens and memory keep the times of the real ones. No FPGA has run it yet. The code, and how to run it:
[`gateware/`](https://github.com/aqsnyder/fusion_nods/tree/main/gateware).

1. TOC
{:toc}

## What it answers

| Question | Answer |
|---|---|
| Do both eyes fit into the Ti180 (Q-15)? | **Yes.** With everything described here they take 66 % of its logic, 80 % of its memory blocks and 53 % of its multipliers, Efinix's six link cores included |
| What does the FPGA add to the delay (LAT-1)? | **0.12 to 0.51 ms** to the low-light picture, 0.31 ms on average, from a pixel's arrival to its departure for the screen. By starlight, with noise reduction, 0.21 to 0.59 ms. Behind the shorter lens it is up to 0.72 ms by day |
| How much darker a night does noise reduction allow (LL-4)? | In clear starlight it is worth **8 times the light**, whether the head is still, turns or walks. [How that looks](#by-starlight). [Longer exposures](#longer-exposures-while-the-head-is-still) make it *18 to 23 times* while the head is still |
| Which low-light lens does it have room for? | **For both that are planned for,** 8.45 and 5.1 mm, each to 5 % of what its data sheet says, and for others from 5 to 8.5 mm that [draw their edge 17 to 26 % shorter](#which-lens-fits). [More](#which-lens-fits) |
| How many camera rows must it hold? | **Up to 83** in any column, where 35 were planned, because camera lens and eyepiece don't bend their rows alike, the eyepiece bends each colour differently, and a crooked camera tilts them. The simulated goggles need 28 to 86 % of the memory set aside for it |
| Is the memory chip in the picture's way? | **No.** Low light and heat both do without it. Only noise reduction uses it. When the simulated memory stops, the picture goes on, only noisier, and it recovers by itself, so the goggle works even if the memory bus gives trouble (Q-58) |
| Does it need an empty memory to start with? | **No.** The FPGA's own memory and the memory chip hold anything at all when the goggle is switched on ([Efinix](https://www.efinixinc.com/docs/an046-reset-guidelines-efinix-fpga-v1.1.pdf)). The simulation begins with random content, and every number is the same as with an empty one |
| Does everything appear where it is? | **Within 0.11 mrad** on average (rms), a quarter of a screen pixel, in all three colours. At the left and right edge, where camera lens and eyepiece bend the picture most, up to *1 mrad* |
| Is the picture right? | It agrees with the exact calculation to *half a brightness step* of 255. No pixel is missing |
| What if the thermal core stops? | Heat goes away and the low-light picture stays, bit for bit (SYS-4) |
| What if the core's picture comes earlier or later than FLIR says? | **The goggle finds out and moves the core's sync** until it comes when it is wanted ([how](thermal.md#when-its-picture-comes), D-103). 0.1 ms too early or too late does no harm at any time |
| What if a camera stops? | Its eye shows the heat alone, and the other eye loses nothing. The same while a camera starts: its first 8 pictures aren't steady yet, so they are not shown (D-99) |
| Do cameras and screens start in the right order? | **Yes.** No line to a camera is ever above the camera's supply, whatever the microcontroller does (D-79). Until the FPGA is loaded, resistors on the camera board see to that (D-105) |

## What the wearer would see

This is what the simulated FPGA sent to the left screen, seen through the eyepiece. The scene is our own drawing: a boar at the fence, a deer
at the edge of a wood, and the dot of a red dot sight in the middle. The simulated goggle is deliberately crooked: each camera is turned by up to
0.4° and points up to 0.2° past its mark, the thermal core is turned by 0.6°, and the tables make up for it.

![The night scene with heat laid over it in amber: boar and deer stand out, and a line of green signs below](assets/img/gateware/view-heat.jpg)

| | |
|---|---|
| ![Only what is hot is coloured](assets/img/gateware/view-highlight.jpg) | ![Only an outline round what is hot](assets/img/gateware/view-outline.jpg) |
| ![Low light alone](assets/img/gateware/view-low-light.jpg) | ![Heat alone](assets/img/gateware/view-heat-only.jpg) |

All five modes of SYS-3 are the same logic with another table, so a sixth costs nothing. The outline, meant for aiming (AIM-3), is *0.9 to 1.0 mrad* wide, at
most 2 are allowed, and leaves the dot of the sight alone. A dot of 3 mrad appears *3.3 to 3.4 mrad* wide.

**The signs** (SYS-6, D-78) stand 18.6° below the middle, out of the way: battery, hours left, mode, the distance for which the heat is lined up when it's near (REG-3), and a warning while the goggle's own infrared light
is on, because others can see it. The pictures show all of them at once. The green cross is there only while the wearer trims the heat over the low light (REG-2). It is not an
aiming mark (AIM-6); that is the white dot of the sight.

On the screens themselves the picture is bent, and each colour a little differently, so that the lens straightens it and brings the colours together:

![Both screens as the FPGA draws them, with coloured rims](assets/img/gateware/screens.jpg)

## By starlight

On a clear night without a moon a pixel of the night picture gets about one electron in a sixtieth of a second, and the camera's own noise is 1.4
([what to expect at night](low-light.md#what-to-expect-at-night)). The scene above is drawn for a brighter night. This is part of it by starlight, 24 x 16°, seen by somebody who walks:

| One picture | With noise reduction |
|---|---|
| ![Hardly more than noise: the edge of the wood and a dark patch where the boar stands](assets/img/gateware/starlight-one.png) | ![The edge of the wood, the fence and the boar can be seen clearly](assets/img/gateware/starlight-clean.png) |

The left one looks worse than it would on the screen, because the eye averages about six pictures by itself. That is worth about 3 times the light, the noise reduction 8 times.

- **It averages up to 16 pictures**, each laid where it belongs now. A head is never still, so the microcontroller works out from the motion sensor how far each of 135 parts of the
  picture has moved since the last one (D-77).
- **What moves by itself leaves no ghost.** Where the new picture differs from the average by more than noise explains, the average starts anew. The boar walks through the picture above.
- **What noise is left is smoothed where there is no detail.** That makes the picture calmer. It can't bring back what the light didn't carry.
- **It adds 0.09 ms**, not a whole picture, because the new picture goes straight through and the average comes to it from the memory chip. This takes 9 of the chip's 79 Gbit/s.

What it can't do:

- Things that move by themselves stay as noisy as in one picture, only smoother.
- The motion sensor feels how the head turns, not that it moves forward. While walking the near ground may blur (Q-88).
- What is the same in every picture doesn't average out, and a warm sensor may have such a pattern. Single bad pixels are on a list (D-80), the rest has to be measured (Q-87).
- It needs the motion sensor's zero, which drifts. When it is off by 1° per second, as its maker allows, the noise is hardly higher, but things that hold still smear over *a quarter of a degree*.

### Longer exposures while the head is still

Under clouds without a moon a pixel gets one electron in five pictures, and the camera adds 1.4 of its own each time it is read. So while the head is still the cameras may expose for the
time of two or four pictures (D-82): all their light, read once. The FPGA doesn't start the cameras meanwhile. It shows the average from the memory chip, moved to where the head has
turned, so the wearer still sees 60 pictures a second. The same place as above under clouds, for a head that sways by 1° a second, after 0.8 seconds:

| One picture at a time | Four pictures at a time |
|---|---|
| ![The outline of the wood in coarse grain; the fence and the boar can only be guessed](assets/img/gateware/clouds-one.png) | ![The outline of the wood, the posts and wires of the fence, and the boar as a dark patch](assets/img/gateware/clouds-four.png) |

| Signal over noise of what holds still | One picture at a time | Two | Four |
|---|---|---|---|
| Clear, no moon: 1 electron in a pixel and picture | *2.9* | *4.1* | *4.6* |
| Clouds, no moon: 0.2 | *0.7* | *1.1* | *1.4* |

- **What it costs.** What moves by itself is renewed 30 or 15 times a second and smears over 33 or 67 ms. The heat isn't touched and stays at 60.
- **When.** As long as the head turns by less than one pixel of the night picture during an exposure: two pictures below *1.4°* a second, four below *0.7°*. The microcontroller
  knows this from the motion sensor and asks for every picture that is to be left out ([firmware](https://github.com/aqsnyder/fusion_nods/blob/main/firmware/README.md)).
- **The cameras can't be left without a start.** When the memory has nothing to show, or after three pictures left out in a row, the FPGA starts them whatever it was asked for.
- **It takes hardly anything of the chip:** *600 logic cells*, no memory. Bit for bit the FPGA does what the exact calculation says, also when the memory fails in the middle of a long exposure.

Whether the IMX585 goes along has to be tried. Sony describes this way of exposing longer in the data sheets of two of its sisters, but not in the IMX585's own (Q-90).

## How it works

```mermaid
flowchart LR
  C[Camera<br/>3840 x up to 2160] --> X[picture cut out of<br/>what the camera sends] --> K[bad pixels, noise<br/>reduction, gain, tone]
  M[(LPDDR4: average of the<br/>last night pictures)] <-.-> K
  K --> R[(newest rows,<br/>up to 83)]
  T[Thermal core<br/>640 x 512] --> A[contrast] --> H[laid over<br/>the camera's pixels] --> R
  R --> L[lens correction<br/>for each colour] --> B[blending] --> F[round field,<br/>signs] --> S[screen<br/>2560 x up to 1760]
  Z[(tables of<br/>this goggle)] -.-> L
  Z -.-> H
  Z -.-> B
```

- **One clock for everything**, 148.5 MHz, twice the cameras' own. A counter in the FPGA starts the cameras, the thermal core and both screens
  in every frame (D-44), so nothing drifts and nothing waits for the next frame.
- **The picture is cut out** of what a camera sends, because it sends more: rows about itself, dark rows and a margin. By Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf)
  the picture begins 49 rows after the start signal. Every camera picture also carries the exposure and the mode it was taken with, and the FPGA keeps them for the microcontroller to read.
- **The lens correction** works out 24 values in every clock for each eye, each from 4 x 4 camera pixels. Where they lie comes from a table with a point
  every 64 pixels, one table for each colour and eye, and straight lines between the points. They are set so that these lines come as near to the real lens as they can. The table also holds everything that is crooked in
  this one goggle, so the alignment of the two eyes (REG-1, DSP-6) costs nothing more. At the left and right edge, where the eyepiece packs the view most densely, a screen pixel steps over up to two camera pixels.
  The FPGA reads 16 of them for eight screen pixels, which is enough up to 1.7. So in the outermost *1.5 to 2.5°* on either side the last of every eight stands up to about one screen pixel off its place.
- **Heat is laid over the camera's pixels before** the lens correction, so both bend together and stay together. The FPGA holds 96 thermal rows for this,
  or 204 of the [smaller core](thermal.md#which-lens-the-stand-in-should-have) on the bench, not a whole picture.
- **Contrast**: the thermal picture is counted as it comes in, and the count sets how the next one is spread over the 255 steps. Every
  temperature between the coldest and the warmest gets at least a share, so a wood that fills half the picture doesn't take all the contrast.
- **At night** the cameras add 2 x 2 pixels (LL-1), and the [noise reduction](#by-starlight) works. The FPGA measures the brightness of each picture, and the
  microcontroller sets the exposure by it. A red dot hardly counts in it (AIM-4).
- **The slow lines** to cameras, screens and thermal core run through the FPGA too: supplies, resets, I2C, the core's serial line, the infrared lights' pulses
  ([more](processing.md#gateware-function-list)).

## What it means for the design

1. **The screens must be drawn slowly,** in step with the cameras, because the FPGA keeps only the newest rows. Behind the [longer lens](low-light.md#the-lens) it draws 1,632 of a screen's 2,560 rows, all
   for which the cameras have something, and leaves 35 empty before the next picture. Behind the shorter one it draws 1,760 and leaves 24 empty. A screen that needs longer pauses shows a little less of the
   height. How full the FPGA's memory gets then, the one for camera rows or the one for thermal rows, whichever is fuller, and how far up and down the picture reaches. Where a degree of blue is named, there would be no
   room otherwise: the round picture's blue light then ends there instead of at 36° (D-149):

   | Empty rows between two pictures, at least | 24 | 48 | 72 | 96 | 144 | 192 |
   |---|---|---|---|---|---|---|
   | 8.45 mm lens | 89 %, 22.7° | 89 %, 22.7° | 97 %, 22.7°, blue to 35° | 94 %, 22.4°, blue to 35.5° | 93 %, 21.7°, blue to 35.5° | 99 %, 20.9° |
   | 5.1 mm lens | 86 %, 24.9° | 86 %, 24.5° | 72 %, 24.2° | 72 %, 23.8° | 67 %, 23.1° | 67 %, 22.4° |

   There is no room for a screen that insists on drawing all its 2,560 rows. Whether this one goes along has to be the first thing tried on it (Q-86).

2. **The cameras must sit straight, to 1°,** because one that is turned makes every screen row run over more camera rows. This is with both turned by as much, one to either side:

   | Each camera turned by | 0° | 0.5° | 1° | 1.5° | 2° | 2.5° |
   |---|---|---|---|---|---|---|
   | 8.45 mm lens | 78 %, 22.7° | 92 %, 22.7° | 98 %, 22.7°, blue to 35.5° | no | no | no |
   | 5.1 mm lens | 83 %, 25.0° | 85 %, 25.0° | 89 %, 25.0° | 92 %, 25.0° | 82 %, 24.2° | 88 %, 24.1° |

   Pointing too low or to one side by 1° costs hardly anything, nor does it when one camera points 1° lower than the other, though behind the shorter lens the memory is 95 % full then. A dowel pin 14 mm from the lens's axis keeps each camera
   from turning. With the sensor's place on its board, *about half a degree* is left, *0.7°* at worst, to be measured on every camera on the bench.
3. **Board A gets a 27 MHz clock** instead of 25 (D-74). The FPGA's clock generator can't make 148.5 MHz from 25 MHz in one step.
4. **All first rows must be the upper ones**, because without a whole picture in store the FPGA can't turn one upside down. The screens stand on their heads and are
   set to draw from the other end ([board D](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md)), the cameras can be read from either end, and
   the thermal core stands upright in the model, with its connector above the middle as its data sheet asks.
5. **Heat is *8 to 10 ms* old, not 7 to 8.** The core sends a pixel about 8 ms after it has read it, by its data sheet: 6 ms of its own, and 88 empty rows
   before the first of the picture. The FPGA adds 0.6 to 1.0 ms, depending on the row, and up to 2.0 behind the shorter lens. 0.1 ms of that is what a late picture has to spare. LAT-2 asks for less than 20.
6. **A dark rim** stays above and below: *0.2 to 0.4°* behind the longer lens, where the cameras' pictures end 22.6 to 22.9° from the middle and the screens' rows at 23.1°. Behind the shorter one it is *0.4 to 1.3°*.
7. **The eyepiece fills the memory too.** It bends its colours unequally: at the picture's edge blue light of the same direction stands 25 pixels nearer to the middle of the screen than red. So the three colours of one screen row come from different camera rows. Without that the planned
   goggle would need 68 % of the memory for camera rows instead of 89. The chip has no room for a larger one: half as much again would take its last memory block. So where a goggle is more crooked than planned, its blue light ends
   half a degree to 1.5° earlier, and the outermost rim of the picture is yellowish there. The program that makes a goggle's tables decides it, and the planned goggles don't need it (D-149).

## Which lens fits

**Both that are planned for, and every other one from 5 to 8.5 mm that draws its edge 17 to 26 % shorter** than a lens that keeps lines straight. The FPGA keeps only the newest rows, so the cameras have to go down the view as fast as the screens draw it. Hardly a lens makes them do that by
itself:

- **One that draws small** puts more of the view into each row, and the cameras would run ahead. So they read fewer rows, and take the whole time of a picture for them (D-93): 1,504 of their 2,160 behind the
  5.1 mm lens.
- **One that draws large** shows less of the view in height than the screens could. If the screens drew the dark rows above and below as well, they would have less time for the others, and it would be them that run ahead. So they
  leave them out and pause for longer (D-98): behind the 8.45 mm lens they draw 1,632 rows of 1,760.

How many it is follows from the lenses as they were [measured in the goggle](calibration.md). How full the FPGA's memory gets with that, in a goggle as crooked as the one above, and how far up and down its picture
reaches:

| The lens draws, against its data sheet, | -5 % | -2.5 % | as large | +2.5 % | +5 % |
|---|---|---|---|---|---|
| 8.45 mm | 85 %, 24.1° | 87 %, 23.4° | 89 %, 22.7° | 91 %, 22.1° | 91 %, 21.5° |
| 5.1 mm | 80 %, 24.6° | 83 %, 24.8° | 86 %, 24.9° | 90 %, 25.0° | 78 %, 24.5° |

Behind [the eyepiece that can be bought](display-optics.md#the-eyepiece-that-can-be-bought), which draws the picture *15 %* smaller on the screen, both fit as well. There the shorter lens needs both cures at once, because the memory for the heat gets full before that for the low light:

| The lens draws, against its data sheet, | -5 % | -2.5 % | as large | +2.5 % | +5 % |
|---|---|---|---|---|---|
| 8.45 mm | 60 %, 24.1° | 59 %, 23.4° | 61 %, 22.7° | 63 %, 22.1° | 64 %, 21.5° |
| 5.1 mm | 95 %, 25.5° | 98 %, 25.7° | 100 %, 25.8° | 90 %, 25.2° | 92 %, 25.3° |

The two lenses must also be alike, because both cameras read the same rows and both screens draw them at the same pace:

| One lens draws larger than the other by | 0 % | 1 % | 2 % | 3 % | 4 % | 5 % | 6 % | 7 % | 8 % |
|---|---|---|---|---|---|---|---|---|---|
| 8.45 mm | 89 %, 22.7° | 93 %, 22.7° | 97 %, 22.7°, blue to 35.5° | 100 %, 22.7°, blue to 34.5° | no | no | no | no | no |
| 5.1 mm | 86 %, 24.9° | 86 %, 24.9° | 86 %, 24.9° | 75 %, 24.2° | 77 %, 24.2° | 80 %, 24.2° | 81 %, 24.2° | 84 %, 24.1° | 86 %, 24.1° |

- **What to buy by** (Q-34): three of a kind, and use the two that draw most alike. For the 8.45 mm lens that has to be within 3 %, for the 5.1 mm lens within 8 %. Three longer ones hold such a pair *94 times in
  100*, even if they use up their maker's 5 % either way evenly.
- **If they don't,** each screen could get rows and a pace of its own. That is a small change of the FPGA's code and the firmware, which isn't made.
- **Tried in full** with a second goggle, whose lenses are of 5.1 mm and not quite alike: its cameras read 1,456 rows, and the picture agrees with the exact calculation as well as the first one's. And with the bench's: the same lenses, a small thermal core, and the eyepiece that can be bought.
- **What our own camera still has to show** is that it reads only some of its rows. [ZWO's camera](https://i.zwoastro.com/wp-content/uploads/2024/04/4543d17bc808768dd169040aa22ce839.pdf) with the same sensor does it, down to 240 of them, and a [public driver](https://github.com/will127534/imx585-v4l2-driver) says how the sensor
  is told (Q-98). Only the shorter lens needs it.

If neither lens is any good, others can take their place. "Shorter" is against a lens that keeps lines straight, 36° from the middle: 22 % for the 8.45 mm lens and 17 % for the 5.1 mm one.

| Focal length | Edge drawn 5 % shorter | 8 % | 11 % | 14 % | 17 % | 20 % | 23 % | 26 % |
|---|---|---|---|---|---|---|---|---|
| 5 mm | no | 82 %, 20.4° | 71 %, 23.1° | 90 %, 25.0° | 80 %, 24.6° | 86 %, 24.9° | 84 %, 24.6° | 67 %, 22.7° |
| 5.5 mm | no | 90 %, 20.9°, blue to 34.5° | 83 %, 23.2° | 88 %, 24.9° | 79 %, 24.6° | 86 %, 24.9° | 84 %, 24.6° | 70 %, 23.3° |
| 6 mm | no | no | 97 %, 23.2° | 86 %, 25.0° | 77 %, 24.8° | 71 %, 24.3° | 94 %, 24.7° | 71 %, 23.5° |
| 6.5 mm | no | no | 99 %, 23.4°, blue to 34.5° | 94 %, 24.9° | 76 %, 24.8° | 71 %, 24.5° | 72 %, 24.2° | 79 %, 23.9° |
| 7 mm | no | no | no | 99 %, 24.9°, blue to 35.5° | 80 %, 24.8° | 71 %, 24.5° | 78 %, 24.3° | 93 %, 24.0° |
| 7.5 mm | no | no | no | no | 94 %, 24.4° | 79 %, 24.7° | 91 %, 24.4° | 83 %, 23.5° |
| 8 mm | no | no | no | no | 92 %, 22.8° | 57 %, 23.1° | 63 %, 23.4° | 96 %, 23.7° |
| 8.5 mm | no | no | no | no | 95 %, 21.4° | 60 %, 21.7° | 70 %, 21.9° | 100 %, 22.2° |
| 9 mm | no | no | no | no | 93 %, 20.2° | 69 %, 20.4° | 74 %, 20.6° | no |

## What it can't show yet

- **Whether the logic is fast enough on the chip.** At most *8 logic cells* stand one behind the other between two registers, in 6.7 ns. Only Efinix's Efinity
  can lay it out and say how much time is left. The tool is [free after registering](https://www.efinixinc.com/products-efinity.html).
- **The links and the memory chip.** The simulation begins where the camera's receiver hands over what the camera sent, ends before the screen's transmitter, and has a simple memory in place of the LPDDR4 and its
  controller, with pauses like the real one's. The links are Efinix's own cores,
  counted with the numbers from their guides ([receiver](https://www.efinixinc.com/docs/mipi-2-5g-csi2-rx-core-ug-v1.0.pdf),
  [transmitter](https://www.efinixinc.com/docs/mipi-2-5g-dsi-tx-core-ug-v1.0.pdf)).
- **Real sensors.** Their noise and their timing are made up from data sheets. The simulated cameras send row for row what the IMX585's own [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf) shows. How long a row
  lasts comes from a [public Linux driver](https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com).
- **The night itself.** The simulated scene is far away and holds still, but for the boar. Trees in the wind, rain and the ground under one's feet are left for the first camera on a helmet.

The full numbers: [simulation](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/simulation.json),
[size](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/size.json), [registers](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/registers.md).

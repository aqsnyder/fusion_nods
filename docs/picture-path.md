---
title: Picture path simulation
nav_order: 7.5
---

# Picture path simulation
{: .no_toc }

**The FPGA's picture path is written for both eyes and runs in simulation, at full size and in real time** (2026-12-24), by day and by starlight. The simulated cameras,
thermal core, screens and memory keep the times of the real ones. No FPGA has run it yet. The code, and how to run it:
[`gateware/`](https://github.com/aqsnyder/fusion_nods/tree/main/gateware).

1. TOC
{:toc}

## What it answers

| Question | Answer |
|---|---|
| Do both eyes fit into the Ti180 (Q-15)? | **Yes.** With everything described here they take 65 % of its logic, 80 % of its memory blocks and 53 % of its multipliers, Efinix's six link cores included |
| What does the FPGA add to the delay (LAT-1)? | **0.10 to 0.56 ms** to the low-light picture, 0.33 ms on average, from a pixel's arrival to its departure for the screen. By starlight, with noise reduction, 0.19 to 0.65 ms |
| How much darker a night does noise reduction allow (LL-4)? | In clear starlight it is worth **8 times the light**, whether the head is still, turns or walks. [How that looks](#by-starlight). [Longer exposures](#longer-exposures-while-the-head-is-still) make it *18 to 23 times* while the head is still |
| Which low-light lens does it have room for? | One of **5 to 7.3 mm that bends the picture's edge inwards by 8 to 25 %**, because the cameras read only the rows that are shown. [More](#which-lens-fits) |
| How many camera rows must it hold? | **Up to 90**, where 35 were planned, because the lens bends one screen row over up to 44 camera rows and the screen is drawn slower than the camera is read |
| Is the memory chip in the picture's way? | **No.** Low light and heat both do without it. Only noise reduction uses it. When the simulated memory stops, the picture goes on, only noisier, and it recovers by itself, so the goggle works even if the memory bus gives trouble (Q-58) |
| Does everything appear where it is? | **Within 0.4 mrad**, less than one screen pixel, in all three colours up to the edge |
| Is the picture right? | It agrees with the exact calculation to *half a brightness step* of 255. No pixel is missing |
| What if the thermal core stops? | Heat goes away and the low-light picture stays, bit for bit (SYS-4) |
| Do cameras and screens start in the right order? | **Yes.** No line to a camera is ever above the camera's supply, whatever the microcontroller does (D-79) |

## What the wearer would see

This is what the simulated FPGA sent to the left screen, seen through the eyepiece. The scene is our own drawing: a boar at the fence, a deer
at the edge of a wood, and the dot of a red dot sight in the middle. The simulated goggle is deliberately crooked: each camera is turned by up to
0.4° and points up to 0.2° past its mark, the thermal core is turned by 0.6°, and the tables make up for it.

![The night scene with heat laid over it in amber: boar and deer stand out, and a line of green signs below](assets/img/gateware/view-heat.jpg)

| | |
|---|---|
| ![Only what is hot is coloured](assets/img/gateware/view-highlight.jpg) | ![Only an outline round what is hot](assets/img/gateware/view-outline.jpg) |
| ![Low light alone](assets/img/gateware/view-low-light.jpg) | ![Heat alone](assets/img/gateware/view-heat-only.jpg) |

All five modes of SYS-3 are the same logic with another table, so a sixth costs nothing. The outline, meant for aiming (AIM-3), is *1.0 mrad* wide, at
most 2 are allowed, and leaves the dot of the sight alone. A dot of 3 mrad appears *3.2 to 3.5 mrad* wide.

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

Whether the IMX585 goes along has to be tried. Sony describes this way of exposing longer in the data sheets of two of its sisters (Q-90).

## How it works

```mermaid
flowchart LR
  C[Camera<br/>3840 x up to 2160] --> K[bad pixels, noise<br/>reduction, gain, tone]
  M[(LPDDR4: average of the<br/>last night pictures)] <-.-> K
  K --> R[(newest rows,<br/>up to 90)]
  T[Thermal core<br/>640 x 512] --> A[contrast] --> H[laid over<br/>the camera's pixels] --> R
  R --> L[lens correction<br/>for each colour] --> B[blending] --> F[round field,<br/>signs] --> S[screen<br/>2560 x 1760]
  Z[(tables of<br/>this goggle)] -.-> L
  Z -.-> H
  Z -.-> B
```

- **One clock for everything**, 148.5 MHz, twice the cameras' own. A counter in the FPGA starts the cameras, the thermal core and both screens
  in every frame (D-44), so nothing drifts and nothing waits for the next frame.
- **The lens correction** works out 24 values in every clock for each eye, each from 4 x 4 camera pixels. Where they lie comes from a table with a point
  every 64 pixels, one table for each colour and eye. It also holds everything that is crooked in this one goggle, so the alignment of
  the two eyes (REG-1, DSP-6) costs nothing more.
- **Heat is laid over the camera's pixels before** the lens correction, so both bend together and stay together. The FPGA holds 96 thermal rows for this,
  not a whole picture.
- **Contrast**: the thermal picture is counted as it comes in, and the count sets how the next one is spread over the 255 steps. Every
  temperature between the coldest and the warmest gets at least a share, so a wood that fills half the picture doesn't take all the contrast.
- **At night** the cameras add 2 x 2 pixels (LL-1), and the [noise reduction](#by-starlight) works. The FPGA measures the brightness of each picture, and the
  microcontroller sets the exposure by it. A red dot hardly counts in it (AIM-4).
- **The slow lines** to cameras, screens and thermal core run through the FPGA too: supplies, resets, I2C, the core's serial line, the infrared lights' pulses
  ([more](processing.md#gateware-function-list)).

## What it means for the design

1. **The screens must be drawn slowly.** 1,760 rows of the screen are seen. Drawn within 1,784 row times of a frame they need up to 73 camera rows,
   and the FPGA has room for them. A screen that needs longer pauses between its pictures needs more rows, and one that insists on drawing
   all its 2,560 rows would need 724 of them, for which there is no room. Whether the screen does this has to be the first thing tried on it (Q-86).

   | Row times in a frame, 1,760 of them seen | Camera rows held at most | Memory for them used | A camera may be turned by |
   |---|---|---|---|
   | 1,768 | 59 | 67 % | 1.4° |
   | 1,776 | 64 | 69 % | 1.2° |
   | **1,784** | **73** | **76 %** | **0.9°** |
   | 1,792 | 82 | 83 % | 0.7° |
   | 1,800 | 91 | 91 % | 0.3° |

2. **The cameras must sit straight, to 0.9°.** A camera that is turned makes every screen row run over more camera rows. The crooked goggle of the
   simulation needs 89. Pointing too high, too low or to one side by 1° costs almost nothing. A dowel pin 14 mm from the lens's axis keeps each camera
   from turning. With the sensor's place on its board, *about half a degree* is left, to be measured on every camera on the bench.
3. **Board A gets a 27 MHz clock** instead of 25 (D-74). The FPGA's clock generator can't make 148.5 MHz from 25 MHz in one step.
4. **All first rows must be the upper ones**, because without a whole picture in store the FPGA can't turn one upside down. The screens stand on their heads and are
   set to draw from the other end ([board D](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md)), the cameras can be read from either end, and
   the thermal core stands upright in the model, with its connector above the middle as its data sheet asks.
5. **Heat is *8 to 10 ms* old, not 7 to 8.** The core sends a pixel about 8 ms after it has read it, by its data sheet: 6 ms of its own, and 88 empty rows
   before the first of the picture. The FPGA adds 0.5 to 1.9 ms, depending on the row. LAT-2 asks for less than 20.
6. **A dark rim of about half a degree** stays above and below: the camera's picture ends at 24.5°, the screen at 25.

## Which lens fits

**Until 2026-12-24 there was room for one lens only.** It had to draw 44 camera pixels to every degree, by at most 3 % less or 1 % more. Real lenses differ by 5 %, and what the maker of ours
says about it doesn't fit together: it is a 6 mm lens by its focal length, and one of 7.3 mm by its [angles](https://www.tesoooptical.com/products/starlight-lens/).

The FPGA keeps only the newest rows, so the cameras have to go down the view as fast as the screens draw it. A lens that draws smaller puts more of the view into each row, and then
the cameras run ahead. **Now they read only as many rows as the screens show, and take the whole time of a picture for them** (D-93). How many rows that is follows from the lens
as it was [measured in the goggle](calibration.md). The share of the FPGA's memory for camera rows that this takes in a goggle as crooked as the one above, and in brackets the rows that are read:

| Focal length | Edge drawn 5 % shorter | 8 % | 11 % | 13.5 % | 16 % | 19 % | 22 % | 25 % |
|---|---|---|---|---|---|---|---|---|
| 5 mm | 85 % (1552) | 74 % (1504) | 77 % (1504) | 67 % (1456) | 71 % (1456) | 76 % (1456) | 72 % (1408) | 96 % (1408) |
| 5.5 mm | no | 86 % (1696) | 75 % (1648) | 66 % (1600) | 70 % (1600) | 61 % (1552) | 81 % (1552) | 80 % (1504) |
| 6 mm | no | 93 % (1856) | 73 % (1808) | 65 % (1760) | 69 % (1760) | 60 % (1696) | 94 % (1696) | 94 % (1648) |
| 6.5 mm | no | no | 84 % (1952) | 71 % (1904) | 61 % (1856) | 61 % (1856) | 69 % (1808) | no |
| 7 mm | no | no | no | 82 % (2096) | 67 % (2048) | 69 % (2000) | 82 % (1952) | no |
| 7.3 mm | no | no | no | 84 % (2160) | 66 % (2096) | 52 % (2048) | 96 % (2048) | no |

"Shorter" is against a lens that keeps lines straight, 36° from the middle. Wide lenses of this kind do that by themselves: a [5.1 mm one](https://aico-lens.com/product/f1-0-m16-mount-super-starlight-cctv-lens-acof10093/)
by 27 % at its own edge, 48° out. 13.5 % is a lens that gives every degree the same width.

The two lenses must also be alike, because both cameras read the same number of rows:

| One lens draws larger than the other by | 0 % | 1 % | 2 % | 3 % | 4 % | 5 % | 6 % |
|---|---|---|---|---|---|---|---|
| 6 mm, 13.5 % shorter | 65 % | 65 % | 70 % | 76 % | 85 % | 93 % | no |
| 7.3 mm, 13.5 % shorter | 84 % | 88 % | 98 % | no | no | no | no |

- **What to buy by** (Q-34): 5 to 7.3 mm, 8 to 25 % shorter at 36°, and out of a few samples the two that draw most alike: within 5 % for 6 mm, within 2 % for 7.3 mm.
- **Tried in full** with a second goggle, whose lenses are of 6 mm and not quite alike: its cameras read 1,808 rows, and the picture agrees with the exact calculation as well as the first one's.
- **What the lens decides besides.** With 6 mm the middle of the view gets 36 camera pixels per degree, about as many as the screen shows, and with 7.3 mm 44. At the same f/1.0 the longer one
  also gathers half as much light again from the same thing.
- **Not tried:** Sony's [flyer](https://www.framos.com/wp-content/uploads/IMX585-AAMJ1_Flyer.pdf) says that the sensor can read a window of its rows, but its registers for that are only known from
  [its sister IMX678](https://kernelsources.org/source/xref/linux/drivers/media/i2c/imx678.c) (Q-98).

## What it can't show yet

- **Whether the logic is fast enough on the chip.** At most *8 logic cells* stand one behind the other between two registers, in 6.7 ns. Only Efinix's Efinity
  can lay it out and say how much time is left. The tool is [free after registering](https://www.efinixinc.com/products-efinity.html).
- **The links and the memory chip.** The simulation begins behind the camera's receiver, ends before the screen's transmitter, and has a simple memory in place of the LPDDR4 and its
  controller, with pauses like the real one's. The links are Efinix's own cores,
  counted with the numbers from their guides ([receiver](https://www.efinixinc.com/docs/mipi-2-5g-csi2-rx-core-ug-v1.0.pdf),
  [transmitter](https://www.efinixinc.com/docs/mipi-2-5g-dsi-tx-core-ug-v1.0.pdf)).
- **Real sensors.** Their noise and their timing are made up from data sheets. The IMX585's own needs an agreement with Sony; its row times come from
  a [public Linux driver](https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com).
- **The night itself.** The simulated scene is far away and holds still, but for the boar. Trees in the wind, rain and the ground under one's feet are left for the first camera on a helmet.

The full numbers: [simulation](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/simulation.json),
[size](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/size.json), [registers](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/registers.md).

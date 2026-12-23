---
title: Picture path simulation
nav_order: 7.5
---

# Picture path simulation
{: .no_toc }

**The FPGA's picture path is written for both eyes and runs in simulation, at full size and in real time** (2026-12-23). The simulated cameras,
thermal core and screens keep the times of the real ones. Noise reduction and symbols are still missing, and no FPGA has run it yet. The code, and how to run it:
[`gateware/`](https://github.com/aqsnyder/fusion_nods/tree/main/gateware).

1. TOC
{:toc}

## What it answers

| Question | Answer |
|---|---|
| Do both eyes fit into the Ti180 (Q-15)? | **Yes.** They take 55 % of its logic, 69 % of its memory blocks and 50 % of its multipliers, Efinix's six link cores included |
| What does the FPGA add to the delay (LAT-1)? | **0.10 to 0.56 ms** to the low-light picture, 0.33 ms on average, from a pixel's arrival to its departure for the screen |
| How many camera rows must it hold? | **Up to 90**, where 35 were planned, because the lens bends one screen row over up to 44 camera rows and the screen is drawn slower than the camera is read |
| Is the memory chip in the picture's way? | **No.** Low light and heat both do without it. Only noise reduction will use it, so the goggle shows its picture even if the memory bus gives trouble (Q-58) |
| Does everything appear where it is? | **Within 0.4 mrad**, less than one screen pixel, in all three colours up to the edge |
| Is the picture right? | It agrees with the exact calculation to *half a brightness step* of 255. No pixel is missing |
| What if the thermal core stops? | Heat goes away and the low-light picture stays, bit for bit (SYS-4) |

## What the wearer would see

This is what the simulated FPGA sent to the left screen, seen through the eyepiece. The scene is our own drawing: a boar at the fence, a deer
at the edge of a wood, and the dot of a red dot sight in the middle. The simulated goggle is deliberately crooked: each camera is turned by up to
0.4° and points up to 0.2° past its mark, the thermal core is turned by 0.6°, and the tables make up for it.

![The night scene with heat laid over it in amber: boar and deer stand out](assets/img/gateware/view-heat.png)

| | |
|---|---|
| ![Only what is hot is coloured](assets/img/gateware/view-highlight.png) | ![Only an outline round what is hot](assets/img/gateware/view-outline.png) |
| ![Low light alone](assets/img/gateware/view-low-light.png) | ![Heat alone](assets/img/gateware/view-heat-only.png) |

All five modes of SYS-3 are the same logic with another table, so a sixth costs nothing. The outline, meant for aiming (AIM-3), is *1.0 mrad* wide, at
most 2 are allowed, and leaves the dot of the sight alone. A dot of 3 mrad appears *3.2 to 3.5 mrad* wide.

On the screens themselves the picture is bent, and each colour a little differently, so that the lens straightens it and brings the colours together:

![Both screens as the FPGA draws them, with coloured rims](assets/img/gateware/screens.png)

## How it works

```mermaid
flowchart LR
  C[Camera<br/>3840 x 2160] --> K[black level, hot pixels,<br/>night filter, gain, tone]
  K --> R[(newest rows,<br/>up to 90)]
  T[Thermal core<br/>640 x 512] --> A[contrast] --> H[laid over<br/>the camera's pixels] --> R
  R --> L[lens correction<br/>for each colour] --> B[blending] --> F[round field] --> S[screen<br/>2560 x 1760]
  Z[(tables of<br/>this goggle)] -.-> L
  Z -.-> H
  Z -.-> B
```

- **One clock for everything**, 148.5 MHz, twice the cameras' own. A counter in the FPGA starts the cameras, the thermal core and both screens
  in every frame (D-44), so nothing drifts and nothing waits for the next frame.
- **The lens correction** works out 24 values in every clock for each eye, each from 4 x 4 camera pixels. Where they lie comes from a table with a point
  every 64 pixels, one table for each colour and eye. It also holds everything that is crooked in this one goggle, so the alignment of
  the two eyes (REG-1, DSP-6) costs nothing more.
- **Heat is laid over the camera's pixels before** the lens correction, so both bend together and stay together. The FPGA holds 64 thermal rows for this,
  not a whole picture.
- **Contrast**: the thermal picture is counted as it comes in, and the count sets how the next one is spread over the 255 steps. Every
  temperature between the coldest and the warmest gets at least a share, so a wood that fills half the picture doesn't take all the contrast.
- **At night** the cameras add 2 x 2 pixels, and a filter in the FPGA smooths over 3 x 3 (LL-1). The FPGA measures the brightness of each picture, and the
  microcontroller sets the exposure by it. A red dot hardly counts in it (AIM-4).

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
   before the first of the picture. The FPGA adds 0.4 to 1.9 ms, depending on the row. LAT-2 asks for less than 20.
6. **A dark rim of about half a degree** stays above and below: the camera's picture ends at 24.5°, the screen at 25.

## What it can't show yet

- **Whether the logic is fast enough on the chip.** At most *8 logic cells* stand one behind the other between two registers, in 6.7 ns. Only Efinix's Efinity
  can lay it out and say how much time is left. The tool is [free after registering](https://www.efinixinc.com/products-efinity.html).
- **The links.** The simulation begins behind the camera's receiver and ends before the screen's transmitter. Both are Efinix's own cores,
  counted with the numbers from their guides ([receiver](https://www.efinixinc.com/docs/mipi-2-5g-csi2-rx-core-ug-v1.0.pdf),
  [transmitter](https://www.efinixinc.com/docs/mipi-2-5g-dsi-tx-core-ug-v1.0.pdf)).
- **Real sensors.** Their noise and their timing are made up from data sheets. The IMX585's own needs an agreement with Sony; its row times come from
  a [public Linux driver](https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com).
- **What isn't written yet:** noise reduction over several pictures (LL-4), a map of bad pixels, the symbols for battery and mode (SYS-6), and the slow control lines
  that run through the FPGA to cameras, screens, core and lights. None of them stands in the picture's way. What they take of the chip is not counted yet.

The full numbers: [simulation](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/simulation.json),
[size](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/size.json), [registers](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/registers.md).

---
title: Display and optics
nav_order: 6
---

# Display, eyepiece and registration

The working page for what the eye sees. Reasoning is in sections 2.1, 5 and 8 of the
[study](01-architecture-study.md). Requirements: SYS-2, DSP-1 to DSP-7, REG-1 to REG-4.

## The optical chain per eye

| Item | Value |
|---|---|
| Display | Sony ECX335S (ECX335SN-6), 0.71", 1920x1080, 60 Hz, 3000 cd/m2 peak, 1.3 g |
| Window used | Centre 1440x1080, 11.85 x 8.99 mm, 14.9 mm diagonal |
| Field of view | 40 x 31 degrees |
| Angular resolution | 36 px/degree, 1.7 arcmin per pixel, about 20/33 |
| Eyepiece focal length | 17.0 mm for exactly 1.00x with a 12 mm objective (16-18 mm acceptable) |
| Display link | LVDS, dual port (odd and even pixels): 8 data and 2 clock pairs, 148.5 MHz pixel clock, 520 Mbit/s per pair |
| Display rails | 1.8 V and 10 V, sequenced (datasheet section 7; the earlier 3.3 V is not a panel rail) |

Magnification is set by the ratio of eyepiece to objective focal length times the ratio of binned sensor pixel
(5.8 um) to display pixel (8.23 um).

{: .guess }
The link format is from the ECX335SN-6 datasheet (section 8.3, read 2026-12-22); the rate per pair is worked out
from it. The two clocks must arrive within 500 ps of each other, so route both ports as one matched group. The
power sequence is in section 9 of the same datasheet (Q-6). At night the panel runs at a few cd/m2. False colour, brightness and overlay colour are lookup
tables in the FPGA.

## Board D

One per eye. Four layers, rigid-flex or rigid with an FFC. Holds the OLED FPC connector, the 10 V boost and the
sequencing, and the LVDS input. The 10 V boost is one of the two converters whose hot loop matters most. The
KiCad project will be `hw/display-board/`.

The panel is 21.44 x 15.62 x 1.48 mm. Its 81-way, 0.2 mm pitch tail leaves the top edge, folds down behind the
panel and reaches about 18 mm, so the connector is on the eye side of board D. The active area sits 0.65 mm below the
panel's centre: centre the active area, not the panel, on the optical axis.

## Eyepiece: ray-trace results (2026-12-22)

Four lenses were designed, traced in Optiland, and traced again in RayOptics; the two agree to 0.0004 um. The scripts,
prescriptions and full numbers are in
[mechanical/optics](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/optics).

![Cross-sections of three eyepieces at one scale, with rays from the eye to the screen](assets/img/optics-layout.png)

A **pancake lens** folds the light: it crosses the lens, bounces off a half mirror, bounces off a polariser film and crosses
again. The mirror does most of the bending, which adds no colour error, and the path fits in a third to two thirds of the depth.

| | Tube eyepiece | Pancake like those on sale | Custom pancake |
|---|---|---|---|
| Screen | ECX335S, 15.8 mm wide | 1.03", 18.4 mm square | 1.03", 18.4 mm square |
| View the lens can show | 50 degrees | 90 degrees | 72 degrees |
| Eye relief | 22 mm | 12 mm | 20 mm |
| Lens to screen | 29 mm | 10 mm | 19 mm |
| Lens mass per eye | 30 g | 6 g | 15 g |
| Blur at the centre, 10 and 20 degrees out | 1.5, 1.6, 2.3 pixels | 0.6, 0.7, 1.0 pixels | 0.2, 0.8, 0.8 pixels |
| Pixels per degree at the centre | 37 | 31 | 37 |
| Half the light still arrives with the eye straight ahead out to | 59 degrees | 93 degrees | 76 degrees |

The middle column is a stand-in: my own design to the sellers' published figures, because they do not publish the prescription.

![Where the rays from one point land, for each lens and view angle](assets/img/optics-spots.png)

![Blur against view angle, with the eye still and with the eye turned](assets/img/optics-sharpness.png)

What it shows:

- **The tube eyepiece is limited by colour.** At 20 degrees the green light alone spreads over more than four pixels. More glass
  would fix part of it, at more than 30 g per eye.
- **The custom pancake is sharp to the pixel out to about 22 degrees either side**, and is still usable at 36. It is the best of
  the four.
- **Looking around works to about 18 degrees.** When the eye turns further, its pupil leaves the sharp zone in every design here,
  so beyond that you turn your head, as with any night vision goggle.
- **The custom pancake can be made.** Out of 400 paper builds with ordinary machining (0.05 mm off centre, 0.1 degree tilt), nine
  in ten stay at or under 1.0 pixel at 20 degrees.
- **The bought module can sit further away.** At 20 mm instead of 12 mm the stand-in still shows about 75 degrees, but is only sharp
  within about 18 degrees of the centre.

{: .guess }
Not in the ray trace: ghost images of bright lamps, which every pancake lens has to some degree; the flatness of the polariser
film, which must be about 0.3 arcminutes; and what a custom pancake costs. No quote has been asked for.

## Which layout (Q-33)

![What each layout shows, in degrees](assets/img/optics-coverage.png)

The camera lens sets how much is seen, the eyepiece how much can be shown. The Kowa lenses fill an 11 mm circle on the sensor, which
cuts the corners of the wide pictures.

| | Tubes today | Tubes, whole sensor | Wide pancake goggle |
|---|---|---|---|
| Low-light picture | 38 x 30 degrees | 49 x 29 degrees | 69 x 43 degrees |
| Picture area against today | 1 | 1.2 | 2.4 |
| Camera lens | 12 mm f/1.4, 75 g | 12 mm f/1.4, 75 g | 8 mm f/1.4, up to 90 g |
| Light per square degree of view | 1 | 1 | 0.44, so 1.5 times the noise |
| Camera detail, sensor binned 2x2 | 36 pixels per degree | 36 | 24 (48 unbinned, in better light) |
| Furthest point ahead of the eyes | 119 mm | 119 mm | *about 75 mm, cameras on the brow* |
| Head unit | 535 g modelled | *about 550 g* | *about 500 g* |
| Pull on the neck (mass times distance) | 1 | *1* | *about half* |
| Parallax | none | none | *cameras about 40 mm above the eyes* |
| Screen drive | LVDS, 1920x1080 | LVDS, 1920x1080 | MIPI DSI, 1920 pixels wide, scaled 1.33x inside the panel |
| Screen power, each | 0.4 W at 120 cd/m2 | 0.4 W at 120 cd/m2 | *0.5-1 W when dim*; 1.6 W at 1800 cd/m2 |

Figures in italics are estimates until the wide goggle is modelled. Both Kowa lenses have the same C-mount, so the wide goggle can
also carry the 12 mm lens and show a quieter 49 degree picture inside its 72 degree view.

## Layout and parallax

Each low-light lens sits on the axis of its eye and display. The thermal lens is on the centreline between them, at
eye height (D-24). The baseline from the thermal lens to each eye's lens is half the eye spacing, 29-36 mm, and
purely horizontal. With the SiOnyx core's larger lenses it is about 41 mm, with 26 mm of that vertical. In the prototype
it is 28-32 mm. The table below is for the older 44 mm figure, so it is the worst case.

| Object distance | 44 mm baseline, calibrated at 10 m |
|---|---|
| 1 m | 2.27 degrees |
| 3 m | 0.59 degrees |
| 10 m | 0 |
| 50 m and beyond | 0.20-0.25 degrees |

One thermal pixel is 0.072 degrees, or 2.6 display pixels. Inside 3 m the offset is visible, so there is a
"near" preset (REG-3), and outline mode tolerates offset better than a blend. The horizontal part of the error
is equal and opposite in the two eyes, which the brain reads as depth and not as smear. Only the vertical part
shows as a true offset. The full table is in section 8.2 of the study.

## Calibration

Per unit, with a target visible in both bands (a metal plate with a hole grid over a warm backing):

1. Solve lens distortion for each channel.
2. Solve the homography from thermal to each low-light channel.
3. For the binocular unit, solve the per-eye shift, rotation and scale, and the per-panel brightness and gamma.
4. Store in MCU flash; load into the FPGA warp as a coarse mesh at boot.

Field correction is a four-way boresight trim in the UI. The procedure will be written up here once it has been
run on the prototype.

## Bring-up checklist

- [ ] ECX335S lit from the vendor HDMI board; rails and sequence captured on a scope.
- [ ] ECX335S driven directly over LVDS from the dev kit with a test pattern.
- [ ] Night brightness range and any internal panel delay measured (Q-14).
- [ ] Magnification checked against the unaided eye.

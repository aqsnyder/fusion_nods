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
| Camera | IMX585 behind a 6 mm f/1.0 lens, on the brow ([Low light](low-light.md)) |
| Screen | SeeYA 1.03" micro-OLED, 2560 x 2560, 7.2 um pixels, 18.4 mm square, 60 to 90 Hz, 1800 cd/m2, 2 g (D-31) |
| Part of the screen used | About 2460 x 1720 pixels for the picture. The rest, above and below, is free for symbols |
| Lens | Custom pancake lens `pancake-20`, 15.4 mm focal length, 20 mm eye relief, 15 g, three plastic elements |
| Field of view | 72 x 49 degrees of low light, 50 x 40 degrees of thermal in the middle |
| Angular resolution | 37 pixels per degree at the centre, 1.6 arcminutes per pixel, about 20/32. The camera gives 44, or 22 when binned at night |
| Magnification | 1.00x, made by the FPGA: it stretches the camera picture so that each degree of the scene is a degree at the eye |
| Focus | -4 to +2 dioptres, by turning the lens cell in its M36 x 0.75 thread: 0.23 mm per dioptre |
| Link | MIPI DSI, two ports of four lanes. 2560 x 1760 pixels at 60 Hz and 24 bits is 6.5 Gbit/s |
| Supplies | 1.8 V, 5.8 to 6.0 V and -4 to -5.5 V. 1.6 W at 1800 cd/m2, much less at night |

Screen figures are from three sellers' pages, read 2026-12-22: [DisplayModule](https://www.displaymodule.com/products/1-03-inch-micro-oled-display-2560x2560-with-mipi),
[Panox](https://www.panoxdisplay.com/micro-display/1inch-microoled2560x2560.html) and
[OLED-Info](https://marketplace.oled-info.com/view/196/SEY103-25602560). The screen can also stretch a 1280 x 1280 or 1920 x 1920
picture to its full size by itself, which would need only one port.

At night the screen runs at a few cd/m2. False colour, brightness and overlay colour are lookup tables in the FPGA.

## Board D

One per eye, 33.4 x 27.8 mm, behind the screen. It holds the screen's connector, its two supplies and their sequencing, and the pod
cable's connector ([pin list](boards.md#a-to-d-one-cable-per-eye)). The screen is bonded to a machined carrier, upside down, so its tail
leaves at the top, folds back behind the carrier and enters board D's connector from the top edge. The screen turns the picture back by
its scan direction setting. Revision 0.1 is drawn and laid out, and it [fits the model](mechanical.md#mcad-and-ecad-stay-in-step).
What it does, its settings and its first power-up are in the [board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md). The screen's pin list is in its schematic
(D-55); the seller's datasheet itself is not copied here.

## Eyepiece: ray-trace results (2026-12-22)

Four lenses were designed, traced in Optiland, and traced again in RayOptics; the two agree to 0.0004 um. The scripts,
prescriptions and full numbers are in
[mechanical/optics](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/optics).

![Cross-sections of three eyepieces at one scale, with rays from the eye to the screen](assets/img/optics-layout.png)

**Chosen: the custom pancake** (D-29). The bought pancake module is the way to start, because the custom lens is expensive (below).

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
Not in the ray trace: ghost images of bright lamps, which every pancake lens has to some degree, and the flatness of the polariser
film, which must be about 0.3 arcminutes.

### What the custom lens costs

No quote has been asked for. [One lens house's rule of thumb](https://www.eckop.com/how-much-does-a-custom-lens-cost/) is $2,000 for a
single prototype element and $2,000 for a coating run. Three elements, two of each, a half mirror, an anti-reflection coating and
the polariser film come to *$10,000 to $18,000 for a first pair*, more than the thermal core. A second pair costs far less.

So the goggle should start with bought modules: the same 1.03" screen with a 90 degree pancake lens on it, at
[$569](https://www.tindie.com/products/oled-module/3d-pancake-vr-lenses-with-103-25k-micro-display/) to
[$595](https://www.tindie.com/products/oled-modules/103micro-oled-pancake-lenses-ar-optical-module/) each. They need the eye at 12 mm
instead of 20, which leaves no room for glasses, and they are sharp over a smaller middle. Look through one before paying for
the custom pair (Q-21). The pods in the model are drawn for the custom lens; a pod for the bought module needs its drawing.

## Which layout

Aaron chose the wide goggle on 2026-12-22 (D-29). This is the comparison behind it, with the wide goggle as modelled since.

![What each layout shows, in degrees](assets/img/optics-coverage.png)

| | First tubes | Same tubes, whole sensor | Wide goggle, as modelled |
|---|---|---|---|
| Low-light picture | 38 x 30 degrees | 49 x 29 degrees | 72 x 49 degrees |
| Camera lens, each | 12 mm f/1.4, 75 g | 12 mm f/1.4, 75 g | 6 mm f/1.0, *13 g* |
| Noise at starlight | 1 | 1 | *1.3* |
| Camera detail, sensor binned 2x2 | 36 pixels per degree | 36 | 22 (44 unbinned, in better light) |
| Furthest point ahead of the eyes | 119 mm | 119 mm | 104 mm, the mount shoe 123 mm |
| Head unit, all modelled parts | 535 g | *about 550 g* | 414 g |
| Balance point ahead of the eyes | 71 mm | *71 mm* | 67 mm |
| Pull on the neck (mass times distance) | 1 | *1* | 0.7 |
| Camera above the eye | 0 | 0 | 34 mm |
| Screen drive | LVDS, 1920x1080 | LVDS, 1920x1080 | MIPI DSI, two ports |
| Eyepieces | 30 g of glass each | 30 g of glass each | Custom pancake, *$10,000 to $18,000 for a first pair*, or bought modules |

The tubes were never tried on a helmet. The wide goggle was, in 3D, and moved 20 mm forward for it (D-56); before that its pull was half
that of the tubes.

## Layout and parallax

The two cameras sit on the brow, 62 mm apart, 34 mm above the eyes and about 95 mm ahead of them. The thermal lens is between them,
1.5 mm lower. None of them moves when the pods slide. Distances below count from the cameras.

| Object distance | Thermal against low light, set at 10 m | Low light against the bare eye, set for far away |
|---|---|---|
| 0.5 m | 3.4 degrees | 3.9 degrees |
| 1 m | 1.6 degrees | 1.9 degrees |
| 3 m | 0.41 degrees | 0.65 degrees |
| 10 m | 0 | 0.19 degrees |
| 50 m and beyond | 0.14-0.18 degrees | under 0.04 degrees |

- **Thermal against low light** is a sideways shift, equal and opposite in the two eyes, which the brain reads as depth and not as
  smear. One thermal pixel is 0.08 degrees, so inside 3 m it shows. There is a "near" preset (REG-3), and outline mode tolerates
  it better than a blend.
- **Low light against the bare eye** is the price of the brow cameras: the picture shows the world from 34 mm above your eyes. It is
  the same in both eyes, so there is no double vision, but near things appear lower than your hand expects. The FPGA can set it
  right for one distance, for example 1 m for handwork (Q-16).
- **Depth** looks nearly natural, because 62 mm is a normal eye spacing.

## Calibration

Per unit, with a target visible in both bands (a metal plate with a hole grid over a warm backing):

1. Solve lens distortion for each channel.
2. Solve the homography from thermal to each low-light channel.
3. For the binocular unit, solve the per-eye shift, rotation and scale, and the per-panel brightness and gamma.
4. Store in MCU flash; load into the FPGA warp as a coarse mesh at boot.

Field correction is a four-way boresight trim in the UI. The procedure will be written up here once it has been
run on the prototype.

## Bring-up checklist

- [ ] Bought screen module lit from its seller's driver board; ghosts, sharpness and view judged by eye (Q-21).
- [ ] Screen supplies and their sequence on board D captured on a scope with no screen fitted.
- [ ] Screen driven over MIPI DSI from the development kit with a test pattern (Q-35).
- [ ] Night brightness range and any internal panel delay measured (Q-14).
- [ ] Magnification checked against the unaided eye.

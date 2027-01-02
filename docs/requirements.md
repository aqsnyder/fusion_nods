---
title: Requirements
nav_order: 3
---

# Requirements
{: .no_toc }

Numbered so schematics, gateware, tests and decisions can cite them. **Must** = needed for the final binocular
unit, **Should** = wanted if it does not cost another must, **Could** = later. The **P** column marks what the
monocular prototype also has to meet. Numbers in *italics* are estimates from the
[study](01-architecture-study.md) or the model that a measurement has to confirm. Changed on 2026-12-22 for the wide goggle
([D-29](decisions.md)): SYS-2, LL-1, LL-2, DSP-1, DSP-3, PWR-1, PWR-3, MEC-2 and MEC-6. Changed on 2026-12-23 for hunting, for
any climate and to match the AN/PVS-31A, all three asked for by Aaron: SYS-6, SYS-7, PWR-1, MEC-1, MEC-5, and the two new sections [Toughness](#toughness) and [Aiming](#aiming).
The same day the figures of LAT-1 and LAT-2 were replaced by those of the [simulated picture path](picture-path.md), and LAT-3 names the FPGA's counter as the master (D-44).

What speaks for each of them today, and what is still to be shown, is on a page of its own: [Where each requirement stands](proof.md).

1. TOC
{:toc}

## System

| ID | Pri | P | Requirement |
|---|---|---|---|
| SYS-1 | Must | | Binocular low light with one thermal core fused into both eyes. |
| SYS-2 | Must | yes | Unity magnification (1.00x, within *1-2%*) over the whole picture: *72 x 49 degrees* of low light with *50 x 40 degrees* of thermal in the middle. The lens that is planned for shows *45* of the 49 and gathers more light, a shorter one shows *50*: Aaron chooses after a night with both (D-97, Q-34). |
| SYS-3 | Must | yes | Fusion modes: alpha blend, thermal threshold highlight, edge outline, thermal only, low light only. |
| SYS-4 | Must | yes | The low-light image keeps running if the thermal core is absent, booting or doing a flat-field correction. |
| SYS-5 | Must | yes | Every part can be bought and owned by a US individual. Any item with an export classification is flagged in [Export control](export-control.md). |
| SYS-6 | Should | yes | Symbology overlay: battery, mode, and a reticle for trimming the thermal picture (REG-2). It is not an aiming mark (AIM-6). |
| SYS-7 | Should | | Firmware and FPGA bitstream update without opening the sealed housing, over the two data lines of the battery socket. The USB-C socket on board A is for the bench. |
| SYS-8 | Could | | Second MIPI output from the FPGA for recording or streaming, outside the path to the eye. |
| SYS-9 | Could | | Stereo-driven parallax correction of the thermal overlay. |

## Latency

Glass to glass means the time from the end of a pixel's exposure to that pixel's light leaving the display.

| ID | Pri | P | Requirement |
|---|---|---|---|
| LAT-1 | Must | yes | Low-light path under 20 ms; design target under 5 ms (*0.1-0.7 ms* in the FPGA and its links, behind the shorter lens up to *1.0*, plus what the screen adds). |
| LAT-2 | Must | | Thermal path under 20 ms; design target *8-10 ms* with the Boson+ slaved to display sync. |
| LAT-3 | Must | yes | No frame buffer in the low-light path to the eye. Sensors, displays and thermal core all run from one frame counter in the FPGA. |
| LAT-4 | Must | yes | Latency is measured on [the bench rig](processing.md#measuring-it) (a blink of light and of heat in, a photodiode at the eyepiece), not inferred. |
| LAT-5 | Could | | Gyro reprojection of the thermal layer between thermal frames. |

## Thermal channel

| ID | Pri | P | Requirement |
|---|---|---|---|
| THM-1 | Must | | 640x512, 12 um, 60 Hz LWIR core with a lens of at least 40 degrees horizontal field (Boson+ 640, 9.2 mm). |
| THM-2 | Must | yes | Raw 16-bit (pre-AGC) video over parallel CMOS into the FPGA; AGC is done in the FPGA. |
| THM-3 | Must | yes | The core interface is on its own adapter board (board C), so a change of core changes only that board. |
| THM-4 | Must | yes | Board C is proven on a Boson 320 (rails, levels, sync, UART) before a Boson+ is ever plugged in. |
| THM-5 | Should | | Core slaved to display sync. |
| THM-6 | Should | | Flat-field correction can be triggered or deferred by the user; shutterless core preferred. |

## Low-light channel

| ID | Pri | P | Requirement |
|---|---|---|---|
| LL-1 | Must | yes | Sony IMX585 mono at 60 Hz over MIPI CSI-2, 4 lanes: all 3,840 columns, and as many of its 2,160 rows as the screens show (D-93); 2x2 binned at night. |
| LL-2 | Must | yes | Lens of f/1.0 that shows 72 degrees and is sharp from 500 to 900 nm at one focus setting (Q-34): 8.45 mm, or 5.1 mm (D-97), each to 5 % ([what else fits](picture-path.md#which-lens-fits)). The two of a goggle draw equally large, to 3 %, or to 8 % if they are the shorter ones. |
| LL-3 | Must | yes | Clean 60 Hz image at *10 mlux* scene illumination (quarter moon), with noise reduction over several pictures. |
| LL-4 | Should | yes | Usable image in clear starlight (*1 mlux*) with noise reduction over several pictures. |
| LL-5 | Must | | Both sensors exposed at the same instant from one sync source. |
| LL-6 | Should | yes | 850 nm LED illuminator, dimmed by pulses that give every camera row the same light, within IEC 62471 exempt or RG1 limits. No lasers. |
| LL-7 | Should | yes | Hands, a map and a weapon's controls *45 cm* ahead of the goggle are sharp without losing light, after one movement of a gloved hand (D-83). |

## Display and eyepiece

| ID | Pri | P | Requirement |
|---|---|---|---|
| DSP-1 | Must | yes | 1.03" 2560x2560 micro-OLED at 60 Hz over two MIPI DSI ports, with the camera picture mapped to it by a table that corrects the lens. |
| DSP-2 | Must | yes | Brightness adjustable down to a few cd/m2 for dark-adapted use. |
| DSP-3 | Must | | Eyepiece shows at least 72 degrees of the 18.4 mm screen, with a blur of at most 1 pixel out to 20 degrees. |
| DSP-4 | Must | | Eye relief at least 20 mm, exit pupil at least 8 mm. |
| DSP-5 | Must | | Dioptre adjustment -4 to +2. |
| DSP-6 | Must | | Both eyes see everything at the same place and equally bright, by tables for each eye that are stored in the calibration: shift, turn, size, the lenses' curves, brightness ([how](calibration.md)). Between the eyes at most *0.1 degrees* up and down and *0.15* sideways, root of the mean square. Gamma only if two screens turn out to need it (Q-99). |
| DSP-7 | Should | | Eyepiece mass under *40 g* each. |

## Registration

| ID | Pri | P | Requirement |
|---|---|---|---|
| REG-1 | Must | yes | Thermal overlay registered to the low-light image by a stored per-unit calibration (lens distortion per channel plus a thermal-to-low-light homography), to *0.1 degrees*, a little more than a pixel of the core ([how](calibration.md)). |
| REG-2 | Must | yes | Four-way boresight trim in the UI. |
| REG-3 | Should | | A "near" preset that re-shifts the overlay for about 2 m. |
| REG-4 | Must | | Thermal-to-eye shift recomputed from the interpupillary setting. *Nothing is left to recompute since the cameras stand still while the pods slide (D-59).* |

## Power

| ID | Pri | P | Requirement |
|---|---|---|---|
| PWR-1 | Must | | At least 8 h of runtime without the illuminator, as the [AN/PVS-31A](pvs-31a.md); design figure *7.3 to 10.5 h* in a warm room on four 21700 cells at *6.2-8.7 W*, so it is missed if the goggle takes [more](power.md#budget) than *8.0 W*. |
| PWR-2 | Must | | 2S Li-ion pack (5.4-8.4 V at the goggle, D-150) at the rear of the helmet, with protection, fuel gauge and USB-C charging. |
| PWR-3 | Must | yes | Rail sequencing for the screens and the Boson follows their datasheets and is enforced in hardware, not only firmware. |
| PWR-4 | Must | | Every switching converter's hot loop is checked with kicad-physics (called kicad-loop-inductance until 2026-12). |
| PWR-5 | Must | | When a cell of the pack [fails](power.md#if-a-cell-fails), the case doesn't burst, the gas gets out upwards, away from the neck, and no other cell follows before the helmet is off, *10 s*. |

## Mechanical

| ID | Pri | P | Requirement |
|---|---|---|---|
| MEC-1 | Should | | Head-unit mass under 450 g, as the [AN/PVS-31A](pvs-31a.md), with the plug of its battery cable: *438 g* as modelled, *about 441 g* with glue, solder and grease. |
| MEC-2 | Must | | Interpupillary adjustment 58-72 mm. Only the pods with the screens move; sliding one must not tilt its picture by more than *3 arcminutes*. |
| MEC-3 | Must | | Centre of mass under *80 mm* forward of the helmet mount. |
| MEC-4 | Must | | Mounts to a standard helmet interface: the Wilcox G24 dovetail ([D-27](decisions.md)). |
| MEC-5 | Must | | Sealed to ENV-2 and ENV-3. Every seal can be changed, and a port in the housing tests them. Was "splash level" until 2026-12-23. |
| MEC-6 | Must | | Each camera's lens and sensor are focused and squared on the bench and then locked as one module. |
| MEC-7 | Must | | A heat path from the FPGA to the housing wall for *2 W*. |

## Toughness

Aaron, 2026-12-22: "it needs to survive the most austere environments in any temperature and climate", to "the highest milspec/IP
rating we can make it". The levels are what the goggles of US special operations forces are sold with, and the methods of MIL-STD-810H.
Where each comes from, what the design does about it and how it will be tested: [Toughness](toughness.md). **Nothing has been tested yet.**

| ID | Pri | P | Requirement |
|---|---|---|---|
| ENV-1 | Must | | Works in air from -40 to +49 °C, with a picture at most 3 minutes after switching on at -40 °C, which rests on a cold test of a bought screen (Q-77). In still air above *35 °C* the infrared lights may dim by themselves. Goal: -46 °C. |
| ENV-2 | Must | | Watertight 20 m deep for 2 hours, in fresh and salt water (IP68): the goggle, the battery pack and the cable between them, and each of them unplugged. |
| ENV-3 | Must | | Dust tight (IP6X), and works in blowing dust and sand (method 510.7). |
| ENV-4 | Must | | Survives an aircraft's hold without pressure at 12,192 m, and losing the cabin's pressure within 15 seconds. Works at 4,572 m (500.6). |
| ENV-5 | Must | | Survives storage from -40 to +71 °C (501.7, 502.7). Goal: -51 °C. |
| ENV-6 | Must | | From -40 to +49 °C and back within a minute, three times: no leak, and no fog on any inner surface (503.7). |
| ENV-7 | Must | | Rain driven by wind, ten days at up to 60 °C and 95% humidity, salt fog (506.6, 507.6, 509.7): stays tight, and every screw, seal and contact still works. |
| ENV-8 | Must | | Knocks (516.8): works through 40 g for 11 ms in any direction, stays in one piece at 75 g for 6 ms on its mount, and works after 26 falls from 1.22 m [in its case](toughness.md#in-its-case). |
| ENV-9 | Should | | After a fall from 1.5 m onto a hard floor without its case, in any position, it is still tight and still shows a picture. A bent pod carrier may be exchanged. *The thermal core [isn't held well enough](toughness.md#a-fall-and-what-is-inside) for it yet, and a fall straight onto the mount's shoe may [tear the shoe's screws](toughness.md#what-gives-in-a-fall).* |
| ENV-10 | Should | | Vibration of vehicles, boats and helicopters (514.8), kept below the 4.3 g rms its thermal core is rated for. |
| ENV-11 | Must | | A window before a low-light lens, an eyecup and the battery cable can be changed outdoors by hand. |
| ENV-12 | Should | | A 5 W hand-held radio 0.3 m away does not disturb the picture, and the goggle does not disturb the radio (RS103 and RE102 of MIL-STD-461G as a guide). |
| ENV-13 | Could | | Jets of water at 80 °C and 100 bar (IPX9), with the lens flaps closed and the plug in. *For the empty housing: a whole goggle would get [as warm as its screens may be stored](toughness.md#under-a-hot-jet).* |
| ENV-14 | Must | | Full sun, 1,120 W/m² at 47 °C (method 505.7, [as the US Army tests it](https://apps.dtic.mil/sti/trecms/pdf/AD1178528.pdf)), does no harm to a goggle that is switched off and has its eyepieces covered. One that runs there goes dark before a part gets warmer than it may be stored. |
| ENV-15 | Should | | Once the goggle is warm, the glass before the eyes stays clear before a face wet with sweat, standing or walking, in air down to -5 °C, and before a dry one down to -40 °C. |
| ENV-16 | Must | | Freezing rain (521.4): with 6 mm of ice on it nothing breaks, and it works again as soon as what its wearer carries has knocked the ice off. |
| ENV-17 | Must | | A spark from a charged person onto any part that a hand can touch, battery plug in or out, 8 kV by touch and 15 kV through the air (CS118 of MIL-STD-461G): nothing breaks, and within a second the picture is whole. |
| ENV-18 | Must | | Ten minutes under petrol, diesel, jet fuel, gun oil, hydraulic oil, alcohol, antifreeze or insect repellent (504.3, its first step): wiped off and washed, nothing leaks, jams or stays dull. |

## Aiming

For hunting, through the gun's own sight. Aaron, 2026-12-22, about a red dot sight on a rifle: "this is the one I care about the most".
What was checked, and how to set up a rifle: [Aiming with a gun](aiming.md).

| ID | Pri | P | Requirement |
|---|---|---|---|
| AIM-1 | Must | yes | A red dot sight 2.91 inches above a rifle's rail can be used through the goggle: the camera on the aiming side looks along its axis with the cheek on the stock and the head tipped, leaned and turned by no more than *10°* each. It still works with the axis at 2.26 inches. |
| AIM-2 | Must | | There, the goggle keeps *30 mm* from the rifle and the sight. |
| AIM-3 | Must | yes | Aim mode, with one press of a button and back with another: heat is drawn only as an outline round what is warm, at most *2 mrad* wide, so that it covers neither the dot nor the animal. |
| AIM-4 | Must | yes | At the night settings of a red dot sight its dot is a point of at most *3 mrad*, without a halo that hides the target. The scene sets the exposure, not the dot. |
| AIM-5 | Should | | A flap with a 1.5 mm hole before the low-light lens one aims with brings iron sights and the target into focus together, and covers the window on the way. It works with gloves on. |
| AIM-6 | Must | yes | The goggle draws no aiming mark for a gun, measures no range, computes no drop, has no laser and mounts on no gun ([why](export-control.md#hunting-and-the-itar)). |
| AIM-7 | Should | yes | A bought infrared aiming laser of 830 to 860 nm shows as a point (LL-2 already asks for a lens that is sharp there). |

## Compliance

| ID | Pri | P | Requirement |
|---|---|---|---|
| EXP-1 | Must | yes | The thermal core and the finished goggle stay in the US unless a licence is in hand. |
| EXP-2 | Must | yes | Before buying from a foreign seller, check the seller against the BIS Entity List and the OFAC SDN list. |
| EXP-3 | Must | yes | The repository carries the export notice on its front page. |

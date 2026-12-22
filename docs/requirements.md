---
title: Requirements
nav_order: 3
---

# Requirements
{: .no_toc }

Numbered so schematics, gateware, tests and decisions can cite them. **Must** = needed for the final binocular
unit, **Should** = wanted if it does not cost another must, **Could** = later. The **P** column marks what the
monocular prototype also has to meet. Numbers in *italics* are estimates from the
[study](01-architecture-study.md) that a measurement has to confirm.

1. TOC
{:toc}

## System

| ID | Pri | P | Requirement |
|---|---|---|---|
| SYS-1 | Must | | Binocular low light with one thermal core fused into both eyes. |
| SYS-2 | Must | yes | Unity magnification (1.00x, within *1-2%*) over a field of 40 degrees horizontal by 31 degrees vertical. |
| SYS-3 | Must | yes | Fusion modes: alpha blend, thermal threshold highlight, edge outline, thermal only, low light only. |
| SYS-4 | Must | yes | The low-light image keeps running if the thermal core is absent, booting or doing a flat-field correction. |
| SYS-5 | Must | yes | Every part can be bought and owned by a US individual. Any item with an export classification is flagged in [Export control](export-control.md). |
| SYS-6 | Should | yes | Symbology overlay: battery, mode, boresight reticle. |
| SYS-7 | Should | | Firmware and FPGA bitstream update over USB without opening the housing. |
| SYS-8 | Could | | Second MIPI output from the FPGA for recording or streaming, outside the path to the eye. |
| SYS-9 | Could | | Stereo-driven parallax correction of the thermal overlay. |

## Latency

Glass to glass means the time from the end of a pixel's exposure to that pixel's light leaving the display.

| ID | Pri | P | Requirement |
|---|---|---|---|
| LAT-1 | Must | yes | Low-light path under 20 ms; design target under 5 ms (*0.15-0.3 ms* of pipeline plus panel allowance). |
| LAT-2 | Must | | Thermal path under 20 ms; design target *7-8 ms* with the Boson+ slaved to display sync. |
| LAT-3 | Must | yes | No frame buffer in the low-light path to the eye. The sensor is the timing master and the display is genlocked to it. |
| LAT-4 | Must | yes | Latency is measured on the bench rig (LED and hot resistor in, photodiode on the eyepiece), not inferred. |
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
| LL-1 | Must | yes | Sony IMX585 mono, 2880x2160 crop, 2x2 binned to 1440x1080, 60 Hz, MIPI CSI-2 4 lane. |
| LL-2 | Must | yes | Lens of about 12 mm, f/1.4 or faster, covering the 10.4 mm crop diagonal. |
| LL-3 | Must | yes | Clean 60 Hz image at *10 mlux* scene illumination (quarter moon). |
| LL-4 | Should | yes | Usable image in clear starlight (*1 mlux*) with temporal noise reduction. |
| LL-5 | Must | | Both sensors exposed at the same instant from one sync source. |
| LL-6 | Should | yes | 850 nm LED illuminator, PWM dimmed and strobed in the exposure window, within IEC 62471 exempt or RG1 limits. No lasers. |

## Display and eyepiece

| ID | Pri | P | Requirement |
|---|---|---|---|
| DSP-1 | Must | yes | Sony ECX335S showing a 1440x1080 window, sensor pixel to display pixel 1:1. |
| DSP-2 | Must | yes | Brightness adjustable down to a few cd/m2 for dark-adapted use. |
| DSP-3 | Must | | Eyepiece focal length 16-18 mm (17.0 mm ideal with a 12 mm objective), field stop at least 15 mm. |
| DSP-4 | Must | | Eye relief at least 20 mm, exit pupil at least 8 mm. |
| DSP-5 | Must | | Dioptre adjustment -4 to +2. |
| DSP-6 | Must | | Per-eye electronic alignment trim (shift, rotate, scale) and per-panel brightness and gamma trim, stored in calibration. |
| DSP-7 | Should | | Eyepiece mass under *40 g* each. |

## Registration

| ID | Pri | P | Requirement |
|---|---|---|---|
| REG-1 | Must | yes | Thermal overlay registered to the low-light image by a stored per-unit calibration (lens distortion per channel plus a thermal-to-low-light homography). |
| REG-2 | Must | yes | Four-way boresight trim in the UI. |
| REG-3 | Should | | A "near" preset that re-shifts the overlay for about 2 m. |
| REG-4 | Must | | Thermal-to-eye shift recomputed from the interpupillary setting. |

## Power

| ID | Pri | P | Requirement |
|---|---|---|---|
| PWR-1 | Must | | At least 4 h of runtime without the illuminator; design figure *about 6 h* on two 21700 cells at *5.4-6.2 W*. |
| PWR-2 | Must | | 2S Li-ion pack (6.0-8.4 V) at the rear of the helmet, with protection, fuel gauge and USB-C charging. |
| PWR-3 | Must | yes | Rail sequencing for the ECX335S and the Boson follows their datasheets and is enforced in hardware, not only firmware. |
| PWR-4 | Must | | Every switching converter's hot loop is checked with kicad-loop-inductance. |

## Mechanical

| ID | Pri | P | Requirement |
|---|---|---|---|
| MEC-1 | Should | | Head-unit mass under *700 g*. |
| MEC-2 | Must | | Interpupillary adjustment 58-72 mm that does not disturb sensor-to-display alignment. |
| MEC-3 | Must | | Centre of mass under *80 mm* forward of the helmet mount. |
| MEC-4 | Must | | Mounts to a standard helmet interface: the Wilcox G24 dovetail ([D-27](decisions.md)). |
| MEC-5 | Should | | Sealed to splash level. |
| MEC-6 | Must | | Sensor boards located on dowel pins. |
| MEC-7 | Must | | A heat path from the FPGA to the housing wall for *2 W*. |

## Compliance

| ID | Pri | P | Requirement |
|---|---|---|---|
| EXP-1 | Must | yes | The thermal core and the finished goggle stay in the US unless a licence is in hand. |
| EXP-2 | Must | yes | Before buying from a foreign seller, check the seller against the BIS Entity List and the OFAC SDN list. |
| EXP-3 | Must | yes | The repository carries the export notice on its front page. |

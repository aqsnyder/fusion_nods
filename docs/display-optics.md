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

## Eyepiece

Nothing off the shelf meets the whole requirement at low mass, so there are two steps.

| Step | Part | Purpose |
|---|---|---|
| Bench | Commercial 18 mm long-eye-relief astronomy eyepiece, $60-150, 100-200 g | Proves the image and sets the real requirements |
| Final | Three or four element custom design from catalogue lenses or moulded PMMA singlets, target under 40 g | Its own design task with a ray trace (Q-21) |

Requirement summary: field stop at least 15 mm, eye relief at least 20 mm, exit pupil at least 8 mm, dioptre
range -4 to +2 (0.29 mm of display travel per dioptre at 17 mm), distortion matched to or corrected against the
objective.

The [mechanical model](mechanical.md) reserves 32 mm from the last eyepiece surface to the display and a 32 mm cell
diameter: an 8 mm pupil at 22 mm eye relief needs a clear aperture of about 27 mm. Both are estimates until the ray
trace.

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

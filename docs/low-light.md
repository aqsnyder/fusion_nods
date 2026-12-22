---
title: Low-light channel
nav_order: 5
---

# Low-light channel

The working page for the sensor, its lens and the illuminator. Reasoning and candidates are in section 4 of the
[study](01-architecture-study.md). Requirements: LL-1 to LL-6, LAT-1, LAT-3.

## Chosen parts

| Item | Choice | Notes |
|---|---|---|
| Sensor | Sony IMX585-AAMJ1 mono (STARVIS 2), 1/1.2", 3840x2160, 2.9 um | No Bayer filter and no IR-cut. Bought as a MIPI module at first (InnoMaker, Soho Enterprise, Leopard), about $70-280 |
| Readout | Centre 2880x2160 (8.35 x 6.26 mm), binned 2x2 to 1440x1080, 60 Hz | Effective pixel 5.8 um. Maps 1:1 to the display window |
| Interface | MIPI CSI-2, 4 lanes, to a hard D-PHY on the Ti180; I2C control from the MCU | |
| Lens | 12 mm f/1.4, 2/3" format or larger | 38.4 degrees horizontal on the crop. f/0.95 is the alternative (Q-12) |
| Illuminator | One or two 850 nm LEDs (Osram SFH 4715AS class) behind a 35-40 degree lens | PWM dimmed, strobed in the exposure window |

## SiOnyx XRB-1350S option

SiOnyx answered the quote request on 2026-12-15 (Q-5): sold direct to an individual (the
XRB-1350S, or the aerospace-grade XRB-1350), EAR99, 90 us readout to line out, raw 10-bit MIPI and external
sync available, interface documents under NDA only. The full comparison is in section 4.4 of the study.

| | IMX585 mono | XRB-1350S |
|---|---|---|
| Lens for 40 deg | 12 mm f/1.4, 2/3" | 16 mm f/1.4, 1" |
| Signal per sensor pixel, same f-number | 1 | about 2.7x from geometry, times an unmeasured NIR factor |
| SNR at 1 mlux, equal resolution | 1 | *about 1.9-2.8x* |
| Resolution on the display | 36 px/deg | 30.6 px/deg |
| Display fit | 1:1 | 1.226x scaler into the same 1440x1080 window |
| Lens mass, each | 75 g (Kowa LM12JCM) | 140-150 g (Kowa LM16HC) |
| Power | *0.5 W* | 1.1 W |
| Price each | $100-280 | Quoted, not published here |

Proposed (D-21): read the NDA and the interface document, then buy one core and test both sensors side by side
at night (Q-25 to Q-27). The final unit's sensor is chosen from that test.

## What to expect at night

{: .guess }
These are estimates to be measured in stage 1 at known illuminance.

| Scene | Expectation with f/1.4 at 60 Hz |
|---|---|
| Full to quarter moon, or urban sky glow (about 10 mlux and up) | Clean image. A few tens of electrons per binned pixel per frame |
| Clear starlight (about 1 mlux) | Usable but grainy; a few electrons per pixel against about 2 e- read noise. Temporal noise reduction buys about 2-3x |
| Overcast starlight, under canopy, unlit indoors | Not usable passively. Use the illuminator or lean on thermal |

This is not a Gen 3 tube and will not perform like one below starlight.

## Two sensors (final unit)

Both sensors run from one sync source so both eyes see the same instant (LL-5, Q-7). One of them is the timing
master for both displays and for the thermal core.

## Board B

A purchased module at first. Later a custom six-layer IMX585 carrier with its LDOs and oscillator, 100 ohm
pairs, and micro-coax or FFC to the main board. The KiCad project will be `hw/sensor-board/`.

## Illuminator safety

LEDs only. Keep within IEC 62471 exempt or RG1 exposure limits: a diffused LED at this power meets them at arm's
length, a collimated one may not. 940 nm is less visible but the sensor has roughly half the response there.

## Bring-up checklist

- [ ] Module streams over CSI-2 into the dev kit at the crop and binning above.
- [ ] Black level, fixed-pattern and defect correction characterised.
- [ ] Signal to noise measured at 10 mlux and 1 mlux scene illumination (Q-12).
- [ ] Temporal noise reduction evaluated (Q-13).
- [ ] Illuminator strobe aligned to the exposure window.
- [ ] If the XRB-1350S is bought: side-by-side night test against the IMX585 (Q-27), then D-21 settled.

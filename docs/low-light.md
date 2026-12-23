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
| Readout | The whole sensor at 60 Hz (D-30). At night 2x2 pixels are added to 5.8 um | 44 pixels per degree, 22 when binned. The screen shows 37 |
| Lens | 6 mm f/1.0 board lens, M16 x 0.5, Tesoo TS-1830G-A00 or the same class (D-30) | 72 x 49 degrees: its 9.2 mm image circle cuts the corners. Not tested yet (Q-34) |
| Window | [Sapphire, 20 x 1 mm](https://www.edmundoptics.com/p/20mm-dia-1mm-thick-vis-nir-ar-coated-sapphire-window/47481/), coated for 400 to 1000 nm (D-66) | Takes the water, the salt and the scratches. Its cap comes off by hand |
| Interface | MIPI CSI-2, 4 lanes, to a hard D-PHY on the Ti180; I2C control from the MCU | [Pin list](boards.md#b-to-a-one-flex-per-camera) |
| Illuminator | Three ams OSRAM SFH 4715B, 858 nm: two as a flood, one as a spot (D-34) | [Beam, range and safety](#illuminator) |

![What each layout shows, in degrees](assets/img/optics-coverage.png)

The two cameras stand level with the eyes, 62 mm apart, their pupils 84 mm ahead of them (D-59). Each is focused once, on the bench, at 12 m: *from 6 m on everything is
sharp* in a pixel of the binned picture. Nearer things get sharp through the flap in front of the window, whose 1.5 mm hole lets a sixteenth of the light
through ([aiming](aiming.md#iron-sights-and-the-flaps)).

Heat and cold move the focus, because the metal round a lens [grows more than its glass](https://www.edmundoptics.co.uk/resources/application-notes/optics/an-introduction-to-passive-athermalization/).
Between a goggle in the snow and one in the desert the cameras go from *-20 to 69 °C*. At either end the sensor would stand *4 to 10 µm* from where it
belongs. In the heat the cameras would focus at *3 to 5 m* instead of 12 m, and blur far things over *one to two pixels* of the night picture. Lenses for outdoor
cameras are often built to cancel this; whether this one is, its maker doesn't say. The first sample has to show it (Q-84).

The wide view costs light. Against the old 12 mm f/1.4 lens a square degree of the scene lands on 0.37 times the sensor area,
f/1.0 lets in twice as much, and a small lens like this one may lose *a fifth* in its glass. That is *0.6 times the light*, so
*1.3 times the noise* at starlight. An 8 mm f/1.4 C-mount lens would have 1.5 times.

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
at night (Q-25 to Q-27).

The table is for the old 40 degree picture. The wide goggle has no room for the core's 140-150 g lens, so the core is a bench test
for now: if it wins by a wide margin, the head unit has to be drawn again around a short lens for its larger sensor.

## What to expect at night

{: .guess }
These are estimates to be measured in stage 1 at known illuminance.

| Scene | Expectation at 60 Hz, sensor binned 2x2 |
|---|---|
| Full to quarter moon, or urban sky glow (about 10 mlux and up) | Clean image. A few tens of electrons per binned pixel per frame |
| Clear starlight (about 1 mlux) | Usable but grainy; a few electrons per pixel against about 2 e- read noise. Temporal noise reduction buys about 2-3x |
| Overcast starlight, under canopy, unlit indoors | Not usable passively. Use the illuminator or lean on thermal |

This is not a Gen 3 tube and will not perform like one below starlight.

**At night the cameras add 2 x 2 pixels, and nothing moves.** The FPGA lays each of these larger pixels over the four places it stands for and can smooth
over their neighbours, so the tables that put everything in its place are the same by day and by night ([picture path](picture-path.md)). The switch
costs 0.015 ms. It also adds up the brightness of every picture, and the microcontroller sets exposure and gain by that sum (D-76).

## Two sensors (final unit)

Both sensors run from one sync source so both eyes see the same instant (LL-5, Q-7). In the goggle that source is the FPGA: it drives
`XVS` and `XHS` of both sensors, and times the displays and the thermal core from the same counter (D-44).

## Board B

A purchased module at first, on the bench. In the goggle, board B is 23.4 mm square with the sensor on the front and three regulators and a flex
connector on the back ([boards](boards.md)). It is screwed to the camera cell, which holds the lens. The lens is focused and squared
to the sensor on the bench, once, and the two stay together as one camera module, which slides into the housing from behind. Revision 0.1 is drawn and routed in
[`hw/sensor-board/`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/sensor-board/README.md); nothing has been ordered.

![Board B, front and back](assets/img/boards/sensor-board.png)

- The IMX585's pin list is public, so Sony's non-disclosure agreement is not needed for the board (D-42).
- One small buck and two LDOs make its three supplies, and parts on the board, not firmware, keep Sony's order (D-43).
- Both sensors are sync slaves of the FPGA (D-44).
- It gives off *1.0 W* at full rate and needs the camera cell as its heat sink: *55 °C* at the sensor when clamped to a cell at 45 °C,
  far too hot without it (Q-52).

## Illuminator

The old plan, one LED behind a 35 to 40 degree lens, would have left the sides of the wide picture at a tenth of the light in the
middle. The SFH 4715B without any lens fits it: its own beam is 80 degrees wide. A second light, one LED behind a 10 mm lens
([Carclo 10412](https://www.digikey.com/en/products/detail/carclo-technical-plastics/10412/2641658)), reaches further.

![The old and the new beam over the camera's picture, and signal to noise against distance](assets/img/optics-illuminator.png)

| | Flood | Spot |
|---|---|---|
| LEDs | Two in series, no lens, behind sapphire windows | One, behind a 10 mm lens |
| Current, power into the LEDs | 0.90 A, 2.8 W | 0.90 A, 1.4 W |
| Beam | 58 % of the middle at the sides and corners of the picture, 78 % at top and bottom | 18.5 degrees across |
| Strength ahead | 0.96 W/sr | 7.5 W/sr |
| A grey target is clear to | *44 m*, 33 m at the picture's edge | *123 m* |
| It is just visible to | *96 m* | *267 m* |
| At a tenth of the power, clear to | *14 m* | |

{: .guess }
The LED and lens figures are from the makers. The distances are worked out in
[`mechanical/optics/illuminator.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/illuminator.py) for one
frame with no other light, from my estimates of the sensor at 850 nm. "Clear" is a signal five times the noise, "just visible" twice.

**The light can be seen.** 858 nm glows dull red when someone looks into it from nearby, and any other night vision device sees it
from far away. 940 nm would not glow, but the sensor has roughly half the response there.

### Eye safety

LEDs only, never lasers (D-17). Against the limits of IEC 62471, measured at 0.2 m:

| | At the eye | Limit for no risk (exempt) | Limit for risk group 1 | Result |
|---|---|---|---|---|
| Flood | 24 W/m2 | 100 W/m2 | 570 W/m2 | Exempt |
| Spot | 187 W/m2 | 100 W/m2 | 570 W/m2 | Risk group 1; exempt beyond 0.27 m |
| Both | 211 W/m2 | 100 W/m2 | 570 W/m2 | Risk group 1; exempt beyond 0.29 m |

The retina limit is reached to 24 % by the flood and 38 % by the spot. This meets LL-6. The method and limits are from two ams OSRAM
notes ([eye safety of IR LEDs](https://www.mikrocontroller.net/attachment/430118/Eye_Safety_of_IREDs_used_in_Lamp_Applications.pdf),
[photobiological safety](https://look.ams-osram.com/m/1d720a7b18ab3fce/original/Details-on-photobiological-safety-of-LED-light-sources.pdf)).
It is a calculation, not a measurement: don't look into the spot from less than an arm's length.

## Bring-up checklist

- [ ] Module streams over CSI-2 into the dev kit at the crop and binning above.
- [ ] Black level, fixed-pattern and defect correction characterised.
- [ ] The camera read from its uppermost row, at 60 Hz, with its rows timed by the FPGA's 148.5 MHz (D-74).
- [ ] The 6 mm f/1.0 lens tested for sharpness and for focus shift between daylight and the illuminator (Q-34).
- [ ] The same lens on a far chart with the camera at -20, 25 and 70 °C: does it stay in focus (Q-84)?
- [ ] Signal to noise measured at 10 mlux and 1 mlux scene illumination (Q-12).
- [ ] Temporal noise reduction evaluated (Q-13).
- [ ] Illuminator beam and range compared with the table above, and its strength at 0.2 m measured.
- [ ] Illuminator strobe aligned to the exposure window.
- [ ] If the XRB-1350S is bought: side-by-side night test against the IMX585 (Q-27), then D-21 settled.

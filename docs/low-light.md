---
title: Low-light channel
nav_order: 5
---

# Low-light channel

The working page for the sensor, its lens and the illuminator. Reasoning and candidates are in section 4 of the
[study](01-architecture-study.md). Requirements: LL-1 to LL-7, LAT-1, LAT-3.

## Chosen parts

| Item | Choice | Notes |
|---|---|---|
| Sensor | Sony IMX585-AAMJ1 mono (STARVIS 2), 1/1.2", 3840x2160, 2.9 um | No Bayer filter and no IR-cut. Bought at first as a MIPI module that has [the sensor's sync pins on pads](bench.md#the-cameras-module), *$150 to 350* |
| Readout | At 60 Hz the whole width (D-30), and as many rows as the screens show (D-93). At night 2x2 pixels are added to 5.8 um | *42 to 51 pixels per degree* behind the longer lens, half of that when binned. The screen shows 37 |
| Lens | An f/1.0 board lens with an M16 x 0.5 thread: 8.45 mm planned for, 5.1 mm as the other choice (D-97) | 72 degrees wide, and *45 or 50* high. [What each gives](#the-lens). Not tested yet (Q-34) |
| Window | [Sapphire, 20 x 1 mm](https://www.edmundoptics.com/p/20mm-dia-1mm-thick-vis-nir-ar-coated-sapphire-window/47481/), coated for 400 to 1000 nm (D-66) | Takes the water, the salt and the scratches. Its cap comes off by hand |
| Interface | MIPI CSI-2, 4 lanes, to a hard D-PHY on the Ti180; I2C control from the MCU | [Pin list](boards.md#b-to-a-one-flex-per-camera) |
| Illuminator | Three ams OSRAM SFH 4715B, 858 nm: two as a flood, one as a spot (D-34) | [Beam, range and safety](#illuminator) |

![What each layout shows, in degrees](assets/img/optics-coverage.png)

The two cameras stand level with the eyes, 62 mm apart, their pupils 83 mm ahead of them (D-59). Each is focused once, on the bench, at 12 m, and is sharp
*from 6 m on* without anything to turn. Nearer things get sharp through the flaps in front of the windows: [close work](#close-work).

## The lens

Two lenses fit, and both are bought and tried on the same nights (Q-34). They come from one maker, YTOT, and **neither is what it is sold as**: the shops' "6 mm" lens has 8.45 mm, and their
"4 mm" lens 5.1 mm. That is in the maker's data sheets, which are among the pictures of [the offer](https://www.aliexpress.us/item/3256808493002556.html).

| | 8.45 mm, sold as "6mm-22" | 5.1 mm, sold as "4mm-22" |
|---|---|---|
| What the goggle shows with it | 72 x *45°* | 72 x *50°*, all that the screens can |
| Pixels per degree by day | *42 to 51*, of which the screen shows 37 | *27 to 31* |
| The same at night | *21 to 25* | *14 to 15* |
| Light from the same thing | *2.7 times as much* | 1 |
| In clear starlight, an AN/PVS-31A [makes use of so many times as much](pvs-31a.md#in-the-dark) | *4* | *11* |
| Sharp without a flap | *From 6 m on* | *From 3.3 m on* |
| At 36° it draws shorter than a lens that keeps lines straight | 22 % | 17 % |
| Light in the corners, against the middle | 41 % | 42 % |
| Its maker's picture ends, from the middle | *35°*, ours at 36° | 45° |
| Price with a holder, 2026-12-24 | $8.59 | $7.65 |

**The longer one is planned for** (D-97). It halves the distance to the AN/PVS-31A at night, and by day it is as sharp as the screen. It costs 4 to 5 degrees of the height that was chosen (SYS-2), so
the last word is Aaron's, after [a night outside](evening.md) with both. No f/1.0 lens between the two was to be found on sale.

- **The FPGA takes either** (D-98). The goggle's data say which lenses it has, and from that follows how many rows the cameras read and the screens show ([picture path](picture-path.md#which-lens-fits)).
- **Three of each,** to find [the two that draw most alike](evening.md#which-two-belong-together). The maker allows 5 % either way, the FPGA has room for 3 % between the two of a goggle with the longer lens and for 8 % with the shorter.
- **The goggle is drawn round it.** Both are 30 mm long, with a head 20 mm wide. Since v0.15 the camera's cell and the window's cap fit that, by the maker's drawing. No metal is cut before one has been measured.
- **It may look into the sun.** The sun's picture on the sensor is *0.08 mm* wide and *10,000 times* as bright as plain sunlight. But that is no more than *48 mW*, and silicon spreads them: *21 °C* warmer at the spot, *11* with the shorter
  lens ([calculated](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/README.md#when-the-sun-looks-in)). A black and white sensor has no colour filters that could bleach.
- **The picture gets darker towards its left and right edge,** and nothing evens that out yet (Q-100).

Heat and cold move the focus, because the metal round a lens [grows more than its glass](https://www.edmundoptics.co.uk/resources/application-notes/optics/an-introduction-to-passive-athermalization/).
Between a goggle in the snow and one in the desert the cameras go from *-15 to 74 °C*. At either end the sensor would stand *6 to 15 µm* from where it
belongs. In the heat the cameras would focus at *3.4 to 6 m* instead of 12 m, and blur far things over *one to two and a half pixels* of the night picture, with the shorter lens over two thirds of that. Lenses for outdoor
cameras are often built to cancel this; whether these are, their maker doesn't say. The first samples have to show it (Q-84).

The wide view costs light. Against the old 12 mm f/1.4 lens a square degree of the scene lands on half the sensor area behind the longer one, and on less than a fifth behind the shorter.
f/1.0 lets in twice as much, and small lenses like these may lose *a fifth* in their glass. That is *0.8* and *0.3 times the light*. For the same piece of the scene the signal stands nearly as far above
the noise with the longer one as with the old lens, and *1.6 to 1.7 times* less far with the shorter.

## Close work

An AN/PVS-31A is turned by hand to 45 cm for a map or a knot. Our cameras sit behind sealed windows and have no ring to turn, so each window has a flap instead, and
the two flaps do different things (D-83, [picture](aiming.md#iron-sights-and-the-flaps)):

![Bars that show at which distances things are sharp: from 6 m on with the flap open, from 42 to 45 cm through the near lens, from 1.8 m on through the small hole, and an AN/PVS-31A focused far from 27 m on and turned to 45 cm from 44 to 46 cm](assets/img/optics-near.png)

- **Near lens, in the left flap.** A weak spectacle lens of +2.25, as in reading glasses. Hands, maps and a weapon's controls are sharp *42 to 45 cm* ahead of the goggle and nearly so from 41 to 47, which is
  *50 to 56 cm* from the eyes, and hardly any light is lost.
- **Small hole, in the right flap.** 1.5 mm wide. Everything is sharp *from 1.8 m on*, and the front sight of a rifle nearly so, but only *a thirtieth* of the light gets through. That is for
  [iron sights](aiming.md#iron-sights-and-the-flaps), or for the ground at one's feet with the goggle's own infrared light on.

All of this is for the longer lens. With the shorter one more is sharp, by the measure of its coarser night picture: from 3.3 m on with the flap open, *40 to 48 cm* through the near lens, and from 1.2 m on through the hole,
which then lets a twelfth of the light in.

With one near lens closed, the left eye sees what is near and the right eye what is far. Contact lenses are worn that way too, as
[monovision](https://en.wikipedia.org/wiki/Monovision). Both flaps fit either side, on one screw each, so someone who aims with the left eye swaps them, and someone without iron sights
puts a near lens before both eyes.

The rims of the picture are softer. A flat map at 45 cm is blurred over *less than a pixel* of the night picture in the middle, *four to five* at 20° and *nine* at the left and right edge.
Heat doesn't fit what is so near: the thermal camera sits 31 mm beside each low-light camera, so a warm hand glows *4°* beside itself. For close work the goggle is set to low light only (SYS-3).

{: .guess }
Ray traced in [`near.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/near.py), in light from 486 to 850 nm. Not tried yet. Which strength suits is a matter of arms and
habits, and ready-made reading glasses held before the first camera will tell (Q-92). Steiner sold the same idea for the PVS-31's own lenses, sharp at 20 to 24 inches:
the [Refocus Lens](https://www.steiner-optics.com/node/314), since ended.

The lens is an ordinary one of Trivex, *from $30* at [Zenni](https://www.zennioptical.com/trivex), with a hard coat, cut round to 20 mm by an optician and glued into the flap. Trivex is [as hard to break](https://www.hoyavision.com/en-us/phoenix-white-paper) as the polycarbonate that stood here until
2027-01-01, and [fuel](toughness.md#what-fuel-and-cleaners-do) doesn't attack it (D-142). The lens stands in front of the sapphire window, outside every seal, so a scratched one costs a flap and no water gets in.

## SiOnyx XRB-1350S option

SiOnyx answered the quote request on 2026-12-15 (Q-5): sold direct to an individual (the
XRB-1350S, or the aerospace-grade XRB-1350), EAR99, 90 us readout to line out, raw 10-bit MIPI and external
sync available, interface documents under NDA only. The full comparison is in section 4.4 of the study.

| | IMX585 mono | XRB-1350S |
|---|---|---|
| Lens for 40 deg | 12 mm f/1.4, 2/3" | 16 mm f/1.4, 1" |
| Signal per sensor pixel, same f-number | 1 | about 2.7x from geometry, times an unmeasured NIR factor |
| SNR at 1 mlux, equal resolution | 1 | *about 2.5-3.4x* |
| Resolution on the display | 36 px/deg | 30.6 px/deg |
| Display fit | 1:1 | 1.226x scaler into the same 1440x1080 window |
| Lens mass, each | 75 g (Kowa LM12JCM) | 140-150 g (Kowa LM16HC) |
| Power | 0.7 to 0.9 W ([Sony](power.md#budget)) | 1.1 W |
| Price each | $100-280 | Quoted, not published here |

Proposed (D-21): read the NDA and the interface document, then buy one core and test both sensors side by side
at night (Q-25 to Q-27).

The table is for the old 40 degree picture and for the bare core. In the wide goggle the core would need a lens of *8.4 mm*, and those on sale for its larger sensor
[open to f/1.4](https://www.baslerweb.com/en-sg/shop/kowa-lens-lm8hc-f1-4-f8mm-1) and are far too heavy for this head unit.

### The one that comes with a lens

{: .guess }
Found on 2026-12-23. What SiOnyx states is on its [public sheet](https://cdn.shopify.com/s/files/1/0146/9199/1616/files/SIONYX_Production_Camera_Module_Lensed_Monochrome_Color_Spec_Sheet_R2_-_2024.02.07.pdf).
What it would see is calculated, in [`sensors.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/sensors.py). SiOnyx shows no curve of its sensor's response, so these
figures go from that of our IMX585 to that of [another sensor made for the night](https://fairchildimaging.com/hubfs/Product%20Briefs/HWK1411_NOV2024_VF.pdf).

These pages used to say that SiOnyx's camera is too heavy for this goggle. That holds for the core with a C-mount lens. SiOnyx also sells the same core with a small lens of its own,
the **XRB-1350-S65**, and that one is as large and as heavy as our camera:

| | Ours: IMX585 behind 8.45 mm f/1.0 | XRB-1350-S65 |
|---|---|---|
| Picture | 72 x 45° | 65° wide and *52 to 54°* high, if the sheet means the width (Q-89) |
| Pixels per degree, by day and at night | *42 to 51*, of which the screen shows 37, and *21 to 25* | 20 |
| Opening of the lens | 8.45 mm | *7.5 mm*, f/1.28 |
| Electrons in a pixel and picture in clear starlight, and its own noise | *1.0*, 1.4 | *1.6 to 2.4*, 1.2 |
| From the back of the board to the front of the lens | 32.1 mm | *Under 32 mm*: with a housing round it, it is 32.0 |
| Board | 23.4 mm square | 23.75 mm square |
| Weight | *29 g* with its cell and window | Under 31 g with a housing round it |
| Power | 0.7 to 0.9 W ([Sony](power.md#budget)) | 1.1 W |
| Made for | -30 to 85 °C | -40 to 65 °C; the cheaper grade -20 to 55 °C |

In clear starlight the tubes of an AN/PVS-31A make use of *2 to 3 times* as much light as this camera does, instead of *4 times* as much as ours, and *11 times* with our shorter lens ([every kind of
night](pvs-31a.md#in-the-dark)). The price is sharpness by day and by moonlight, 20 pixels per degree instead of 37, and 3.5° at each side of the screens that stay dark.

What it would change in the goggle:

- **Housing.** The outside stays. The head of its lens is *19 to 21 mm* wide, read off the photograph on the sheet. That goes through the housing's openings of 23.4 mm.
  How it is fastened, and the window's cap, would be drawn again.
- **Main board.** It wants 3.3, 1.8 and 1.2 V and has a flex with a 48-pin Hirose connector of its own. A small board between that and our camera flex would make them from the
  3.8 V that is there. It draws *0.33 A* of that, a little more than the 0.3 A that board A plans for.
- **FPGA.** Its 1280 x 1024 pixels are fewer than the night picture that is taken already, so numbers and tables change and the path doesn't. Open is how fast its rows come: the
  FPGA holds 90, so they have to come over nearly the whole time between two pictures, or wait in the LPDDR4 (Q-26).
- **Heat.** In the desert our housing gets *74 °C* warm, 9 °C more than this one is made for.

So this is the one to test (D-81), beside the IMX585, on the same night (Q-27). It needs no other lens for that, and with SiOnyx's development kit no FPGA either. Nothing in the
goggle has to be drawn again before that test has shown the difference.

## What to expect at night

{: .guess }
Worked out on 2026-12-23, not measured. The light is from [how bright a dark sky is](https://smtn-002.lsst.io/) and from the moon's colour, the sensor from
[an astronomy camera that has it](https://us.zwoastro.com/products/asi585mc-mm) (0.7 electrons of noise in each pixel), and what the noise reduction does from the
[simulation of the FPGA](picture-path.md#by-starlight). The method is in [`night.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/night.py). To be
measured in stage 1 (Q-12).

| Night | On the ground | Electrons in a pixel and picture | Signal over noise in one picture | As the eye averages | With noise reduction | What is seen |
|---|---|---|---|---|---|---|
| Full moon, high up | 100 mlx | *44 to 51* | *6.7* | *16* | not needed | Clean |
| Quarter moon | 10 mlx | *4.9 to 5.5* | *1.9* | *4.7* | *8* | Clean with noise reduction, grainy without |
| Clear, no moon | 1 mlx | *1.0* | *0.6* | *1.4* | *2.5* | Trees, fences and animals, but grainy and without small things |
| Clouds, no moon | 0.2 mlx | *0.2* | *0.1* | *0.3* | *0.6* | Next to nothing: heat, or our own infrared light |

These are single pixels, 2 x 2 of the sensor's, looking at grass or bare ground. At 5 a thing is clear, at 2 just visible; larger things show at less, because the eye adds up
the pixels they cover. Each pixel gets the same behind [either lens](#the-lens), but behind the longer one the same thing covers 2.7 times as many of them.

![Signal over noise against the light on the ground: one picture, as the eye averages, and with noise reduction](assets/img/optics-night.png)

**A head that is still sees more.** Then the cameras can expose for two or four pictures at a time (D-82), and with noise reduction the signal stands *4.6* instead of *2.5* times above the
noise in clear starlight, and *1.4* instead of *0.6* times under clouds: trees and fences show, where there was next to nothing. What moves by itself gets less out of it
([picture path](picture-path.md#longer-exposures-while-the-head-is-still)).

**This page and the study used to be too hopeful.** They expected a few tens of electrons at a quarter moon and a few in starlight. It is about 5 and 1, so noise
reduction is needed from the first build (Q-13). In clear starlight it is worth *8 times* the light, and *20 times* with longer exposures while the head is still.

**A warm camera sees a little less.** In a warm sensor electrons come up without any light. ZWO has [measured](https://www.zwoastro.com/product/asi585mc-mm-pro/) 0.12 a second in a pixel of this one at 20 °C, and 0.51 at 30 °C.
*On a night of 20 °C our sensor is at 50 °C. That adds 0.4 electrons to the 1.0 of clear starlight, and 7 % to the noise. On a night of 35 °C it is at 64 °C, and they are 2.3, more than twice as many as the
starlight brings, with 34 % more noise.* Noise reduction averages that away too, but not what differs from one pixel to the next (Q-87). A soft pad between the
sensor's cover glass and the metal before it would take away only a fifth of these electrons, and [press the sensor out of focus](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/ONSHAPE.md#left-for-the-next-version).

It is not an image tube, which makes better use of the night the darker it is: [how much, against the AN/PVS-31A](pvs-31a.md#in-the-dark).

**At night the cameras add 2 x 2 pixels, and nothing moves.** The FPGA lays each of these larger pixels over the four places it stands for, so the tables that put
everything in its place are the same by day and by night ([picture path](picture-path.md)). It averages up to 16 of these pictures, each moved to where the head has
turned meanwhile (D-77), and this adds 0.09 ms. It also adds up the brightness of every picture, and the microcontroller sets exposure and gain by that sum (D-76).

## Two sensors (final unit)

Both sensors run from one sync source so both eyes see the same instant (LL-5, Q-7). In the goggle that source is the FPGA: it drives
`XVS` and `XHS` of both sensors, and times the displays and the thermal core from the same counter (D-44). A camera's first 8 pictures aren't
steady yet, so they are not shown, and when one camera sends nothing, the heat goes on in both eyes (D-99).

## Board B

A purchased module at first, on the bench. In the goggle, board B is 23.4 mm square with the sensor on the front and three regulators and a flex
connector on the back ([boards](boards.md)). It is screwed to the camera cell, which holds the lens. The lens is focused and squared
to the sensor on the bench, once, and the two stay together as one camera module, which slides into the housing from behind. Revision 0.1 is drawn and routed in
[`hw/sensor-board/`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/sensor-board/README.md); nothing has been ordered.

![Board B, front and back](assets/img/boards/sensor-board.png)

- Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf) for the colour version is public, so its non-disclosure agreement is not needed for the board (D-42). Lands,
  supplies and their order agree with it. Only the list of all registers is missing there.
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
| A grey target is clear to | *44 m*, 34 m at the picture's edge | *124 m* |
| It is just visible to | *99 m* | *275 m* |
| At a tenth of the power, clear to | *14 m* | |
| With [noise reduction](picture-path.md#by-starlight), clear if it holds still | *140 m* | *400 m*, where a person is hardly two pixels wide and six high |

{: .guess }
The LED and lens figures are from the makers. The distances are worked out in
[`mechanical/optics/illuminator.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/illuminator.py) for one
picture with no other light, from my estimates of the sensor at 850 nm. "Clear" is a signal five times the noise, "just visible" twice.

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

The lens, the night picture and what warmth does to them can be tried on a Raspberry Pi 5 before the FPGA's kit is bought ([in what order](bench.md#what-to-buy-first), [and how](evening.md)).

- [ ] Module streams over CSI-2 into the dev kit at the crop and binning above. The FPGA counts the rows of every picture and reads out of it which exposure and mode it was taken with
  ([bench](bench.md#the-first-time-on)).
- [ ] Black level and bad pixels characterised, and the sensor's own pattern when it is 55 °C warm (Q-87).
- [ ] The camera's rows timed by the FPGA's 148.5 MHz (D-74): all of them at 60 Hz, then only those that are shown, each read more slowly (D-93, Q-98).
- [ ] Both lenses measured: how large they draw, how sharp they are, by daylight and by the illuminator's, and how wide their heads are (Q-34).
- [ ] An evenly lit wall through each: how dark do the edges get, and does the picture reach 36° (Q-100)?
- [ ] Both on a far chart with the camera at -20, 25 and 75 °C: do they stay in focus (Q-84)?
- [ ] Signal to noise measured at 10 mlux and 1 mlux scene illumination (Q-12), [with a bulb](bench.md#what-it-has-to-prove).
- [ ] Noise reduction tried standing and walking: is the near ground still clear (Q-88)?
- [ ] One, then three pulses on `XVS` left out: is the picture 2.0 and 4.1 times as bright, and does it come once (Q-90)?
- [ ] Illuminator beam and range compared with the table above, and its strength at 0.2 m measured.
- [ ] No bands in the picture with the illuminator dimmed to a tenth by the FPGA's pulses.
- [ ] If the XRB-1350-S65 is bought: side-by-side night test against the IMX585 (Q-27), then D-21 settled.

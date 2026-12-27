---
title: Architecture study
nav_order: 2
---

# Fusion goggle architecture and component selection study

Revision H, 2026-12-24. Status: configuration chosen, nothing built or measured yet.

**Revision H puts the lens right** (4.1, 4.2 and 4.4). The f/1.0 board lens that revision E took for one of 6 mm has 8.45 mm by its maker's data sheet, and its shorter sister 5.1 mm
([the lens](low-light.md#the-lens)). The longer one gathers *2.7 times* the light of the shorter from the same thing and shows 72 x 45 degrees instead of 72 x 49. With it the tubes of an
AN/PVS-31A make use of *4 times* as much light in clear starlight as our camera, not *8 times*, and SiOnyx's camera with its own lens would be worth *1.2 to 2.2 times* the light there, not *2 to 4 times*. Both
lenses are to be tried outside at night before one is chosen ([D-97](decisions.md)).

**Revision G corrects 4.4 on one point.** SiOnyx sells its night camera also with a small 65 degree lens of its own, the XRB-1350-S65, as long and as heavy as the goggle's
camera ([what is known](low-light.md#the-one-that-comes-with-a-lens)). So it could go into the goggle, and that is the one to test ([D-81](decisions.md)). What 4.4 says about lens, mass
and layout holds for the bare core with a C-mount lens. Compared with the tubes of an AN/PVS-31A, it would cut their lead in starlight from *8 times* the light to *2 to 3 times*.

**Revision F corrects how much light there is at night** (4.2 and 4.4). Worked out from the measured brightness of a dark sky, the sensor collects *six to ten times less* than the
earlier revisions guessed: at a quarter moon about 5 electrons in a pixel and picture behind the goggle's lens, in clear starlight about 1. So noise reduction over several
pictures is needed from the start. It is written and simulated ([picture path](picture-path.md#by-starlight)), and with it a quarter moon is clean and clear starlight grainy. The
SiOnyx core's lead in starlight grows to *2.5 to 3.4 times*. The choices stay as they are.

**Revision E, 2026-12-22, changed the goggle's layout.** After the eyepieces were ray traced, Aaron chose one wide unit: 1.03" screens
behind pancake lenses close to the eyes, with both cameras and the thermal core on the brow
([D-29](decisions.md)). On 2026-12-23 Aaron moved the cameras down to eye height, in front of the screens ([D-59](decisions.md)), and asked for a
goggle that can be aimed with, that survives any climate, and that meets or beats the AN/PVS-31A. The sections below still reason about the two-tube layout and are kept as the record. Where they
disagree with this table, the table and the pages it links to hold.

| Section | It says | Now |
|---|---|---|
| 1, 2, 2.1 | 40 x 31 degrees, 1440 x 1080 pixels shown 1:1, no scaler | 72 x 45 degrees, or 72 x 50 with the shorter lens, scaled and lens-corrected onto a 2560 x 2560 screen ([Display and optics](display-optics.md)) |
| 4.1, 4.2 | 12 mm f/1.4 lens, the middle of the IMX585 | f/1.0 and 8.45 mm, or 5.1 mm, the whole sensor. *1.0 to 1.1 times the noise* for the same piece of the scene, or *1.6 to 1.7 times* ([Low light](low-light.md)) |
| 4.4 | The SiOnyx core with a 16 mm C-mount lens | That lens is too large and too heavy for the wide goggle. The XRB-1350-S65, the same core with a small lens, is not (D-81) |
| 5.1 | Sony ECX335S over LVDS. The 1.03" screen "not for v1" | SeeYA 1.03" over MIPI DSI, two ports of four lanes each (D-31) |
| 5.2, 14 | 16-18 mm eyepiece, custom from catalogue lenses, $300-800 a pair | Pancake lens, 15 g. *$10,000-18,000* for a first custom pair, or ready-made ones on their screens at $569-595 each ([Cost](cost.md)) |
| 6.2 | Only a few rows of delay in the FPGA | *45-65 rows, 0.3-0.5 ms*, because of the lens map ([Processing](processing.md)). Still far under 5 ms |
| 8.1, 9.3, 10.3 | One rigid pod per eye with lens, sensor, screen and eyepiece in line | Cameras and thermal core fixed in one housing, level with the eyes. The pods behind it hold only screen and lens ([Mechanical](mechanical.md)) |
| 8.2 | Thermal 29-44 mm beside each eye's camera | 31 mm. The cameras stand 84 mm ahead of the eyes, so near things look a little larger ([Display and optics](display-optics.md)) |
| 9.1 | The prototype's Boson 320 with its common 13.8 or 18 mm lens, 16 or 12 degrees of the field | With one of 6.3 or 4.3 mm, 34 or 50 degrees, because the FPGA has little or no room for the longer ones ([Thermal channel](thermal.md#which-lens-the-stand-in-should-have)) |
| 10.1 | 5.4-6.2 W, about 6 h on two cells | *6.2-8.7 W, 6.9-10.0 h* on four, in a warm room ([Power](power.md)) |
| 10.2 | 580-610 g head unit | *445 g* as modelled, balanced 66 mm ahead of the eyes |
| 10.3 | Splash level, no window before the thermal lens, target under 80 mm forward | 20 m of water, a window before every camera ([Toughness](toughness.md)) |
| 11 | Six boards | The same six, with sizes from the model. In the goggle, board C is a flex ([Electronics and boards](boards.md)) |
| 13 | $10.5-13k | *$17-21k* with ready-made lenses, sealed for 20 m of water ([Cost](cost.md)) |

Revision D, 2026-12-15, added SiOnyx's answers to the quote request and a head-to-head comparison of the
XRB-1350S core with the IMX585 (4.4); it did not change the chosen configuration. Corrected 2026-12-22: lens
masses in 4.4 replaced with catalogue figures, the starlight SNR range widened, and the Boson+ mass, the
display's link and power, and the head-unit mass replaced from datasheets and the first layout (5.1, 10.1,
10.2).

**Decision (Aaron, 2026-12-14): build the most capable system. The final unit is binocular with a new Teledyne
FLIR Boson+ 640. A monocular prototype with cheaper hardware comes first where it teaches something.** The
original $3-6k parts target no longer applies. Revision A's imported-core analysis is kept as the fallback.

How to read the numbers: **[V]** means checked against a vendor or distributor page on 2026-12-13/14 (links in
section 16). **[Q]** means stated by the vendor in reply to a quote request, with the date. **[E]** means an
engineering estimate or a figure from memory of a datasheet that must be confirmed against the current datasheet
before it is designed in. Anything unmarked is arithmetic from the marked inputs.

## 1. Summary

The build is feasible. Every original target is met except cost, which Aaron has chosen to raise in exchange
for the Boson+ core and a binocular unit:

| Target | Verdict | What to change |
|---|---|---|
| 640x480-class LWIR at 30/60 Hz | Feasible | Chosen: one new Boson+ 640 with the 50 degree (9.2 mm) lens, $5,580 [V], feeding both eyes. Fallbacks: an imported 640x512 12 um core (about $1.3k [V] before duty) or a used Boson 640 ($1.0-2.6k on eBay [V]). |
| Best starlight CMOS | Feasible, with honest limits | Sony IMX585 mono is the best sensor an individual can buy off the shelf. It is clean to roughly quarter-moon with noise reduction over several pictures. It is not a Gen 3 tube; under overcast starlight it needs the IR illuminator or the thermal channel. |
| Micro-OLED with eyepiece | Feasible | Sony ECX335S 0.71" 1920x1080, $238-399 [V]. The eyepiece is the largest optical risk. |
| Under 20 ms glass to glass | Feasible: under 5 ms low light, about 7-8 ms thermal | Requires an FPGA streaming pipeline with no frame buffer in the low-light path, and the Boson+ slaved to display sync. A Jetson/RK3588/Pi-class SoC cannot do it. |
| Helmet weight | Feasible: about 580-610 g binocular head unit | The monocular prototype is about 340-480 g. Battery goes on the back of the helmet as a counterweight. |
| 4+ h battery | Easy | About 5.4-6.2 W binocular. Two 21700 cells give about 6 h; four give 12 h. |
| $3-6k parts | Not met by choice: about $10.5-13k for the whole programme | The Boson+ alone is $5,580. The monocular prototype stage costs about $3.1-4.8k of that and nearly all of it carries into the final unit. |
| US-individual legal | Yes | All parts can be bought and owned. The 60 Hz thermal core (any brand) and the finished goggle cannot leave the US without a BIS licence. |

Final configuration: binocular low light, single thermal fused into both eyes (the ENVG-B arrangement). One
Boson+ 640 with the 9.2 mm (50 degree) lens on the centreline; per eye an IMX585 mono cropped to 2880x2160 and
binned to 1440x1080, an ECX335S showing a 1440x1080 window at 1:1, and an eyepiece; one Efinix Titanium Ti180
FPGA with LPDDR4 for both channels; small MCU for control; IMU; remote battery pack.

Prototype configuration: one eye of the above, with a used Boson 320 ($340-380 [V]) standing in for the Boson+
on the same connector. Section 9 says what each stage is for.

Still open: whether to pursue the SiOnyx XRB-1350S core. SiOnyx quoted it on 2026-12-15 (EAR99, raw
10-bit MIPI, external sync, documents under NDA). Section 4.4 compares it with the IMX585 and proposes testing
both in the prototype (D-21).

## 2. System architecture

```
                    +-------------------- head unit ---------------------+
 LWIR lens 9.2mm -> | Boson+ 640x512 ------CMOS parallel 16b-----+       |
                    |        ^ ext sync                          v       |
 NIR/vis lens  ---> | IMX585 mono --MIPI CSI-2 4 lane--> [ FPGA Ti180 ] --LVDS--> ECX335S --> eyepiece --> eye
 12 mm f/1.4        |                                    | LPDDR4 (TNR, thermal FB)   |
                    |   IMU (gyro) --SPI--> [ MCU ] <--UART/I2C/SPI--> FPGA           |
                    |   buttons/encoder ----^   ^---- core UART, sensor I2C, OLED SPI |
                    +------------------------------^---------------------------------+
                                                   | 2S Li-ion, 6.0-8.4 V, cable
                                            [ rear battery pack: 2x 21700, protection, gauge, USB-C charge ]
```

The final unit has two copies of the low-light sensor, display and eyepiece, one per eye, on the same FPGA. The
thermal core is shared.

Principles:

1. **The low-light channel is the primary image and is never frame-buffered on its way to the eye.** The sensor
   is the timing master for the display. Pixels go sensor, line buffers, panel.
2. **Thermal is a registered overlay.** It is asynchronous, lower resolution and slower, so it lives in a frame
   buffer and is warped into the low-light frame each display frame.
3. **Unity magnification, about 40 degrees horizontal.** Same as ENVG-B. Anything other than 1.00x makes walking
   unpleasant.
4. **Control is separate from video.** A microcontroller owns UI, core configuration, calibration storage,
   battery and firmware update. The FPGA owns every pixel.

### 2.1 Why 1440x1080, not 1920x1080

A 16:9 window at 40 degrees wide is only 23 degrees tall, which is a letterbox. Using the centre 1440x1080 of
the panel (11.85 x 8.99 mm) gives 40 x 31 degrees and a clean set of ratios:

| Item | Value |
|---|---|
| Display window | 1440x1080 of ECX335S, 11.85 x 8.99 mm, diagonal 14.9 mm |
| Eyepiece focal length for 40 deg H | 5.93 / tan 20 = 16.3 mm (use 16-18 mm; 18 mm gives 36.4 deg) |
| Angular resolution | 36 px/deg, 1.7 arcmin/px, about 20/33 |
| IMX585 crop | 2880x2160 of 3840x2160 (8.35 x 6.26 mm, diagonal 10.4 mm), 2x2 binned to 1440x1080, effective pixel 5.8 um |
| Low-light lens for 40 deg H | 4.18 / tan 20 = 11.5 mm. A 12 mm lens gives 38.4 deg. A 2/3" lens (11 mm circle) covers the crop. |
| Thermal lens | Boson+ 9.2 mm compact (catalogue 50 deg [V]) on 640x512 12 um gives 45.3 deg H paraxial. The 40 deg window uses the centre 558 px, leaving 41 px each side for registration and parallax shifts. |
| Thermal upscale | 558 to 1440 px, 2.58x |

The low-light channel maps 1:1 from binned sensor pixel to display pixel, so it needs no scaler. Set the
eyepiece focal length to the lens focal length times (display pixel 8.23 um / binned pixel 5.8 um): a 12 mm lens
wants a 17.0 mm eyepiece for exactly 1.00x.

## 3. Thermal channel

### 3.1 Candidates

| Core | Array | Rate | NETD | Interface | Mass, power | Price | Latency | Notes |
|---|---|---|---|---|---|---|---|---|
| Teledyne FLIR Boson+ 640 (22640Axxx) | 640x512, 12 um | 60 Hz, 30 selectable | 20-30 mK class [V, pages disagree] | CMOS parallel 1.8 V, USB2; MIPI on some SKUs | 7.5 g lensless, about 1.0 W [V] | $5,580 pro grade with lens [V] (OEMCameras, GroupGets) | about 6 ms CMOS/MIPI [V, FLIR] | Best image and only core with documented low latency. External sync input [E]. US made. |
| FLIR Boson 640 (20640Axxx), used | 640x512, 12 um | 60 Hz | under 50-60 mK | CMOS parallel, USB2 | 7.5 g lensless, 0.5-1.55 W [V] | $970-2,600 used or open box on eBay [V] | 24-25 ms [V, datasheet] | Many are pulled from automotive ADK housings (GMSL). Confirm the bare core and its connector are intact. No warranty. |
| InfiRay Micro III / Micro IIIS 640 | 640x512, 12 um | 50 Hz | 40-50 mK [V] | MIPI on the "S", plus DVP/BT.656/USB variants | 20 g, under 0.7 W, 26x26x22 mm [V] | $1,300 at quantity 1 [V, Made-in-China listing; confirm it is the 640 price] | Not published | SDK and protocol documents are downloadable. 50 Hz against a 60 Hz display is awkward (see 6.3). |
| iRay/InfiRay "Mini2 640" class | 640x512, 12 um | 30/60 Hz [V] | under 40-50 mK [E] | USB, MIPI, CVBS, GMSL [V] | under 8.6 g bare, 21x21 mm [V] | $399-2,920 across the family [V]; expect about $900-1,500 for 640 with lens [E] | Not published | Boson form factor. Lenses 4-60 mm including 9 and 13 mm [V]. Best fit on paper. |
| Seek Mosaic, FLIR Lepton 3.5 | 320x240, 160x120 | under 9 or 27 Hz | | | | $200-500 [E] | | Too coarse and too slow for a goggle. Useful only as a bench stand-in. |

### 3.2 Recommendation

Chosen: Boson+ 640, 9.2 mm compact 50 degree lens, 60 Hz. FLIR lists that lens in standard, shutterless and
radiometric variants [V]; take the exact part number from the distributor. The price checked was $5,580 for the
professional-grade 14 mm variant (22640A032-6PAAX) at OEMCameras [V]; the 50 degree one costs [$5,847](https://www.oemcameras.com/products/22640as50-htm) (2026-12-25, Q-1),
and ask what the industrial grade ($6,696 [V] for the 14 mm) buys in NETD, since "most capable" may justify it. GroupGets and OEMCameras
both sell to individuals with a US shipping address; expect an end-use statement.

Order points to settle:

- Lens: 50 degree (9.2 mm). The 32 degree lens is narrower than the display and cannot be used.
- Interface: the standard core gives 16-bit parallel CMOS at 1.8 V on the 80-pin Hirose connector [E]. That is
  what the FPGA wants. Do not buy a USB-only or MIPI-carrier bundle unless the bare connector stays accessible.
- Take raw 16-bit (pre-AGC) output and do AGC in the FPGA, so thermal contrast is tuned for fusion.
- External sync slave mode is listed for the Boson+ in datasheet rev 114 ("frame timing slaved to an external
  pulse train") [V, 2026-12-22]. The 7-8 ms figure depends on it; the delay in slave mode still has to be measured.
- The core is $5,580 of irreplaceable hardware. FLIR states the Boson+ shares its mechanical, electrical and
  video interface with every Boson [V], so the adapter board and gateware are developed on a used Boson 320
  ($340-380, 60 Hz, eBay [V]) and the Boson+ is bought and fitted only once rails, levels and sync are proven.

Keep the thermal interface on its own small adapter board (section 11) regardless, so the main board is not tied
to one core.

Fallback, if the Boson+ is dropped: buy one imported 640x512 60 Hz core with a 9 mm lens and measure its
latency before layout, or a used Boson 640 (US origin, documented, 25 ms pipeline delay). Things to pin down
with an import seller before paying: 640 (not 384) at the quoted price; true 60 Hz; which digital
interface is populated and whether raw 14/16-bit is available on it; shutter or shutterless; connector part
number; whether external frame sync exists.

### 3.3 Things that do not move

- A microbolometer has a thermal time constant of about 8-12 ms [E]. Fast head turns smear the thermal image
  whatever the electronics do.
- Shuttered cores freeze for about 0.3-0.5 s every few minutes for flat-field correction. Prefer shutterless or
  trigger the correction manually.
- LWIR does not pass through glass or polycarbonate. The thermal lens is its own front window (germanium or
  chalcogenide with a hard carbon coat).

## 4. Low-light channel

### 4.1 Candidates

| Sensor | Format | Pixel | Rate | Interface | Price | Notes |
|---|---|---|---|---|---|---|
| Sony IMX585-AAMJ1 (mono), STARVIS 2 | 1/1.2", 3840x2160 | 2.9 um (5.8 um binned) [V] | up to 90 fps [V] | MIPI CSI-2 4 lane | Module about $70-280 [V, RMB 500-2000]; InnoMaker CAM-IMX585-Mono on Amazon US, Soho Enterprise SE-SB8M-IMX585, Leopard LI-IMX585 | Recommended. Mono version has no Bayer filter and no IR-cut, which is worth about 2-3x in signal at night [E]. Bare sensor is stocked by Framos and LCSC for a later custom carrier. |
| SiOnyx XRB-1350S core (XQE-1350 black silicon) | 1", 1280x1024 | 9.5 um [V] | 30-120 fps [V] | MIPI CSI-2 4 lane, 400 MHz; UART and I2C control [V] | Quoted 2026-12-15, sold direct to an individual; figure not published here | 23.75 mm square board, under 7 g, 1.1 W, rated 0.5 mlux [V]. Much better response at 850-1050 nm where night-sky glow is. US made, EAR99 [Q]. 90 us readout to line out; on-board pipeline can be bypassed for raw 10-bit; external sync; ICD under NDA only [Q]. Compared head to head in 4.4: test both in the prototype. Also sold with a 65 degree lens f/1.28, 25 mm square, 32 mm long and under 31 g in all [V] (revision G). |
| Sony IMX662 / IMX462 | 1/2.8", 1920x1080 | 2.9 um | 60-90 fps | MIPI 2/4 lane | $20-80 [V] | Same pixel as the IMX585 with a quarter of the area. A cheap bench stand-in, and it works with small light M12 lenses. |
| Sony IMX678 | 1/1.8", 4K | 2.0 um | 60 fps | MIPI | $35-125 [V] | Smaller pixel, worse at night than IMX585. |
| Gpixel GSENSE400BSI/2020BSI (sCMOS) | 1.2-2", 4 MP | 6.5-11 um | 24-48 fps | LVDS | $1.5-4k [E] | Best silicon available, but slow, power hungry and expensive. Rejected. |
| Image intensifier tube, EBAPS | | | | | | Out of scope: Aaron asked for digital. Gen 3 tubes are legal to own but are a different project. |

### 4.2 What to expect at night

Corrected in revision F. With a 12 mm f/1.4 lens, 5.8 um binned pixels and a 16.4 ms exposure, the IMX585 mono collects
about 2.5-2.8 electrons per pixel per frame at 10 mlux scene illumination (quarter moon) and about 0.5 at 1 mlux (clear
starlight). That comes from the brightness of a dark sky in six colours, [measured for the Rubin telescope](https://smtn-002.lsst.io/) [V], and
the response of [an astronomy camera with this sensor](https://us.zwoastro.com/products/asi585mc-mm) [V]; the rest is
[E, to be measured]: [`night.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/night.py). Revisions A to E said "a few tens" and "a few", which was a
guess. Read noise is 0.7 e- per native pixel at high gain [V, the same camera], so 1.4 e- per binned pixel. In a single frame the signal is then 1.2-1.3 times the noise at a
quarter moon and 0.3 times in starlight. So:

- Full moon, or urban sky glow of the same strength: clean image at 60 Hz.
- Quarter moon: grainy in a single frame, clean with temporal noise reduction that follows the head's turn. In simulation that is worth 8 to 13 times
  the light ([picture path](picture-path.md#by-starlight)).
- Clear starlight: grainy even with noise reduction. Trees, fences and animals show, small things don't.
- Overcast starlight, under canopy, indoors unlit: not usable passively. Use the illuminator, or lean on thermal.

An f/0.95-1.0 lens roughly doubles the light over f/1.4 at about three times the mass. Start with f/1.4.

### 4.3 Illumination

Use LEDs, not lasers. One or two 850 nm emitters (Osram SFH 4715AS class, about 1 W optical each) behind a
35-40 degree lens, PWM dimmed and strobed in sync with the sensor exposure window. 940 nm is less visible but
the IMX585 has roughly half the response there [E]. Keep to IEC 62471 exempt/RG1 exposure limits; a diffused LED
at this power does at arm's length, a collimated one may not. IR lasers above Class 1 are restricted for
consumer sale by FDA rules and add eye-safety risk for no benefit at these ranges.

### 4.4 SiOnyx XRB-1350S against the IMX585 (added in revision D)

SiOnyx answered the quote request on 2026-12-15. Figures from that reply are marked **[Q]**. Nothing below
comes from the interface control document, which SiOnyx releases only under a non-disclosure agreement (NDA),
and nothing from it may be added to this public repository (see [export control](export-control.md) rule 3).

*Revision G:* this section compares the bare core. The version with a small lens is on the page [Low light](low-light.md#the-one-that-comes-with-a-lens), with its own figures and with
what it would change in the goggle.

**What SiOnyx said [Q]**

| Question | Answer |
|---|---|
| Price | Quoted for both variants and the kit. Sold direct to an individual, no dealer. The figures are kept out of this public repository |
| Variants | XRB-1350S: -20 to +55 C. XRB-1350 (aerospace grade): -40 to +65 C. Otherwise the same core |
| Development kit | XRB-PDK, available to an individual |
| ECCN | EAR99 |
| Latency | 90 us electronic latency, readout to image line sent out. At 90 fps, photon to photon = integration time + 90 us = 11.19 ms |
| Raw output | Yes: the on-board pipeline can be bypassed for uncompressed 10-bit MIPI |
| External frame sync | Yes |
| ICD, MIPI timing, command set | Yes, but only under NDA |

Public data used alongside it: core spec sheet [V] (1280x1024, 9.5 um, 1" 5:4, rolling shutter, 30-120 fps,
MIPI CSI-2 4 lane at 400 MHz, UART and I2C control, 3.3/1.8/1.2 V, 1.1 W typical, under 7 g, 23.75 mm square,
Hirose 48-pin 0.4 mm flex, C-mount lens, hot and dark pixels under 0.39%); XQE-1350 sensor sheet [V] (active
area 12.3 x 9.9 mm, read noise 1.2 e- rms or less, 72 dB native and 80-90 dB HDR, 10 or 12-bit ADC, 310 mW
sensor alone); development kit sheet [V] (USB-C to a PC at up to 60 fps with SiOnyx's utest software, optional
MIPI output on a standard connector, UART and I2C headers, 5 V input).

**Head to head, per eye**

| | IMX585 mono (current plan, D-7) | XRB-1350S |
|---|---|---|
| Pixels used | 2880x2160 crop, 2x2 binned to 1440x1080 | 1280x1024 (1174x881 used with a 16 mm lens, see display fit) |
| Pixel | 5.8 um binned (2.9 um native) | 9.5 um |
| Format of the used area | 8.35 x 6.26 mm, 10.4 mm diagonal | up to 12.2 x 9.7 mm, 15.6 mm diagonal (1") |
| Objective for about 40 deg H | 12 mm, 2/3" | 16 mm, 1" (Kowa LM16HC class, list EUR 419 [V]) |
| Entrance pupil at f/1.4 | 8.6 mm | 11.4 mm |
| Read noise | 0.7-0.8 e- native at high gain [V, ZWO and QHY], about 1.4-1.6 e- per binned pixel | 1.2 e- or less [V] |
| NIR response | Good for a Sony part, falling past 850 nm [E] | SiOnyx claims 2x at 850 nm, more than 3x at 940 nm and about 10x at 1064 nm against "incumbent" CMOS [V, 2013 claims against older sensors] |
| Dynamic range | Clear HDR in a single frame [V, Framos] | 72 dB native, 80-90 dB in HDR modes [V] |
| Angular resolution on the display | 36 px/deg, 1.67 arcmin | 30.6 px/deg, 1.96 arcmin |
| Latency, end of exposure to line out | under 0.1 ms [E] | 90 us [Q] |
| External sync | Slave mode exists [V, public Linux driver, Q-7] | Yes [Q], details under NDA |
| Power | about 0.5 W module [E] | 1.1 W typical [V] |
| Mass, sensor board | 8-12 g module | under 7 g [V] |
| Price | $100-280 module [V] | Quoted, not published here |
| Documentation | Sony datasheet circulates informally; register maps in open drivers | NDA only |
| ECCN | EAR99 or low class [E] | EAR99 [Q] |

#### Low-light performance

What sets the signal per display pixel at a fixed field of view is the entrance pupil area and the quantum
efficiency, not the pixel size. The display fixes the solid angle of a display pixel, so photons per display
pixel scale as D squared times QE. Pixel size and format only decide what focal length, and so what f-number,
gives that pupil.

1. **Geometry.** At f/1.4 the 16 mm lens on the XQE has a 11.4 mm pupil against 8.6 mm for the 12 mm lens on the
   IMX585: 1.78x the light per unit solid angle. Per sensor pixel the gain is (9.5 / 5.8)^2 = 2.7x, because each
   XQE pixel also covers 1.5x the solid angle of a binned IMX585 pixel. The IMX585 can close the geometric gap
   with a 12 mm f/0.95 lens (12.6 mm pupil, 1.22x more than the XQE at f/1.4), at roughly three times the lens
   mass. An f/0.95 lens that covers the 10.4 mm crop at 12 mm is a rare, heavy part; a 16 mm f/1.4 1" lens is a
   catalogue item.
2. **Spectrum.** Under a moonless sky most of the photon flux is OH airglow at 700-1100 nm and beyond, rising
   toward the infrared [E]. That is where black silicon gains and where the IMX585 falls off. SiOnyx's published
   ratios are against 2013-era sensors, and STARVIS 2 has much better NIR response than those, so the real ratio
   against the IMX585 mono is unknown. A guess for the airglow-weighted photoelectron ratio is 1.3-2x [E]. It is
   the largest uncertainty in this comparison and only a night test settles it.
3. **Read noise.** 1.2 e- per 9.5 um pixel against about 1.4 e- per binned IMX585 pixel. It matters only
   at the bottom of the range, where it does matter.

Put together for clear starlight (1 mlux), 60 Hz, 16.4 ms exposure, both at f/1.4 [E throughout, corrected in revision F]: the IMX585
collects about 0.5 e- per binned pixel (section 4.2), SNR about 0.5 / sqrt(0.5 + 1.4^2) = 0.32. The XQE collects
0.5 x 2.7 x (1.3 to 2) = 1.7-2.7 e- per pixel, SNR about 1.0-1.3. About 1.2x of that ratio is bought with the
XQE's coarser pixels; at equal angular resolution (IMX585 signal summed over 1.5 binned pixels, SNR about 0.39)
the ratio is about 2.5-3.4x. Revisions D and E took six times as much light and said 1.9-2.8x: the darker the night, the more
the XQE's lower read noise for the same piece of the scene counts. Temporal noise reduction helps both equally. At quarter
moon (10 mlux) the XQE's advantage is about 1.9-2.4x in SNR. Against an IMX585 behind an f/0.95 lens, the XQE at f/1.4 is ahead only by the
spectral factor and the read noise: 1.3-1.7x in starlight, 1.1-1.4x at a quarter moon [E].

SiOnyx rates the sensor at 0.5 mlux at 90 fps with f/1.2, and the development kit at 0.5 mlux at 30 fps with
f/1.28 [V]; the two sheets do not agree, and neither says what image quality that means. There is no equivalent figure for the IMX585.

The XQE also favours a 940 nm illuminator (D-17 chose 850 nm partly because the IMX585 has about half its
response at 940 nm). 940 nm LEDs show almost no visible glow, which matters on a head-mounted device.

Where the IMX585 is better: resolution (36 against 30.6 px/deg; in twilight and moonlight the IMX585 image is
sharper), single-frame dynamic range around street lights and headlights, a second source of supply, and an
open register map.

#### Objective size, mass and layout

| | IMX585, 12 mm f/1.4 | IMX585, 12 mm f/0.95 | XQE, 16 mm f/1.4 |
|---|---|---|---|
| Entrance pupil | 8.6 mm | 12.6 mm | 11.4 mm |
| Light per display pixel, relative, before QE | 1.0 | 2.2 | 1.8 |
| Lens mass, each | 75 g [V, Kowa LM12JCM] | 200-300 g [E] | 140-150 g [V, Kowa LM16HC] |
| Barrel diameter | 34 mm [V] | 45-55 mm [E] | 43 mm without the locking screws [V] |
| Pod length change | | +10-20 mm | +5-8 mm (longer focal length, 17.5 mm C-mount flange) |

For a matched pair the XQE adds about 130-150 g of lens over the f/1.4 IMX585 plan (290 g against 150 g) and
saves about 110-310 g against the f/0.95 plan, which is the IMX585's only route to comparable light. The first
issue of this section said 40-80 g, from estimates. In the first layout the head unit goes from about
580-610 g to about 730-770 g, over the 700 g target in MEC-1, unless a lighter 16 mm 1" lens is found. The
43 mm barrels leave 21 mm between the lenses at 64 mm IPD and 15 mm at 58 mm, so the thermal lens cannot sit
between them (8.1, Q-19): with the XQE the thermal axis goes above the low-light axes.

#### Display fit (1440x1080 ECX335S path)

The XQE's 1280x1024 5:4 frame does not map 1:1 to the 1440x1080 window (DSP-1, D-8). Two ways to fit it:

- **A. 1:1 on a smaller window.** Show 1280x1024 sensor pixels on 1280x1024 panel pixels (10.5 x 8.4 mm). For
  1.00x the eyepiece is f_obj x 8.23 / 9.5 = 13.9 mm with a 16 mm lens, giving 41.6 x 33.8 deg. No scaler and no
  added delay, but a 13.9 mm eyepiece with 20 mm eye relief is a harder design than the 17 mm one, and the
  eyepiece would be committed to this sensor.
- **B. Fractional scaler into the same 1440x1080 window and 17 mm eyepiece.** The scale is
  (f_eye / f_obj) x (p_sensor / p_display) = (17 / 16) x (9.5 / 8.23) = 1.226, so the window shows the centre
  1174x881 sensor pixels at 38.4 x 29.3 deg and 1.00x. The scaler is a 4-tap polyphase filter on a few line
  buffers (about 13 kbit per line at 1280 x 10 bit), adding about 2-3 lines of delay. Any objective focal
  length can be trimmed to exactly 1.00x this way, which also takes up the tolerance on a catalogue lens.

**Proposed: B for the prototype.** It keeps the display window and eyepiece the same for both sensors, which is
what makes testing both cheap. Revisit A when the custom eyepiece is designed (Q-21) if the XQE is chosen.

One timing consequence of B: the panel scans 1080 active lines while the sensor delivers 881. If the core reads
its full 1024 rows each frame, the used window is read in about 14 ms against the panel's 16 ms active scan,
so lines at the top of the frame wait up to about 2 ms in a FIFO (about 140 lines, 1.8 Mbit of block RAM). If
the core can window its readout to the used rows and set its line time, the mismatch goes to zero. Whether it
can is in the ICD (Q-26).

#### Latency

Under the definition in 6.1 (end of a pixel's exposure to its light leaving the display) the two sensors are
the same: 90 us [Q] against under 0.1 ms for the IMX585, then the same 0.15-0.3 ms FPGA and panel path, plus 2-3
lines for the scaler in option B. Both stay under 0.5 ms, far inside LAT-1.

SiOnyx's 11.19 ms "photon to photon" figure is integration time (1/90 s) plus the 90 us. On that definition
both sensors at 60 Hz with a full-frame exposure are about 16.8 ms, and both are below 20 ms; the mean age of
the photons in a displayed line is half the exposure plus the pipeline, about 8.5 ms for either sensor.
Exposure is the same cost for both, so it does not separate them. The XQE's extra sensitivity can instead be
spent on a shorter exposure at the same noise, which cuts motion blur.

Points for the ICD: whether 90 us holds in raw bypass (it should be shorter, if the on-board FPGA is out of
the path), and whether the exposure and readout phase are fixed relative to the external sync to within a line.

#### Power

1.1 W [V] against about 0.5 W [E] for the IMX585 module: +0.6 W per eye. The core carries its own FPGA, which
draws power even with its pipeline bypassed. The binocular total moves from 5.4-6.2 W to about 6.6-7.4 W, and
runtime on two 21700 cells (36 Wh) from about 6 h to about 4.9-5.5 h, still inside PWR-1. With the illuminator
on, about 4 h; the four-cell pack (Q-23) becomes the safer choice. The extra heat is in the eye pods, next to the
sensors, so give each core a path to the housing; dark current doubles every 6-8 C [E].

#### Cost

| | IMX585 | XRB-1350S | XRB-1350 (aerospace) |
|---|---|---|---|
| Prototype, one core | $100-280 | Quoted, not published here | Quoted, not published here |
| Final, two cores | $200-560 | Twice the quote | Twice the quote |
| Lens, each | $120-350 [E] | about $300-500 [V, E] | same |
| Custom sensor carrier (board B) | 6 layer IMX585 carrier to design and build | Not needed: the core is the sensor board; board B becomes a flex adapter with sync | |

**Grade: XRB-1350S** *(superseded by D-81: the goggle has to work from -40 C)*. -20 to +55 C covers a personal head-mounted device in winter and summer; the sealed
housing will run 10-15 C above ambient [E], which is the limit to watch in a hot summer. The aerospace grade
buys -40 C and +65 C, which this project does not need.

#### Ti180 MIPI input and gateware

The FPGA, the board partition and the binocular resource picture do not change. The XQE uses the same 4-lane
CSI-2 receiver as the IMX585.

| Item | IMX585 | XQE | Change |
|---|---|---|---|
| D-PHY lane rate | up to about 1.5 Gbit/s per lane, mode dependent [E] | 800 Mbit/s per lane (400 MHz DDR clock) [V] | Reconfigure the Efinix MIPI RX for the rate; well inside 2.5 Gbit/s |
| Payload at 60 Hz, RAW10 | about 0.93 Gbit/s | 0.79 Gbit/s (1.18 at 90 fps, 1.57 at 120 fps) | None |
| Data type, embedded lines, clock mode | Sony documented | Under NDA (Q-26) | Packet filter in the RX wrapper |
| Geometry | Crop and 2x2 bin in the sensor, 1:1 | Crop and 1.226x scaler (option B) | New scaler block, parameterised by sensor |
| Defects | Static map | Under 0.39% hot and dark pixels, up to about 5,100 [V] | Dynamic defect correction (3x3 outlier replacement) instead of a static map |
| Timing master (D-12) | The sensor; the display is genlocked to it | The FPGA timing generator; both cores and the Boson take its sync | Same latency if the core's phase is fixed to its sync input. Simpler for LL-5 |
| Control | Sony registers over I2C from the MCU | SiOnyx command set over UART or I2C, under NDA | MCU firmware driver only |
| Temporal noise reduction | 1440x1080 frame store | 1280x1024 frame store | Smaller |

Write the front end with the sensor as a parameter (crop, scale, defect mode, sync direction) from the start, so
the prototype can run either sensor from one bitstream build each.

On the development kit the core needs a carrier from its Hirose 48-pin flex to the kit's camera input, or the
XRB-PDK's MIPI output if its connector matches; check against the ICD before designing an adapter.

#### The NDA

- The ICD, MIPI timing and command set come only under NDA, before purchase [Q]. Reading it costs nothing and
  answers Q-26 before any money is spent, so it is the first step if Aaron wants to pursue this.
- The repository is public. The ICD cannot be added to it. The harder question is whether code derived from
  it can be: an MCU driver that implements the command set, or gateware that decodes SiOnyx-specific packets.
  If the NDA treats those as confidential, the XQE driver and front-end parameters go in a private repository
  or submodule and the public repository keeps only the generic interface. Read the NDA for that, for any clause
  restricting publication of performance comparisons (the night test results here), for its term, and for
  residuals.
- Aaron would sign as an individual. This study does not recommend signing or not signing; that is Aaron's call.

#### Recommendation

**Proposed (D-21): test both in the prototype, and choose the final unit's sensor from a side-by-side night
test.** Do not switch the binocular plan yet and do not drop the SiOnyx core.

Reasons:

1. On paper the XQE is the better night sensor by about 2.5-3.4x in SNR at 1 mlux at equal resolution with ordinary f/1.4
   glass (above),
   and D-1 asks for the most capable system. The size of that margin rests on the spectral factor, which is a
   guess against a modern sensor, and on read noise at 60 Hz, which SiOnyx states only as a maximum.
2. The price of finding out is modest next to the thermal core: one core and its development kit, a $300-500 lens
   and an adapter, most of which carries into the final unit if the XQE wins. The development kit streams to a PC over USB at 60 fps, so the night test needs no gateware.
3. The rest of the system is unaffected either way: same FPGA, same display window and eyepiece (option B), same
   latency, a modest power increase, EAR99.
4. The real costs of switching are the price of the pair, lower resolution, the NDA's effect on a public
   repository, and a single source.

Sequence, each step Aaron's to approve:

1. Ask SiOnyx for the NDA and read it (Q-25).
2. If acceptable, read the ICD for Q-26. Stop here if raw bypass or external sync turn out to be unusable.
3. Buy one XRB-1350S with its XRB-PDK and a 16 mm f/1.4 1" lens. *Since D-81: one XRB-1350-S65 with the kit, and no lens.*
4. Night test (Q-27): same site and night, IMX585 at 12 mm f/1.4 (and f/0.95 if one can be borrowed) against the
   XQE at 16 mm f/1.4, both at 60 Hz and 16.7 ms, raw frames of a grey-step target, under quarter moon and clear
   moonless sky, with sky brightness logged.
5. **Switch the final unit to two XRB-1350S if** the XQE gives at least 1.5x the SNR of the IMX585 at f/1.4,
   compared at equal angular resolution, under the moonless sky, and the NDA allows the gateware and firmware to be maintained
   sensibly. Otherwise keep the IMX585 and keep the XQE as a bench sensor.

## 5. Display and eyepiece

### 5.1 Display

| Panel | Size, format | Luminance | Interface | Price | Notes |
|---|---|---|---|---|---|
| Sony ECX335S (ECX335SN-6) | 0.71", 1920x1080 RGB, 60 Hz | 3000 cd/m2 peak [V] | LVDS, dual port, 8 data + 2 clock pairs [V, datasheet 8.3] | $238 Tindie, $399 DisplayModule [V] | Recommended. 1.3 g. Rails 1.8 V and 10 V [V]. HDMI driver boards exist for bring-up. |
| Sony ECX339A | 0.5", 1600x1200, up to 120 Hz | 1000 cd/m2 class [E] | LVDS | $150-300 [E] | 4:3 native and 120 Hz capable. A good alternative if stock exists; it needs a 12 mm eyepiece, which makes eye relief harder. |
| Sony ECX337 / ECX336 | 0.39" 1024x768, 0.23" 640x400 | | | $60-150 [E] | Too small a field stop for 40 degrees with glasses-friendly eye relief. |
| BOE/SeeYA 1.03" 2560x2560 | 1.03" | | MIPI DSI | $300-500 [E] | Needs DSC or dual-link, larger and heavier optics. Not for v1. |

At 1080p60 the pixel clock is 148.5 MHz. The link is dual port, so each pair carries 520 Mbit/s, well inside the
FPGA's LVDS rating, at the cost of twice the pairs: 10 per eye. The two clocks must arrive within 500 ps of each
other [V]. The power sequence is in section 9 of the datasheet.

For night use the panel will run at a few cd/m2, not 3000. Red or green/white-phosphor false colour, brightness
and thermal overlay colour are all just LUTs in the FPGA.

### 5.2 Eyepiece

Requirements: focal length 16-18 mm (17.0 mm ideal with a 12 mm objective), field stop at least 15 mm, eye
relief at least 20 mm for eye protection, exit pupil at least 8 mm, distortion matched to or corrected against
the objective, dioptre adjustment -4 to +2 (0.29 mm of display travel per dioptre at 17 mm).

There is no cheap off-the-shelf part that meets all of that at low mass. The plan:

1. Bench: a commercial 18 mm long-eye-relief astronomy eyepiece ($60-150, 100-200 g). Heavy but proves the image.
2. Product: a 3 or 4 element custom design from catalogue lenses (Edmund, Thorlabs) or injection-moulded PMMA
   singlets, target under 40 g. This is its own design task with a ray-trace.

The prism eyepieces sold with the Tindie display (OPE07-8X, OPE07-10X) are sized for the full 16:9 panel; their
field and eye relief are undocumented. Worth $30 to evaluate.

## 6. Latency

### 6.1 Definition

Glass to glass here means: time from the end of a pixel's exposure to that pixel's light leaving the display.
Exposure time itself (up to 16.7 ms at night) is motion blur, not delay, and no architecture removes it.

### 6.2 Low-light path (target under 5 ms)

| Stage | Delay |
|---|---|
| Sensor line readout and MIPI packetisation | under 0.1 ms |
| CSI-2 receive, black level, defect and fixed-pattern correction, gain, tone LUT | 3-5 lines |
| Spatial filter and blend with thermal | 3-5 lines |
| Clock-domain FIFO to display timing | 2-8 lines |
| LVDS and panel source driver | 1-2 lines [E] |
| Total at 15.4 us per line | about 10-20 lines, 0.15-0.3 ms |

This works because the display is slaved to the sensor: the FPGA derives the panel pixel clock from the sensor
frame timing with a PLL and keeps a fixed phase, so the rolling shutter and the rolling panel scan stay a
constant few lines apart. There is no frame buffer in this path, so there is no frame of delay. Temporal noise
reduction reads the previous filtered frame from LPDDR4 in parallel and adds no latency. Budget 5 ms to allow
for anything the panel does internally that Sony does not document.

### 6.3 Thermal path

| Stage | Boson+ | Boson (used) | Imported core |
|---|---|---|---|
| Core pipeline delay | about 6 ms [V] | 24-25 ms [V] | unknown, expect 20-40 ms [E] |
| Wait in frame buffer for next display frame | 0-16.7 ms free-running; about 1 ms if the core is slaved to display sync | same | same if it has sync, otherwise 0-16.7 ms (0-20 ms and periodic judder for a 50 Hz core) |
| Upscale, warp, blend | under 1 ms | under 1 ms | under 1 ms |
| Total | 7-8 ms synced | 26-27 ms synced | 25-60 ms |

With the chosen Boson+ slaved to display sync, both paths are under 10 ms and the 20 ms target is met with
margin. If external sync turns out not to be usable, free-running is 6-23 ms, 14 ms on average, which still
mostly meets it.

For the fallback cores the thermal layer would trail the low-light image by 1.5-3.5 degrees during a 60 deg/s
head turn. Mitigation (optional with the Boson+): put a gyro (TDK ICM-42688-P, about $4) next to the sensors and shift and rotate the thermal layer
each display frame by the head rotation accumulated since that thermal frame was captured. The warp engine
already exists for registration, so this costs one 3x3 matrix update per frame from the MCU. It removes the
rotational part of the lag, which is nearly all of it for a head-mounted device. What remains is the
microbolometer's own smear.

### 6.4 Why not an SoC

A Jetson Orin Nano, RK3588 or Pi CM5 pipeline is CSI receive to ISP to a full frame in memory, GPU composition,
then a display controller that scans out on its own vsync. That is two to four frame times, 35-70 ms, and about
25-30 ms even when carefully tuned. It also draws 5-10 W. It fails the latency target and doubles the battery.
An SoC is still useful later as a side channel for recording and streaming, fed from a second MIPI output of the
FPGA, without being in the path to the eye.

### 6.5 Measuring it

Bench rig: an LED and a hot resistor in front of the lenses, a photodiode on the eyepiece, a scope on both.
Build this first; it is the acceptance test for the imported core.

## 7. Processing platform

| Option | MIPI RX | Frame memory | Tools | Power | Price | Verdict |
|---|---|---|---|---|---|---|
| Efinix Titanium Ti180 (J484) | Hard D-PHY, 4 lane, 2.5 Gbit/s; 4 RX and 4 TX blocks [E] | Hard LPDDR4 controller [E] | Efinity, free | 1.5-2 W [E] | Dev kit TI180J484C-DK $825, 10 in stock at Digi-Key, 75 week factory lead time [V]. Device about $70-100 [E] | Recommended. Enough logic (176k LE) for two low-light channels, so binocular needs no change of device. Buy the kit now; lead time is the risk. |
| Lattice CrossLink-NX LIFCL-40 | 2 hard D-PHY, 2.5 Gbit/s | 2.5 Mbit on chip only [E]; external RAM is soft-controller work | Radiant, free | 0.3-0.6 W [E] | $25-40 device, about $150-300 eval [E] | Lowest power and 0.8 mm BGA. Fine for a fusion-only v1 without temporal noise reduction; too tight for binocular. Good fallback. |
| AMD Kria K26 / Zynq UltraScale+ | Soft D-PHY on HP banks | DDR4 on module | Vivado, free for this device | 4-6 W | $580, zero stock, 26 week lead [V] | Works, but oversized, hot, and unavailable. |
| Gowin GW5AT-138 | Hard D-PHY | DDR3 | Gowin EDA | 1-2 W [E] | $150 board [E] | Cheap; weaker tools and documentation. |
| SoC only | | | | 5-10 W | $250-500 | Rejected (6.4). |

FPGA functions: CSI-2 receive; fixed-pattern, defect and gain correction; temporal noise reduction; thermal
capture (parallel CMOS or CSI-2), frame buffer, AGC or CLAHE on 14/16-bit data, bicubic upscale and projective
warp; fusion modes (alpha blend, thermal threshold highlight, edge outline, thermal only, low light only);
symbology overlay (battery, mode, reticle for boresight); LVDS transmit; display genlock.

MCU: STM32G4/H5 or RP2350. Core UART protocol, sensor I2C, OLED SPI initialisation, IMU, buttons, battery
gauge, calibration in flash, USB for firmware and FPGA bitstream update.

## 8. Optics and registration

### 8.1 Layout

Each low-light lens sits on the axis of its eye and display, so the view through the goggle is not shifted
relative to the unaided eye. Lens axes are parallel and one interpupillary distance apart (58-72 mm adjustable).

The thermal lens goes on the centreline between the two low-light lenses, raised only as far as the barrels
force it. At 64 mm IPD the gap between two 33 mm lens barrels is about 31 mm, which may just take the Boson+
lens [E, check barrel diameter]; at 58 mm it will not, so plan for the thermal axis 20-30 mm above the
low-light axes. Baseline from thermal to each eye's lens is then about 38-44 mm.

*Superseded 2026-12-22 by layout v0.1 ([Mechanical](mechanical.md), D-24):* the Boson+ lens is 20 mm across and the
core 21 mm [V], so a 23 mm housing fits between two 34 mm barrels at every setting, with 0.5 mm to spare each side at
58 mm. The baseline is half the eye spacing, 29-36 mm, and horizontal. The raised position is only needed with the
SiOnyx core's 43 mm lenses.

In the monocular prototype the thermal lens sits directly above or beside the single low-light lens, 28-32 mm
away.

### 8.2 Parallax

Angular misregistration is baseline over distance, zero at the calibration distance.

| Object distance | 30 mm baseline (prototype), calibrated at infinity | 44 mm baseline (binocular), calibrated at infinity | 44 mm, calibrated at 10 m |
|---|---|---|---|
| 1 m | 1.72 deg (62 display px) | 2.52 deg (91 px) | 2.27 deg |
| 3 m | 0.57 deg (21 px) | 0.84 deg (30 px) | 0.59 deg |
| 10 m | 0.17 deg (6 px) | 0.25 deg (9 px) | 0 |
| 50 m and beyond | under 0.04 deg (1 px) | 0.05 deg (2 px) | 0.20-0.25 deg |

For scale, one thermal pixel is 0.072 deg, 2.6 display pixels. Calibrating at 10 m keeps the binocular error
within about three and a half thermal pixels from 5 m to infinity. Inside 3 m it is visible. Offer a "near"
preset on a button that re-shifts the overlay for about 2 m, and prefer outline mode, which tolerates offset
better than a blend. ENVG-B has the same limitation and the same kind of adjustment.

Binocular changes the character of the horizontal part of this error. The thermal core is offset left of one
eye and right of the other by the same amount, so a horizontal registration error is equal and opposite in the
two eyes: the brain reads it as the overlay floating at the calibration distance rather than as a sideways
smear. Only the vertical part (from raising the thermal lens) shows as a true offset. This is a reason to keep
the thermal lens as low as possible.

Later option: the two low-light channels are a stereo pair, so a coarse disparity map could shift the thermal
overlay per region and remove parallax at any distance. It is a large gateware project and is not planned for
the first binocular unit.

### 8.3 Calibration

Per-unit calibration with a target visible in both bands (a metal plate with a hole grid over a warm backing):
solve lens distortion for each channel and a homography from thermal to low light, store in MCU flash, load into
the FPGA warp as a coarse mesh. Provide four-way boresight trim in the UI for field correction.

## 9. Final binocular unit and the monocular prototype

### 9.1 What carries over and what does not

| Item | Monocular prototype | Final binocular | Carries over? |
|---|---|---|---|
| Thermal core | Used Boson 320, 60 Hz, $340-380 [V] | New Boson+ 640, 9.2 mm lens | Same connector, interface and command protocol. The prototype core becomes the bench spare. |
| Low-light sensor | IMX585 mono module, 1 | Same, 2 (custom carrier later) | Yes |
| Low-light lens | 12 mm f/1.4 | Decided by prototype night tests: f/1.4 or f/0.95 | Yes, or resold |
| Display | ECX335S, 1 plus a spare | ECX335S, 2 plus a spare | Yes |
| Eyepiece | Off-the-shelf 18 mm astronomy eyepiece | Custom, 2 | No. The prototype sets the requirements. |
| FPGA | Ti180 J484 development kit | Custom main board, same device | Gateware carries over entirely |
| Housing | Printed, bench or hand-held, then helmet | Bridge with IPD adjustment | Sensor and display mounting details |

Why not a cheaper low-light sensor or display for the prototype: they are already inexpensive, and their
bring-up is where the learning is.

Why a Boson 320 and not a Lepton or an imported core: only another Boson exercises the same 80-pin connector,
1.8 V parallel video, UART protocol and sync that the Boson+ uses. Its limits as a stand-in: with the common
13.8 or 18 mm lens it sees only the middle 16 or 12 degrees of the field, so full-field registration waits for
the Boson+; and its pipeline delay is the original Boson's 25 ms, so the 7-8 ms thermal figure is only proven
once the Boson+ is fitted. A used Boson 640 with a 50 degree lens ($1.2-2.1k [V]) would cover the full field
but is not worth the money given the Boson+ is already committed.

### 9.2 What the monocular prototype decides

1. Genlock of display to sensor, and the measured low-light latency.
2. ECX335S bring-up: link format, power sequencing, night brightness range, any internal delay.
3. Real night performance of the IMX585: whether f/1.4 is enough, whether temporal noise reduction is needed
   from the start, and, if the SiOnyx core is bought, which of the two sensors the final unit uses (4.4, D-21).
4. Eyepiece requirements from actual use: eye relief, exit pupil, acceptable distortion, dioptre range.
5. Boson interface, external sync, 16-bit AGC and the fusion modes.
6. Registration and calibration procedure, and how objectionable parallax is in practice.
7. Measured power and heat, which size the battery and the housing's heat path.

### 9.3 What only the binocular unit raises

- **Alignment between eyes.** Typical binocular tolerances are a few arcminutes vertically, about 1 degree of
  image rotation and 1-2% magnification match [E]. Mechanical alignment to that level is hard in a printed
  housing; here it is done electronically. Each eye gets a small shift, rotate and scale in the FPGA, calibrated
  once. That needs about 20-40 lines of buffer per eye, 0.3-0.6 ms of added latency.
- **Simultaneous exposure.** Both sensors run from one sync source (IMX585 slave mode [E]) so the two eyes never
  see different instants.
- **Matched displays.** Per-panel brightness and gamma trim, stored in calibration.
- **Interpupillary adjustment** 58-72 mm without disturbing sensor-to-display alignment: each eye is a rigid pod
  (lens, sensor, display, eyepiece) sliding on the bridge; the thermal core stays fixed on the bridge, and the
  thermal-to-eye registration shift is recomputed from the IPD setting.
- **FPGA resources.** Two CSI-2 receivers, two LVDS transmitters, two noise-reduction frame stores and one
  thermal path fit the Ti180 [E, confirm with a trial place and route during the prototype].

## 10. Power, mass and mechanical

### 10.1 Power budget

| Load | Monocular prototype | Final binocular | Notes |
|---|---|---|---|
| Thermal core | 0.5-1.0 W | 1.0 W | [V] |
| IMX585 | 0.5 W | 1.0 W | [E] |
| FPGA and LPDDR4 | 1.5-2.0 W | 1.8-2.3 W | [E], estimate with the Efinity power tool once the design exists |
| OLED at night brightness | 0.4 W | 0.8 W | [V, all white at 120 cd/m2] |
| MCU, IMU, clocks | 0.15 W | 0.15 W | |
| Converter losses at 85-88% | 0.5-0.6 W | 0.7-0.8 W | |
| Total | 3.6-4.7 W | 5.4-6.2 W | |
| IR illuminator, when on | +1 to 3 W | +1 to 3 W | |

Battery: 2S Li-ion in a rear pack. Two 21700 cells (about 36 Wh, 140 g) run the binocular unit for about 6 h,
or about 4 h with the illuminator on continuously. A 2S2P pack of four (72 Wh, 280 g) doubles that and is a
better counterweight for a head unit of about 600 g.

### 10.2 Mass budget (head unit)

| Item | Monocular prototype | Final binocular |
|---|---|---|
| Thermal core with lens | 30-45 g (Boson 320) | 36 g [V, Boson+ datasheet rev 114, 9.2 mm lens] |
| IMX585 board | 8-12 g | 16-24 g |
| Low-light lens 12 mm f/1.4 | 60-110 g | 150 g [V, Kowa LM12JCM, 75 g each] |
| Display and eyepiece | 100-200 g (astronomy eyepiece) | 60-90 g (custom) |
| Boards | 35-45 g plus the development kit off-head | 50-60 g |
| Housing | 100-140 g | 160-220 g with bridge |
| Mount shoe, fasteners, cabling, buttons | 40-50 g | 50-60 g |
| Total | bench rig; about 340-480 g if packaged | about 580-610 g: 528 g as drawn in layout v0.1 (2026-12-22) plus 10-15% [E] |

For reference a PVS-14 is about 350 g, a PVS-31 about 450 g, and an ENVG-B about 1.1 kg with battery. The
low-light lenses are the largest item. Moving to f/0.95 lenses would add roughly 300 g for the pair [E], which
is why the prototype night tests decide the lens.

### 10.3 Mechanical constraints for Onshape

- Eye relief 20-25 mm from last eyepiece surface, exit pupil 8 mm or more, dioptre travel about 1.8 mm.
- Per eye: eyepiece axis, display centre and low-light lens axis collinear, built as one rigid pod.
- Two pods on a bridge with 58-72 mm interpupillary adjustment. Thermal core fixed on the bridge centreline,
  axis parallel, as low as the lens barrels allow.
- Low-light lens: C or CS mount, focus accessible from outside (or fixed at hyperfocal, about 5 m at f/1.4).
- Thermal lens protrudes through the housing; seal on its barrel, no window.
- Centre of mass as close to the helmet as possible; target under 80 mm forward of the mount.
- Interface: dovetail shoe for Wilcox G24-pattern mounts, or the PVS-14 J-arm screw interface.
- FPGA on a thermal pad to the housing wall. 2 W in a sealed plastic shell needs an aluminium spreader.
- Sensor boards located on dowel pins, not screws alone, so registration survives knocks.
- Sealed to splash level (O-rings on lens barrels, gasketed lid), purge port optional.

## 11. Board partition (for layout later)

| Board | Contents | Stack and notes |
|---|---|---|
| A. Main | Ti180, LPDDR4, config flash, MCU, IMU, point-of-load regulators, connectors | 8 layer, 0.65-0.8 mm BGA, controlled impedance. About 45x45 mm. |
| B. Low-light sensor (x2) | Purchased module at first; later a custom IMX585 carrier with LDOs and oscillator | 6 layer, 100 ohm pairs, micro-coax or FFC to A |
| C. Thermal adapter | Boson 80-pin mating connector, 1.8 V level and series termination, clean 3.3 V, sync and UART | 4 layer. The only board that changes if the core changes. Proven on the Boson 320 before the Boson+ is fitted. |
| D. Display (x2) | OLED FPC connector, 10 V boost and sequencing, LVDS input | 4 layer rigid-flex or rigid plus FFC |
| E. Battery pack | 2S protection, fuel gauge, USB-C charge, output connector | 4 layer |
| F. UI | Buttons or encoder, illuminator LED driver | 2 layer or flex |

Tooling from the attached repositories: start each board from `kicad-project-template`; bring vendor symbols and
footprints in with `kicad-part-importer`; check every buck and boost hot loop with `kicad-loop-inductance`
(the 10 V OLED boost and the FPGA core rail matter most); release with `kicad-fab-package`; build prototypes
from `kicad-assembly-kit` drawings and pick lists. `kicad-fab-package` currently targets MacroFab, so a
JLCPCB/PCBWay output profile is an open item.

## 12. Export control and legality

This is engineering guidance, not legal advice.

| Item | Classification | What it means for a US individual |
|---|---|---|
| Boson / Boson+ 640 at 30/60 Hz | ECCN 6A003.b.4.b per GroupGets [V]; OEMCameras lists 6A003.b.4.a for the Boson+ [V] | Legal to buy and own. Sellers ship 60 Hz to US addresses by default. Needs a BIS licence to export, including carrying it abroad. |
| Same cores at under 9 Hz | ECCN 6A993.a [V] | Exportable to most countries, useless for a goggle. |
| Imported 640x512 60 Hz cores | Subject to the EAR once in the US; same 6A003.b.4.b logic applies to re-export [E] | Legal to import and own. Expect Section 301 duty and no de minimis exemption on shipments from China. Check the seller is not a party you are barred from dealing with (BIS Entity List, OFAC SDN) at time of purchase. |
| IMX585, micro-OLED, FPGA, lenses | EAR99 or low-control 3A991/6A993 classes [E] | No practical restriction. |
| SiOnyx XRB-1350 / XRB-1350S core | EAR99 [Q, SiOnyx 2026-12-15] | No practical restriction. Its interface documents come under an NDA and stay out of this repository. |
| The finished goggle | Would be controlled at least as tightly as its thermal core | Fine to build and use in the US. Do not export it, take it on international travel, or sell it without getting a classification first. |
| IR illuminator | LED: no restriction. Laser: FDA class limits | Use LEDs. |

Also check state law on night-vision and thermal devices for hunting if that is an intended use.

## 13. Parts cost estimate

| Item | Low | High | Stage | Basis |
|---|---|---|---|---|
| Used Boson 320, 60 Hz, with lens | 340 | 400 | Prototype | [V] |
| IMX585 mono MIPI module, 1 | 100 | 280 | Prototype | [V] range |
| Low-light lens 12 mm f/1.4, 1 | 120 | 350 | Prototype | [E] |
| ECX335S panel, 2 (one spare) | 480 | 800 | Prototype | [V] |
| Vendor HDMI driver board, bench eyepiece | 100 | 250 | Prototype | [E] |
| Ti180 J484 development kit | 825 | 825 | Prototype | [V] |
| Adapter and display boards, first spin | 300 | 500 | Prototype | [E] |
| MCU, IMU, illuminator, connectors, cables | 120 | 200 | Prototype | [E] |
| Battery pack, cells, charger | 60 | 120 | Prototype | [E] |
| Printed housing, latency rig, calibration target | 250 | 450 | Prototype | [E] |
| **Prototype subtotal** | **2,695** | **4,175** | | |
| Boson+ 640, 50 degree lens | 5,580 | 6,700 | Final | [V] professional to industrial grade, 14 mm variant pricing; excludes sales tax |
| Second IMX585 module | 100 | 280 | Final | [V] range |
| Second lens (or a pair of faster lenses) | 120 | 800 | Final | [E] |
| Third ECX335S | 240 | 400 | Final | [V] |
| Custom eyepieces, 2 | 300 | 800 | Final | [E] |
| Custom boards A-F, prototype quantity, assembled | 700 | 1,200 | Final | [E] |
| Binocular housing, 2-3 iterations | 300 | 600 | Final | [E] |
| Helmet mount interface | 80 | 400 | Final | [E], clone to genuine |
| **Final-stage subtotal** | **7,420** | **11,180** | | |
| Contingency, 15% of everything except the Boson+ | 680 | 1,300 | | |
| **Programme total** | **about 10,800** | **about 16,700** | | |

The high column stacks every worst case, including the industrial-grade core and fast lenses. A realistic
outcome with the professional-grade core is $10.5-13k, of which about $3.1-4.8k (with contingency) is spent
before the Boson+ has to be ordered.

Not in the table: the SiOnyx option (4.4). Testing one XRB-1350S in the prototype adds the core,
a 16 mm f/1.4 1" lens and an adapter; switching the final unit to two cores adds the pair and their lenses. The
quoted prices are kept out of this public repository.

## 14. Risks, in order

1. Boson+: a single $5,580 part with no spare. Damage during bring-up is the costliest failure in the project,
   which is why the Boson 320 goes first (3.2). Stock is thin at GroupGets (two left and a sold-out flag [V]).
2. Eyepiece: no off-the-shelf part meets focal length, eye relief and mass together, and the final unit needs a
   matched pair.
3. Ti180 availability: 75 week factory lead time. Buy the development kit and two or three loose devices early.
4. Low-light performance below starlight will disappoint anyone expecting tube performance.
5. Binocular alignment and IPD mechanics. Electronic per-eye trim covers small errors; the housing still has to
   hold alignment over temperature and knocks.
6. ECX335S documentation: Sony datasheets circulate informally; power sequencing errors kill panels. Buy three.

## 15. Phases

1. **Monocular bench prototype.** Development kit, one IMX585 module, ECX335S on a vendor HDMI board and then
   direct LVDS, Boson 320 on the first adapter board, bench eyepiece, latency rig. Exit: fused image on the
   panel; low-light latency measured; night signal to noise measured at known illuminance; the seven decisions
   in 9.2 made.
2. **Order the long-lead and expensive parts.** Boson+ 640, second sensor and lens, loose Ti180 devices. The
   Ti180 devices can be ordered at the start if stock looks thin.
3. **Custom electronics.** Main board sized for two channels, adapter, display boards. Bring up monocular on
   own boards, fit the Boson+, measure thermal latency with sync, then populate the second eye.
4. **Optics and housing.** Custom eyepiece pair, binocular bridge in Onshape, calibration and alignment
   procedure. Exit: wearable binocular unit.
5. **Refinement.** Temporal noise reduction, gyro reprojection if it proves worth having, stereo-driven parallax
   correction if wanted.

## 16. Sources checked 2026-12-13/14, 2026-12-15 for revision D and 2026-12-23 for revisions F and G

- GroupGets Boson 640 (price, lenses, ECCN): https://groupgets.com/products/flir-boson-640-instocknow
- OEMCameras Boson+ 640 (price, power, ECCN): https://www.oemcameras.com/products/22640a032-htm
- Teledyne FLIR, Boson/Boson+ video interfaces and latency: https://www.oem.flir.com/learn/thermal-integration-made-easy/video-interfaces-with-boson--boson/
- Boson datasheet rev 340 (latency, power, CMOS pins): https://groupgets-files.s3.amazonaws.com/boson/documents/Boson%20datasheet,%20102-2013-40,%20Rev%20340.pdf
- eBay Boson 640 and Boson 320 listings: https://www.ebay.com/shop/boson-640?_nkw=boson+640
- Teledyne FLIR Boson+ (shared interface, lens list): https://www.oem.flir.com/bosonplus
- InfiRay Micro IIIS listing: https://thermalscope.en.made-in-china.com/product/cnBUkuVvagYR/China-Micro-Iiis-384-640-Thermal-Camera-Core-Mipi-Interface-Compact-and-Light-Design.html
- Mini 640 family listing: https://purpleriverai.en.made-in-china.com/product/vYrpbmEUYKWZ/China-Mini-640-Micro-Thermal-Imaging-Camera-Module-640-512.html
- IMX585 summary: https://commonlands.com/pages/image-sensors/imx585
- Sony IMX module price notes: https://knightli.com/en/2026/05/01/sony-imx-camera-module-guide/
- SiOnyx camera core specification: https://cdn.shopify.com/s/files/1/0146/9199/1616/files/SIONYX_Production_Camera_Core_-_Monochrome_Color_Spec_Sheet_R2_-_2024.02.07.pdf
- Checked 2026-12-23: SiOnyx camera core with a 65 degree lens: https://cdn.shopify.com/s/files/1/0146/9199/1616/files/SIONYX_Production_Camera_Module_Lensed_Monochrome_Color_Spec_Sheet_R2_-_2024.02.07.pdf
- SiOnyx sensors and cores: https://www.sionyx.com/pages/sensors
- SiOnyx XQE-1350 sensor specification (read noise, active area, dynamic range): https://cdn.shopify.com/s/files/1/0146/9199/1616/files/SIONYX_Monochrome_XQE-1350___Color_XQE-1351_Spec_Sheet_R3_-_9.5.23.pdf
- SiOnyx XRB product development kit specification: https://cdn.shopify.com/s/files/1/0146/9199/1616/files/SIONYX_Monochrome_or_Color_Product_Development_Kit_Spec_Sheet_R3_-_5.24.23.pdf
- SiOnyx black-silicon NIR claims (relative to 2013-era CMOS): https://www.laserfocusworld.com/software-accessories/software/article/16561004/next-generation-detectors-nir-imagers-benefit-from-black-silicon-advances
- SiOnyx sales, reply to Aaron's quote request, 2026-12-15: prices, grades, development kit, ECCN, latency, raw output, sync, NDA. The figures marked [Q]; the correspondence itself is not kept here.
- IMX585 read noise, full well, QE (QHY585): https://www.qhyccd.com/qhy585-imx585/
- IMX585-AAMJ1 flyer (readout modes, Clear HDR): https://www.framos.com/wp-content/uploads/IMX585-AAMJ1_Flyer.pdf
- Checked 2026-12-22: Kowa LM16HC mass and size, https://www.baumer.com/us/en/product-overview/industrial-cameras-image-processing/image-processing-accessories/lenses/obj-kowa-lm16hc-16mm-f1-4/p/24265 and https://avsupply.com/ITM/1078/lm16hc.html/ ; Kowa LM12JCM mass and size, https://pyramidimaging.com/specs/Kowa/LM12JCM.pdf
- Checked 2026-12-22: Teledyne FLIR Boson+ datasheet rev 114: https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf
- Checked 2026-12-22: public Linux driver for the IMX585, mono variant and sync modes: https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com
- Checked 2026-12-23: brightness of a dark sky in six colours, Rubin Observatory's SMTN-002: https://smtn-002.lsst.io/
- Checked 2026-12-23: read noise and peak response of the IMX585 (ZWO ASI585): https://us.zwoastro.com/products/asi585mc-mm
- Checked 2026-12-23: Fairchild Imaging HWK1411, noise and response from 400 to 1000 nm: https://fairchildimaging.com/hubfs/Product%20Briefs/HWK1411_NOV2024_VF.pdf
- Kowa LM16HC 16 mm f/1.4 1" (price): https://www.baslerweb.com/en/shop/kowa-lens-lm16hc-f1-4-f16mm-1/
- ECX335S on Tindie: https://www.tindie.com/products/oled-modules/sony-ecx335s-micro-071-oled-display-1920x1080/
- ECX335SN-6 on DisplayModule: https://www.displaymodule.com/products/0-7-inch-micro-oled-high-brightness-display-1920x1080-3000nits-with-lvds
- Efinix TI180J484C-DK at Digi-Key: https://www.digikey.com/en/products/detail/efinix-inc/TI180J484C-DK/20524929
- AMD Kria K26 at Digi-Key: https://www.digikey.com/en/products/detail/amd-xilinx/SM-K26-XCL2GI/13985243

Pages that could not be opened and so are not verified: the AliExpress Mini2 640 listing, InnoMaker and Amazon
IMX585 pages, the Soho Enterprise brochure. Their prices above are ranges from secondary sources.

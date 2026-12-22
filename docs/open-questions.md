---
title: Open questions
nav_order: 12
---

# Open questions

Each one names what answers it. When one is answered, record it in [Decisions](decisions.md), update the
affected page, and strike the row here. Section numbers refer to the [study](01-architecture-study.md).

## Waiting on a vendor

| ID | Question | Why it matters | State |
|---|---|---|---|
| Q-1 | Boson+ 640 with the 50 degree lens: exact part numbers and prices per grade | Order, cost (13) | Asked GroupGets 2026-12-14, no reply yet |
| Q-2 | Professional or industrial grade Boson+? What does industrial buy in NETD? | $5,580 against about $6,700 | Same enquiry. **NETD answered 2026-12-22** from the [Boson+ datasheet rev 114](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf): industrial 20 mK or less and 99% operability, professional 30 mK or less and 98.5%. Which grade to buy is Aaron's choice |
| Q-3 | Does the bare Boson+ give 16-bit parallel CMOS on the 80-pin connector, and is a shutterless variant available with this lens? | THM-2, THM-6 | Same enquiry. **Partly answered 2026-12-22:** the rev 114 datasheet lists 16-bit pre-AGC output and `cmos_data_0` to `cmos_data_15` on the 80-pin connector, and shutterless 640 configurations. Still open: whether the 50 degree lens comes shutterless |
| Q-4 | Does the Boson+ accept external sync as a slave, and on which pin? | The 7-8 ms thermal figure (6.3). Board C routes the pin either way | Same enquiry. The pin is known: `EXT_SYNC`, pin 72, in the Boson datasheet (102-2013-40 rev 340, read 2026-12-15). Board C drives it from the host or reads it, chosen by `HOST_SYNC_DIR`. **Mostly answered 2026-12-22:** the Boson+ datasheet rev 114 also gives pin 72 as `EXT_SYNC` and lists a slave mode ("frame timing slaved to an external pulse train"). Its section 6.16 gives the limits: rising edge, 90 ns or longer, 60.0 +/- 0.25 Hz, readout starts 0.5 ms after the edge, and the video output must be in one-shot mode. Still open: measuring it on a core |
| ~~Q-5~~ | ~~Will SiOnyx quote an XRB-1350 core to an individual, at what price, with what ECCN and pipeline delay?~~ | ~~Whether there is a better low-light sensor than the IMX585 (4.1)~~ | **Answered 2026-12-15:** sold direct to an individual, prices quoted (not published here); EAR99; 90 us readout to line out; raw 10-bit and external sync available; ICD under NDA. See 4.4 and D-21 |
| Q-25 | Are the SiOnyx NDA's terms acceptable for a public repository: can code derived from the ICD (MCU driver, CSI-2 packet handling) be published, and may night-test comparisons be published? Term and residuals? | Whether the XQE can live in this repository or needs a private one (4.4) | Aaron to request and read the NDA |
| Q-26 | From the SiOnyx ICD: external sync semantics (exposure and readout phase fixed to within a line?); latency in raw bypass; readout windowing and line time control; CSI-2 data type, embedded lines and clock mode; flex connector pinout and mating part; power sequencing | Gateware front end, board B adapter, the zero-skew scaler option (4.4) | After Q-25 |

## To settle from datasheets before a schematic

| ID | Question | How to answer |
|---|---|---|
| ~~Q-6~~ | ~~ECX335S link format (single or dual LVDS), rails and power sequencing~~ | **Answered 2026-12-22** from the [ECX335SN-6 datasheet](https://www.displaymodule.com/products/0-7-inch-micro-oled-high-brightness-display-1920x1080-3000nits-with-lvds): dual-port LVDS, 8 data and 2 clock pairs, clock skew 500 ps or less; rails 1.8 V and 10 V; on and off sequence in its section 9. Confirming it on the vendor HDMI board stays on the bring-up checklist |
| Q-7 | IMX585 slave (external sync) mode for simultaneous exposure of two sensors | **Partly answered 2026-12-22:** the [public Linux driver](https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com) supports the mono part and has a follower mode that takes XVS as an input. Still open: whether the purchased module brings XVS out to a pad or connector |
| Q-8 | Ti180 J484: number of hard MIPI RX blocks, LPDDR4 controller limits, LVDS rate at 148.5 MHz | Efinix datasheet and a pin-planning pass in Efinity |
| Q-9 | Microcontroller: STM32G4/H5 or RP2350 | Pick during main-board schematic; the dev-kit stage can use either |
| Q-10 | Which fab and stack-up for each board | Fab output thread for kicad-fab-package; impedance needs of boards A, B, D. Board C is drawn to the `pcbway-standard` profile with a nominal 1.6 mm four-layer stack and no impedance control; it also passes `jlcpcb-multilayer`. The fab is Aaron's choice at order time |
| ~~Q-11~~ | ~~Boson 80-pin mating connector part number, height, and series termination values~~ | **Answered 2026-12-15** from the Boson datasheet (102-2013-40 rev 340): the mate is Hirose DF40HC(4.0)-80DS-0.4V(51), 4.0 mm stack height. FLIR gives no termination value; board C buffers every signal and puts 33 ohm in series at the buffer outputs (D-23). The connector's pad numbering on the board still has to be checked against a real core: Q-28 |

## To settle on the bench (stage 1)

| ID | Question | How to answer |
|---|---|---|
| Q-12 | Is f/1.4 enough, or is an f/0.95 lens worth three times the mass? | Night signal-to-noise measured at known illuminance |
| Q-13 | Is temporal noise reduction needed from the first build? | Same test |
| Q-14 | Does the ECX335S add delay of its own? | Latency rig |
| Q-15 | Does the full binocular design fit the Ti180? | Trial place and route with two channels |
| Q-16 | How objectionable is parallax inside 3 m, and is outline mode enough? | Use the prototype |
| Q-17 | Is gyro reprojection worth having with the Boson+? | Measure thermal lag with sync first |
| Q-18 | Real power and heat | Measure on the prototype; sizes the battery and the heat spreader |
| Q-27 | XQE-1350 against IMX585 mono at night: SNR at equal angular resolution, quarter moon and clear moonless sky, both at 60 Hz with f/1.4 glass | Side-by-side raw frames of a grey-step target, sky brightness logged (4.4, D-21). Only if the XRB-1350S is bought |

## Mechanical and optical

| ID | Question | How to answer |
|---|---|---|
| ~~Q-19~~ | ~~Does the Boson+ lens barrel fit between two low-light lenses at 64 mm IPD, or does the thermal axis go 20-30 mm above?~~ | **Answered 2026-12-22** by layout v0.1: it fits from 58 to 72 mm between 34 mm lenses, at eye height (D-24). With the SiOnyx core's 43 mm lenses it does not, and goes 26 mm above |
| ~~Q-20~~ | ~~Helmet interface: Wilcox G24-pattern dovetail or PVS-14 J-arm~~ | **Answered 2026-12-22** by Aaron: what US special operations forces use, taken as an Ops-Core helmet with a Wilcox G24 dovetail (D-27). What is left to measure is Q-32 |
| Q-21 | Eyepiece: who makes it, and does the design survive a real supplier's limits | **Ray trace done 2026-12-22** ([results](display-optics.md#eyepiece-ray-trace-results-2026-12-22)): four designs in `mechanical/optics/`. Open: a maker's quote for the custom pancake lens and its film lamination, ghost level, and a bench test of a bought module |
| Q-22 | Low-light lens mount: C or CS, external focus or fixed at hyperfocal | Lens choice after Q-12 |
| Q-23 | Battery: two cells (36 Wh, 140 g) or four (72 Wh, 280 g) | Head-unit mass once known; counterweight |
| Q-24 | Are the OPE07 prism eyepieces sold with the Tindie panel any use? | Buy one, about $30 |
| Q-28 | Board C against a real Boson: is the mating connector's pad numbering the right way round, and where are the core's rear M1.6 mounting holes? | The pad numbering follows FLIR's rear-view figure, not a part in hand; a mirrored connector puts 3.3 V on the wrong pins. Check 3V3 and GND pads with a meter against the Boson 320 before plugging. Hole positions from FLIR's mechanical interface drawing (needs a FLIR login) or measured on the core; revision 0.1 has no core mounting holes |
| Q-29 | FMC-to-QSE card: standoff hole spacing at QSE1, and which way board C lies on the card | Measure the card in the kit. Revision 0.1 has M3 slots at 29 mm, scaled from a photo; Efinix's documents do not show where pin 1 of QSE1 is on the card |
| Q-30 | Ti180 package for board A: J484 (18 x 18 mm, 0.8 mm pitch, external LPDDR4, as on the kit) or J484D1 (15 x 15 mm, 0.65 mm pitch, LPDDR4x inside the package) | Efinix's packaging guide lists both. J484D1 removes the memory routing and has 190 high-speed pins against 116, but only two MIPI receivers, exactly one per eye, and it is not the part on the kit. Check price, stock and the memory size, then a pin plan for each (Q-8) |
| Q-31 | What the pod flex is: about 60 ways per eye with ten LVDS and five MIPI pairs, crossing a slide that moves each pod 7 mm end to end | Model v0.2 rules out a flat flex across the slide: it cannot shear sideways. Left are micro-coax, which bends in any direction and seals with a grommet, or a flex turned so that its loop rolls along the slide. Needs board D's schematic for the way count, then a bend and impedance check |
| Q-32 | The Wilcox 51700G01 shoe's exact screw pattern and height, and the clearance from the bridge to the helmet brim and forehead | The shoe's seller gives "1-inch on-center" screw holes and no drawing. Measure the shoe and the helmet, then set `shoe_pitch`, `shoe_centre` and `bridge_rear`. The model assumes the bridge can start 44 mm ahead of the eye |
| Q-33 | Layout: two tubes, or a wide goggle with pancake lenses and the cameras on the brow | [Side-by-side](display-optics.md#which-layout-q-33). Aaron's choice, 2026-12-22: it sets the housings, boards A, B and D, and the illuminator beam |
| Q-40 | How warm the charger gets in the closed battery case, and whether a pad to the case allows 1.5 A | Simulated at *91 °C* at 1.0 A with 35 °C air and no contact. Measure on the first board, then set R3 |
| Q-41 | Battery case v0.2 against board E: the USB-C slot must move down 0.75 mm and get a pocket for the cable's plug, and the cable hole should rise 1.7 mm | Change the case in the Onshape model, then repeat the fit check with the board's STEP |
| Q-42 | Current-sense resistor R24 (3 mΩ, 1206): the drawn Stackpole CSS1206FT3L00 had a 27-week lead time on 2026-12-22 | Pick an equivalent in the same footprint with 1 % and low temperature drift when ordering |
| Q-43 | Gauge data: the cell's chemistry ID and learning cycle for the chosen cell, and how the settings are stored in the repository | After Q-23 fixes the cells. Needs TI's bqStudio and an EV2400 adapter |
| Q-44 | The cable from pack to head unit: length, wire gauge, strain relief, and the connector on board A | Helmet routing and board A's placement. A break-away joint may be wanted |

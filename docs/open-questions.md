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
| ~~Q-8~~ | ~~Ti180 J484: number of hard MIPI RX blocks, LPDDR4 controller limits, LVDS rate at 148.5 MHz~~ | **Answered 2026-12-22** from the [selector guide](https://www.efinixinc.com/docs/titanium-selector-guide-v3.7.pdf) and [datasheet](https://www.efinixinc.com/docs/titanium180-ds-v3.5.pdf): four hard receivers and four hard transmitters of four lanes at 2.5 Gbit/s, x32 LPDDR4. LVDS is no longer needed (D-31). The pin plan is part of board A |
| ~~Q-9~~ | ~~Microcontroller: STM32G4/H5 or RP2350~~ | **Answered 2026-12-22:** STM32G474CEU6, chosen with the main board's schematic (D-45) |
| Q-10 | Which fab and stack-up for each board | Fab output thread for kicad-fab-package; impedance needs of boards A, B, D. Board C is drawn to the `pcbway-standard` profile with a nominal 1.6 mm four-layer stack and no impedance control; it also passes `jlcpcb-multilayer`. The fab is Aaron's choice at order time |
| ~~Q-11~~ | ~~Boson 80-pin mating connector part number, height, and series termination values~~ | **Answered 2026-12-15** from the Boson datasheet (102-2013-40 rev 340): the mate is Hirose DF40HC(4.0)-80DS-0.4V(51), 4.0 mm stack height. FLIR gives no termination value; board C buffers every signal and puts 33 ohm in series at the buffer outputs (D-23). The connector's pad numbering on the board still has to be checked against a real core: Q-28 |

## To settle on the bench (stage 1)

| ID | Question | How to answer |
|---|---|---|
| Q-12 | Is the 6 mm f/1.0 picture quiet enough at night, binned? | Night signal-to-noise measured at known illuminance, against a 12 mm f/1.4 |
| Q-13 | Is temporal noise reduction needed from the first build? | Same test |
| Q-14 | Does the screen add delay of its own? | Latency rig |
| Q-15 | Does the full binocular design fit the Ti180? | Trial place and route with two channels |
| Q-16 | How objectionable is parallax inside 3 m, now that the cameras sit 34 mm above the eyes, and is outline mode enough? | Use the prototype, camera above the eye by the same amount |
| Q-17 | Is gyro reprojection worth having with the Boson+? | Measure thermal lag with sync first |
| Q-18 | Real power and heat | Measure on the prototype; sizes the battery and the heat spreader |
| Q-27 | XQE-1350 against IMX585 mono at night: SNR at equal angular resolution, quarter moon and clear moonless sky, both at 60 Hz with f/1.4 glass | Side-by-side raw frames of a grey-step target, sky brightness logged (4.4, D-21). Only if the XRB-1350S is bought |

## Mechanical and optical

| ID | Question | How to answer |
|---|---|---|
| ~~Q-19~~ | ~~Does the Boson+ lens barrel fit between two low-light lenses at 64 mm IPD, or does the thermal axis go 20-30 mm above?~~ | **Answered 2026-12-22** by layout v0.1: it fits from 58 to 72 mm between 34 mm lenses, at eye height (D-24). With the SiOnyx core's 43 mm lenses it does not, and goes 26 mm above |
| ~~Q-20~~ | ~~Helmet interface: Wilcox G24-pattern dovetail or PVS-14 J-arm~~ | **Answered 2026-12-22** by Aaron: what US special operations forces use, taken as an Ops-Core helmet with a Wilcox G24 dovetail (D-27). What is left to measure is Q-32 |
| Q-21 | Eyepiece: who makes it, for how much, and does the design survive a real supplier's limits | **Ray trace done 2026-12-22** ([results](display-optics.md#eyepiece-ray-trace-results-2026-12-22)): four designs in `mechanical/optics/`. Open: a maker's quote for the custom pancake lens and its film lamination. *$10,000 to $18,000 for a first pair* by [one lens house's rule of thumb](https://www.eckop.com/how-much-does-a-custom-lens-cost/) of $2,000 per prototype element and per coating run. A bought module at $569 to $595 with its screen is the cheap way to start: look through one, check ghosts, then decide |
| ~~Q-22~~ | ~~Low-light lens mount: C or CS, external focus or fixed at hyperfocal~~ | **Answered 2026-12-22** by model v0.3: M16 x 0.5 in the camera cell, focused by turning the lens from the front and locked by a ring (D-30) |
| Q-23 | Battery: two cells (36 Wh, 140 g) or four (72 Wh, 280 g) | Head-unit mass once known; counterweight |
| Q-24 | Are the OPE07 prism eyepieces sold with the Tindie panel any use? | Buy one, about $30 |
| Q-28 | Board C and the housing against a real Boson: is the mating connector's pad numbering the right way round, where are the core's rear M1.6 mounting holes, and where on the lens does the enclosure's O-ring belong? | The pad numbering follows FLIR's rear-view figure, not a part in hand; a mirrored connector puts 3.3 V on the wrong pins. Check 3V3 and GND pads with a meter against the Boson 320 before plugging. Hole positions from FLIR's mechanical interface drawing (needs a FLIR login) or measured on the core; revision 0.1 has no core mounting holes. The same drawing gives the lens's sealing surface. The housing FN-111 assumes a plain 20.0 mm cylinder next to the core, so read the drawing before the housing is cut |
| Q-29 | FMC-to-QSE card: standoff hole spacing at QSE1, and which way board C lies on the card | Measure the card in the kit. Revision 0.1 has M3 slots at 29 mm, scaled from a photo; Efinix's documents do not show where pin 1 of QSE1 is on the card |
| ~~Q-30~~ | ~~Ti180 package for board A: J484 (18 x 18 mm, 0.8 mm pitch, external LPDDR4, as on the kit) or J484D1 (15 x 15 mm, 0.65 mm pitch, LPDDR4x inside the package)~~ | **Answered 2026-12-22:** J484 (D-32). The J484D1 has only two MIPI transmitters where two screens need four, and [Efinix](https://www.efinixinc.com/shop/ti180.php) sends buyers to a distributor for it. DigiKey lists the [TI180J484C4](https://www.digikey.com/en/products/detail/efinix-inc/TI180J484C4/21263495) at $129.80 with 775 in stock and 75 weeks at the factory (page as of 2026-10-04) |
| ~~Q-31~~ | ~~What the pod flex is: about 60 ways per eye with ten LVDS and five MIPI pairs, crossing a slide that moves each pod 7 mm end to end~~ | **Answered 2026-12-22:** a stock 100 mm, 30-way I-PEX micro-coax cable (D-33). The cameras left the pods, so only the screen's ten pairs cross the slide |
| Q-32 | The Wilcox 51700G01 shoe's exact screw pattern and height, and the clearance from the housing to the helmet brim and forehead | The shoe's seller gives "1-inch on-center" screw holes and no drawing. Measure the shoe and the helmet, then set `shoe_pitch`, `shoe_centre`, `rear` and `base_z`. The model assumes that the housing can start 40 mm ahead of the eye and 20 mm above it |
| ~~Q-33~~ | ~~Layout: two tubes, or a wide goggle with pancake lenses and the cameras on the brow~~ | **Answered 2026-12-22** by Aaron: the wide goggle (D-29) |
| Q-34 | Is the 6 mm f/1.0 board lens sharp enough, and do visible light and the 858 nm illuminator focus in the same place? | The maker gives no curve for either. Buy one ([about $25](https://www.ebay.com/itm/235034746328)), put it on a bought IMX585 module, photograph a test chart in daylight and by the illuminator. If it fails, an 8 mm f/1.4 C-mount lens gives 69 x 43 degrees, but a C-mount lens is much longer and the housing changes |
| Q-35 | How the development kit drives a 1.03" screen: which of its connectors carry two hard MIPI transmitters, and what adapter leads from there to the 30-way pod cable? | Efinix's kit schematic, when board D is drawn |
| ~~Q-36~~ | ~~Where do board D's KiCad files live? The screen's datasheet, which its seller offers for download, says it may not be copied without the maker's permission, and the schematic would show its pin list~~ | **Answered 2026-12-22** by Aaron: in this repository, with the other boards (D-55). The datasheet itself stays out |
| Q-40 | How warm the charger gets in the closed battery case, and whether a pad to the case allows 1.5 A | Simulated at *91 °C* at 1.0 A with 35 °C air and no contact. Measure on the first board, then set R3 |
| ~~Q-41~~ | ~~Battery case v0.2 against board E: the USB-C slot must move down 0.75 mm and get a pocket for the cable's plug, and the cable hole should rise 1.7 mm~~ | **Answered 2026-12-22** by model v0.5.1: the case has all three changes, and all 61 of the board's components clear it. The closest is the USB-C socket, 0.30 mm from the tray |
| Q-42 | Current-sense resistor R24 (3 mΩ, 1206): the drawn Stackpole CSS1206FT3L00 had a 27-week lead time on 2026-12-22 | Pick an equivalent in the same footprint with 1 % and low temperature drift when ordering |
| Q-43 | Gauge data: the cell's chemistry ID and learning cycle for the chosen cell, and how the settings are stored in the repository | After Q-23 fixes the cells. Needs TI's bqStudio and an EV2400 adapter |
| Q-44 | The cable from pack to head unit: length, wire gauge, strain relief | Helmet routing. The connectors are chosen: JST GH at board E (D-37), Molex Pico-EZmate on board A (D-33). A break-away joint may be wanted |
| ~~Q-45~~ | ~~Board F's outline~~ | **Answered 2026-12-22:** 25.6 x 23.1 mm, from the wide goggle model (Onshape v0.3). The board is routed in it |
| Q-46 | Does the TPS92200D1 strobe cleanly at 60 Hz? | TI recommends 100 Hz to 2 kHz. Measure turn-on delay and current shape on a bench board |
| Q-47 | Does board F's heat pad work? Both lights without a pause need a 2.4 mm soft pad to the housing wall | Pad choice, then a temperature measurement on the first board. Without the pad, the firmware must limit the on-time |
| Q-48 | Does board F's 6-way light plug footprint match Molex's drawing for the 78171-5006? | It is KiCad's 5-way made one pitch wider. Check every pad against the drawing on Molex's product page before the board is ordered |
| Q-50 | Does board B's land pattern for the IMX585 match Sony's own package drawing? | It is StarlightEye's, which is built and works. Compare it with the drawing, and lay a sensor on a bare board, before a sensor is soldered: it takes one reflow only |
| Q-51 | Do the three sensor supplies rise and fall in Sony's order on a real board, and slower than 25 mV/us? | Scope on TP2, TP3 and TP4 of a board without a sensor. The simulation uses our own simple regulator models |
| Q-52 | How does the camera cell touch board B, and how warm is the sensor then? | **Partly answered 2026-12-22** by the goggle model: the cell bears on the board's whole front face around the sensor, 189 mm2, through a 0.1 mm insulating thermal film. The board gives off *1.0 W*; *55 °C* at the sensor is simulated with the cell at 45 °C. Still to measure: the sensor's temperature, and its dark noise there |
| Q-53 | The fab's six-layer, 1.2 mm stack-up, and the widths of the camera pairs from it | Ask when the fab is chosen (Q-10). With the nominal stack the pairs come out at *115 ohm* on the front and *89 ohm* inside |
| Q-54 | Where can two or three bare IMX585-AAMJ1 be bought, at what price and with what proof that they are new? | Not looked into yet, because nothing is to be bought (D-26). A bought module's sensor can't be moved over: one reflow only |
| ~~Q-55~~ | ~~I-PEX's own land pattern for the pod cable connector 20682-030E-02~~ | **Answered 2026-12-22** from I-PEX's [drawing 20682, sheet 5](https://www.i-pex.com/sites/default/files/downloads/pdf/2D_CABLINE-CA_II_RECEPTACLE_20682.pdf): 30 contacts and 19 shell pads, pin 1 at the other end from the guess. J4 and J5 on board A stand on it, with the pin order in [boards](boards.md#a-to-d-one-cable-per-eye) |
| Q-56 | Will the fab build board A as drawn: 12 layers, 0.15 mm holes in 1.6 mm, 0.08 mm lines in pairs, filled vias in pads, 100 ohm pairs and about 50 ohm singles? | Send the fab package to JLCPCB's engineers for a review, once Aaron wants a quote. Their [published limits](https://jlcpcb.com/capabilities/pcb-capabilities) allow the holes and 0.09 mm lines, but do not mention the hole's depth to width of 11 to 1 |
| Q-57 | Current of the FPGA's 0.95 V core with the real gateware | Efinity's power estimator, when the first gateware is through place and route. The converter gives 3 A |
| Q-58 | Does the memory bus work at full speed? | Its lengths are inside Efinix's limits ([board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/main-board/README.md)). Simulate it with both makers' IBIS models, then run Efinix's memory test on the first board |
| Q-59 | Wire gauge of the stock pod cable 82287-100B-02-D | I-PEX's cable drawing. The 5.3 V supply has two wires of up to 0.3 A each (pins 27 and 28), which needs AWG 38 or thicker; with AWG 40 the supply needs a third contact |
| ~~Q-65~~ | ~~The footprint of the pod cable's I-PEX connector~~ | **Answered 2026-12-22:** drawn from I-PEX drawing 20682, revision 20, and checked against the feet of I-PEX's 3D model |
| Q-66 | Is -4.5 V enough for the screen's full brightness? The sellers allow -4 to -5.5 V | Measure brightness against the negative supply on the first screen |
| Q-67 | Which pad of the screen carries its frame signal? The general purpose pin is wired as the likely one. Nothing depends on it | The seller's initialisation code, or a scope |
| Q-68 | The fab's own four-layer, 0.8 mm stack-up, and the width of the screen's pairs from it | Ask when the fab is chosen (Q-10). With 0.12 mm to the ground plane they come out at *98 ohm*, and *111 ohm* for the last 5 mm |
| Q-69 | Do the contact side and the lever side of the screen's connector (JAE FF0881SA1) match the folded tail? | They were worked out from KiCad's footprint. Check JAE's drawing before the board is ordered, then a real tail |
| Q-70 | Does the footprint of the infrared LED match ams OSRAM's own solder pad drawing? | The pads on the light boards are an estimate. The drawing is a picture inside the [datasheet](https://look.ams-osram.com/asset/f713c97d-5305-4991-9b77-d3424ad3044a/SFH-4715B.pdf): read it and put its numbers in `hw/led-boards/gen/mklib.py` before the boards are ordered |
| Q-71 | Do the folded flexes fit: length, bends, and room to close the connectors on board A? | Cut both outlines from 0.15 mm polyimide or paper, fold them into the printed housing with dummy boards, before the flexes are ordered |

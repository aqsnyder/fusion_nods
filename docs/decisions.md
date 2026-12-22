---
title: Decisions
nav_order: 13
---

# Decision log

Short entries. **Confirmed** means Aaron said so, with the date. **Proposed** means it is the study's
recommendation and nobody has objected. When a decision changes, add a new entry that supersedes the old one
rather than editing history. Section numbers refer to the [study](01-architecture-study.md).

| ID | Decision | Status | Reason | Alternatives |
|---|---|---|---|---|
| D-1 | Build the most capable system; the original $3-6k parts target no longer applies | Confirmed 2026-12-14 | Aaron's choice after revision A | Hold the budget with an imported core |
| D-2 | Final unit is binocular: two low-light channels, one thermal core fused into both eyes | Confirmed 2026-12-14 | Same arrangement as the ENVG-B; one FPGA carries both eyes | Monocular; two thermal cores |
| D-3 | Thermal core is a new Teledyne FLIR Boson+ 640 | Confirmed 2026-12-14 | Best image, about 6 ms pipeline delay, documented, US made (3.1) | Imported 640x512 60 Hz core; used Boson 640 (both kept as fallbacks, 3.2) |
| D-4 | A monocular bench prototype comes first, using cheaper hardware where it teaches something | Confirmed 2026-12-14 | Nearly all of it carries into the final unit (9.1) | Go straight to binocular |
| D-5 | Used Boson 320 (60 Hz) is the prototype's thermal core; the Boson+ is bought only after board C is proven | Proposed | Same 80-pin connector, 1.8 V video, UART and sync as the Boson+; $340-380 at risk instead of $5,580 | Lepton; imported core; used Boson 640 |
| D-6 | Boson+ lens is the 9.2 mm, 50 degree compact | Proposed | Only lens wider than the 40 degree display window (2.1) | 32 degree: too narrow |
| D-7 | Low-light sensor is the Sony IMX585 mono, cropped to 2880x2160 and binned 2x2 | Proposed | Best sensor an individual can buy off the shelf (4.1) | SiOnyx XRB-1350 (quote being requested, Q-5); IMX662 as a bench stand-in |
| D-8 | Display is the Sony ECX335S, using its centre 1440x1080 | Proposed | 40 x 31 degree field instead of a 23 degree letterbox; 1:1 with the binned sensor, so no scaler (2.1) | ECX339A; full 1920x1080 |
| D-9 | Unity magnification at 40 degrees horizontal; 12 mm objective with a 17 mm eyepiece | Proposed | Anything but 1.00x makes walking unpleasant (2) | Wider field at lower angular resolution |
| D-10 | Processing is one Efinix Titanium Ti180 (J484) with LPDDR4; prototype on the TI180J484C-DK kit | Proposed | Hard MIPI and LPDDR4, enough logic for two eyes (7) | CrossLink-NX; Kria K26; Gowin |
| D-11 | No SoC in the path to the eye | Proposed | Two to four frames of delay and 5-10 W (6.4) | Jetson, RK3588, Pi CM5 |
| D-12 | The low-light sensor is the timing master; display and thermal core are slaved to it | Proposed | Removes the frame buffer from the low-light path (6.2) | Free-running display with a frame buffer |
| D-13 | A microcontroller owns control (UI, core setup, calibration, battery, updates); the FPGA owns pixels | Proposed | Keeps the gateware small and the control code easy to change (2) | Soft CPU in the FPGA |
| D-14 | Six boards, A to F; the thermal interface is always its own board (C) | Proposed | Main board is not tied to one core (11) | One board |
| D-15 | 2S Li-ion pack on the rear of the helmet | Proposed | Counterweight; 6.0-8.4 V suits the converters (10.1) | Cells in the head unit |
| D-16 | Binocular alignment is done electronically per eye, not by mechanical adjustment | Proposed | Arcminute tolerances are hard in a printed housing (9.3) | Shimmed mechanical alignment |
| D-17 | Illumination is by 850 nm LEDs, never lasers | Proposed | Eye safety and FDA limits, no benefit at these ranges (4.3) | 940 nm LEDs (half the response) |
| D-18 | Board C (thermal adapter) is the first board laid out | Confirmed 2026-12-15 | Every Boson shares the connector and signals, so it does not wait for the distributor's reply | Display board first |
| D-19 | Request a quote for the SiOnyx XRB-1350 core | Confirmed 2026-12-15 | Costs nothing and shows whether it is a real option | Skip it |
| D-20 | Boards start from kicad-project-template and are released with kicad-fab-package, to a fab Aaron has used before (MacroFab, Fumax, PCBWay, JLCPCB) | Confirmed 2026-12-15 | Existing tools and known fabs | New fab |
| D-21 | Test the SiOnyx XRB-1350S against the IMX585 in the prototype and choose the final unit's sensor from a side-by-side night test. If pursued: read the NDA and ICD first, buy the S grade, 16 mm f/1.4 1" lens, scaler into the same 1440x1080 window | Proposed 2026-12-15 | Quote answered (Q-5): EAR99, raw 10-bit, external sync, 90 us. On paper about 2-3x the SNR at 1 mlux with f/1.4 glass, but the margin rests on an unmeasured NIR factor; finding out costs one core, a lens and an adapter (4.4) | Switch now to two cores; keep the IMX585 and drop SiOnyx |
| D-22 | Prototype host port for board C is QSE1 on Efinix's FMC-to-QSE adapter card, board-to-board (Samtec QTE-020 on board C) | Proposed 2026-12-15, in the board C pull request | The card comes in the kit, QSE1 has 1.8 V I/O for all 26 host signals with `pclk` on a clock-capable pin, and a mezzanine has no cable to build | FFC or ribbon to the kit's headers; an FMC mezzanine |
| D-23 | Board C buffers every core signal at 1.8 V (SN74AVC8T245, SN74LVC1T45, open-drain reset) with 33 ohm in series, and powers the buffers from the core's switched rail | Proposed 2026-12-15, in the board C pull request | The core's pins have an absolute maximum of 1.98 V and the $5,580 core has no spare (THM-4); the buffers also drive the connector and any later cable | Series resistors only, relying on the host bank being set to 1.8 V |
| D-24 | The thermal core sits on the centreline between the two low-light lenses, at eye height | Proposed 2026-12-22, from layout v0.1 | With 34 mm lenses it fits from 58 to 72 mm and the thermal parallax is horizontal only. Answers Q-19. Tied to the IMX585 lens: the SiOnyx core's 43 mm lenses force it 26 mm up | Above the lenses, 20-30 mm |
| D-25 | Boards B and D stack at 4.0 mm on the 60-way Hirose DF40 pair that the FRAMOS FSM-IMX585 module uses, and one flex per eye goes from board D to board A | Proposed 2026-12-22, from layout v0.1 | The bought module then fits the real pod in place of board B, and only one cable per eye crosses the IPD slide | A flex from each board; one rigid-flex for B, D and the tail |
| D-26 | Take the board layouts and the mechanical design further before buying any parts | Confirmed 2026-12-22 | Aaron's choice. The datasheets already found fix most outlines | Buy the Ti180 kit and prototype parts first |
| D-27 | The helmet interface is what US special operations forces use: an Ops-Core helmet with a Wilcox G24 mount and its dovetail. The goggle carries a bought Wilcox dovetail shoe (51700G01) | Confirmed 2026-12-22 for "what US special forces use"; the part numbers are the reading of it | [Gentex, who make the Ops-Core helmets, sell the G24](https://shop.gentexcorp.com/wilcox-g24-nvg-breakaway-helmet-mount/) as proven by US and NATO special operations forces. A bought shoe fits the mount without copying its dovetail, and costs [about $57](https://www.hcctac.com/products/bnvd-dovetail-shoe). Answers Q-20 | PVS-14 J-arm; machining the dovetail into the lid |
| D-28 | Eye pods and bridge are machined 6061, the pod body in one piece from lens thread to eyepiece. Each pod slides on two 3 mm ground pins. The battery case is printed nylon | Proposed 2026-12-22, from model v0.2 | Registration of sensor, display and lens rests on one part (MEC-2), and the lid is the heat sink (MEC-7). The first prints for fit can still be nylon | Printed nylon housing with a heat spreader, as in layout v0.1 |
| D-38 | Two independent illuminator channels, flood and spot, each a TPS92200D1 buck at 0.90 A straight from the 2S battery | Proposed 2026-12-22 | Current limit set by a resistor, not by firmware. Drives one SFH 4715B or two in series over the whole battery range | One shared driver; a boost driver |
| D-39 | An illuminator LED lights only while the microcontroller's arm and the FPGA's strobe are both high | Proposed 2026-12-22 | Either one failing low turns the light off | Strobe alone |
| D-40 | Board F connects to board A by a 20-way 0.5 mm flat cable (Hirose FH12) with supply and ground placed symmetrically | Proposed 2026-12-22 | A reversed cable does no harm; 2 A of supply contacts against *1.5 A* at worst | Wires; a 2-row board connector |

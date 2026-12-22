---
title: Roadmap
nav_order: 14
---

# Roadmap
{: .no_toc }

Each task has a done-when line so a working session can pick it up and know when to stop. Tracks inside a phase
can run in parallel. Phases follow section 15 of the [study](01-architecture-study.md).

1. TOC
{:toc}

## Phase 0: front end

- [x] Architecture and component study, revision C; revision D adds the SiOnyx comparison (4.4).
- [x] Repository laid out: requirements, decisions, open questions, subsystem pages.
- [ ] Distributor answers on the Boson+ ([Q-1 to Q-4](open-questions.md)). **Done when** the answers are in [Thermal](thermal.md) and section 3.2 of the study.
- [x] SiOnyx quote requested (Q-5). Answered 2026-12-15; comparison in study 4.4, proposal D-21.
- [ ] SiOnyx NDA read and, if acceptable, the interface document read (Q-25, Q-26). **Done when** Aaron has
  decided whether to buy one XRB-1350S for the prototype (D-21).
- [ ] kicad-fab-package can produce a release for the fab chosen for board C (Q-10).
- [ ] Datasheets for the ECX335S, IMX585, Boson and Ti180 read against Q-6, Q-7, Q-8 and Q-11.

### 0B: layout before buying (D-26)

Aaron, 2026-12-22: take the boards and the mechanics further before any parts are bought.

- [x] Space layout of the head unit and battery pack in Onshape, with masses, clearances and board outlines. Layout v0.1, 2026-12-22 ([Mechanical](mechanical.md)).
- [x] Helmet mount chosen: Wilcox G24 on an Ops-Core helmet (D-27), 2026-12-22.
- [ ] Shoe and helmet brim measured (Q-32). **Done when** the shoe and the bridge's rear face in the model are real dimensions.
- [ ] First eyepiece ray trace (Q-21). [Traced 2026-12-22](display-optics.md#eyepiece-ray-trace-results-2026-12-22); it goes into the layout once Q-33 is chosen. **Done when** the eyepiece's length, diameter and mass in the layout come from a prescription.
- [ ] Board D schematic and placement in its 27 x 27 mm outline. **Done when** ERC is clean, the placement fits the height limits and Q-31 has a way count.
- [ ] Board A pin plan and package choice (Q-30, Q-8), then a trial placement in 64 x 42 mm.
- [x] Eye pod, bridge, thermal core housing and battery pack modelled as real parts, in an assembly that moves. Model v0.2, 2026-12-22 ([Mechanical](mechanical.md)).
- [ ] Each board's STEP put into the model in place of its block. **Done when** the clash check passes with all of them.
- [ ] Pod cable chosen (Q-31), then the pod and bridge openings sealed (MEC-5).

## Phase 1: monocular bench prototype

Exit: a fused image on the panel, low-light latency measured, night signal to noise measured at known
illuminance, and the seven decisions in section 9.2 of the study made.

### 1A: buy the prototype parts

- [ ] Ti180 J484 development kit (75 week factory lead time; stock is the risk).
- [ ] Used Boson 320, 60 Hz, bare core with its connector intact.
- [ ] IMX585 mono MIPI module and a 12 mm f/1.4 lens.
- [ ] ECX335S panels (three, because sequencing errors kill them), a vendor HDMI driver board, an 18 mm long-eye-relief eyepiece.
- **Done when** each has a row in [`bom/parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/parts.csv) with the price paid.

### 1B: board C, thermal adapter

- [x] `hw/` set up from kicad-project-template; `hw/thermal-adapter/` created.
- [x] Schematic: 80-pin mating connector, 1.8 V levels and series termination, clean 3.3 V, sync, UART, connector to the dev kit. **Done when** ERC is clean and Q-11 is closed. Revision 0.1, 2026-12-15.
- [x] Layout, DRC, fab check, loop-inductance check on any converter. **Done when** the `hardware` workflow passes. Revision 0.1, 2026-12-15: the workflow passes. Q-28 and Q-29 are open before an order.
- [ ] Fab package released on an `hw-v*` tag and boards ordered (Aaron places the order).
- [ ] Bring-up on the Boson 320. **Done when** rails, levels and sync are measured and raw video reaches the FPGA (THM-4).

### 1C: gateware on the development kit

- [ ] `gateware/` Efinity project for the kit, with simulation running in CI.
- [ ] IMX585 CSI-2 receive, crop, 2x2 bin, black level. **Done when** frames are captured and checked.
- [ ] ECX335S LVDS transmit, first from a test pattern, then genlocked to the sensor (LAT-3). **Done when** the phase between sensor and panel is fixed and measured.
- [ ] Boson parallel capture, frame buffer in LPDDR4, AGC on 16-bit data, upscale and warp.
- [ ] Fusion modes (SYS-3) and symbology.
- [ ] Trial place and route of the two-eye design (Q-15).

### 1D: firmware

- [ ] `firmware/` project on the chosen MCU (Q-9): Boson UART protocol, sensor I2C, OLED SPI initialisation and rail sequencing.
- [ ] Buttons, mode switching, boresight trim (REG-2), calibration storage.

### 1E: bench rig, optics and measurement

- [ ] Latency rig: LED and hot resistor in front of the lenses, photodiode on the eyepiece, scope on both (LAT-4). **Done when** the low-light figure is in [Processing and latency](processing.md).
- [ ] Printed bench mount holding lens, sensor, display and eyepiece on one axis, with the Boson beside it.
- [ ] Calibration target visible in both bands, and the calibration procedure (REG-1).
- [ ] Night tests at known illuminance (Q-12, Q-13).
- [ ] Power and temperature measurements (Q-18).

## Phase 2: order the long-lead and expensive parts

- [ ] Boson+ 640 with the 50 degree lens, once board C is proven on the Boson 320.
- [ ] Second IMX585 module and lens (f/1.4 or f/0.95 per Q-12).
- [ ] Loose Ti180 J484 devices (order earlier if stock looks thin).

## Phase 3: custom electronics

- [ ] Board A, main: Ti180, LPDDR4, MCU, IMU, regulators, sized for two channels.
- [ ] Board D, display (two), and board B, custom sensor carrier, if the purchased module is replaced.
- [ ] Boards E (battery) and F (UI). Board E revision 0.1 drawn and laid out 2026-12-22, in review; its case changes are Q-41.
- [ ] Monocular bring-up on own boards, then fit the Boson+ and measure thermal latency with sync (LAT-2).
- [ ] Populate the second eye; per-eye alignment trim (DSP-6).

## Phase 4: optics and housing

- [ ] Custom eyepiece pair (Q-21).
- [ ] Binocular bridge with interpupillary adjustment in Onshape (MEC-2), helmet interface (Q-20).
- [ ] Calibration and alignment procedure for the binocular unit.
- **Exit:** a wearable binocular unit.

## Phase 5: refinement

- [ ] Temporal noise reduction, if not already in.
- [ ] Gyro reprojection, if Q-17 says it is worth it.
- [ ] Stereo-driven parallax correction (SYS-9), if wanted.

## Risks, in order

From section 14 of the study.

| # | Risk | What is done about it |
|---|---|---|
| 1 | The Boson+ is a single $5,580 part with no spare, and distributor stock is thin | Board C and the gateware are proven on a Boson 320 first (THM-4) |
| 2 | No off-the-shelf eyepiece meets focal length, eye relief and mass together | Bench eyepiece first; custom design is its own task (Q-21) |
| 3 | Ti180 factory lead time is 75 weeks | Buy the kit now and loose devices early |
| 4 | Low-light performance below starlight will not match a tube | Illuminator and thermal cover it; expectations set in [Low light](low-light.md) |
| 5 | Binocular alignment and IPD mechanics | Electronic per-eye trim (DSP-6); rigid per-eye pods |
| 6 | ECX335S documentation is informal and sequencing errors kill panels | Buy three; sequence in hardware (PWR-3) |

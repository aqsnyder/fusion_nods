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

- [x] Architecture and component study, revision H. What changed stands [at its top](01-architecture-study.md).
- [x] Repository laid out: requirements, decisions, open questions, subsystem pages.
- [x] Distributor answers on the Boson+ ([Q-1 to Q-4](open-questions.md)). Answered 2026-12-25 from FLIR's data sheet and a shop's pages: [Thermal](thermal.md). Which grade to buy is still open (Q-2).
- [x] SiOnyx quote requested (Q-5). Answered 2026-12-15; comparison in study 4.4, proposal D-21.
- [ ] SiOnyx NDA read and, if acceptable, the interface document read (Q-25, Q-26). **Done when** Aaron has
  decided whether to buy one XRB-1350-S65 for the prototype (D-81).
- [x] kicad-fab-package can produce a release for the fab of each board, tried on all ten, 2027-01-01. Which fab gets the order is Q-10.

### 0B: layout before buying (D-26)

Aaron, 2026-12-22: take the boards and the mechanics further before any parts are bought.

- [x] Helmet mount chosen: Wilcox G24 on an Ops-Core helmet (D-27), 2026-12-22.
- [x] Eyepieces ray traced, the wide goggle chosen (D-29), 2026-12-22 ([Display and optics](display-optics.md)).
- [x] Head unit and battery pack modelled as real parts, in an assembly that moves, with walls, overlaps, seals and the order of assembly checked and a source for each part. Model v0.15, 2026-12-31 ([Mechanical](mechanical.md)).
- [x] Head, FAST SF helmet and G24 mount in the model, and the goggle moved clear of the brim to where the mount reaches it, 2026-12-22 ([on the helmet](mechanical.md#on-the-helmet), D-56).
- [x] Cameras moved from the brow to eye height, so that a red dot on a rifle works through the goggle, 2026-12-23 (D-59, [Aiming with a gun](aiming.md)).
- [x] Everything sealed and stiffened for 20 m of water, an aircraft's hold, knocks at the mount and vibration, calculated part by part, 2026-12-23 ([Toughness](toughness.md)).
- [x] Battery pack for four cells in a metal case, and its cable under the helmet mount, 2026-12-23 (D-60, D-65, D-67).
- [x] Stock, price and state of every board part read, and the discontinued and ending ones swapped, 2026-12-23 ([Part forecast](part-forecast.md)).
- [x] An FPGA for the cold on board A, a connector for the cold and 1.5 A of charging on board E, a third supply contact to each screen, 2026-12-23 (Q-40, Q-59, D-72).
- [x] The lens cell stops before a lens can touch the screen, 2026-12-23 ([Mechanical](mechanical.md#what-is-still-a-guess)).
- [x] A near lens in one of the two flaps for hands and maps, ray traced and drawn, 2026-12-23 (D-83, [close work](low-light.md#close-work)). Left: which strength (Q-92).
- [ ] Mount shoe measured (Q-32). **Done when** the model has its real holes and height.
- [x] The battery cable unplugs at the goggle, as on an AN/PVS-31A, and under the mount, 2026-12-23 (D-57, D-65). Left: drawings and a quote (Q-72, Q-73).
- [x] Board D takes its screen's supplies down in the right order when a plug is pulled, 2026-12-23 (D-71). Laid out again 2027-01-01 with a switch that limits its current and a sensor for warmth and damp (D-144). Left: to measure the first one (Q-102).
- [x] Boards A, B, D, E and F drawn and laid out in their outlines from the model, 2026-12-22, and run through every KiCad tool. Each board's README says what is open.
- [x] Thermal flex, camera flex and light boards drawn ([boards](boards.md)). Left before an order: Q-71.
- [x] Each KiCad board in the model in place of its blocks, 2026-12-22 ([fit check](mechanical.md#mcad-and-ecad-stay-in-step)).
- [x] Drawings with threads, fits and tolerances for the 25 metal parts, and STEP files for all 30 parts to make, for v0.15.6 on 2027-01-02 ([`mechanical/parts/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/parts)). No shop has seen them yet. The housing waits for FLIR's drawing of the core (Q-28).
- [x] The data sheet of every chip read to its end and held against the design, 2026-12-25 (D-99 to D-113).
- [x] Every sheet and layout of all ten boards looked at with [kicad-review](https://github.com/aqsnyder/kicad-review), and every circuit gone through once more,
  2026-12-31: none was wrong. Board A got capacitors at the FPGA's quiet balls, and each board an architecture drawing and [notes for a reviewer](boards.md#tool-flow).
- [x] Lanes of cameras and screens added up from chip to chip, 2026-12-25 (D-114).
- [x] The settings of the battery's gauge, and a program that writes them from a Raspberry Pi, 2026-12-25 (D-109). Left: its cells' chemistry (Q-43).
- [x] A [printed goggle to try on](try-on.md): thirteen files with the real outside, weight and balance, 2026-12-24 (D-92).
- [ ] That goggle tried on the helmet and behind an unloaded rifle, before any metal is cut (Q-32). **Done when** its [nine questions](try-on.md#what-to-find-out) are answered.
- [ ] Fog before its eyes and ice on its keys, tried in the cold (Q-110, Q-111).
- [ ] A quote for the custom pancake lens, by its [drawing](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/parts/FN-104.pdf) (Q-21, D-148). Asked 2027-01-01.

## Phase 1: monocular bench prototype

Exit: a fused image on the panel, low-light latency measured, night signal to noise measured at known
illuminance, and the seven decisions in section 9.2 of the study made.

### 1A: buy the prototype parts

In [four steps](bench.md#what-to-buy-first), each of which answers questions for the next: camera and lenses on a Raspberry Pi 5, the two screens, the Boson 320 with board C, and then the kit with the rest.
Aaron began with the first of them on 2026-12-24 (D-96).

- [ ] Ti180 J484 development kit. DigiKey had 6 left on 2026-12-24, and the factory takes 75 weeks. The [Topaz Tz170 kit](part-forecast.md#a-second-fpga-for-the-same-pads) does for one eye too (D-88).
- [ ] Used Boson 320, 60 Hz, bare core with its connector intact and a [6.3 or 4.3 mm lens](thermal.md#which-lens-the-stand-in-should-have).
- [ ] IMX585 mono MIPI module [with its sync pins on pads](bench.md#the-cameras-module) (Q-7), and three each of the two f/1.0 M16 lenses, 8.45 and 5.1 mm (Q-34).
- [ ] One 1.03" screen with a ready-made pancake lens on it, and the same screen with its HDMI driver board, which is also the spare.
- [ ] The small things: a board with the STM32G474, a motion sensor, two Raspberry Pi Picos, buttons and wires ([the list](bench.md#what-it-takes)).
- [x] What holds the first camera, its lens and the Raspberry Pi, [to print](bench.md#the-lens-on-the-camera): 2026-12-24, not printed yet.
- [x] A program for the Raspberry Pi that takes the night pictures and shows at once what the goggle would make of them, worked from a phone: 2026-12-24, tried with a made-up camera.
- [ ] [An evening outside](evening.md) with that camera and both lenses, in January or early February without a moon. **Done when** Aaron knows whether the picture in starlight is good enough (Q-12) and which lens it is to be (Q-34).
- **Done when** each has a row in [`bom/parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/parts.csv) with the price paid.

### 1B: board C, thermal adapter

- [x] `hw/` set up from kicad-project-template; `hw/thermal-adapter/` created.
- [x] Schematic: 80-pin mating connector, 1.8 V levels and series termination, clean 3.3 V, sync, UART, connector to the dev kit. **Done when** ERC is clean and Q-11 is closed. Revision 0.1, 2026-12-15.
- [x] Layout, DRC, fab check, loop-inductance check on any converter. **Done when** the `hardware` workflow passes. Revision 0.1, 2026-12-15: the workflow passes. Its connector to the kit was the wrong way round and was turned on 2026-12-24 (Q-29). Q-28 is open before an order.
- [ ] Fab package released on an `hw-v*` tag and boards ordered (Aaron places the order).
- [ ] Bring-up on the Boson 320. **Done when** rails, levels and sync are measured and raw video reaches the FPGA (THM-4).
- [ ] An hour with FLIR's app: the core's [settings](thermal.md#what-has-to-be-set-once), and its own calibration tried behind a piece of germanium (D-101).

### 1C: gateware on the development kit

- [x] The picture path of both eyes written and simulated at full size, in CI: camera corrections, 2x2 night mode, lens map per colour, thermal capture, contrast, upscale and warp, fusion modes (SYS-3), screen timing. 2026-12-23: [what came out](picture-path.md).
- [x] The rest of what the FPGA does, written and simulated the same way: list of bad pixels, noise reduction over several night pictures (LL-4), signs for the wearer (SYS-6), and the slow lines: I2C, supplies and resets of cameras and screens, the core's serial line, the lights' pulses. 2026-12-23 (D-77 to D-80).
- [x] What plugs into what on the bench, every wire, and the pins and clocks of the FPGA on the kit, checked against the boards. 2026-12-24: [the bench](bench.md).
- [ ] Efinity project for the kit, with Efinix's CSI-2 and DSI cores and its memory controller. The tool is free, but Aaron has to [register with Efinix and ask for the licence](https://www.efinixinc.com/products-efinity.html).
- [ ] Trial place and route of the two-eye design (Q-15), and the power estimate from it (Q-57). Our own count says 66 % of the logic and 80 % of the memory blocks.
- [ ] The screen adapter (D-95) built with board D and tried by [its list](https://github.com/aqsnyder/fusion_nods/blob/main/hw/screen-adapter/README.md#first-power-up). It is drawn, routed and through every check since 2026-12-24.
- [ ] Screen over MIPI DSI, first from a test pattern: 1,632 rows and 35 empty ones, or 1,760 and 24, by the lens, turned by 180 degrees (Q-86). Then on the common frame counter (LAT-3). **Done when** the phase between sensor and panel is fixed and measured.
- [ ] IMX585 over CSI-2: all its rows, then only those that are shown (Q-98). **Done when** frames are captured and checked.
- [ ] A Boson's pixels in the picture. **Done when** heat lies where the low light shows its source (REG-1).
- [ ] The slow lines tried on the kit: a camera and a screen switched on and set up through the FPGA.
- [ ] Noise reduction tried at night, standing and walking (Q-88), and with a warm camera (Q-87).
- [ ] Longer exposures tried on the first camera (Q-90), and SiOnyx's camera beside it (D-81).
- [ ] Reading glasses of three strengths held before the first camera, to choose the near lens (Q-92).

### 1D: firmware

- [x] The microcontroller's program written for board A: start, stop and what to do when a part fails; setup of cameras, screens and thermal core; exposure; buttons, settings (REG-2), signs; infrared lights; battery; calibration in the flash. 2026-12-23 (D-84 to D-87): [what it does, and what came out](firmware.md). A button that sticks doesn't take the others with it any more, 2026-12-26 (D-125).
- [x] For every picture: how far the head has turned, from the motion sensor ([what the FPGA wants, and when](https://github.com/aqsnyder/fusion_nods/blob/main/firmware/README.md#what-the-fpga-wants-and-when)). In time in the simulation, where the finished program runs instruction by instruction on a simulated chip.
- [x] The program in a version for the bench, where the chip sits on a bought board without a battery and with one eye. In the simulation since 2026-12-24.
- [ ] The program on a real STM32G474, [wired to the development kit](bench.md#every-wire). **Done when** a camera, a screen and a Boson run through it, and its times are measured.
- [ ] The motion sensor's axes and delay (Q-94), the buttons and the flip on a helmet (Q-95), the camera's exposure (Q-96).
- [x] An update of both chips through the battery socket (SYS-7): loader, first design for the FPGA, adapter, and the program for a computer. Written and simulated 2026-12-24 (D-89 to D-91): [how it goes, and what came out](firmware.md#updates-without-opening-the-goggle).
- [ ] The same on the bench, with a Pico as the adapter (Q-97). **Done when** a new program and a new FPGA design went in that way, and pulling the plug in the middle did no harm.

### 1E: bench rig, optics and measurement

- [ ] [Latency rig](processing.md#measuring-it): a blink of light before the camera, hot water behind a turning disc before the core, a photodiode at the screen's lens, a scope on all of it (LAT-4). **Done when** the low-light figure is in [Processing and latency](processing.md).
- [ ] Printed bench mount: the screen module straight behind one camera, and the Boson 31 mm beside it, as in the goggle (D-59).
- [ ] Look through the ready-made pancake lens at a letter chart, measure it (Q-119), and decide on the custom pair (Q-21).
- [x] How a goggle is calibrated: a board with dots that low light and heat both see, photographs through the eyepieces, and the program that works out the goggle's data from them. Written and tried on made-up goggles 2026-12-24 (D-94): [how it goes, and what came out](calibration.md).
- [x] How the lenses of an eyepiece get to the middle of the ring that turns them, so that the picture stays put when the wearer makes it sharp. Five photographs say which way to push. Tried on made-up eyepieces 2026-12-26 (D-127): [how it goes](calibration.md#first-the-lenses-in-the-middle-of-their-eyepiece).
- [ ] The calibration on the bench: the board with dots made, one small camera behind the lens (REG-1, Q-99). **Done when** the program calls the second round good.
- [x] How each requirement is tried on the bench, and what counts as good. 2026-12-24: [the list](bench.md#what-it-has-to-prove).
- [ ] Night tests [at known illuminance](bench.md#what-it-has-to-prove) (Q-12), with the 8.45 mm lens and the 5.1 mm one side by side: is a picture that is less high but sharper and brighter worth it (Q-34), and would a still narrower one be (Q-78)?
- [ ] Power and temperature measurements (Q-18).

## Phase 2: order the long-lead and expensive parts

- [ ] Boson+ 640 with the 50 degree lens, once board C is proven on the Boson 320.
- [ ] Second IMX585 module and lens (Q-12, Q-34), second screen.
- [ ] Loose Ti180 J484 devices (order earlier if stock looks thin).

## Phase 3: custom electronics

- [ ] Board A, main. Revision 0.1 is drawn and laid out; what is left before an order is Q-56 to Q-60.
- [ ] Board B, sensor (two). Revision 0.1 is drawn and laid out; what is left before an order is Q-51, Q-52 and Q-54.
- [ ] Board D, display (two). Revision 0.1 is drawn and laid out; what is left before an order is Q-66 and Q-67.
- [ ] Boards E (battery) and F (UI). Revision 0.1 of both is drawn and laid out; what is left before an order is Q-40 to Q-49.
- [ ] Monocular bring-up on own boards, then fit the Boson+, set it up with FLIR's app, calibrate it behind its window (D-101), and measure thermal latency with sync (LAT-2).
- [ ] Populate the second eye.

## Phase 4: optics and housing

- [ ] Eyepieces: the custom pancake pair, or the ready-made ones in [their own pod body](mechanical.md#the-pod-for-the-ready-made-eyepiece) (Q-21, D-152).
- [ ] The machined set, from a model that has the [measured lens](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/ONSHAPE.md#left-for-the-next-version) in it (Q-34), after the [printed one](try-on.md) has been on the helmet (0B). Each part [on a scale](mechanical.md#where-the-last-10-g-came-off) as it comes (MEC-1).
- [ ] Bare battery socket at 20 m of water, before the bridge is cut ([what falls short](toughness.md#what-falls-short)).
- [ ] The battery pack with one cell that is made to fail, outdoors or at a test house (PWR-5, Q-104), before anyone wears one. Until then a camera battery on a plate runs the goggle (D-132). One good cell in a freezer (Q-109).
- [ ] A bought screen switched on at -40 °C (Q-77), before the pods are cut.
- [ ] The two [caps for the day](try-on.md#what-to-print) tried on with the printed goggle (D-133), and the lens of the first bought module held into the sun (Q-105).
- [ ] The [test plan](toughness.md#how-it-will-be-tested): leak test of the empty metal, 20 m in a pressure pot, cold and heat, falls and a shaker with a dummy core, the hot jet last. Only then the electronics (MEC-5, ENV-1 to ENV-10, ENV-13).
- [ ] Fuel and insect repellent on offcuts (ENV-18, Q-113), and a lighter's spark on every cover, with dead boards behind it (ENV-17, Q-112).
- [ ] The empty metal, closed, two weeks in damp air with weighed bags of drying agent inside (ENV-6, Q-106).
- [ ] The first pod's metal and the button lid in play sand, before the lenses go in (ENV-3, Q-108). Then the pod on a network analyser, and later a radio beside the goggle (ENV-12, Q-85).
- [ ] The hard case with its foam (D-136), and the [printed goggle](try-on.md) let fall in it 26 times with a shock sensor (ENV-8, Q-107), before any metal goes into it.
- [ ] A printed stand that holds the goggle before two small cameras, the eyepieces' lenses [pushed to the middle](calibration.md#first-the-lenses-in-the-middle-of-their-eyepiece) (D-127), and then the goggle [calibrated](calibration.md) in it (DSP-6, REG-1, Q-99).
- **Exit:** a wearable binocular unit.

## Phase 5: refinement

- [ ] Gyro reprojection, if Q-17 says it is worth it.
- [ ] Stereo-driven parallax correction (SYS-9), if wanted.

## Risks, in order

From section 14 of the study, brought up to the wide layout.

| # | Risk | What is done about it |
|---|---|---|
| 1 | The Boson+ is a single $5,847 part with no spare, and distributor stock is thin | Board C and the gateware are proven on a Boson 320 first (THM-4) |
| 2 | The custom pancake lens costs more than the thermal core, its films have to be flat and lie true, and one face has to be smoother than its makers promise (Q-117) | Start with ready-made pancake lenses; ask for a quote and one sample before a pair (Q-21) |
| 3 | The f/1.0 board lenses may be soft wide open, or focus infrared elsewhere | Samples of both on a bought module before anything depends on them (Q-34). An 8 mm f/1.4 is the fallback, with a longer housing |
| 4 | Ti180 factory lead time is 75 weeks | Buy the kit and loose devices early. The Topaz Tz170 fits the same pads, and its kit does for the bench (D-88) |
| 5 | On dark nights the low-light picture doesn't match an image tube: in clear starlight the tube makes use of *4 times* as much light | [Noise reduction](picture-path.md#by-starlight) wins part of it back, [longer exposures](picture-path.md#longer-exposures-while-the-head-is-still) more while the head is still. SiOnyx's camera would be a better sensor (D-81). Heat and our own infrared light stand in below that. What to expect: [Low light](low-light.md#what-to-expect-at-night), [against the tube](pvs-31a.md#in-the-dark) |
| 6 | The screen's documentation is confidential and informal, and sequencing errors kill screens | Buy a spare; sequence in hardware (PWR-3) |
| 7 | Alignment between the eyes | Electronic per-eye trim (DSP-6); each pod slides on two ground pins |
| 8 | Water, cold or a fall gets in where only a calculation says it doesn't | Test the metal empty and with a heater first ([test plan](toughness.md#how-it-will-be-tested)); the Boson+ comes last |
| 9 | Parts with long lead times: FPGA 75 weeks, memory 99 weeks | [Part forecast](part-forecast.md): what fits in their place, and what to buy first |

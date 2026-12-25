---
title: Thermal channel
nav_order: 4
---

# Thermal channel

The working page for the thermal core and its adapter board. The reasoning and the candidate table are in
sections 3 and 6.3 of the [study](01-architecture-study.md). Requirements: THM-1 to THM-6, LAT-2.

## Chosen parts

| | Final unit | Prototype |
|---|---|---|
| Core | Teledyne FLIR Boson+ 640, 640x512, 12 um, 60 Hz | Used FLIR Boson 320, 60 Hz |
| Lens | 9.2 mm f/1.01, catalogue 49.9 x 39.3 degrees (45.3 degrees horizontal paraxial), sharp from 7.5 m on | Whatever the used core carries, commonly 13.8 or 18 mm (16 or 12 degrees of the field) |
| Order code | 22640AS50, without a shutter 23640AS50 | |
| Price | $5,580 checked for the professional-grade 14 mm variant; the 50 degree price is on the open quote (Q-1) | $340-380 on eBay |
| Mass, power | 36 g with its lens, 31 g without a shutter; 21 x 21 x 40 mm; *1.0 to 1.3 W*, and 1.8 W more while its shutter moves | 30-45 g with lens; 0.5-1.0 W |
| Pipeline delay | About 6 ms, and *8 ms* until a pixel has left the core: 88 empty rows come before the first of its picture | 24-25 ms |

All 640 columns are shown, in the middle 50 x 40 degrees of a low-light picture that is 72 degrees wide, upscaled *2.9 times*. Outside that box
the picture is low light only. A wider lens would cover more with coarser pixels.

## Interface to the system

| Signal group | Detail | Goes to |
|---|---|---|
| Video | 16-bit parallel CMOS, 1.8 V, raw pre-AGC | FPGA, through either form of board C |
| Control | UART, FLIR command protocol | MCU |
| Sync | External frame sync in (`EXT_SYNC`, pin 72), so the core follows the common counter | From the FPGA (Q-4) |
| Power | Clean 3.4 V (D-100) | On the bench from board C, in the goggle from board A |
| Connector | 80-pin Hirose DF40 on the core | Mate on the bench: DF40HC(4.0)-80DS-0.4V(51), 4.0 mm stack (Q-11, answered). In the goggle: DF40C-80DS-0.4V(51), 1.5 mm |

Teledyne FLIR states that the Boson+ shares its mechanical, electrical and video interface with every Boson.
That is why board C can be designed and proven with the Boson 320.

### What the core asks for

From FLIR's [data sheet of the Boson+](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf), release 117 of September 2026 (its address still says 114), read to its end on 2026-12-25:

| FLIR asks for | Here |
|---|---|
| 3.14 to 3.46 V at the core's pins with at most 60 mV of ripple, up within 1 ms, and 1.03 A at most, while its shutter moves | 3.40 V on boards A and C. *3.25 V* arrive even then, and 3.14 V with every part on the way at its worst ([board A](https://github.com/aqsnyder/fusion_nods/blob/main/hw/main-board/README.md#the-thermal-cores-33-v)) |
| Never more than 1.98 V on a signal | Board A's bank for the core is fixed at 1.8 V, board C has buffers in between |
| `RESET` pulled low or left alone, never driven high | An open drain, without a pull-up |
| 4.4 to 5.25 V on the pin that tells it of a computer | The microcontroller measures the USB-C socket first and lets 4.4 to 5.1 V through ([firmware](firmware.md#what-it-does-by-itself)) |
| Sync pulses longer than 90 ns, at 60.0 ±0.25 Hz and without gaps | 1.7 µs, 60.000 times a second, also while the cameras change between day and night |
| No commands before it has started, which takes 2.5 to 3 s | The microcontroller waits for its first picture |
| At most 80 °C at its rear face, and the heat out over the whole of it | *1 °C* above the housing, but through its lower half only: [below](#board-c) |
| No lasting force on its lens | The four corners of its body bear on the housing. Round the lens lies only an O-ring |
| Its magnesium frame joined to the housing's metal, against radio | **Not yet:** it touches anodised metal, soft pads and rubber. On the list for the model's [next version](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/ONSHAPE.md#left-for-the-next-version) (Q-85) |

Its picture comes as the FPGA expects it: 27 MHz, 750 clocks for a row, 600 row times for a picture, the first 88 of them empty.

## What has to be set once

A new core would not work with our FPGA. Two things the microcontroller sets at every start. The other two are set once and saved in the core:

| | As it comes | Here | Otherwise |
|---|---|---|---|
| **Telemetry,** two rows of numbers above the picture | On | **Off,** once | The heat would lie two rows too low (REG-1), and the FPGA would take the numbers for something very hot or cold |
| **CMOS output** | Continuous: at a pace of its own, a picture now and then twice | **One-shot,** once | The core doesn't keep to the common counter |
| Outer sync | Off | Slave, at every start | The same |
| Flat field | By itself, whenever the core thinks fit | When the microcontroller says so, at every start | The heat stands still for a moment while someone aims (THM-6) |

Raw 16 bits, high gain and all 60 pictures a second are as they should be.

It is done with FLIR's own app over USB (D-101): on the bench through board C, in the goggle through board A's socket, which is reached when the bottom cover is off. Make all four settings there, save them as
the core's defaults, switch it off and on, and look whether they are still there. While telemetry is on it has a use: words 89 to 91 of its row are always `0x5A5A`, `0xA55A` and `0xA5A5`, which shows whether
all 16 data lines get through.

### Its own calibration, behind the window

FLIR calibrates each core as it comes, in free air. Behind a window it wants a further calibration (section 6.13), and also where the core gets more than 1 °C warmer or cooler than it would in free air. In the
goggle it looks through germanium. So this comes once, with the core in its housing, the window before it, and everything warm:

1. FLIR's app on the same USB cable leads through it.
2. An even black surface before the window, at the temperature of the room, so near that the core sees nothing else.
3. The same surface 20 °C warmer.

*A flat pot painted matt black should do, first with cold and then with warm water in it.* After that comes the [calibration of the whole goggle](calibration.md), which finds out where the heat lies.

## Board C

Board C has two forms, because the bench and the goggle ask for different things.

| | Bench adapter, `hw/thermal-adapter/` | Goggle flex, `hw/thermal-flex/` |
|---|---|---|
| Joins the core to | QSE1 of Efinix's FMC-to-QSE card on the development kit (D-22) | Board A, through a 39-way 0.3 mm connector ([pin list](boards.md#thermal-core-to-a)) |
| Size | 51.5 x 46.0 mm, 4 layers: signals, ground, supply planes, signals | 2-layer flex, 41.0 mm long, 19.6 mm wide at the core, 12.0 mm at the tail, folded three times (D-54) |
| Core I/O | Every signal buffered at 1.8 V with 33 ohm in series (D-23). Video and UART out through three SN74AVC8T245; UART in, sync and reset through single gates | Straight through. Board A's bank for the core is fixed at 1.8 V. The pull-ups FLIR asks for, on UART in and pin 58, are on the flex |
| Sync | `EXT_SYNC` through a direction-controlled buffer: the core drives the host, or the host drives the core (Q-4) | Straight through |
| Supply | 5 V from USB-C or the host, eFuse, 3.4 V buck, load switch (0.5 ms rise), ferrite bead. 1.8 V for the buffers from the switched rail | 3.4 V from board A, decoupled at the core |
| USB | The core's USB 2.0 on the USB-C connector, so FLIR's software works on the bench without the FPGA | To board A |
| State | Revision 0.1 drawn and laid out, in review. [Notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md) | Revision 0.1 drawn and laid out, in review. [Notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-flex/README.md) |

Nothing has been ordered. Open before an order of the bench adapter: the connector's pad numbering against a real core and the
core's mounting holes (Q-28), and a look at Efinix's card, which so far is known from photographs only (Q-29).

In the goggle two pillars of the rear cover press through soft pads on the lower half of the core's rear face and carry its heat out. The upper half belongs to the flex and its
connector. [Calculated for the whole goggle](toughness.md#cold-and-heat) the core stands *1 °C* above the housing. But FLIR wants no temperature difference across it either (section 9.4), and one-sided cooling,
with the FPGA warming the housing below, can shade the picture between two flat-field corrections. The bench test below shows whether it does.

## What the stand-in cannot show

- Full-field registration: the Boson 320's narrow lens covers only the middle of the display.
- The 8-10 ms thermal latency: the older core's own delay is 25 ms.

Both wait for the Boson+.

## Bring-up checklist (Boson 320 first)

- [ ] Mating connector's 3V3 and GND pads checked with a meter against the core's connector (Q-28).
- [ ] Rails measured with no core fitted, then with 3.3 ohm in its place: as much as it takes while its shutter moves.
- [ ] Logic levels and sync pulse checked on a scope at the connector.
- [ ] FLIR's app finds the core over USB. The [settings](#what-has-to-be-set-once) are made, saved, and still there after switching off and on.
- [ ] Core answers on UART.
- [ ] 16-bit video captured in the FPGA; frame rate and line timing recorded, and all 16 data lines checked.
- [ ] Slave-sync mode tried; phase to display sync recorded.
- [ ] Flat-field correction behaviour noted (freeze of about 0.3-0.5 s on shuttered cores).
- [ ] Cooled only through the lower half of its rear face, as in the goggle: a uniform scene stays even from cold to 30 minutes.
- [ ] Its [own calibration](#its-own-calibration-behind-the-window) tried once, before the germanium window or a piece of the same.

## Things that do not change with electronics

- The microbolometer's thermal time constant is about 8-12 ms, so fast head turns smear the thermal image.
- LWIR does not pass through glass or polycarbonate. The window before the thermal lens is germanium (Q-76).

## Fallbacks

If the Boson+ is dropped: an imported 640x512 60 Hz core with a 9 mm lens (measure its latency before layout)
or a used Boson 640 (25 ms pipeline delay). Only board C changes. What to ask an import seller is listed in
section 3.2 of the study.

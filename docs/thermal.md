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
| Lens | 9.2 mm compact, catalogue 50 degrees (45.3 degrees horizontal paraxial) | Whatever the used core carries, commonly 13.8 or 18 mm (16 or 12 degrees of the field) |
| Price | $5,580 checked for the professional-grade 14 mm variant; the 50 degree price is on the open quote (Q-1) | $340-380 on eBay |
| Mass, power | 7.5 g without lens, 36 g with (datasheet rev 114); 21 x 21 x 40 mm; about 1.0 W | 30-45 g with lens; 0.5-1.0 W |
| Pipeline delay | About 6 ms, and *8 ms* until a pixel has left the core: 88 empty rows come before the first of its picture | 24-25 ms |

All 640 columns are shown, in the middle 50 x 40 degrees of a low-light picture that is 72 degrees wide, upscaled *2.9 times*. Outside that box
the picture is low light only. A wider lens would cover more with coarser pixels.

## Interface to the system

| Signal group | Detail | Goes to |
|---|---|---|
| Video | 16-bit parallel CMOS, 1.8 V, raw pre-AGC | FPGA, through either form of board C |
| Control | UART, FLIR command protocol | MCU |
| Sync | External frame sync in, so the core is slaved to the display | From the FPGA. Listed in the Boson+ datasheet (Q-4); routed either way |
| Power | Clean 3.3 V | On the bench from board C, in the goggle from board A |
| Connector | 80-pin Hirose DF40 on the core | Mate on the bench: DF40HC(4.0)-80DS-0.4V(51), 4.0 mm stack (Q-11, answered). In the goggle: DF40C-80DS-0.4V(51), 1.5 mm |

Teledyne FLIR states that the Boson+ shares its mechanical, electrical and video interface with every Boson.
That is why board C can be designed and proven with the Boson 320.

The connector, pin numbers, supply limits (3.14 to 3.46 V, 60 mV peak to peak of ripple, rise in 1 ms or
less) and the 1.98 V absolute maximum on the I/O pins were checked on 2026-12-15 against the public Boson
datasheet, 102-2013-40 revision 340. That datasheet is for the Boson, not the Boson+.

The [Boson+ datasheet, revision 114](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf)
(read 2026-12-22) lists the same 16-bit CMOS bus, `EXT_SYNC` on the same pin 72 and a slave mode (Q-3, Q-4). The
pulse timing limits and the delay in slave mode are still open.

## Board C

Board C has two forms, because the bench and the goggle ask for different things.

| | Bench adapter, `hw/thermal-adapter/` | Goggle flex, `hw/thermal-flex/` |
|---|---|---|
| Joins the core to | QSE1 of Efinix's FMC-to-QSE card on the development kit (D-22) | Board A, through a 39-way 0.3 mm connector ([pin list](boards.md#thermal-core-to-a)) |
| Size | 51.5 x 46.0 mm, 4 layers: signals, ground, supply planes, signals | 2-layer flex, 41.0 mm long, 19.6 mm wide at the core, 12.0 mm at the tail, folded three times (D-54) |
| Core I/O | Every signal buffered at 1.8 V with 33 ohm in series (D-23). Video and UART out through three SN74AVC8T245; UART in, sync and reset through single gates | Straight through. Board A's bank for the core is fixed at 1.8 V. The pull-ups FLIR asks for, on UART in and pin 58, are on the flex |
| Sync | `EXT_SYNC` through a direction-controlled buffer: the core drives the host, or the host drives the core (Q-4) | Straight through |
| Supply | 5 V from USB-C or the host, eFuse, 3.3 V buck, load switch (0.5 ms rise), ferrite bead. 1.8 V for the buffers from the switched rail | 3.3 V from board A, decoupled at the core |
| USB | The core's USB 2.0 on the USB-C connector, so FLIR's software works on the bench without the FPGA | To board A |
| State | Revision 0.1 drawn and laid out, in review. [Notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md) | Revision 0.1 drawn and laid out, in review. [Notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-flex/README.md) |

Nothing has been ordered. Open before an order of the bench adapter: the connector's pad numbering against a real core and the
core's mounting holes (Q-28), and a look at Efinix's card, which so far is known from photographs only (Q-29).

In the goggle two pillars of the rear cover press on the lower half of the core's rear face and carry its heat out, with *about
2 K* lost in the pads at 1 W. The flex uses the upper half, where the connector is. FLIR asks for heat to leave through the whole
rear face and for no temperature difference across the core ([Boson datasheet rev 340](https://groupgets-files.s3.amazonaws.com/boson/documents/Boson%20datasheet,%20102-2013-40,%20Rev%20340.pdf),
sections 9.1 and 9.4). One-sided cooling, with the FPGA warming the housing below, can shade the picture between two flat-field
corrections. The bench test below shows whether it does.

## What the stand-in cannot show

- Full-field registration: the Boson 320's narrow lens covers only the middle of the display.
- The 8-10 ms thermal latency: the older core's own delay is 25 ms.

Both wait for the Boson+.

## Bring-up checklist (Boson 320 first)

- [ ] Mating connector's 3V3 and GND pads checked with a meter against the core's connector (Q-28).
- [ ] Rails measured with no core fitted.
- [ ] Logic levels and sync pulse checked on a scope at the connector.
- [ ] Core answers on UART.
- [ ] 16-bit video captured in the FPGA; frame rate and line timing recorded.
- [ ] Slave-sync mode tried; phase to display sync recorded.
- [ ] Flat-field correction behaviour noted (freeze of about 0.3-0.5 s on shuttered cores).
- [ ] Cooled only through the lower half of its rear face, as in the goggle: a uniform scene stays even from cold to 30 minutes.

## Things that do not change with electronics

- The microbolometer's thermal time constant is about 8-12 ms, so fast head turns smear the thermal image.
- LWIR does not pass through glass or polycarbonate. The thermal lens is its own front window.

## Fallbacks

If the Boson+ is dropped: an imported 640x512 60 Hz core with a 9 mm lens (measure its latency before layout)
or a used Boson 640 (25 ms pipeline delay). Only board C changes. What to ask an import seller is listed in
section 3.2 of the study.

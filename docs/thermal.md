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
| Pipeline delay | About 6 ms | 24-25 ms |

The 40 degree display window uses the centre 558 of the Boson+'s 640 columns, upscaled 2.58x to 1440 pixels.
That leaves 41 columns each side for registration and parallax shifts.

## Interface to the system

| Signal group | Detail | Goes to |
|---|---|---|
| Video | 16-bit parallel CMOS, 1.8 V, raw pre-AGC | FPGA, through board C |
| Control | UART, FLIR command protocol | MCU |
| Sync | External frame sync in, so the core is slaved to the display | From the FPGA. Listed in the Boson+ datasheet (Q-4); routed either way |
| Power | Clean 3.3 V | Board C regulator |
| Connector | 80-pin Hirose DF40 on the core | Mate: DF40HC(4.0)-80DS-0.4V(51), 4.0 mm stack (Q-11, answered) |

Teledyne FLIR states that the Boson+ shares its mechanical, electrical and video interface with every Boson.
That is why board C can be designed and proven with the Boson 320.

The connector, pin numbers, supply limits (3.14 to 3.46 V, 60 mV peak to peak of ripple, rise in 1 ms or
less) and the 1.98 V absolute maximum on the I/O pins were checked on 2026-12-15 against the public Boson
datasheet, 102-2013-40 revision 340. That datasheet is for the Boson, not the Boson+.

The [Boson+ datasheet, revision 114](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf)
(read 2026-12-22) lists the same 16-bit CMOS bus, `EXT_SYNC` on the same pin 72 and a slave mode (Q-3, Q-4). The
pulse timing limits and the delay in slave mode are still open.

## Board C

Revision 0.1 is drawn and laid out in `hw/thermal-adapter/` and is in review. Nothing has been ordered. The
board's own [README](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md) has the host pin map, jumpers, test points and bring-up order.

| | |
|---|---|
| Size | 51.5 x 46.0 mm, 4 layers: signals, ground, supply planes, signals |
| Host | Plugs onto QSE1 of Efinix's FMC-to-QSE card on the development kit (D-22) |
| Core I/O | Every signal buffered at 1.8 V with 33 ohm in series (D-23). Video and UART out through three SN74AVC8T245; UART in, sync and reset through single gates |
| Sync | `EXT_SYNC` through a direction-controlled buffer: the core drives the host, or the host drives the core (Q-4) |
| Supply | 5 V from USB-C or the host, eFuse, 3.3 V buck, load switch (0.5 ms rise), ferrite bead. 1.8 V for the buffers from the switched rail |
| USB | The core's USB 2.0 on the USB-C connector, so FLIR's software works on the bench without the FPGA |

Open before an order: the connector's pad numbering against a real core and the core's mounting holes (Q-28),
and the adapter card's standoff spacing and orientation (Q-29). See [Electronics and boards](boards.md).

## What the stand-in cannot show

- Full-field registration: the Boson 320's narrow lens covers only the middle of the display.
- The 7-8 ms thermal latency: the older core's own delay is 25 ms.

Both wait for the Boson+.

## Bring-up checklist (Boson 320 first)

- [ ] Mating connector's 3V3 and GND pads checked with a meter against the core's connector (Q-28).
- [ ] Rails measured with no core fitted.
- [ ] Logic levels and sync pulse checked on a scope at the connector.
- [ ] Core answers on UART.
- [ ] 16-bit video captured in the FPGA; frame rate and line timing recorded.
- [ ] Slave-sync mode tried; phase to display sync recorded.
- [ ] Flat-field correction behaviour noted (freeze of about 0.3-0.5 s on shuttered cores).

## Things that do not change with electronics

- The microbolometer's thermal time constant is about 8-12 ms, so fast head turns smear the thermal image.
- LWIR does not pass through glass or polycarbonate. The thermal lens is its own front window.

## Fallbacks

If the Boson+ is dropped: an imported 640x512 60 Hz core with a 9 mm lens (measure its latency before layout)
or a used Boson 640 (25 ms pipeline delay). Only board C changes. What to ask an import seller is listed in
section 3.2 of the study.

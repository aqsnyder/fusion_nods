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
| Mass, power | 7.5 g without lens, about 70 g with; about 1.0 W | 30-45 g with lens; 0.5-1.0 W |
| Pipeline delay | About 6 ms | 24-25 ms |

The 40 degree display window uses the centre 558 of the Boson+'s 640 columns, upscaled 2.58x to 1440 pixels.
That leaves 41 columns each side for registration and parallax shifts.

## Interface to the system

| Signal group | Detail | Goes to |
|---|---|---|
| Video | 16-bit parallel CMOS, 1.8 V, raw pre-AGC | FPGA, through board C |
| Control | UART, FLIR command protocol | MCU |
| Sync | External frame sync in, so the core is slaved to the display | From the FPGA. Usable or not per Q-4; routed either way |
| Power | Clean 3.3 V | Board C regulator |
| Connector | 80-pin Hirose on the core | Mating part number and height: Q-11 |

Teledyne FLIR states that the Boson+ shares its mechanical, electrical and video interface with every Boson.
That is why board C can be designed and proven with the Boson 320.

{: .guess }
The 16-bit CMOS output, the 80-pin connector details and the sync input are from memory of the datasheet and are
being confirmed with the distributor (Q-3, Q-4) and against the current datasheet (Q-11).

## Board C

Four layers. Holds the mating connector, 1.8 V level handling and series termination, the 3.3 V supply, sync and
UART, and the connector to the main board (the development kit in the prototype). The KiCad project will be
`hw/thermal-adapter/`. See [Electronics and boards](boards.md).

## What the stand-in cannot show

- Full-field registration: the Boson 320's narrow lens covers only the middle of the display.
- The 7-8 ms thermal latency: the older core's own delay is 25 ms.

Both wait for the Boson+.

## Bring-up checklist (Boson 320 first)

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

---
title: Power and battery
nav_order: 9
---

# Power and battery

Reasoning is in section 10.1 of the [study](01-architecture-study.md). Requirements: PWR-1 to PWR-4.

## Budget

{: .guess }
Estimates. The FPGA figure comes from the Efinity power tool once a design exists, and everything is measured
on the prototype (Q-18).

| Load | Monocular prototype | Final binocular |
|---|---|---|
| Thermal core | 0.5-1.0 W | 1.0 W |
| IMX585 | 0.5 W | 1.0 W |
| FPGA and LPDDR4 | 1.5-2.0 W | 1.8-2.3 W |
| OLED at night brightness | 0.4 W | 0.8 W |
| MCU, IMU, clocks | 0.15 W | 0.15 W |
| Converter losses at 85-88% | 0.5-0.6 W | 0.7-0.8 W |
| **Total** | **3.6-4.7 W** | **5.4-6.2 W** |
| IR illuminator, when on | +1 to 3 W | +1 to 3 W |

If the SiOnyx XRB-1350S replaces the IMX585 (D-21), add about 0.6 W per eye: 1.1 W per core against about 0.5 W.
The binocular total becomes *6.6-7.4 W*, about 4.9-5.5 h on two 21700 cells.

The panel figure is from the ECX335SN-6 datasheet, read 2026-12-22: 400 mW with an all-white picture at 120 cd/m2,
the lowest brightness it lists. The earlier 0.3 W was an estimate. A dark picture takes less.

| Measured | Prototype | Binocular | Date |
|---|---|---|---|
| Total at the battery connector | not yet | not yet | |

## Battery

2S Li-ion in a pack at the rear of the helmet, where it counterweights the head unit.

| Pack | Energy | Mass | Runtime, binocular | With illuminator on |
|---|---|---|---|---|
| 2 x 21700 (2S1P) | about 36 Wh | 140 g | about 6 h | about 4 h |
| 4 x 21700 (2S2P) | 72 Wh | 280 g | about 12 h | about 8 h |

Two or four cells is open (Q-23).

### Board E

Revision 0.1 is drawn and laid out ([board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/battery-board/README.md)). Nothing is ordered.

| Function | Part | Setting |
|---|---|---|
| Protection, balancing, fuel gauge | TI BQ28Z610-R1, two CSD17577Q3A, 5 A fuse (D-36) | 4.25 V and 2.6 V per cell, 4 A discharge |
| Charging from 5 V USB-C | TI BQ25886 (D-35) | 1.0 A to 8.4 V, or 8.2 V by a solder bridge |
| Output to the head unit | TI TPS259571 (D-37) | 2.24 A limit, off below 5.3 V |

The limit leaves room for an 8 W head unit, which draws 1.33 A at 6 V and would run *about 4.5 h* on two cells.

{: .guess }
Charging takes about 6 h for two cells. The charger warms up in the closed case: simulated at 91 °C with 35 °C air
around it, and it slows itself down when the head unit runs at the same time. Contact with the case would allow
1.5 A (Q-40).

In the [mechanical model](mechanical.md) the two-cell pack is 76 x 67 x 27 mm and *179 g* with case and board E, without its
cable. The cells lie across the helmet, one above the other, with board E below them.

## Rails

| Rail | Loads | Notes |
|---|---|---|
| 6.0-8.4 V input | Everything | From board E by cable, limited to 2.24 A |
| FPGA core and I/O rails, LPDDR4 rails | Ti180, memory | On board A. The core rail's hot loop is one of the two that matter most |
| 3.3 V clean | Thermal core | On board C |
| 1.8 V | Thermal core logic levels | On board C |
| 1.8 V, 10 V | ECX335S | On board D, sequenced in hardware (PWR-3). The 10 V boost is the other hot loop that matters most |
| Sensor rails per the Sony datasheet | IMX585 | On the module, later on board B from LDOs |

The rail list is filled in with voltages, currents and converter part numbers as each board's schematic is
drawn.

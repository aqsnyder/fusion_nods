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
| Screens at night brightness | 0.5-1.0 W | 1.0-2.0 W |
| MCU, IMU, clocks | 0.15 W | 0.15 W |
| Converter losses at 85-88% | 0.5-0.7 W | 0.7-1.0 W |
| **Total** | **3.7-5.3 W** | **5.7-7.5 W** |
| Flood light at full power | +3.1 W | +3.1 W |
| Spot light at full power | +1.6 W | +1.6 W |

The screen's seller gives 1.6 W each for a white picture at 1800 cd/m2. How much is left at a few cd/m2 is a guess until one is
measured. The lights are 2.8 W and 1.4 W in the LEDs ([figures](low-light.md#illuminator)) plus their drivers' loss. At a tenth of
its power the flood still reaches 14 m and costs 0.3 W.

If the SiOnyx XRB-1350S replaces the IMX585 (D-21), add about 0.6 W per eye: 1.1 W per core against about 0.5 W.

| Measured | Prototype | Binocular | Date |
|---|---|---|---|
| Total at the battery connector | not yet | not yet | |

## Battery

2S Li-ion in a pack at the rear of the helmet, where it counterweights the head unit.

| Pack | Energy | Mass | Runtime, binocular | With illuminator on |
|---|---|---|---|---|
| 2 x 21700 (2S1P) | about 36 Wh | 140 g | *4.3 to 5.7 h* | *3.1 to 3.7 h* with the flood at full power |
| 4 x 21700 (2S2P) | 72 Wh | 280 g | *8.6 to 11.4 h* | *6.1 to 7.4 h* |

The hours use nine tenths of the cells' energy.

Two or four cells is open (Q-23).

### Board E

Revision 0.1 is drawn and laid out ([board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/battery-board/README.md)). Nothing is ordered.

| Function | Part | Setting |
|---|---|---|
| Protection, balancing, fuel gauge | TI BQ28Z610-R1, two CSD17577Q3A, 5 A fuse (D-36) | 4.25 V and 2.6 V per cell, 4 A discharge |
| Charging from 5 V USB-C | TI BQ25886 (D-35) | 1.0 A to 8.4 V, or 8.2 V by a solder bridge |
| Output to the head unit | TI TPS259571 (D-37) | 2.24 A limit, off below 5.3 V |

The limit leaves room for an 8 W head unit, which draws 1.33 A at 6 V and would run *about 4 h* on nine tenths of two cells' energy.

### The plug at the goggle

The pack's cable unplugs at the goggle (D-57), with four contacts of 5.5 A (D-58): battery, ground and the two data lines of the gauge.

- **Plugging in with the pack on:** board E limits the current to 2.24 A. On board A the switch U13 lets the input capacitors fill slowly, and D1 takes the
  overshoot of the cable.
- **The open socket** has no voltage of its own, because U13 blocks the way back. Its two data pins can be touched, so U23 leads static discharge to ground and
  100 ohm in each line keep what is left away from the microcontroller.
- **Pulling the plug with the goggle running** takes the screens' supplies down in the wrong order: 1.8 V goes first, in under a
  millisecond on a white picture (Q-75). Switch the goggle off first. Board D gets a circuit against it before it is ordered, because
  a tripped pack does the same.

{: .guess }
Charging takes about 6 h for two cells. The charger warms up in the closed case: simulated at 91 °C with 35 °C air
around it, and it slows itself down when the head unit runs at the same time. Contact with the case would allow
1.5 A (Q-40).

In the [mechanical model](mechanical.md) the two-cell pack is 76 x 67 x 27 mm and *181 g* with case and board E, without its
cable. The cells lie across the helmet, one above the other, with board E below them.

## Rails

| Rail | Loads | Notes |
|---|---|---|
| Battery, 5.3-8.4 V | Everything | From board E by cable and plug, limited to 2.24 A. Board A passes it on to board F |
| 0.95 V, 0.85 V, 1.8 V, 1.1 V, 3.3 V | Ti180, LPDDR4, flash, microcontroller | On board A, one TPSM82903 module each, 3 A at most, started in order by hardware (D-46, [board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/main-board/README.md#supplies)). The core's current is not known yet (Q-57) |
| 5.3 V, 0.6 A at most per eye | Board D | On board A (`VPOD`, D-53). Stays on for 0.5 s after `POD_EN` goes low |
| 3.8 V, *0.3 A* per eye | Board B's regulators | On board A (`VCAM`). Stays on for 0.2 s after the camera's enable goes low |
| 3.3 V clean, *0.5 A* at start | Thermal core | On board A in the goggle (`3V3_CORE`), on board C on the bench |
| 1.8 V | Every link's logic; the bank that reaches the thermal core | On board A |
| 1.8 V, 5.8-6.0 V, -4 to -5.5 V | Screen | On board D, sequenced in hardware (PWR-3). The other hot loop that matters most |
| Sensor rails per the Sony datasheet | IMX585 | On the module, in the goggle on board B: 1.1 V from a buck, 1.8 V and 3.3 V from LDOs, ordered in hardware (D-43) |
| LED current, 0.9 A per channel | Flood and spot IR LEDs | On board F, two bucks from the battery behind a 3 A fuse |

The rail list is filled in with voltages, currents and converter part numbers as each board's schematic is
drawn.

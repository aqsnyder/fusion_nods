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

If SiOnyx's camera replaces the IMX585 (D-21, D-81), add about 0.6 W per eye: 1.1 W each against about 0.5 W. The runtime falls to *7.5 to 9.4 h*, and at the lower end PWR-1 is missed.

| Measured | Prototype | Binocular | Date |
|---|---|---|---|
| Total at the battery connector | not yet | not yet | |

## Battery

Four 21700 cells, two in series and two side by side (2S2P), in a pack at the rear of the helmet, where it counterweights the head unit.
Aaron chose four on 2026-12-23 (D-60), because an AN/PVS-31A runs at least 8 hours on its battery (PWR-1).

| Pack | Energy | Cells alone | Runtime, binocular | With illuminator on |
|---|---|---|---|---|
| **4 x 21700 (2S2P), chosen** | 72 Wh | 280 g | *8.6 to 11.4 h* | *6.1 to 7.4 h* with the flood at full power |
| 2 x 21700 (2S1P) | about 36 Wh | 140 g | *4.3 to 5.7 h* | *3.1 to 3.7 h* |

The hours use nine tenths of the cells' energy, at room temperature. In the cold less comes out: the [Molicel
P50B](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf) is made to work down to -40 °C, but how much it gives there at our low
current is not known yet. It hangs on the helmet in the wind, so it gets as cold as the air.

**The case** is machined from aluminium (D-67): 107 x 108 x 37 mm, curved to the helmet, *419 g* with cells, board E, plug and caps. It is as tight as
the goggle, 20 m for 2 hours ([toughness](toughness.md)). A one-way valve lets out the gas of a failing cell and lets no water in. The USB-C socket
sits under a screw cap, so charging needs a dry place.

### Board E

Revision 0.1 is drawn and laid out ([board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/battery-board/README.md)). It was drawn for two
cells. Nothing is ordered.

| Function | Part | Setting |
|---|---|---|
| Protection, balancing, fuel gauge | TI BQ28Z610-R1, two CSD17577Q3A, 5 A fuse (D-36) | 4.25 V and 2.6 V per cell, 4 A discharge |
| Charging from 5 V USB-C | TI BQ25886 (D-35, D-72) | 1.5 A to 8.4 V, or 8.2 V by a solder bridge |
| Output to the head unit | TI TPS259571 (D-37) | 2.24 A limit, off below 5.3 V |

The limit leaves room for an 8 W head unit, which draws 1.33 A at 6 V and would run *about 8 h* on nine tenths of the four cells' energy.

Four cells take *about 8 h* to charge at 1.5 A, which is all that a USB-C supply of 5 V and 2.5 A gives. That leaves 0.9 W of heat on a board
of 56 x 15 mm. With nothing to touch, the charger would reach the 120 °C at which it slows itself down. So a soft pad under it leads the
heat into the metal tray: *64 °C* in 35 °C air, simulated (D-72, Q-40). The capacity to set in the gauge is twice one cell's (Q-43).

### The battery cable and its plugs

The cable is 0.39 m long and unplugs at both ends (D-57, D-65), with four contacts of 5.5 A (D-58): battery, ground and the two data lines of the gauge.
In the pack's place it also takes the adapter that brings [new software](firmware.md#updates-without-opening-the-goggle), over the same two lines (D-91).
Where it runs: [mechanical](mechanical.md#the-battery-cable).

- **Plugging in with the pack on:** board E limits the current to 2.24 A. On board A the switch U13 lets the input capacitors fill slowly, and D1 takes the
  overshoot of the cable.
- **The goggle's open socket** has no voltage of its own, because U13 blocks the way back. Its two data pins can be touched, so U23 leads static discharge to
  ground and 100 ohm in each line keep what is left away from the microcontroller.
- **The pack's open socket carries the voltage,** up to 8.4 V, limited to 2.24 A. So its contacts are the hidden, female ones, and the pins stand in the cable's
  end, which is dead once it is pulled out.
- **A braid round the cable** ends on the shells of both plugs. Without it the cable would be a good antenna, for a radio nearby and for the goggle's own
  converters (ENV-12, Q-85).
- **Pulling the plug with the goggle running** does the screens no harm. Without a circuit against it their 1.8 V would go first, in under a millisecond on
  a white picture, and the wrong order can damage them (PWR-3). So each screen board keeps 440 uF behind a switch that lets nothing back out, and takes its
  supplies down in the maker's order by itself, in 3 ms (D-71). It works for a pulled pod cable and a tripped pack too. Ten simulated cases:
  [board D](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md#simulation).

In the [mechanical model](mechanical.md) the four cells stand side by side across the back of the helmet, with board E below them.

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

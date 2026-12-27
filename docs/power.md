---
title: Power and battery
nav_order: 9
---

# Power and battery

Reasoning is in section 10.1 of the [study](01-architecture-study.md). Requirements: PWR-1 to PWR-4.

## Budget

{: .guess }
Estimates, except the cameras and the thermal core. The FPGA figure comes from the Efinity power tool once a design exists, and everything is measured
on the prototype (Q-18). The cameras' figure is from Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf), page 15:
0.71 W each as a rule, 0.89 W at the highest currents, with all pixels 60 times a second. Until 2026-12-24 *0.5 W* stood here.
The core's is from FLIR's [data sheet](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf), figure 72: 1.0 W for a Boson+ 640 that is itself at 20 °C, 1.3 W at 75 °C, where it gets on the hottest day.

| Load | Monocular prototype | Final binocular |
|---|---|---|
| Thermal core | 0.5-1.0 W | 1.0-1.3 W |
| IMX585 | 0.7-0.9 W | 1.4-1.8 W |
| FPGA and LPDDR4 | 1.5-2.0 W | 1.8-2.3 W |
| Screens at night brightness | 0.5-1.0 W | 1.0-2.0 W |
| MCU, IMU, clocks | 0.15 W | 0.15 W |
| Converter losses at 85-88% | 0.5-0.8 W | 0.8-1.1 W |
| **Total** | **3.9-5.8 W** | **6.2-8.7 W** |
| Flood light at full power | +3.1 W | +3.1 W |
| Spot light at full power | +1.6 W | +1.6 W |

The screen's seller gives 1.6 W each for a white picture at 1800 cd/m2. How much is left at a few cd/m2 is a guess until one is
measured. The lights are 2.8 W and 1.4 W in the LEDs ([figures](low-light.md#illuminator)) plus their drivers' loss. At a tenth of
its power the flood still reaches 14 m and costs 0.3 W.

While the thermal core's shutter moves, for a moment every few minutes, it takes 1.8 W more. For the running time that is nothing, but the pack has to give it (below).

If SiOnyx's camera replaces the IMX585 (D-21, D-81), add 0.2 to 0.4 W per eye: 1.1 W each against 0.7 to 0.9 W. The runtime falls to *7.1 to 9.1 h*.

**With the heat alone in the picture the cameras could sleep,** for *1.7 W* less. The FPGA makes dark rows for a camera that sends nothing (D-99), so only the firmware
would have to change. It isn't done, because the low light would then come back *0.2 s* late, and the goggle measures the light of the scene with its cameras.

| Measured | Prototype | Binocular | Date |
|---|---|---|---|
| Total at the battery connector | not yet | not yet | |

## Battery

Four 21700 cells, two in series and two side by side (2S2P), in a pack at the rear of the helmet, where it counterweights the head unit.
Aaron chose four on 2026-12-23 (D-60), because an AN/PVS-31A runs at least 8 hours on its battery (PWR-1).

| Pack | Energy | Cells alone | Runtime, binocular | With illuminator on |
|---|---|---|---|---|
| **4 x 21700 (2S2P), chosen** | 72 Wh | 280 g | *7.4 to 10.5 h* | *5.5 to 7.0 h* with the flood at full power |
| 2 x 21700 (2S1P) | about 36 Wh | 140 g | *3.7 to 5.2 h* | *2.7 to 3.5 h* |

The hours use nine tenths of the cells' energy, at room temperature. In the cold less comes out: the [Molicel
P50B](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf) is made to work down to -40 °C, but how much it gives there at our low
current is not known yet. It hangs on the helmet in the wind, so it gets as cold as the air.

**More hours from the same case,** for whoever stays above -20 °C: cells of 5.8 Ah instead of 5.0, such as [LG's M58T](https://www.dnkpower.com/lg-inr21700m58t-5800mah/), are up to
1 mm longer and 3 g heavier, and would give *8.6 to 12.1 h*. LG makes them for -20 °C at the lowest, so they can't be the goggle's only cells (ENV-1). The gauge needs their capacity,
and they may be charged up to 50 °C only, where board E stops at 60 °C.

**The case** is machined from aluminium (D-67): 107 x 108 x 37 mm, curved to the helmet, *419 g* with cells, board E, plug and caps. It is as tight as
the goggle, 20 m for 2 hours ([toughness](toughness.md)). A one-way valve lets out the gas of a failing cell and lets no water in. The USB-C socket
sits under a screw cap, so charging needs a dry place.

### Board E

Revision 0.1 is drawn and laid out ([board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/battery-board/README.md)). It was drawn for two
cells. Nothing is ordered.

| Function | Part | Setting |
|---|---|---|
| Protection, balancing, fuel gauge | TI BQ28Z610-R1, two CSD17577Q3A, 5 A fuse (D-36) | 4.25 V and 2.6 V per cell, 4 A discharge, 75 °C |
| Charging from 5 V USB-C | TI BQ25886 (D-35, D-72) | 1.5 A to 8.4 V, or 8.2 V by a solder bridge |
| Output to the head unit | TI TPS259571 (D-37) | 2.24 A limit, off below 5.3 V |

**The gauge first has to learn which pack it sits in.** As TI delivers it, it keeps the pack off. Switched on, it would cut the goggle off below 0 °C, do nothing about cells that are too hot,
read three times the current, and in a short circuit let the fuse melt, in a closed pack. So its 78 settings stand in the repository, [each with its reason](https://github.com/aqsnyder/fusion_nods/blob/main/hw/battery-board/README.md#the-gauges-settings),
and a program checks them against the board and writes them in from a Raspberry Pi (D-109). Every pack is also set once by a meter: its voltages may read *60 mV* wrong for a cell, and the charger
ends only 30 mV below its limit. Which cells it has can only be told by TI's own adapter (Q-43). Until then the goggle goes by the battery's voltage and shows no hours.

**Switched off,** goggle and pack take *about 1 mA* together, by the data sheets of their parts, so a full battery lasts *about a year*. The goggle's half goes into the switch at its input, its
dividers, and the microcontroller that waits for the buttons. A pack on its own takes *0.3 mA*.

The limit leaves room for a head unit of 8.7 W, which draws 1.5 A at 6 V. With both infrared lights at full power it takes 13.4 W, and that is too much for a nearly empty
battery: *2.3 A*, where [TI](https://www.ti.com/lit/ds/symlink/tps2595.pdf) lets the limiter hold back from 2.05 A on, and the whole goggle would go dark. So the firmware
dims the lights then, in the worst case to *half*, and does so before the thermal core's shutter moves. At last it holds back the brightest two of the screens' eight steps too
([simulated](firmware.md#what-it-does-by-itself)).

Four cells take *about 8 h* to charge at 1.5 A, which is all that a USB-C supply of 5 V and 2.5 A gives. That leaves 0.9 W of heat on a board
of 56 x 15 mm. With nothing to touch, the charger would reach the 120 °C at which it slows itself down. So a soft pad under it leads the
heat into the metal tray: *62 °C* in 35 °C air and *76 °C* on the hottest day, simulated (D-72, Q-40). The charger stops after 12 h, so in the cold and at a weak supply it ends early: below 10 °C, with 0.3 A, after
*a third* of a charge, and at a computer's port of 500 mA, where the time counts half, at *70 %*. Unplugged and plugged in again it goes on.

### The battery cable and its plugs

The cable is 0.39 m long and unplugs at both ends (D-57, D-65), with four contacts of 5.5 A (D-58): battery, ground and the two data lines of the gauge.
In the pack's place it also takes the adapter that brings [new software](firmware.md#updates-without-opening-the-goggle), over the same two lines (D-91).
Where it runs: [mechanical](mechanical.md#the-battery-cable).

- **Plugging in with the pack on:** board E limits the current to 2.24 A. On board A the switch U13 lets the input capacitors fill slowly, and D1 takes the
  overshoot of the cable.
- **The goggle's open socket** has no voltage of its own, because U13 blocks the way back. Its two data pins can be touched, so U23 leads static discharge to
  ground and 100 ohm in each line keep what is left away from the microcontroller.
- **The pack's open socket carries the voltage,** up to 8.4 V, limited to 2.24 A. So its contacts are the hidden, female ones, and the pins stand in the cable's
  end, which is dead once it is pulled out. That keeps fingers and keys off them, but not salt water: it [eats the plus contact](toughness.md#what-falls-short). So a cap goes on before an open end gets wet (D-130).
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
| 5.3 V, 0.6 A at most per eye | Board D | On board A (`VPOD`, D-53). Comes up in 15 ms, so that the store of each screen board fills gently (D-113), and stays on for 0.5 s after `POD_EN` goes low |
| 3.8 V, *0.3 A* per eye | Board B's regulators | On board A (`VCAM`). Stays on for 0.2 s after the camera's enable goes low |
| 3.4 V clean, *0.4 A*, 1.03 A while the shutter moves | Thermal core | On board A in the goggle (`3V3_CORE`), on board C on the bench. 3.14 V have to arrive (D-100) |
| 1.8 V | Every link's logic; the bank that reaches the thermal core | On board A |
| 1.8 V, 5.8-6.0 V, -4 to -5.5 V | Screen | On board D, sequenced in hardware (PWR-3). The other hot loop that matters most |
| Sensor rails per the Sony datasheet | IMX585 | On the module, in the goggle on board B: 1.1 V from a buck, 1.8 V and 3.3 V from LDOs, ordered in hardware (D-43) |
| LED current, 0.9 A per channel | Flood and spot IR LEDs | On board F, two bucks from the battery behind a 3 A fuse |

The rail list is filled in with voltages, currents and converter part numbers as each board's schematic is
drawn.

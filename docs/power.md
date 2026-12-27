---
title: Power and battery
nav_order: 9
---

# Power and battery

Reasoning is in section 10.1 of the [study](01-architecture-study.md). Requirements: PWR-1 to PWR-5.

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

If SiOnyx's camera replaces the IMX585 (D-21, D-81), add 0.2 to 0.4 W per eye: 1.1 W each against 0.7 to 0.9 W. The runtime falls to *6.5 to 8.7 h*.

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
| **4 x 21700 (2S2P), chosen** | 72 Wh | 280 g | *6.9 to 10.0 h* | *5.1 to 6.7 h* with the flood at full power |
| 2 x 21700 (2S1P) | about 36 Wh | 140 g | *3.4 to 5.0 h* | *2.5 to 3.3 h* |

The hours are those of [Molicel's P50B](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf) in a warm room, worked out with its own voltage: at 5.8 V the goggle goes dark, and a seventh of the charge is still in the cells then.
[In the cold](#in-the-cold) it is more.

**More hours from the same case,** for whoever stays above -20 °C: cells of 5.8 Ah instead of 5.0, such as [LG's M58T](https://www.dnkpower.com/lg-inr21700m58t-5800mah/), are up to
1 mm longer and 3 g heavier, and would give *8.3 to 12.2 h*. LG makes them for -20 °C at the lowest, so they can't be the goggle's only cells (ENV-1). The gauge needs their capacity,
and they may be charged up to 50 °C only, where board E stops at 60 °C.

**The case** is machined from aluminium (D-67): 107 x 108 x 37 mm, curved to the helmet, *419 g* with cells, board E, plug and caps. It is as tight as
the goggle, 20 m for 2 hours ([toughness](toughness.md)). A small one-way valve lets air out, high up or in the heat, and no water in. The USB-C socket
sits under a screw cap, so charging needs a dry place.

### In the cold

The pack hangs on the helmet in the wind, so it gets nearly as cold as the air. What it gives then depends on the current, and for one as low as ours, *0.6 A* a cell, its maker shows nothing. At -40 °C a [cell made for endurance](https://cdn.shopify.com/s/files/1/1820/0269/files/INR18650M35A-V3-80096.pdf) gives next to
nothing at that current. [Ours](https://cdn.shopify.com/s/files/1/0481/9678/0183/files/Product-Data-Sheet-of-INR-21700-P50B-80122.pdf?v=1792395711), made for high ones, gives 87 % at 5 A, because it warms itself by *30 K*. In our pack it stays cold. So [`cold.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/heat/README.md#the-battery-in-the-cold) looks for a law of the voltage that agrees with 18 curves of three
such cells. Many laws do. It lets the goggle run on 400 of them:

| Air | Runtime at 7.5 W | Nine in ten laws say between | Of that in a warm room | With 10 mm of foam round the pack |
|---|---|---|---|---|
| 23 °C | *8.2 h* | *8.1 and 8.2* |  | *8.2 h* |
| 0 °C | *8.0 h* | *7.9 and 8.0* | *98 %* | *8.0 h* |
| -20 °C | *7.4 h* | *7.2 and 7.6* | *91 %* | *7.5 h* |
| -30 °C | *6.8 h* | *6.3 and 7.2* | *83 %* | *7.0 h* |
| -40 °C | *5.7 h* | *4.8 and 6.2* | *70 %* | *6.2 h* |
| -46 °C | *4.7 h* | *3.6 and 5.3* | *57 %* | *5.5 h* |

![Two diagrams. Left the hours against the temperature of the air, for 6.2, 7.5 and 8.7 W: 10, 8.2 and 6.9 in a warm room, 7.3, 5.7 and 4.7 at -40 °C, each with a band that gets wider in the cold. Right the battery's voltage over the hours at 23, -20 and -40 °C down to 5.8 V, where the goggle goes dark, and at -40 °C with the flood light on, which gets there most of an hour earlier](assets/img/cold.svg)

- **Eight hours** (PWR-1) the pack gives in a warm room as long as the goggle takes no more than *7.6 W*, at -20 °C no more than *7.0*, at -40 °C *5.7*.
- **The infrared lights give way before the goggle does** (D-140). They pull a cold battery's voltage down. Switched on near the end, the flood light would have made everything dark: in the last *12 minutes* in a warm room, in the last
  *51* at -40 °C. Now it fades. Alight all the time, it leaves *5.8 h* in a warm room, *5.3* at -20 °C and *4.1* at -40, and fades in the last *24 to 48 minutes* of them.
- **What the frost keeps back isn't lost.** When the goggle goes dark at -40 °C, a third of the charge is still in the pack. Warmed again, it gives *1.8 h* more in a room, or *0.8 h* out in the frost.
- **No heater:** in a wind of -40 °C it would take *11 W* to hold the pack at 0 °C, more than the goggle does. Foam helps more. It has to leave the upper end free, where a [failing cell](#if-a-cell-fails) lets its gas out. A pack that comes from a warm
  room gains nothing: within an hour it is nearly as cold as the air.

At -46 °C, the goal of ENV-1, the cells are at first colder than the -40 °C that their maker allows. Their own warmth brings them just up to it.

None of this is measured. One cell and a freezer tell which of the laws is the right one (Q-109).

### If a cell fails

Any lithium-ion cell can fail by itself, from a fault in its making, a blow, or a charge in the frost. With good ones that is rare, [fewer than one in ten
million](https://www.electrochem.org/dl/interface/sum/sum12/sum12_p037_044.pdf). But ours hang at the back of the head, in a closed case. A full one lets out *12 l* of burning gas within *a fifth of a second*,
throws out half of its weight as glowing dust, and stays hot for minutes. [`cell.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/heat/README.md#when-a-cell-of-the-battery-fails) follows the gas and the heat through the
pack. It is worked out from what others have measured with such cells. Nobody has tried ours (Q-104). NASA [met the same](https://ntrs.nasa.gov/api/citations/20150003488/downloads/20150003488.pdf) with the battery
of its spacesuits' helmet lights: as first built, all 45 cells went within half an hour, one after the other, until each got a way out for its gas, more room, and mica round it.

| | Today's model | Its next version |
|---|---|---|
| Way out for the gas | The small valve, *15 mm²* | Two light plates above the cells, *490 mm²* (D-131) |
| Pressure in the case | At *10 bar*, after *a hundredth of a second*, the lid's screws tear. The lid flies off backwards at *45 m/s* | *3.0 to 3.5 bar*, and the case keeps its shape. *8* if both plates stick: then the lid bends for good, but stays on |
| The cell beside it, at its hottest place | *155 °C*. Good cells have [borne 133](https://ntrs.nasa.gov/api/citations/20180004170/downloads/20180004170.pdf) | *123 °C* |
| The same at the worst: on the hottest day, with a cell that keeps as much of its heat as any that was measured | *281 °C* | *227 °C*. From [172](https://www.wichita.edu/industry_and_defense/NIAR/Documents/KART-Battery-Thermal-Runaway-and-Safety-Dataset.pdf) on such cells go by themselves, so a second one follows after *ten seconds* |

![Two diagrams. Left the highest pressure in the pack's case against the size of its opening: 40 to 120 bar with today's small valve, 3 to 3.5 with the plates of the next version. Right how hot the cell beside the failed one gets in a quarter of an hour, today and in the next version, as a rule and at the worst](assets/img/cell-fails.svg)

{: .important }
**No cell goes into a case like today's.** What the next version of the model has instead: all four cells stand with their vents up, and right above them two plates of 1.4 g close the case's upper end. A push of *2 bar* lets them go, upwards
and away from the neck. In each gap between the cells, 1.1 mm wide, lies a strip of fibre paper. Mica paper round each can keeps one that has torn from touching the case. And the nickel strip to each cell has a neck of 0.5 x 0.2 mm: the
cell that shares a strip with the failed one would feed its short circuit with *160 A* and go as well after *26 s*, but the neck melts after *a hundredth of a second*.

**What no case can do.** At the worst the heat of one cell brings all four to *160 °C*, whatever lies between them. Then the others go too, a little later. So when the pack hisses, smells or smokes, or when the line in the
picture says [BATTERY HOT](firmware.md#what-it-does-by-itself) and no sun explains it (its sensor sits on one of the four cells, so nose and ears may be quicker):

- **Helmet off, at once, and away from it.** Not the pack by hand: after five seconds its case has *80 °C*, at the worst *170*.
- **Don't breathe the gas.** One cell gives *2 l* of carbon monoxide and [*0.4 to 3.6 g*](https://pmc.ncbi.nlm.nih.gov/articles/PMC5577247) of hydrogen fluoride. In a closed car that is many times what endangers life. Get out and leave its doors open.
- **Then water on it, a lot,** and into the openings. Only that cools the other cells enough, [as the FAA tells aircraft crews](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-80B.pdf). No blanket, no ice, and nobody touches it for a quarter of an hour.

While it charges, its upper end stays free, and it lies on something that doesn't burn, not where somebody sleeps. No cover of cloth goes over that end.

### A battery from a shop

**Our own pack stays at home when its wearer flies.** Each lithium battery that a passenger carries has to be of a type that [passed the tests of the United Nations](https://www.law.cornell.edu/cfr/text/49/175.10), and a pack made at home has
not, even with cells that did. Nor should anybody wear ours before one like it has been made to fail (Q-104). Until then, and for the journey, the goggle runs on a camera battery (D-132):

| | Camera battery, [NP-F750](https://www.nitecore.com/product/np-f750) | Five lithium AA cells |
|---|---|---|
| Voltage | Two lithium-ion cells in series, as in our pack. The goggle takes it as it is | *6 to 7 V* at work, 9 when new. Four cells would give *5.6*, and at 5.8 the goggle stops |
| Weight | 194 g | 75 g, and a case |
| The goggle runs | *3.5 to 5.2 h* on 38 Wh | *2 to 3 h*, then five new ones |
| In the cold | Made for -10 °C and warmer | They give little at so high a current, *0.9 to 1.5 A*. In trials it was [7 to 46 %](https://patents.justia.com/patent/7722988) of their charge at -40 °C and 0.2 A, by their electrolyte, and [a quarter at most](https://patents.google.com/patent/US20060046153A1/en) at -20 °C and 1 A |
| On an airliner | Up to 100 Wh each. Spare ones in the cabin, their contacts covered | Up to 2 g of lithium in each, and the same |

An AN/PVS-31A does run on such AA cells in the frost, because it needs only *0.3 W*. The camera battery slides onto a plate behind the helmet, with the pack's socket and a fuse of 3 A. Rain and frost are not for it. It has no gauge, so the goggle
guesses the charge from its voltage and shows no hours.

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
dims the lights then, at last [to nothing](#in-the-cold), and does so before the thermal core's shutter moves. In the end it holds back the brightest two of the screens' eight steps too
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
- **A braid round the cable** ends on the shells of both plugs. The cable is a good antenna, for a [radio nearby](toughness.md#in-a-radios-waves) and for the goggle's own converters. The
  braid keeps those currents on its outside, and from the next version on magnetic foil round the cable, 60 mm long and between its first two clips on the helmet, damps them (ENV-12, D-139).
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

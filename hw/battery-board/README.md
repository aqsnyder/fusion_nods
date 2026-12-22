# Battery pack (board E)

Sits in the battery case at the rear of the helmet, under two 21700 cells in series. It protects and balances
the cells, measures their charge, charges them from USB-C and feeds the head unit 6.0 to 8.4 V through a current
limiter. The head unit can run while the pack charges.

**Revision 0.1 is a draft for review. Nothing has been ordered.** The circuit choices are proposals D-35 to D-37
in [`docs/decisions.md`](../../docs/decisions.md); what is still open is Q-40 to Q-44.

| | |
|---|---|
| Size | 56.0 × 15.2 mm, 4 layers, 1.2 mm, 1 oz; two holes at x = ±25 mm, from `mechanical/ecad/battery-board_*` |
| Layers | L1 charger, output and connectors, L2 solid ground, L3 supply planes and the gauge bus, L4 cell wires, fuse, protection |
| Fab profile | `pcbway-standard`. Also passes `jlcpcb-multilayer` |
| Parts | 63 fitted, all with `MPN` and `Manufacturer`, all with a 3D model except the three solder pads for the cell wires |
| Checks (2026-12-22) | ERC 0; DRC 0 errors and 0 warnings with schematic parity; `fab.py verify` and `check` pass; boost hot loop 1.1 nH |

The sheets, the board and the library parts are generated: see [`gen/README.md`](gen/README.md) before changing
anything by hand.

## What is on it

- **Cells.** Three wires solder to the bottom: W1 cell +, W2 the joint between the cells, W3 cell −. F1 (5 A) is
  next to W1, so the unfused copper on the board is a few millimetres long. The drawing assumes Molicel
  INR21700-P50B, 5.0 Ah, about 36 Wh.
- **Protection, balancing and gauge.** A BQ28Z610-R1 (U2) switches two CSD17577Q3A in the positive line and
  measures current in R24 (3 mΩ) in the negative line. TH1 is its thermistor, on leads, taped to a cell.
- **Charger.** A BQ25886 (U1) boosts 5 V from USB-C to the two cells. It has no firmware: resistors set it.
  TH2, also on leads and taped to a cell, lets it stop or slow down by cell temperature.
- **Output.** A TPS259571 (U3) limits the cable current to 2.24 A, starts it slowly, and disconnects the head unit
  before the gauge has to cut the cells off.

## Settings

| What | Value | Set by |
|---|---|---|
| Charge current | 1.0 A | R3, 3.83 kΩ. *5.76 kΩ gives 1.5 A if the case turns out to cool U1 well enough (Q-40)* |
| Charge voltage | 8.4 V; 8.2 V with JP1 bridged, for longer cell life | JP1 |
| USB input limit | 2.5 A, less if the source says so over D+/D− (500 mA from a computer) | R4, 442 Ω |
| Charging by cell temperature | None below 0 °C or above 60 °C; 0.2 A below 10 °C; 8.0 V above 45 °C | R5, R6, TH2 |
| Charge timer | 12 h | U1 |
| Output current limit | 2.24 A, 13 W at 6 V | R10, 909 Ω |
| Output on / off | 5.8 V rising / 5.3 V falling | R8, R9 |
| Cell limits | 4.25 V over, 2.6 V under, 4 A discharge, 2.5 A charge | U2's data flash, written once |

*A full charge of two 5 Ah cells takes about 6 h at 1.0 A. Four cells would take about 11 h, close to the 12 h
timer, so four cells need the higher current.*

## Cable to the head unit (J2)

JST GH, `SM06B-GHS-TB`; the plug is `GHR-06V-S`.

| Pin | Signal |
|---|---|
| 1, 2 | `+VOUT`, 5.3 to 8.4 V |
| 3, 4 | `GND` |
| 5 | `GAUGE_SCL` |
| 6 | `GAUGE_SDA` |

The gauge bus is I2C with 100 Ω in series and ESD protection here. **Its pull-ups belong on board A**, to board A's
3.3 V or 1.8 V, so that a switched-off head unit is not fed through them.

## First power-up

The gauge leaves the factory with its transistors off, so **a new board gives no output until it is configured.**
That needs TI's bqStudio and an EV2400 adapter on TP5 (SCL), TP6 (SDA) and TP7 (GND).

1. Without cells, 5 V on USB-C from a supply limited to 0.5 A. Check `REGN` (TP4) and `+SYS` (TP2).
2. A 7.4 V supply limited to 0.2 A in place of the cells, with a resistor divider for W2. Read both cell voltages
   from the gauge.
3. Configure the gauge: two cells, 3 mΩ, the cell limits above, balancing on, SMBus-style broadcasts off. Turn on
   `FET_EN` last. Calibrate voltage and current.
4. `+PACK` (TP1) then `+VOUT` (TP3) come up. Load the output to 1.5 A, then past 2.24 A to see U3 limit.
5. Lower the supply to check that U3 opens at 5.3 V and the gauge at 2.6 V per cell.
6. Only then solder cells: W3, W2, W1 in that order. Watch the first charge and measure U1's temperature (Q-40).

Solder W1 to W3 with the cells' far ends insulated. The cells can deliver over 100 A into a slip on the unfused side.

## Checks on the real copper

Simulated from the board file with kicad-physics on 2026-12-22. Temperatures are estimates: they assume 35 °C air
inside the closed case and no contact between U1 and the case.

| Check | Result |
|---|---|
| Boost hot loop (PWR-4), U1 with C6 / C7 | 1.1 nH / 1.3 nH, limits 3 and 5 nH |
| Cell + to cable at 2.24 A, copper only | about 35 mV; the ground return adds 3.5 mV |
| R24 current reading | +0.1 % from the copper |
| Charging at 1.0 A | *U1 at 91 °C* |
| Charging while the head unit runs, 2.5 A from USB | *U1 at 122 °C without its own protection. It lowers the current at 120 °C, so charging slows down* |
| Head unit at 8 W from the cells | *50 °C at U3* |

## Fit in the battery case

Checked from the board's STEP file against case v0.2 on 2026-12-22.

| | Board | Case v0.2 |
|---|---|---|
| Tallest part on top / bottom | 4.3 mm (J2) / 2.8 mm (F1) | 5.0 / 4.0 mm allowed. Fits |
| USB-C shell above the board's top face | 0.1 to 3.4 mm | **The slot spans 0.6 to 4.4 mm: its lower edge hits the shell. Move it down 0.75 mm** |
| USB-C shell past the board edge | 1.4 mm, ends 0.8 mm inside the case's outer face | **Needs a pocket around the slot about 13 × 7.5 mm and 1 mm deep, so that a cable's plug seats fully** |
| Output cable | J2 centred at x = 16.4 mm, mating face 4.2 mm from the board edge | Hole centred at x = 20 mm, 0.7 mm above the board's top face. *Better 1.7 mm higher, so that the board edge does not cover part of it* |

## Before ordering

- Confirm D-35 to D-37, and the case changes above (Q-41).
- R24 (Stackpole CSS1206FT3L00) was not in stock at DigiKey on 2026-12-22, with a 27-week lead time (Q-42).
- No assembly drawing or fab package exists yet.

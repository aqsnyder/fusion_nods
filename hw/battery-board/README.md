# Battery pack (board E)

Sits in the battery case at the rear of the helmet, under four 21700 cells: two in series, two of those side by side
(D-60). It protects and balances the cells, measures their charge, charges them from USB-C and feeds the head unit 6.0 to
8.4 V through a current limiter. The head unit can run while the pack charges.

**Revision 0.1 is a draft for review. Nothing has been ordered.** The circuit choices are proposals D-35 to D-37 and D-72
in [`docs/decisions.md`](../../docs/decisions.md); what is still open is Q-40 and Q-43.

![Both sides of the board, drawn by KiCad](../../docs/assets/img/boards/battery-board.png)

| | |
|---|---|
| Size | 56.0 × 15.2 mm, 4 layers, 1.2 mm, 1 oz; two holes at x = ±25 mm, from `mechanical/ecad/battery-board_*` |
| Layers | L1 charger, output and connectors, L2 solid ground, L3 supply planes and the gauge bus, L4 cell wires, fuse, protection |
| Fab profile | `pcbway-standard`. Also passes `jlcpcb-multilayer` |
| Parts | 63 fitted, all with `MPN` and `Manufacturer`, all with a 3D model except the two leaded thermistors, TH1 and TH2 |
| Checks (2026-12-23) | ERC 0; DRC 0 errors and 0 warnings with schematic parity; `fab.py verify` and `check` pass |
| Copper and heat (`battery-board.physics.toml`) | Every limit met: see [below](#checks-on-the-real-copper) |
| Circuit (`battery-board.spice.toml`) | Every limit met: see [below](#circuit-simulation) |
| Assembly | [Pick list](assembly/battery-board_pick_list.md) and drawings of both sides in `assembly/`, notes in `assembly.json` |
| Trial fab package (PCBWay, `fab-rules.toml`) | Every check passes, BOM included, with [kicad-fab-package PR 5](https://github.com/aqsnyder/kicad-fab-package/pull/5). v0.2.0 refuses the USB-C socket's slotted pads. Not committed |

The sheets, the board and the library parts are generated: see [`gen/README.md`](gen/README.md) before changing
anything by hand.

## What is on it

- **Cells.** Three wires solder to the bottom: W1 cell +, W2 the joint between the two pairs, W3 cell −. F1 (5 A) is
  next to W1, so the unfused copper on the board is a few millimetres long. The drawing assumes four Molicel
  INR21700-P50B: 10 Ah, 72 Wh.
- **Protection, balancing and gauge.** A BQ28Z610-R1 (U2) switches two CSD17577Q3A in the positive line and
  measures current in R24 (3 mΩ) in the negative line. TH1 is its thermistor, on leads, taped to a cell.
- **Charger.** A BQ25886 (U1) boosts 5 V from USB-C to the cells. It has no firmware: resistors set it.
  TH2, also on leads and taped to a cell, lets it stop or slow down by cell temperature. In the pack a soft pad leads
  its heat into the metal tray.
- **Output.** A TPS259571 (U3) limits the cable current to 2.24 A, starts it slowly, and disconnects the head unit
  before the gauge has to cut the cells off.

## Settings

| What | Value | Set by |
|---|---|---|
| Charge current | 1.5 A | R3, 5.76 kΩ. 3.83 kΩ gives 1.0 A. *More would not help: 1.5 A at 8.4 V already takes the 2.5 A that USB-C gives at 5 V* |
| Charge voltage | 8.4 V; 8.2 V with JP1 bridged, for longer cell life | JP1 |
| USB input limit | 2.5 A, less if the source says so over D+/D− (500 mA from a computer) | R4, 442 Ω |
| Charging by cell temperature | None below 0 °C or above 60 °C; 0.2 A below 10 °C; 8.0 V above 45 °C | R5, R6, TH2 |
| Charge timer | 12 h | U1 |
| Output current limit | 2.24 A, 13 W at 6 V | R10, 909 Ω |
| Output on / off | 5.8 V rising / 5.3 V falling | R8, R9 |
| Cell limits | 4.25 V over, 2.6 V under, 4 A discharge, 2.5 A charge | U2's data flash, written once |

*A full charge of the four cells takes about 8 h at 1.5 A. At the 1.0 A of the first drawing it would have been 11 to 12 h, and
the timer ends a charge after 12 h.*

## Cable to the head unit (J2)

Molex Pico-EZmate, `78171-5006`, 6 way, 1.65 mm high, wires leave to the right end; the plug is `78172-0006`. It is made for
−40 to 105 °C and is on boards A and F as well. The JST GH of the first drawing begins at −25 °C. Six short wires go on to
the socket in the case. What its contacts carry is in [Battery to A](../../docs/boards.md#battery-to-a).

| Pin | Signal |
|---|---|
| 1, 2 | `+VOUT`, 5.3 to 8.4 V |
| 3, 4 | `GND` |
| 5 | `GAUGE_SCL` |
| 6 | `GAUGE_SDA` |

The gauge bus is I2C with 100 Ω in series and ESD protection here. **Its pull-ups belong on board A**, to board A's
3.3 V, so that a switched-off head unit is not fed through them.

## First power-up

The gauge leaves the factory with its transistors off, so **a new board gives no output until it is configured.**
That needs TI's bqStudio and an EV2400 adapter on TP5 (SCL), TP6 (SDA) and TP7 (GND).

1. Without cells, 5 V on USB-C from a supply limited to 0.5 A. Check `REGN` (TP4) and `+SYS` (TP2).
2. A 7.4 V supply limited to 0.2 A in place of the cells, with a resistor divider for W2. Read both cell voltages
   from the gauge.
3. Configure the gauge: two cells in series, 10,000 mAh, 3 mΩ, the cell limits above, balancing on, SMBus-style broadcasts off. Turn on
   `FET_EN` last. Calibrate voltage and current.
4. `+PACK` (TP1) then `+VOUT` (TP3) come up. Load the output to 1.5 A, then past 2.24 A to see U3 limit.
5. Lower the supply to check that U3 opens at 5.3 V and the gauge at 2.6 V per cell.
6. Only then solder cells: W3, W2, W1 in that order. Watch the first charge and measure U1's temperature (Q-40). Without the
   pad to the tray U1 throttles itself at 120 °C, which does no harm.

Solder W1 to W3 with the cells' far ends insulated. The cells can deliver over 100 A into a slip on the unfused side.

## Checks on the real copper

Simulated from the board file with kicad-physics on 2026-12-23. Temperatures are estimates, in 35 °C air.

| Check | Result |
|---|---|
| Boost hot loop (PWR-4), U1 with C6 / C7 | 1.1 nH / 1.3 nH, limits 3 and 5 nH |
| Cell + to cable at 2.24 A, copper only | about 40 mV; the ground return adds 4 mV |
| R24 current reading | exact: both taps leave from its own pads |
| Charging at 1.5 A on the bench, or while the head unit runs, no pad | *U1 at 122 °C without its own protection. It lowers the current at 120 °C, so charging slows down* |
| Charging at 1.5 A in the pack, soft pad to the tray | *64 °C at the hottest place, between U1 and the inductor L1. The pad takes 0.7 of the 0.9 W* |
| Head unit at 8 W from the cells | *49 °C at U3* |

kicad-physics can't describe a soft pad, so [`hw/tools/padheat.py`](../tools/padheat.py) runs its solver with one put in, from
`battery-board.pads.toml`: a 1 mm sheet squeezed to 0.8 mm, 6.2 W/mK, against a tray 6 K warmer than the air. The pad needs the board's lower side bare under
U1, x −12.6 to −8.6 and y −3.6 to 0.5 from the board's middle, as drawn.

Settings are in `battery-board.physics.toml` and `battery-board.pads.toml`, records in `battery-board.physics/` and `battery-board.pads/`.
After a layout change: `kicad-physics all battery-board.kicad_pcb`, then `python3 hw/tools/padheat.py hw/battery-board` in the repository's top folder.

## Circuit simulation

Simulated from the schematic with kicad-spice on 2026-12-23, with TI's own models of U3 and the cell transistors.
The head unit, the cell path and the short are simple stand-ins, so the figures are estimates.

| Case | Result |
|---|---|
| Start into the head unit | *1.77 A peak* |
| Overload | *Held at 2.22 A, and the output comes back by itself* |
| Low battery | U3 opens and closes again within its limits |
| Short circuit, opened by the gauge | *17.3 V peak across the transistors (rated 30 V); open about 30 µs after the command; 15.9 V gate to source (rated 20 V)* |
| Charge temperature window, five temperatures | Each lands in the charger's right zone |

TI publishes no model of the charger (U1) or the gauge (U2) that this can use, so the charger's control loop and the
gauge's own timing are not simulated. TI's model files are not in this repository:
[`spice-models/models.toml`](spice-models/models.toml) says where to get them. `kicad-spice status` checks the
committed records without them.

## Fit in the battery case

Checked component by component against the four-cell pack on 2026-12-23 with `mechanical/onshape/fit.py`: nothing touches
that should not, and the closest part is the USB-C socket, 0.30 mm from the tray. That socket is the tallest part on top,
3.3 mm, where 5.0 mm are free. On the bottom it is the fuse F1, 2.7 mm, 3.85 mm above the tray's floor. Run the check
again after a layout change.

## Before ordering

- Confirm D-35 to D-37 and D-72.
- R24 is a Vishay WSLP12063L000FEA: 11,985 at DigiKey on 2026-12-23. The first drawing's Stackpole part had none until June 2027.
- The footprints of U2, U3 and F1 were compared with the makers' files on 2026-12-22, see
  [`hw/lib/CHECKED.md`](../lib/CHECKED.md). U2's copper and paste are TI's own examples (data sheet, drawing
  4218895/B). Four open 0.2 mm vias sit under its paste, tented on both sides. TI recommends filled, plugged or tented
  vias there. The 3D models of all three are plain boxes.
- TH1 and TH2 are on leads: fitted by hand after assembly.

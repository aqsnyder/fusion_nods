# Battery pack (board E)

Sits in the battery case at the rear of the helmet, under four 21700 cells: two in series, two of those side by side
(D-60). It protects and balances the cells, measures their charge, charges them from USB-C and feeds the head unit 6.0 to
8.4 V through a current limiter. The head unit can run while the pack charges.

**Revision 0.1 is a draft for review. Nothing has been ordered.** Aaron confirmed the circuit choices, D-35 to D-37 and D-72
in [`docs/decisions.md`](../../docs/decisions.md), on 2026-12-23. What is still open is Q-40 and Q-43.

![Both sides of the board, drawn by KiCad](../../docs/assets/img/boards/battery-board.png)

| | |
|---|---|
| Size | 56.0 × 15.2 mm, 4 layers, 1.2 mm; two holes for M2 at x = ±25 mm and one for M1.6 at (4.6, 6.0), from `mechanical/ecad/battery-board_*` |
| Layers | L1 charger, output, connectors, the cells' wires, L2 solid ground, L3 supply planes and the gauge bus, L4 fuse, protection, gauge |
| Fab | [JLCPCB's JLC041211-3313](../tools/stackups.py), 1 oz of copper outside **and inside** (D-116). Rules `jlcpcb-multilayer`. Also passes `pcbway-standard` |
| Ground to the case | None, on purpose: no copper of any net lies under the heads of the screws or on the posts of the tray. Else part of the goggle's current would return through the case and the cable's braid (D-118) |
| Parts | 66 fitted, all with `MPN` and `Manufacturer`, all with a 3D model except the two leaded thermistors, TH1 and TH2 |
| Checks (2027-01-01) | ERC 0; DRC 0 errors and 0 warnings with schematic parity. Its 27 labels are 1.0 mm high, as JLCPCB asks. `fab.py verify` and `check` pass. No via's hole opens in a soldered pad since four have left those of C10 and C11 ([`holes.py`](../tools/holes.py)) |
| Copper and heat (`battery-board.physics.toml`) | Every limit met: see [below](#checks-on-the-real-copper) |
| Circuit (`battery-board.spice.toml`) | Every limit met: see [below](#circuit-simulation) |
| Assembly | [Pick list](assembly/battery-board_pick_list.md) and drawings of both sides in `assembly/`, notes in `assembly.json` |
| Review (`kicad-review`, [notes](battery-board.review.toml)) | Nothing grave. 4 notes on what a reviewer should look at, each at its part |
| Trial fab package (JLCPCB, `fab-rules.toml`) | Every check passes, BOM included, since `kicad-fab-package` 0.3.0, which takes the USB-C socket's slotted pads. Two warnings stay: no part has an LCSC number, and the cells' two thermistors have no 3D model. Not committed |

The sheets, the board and the library parts are generated: see [`gen/README.md`](gen/README.md) before changing
anything by hand.

## What is on it

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/battery-board_architecture.svg)

- **Cells.** Three wires solder to the top, last of all, when cells and board are in the tray: W1 cell +, W2 the joint between the two
  pairs, W3 cell −. F1 (5 A) is next to W1 on the bottom, so the unfused copper on the board is a few millimetres long. The drawing assumes four Molicel
  INR21700-P50B: 10 Ah, 72 Wh.
- **Protection, balancing and gauge.** A BQ28Z610-R1 (U2) switches two CSD17577Q3A in the positive line and
  measures current in R24 (3 mΩ) in the negative line. TH1 is its thermistor, on leads, taped to a cell.
- **Charger.** A BQ25886 (U1) boosts 5 V from USB-C to the cells. It has no firmware: resistors set it.
  TH2, also on leads and taped to a cell, lets it stop or slow down by cell temperature. In the pack a soft pad leads
  its heat into the metal tray.
- **For a fall** (D-117). A third screw near the middle of the upper edge, H3, keeps the board from bending, and no ceramic capacitor on it is longer than
  2 mm: C7 to C10 and C24 to C26, 22 µF each, are of size 0805. Five of them smooth the charger's output, three beside it and two at U3, and two stand on
  the cells' rail. *At 8.4 V each has about 8 µF left.*
- **Output.** A TPS259571 (U3) limits the cable current to 2.24 A and starts it slowly. It also disconnects the head unit below 4.7 V, should neither the goggle nor the
  gauge have stopped before (D-150).

## Settings

| What | Value | Set by |
|---|---|---|
| Charge current | 1.5 A | R3, 5.76 kΩ. 3.83 kΩ gives 1.0 A. *More would not help: 1.5 A at 8.4 V already takes the 2.5 A that USB-C gives at 5 V* |
| Charge voltage | 8.4 V; 8.2 V with JP1 bridged, for longer cell life | JP1 |
| USB input limit | 2.5 A, less if the source says so over D+/D− (500 mA from a computer) | R4, 442 Ω |
| Charging by cell temperature | None below 0 °C or above 60 °C; 0.3 A below 10 °C; 8.0 V above 45 °C | R5, R6, TH2 |
| Charge timer | 12 h. It runs at half speed while the USB input limit or the chip's own heat holds the charge back | U1 |
| Output current limit | 2.24 A, 13 W at 6 V | R10, 909 Ω |
| Output on / off | 5.1 V rising / 4.7 V falling, at the worst 5.0. The goggle switches itself off before, when 5.4 V are left at its end of the cable: here that is 5.6 | R8, R9 |
| Cell limits | 4.25 V over, 2.6 V under, 4 A out, 2.5 A in, 75 °C, and four faster ones for short circuits | U2's own memory: [see below](#the-gauges-settings) |

*A full charge of the four cells takes about 8 h at 1.5 A. At the 1.0 A of the first drawing it would have been 11 to 12 h, and
the timer ends a charge after 12 h. It does so below 10 °C, with about a third of a charge in the cells, and at a computer's port of 500 mA
after 24 h, at about 70 %. Pull the USB plug and put it back to go on.*

## The gauge's settings

As TI delivers U2 it doesn't fit this pack. [`gauge/settings.csv`](gauge/settings.csv) lists the 78 of its settings that matter here, each with
TI's value, ours and the reason (D-109). 47 are changed:

| | As TI delivers it | With our list |
|---|---|---|
| Output | Off | On |
| Cells below 0 °C | Switches the pack off | Only stops charging, at -5 °C |
| Cells too hot | Reports it from 60 °C on, but opens nothing | Opens at 75 °C. The cells' maker stops at 80 |
| The temperature that counts | The cells' or its own, whichever is higher. It lies beside the charger | The cells' |
| Current | Reads three times too much, so a goggle on a nearly empty battery would pass for an overload | Right: R24 has 3 mΩ, not 1 |
| Short circuit | Opens after 0.43 ms. The fuse would melt first, in a closed pack | After 0.06 ms |
| A pack that lies on its own | Takes no charge while U2 sleeps | Takes one |
| A charge at 45 to 60 °C, which ends at 8.0 V | Passes for a full one | Doesn't |
| What flows in and out | Isn't counted | Is |

[`gauge/gauge.py`](gauge/gauge.py) brings the list into the chip from a Raspberry Pi, over three wires: pin 3 to TP6 (`SDA`), pin 5 to TP5 (`SCL`),
pin 6 to TP7 (`GND`). It reads everything back, and only then switches the pack on.

```bash
python3 hw/battery-board/gauge/gauge.py            # no chip needed: does the list fit this board's resistors, its fuse and the cells?
python3 hw/battery-board/gauge/trial.py            # and the program, on a simulated chip with bad wires?
python3 hw/battery-board/gauge/gauge.py write
python3 hw/battery-board/gauge/gauge.py calibrate --volts 3.712 3.709 --celsius 21.5
python3 hw/battery-board/gauge/gauge.py show       # what the chip measures, and what it says about itself
```

Run the first two after a change to the list, or to R3, R8 to R10, R20, R21, R24 or F1. GitHub does too.

What no list can do:

- **Calibrate it.** TI gives the divider for the cells' voltage to 1 % and the reference to 0.4 %, so U2 may read a cell *60 mV* wrong, and the charger ends only
  30 mV below the voltage at which U2 opens. So every board is set once by a meter: `gauge.py calibrate`.
- **Tell it which cells it has.** U2 takes them for lithium cobalt oxide, and such cells are *nearly empty* at the voltage at which ours are half full. Its limits work without that, but
  its per cent and hours don't. Only TI's bqStudio can tell it, on Windows, with the adapter EV2400
  ([$264](https://www.digikey.com/en/products/detail/texas-instruments/EV2400/2749408) on 2026-12-25), and whether TI has measured the P50B at all is open (Q-43).
  The goggle asks U2 for it. As long as it hasn't been told, the goggle goes by the battery's voltage and shows no hours.

## Cable to the head unit (J2)

Molex Pico-EZmate, `78171-5006`, 6 way, 1.65 mm high, wires leave to the right end; the plug is `78172-0006`. It is made for
−40 to 105 °C and is on boards A and F as well. The JST GH of the first drawing begins at −25 °C. Six short wires go on to
the socket in the case. What its contacts carry is in [Battery to A](../../docs/boards.md#battery-to-a).

| Pin | Signal |
|---|---|
| 1, 2 | `+VOUT`, 4.7 to 8.4 V |
| 3, 4 | `GND` |
| 5 | `GAUGE_SCL` |
| 6 | `GAUGE_SDA` |

The gauge bus is I2C with 100 Ω in series and ESD protection here. **Its pull-ups belong on board A**, to board A's
3.3 V, so that a switched-off head unit is not fed through them.

## First power-up

**A new board gives no output until U2 has its settings.** That takes a Raspberry Pi and three wires ([above](#the-gauges-settings)). U2 also sleeps until it has seen a
charger, now and again after the cells are soldered.

1. Without cells, 5 V on USB-C from a supply limited to 0.5 A. Check `REGN` (TP4) and `+SYS` (TP2).
2. A supply of 8.0 V, limited to 0.2 A, in place of the cells: plus to W1, minus to W3, and W2 to the middle of two equal resistors of 1 kΩ between them.
   TH1 and TH2 are fitted. Put 5 V into the USB-C socket for a moment to wake U2.
3. `gauge.py write`. Then `gauge.py calibrate` with what a meter shows from W3 to W2 and from W2 to W1, and with the temperature of the air beside TH1.
4. `+PACK` (TP1), then `+VOUT` (TP3) have come up. Let the supply give 3 A, and load the output with 1.5 A: the current in `gauge.py show` should be within
   3 % of a meter's between the supply and W1. Then load it past 2.24 A to see U3 limit.
5. Lower the supply to check that U2 opens at 5.2 V. U3 would only follow at 4.7.
6. Only then solder cells, with the board on its three screws and the cells on their ledges: from the top, W3, W2, W1 in that order. Strip the wires 2 to 3 mm, for
   the tray's floor is 3.8 mm behind the board. Wake U2 with 5 V once more: it has kept its settings, and `gauge.py show` should name no fault. Watch the first
   charge and measure U1's temperature (Q-40). Without the pad to the tray U1 throttles itself at 120 °C, which does no harm.

Solder W1 to W3 with the cells' far ends insulated. The cells can deliver over 100 A into a slip on the unfused side.

## Checks on the real copper

Simulated from the board file with kicad-physics on 2027-01-01. Temperatures are estimates, in 35 °C air where nothing else is said.

| Check | Result |
|---|---|
| Boost hot loop (PWR-4), U1 with C6 / C7 | 0.8 nH / 1.1 nH, limits 3 and 5 nH |
| Cell + to cable at 2.24 A, copper only | about 40 mV; the ground return adds 4 mV |
| R24 current reading | exact: both taps leave from its own pads |
| Charging at 1.5 A on the bench, or while the head unit runs, no pad | *U1 at 120 °C or more without its own protection. It lowers the current at 120 °C, so charging slows down* |
| Charging at 1.5 A in the pack, soft pad to the tray | *62 °C at the hottest place, under U1. The pad takes 0.7 of the 0.9 W* |
| The same on the hottest day, 49 °C outside | *76 °C. U1 comes nearest to its maker's limit, 75 of 85 °C* |
| Head unit at 8 W from the cells | *49 °C at U3* |
| Head unit at 2.24 A, the most that the board gives, on the hottest day | *77 °C at U3, made for 125. D3 comes nearest to its maker's limit, 67 of 85 °C* |

kicad-physics can't describe a soft pad, so [`hw/tools/padheat.py`](../tools/padheat.py) runs its solver with one put in, from
`battery-board.pads.toml`: a 1 mm sheet squeezed to 0.8 mm, 6.2 W/mK, against a tray 6 K warmer than the air. The pad needs the board's lower side bare under
U1, x −12.6 to −8.6 and y −3.6 to 0.5 from the board's middle, as drawn.

Settings are in `battery-board.physics.toml` and `battery-board.pads.toml`, records in `battery-board.physics/` and `battery-board.pads/`.
After a layout change: `kicad-physics all battery-board.kicad_pcb`, then `python3 hw/tools/padheat.py hw/battery-board` in the repository's top folder.

## Circuit simulation

Simulated from the schematic with kicad-spice on 2027-01-01, with TI's own models of U3 and the cell transistors.
The head unit, the cell path and the short are simple stand-ins, so the figures are estimates.

| Case | Result |
|---|---|
| Start into the head unit | *1.77 A peak* |
| Overload | *Held at 2.22 A, and the output comes back by itself* |
| Low battery | U3 opens and closes again within its limits |
| Short circuit, opened by the gauge 70 µs after it began | *17.4 V peak across the transistors (rated 30 V); open about 30 µs after the command; 15.9 V gate to source (rated 20 V). F1 has had about 1.8 A²s of the 5.6 that melt it* |
| Charge temperature window, five temperatures | Each lands in the charger's right zone |

TI publishes no model of the charger (U1) or the gauge (U2) that this can use, so the charger's control loop is not simulated, and the
gauge's delay is put in by hand, from its settings and its data sheet. By those the short circuit lasts 0.26 ms at the very worst, and brings F1 5.0 A²s.
TI's model files are not in this repository:
[`spice-models/models.toml`](spice-models/models.toml) says where to get them. `kicad-spice status` checks the
committed records without them.

## Fit in the battery case

Checked component by component against the four-cell pack on 2026-12-23 with `mechanical/onshape/fit.py`: nothing touches
that should not, and the closest part is the USB-C socket, 0.30 mm from the tray. That socket is the tallest part on top,
3.3 mm, where 5.0 mm are free. On the bottom it is the fuse F1, 2.7 mm, 3.85 mm above the tray's floor. Run the check
again after a layout change.

## Before ordering

- R24 is a Vishay WSLP12063L000FEA: 11,985 at DigiKey on 2026-12-23. The first drawing's Stackpole part had none until June 2027.
- The footprints of U2, U3 and F1 were compared with the makers' files on 2026-12-22, see
  [`hw/lib/CHECKED.md`](../lib/CHECKED.md). U2's copper and paste are TI's own examples (data sheet, drawing
  4218895/B). Four open 0.2 mm vias sit under its paste, tented on both sides. TI recommends filled, plugged or tented
  vias there. The 3D models of all three are plain boxes.
- TH1 and TH2 are on leads: fitted by hand after assembly.

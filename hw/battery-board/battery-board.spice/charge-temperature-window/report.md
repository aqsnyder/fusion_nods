# Charge temperature window: circuit simulation

**✓ 5 analyses run; all 5 limits met**

3 parts of `battery-board.kicad_sch` simulated in ngspice 44.2. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Cell at -2 C | voltage at `TH2.1` | 742 mV | at least 0.7375 | same | ✓ |
| Cell at 3 C | voltage at `TH2.1` | 718 mV | 0.6875 to 0.7275 | same | ✓ |
| Cell at 13 C | voltage at `TH2.1` | 664 mV | 0.4525 to 0.6655 | same | ✓ |
| Cell at 48 C | voltage at `TH2.1` | 425 mV | 0.34875 to 0.4425 | same | ✓ |
| Cell at 63 C | voltage at `TH2.1` | 325 mV | at most 0.33875 | same | ✓ |

Nothing has moved since the record of 2026-12-25 08:22 UTC (the schematic changed since).

## Cell at -2 C

The DC operating point: every capacitor open, every inductor shorted. Parameters: `rth` = 30130.

![Cell at -2 C: each probed node's DC voltage against the held supplies](cell-at-2-c.png)

*Cell at -2 C: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `TH2.1` | 742 mV | at least 0.7375 | ✓ |

## Cell at 3 C

The DC operating point: every capacitor open, every inductor shorted. Parameters: `rth` = 23900.

![Cell at 3 C: each probed node's DC voltage against the held supplies](cell-at-3-c.png)

*Cell at 3 C: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `TH2.1` | 718 mV | 0.6875 to 0.7275 | ✓ |

## Cell at 13 C

The DC operating point: every capacitor open, every inductor shorted. Parameters: `rth` = 15740.

![Cell at 13 C: each probed node's DC voltage against the held supplies](cell-at-13-c.png)

*Cell at 13 C: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `TH2.1` | 664 mV | 0.4525 to 0.6655 | ✓ |

## Cell at 48 C

The DC operating point: every capacitor open, every inductor shorted. Parameters: `rth` = 4440.

![Cell at 48 C: each probed node's DC voltage against the held supplies](cell-at-48-c.png)

*Cell at 48 C: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `TH2.1` | 425 mV | 0.34875 to 0.4425 | ✓ |

## Cell at 63 C

The DC operating point: every capacitor open, every inductor shorted. Parameters: `rth` = 2750.

![Cell at 63 C: each probed node's DC voltage against the held supplies](cell-at-63-c.png)

*Cell at 63 C: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `TH2.1` | 325 mV | at most 0.33875 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 3 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `/Charger and output/REGN` = 1 |
| Nets shared with parts outside, left open | `/Charger and output/CHG_TS` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| R5 | 5k23 | ERJ-2RKF5231X | built in | simulated |
| R6 | 30k1 | ERJ-2RKF3012X | built in | simulated |
| TH2 | 10k 103AT-2 | 103AT-2 | `NTC` from `inline` | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `battery-board.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `93d529d42119b653…` |
| Schematic commit | `3b6f728d47ad`, plus uncommitted changes |
| Sidecar | `battery-board.spice.toml` |
| Models checksum | `505d6d9cee39ae9b…` |
| Simulator | ngspice 44.2 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-25 20:58 UTC |
| Command | `kicad-spice run battery-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

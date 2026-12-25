# Enable and reset while the FPGA configures itself: circuit simulation

**✓ 1 analysis run; all 2 limits met**

2 parts of `screen-adapter.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Strongest pull-ups, highest 1.8 V | voltage at `POD_EN` | 387 mV | at most 0.45 | same | ✓ |
| Strongest pull-ups, highest 1.8 V | voltage at `POD_RST_N` | 387 mV | at most 0.45 | same | ✓ |

Nothing has moved since the record of 2026-12-24 10:57 UTC (the schematic changed since).

## Strongest pull-ups, highest 1.8 V

The DC operating point: every capacitor open, every inductor shorted.

![Strongest pull-ups, highest 1.8 V: each probed node's DC voltage against the held supplies](strongest-pull-ups-highest-1-8-v.png)

*Strongest pull-ups, highest 1.8 V: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `POD_EN` | 387 mV | at most 0.45 | ✓ |
| voltage at `POD_RST_N` | 387 mV | at most 0.45 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 2 |
| Left out | none |
| Sheets | – |
| Nets held by sources | none |
| Nets shared with parts outside, left open | `POD_EN`, `POD_RST_N` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| R8 | 1k | ERJ-2RKF1001X | built in | simulated |
| R9 | 1k | ERJ-2RKF1001X | built in | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `screen-adapter.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `8485f72d0226c8ef…` |
| Schematic commit | `3b6f728d47ad`, plus uncommitted changes |
| Sidecar | `screen-adapter.spice.toml` |
| Models checksum | `e3b0c44298fc1c14…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-25 20:58 UTC |
| Command | `kicad-spice run screen-adapter.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

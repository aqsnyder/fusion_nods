# Pull-ups: circuit simulation

**✓ 3 analyses run; all 6 limits met**

7 parts of `thermal-flex.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Nominal | voltage at `R1.2` | 1.81 V | 1.76 to 1.86 | same | ✓ |
| Nominal | voltage at `R3.2` | 1.81 V | 1.76 to 1.86 | same | ✓ |
| Supply at 3.46 V, resistors 1 % off the wrong way | voltage at `R1.2` | 1.9 V | at most 1.98 | same | ✓ |
| Supply at 3.46 V, resistors 1 % off the wrong way | voltage at `R3.2` | 1.9 V | at most 1.98 | same | ✓ |
| Supply at 3.14 V, resistors 1 % off the other way | voltage at `R1.2` | 1.7 V | at least 1.62 | same | ✓ |
| Supply at 3.14 V, resistors 1 % off the other way | voltage at `R3.2` | 1.7 V | at least 1.62 | same | ✓ |

Nothing has moved since the record of 2026-12-22 13:26 UTC (the schematic changed since).

## Nominal

The DC operating point: every capacitor open, every inductor shorted.

![Nominal: each probed node's DC voltage against the held supplies](nominal.png)

*Nominal: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `R1.2` | 1.81 V | 1.76 to 1.86 | ✓ |
| voltage at `R3.2` | 1.81 V | 1.76 to 1.86 | ✓ |

## Supply at 3.46 V, resistors 1 % off the wrong way

The DC operating point: every capacitor open, every inductor shorted. Sources for this run: `+3V3_CORE` = 3.46. Values changed for this run: R1 = 9.9k, R2 = 12.12k, R3 = 9.9k, R4 = 12.12k.

![Supply at 3.46 V, resistors 1 % off the wrong way: each probed node's DC voltage against the held supplies](supply-at-3-46-v-resistors-1-off-the-wrong-way.png)

*Supply at 3.46 V, resistors 1 % off the wrong way: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `R1.2` | 1.9 V | at most 1.98 | ✓ |
| voltage at `R3.2` | 1.9 V | at most 1.98 | ✓ |

## Supply at 3.14 V, resistors 1 % off the other way

The DC operating point: every capacitor open, every inductor shorted. Sources for this run: `+3V3_CORE` = 3.14. Values changed for this run: R1 = 10.1k, R2 = 11.88k, R3 = 10.1k, R4 = 11.88k.

![Supply at 3.14 V, resistors 1 % off the other way: each probed node's DC voltage against the held supplies](supply-at-3-14-v-resistors-1-off-the-other-way.png)

*Supply at 3.14 V, resistors 1 % off the other way: each probed node's DC voltage against the held supplies*

| Measure | Result | Limit |  |
|---|---|---|---|
| voltage at `R1.2` | 1.7 V | at least 1.62 | ✓ |
| voltage at `R3.2` | 1.7 V | at least 1.62 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 7 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+3V3_CORE` = 3.32 |
| Nets shared with parts outside, left open | `/Flex/CORE_GPIO2`, `CORE_UART_SIN` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C1 | 10u | GRM155C80J106ME11D | built in | simulated |
| C2 | 10u | GRM155C80J106ME11D | built in | simulated |
| C3 | 100n | GRM155R71C104KA88D | built in | simulated |
| R1 | 10k | ERJ-2RKF1002X | built in | simulated |
| R2 | 12k | ERJ-2RKF1202X | built in | simulated |
| R3 | 10k | ERJ-2RKF1002X | built in | simulated |
| R4 | 12k | ERJ-2RKF1202X | built in | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `thermal-flex.kicad_sch` and 4 sheet files |
| Schematic checksum (SHA-256, all sheets) | `d7b85526d4536f17…` |
| Schematic commit | `bcab241ebb16`, plus uncommitted changes |
| Sidecar | `thermal-flex.spice.toml` |
| Models checksum | `e3b0c44298fc1c14…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-23 09:41 UTC |
| Command | `kicad-spice run thermal-flex.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

# Flood: level, arm and strobe to DIM: circuit simulation

**✓ 4 analyses run; all 9 limits met**

Placeholder models: U3 (SN74LV1T08DCKR): a perfect gate that switches at 1.0 V with 5 ns delay and 25 ohm of output resistance; U5 (SN74LVC1G3157DCKR): two perfect switches of 10 ohm that change over at half the supply, without charge injection. Results that depend on these parts are estimates until the maker's models replace them.

9 parts of `ui-board.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Full current: 84.5 % PWM at 50 kHz | mean at `U1.2` from 0.005 s to 0.006 s | 1.2 V | 1.17 to 1.23 | same | ✓ |
| Full current: 84.5 % PWM at 50 kHz | peak to peak at `U1.2` from 0.005 s to 0.006 s | 7.17 mV | at most 0.02 | same | ✓ |
| Full current: 84.5 % PWM at 50 kHz | lowest at `U1.2` from 0.0025 s to 0.006 s | 1.19 V | at least 1.15 | same | ✓ |
| Lowest current: 46 % PWM at 50 kHz | mean at `U1.2` from 0.005 s to 0.006 s | 655 mV | 0.62 to 0.67 | same | ✓ |
| Lowest current: 46 % PWM at 50 kHz | lowest at `U1.2` from 0.004 s to 0.006 s | 648 mV | at least 0.6 | same | ✓ |
| Strobe at 1.8 V, level already settled | highest at `U1.2` from 0.001 s to 0.00499 s | 12.7 nV | at most 0.3 | same | ✓ |
| Strobe at 1.8 V, level already settled | lowest at `U1.2` from 0.00501 s to 0.00599 s | 1.21 V | at least 1.15 | same | ✓ |
| Strobe at 1.8 V, level already settled | highest at `U1.2` from 0.00601 s to 0.008 s | 12.7 nV | at most 0.3 | same | ✓ |
| Strobe without arm | highest at `U1.2` | 12.7 nV | at most 0.3 | same | ✓ |

Nothing has moved since the record of 2026-12-25 20:57 UTC (the schematic changed since).

## Full current: 84.5 % PWM at 50 kHz

A transient run from 0 to 6 ms.

![Full current: 84.5 % PWM at 50 kHz: the waveform at each probe, with the window the measures look at](full-current-84-5-pwm-at-50-khz.png)

*Full current: 84.5 % PWM at 50 kHz: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| mean at `U1.2` from 0.005 s to 0.006 s | 1.2 V | 1.17 to 1.23 | ✓ |
| peak to peak at `U1.2` from 0.005 s to 0.006 s | 7.17 mV | at most 0.02 | ✓ |
| lowest at `U1.2` from 0.0025 s to 0.006 s | 1.19 V | at least 1.15 | ✓ |

## Lowest current: 46 % PWM at 50 kHz

A transient run from 0 to 6 ms. Sources for this run: `FLOOD_LEVEL` = PULSE(0 3.3 0 20n 20n 9.2u 20u).

![Lowest current: 46 % PWM at 50 kHz: the waveform at each probe, with the window the measures look at](lowest-current-46-pwm-at-50-khz.png)

*Lowest current: 46 % PWM at 50 kHz: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| mean at `U1.2` from 0.005 s to 0.006 s | 655 mV | 0.62 to 0.67 | ✓ |
| lowest at `U1.2` from 0.004 s to 0.006 s | 648 mV | at least 0.6 | ✓ |

## Strobe at 1.8 V, level already settled

A transient run from 0 to 8 ms. Sources for this run: `FLOOD_STROBE` = PULSE(0 1.8 5m 10n 10n 1m 16m).

![Strobe at 1.8 V, level already settled: the waveform at each probe, with the window the measures look at](strobe-at-1-8-v-level-already-settled.png)

*Strobe at 1.8 V, level already settled: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `U1.2` from 0.001 s to 0.00499 s | 12.7 nV | at most 0.3 | ✓ |
| lowest at `U1.2` from 0.00501 s to 0.00599 s | 1.21 V | at least 1.15 | ✓ |
| highest at `U1.2` from 0.00601 s to 0.008 s | 12.7 nV | at most 0.3 | ✓ |

## Strobe without arm

A transient run from 0 to 6 ms. Sources for this run: `ILLUM_ARM` = 0.

![Strobe without arm: the waveform at each probe, with the window the measures look at](strobe-without-arm.png)

*Strobe without arm: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `U1.2` | 12.7 nV | at most 0.3 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 9 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+3V3` = 3.3, `ILLUM_ARM` = 1.8, `FLOOD_STROBE` = 1.8, `FLOOD_LEVEL` = PULSE(0 3.3 0 20n 20n 16.9u 20u) |
| Nets shared with parts outside, left open | `/Illuminator drivers/FLOOD_DIM` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C21 | 100n | GRM155R71C104KA88D | built in | simulated |
| C22 | 100n | GRM155R71C104KA88D | built in | simulated |
| R1 | 100k | ERJ-2RKF1003X | built in | simulated |
| R21 | 100k | ERJ-2RKF1003X | built in | simulated |
| R22 | 12k | ERJ-2RKF1202X | built in | simulated |
| R23 | 10k | ERJ-2RKF1002X | built in | simulated |
| R24 | 100k | ERJ-2RKF1003X | built in | simulated |
| U3 | 74LV1T08 | SN74LV1T08DCKR | `AND2` from `inline`; PLACEHOLDER: a perfect gate that switches at 1.0 V with 5 ns delay and 25 ohm of output resistance | simulated |
| U5 | 74LVC1G3157 | SN74LVC1G3157DCKR | `SPDT` from `inline`; PLACEHOLDER: two perfect switches of 10 ohm that change over at half the supply, without charge injection | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `ui-board.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `79d1343fbb801302…` |
| Schematic commit | `a67b08b26c3e`, plus uncommitted changes |
| Sidecar | `ui-board.spice.toml` |
| Models checksum | `a2aeb15d5c391553…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-26 01:37 UTC |
| Command | `kicad-spice run ui-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

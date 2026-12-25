# 1.8 V enable, all thresholds high: circuit simulation

**✓ 1 analysis run; all 8 limits met**

Placeholder models: D1 (BAT54XV2T1G): Schottky diode fitted to 0.24 V at 0.1 mA and 0.32 V at 1 mA; D2 (BAT54XV2T1G): Schottky diode fitted to 0.24 V at 0.1 mA and 0.32 V at 1 mA; U2 (TPS62824ADMQR): averaged buck: soft start 1.5 ms, discharge 75 mA (the data sheet's lowest), PG low until 1.05 V; U3 (TPS7A2018PDQNR): LDO: 0.75 ms start-up, 150 ohm discharge, 500k pull-down on EN while it is low; U4 (TPS7A2033PDQNR): LDO: 0.75 ms start-up, 150 ohm discharge, 500k pull-down on EN while it is low. Results that depend on these parts are estimates until the maker's models replace them.

56 parts of `sensor-board.kicad_sch` simulated in ngspice 42, cut out by sheet (`/Regulators/`, `/Sensor supplies/`). Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Order | lowest at `+1V1` from 0.0035 s to 0.34 s | 1.09 V | at least 1.04 | same | ✓ |
| Order | highest at `+1V8` from start s to 0.0035 s | 0 V | at most 0.18 | same | ✓ |
| Order | lowest at `+1V8` from 0.037 s to 0.31 s | 1.8 V | at least 1.7 | same | ✓ |
| Order | highest at `+3.3VA` from start s to 0.037 s | 0 V | at most 0.33 | same | ✓ |
| Order | lowest at `+3.3VA` from 0.06 s to 0.301 s | 3.3 V | at least 3.2 | same | ✓ |
| Order | highest at `+3.3VA` from 0.322 s | 212 mV | at most 0.33 | same | ✓ |
| Order | highest at `+1V8` from 0.345 s | 4.57e-32 V | at most 0.18 | same | ✓ |
| Order | highest at `+1V1` from 0.501 s | 3.54e-30 V | at most 0.11 | same | ✓ |

Nothing has moved since the record of 2026-12-25 12:59 UTC (the schematic changed since).

## Order

A transient run from 0 to 600 ms.

![Order: the waveform at each probe, with the window the measures look at](order.png)

*Order: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| lowest at `+1V1` from 0.0035 s to 0.34 s | 1.09 V | at least 1.04 | ✓ |
| highest at `+1V8` from start s to 0.0035 s | 0 V | at most 0.18 | ✓ |
| lowest at `+1V8` from 0.037 s to 0.31 s | 1.8 V | at least 1.7 | ✓ |
| highest at `+3.3VA` from start s to 0.037 s | 0 V | at most 0.33 | ✓ |
| lowest at `+3.3VA` from 0.06 s to 0.301 s | 3.3 V | at least 3.2 | ✓ |
| highest at `+3.3VA` from 0.322 s | 212 mV | at most 0.33 | ✓ |
| highest at `+1V8` from 0.345 s | 4.57e-32 V | at most 0.18 | ✓ |
| highest at `+1V1` from 0.501 s | 3.54e-30 V | at most 0.11 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 56 |
| Left out | none |
| Sheets | `/Regulators/`, `/Sensor supplies/` |
| Nets held by sources | `+3V8` = 3.8, `CAM_EN` = PULSE(0 1.8 1m 10u 10u 300m 1) |
| Nets shared with parts outside, left open | `+1V1`, `+1V8`, `+3.3VA` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C10 | 10u 6.3V | GRM155C80J106ME11D | built in | simulated |
| C11 | 10n | GRM155R71H103KA88D | built in | simulated |
| C12 | 10n | GRM155R71H103KA88D | built in | simulated |
| C13 | 10n | GRM155R71H103KA88D | built in | simulated |
| C14 | 10n | GRM155R71H103KA88D | built in | simulated |
| C15 | 10u 6.3V | GRM155C80J106ME11D | built in | simulated |
| C16 | 10n | GRM155R71H103KA88D | built in | simulated |
| C17 | 10n | GRM155R71H103KA88D | built in | simulated |
| C18 | 10u 6.3V | GRM155C80J106ME11D | built in | simulated |
| C19 | 10n | GRM155R71H103KA88D | built in | simulated |
| C20 | 10u 6.3V | GRM155C80J106ME11D | built in | simulated |
| C21 | 10n | GRM155R71H103KA88D | built in | simulated |
| C22 | 10u 6.3V | GRM155C80J106ME11D | built in | simulated |
| C23 | 10n | GRM155R71H103KA88D | built in | simulated |
| C30 | 10u 6.3V | GRM155C80J106ME11D | built in | simulated |
| C31 | 10u 6.3V | GRM155C80J106ME11D | built in | simulated |
| C32 | 100n | GRM155R71C104KA88D | built in | simulated |
| C33 | 100n | GRM155R71C104KA88D | built in | simulated |
| C34 | 100n | GRM155R71C104KA88D | built in | simulated |
| C35 | 100n | GRM155R71C104KA88D | built in | simulated |
| C36 | 100n | GRM155R71C104KA88D | built in | simulated |
| C37 | 100n | GRM155R71C104KA88D | built in | simulated |
| C38 | 100n | GRM155R71C104KA88D | built in | simulated |
| C39 | 100n | GRM155R71C104KA88D | built in | simulated |
| C40 | 100n | GRM155R71C104KA88D | built in | simulated |
| C41 | 100n | GRM155R71C104KA88D | built in | simulated |
| C50 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C51 | 10n | GRM155R71H103KA88D | built in | simulated |
| C52 | 10n | GRM155R71H103KA88D | built in | simulated |
| C53 | 10n | GRM155R71H103KA88D | built in | simulated |
| C54 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C55 | 10n | GRM155R71H103KA88D | built in | simulated |
| C60 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C61 | 470n | GRM155R71C474KE01D | built in | simulated |
| C62 | 220n | GRM155R71A224KE01D | built in | simulated |
| C63 | 22u 6.3V | CL10X226MQ8QRWC | built in | simulated |
| C64 | 10u | GRM188C81C106MA73D | built in | simulated |
| C65 | 100n | GRM155R71C104KA88D | built in | simulated |
| C66 | 120p | GRM1555C1H121JA01D | built in | simulated |
| C67 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C68 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C69 | 10u 6.3V | GRM155C80J106ME11D | built in | simulated |
| C70 | 1u | GRM155Z71A105KE01D | built in | simulated |
| D1 | BAT54XV2 | BAT54XV2T1G | `BAT54` from `inline`; PLACEHOLDER: Schottky diode fitted to 0.24 V at 0.1 mA and 0.32 V at 1 mA | simulated |
| D2 | BAT54XV2 | BAT54XV2T1G | `BAT54` from `inline`; PLACEHOLDER: Schottky diode fitted to 0.24 V at 0.1 mA and 0.32 V at 1 mA | simulated |
| FB1 | 120R 3A | BLM18KG121TN1D | resistor (ohm 0.03) | simulated |
| L1 | 470n | DFE201610E-R47M=P2 | built in | simulated |
| R10 | 2k2 | ERJ-2RKF2201X | built in | simulated |
| R11 | 82k | ERJ-2RKF8202X | built in | simulated |
| R12 | 47k | ERJ-2RKF4702X | built in | simulated |
| R13 | 100k | ERJ-2RKF1003X | built in | simulated |
| R14 | 82k5 | ERJ-2RKF8252X | built in | simulated |
| R15 | 100k | ERJ-2RKF1003X | built in | simulated |
| U2 | TPS62824A | TPS62824ADMQR | `BUCK1V1` from `inline`; PLACEHOLDER: averaged buck: soft start 1.5 ms, discharge 75 mA (the data sheet's lowest), PG low until 1.05 V | simulated |
| U3 | TPS7A2018 | TPS7A2018PDQNR | `LDO1V8` from `inline`; PLACEHOLDER: LDO: 0.75 ms start-up, 150 ohm discharge, 500k pull-down on EN while it is low | simulated |
| U4 | TPS7A2033 | TPS7A2033PDQNR | `LDO3V3` from `inline`; PLACEHOLDER: LDO: 0.75 ms start-up, 150 ohm discharge, 500k pull-down on EN while it is low | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `sensor-board.kicad_sch` and 6 sheet files |
| Schematic checksum (SHA-256, all sheets) | `6240cce75d37bda1…` |
| Schematic commit | `620a6a601a48`, plus uncommitted changes |
| Sidecar | `sensor-board.spice.toml` |
| Models checksum | `1e88e1eea3456600…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-25 13:05 UTC |
| Command | `kicad-spice run sensor-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

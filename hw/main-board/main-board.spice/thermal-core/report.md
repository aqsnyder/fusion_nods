# Thermal core: circuit simulation

**✓ 1 analysis run; all 5 limits met**

Placeholder models: FB1 (BLM18KG260TN1D): the bead as 0.04 uH beside 26 ohm, with 7 mohm in series, from Murata's table; U6 (TPSM82903SISR): averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors; U17 (TPS22918DBVR): load switch from its data sheet: ON 1.0 V, 53 mohm, 25 ohm discharge, and the rise that table 2 gives for 3.3 V: 0.60 us/V for each pF at CT and 41 us/V besides. Results that depend on these parts are estimates until the maker's models replace them.

13 parts of `main-board.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| On, the shutter, off | highest at `+3V3_CORE` from start s to 0.00602 s | 79.8 mV | at most 0.33 | changed | ✓ |
| On, the shutter, off | lowest at `+3V3_CORE` from 0.00702 s to 0.0159 s | 3.31 V | at least 3.25 | changed | ✓ |
| On, the shutter, off | highest at `+3V3_CORE` | 3.36 V | at most 3.46 | changed | ✓ |
| On, the shutter, off | lowest at `+3V3` from 0.006 s | 3.39 V | at least 3.36 | changed | ✓ |
| On, the shutter, off | final value at `+3V3_CORE` | 79.4 µV | at most 0.3 | changed | ✓ |

5 results moved since the record of 2026-12-25 00:19 UTC (the schematic and the models changed since).

## On, the shutter, off

A transient run from 0 to 20 ms.

![On, the shutter, off: the waveform at each probe, with the window the measures look at](on-the-shutter-off.png)

*On, the shutter, off: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `+3V3_CORE` from start s to 0.00602 s | 79.8 mV | at most 0.33 | ✓ |
| lowest at `+3V3_CORE` from 0.00702 s to 0.0159 s | 3.31 V | at least 3.25 | ✓ |
| highest at `+3V3_CORE` | 3.36 V | at most 3.46 | ✓ |
| lowest at `+3V3` from 0.006 s | 3.39 V | at least 3.36 | ✓ |
| final value at `+3V3_CORE` | 79.4 µV | at most 0.3 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 13 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `VIN_SYS` = PULSE(0 7.2 0 200u 200u 1 2), `CORE_ON` = PULSE(0 3.3 6m 1u 1u 10m 1) |
| Nets shared with parts outside, left open | `+3V3`, `+3V3_CORE` |
| Values changed | C9 = 0.7u, C10 = 15u, C21 = 15u, C22 = 15u |
| Layout parasitics in series with | `U17.1`, `FB1.1` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C8 | 220p | GRM1555C1H221JA01D | built in | simulated |
| C9 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C10 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C20 | 10u 25V | GRM21BZ71E106KE15L | built in | simulated |
| C21 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C22 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C23 | 4n7 | GRM155R71H472KA01D | built in | simulated |
| FB1 | 26R 6A | BLM18KG260TN1D | `BEAD` from `inline`; PLACEHOLDER: the bead as 0.04 uH beside 26 ohm, with 7 mohm in series, from Murata's table | simulated |
| R20 | 0R | ERJ-2GE0R00X | built in | simulated |
| R21 | 10k7 0.1% | ERA-2AEB1072X | built in | simulated |
| R22 | 49k9 0.1% | RG1005P-4992-B-T5 | built in | simulated |
| U6 | TPSM82903 | TPSM82903SISR | `TPSM82903` from `inline`; PLACEHOLDER: averaged converter from SLVSG64B: EN 1.0/0.9 V, delay {tdly} ms, 2.5 uA soft start x 0.75, PG at 96 %, 7.5 ohm discharge, 4 A limit; reads its own setting resistors | simulated |
| U17 | TPS22918 | TPS22918DBVR | `TPS22918` from `inline`; PLACEHOLDER: load switch from its data sheet: ON 1.0 V, 53 mohm, 25 ohm discharge, and the rise that table 2 gives for 3.3 V: 0.60 us/V for each pF at CT and 41 us/V besides | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `main-board.kicad_sch` and 14 sheet files |
| Schematic checksum (SHA-256, all sheets) | `c921cb2e8258d6fd…` |
| Schematic commit | `d576b3b66d17`, plus uncommitted changes |
| Sidecar | `main-board.spice.toml` |
| Models checksum | `19b887c67c72c38f…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-25 00:33 UTC |
| Command | `kicad-spice run main-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

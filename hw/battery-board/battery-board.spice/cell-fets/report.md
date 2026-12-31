# Cell FETs: circuit simulation

**✓ 1 analysis run; all 3 limits met**

Placeholder models: F1 (0451005.MRL): fuse, cells and wires: 40 mohm and 400 nH; TP1 (+PACK): a 10 mohm short circuit from tshort on; U2 (BQ28Z610DRZR-R1): the gauge's gate drivers only, switched off at toff. Results that depend on these parts are estimates until the maker's models replace them.

21 parts of `battery-board.kicad_sch` simulated in ngspice 44.2. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Short circuit | lowest at `+PACK` from 0.0003 s to 0.00034 s | 8.38 V | at least 8.2 | same | ✓ |
| Short circuit | highest at `/Cells and protection/+FUSED` from 0.00035 s | 17.4 V | at most 24 | same | ✓ |
| Short circuit | highest at `+PACK` from 0.00058 s | 10.5 pV | at most 0.1 | same | ✓ |

Nothing has moved since the record of 2026-12-26 01:40 UTC (the schematic changed since).

## Short circuit

A transient run from 0 to 600 µs.

![Short circuit: the waveform at each probe, with the window the measures look at](short-circuit.png)

*Short circuit: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| lowest at `+PACK` from 0.0003 s to 0.00034 s | 8.38 V | at least 8.2 | ✓ |
| highest at `/Cells and protection/+FUSED` from 0.00035 s | 17.4 V | at most 24 | ✓ |
| highest at `+PACK` from 0.00058 s | 10.5 pV | at most 0.1 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 21 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+CELL` = 8.4, `CELL_NEG` = 0, `CELL_MID` = 4.2 |
| Nets shared with parts outside, left open | `+PACK`, `/Cells and protection/GAUGE_TS`, `GAUGE_SCL`, `GAUGE_SDA`, `Net-(U2-SRN)`, `Net-(U2-SRP)` |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C10 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C14 | 100n | GRM155R71C104KA88D | built in | simulated |
| C15 | 100n | GRM155R71C104KA88D | built in | simulated |
| C16 | 100n | GRM155R71C104KA88D | built in | simulated |
| C17 | 100n | GRM155R71C104KA88D | built in | simulated |
| C20 | 100n | GRM155R71C104KA88D | built in | simulated |
| C22 | 2u2 25V | GRM188Z71E225KE43D | built in | simulated |
| C23 | 1u 25V | C0603C105K3RACTU | built in | simulated |
| C26 | 22u | GRM21BC81C226ME44L | built in | simulated |
| F1 | 5A | 0451005.MRL | `CELLPATH` from `inline`; PLACEHOLDER: fuse, cells and wires: 40 mohm and 400 nH | simulated |
| Q1 | CSD17577Q3A | CSD17577Q3A | `CSD17577Q3A` from `ti/CSD17577Q3A.lib` (PSpice) | simulated |
| Q2 | CSD17577Q3A | CSD17577Q3A | `CSD17577Q3A` from `ti/CSD17577Q3A.lib` (PSpice) | simulated |
| R15 | 10M | ERJ-2GEJ106X | built in | simulated |
| R16 | 10M | ERJ-2GEJ106X | built in | simulated |
| R17 | 5k1 | ERJ-2RKF5101X | built in | simulated |
| R18 | 5k1 | ERJ-2RKF5101X | built in | simulated |
| R19 | 10R | ERJ-2RKF10R0X | built in | simulated |
| R20 | 5R1 | ERJ-2GEJ5R1X | built in | simulated |
| R21 | 100R | ERJ-2RKF1000X | built in | simulated |
| TP1 | +PACK | – | `SHORTED` from `inline`; PLACEHOLDER: a 10 mohm short circuit from tshort on | simulated |
| U2 | BQ28Z610-R1 | BQ28Z610DRZR-R1 | `GATEDRIVE` from `inline`; PLACEHOLDER: the gauge's gate drivers only, switched off at toff | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `battery-board.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `af00d5f78c78fd90…` |
| Schematic commit | `1fa86563bc9d`, plus uncommitted changes |
| Sidecar | `battery-board.spice.toml` |
| Models checksum | `508355bba8f1b426…` |
| Simulator | ngspice 44.2 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-26 13:20 UTC |
| Command | `kicad-spice run battery-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).

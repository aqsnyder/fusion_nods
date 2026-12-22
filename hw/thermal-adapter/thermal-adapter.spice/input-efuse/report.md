# Input eFuse: circuit simulation

**✓ 2 analyses run; all 5 limits met**

11 parts of `thermal-adapter.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| USB plugged in | final value at `+5V` | 5 V | 4.9 to 5.1 | same | ✓ |
| USB plugged in | highest at `+5V` | 5 V | at most 5.2 | same | ✓ |
| 12 V by mistake | highest at `+5V` | 5.4 V | at most 5.8 | same | ✓ |
| 12 V by mistake | highest at `U4.4` | 6.51 V | at most 7.0 | same | ✓ |
| 12 V by mistake | final value at `+5V` | 2.77 V | at most 3.5 | same | ✓ |

Nothing has moved since the record of 2026-12-22 13:26 UTC (the schematic changed since).

## USB plugged in

A transient run from 0 to 16 ms.

![USB plugged in: the waveform at each probe, with the window the measures look at](usb-plugged-in.png)

*USB plugged in: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| final value at `+5V` | 5 V | 4.9 to 5.1 | ✓ |
| highest at `+5V` | 5 V | at most 5.2 | ✓ |

## 12 V by mistake

A transient run from 0 to 30 ms. Sources for this run: `VBUS` = PWL(0 0 1m 0 1.1m 5 16m 5 16.2m 12).

![12 V by mistake: the waveform at each probe, with the window the measures look at](12-v-by-mistake.png)

*12 V by mistake: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `+5V` | 5.4 V | at most 5.8 | ✓ |
| highest at `U4.4` | 6.51 V | at most 7.0 | ✓ |
| final value at `+5V` | 2.77 V | at most 3.5 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 11 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `VBUS` = PWL(0 0 1m 0 1.1m 5) |
| Nets shared with parts outside, left open | `+5V`, `+5V_HOST` |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C1 | 1u 25V | GRM188R71E105KA12D | built in | simulated |
| C2 | 1u 25V | GRM188R71E105KA12D | built in | simulated |
| C3 | 10u | GRM188R61A106KE69D | built in | simulated |
| C4 | 10u | GRM188R61A106KE69D | built in | simulated |
| C5 | 22u | GRM21BR61A226ME44L | built in | simulated |
| JP1 | 5V: USB / HOST | 61300311121 | short | simulated |
| R3 | 100k | ERJ-2RKF1003X | built in | simulated |
| R4 | 100k | ERJ-2RKF1003X | built in | simulated |
| R5 | 56k | ERJ-2RKF5602X | built in | simulated |
| R6 | 100k | ERJ-2RKF1003X | built in | simulated |
| U4 | TPS25200 | TPS25200DRVR | `TPS25200_TRANS` from `ti/tps25200_trans.lib` (PSpice) | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `thermal-adapter.kicad_sch` and 6 sheet files |
| Schematic checksum (SHA-256, all sheets) | `16fca1c372a010a3…` |
| Schematic commit | `f8e07bdc6eec`, plus uncommitted changes |
| Sidecar | `thermal-adapter.spice.toml` |
| Models checksum | `df2a3a3119647d02…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-22 13:56 UTC |
| Command | `kicad-spice run thermal-adapter.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).

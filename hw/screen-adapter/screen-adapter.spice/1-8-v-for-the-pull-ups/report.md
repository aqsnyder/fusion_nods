# 1.8 V for the pull-ups: circuit simulation

**✓ 1 analysis run; all 2 limits met**

5 parts of `screen-adapter.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| The kit switched on | final value at `+1V8` | 1.83 V | 1.71 to 1.89 | same | ✓ |
| The kit switched on | highest at `+1V8` | 1.84 V | at most 1.89 | same | ✓ |

Nothing has moved since the record of 2026-12-24 10:57 UTC (the schematic changed since).

## The kit switched on

A transient run from 0 to 10 ms.

![The kit switched on: the waveform at each probe, with the window the measures look at](the-kit-switched-on.png)

*The kit switched on: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| final value at `+1V8` | 1.83 V | 1.71 to 1.89 | ✓ |
| highest at `+1V8` | 1.84 V | at most 1.89 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 5 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+3V3` = PWL(0 0 1m 0 2m 3.3), `POD_SDA` = 0, `POD_SCL` = 0 |
| Nets shared with parts outside, left open | none |
| Values changed | C3 = 0.8u, C4 = 0.8u |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C3 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C4 | 1u | GRM155Z71A105KE01D | built in | simulated |
| R6 | 2k2 | ERJ-2RKF2201X | built in | simulated |
| R7 | 2k2 | ERJ-2RKF2201X | built in | simulated |
| U2 | TLV75518 | TLV75518PDBVR | `TLV75518P_TRANS` from `ti/TLV75518P_TRANS.lib` (PSpice) | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `screen-adapter.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `8485f72d0226c8ef…` |
| Schematic commit | `3b6f728d47ad`, plus uncommitted changes |
| Sidecar | `screen-adapter.spice.toml` |
| Models checksum | `81c77bc381c221dc…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-25 20:58 UTC |
| Command | `kicad-spice run screen-adapter.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).

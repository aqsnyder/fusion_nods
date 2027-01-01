# A spark on the battery socket: circuit simulation

**✓ 1 analysis run; all 5 limits met**

Placeholder models: D1 (SMF9.0A): clamp from its data sheet: 10.5 V at 1 mA, 15.4 V at 13 A; U23 (TPD2E2U06DRLR): clamp from its data sheet: 9.7 V at 1 A, 12.4 V at 5 A, 0.5 ohm above; the other way 1.9 V at 1 A, 4 V at 5 A, 0.25 ohm above. Results that depend on these parts are estimates until the maker's models replace them.

5 parts of `main-board.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| 8 kV | highest at `GAUGE_SCL` | 245 mV | at most 0.67 | -0.1 % | ✓ |
| 8 kV | lowest at `GAUGE_SDA` | -101 mV | at least -0.67 | same | ✓ |
| 8 kV | highest at `GAUGE_SCL` from 1.7e-07 s | 90.1 mV | at most 0.1 | same | ✓ |
| 8 kV | highest at `U23.1` | 420 mV | at most 3 | +38.5 % | ✓ |
| 8 kV | highest at `VBAT` from 4e-08 s | 14.2 V | at most 22 | +5.4 % | ✓ |

3 results moved since the record of 2027-01-01 03:55 UTC (the sidecar and the models changed since).

## 8 kV

A transient run from 0 to 400 ns.

![8 kV: the waveform at each probe, with the window the measures look at](8-kv.png)

*8 kV: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `GAUGE_SCL` | 245 mV | at most 0.67 | ✓ |
| lowest at `GAUGE_SDA` | -101 mV | at least -0.67 | ✓ |
| highest at `GAUGE_SCL` from 1.7e-07 s | 90.1 mV | at most 0.1 | ✓ |
| highest at `U23.1` | 420 mV | at most 3 | ✓ |
| highest at `VBAT` from 4e-08 s | 14.2 V | at most 22 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 5 |
| Left out | none |
| Sheets | – |
| Nets held by sources | none |
| Nets shared with parts outside, left open | `BAT_SCL`, `BAT_SDA`, `GAUGE_SCL`, `GAUGE_SDA`, `VBAT` |
| Values changed | C3 = 0.5u |
| Layout parasitics in series with | `U23.4`, `D1.1`, `D1.2`, `C3.1` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C3 | 1u 25V | C0603C105K3RACTU | built in | simulated |
| D1 | SMF9.0A | SMF9.0A | `SMF9` from `inline`; PLACEHOLDER: clamp from its data sheet: 10.5 V at 1 mA, 15.4 V at 13 A | simulated |
| R127 | 100R | ERJ-2RKF1000X | built in | simulated |
| R128 | 100R | ERJ-2RKF1000X | built in | simulated |
| U23 | TPD2E2U06 | TPD2E2U06DRLR | `TPD2E2U06` from `inline`; PLACEHOLDER: clamp from its data sheet: 9.7 V at 1 A, 12.4 V at 5 A, 0.5 ohm above; the other way 1.9 V at 1 A, 4 V at 5 A, 0.25 ohm above | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `main-board.kicad_sch` and 14 sheet files |
| Schematic checksum (SHA-256, all sheets) | `1427c11e442a9abe…` |
| Schematic commit | `3fc1c263e6dd` |
| Sidecar | `main-board.spice.toml` |
| Models checksum | `c872a77ce800801f…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2027-01-01 03:56 UTC |
| Command | `kicad-spice run main-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

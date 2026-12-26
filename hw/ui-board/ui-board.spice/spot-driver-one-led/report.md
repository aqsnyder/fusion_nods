# Spot driver: one LED: circuit simulation

**✓ 1 analysis run; all 4 limits met**

Placeholder models: J2 (78171-5006): the LEDs on the cable, fitted to 1.55 V typical and 1.85 V at most at 1 A. The shape of the curve is a guess; U2 (TPS92200D1DDCR): TI has none: made from data sheet SLVSER4B. The speed of its error amplifier and what it does with it while DIM is low are guesses. Results that depend on these parts are estimates until the maker's models replace them.

8 parts of `ui-board.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Start and stop, full pack 8.4 V | mean at `U2.1` from 0.0012 s to 0.0015 s | 99 mV | 0.096 to 0.102 | same | ✓ |
| Start and stop, full pack 8.4 V | peak to peak at `U2.1` from 0.0012 s to 0.0015 s | 6.77 mV | at most 0.02 | same | ✓ |
| Start and stop, full pack 8.4 V | highest at `U2.1` | 101 mV | at most 0.14 | same | ✓ |
| Start and stop, full pack 8.4 V | highest at `U2.1` from 0.0016 s to 0.002 s | 794 µV | at most 0.005 | same | ✓ |

Nothing has moved since the record of 2026-12-25 20:58 UTC (the schematic changed since).

## Start and stop, full pack 8.4 V

A transient run from 0 to 2 ms.

![Start and stop, full pack 8.4 V: the waveform at each probe, with the window the measures look at](start-and-stop-full-pack-8-4-v.png)

*Start and stop, full pack 8.4 V: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| mean at `U2.1` from 0.0012 s to 0.0015 s | 99 mV | 0.096 to 0.102 | ✓ |
| peak to peak at `U2.1` from 0.0012 s to 0.0015 s | 6.77 mV | at most 0.02 | ✓ |
| highest at `U2.1` | 101 mV | at most 0.14 | ✓ |
| highest at `U2.1` from 0.0016 s to 0.002 s | 794 µV | at most 0.005 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 8 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+BATT` = 8.4, `/Illuminator drivers/SPOT_DIM` = PULSE(0 1.25 20u 100n 100n 1.5m 10m) |
| Nets shared with parts outside, left open | `/Illuminator drivers/FLOOD_LED_A`, `/Illuminator drivers/FLOOD_LED_K`, `LED_TEMP` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C33 | 10u 25V | GRM188R61E106MA73D | built in | simulated |
| C34 | 100n 50V | CC0402KRX7R9BB104 | built in | simulated |
| C35 | 100n 50V | CC0402KRX7R9BB104 | built in | simulated |
| C36 | 10u 25V | GRM188R61E106MA73D | built in | simulated |
| J2 | LEDS | 78171-5006 | `LIGHTS` from `inline`; PLACEHOLDER: the LEDs on the cable, fitted to 1.55 V typical and 1.85 V at most at 1 A. The shape of the curve is a guess | simulated |
| L2 | 2u2 | DFE252012F-2R2M=P2 | inductor (henry 2.2e-06, ohm 0.082) | simulated |
| R35 | 0R11 | ERJ-3BSFR11V | built in | simulated |
| U2 | TPS92200D1 | TPS92200D1DDCR | `TPS92200D1` from `tps92200d1.lib`; PLACEHOLDER: TI has none: made from data sheet SLVSER4B. The speed of its error amplifier and what it does with it while DIM is low are guesses | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `ui-board.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `79d1343fbb801302…` |
| Schematic commit | `a67b08b26c3e`, plus uncommitted changes |
| Sidecar | `ui-board.spice.toml` |
| Models checksum | `5963232e19acc9e1…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-26 01:37 UTC |
| Command | `kicad-spice run ui-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

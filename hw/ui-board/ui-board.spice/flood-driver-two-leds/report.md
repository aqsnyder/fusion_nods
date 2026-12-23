# Flood driver: two LEDs: circuit simulation

**✓ 3 analyses run; all 8 limits met**

Placeholder models: J2 (78171-5006): the LEDs on the cable, fitted to 1.55 V typical and 1.85 V at most at 1 A. The shape of the curve is a guess; U1 (TPS92200D1DDCR): TI has none: made from data sheet SLVSER4B. The speed of its error amplifier and what it does with it while DIM is low are guesses. Results that depend on these parts are estimates until the maker's models replace them.

8 parts of `ui-board.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Start and stop, 7.4 V, typical LEDs | mean at `U1.1` from 0.0012 s to 0.0015 s | 99 mV | 0.096 to 0.102 | same | ✓ |
| Start and stop, 7.4 V, typical LEDs | peak to peak at `U1.1` from 0.0012 s to 0.0015 s | 1.96 mV | at most 0.02 | same | ✓ |
| Start and stop, 7.4 V, typical LEDs | highest at `U1.1` | 99.9 mV | at most 0.14 | same | ✓ |
| Start and stop, 7.4 V, typical LEDs | highest at `U1.1` from 0.0016 s to 0.002 s | 1.64 mV | at most 0.005 | same | ✓ |
| Empty pack 6.0 V, highest LED voltage | mean at `U1.1` from 0.0012 s to 0.0015 s | 99 mV | 0.096 to 0.102 | same | ✓ |
| Empty pack 6.0 V, highest LED voltage | highest at `U1.1` | 99.7 mV | at most 0.14 | same | ✓ |
| Full pack 8.4 V, typical LEDs | mean at `U1.1` from 0.0012 s to 0.0015 s | 99 mV | 0.096 to 0.102 | same | ✓ |
| Full pack 8.4 V, typical LEDs | highest at `U1.1` | 100 mV | at most 0.14 | same | ✓ |

Nothing has moved since the record of 2026-12-22 12:43 UTC (the schematic changed since).

## Start and stop, 7.4 V, typical LEDs

A transient run from 0 to 2 ms.

![Start and stop, 7.4 V, typical LEDs: the waveform at each probe, with the window the measures look at](start-and-stop-7-4-v-typical-leds.png)

*Start and stop, 7.4 V, typical LEDs: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| mean at `U1.1` from 0.0012 s to 0.0015 s | 99 mV | 0.096 to 0.102 | ✓ |
| peak to peak at `U1.1` from 0.0012 s to 0.0015 s | 1.96 mV | at most 0.02 | ✓ |
| highest at `U1.1` | 99.9 mV | at most 0.14 | ✓ |
| highest at `U1.1` from 0.0016 s to 0.002 s | 1.64 mV | at most 0.005 | ✓ |

## Empty pack 6.0 V, highest LED voltage

A transient run from 0 to 1.5 ms. Parameters: `vf_more` = 0.3. Sources for this run: `+BATT` = 6.0.

![Empty pack 6.0 V, highest LED voltage: the waveform at each probe, with the window the measures look at](empty-pack-6-0-v-highest-led-voltage.png)

*Empty pack 6.0 V, highest LED voltage: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| mean at `U1.1` from 0.0012 s to 0.0015 s | 99 mV | 0.096 to 0.102 | ✓ |
| highest at `U1.1` | 99.7 mV | at most 0.14 | ✓ |

## Full pack 8.4 V, typical LEDs

A transient run from 0 to 1.5 ms. Sources for this run: `+BATT` = 8.4.

![Full pack 8.4 V, typical LEDs: the waveform at each probe, with the window the measures look at](full-pack-8-4-v-typical-leds.png)

*Full pack 8.4 V, typical LEDs: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| mean at `U1.1` from 0.0012 s to 0.0015 s | 99 mV | 0.096 to 0.102 | ✓ |
| highest at `U1.1` | 100 mV | at most 0.14 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 8 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+BATT` = 7.4, `/Illuminator drivers/FLOOD_DIM` = PULSE(0 1.25 20u 100n 100n 1.5m 10m) |
| Nets shared with parts outside, left open | `/Illuminator drivers/SPOT_LED_A`, `/Illuminator drivers/SPOT_LED_K`, `LED_TEMP` |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C23 | 10u 25V | GRM188R61E106MA73D | built in | simulated |
| C24 | 100n 50V | CC0402KRX7R9BB104 | built in | simulated |
| C25 | 100n 50V | CC0402KRX7R9BB104 | built in | simulated |
| C26 | 10u 25V | GRM188R61E106MA73D | built in | simulated |
| J2 | LEDS | 78171-5006 | `LIGHTS` from `inline`; PLACEHOLDER: the LEDs on the cable, fitted to 1.55 V typical and 1.85 V at most at 1 A. The shape of the curve is a guess | simulated |
| L1 | 4u7 | DFE252012F-4R7M=P2 | inductor (henry 4.7e-06, ohm 0.19) | simulated |
| R25 | 0R11 | ERJ-3BSFR11V | built in | simulated |
| U1 | TPS92200D1 | TPS92200D1DDCR | `TPS92200D1` from `tps92200d1.lib`; PLACEHOLDER: TI has none: made from data sheet SLVSER4B. The speed of its error amplifier and what it does with it while DIM is low are guesses | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `ui-board.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `438bca4d57d223b3…` |
| Schematic commit | `bcab241ebb16`, plus uncommitted changes |
| Sidecar | `ui-board.spice.toml` |
| Models checksum | `d457318761c049f6…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-23 09:48 UTC |
| Command | `kicad-spice run ui-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool.

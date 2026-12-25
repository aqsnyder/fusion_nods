# Output limiter: circuit simulation

**✓ 2 analyses run; all 8 limits met**

Placeholder models: J2 (78171-5006): the head unit: 0.1 ohm of cable, 200 uF, a resistor load, and a second load from ton to toff. Results that depend on these parts are estimates until the maker's models replace them.

8 parts of `battery-board.kicad_sch` simulated in ngspice 44.2. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Start and overload | highest at `J2.5` from start s to 0.019 s | 1.77 V | at most 2.4 | same | ✓ |
| Start and overload | lowest at `+VOUT` from 0.015 s to 0.0195 s | 7.37 V | at least 7.2 | same | ✓ |
| Start and overload | mean at `J2.5` from 0.022 s to 0.0235 s | 2.22 V | 1.9 to 2.5 | same | ✓ |
| Start and overload | final value at `+VOUT` | 7.37 V | at least 7.2 | same | ✓ |
| Undervoltage | highest at `+VOUT` from start s to 0.015 s | 10.6 pV | at most 0.3 | same | ✓ |
| Undervoltage | lowest at `+VOUT` from 0.035 s to 0.04 s | 6.18 V | at least 6.0 | same | ✓ |
| Undervoltage | lowest at `+VOUT` from 0.05 s to 0.06 s | 5.63 V | at least 5.5 | same | ✓ |
| Undervoltage | highest at `+VOUT` from 0.085 s | 117 nV | at most 0.3 | same | ✓ |

Nothing has moved since the record of 2026-12-25 08:22 UTC (the schematic changed since).

## Start and overload

A transient run from 0 to 35 ms.

![Start and overload: the waveform at each probe, with the window the measures look at](start-and-overload.png)

*Start and overload: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `J2.5` from start s to 0.019 s | 1.77 V | at most 2.4 | ✓ |
| lowest at `+VOUT` from 0.015 s to 0.0195 s | 7.37 V | at least 7.2 | ✓ |
| mean at `J2.5` from 0.022 s to 0.0235 s | 2.22 V | 1.9 to 2.5 | ✓ |
| final value at `+VOUT` | 7.37 V | at least 7.2 | ✓ |

## Undervoltage

A transient run from 0 to 100 ms. Parameters: `ton` = 1, `toff` = 2. Sources for this run: `+SYS` = PWL(0 0 1m 5.4 15m 5.4 16m 6.2 40m 6.2 41m 5.65 60m 5.65 61m 5.0 100m 5.0).

![Undervoltage: the waveform at each probe, with the window the measures look at](undervoltage.png)

*Undervoltage: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `+VOUT` from start s to 0.015 s | 10.6 pV | at most 0.3 | ✓ |
| lowest at `+VOUT` from 0.035 s to 0.04 s | 6.18 V | at least 6.0 | ✓ |
| lowest at `+VOUT` from 0.05 s to 0.06 s | 5.63 V | at least 5.5 | ✓ |
| highest at `+VOUT` from 0.085 s | 117 nV | at most 0.3 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 8 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+SYS` = PULSE(0 7.4 1m 0.5m 0.5m 1 2) |
| Nets shared with parts outside, left open | `+VOUT`, `/Charger and output/HEAD_SCL`, `/Charger and output/HEAD_SDA` |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C11 | 1u 25V | C0603C105K3RACTU | built in | simulated |
| C12 | 10n | GRM155R71E103KA01D | built in | simulated |
| C13 | 1u 25V | C0603C105K3RACTU | built in | simulated |
| J2 | HEAD UNIT | 78171-5006 | `HEADUNIT` from `inline`; PLACEHOLDER: the head unit: 0.1 ohm of cable, 200 uF, a resistor load, and a second load from ton to toff | simulated |
| R8 | 383k | ERJ-2RKF3833X | built in | simulated |
| R9 | 100k | ERJ-2RKF1003X | built in | simulated |
| R10 | 909R | ERJ-2RKF9090X | built in | simulated |
| U3 | TPS259571 | TPS259571DSGR | `TPS259571_TRANS` from `ti/TPS259571_TRANS.LIB` (PSpice) | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `battery-board.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `93d529d42119b653…` |
| Schematic commit | `3b6f728d47ad`, plus uncommitted changes |
| Sidecar | `battery-board.spice.toml` |
| Models checksum | `9c65d12f6d5348e0…` |
| Simulator | ngspice 44.2 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-25 20:57 UTC |
| Command | `kicad-spice run battery-board.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).

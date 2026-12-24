# Core switch: circuit simulation

**✓ 1 analysis run; all 7 limits met**

Placeholder models: D1 (150060GS75000): a green LED, about 3.0 V at 5 mA; FB1 (BLM18KG121TN1D): the bead as 0.3 uH beside 120 ohm, with 30 mohm in series. The inductance is estimated from its curve; J1 (DF40HC(4.0)-80DS-0.4V(51)): the thermal core: a constant current above 2 V, and a step on top of it. FLIR gives no input capacitance. Results that depend on these parts are estimates until the maker's models replace them.

29 parts of `thermal-adapter.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| On, a load step, off | highest at `+3V3_BOSON` from start s to 0.00115 s | 74.9 mV | at most 0.33 | same | ✓ |
| On, a load step, off | lowest at `+3V3_BOSON` from 0.0021 s to 0.0099 s | 3.25 V | at least 3.14 | same | ✓ |
| On, a load step, off | highest at `+3V3_BOSON` | 3.31 V | at most 3.46 | same | ✓ |
| On, a load step, off | lowest at `+1V8` from 0.0021 s to 0.0099 s | 1.83 V | at least 1.71 | same | ✓ |
| On, a load step, off | highest at `+1V8` | 1.91 V | at most 1.98 | same | ✓ |
| On, a load step, off | final value at `+3V3_BOSON` | 4.61 µV | at most 0.3 | same | ✓ |
| On, a load step, off | final value at `+1V8` | 1.37 nV | at most 0.3 | same | ✓ |

Nothing has moved since the record of 2026-12-23 09:39 UTC (the schematic changed since).

## On, a load step, off

A transient run from 0 to 20 ms.

![On, a load step, off: the waveform at each probe, with the window the measures look at](on-a-load-step-off.png)

*On, a load step, off: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `+3V3_BOSON` from start s to 0.00115 s | 74.9 mV | at most 0.33 | ✓ |
| lowest at `+3V3_BOSON` from 0.0021 s to 0.0099 s | 3.25 V | at least 3.14 | ✓ |
| highest at `+3V3_BOSON` | 3.31 V | at most 3.46 | ✓ |
| lowest at `+1V8` from 0.0021 s to 0.0099 s | 1.83 V | at least 1.71 | ✓ |
| highest at `+1V8` | 1.91 V | at most 1.98 | ✓ |
| final value at `+3V3_BOSON` | 4.61 µV | at most 0.3 | ✓ |
| final value at `+1V8` | 1.37 nV | at most 0.3 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 29 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+3V3` = 3.32, `CORE_EN` = PULSE(0 3 1m 1u 1u 9m 100m) |
| Nets shared with parts outside, left open | `+1V8`, `+3V3_CORE`, `/Boson core/BOSON_GPIO2`, `BOSON_EXT_SYNC`, `BOSON_RESET_N`, `BOSON_UART_SIN`, `BOSON_UART_SOUT`, `CMOS_D0`, `CMOS_D1`, `CMOS_D10`, `CMOS_D11`, `CMOS_D12`, `CMOS_D13`, `CMOS_D14`, `CMOS_D15`, `CMOS_D2`, `CMOS_D3`, `CMOS_D4`, `CMOS_D5`, `CMOS_D6`, `CMOS_D7`, `CMOS_D8`, `CMOS_D9`, `CMOS_HSYNC`, `CMOS_PCLK`, `CMOS_VALID`, `CMOS_VSYNC`, `Net-(J1A-USB_VBUS)`, `Net-(JP3-B)`, `USB_D_N`, `USB_D_P` |
| Values changed | C9 = 0.7u, C11 = 15u, C12 = 6u, C13 = 0.7u, C14 = 0.8u, C15 = 6u, C16 = 0.7u |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C9 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C10 | 220p | GRM1555C1H221JA01D | built in | simulated |
| C11 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C12 | 10u | GRM188C81C106MA73D | built in | simulated |
| C13 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C14 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C15 | 10u | GRM188C81C106MA73D | built in | simulated |
| C16 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C17 | 100n | GRM155R71C104KA88D | built in | simulated |
| C18 | 100n | GRM155R71C104KA88D | built in | simulated |
| C19 | 100n | GRM155R71C104KA88D | built in | simulated |
| C20 | 100n | GRM155R71C104KA88D | built in | simulated |
| C24 | 100n | GRM155R71C104KA88D | built in | simulated |
| C25 | 100n | GRM155R71C104KA88D | built in | simulated |
| C26 | 100n | GRM155R71C104KA88D | built in | simulated |
| C27 | 100n | GRM155R71C104KA88D | built in | simulated |
| C28 | 100n | GRM155R71C104KA88D | built in | simulated |
| C29 | 100n | GRM155R71C104KA88D | built in | simulated |
| C30 | 100n | GRM155R71C104KA88D | built in | simulated |
| D1 | green | 150060GS75000 | `LEDG` from `inline`; PLACEHOLDER: a green LED, about 3.0 V at 5 mA | simulated |
| FB1 | 120R 3A | BLM18KG121TN1D | `BEAD` from `inline`; PLACEHOLDER: the bead as 0.3 uH beside 120 ohm, with 30 mohm in series. The inductance is estimated from its curve | simulated |
| J1 | Boson / Boson+ | DF40HC(4.0)-80DS-0.4V(51) | `BOSON` from `inline`; PLACEHOLDER: the thermal core: a constant current above 2 V, and a step on top of it. FLIR gives no input capacitance | simulated |
| JP4 | cut to measure | – | short | simulated |
| JP5 | cut: LED off | – | short | simulated |
| R12 | 1k | ERJ-2RKF1001X | built in | simulated |
| R13 | 1k | ERJ-2RKF1001X | built in | simulated |
| R24 | 0R | ERJ-2GE0R00X | built in | simulated |
| U2 | TPS22918 | TPS22918DBVR | `TPS22918_TRANS` from `ti/TPS22918_TRANS.LIB` (PSpice) | simulated |
| U3 | TLV75518 | TLV75518PDBVR | `TLV75518P_TRANS` from `ti/TLV75518P_TRANS.lib` (PSpice) | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `thermal-adapter.kicad_sch` and 6 sheet files |
| Schematic checksum (SHA-256, all sheets) | `554a2201bd90a48e…` |
| Schematic commit | `b60011d9838d`, plus uncommitted changes |
| Sidecar | `thermal-adapter.spice.toml` |
| Models checksum | `e33266b804cc9aa4…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-24 08:46 UTC |
| Command | `kicad-spice run thermal-adapter.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).

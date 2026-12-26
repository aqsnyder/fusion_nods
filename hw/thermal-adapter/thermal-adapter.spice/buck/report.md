# Buck: circuit simulation

**✓ 1 analysis run; all 4 limits met**

Placeholder models: FB1 (BLM18KG121TN1D): the bead as 0.3 uH beside 120 ohm, with 30 mohm in series. The inductance is estimated from its curve; J1 (DF40HC(4.0)-80DS-0.4V(51)): the thermal core: a constant current above 2 V, and a step on top of it. FLIR gives no input capacitance. Results that depend on these parts are estimates until the maker's models replace them.

21 parts of `thermal-adapter.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| Ripple and load step | peak to peak at `+3V3_BOSON` from 3.5e-05 s to 4.9e-05 s | 824 µV | at most 0.06 | same | ✓ |
| Ripple and load step | peak to peak at `+3V3_BOSON` from 8.5e-05 s | 1.59 mV | at most 0.06 | same | ✓ |
| Ripple and load step | lowest at `+3V3_BOSON` from 3e-05 s | 3.27 V | at least 3.17 | same | ✓ |
| Ripple and load step | highest at `+3V3_BOSON` | 3.36 V | at most 3.46 | same | ✓ |

Nothing has moved since the record of 2026-12-25 20:57 UTC (the schematic changed since).

## Ripple and load step

A transient run from 0 to 100 µs.

![Ripple and load step: the waveform at each probe, with the window the measures look at](ripple-and-load-step.png)

*Ripple and load step: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| peak to peak at `+3V3_BOSON` from 3.5e-05 s to 4.9e-05 s | 824 µV | at most 0.06 | ✓ |
| peak to peak at `+3V3_BOSON` from 8.5e-05 s | 1.59 mV | at most 0.06 | ✓ |
| lowest at `+3V3_BOSON` from 3e-05 s | 3.27 V | at least 3.17 | ✓ |
| highest at `+3V3_BOSON` | 3.36 V | at most 3.46 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 21 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `+5V` = 5.0 |
| Nets shared with parts outside, left open | `+3V3`, `+3V3_CORE`, `/Boson core/BOSON_GPIO2`, `BOSON_EXT_SYNC`, `BOSON_RESET_N`, `BOSON_UART_SIN`, `BOSON_UART_SOUT`, `CMOS_D0`, `CMOS_D1`, `CMOS_D10`, `CMOS_D11`, `CMOS_D12`, `CMOS_D13`, `CMOS_D14`, `CMOS_D15`, `CMOS_D2`, `CMOS_D3`, `CMOS_D4`, `CMOS_D5`, `CMOS_D6`, `CMOS_D7`, `CMOS_D8`, `CMOS_D9`, `CMOS_HSYNC`, `CMOS_PCLK`, `CMOS_VALID`, `CMOS_VSYNC`, `CORE_EN`, `Net-(J1A-USB_VBUS)`, `Net-(JP3-B)`, `USB_D_N`, `USB_D_P` |
| Values changed | C3 = 4u, C4 = 4u, C5 = 10u, C7 = 15u, C8 = 15u, C9 = 0.7u, C11 = 15u, C12 = 6u, C13 = 0.7u, C15 = 6u, C16 = 0.7u |
| Layout parasitics in series with | `C7.2`, `C8.2` |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C3 | 10u | GRM188C81C106MA73D | built in | simulated |
| C4 | 10u | GRM188C81C106MA73D | built in | simulated |
| C5 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C6 | 1n | GRM1555C1H102JA01D | built in | simulated |
| C7 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C8 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C9 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C11 | 22u | GRM21BC81C226ME44L | built in | simulated |
| C12 | 10u | GRM188C81C106MA73D | built in | simulated |
| C13 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C15 | 10u | GRM188C81C106MA73D | built in | simulated |
| C16 | 1u | GRM155Z71A105KE01D | built in | simulated |
| C17 | 100n | GRM155R71C104KA88D | built in | simulated |
| C18 | 100n | GRM155R71C104KA88D | built in | simulated |
| FB1 | 120R 3A | BLM18KG121TN1D | `BEAD` from `inline`; PLACEHOLDER: the bead as 0.3 uH beside 120 ohm, with 30 mohm in series. The inductance is estimated from its curve | simulated |
| J1 | Boson / Boson+ | DF40HC(4.0)-80DS-0.4V(51) | `BOSON` from `inline`; PLACEHOLDER: the thermal core: a constant current above 2 V, and a step on top of it. FLIR gives no input capacitance | simulated |
| JP4 | cut to measure | – | short | simulated |
| L1 | 470n | DFE201610E-R47M=P2 | built in | simulated |
| R7 | 49k9 0.1% | RG1005P-4992-B-T5 | built in | simulated |
| R8 | 10k7 0.1% | ERA-2AEB1072X | built in | simulated |
| U1 | TPS62826A | TPS62826ADMQR | `TPS62826A_TRANS` from `ti/TPS62826A_TRANS.lib` (PSpice) | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `thermal-adapter.kicad_sch` and 6 sheet files |
| Schematic checksum (SHA-256, all sheets) | `f510c29e0e8a4358…` |
| Schematic commit | `9dec3443f7b1`, plus uncommitted changes |
| Sidecar | `thermal-adapter.spice.toml` |
| Models checksum | `91f6bd16b5979e1d…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-26 08:44 UTC |
| Command | `kicad-spice run thermal-adapter.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).

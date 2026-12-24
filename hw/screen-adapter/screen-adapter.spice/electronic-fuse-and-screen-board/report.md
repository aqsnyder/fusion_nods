# Electronic fuse and screen board: circuit simulation

**✓ 3 analyses run; all 8 limits met**

Placeholder models: D1 (150060GS75000): a green LED, about 3.0 V at 2 mA; J2 (20682-030E-02): the screen board: its store of 440 uF behind 0.1 ohm, and a constant current while it runs. Results that depend on these parts are estimates until the maker's models replace them.

12 parts of `screen-adapter.kicad_sch` simulated in ngspice 42. Each analysis is one ngspice run, with its deck in `inputs/`. The table at the end says which model each part took and why any part was left out.

![The schematic sheets the circuit was cut from, plotted by kicad-cli](schematic.png)

*The schematic sheets the circuit was cut from, plotted by kicad-cli*

## Results at a glance

| Analysis | Measure | Result | Limit | Since the last record |  |
|---|---|---|---|---|---|
| On, a white picture, off | lowest at `VIN` from 0.001 s to 0.014 s | 5.21 V | at least 5.14 | same | ✓ |
| On, a white picture, off | lowest at `VPOD` from 0.012 s to 0.0249 s | 5.2 V | at least 5.15 | same | ✓ |
| On, a white picture, off | highest at `VPOD` | 5.3 V | at most 5.5 | same | ✓ |
| On, a white picture, off | final value at `VPOD` | 3.53 V | at most 4.3 | same | ✓ |
| 12 V by mistake | highest at `VPOD` | 5.36 V | at most 5.8 | same | ✓ |
| 12 V by mistake | final value at `VPOD` | 3.62 V | at most 4.3 | same | ✓ |
| Short circuit in the cable | lowest at `VIN` from 0.025 s | 5.13 V | at least 5.05 | same | ✓ |
| Short circuit in the cable | final value at `VPOD` | -112 fV | at most 0.5 | same | ✓ |

Nothing has moved since the record of 2026-12-24 09:58 UTC (the schematic changed since).

## On, a white picture, off

A transient run from 0 to 40 ms.

![On, a white picture, off: the waveform at each probe, with the window the measures look at](on-a-white-picture-off.png)

*On, a white picture, off: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| lowest at `VIN` from 0.001 s to 0.014 s | 5.21 V | at least 5.14 | ✓ |
| lowest at `VPOD` from 0.012 s to 0.0249 s | 5.2 V | at least 5.15 | ✓ |
| highest at `VPOD` | 5.3 V | at most 5.5 | ✓ |
| final value at `VPOD` | 3.53 V | at most 4.3 | ✓ |

## 12 V by mistake

A transient run from 0 to 30 ms. Sources for this run: `/Screen supply/VEXT` = PWL(0 5.3 20m 5.3 20.2m 12).

![12 V by mistake: the waveform at each probe, with the window the measures look at](12-v-by-mistake.png)

*12 V by mistake: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| highest at `VPOD` | 5.36 V | at most 5.8 | ✓ |
| final value at `VPOD` | 3.62 V | at most 4.3 | ✓ |

## Short circuit in the cable

A transient run from 0 to 30 ms. Parameters: `tshort` = 20m.

![Short circuit in the cable: the waveform at each probe, with the window the measures look at](short-circuit-in-the-cable.png)

*Short circuit in the cable: the waveform at each probe, with the window the measures look at*

| Measure | Result | Limit |  |
|---|---|---|---|
| lowest at `VIN` from 0.025 s | 5.13 V | at least 5.05 | ✓ |
| final value at `VPOD` | -112 fV | at most 0.5 | ✓ |

## The circuit

|  |  |
|---|---|
| Parts simulated | 12 |
| Left out | none |
| Sheets | – |
| Nets held by sources | `/Screen supply/VEXT` = 5.3, `SCREEN_ON` = PULSE(0 3 1m 1u 1u 24m 200m) |
| Nets shared with parts outside, left open | `+5V_KIT`, `DSI_A_CLK_N`, `DSI_A_CLK_P`, `DSI_A_D0_N`, `DSI_A_D0_P`, `DSI_A_D1_N`, `DSI_A_D1_P`, `DSI_A_D2_N`, `DSI_A_D2_P`, `DSI_A_D3_N`, `DSI_A_D3_P`, `DSI_B_CLK_N`, `DSI_B_CLK_P`, `DSI_B_D0_N`, `DSI_B_D0_P`, `DSI_B_D1_N`, `DSI_B_D1_P`, `DSI_B_D2_N`, `DSI_B_D2_P`, `DSI_B_D3_N`, `DSI_B_D3_P`, `POD_EN`, `POD_RST_N`, `POD_SCL`, `POD_SDA` |
| Values changed | C1 = 0.7u, C2 = 4u |
| Layout parasitics in series with | `JP1.1` |
| ngspice mode | `ngbehavior=psa`, for vendor models written for PSpice |

| Part | Value | Part number | Model | In the run |
|---|---|---|---|---|
| C1 | 1u 25V | C0603C105K3RACTU | built in | simulated |
| C2 | 10u | GRM188C81C106MA73D | built in | simulated |
| D1 | green | 150060GS75000 | `LEDG` from `inline`; PLACEHOLDER: a green LED, about 3.0 V at 2 mA | simulated |
| J2 | SCREEN CABLE | 20682-030E-02 | `SCREENBOARD` from `inline`; PLACEHOLDER: the screen board: its store of 440 uF behind 0.1 ohm, and a constant current while it runs | simulated |
| J3 | BENCH SUPPLY | 61300311121 | short | simulated |
| JP1 | EXT / KIT | 61300311121 | short | simulated |
| JP3 | cut: LED off | – | short | simulated |
| R1 | 56k | ERJ-2RKF5602X | built in | simulated |
| R2 | 100k | ERJ-2RKF1003X | built in | simulated |
| R4 | 100k | ERJ-2RKF1003X | built in | simulated |
| R5 | 1k | ERJ-2RKF1001X | built in | simulated |
| U1 | TPS25200 | TPS25200DRVR | `TPS25200_TRANS` from `ti/tps25200_trans.lib` (PSpice) | simulated |

## Where this came from

|  |  |
|---|---|
| Schematic | `screen-adapter.kicad_sch` and 5 sheet files |
| Schematic checksum (SHA-256, all sheets) | `124e0b3d321b852b…` |
| Schematic commit | `d5cd6ae85276`, plus uncommitted changes |
| Sidecar | `screen-adapter.spice.toml` |
| Models checksum | `b94cfbb47e6bf939…` |
| Simulator | ngspice 42 |
| Netlist from | kicad-cli 10.0.9 |
| Tool | kicad-spice 0.1.0.dev0 |
| Run at | 2026-12-24 10:05 UTC |
| Command | `kicad-spice run screen-adapter.kicad_sch` |

Each run's deck is in `inputs/`: run `ngspice -b <deck>.cir` inside `inputs/` to repeat it without this tool (the `.spiceinit` there sets the PSpice mode).

# Impedance: camera-flex

**✓ All 5 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| MIPI clock (pair) | 100 | 90.6 | -9.4 | 20.1 | 1.0 | 2.0 | ok |
| MIPI data 0 (pair) | 100 | 90.6 | -9.4 | 20.1 | 1.0 | 2.0 | ok |
| MIPI data 1 (pair) | 100 | 90.6 | -9.4 | 20.1 | 1.0 | 2.0 | ok |
| MIPI data 2 (pair) | 100 | 90.6 | -9.4 | 20.1 | 1.0 | 2.0 | ok |
| MIPI data 3 (pair) | 100 | 90.6 | -9.4 | 20.1 | 1.0 | 2.0 | ok |

## MIPI clock

![MIPI clock: where it runs, and the cross-section most of it has](line1_MIPI_clock.png)

*MIPI clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CLK_P`, `CLK_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 107 ps along the tracks |
| Length of each track | `CLK_P` 20.15 mm, `CLK_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.2 | – | 14.9 | 90.6 | -9.4 |
| 2 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.1 | – | 2.7 | 83.9 | -16.1 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.15 | – | 0.8 | 88.5 | -11.6 |
|  | 2 shorter |  |  |  |  | 0.7 | 85 to 86 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## MIPI data 0

![MIPI data 0: where it runs, and the cross-section most of it has](line2_MIPI_data_0.png)

*MIPI data 0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `D0_P`, `D0_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 107 ps along the tracks |
| Length of each track | `D0_P` 20.15 mm, `D0_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.2 | – | 14.9 | 90.6 | -9.4 |
| 2 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.1 | – | 2.7 | 83.9 | -16.1 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.15 | – | 0.8 | 88.5 | -11.6 |
|  | 2 shorter |  |  |  |  | 0.7 | 85 to 86 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## MIPI data 1

![MIPI data 1: where it runs, and the cross-section most of it has](line3_MIPI_data_1.png)

*MIPI data 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `D1_P`, `D1_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 107 ps along the tracks |
| Length of each track | `D1_P` 20.15 mm, `D1_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.2 | – | 14.9 | 90.6 | -9.4 |
| 2 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.1 | – | 2.7 | 83.9 | -16.1 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.15 | – | 0.8 | 88.5 | -11.6 |
|  | 2 shorter |  |  |  |  | 0.7 | 85 to 86 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## MIPI data 2

![MIPI data 2: where it runs, and the cross-section most of it has](line4_MIPI_data_2.png)

*MIPI data 2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `D2_P`, `D2_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 107 ps along the tracks |
| Length of each track | `D2_P` 20.15 mm, `D2_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.2 | – | 14.9 | 90.6 | -9.4 |
| 2 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.1 | – | 2.7 | 83.9 | -16.1 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.15 | – | 0.8 | 88.5 | -11.6 |
|  | 2 shorter |  |  |  |  | 0.7 | 85 to 86 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## MIPI data 3

![MIPI data 3: where it runs, and the cross-section most of it has](line5_MIPI_data_3.png)

*MIPI data 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `D3_P`, `D3_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 107 ps along the tracks |
| Length of each track | `D3_P` 20.15 mm, `D3_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.2 | – | 14.9 | 90.6 | -9.4 |
| 2 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.1 | – | 2.7 | 83.9 | -16.1 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.15 | – | 0.8 | 88.5 | -11.6 |
|  | 2 shorter |  |  |  |  | 0.7 | 85 to 86 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## Where this came from

|  |  |
|---|---|
| Board file | `camera-flex.kicad_pcb` |
| Board checksum (SHA-256) | `05b07dde121e2ff4a40eb3bf2e97bf50618da7bbc46f02be3a0e0341a53af67c` |
| Board commit | `3a731e3703757f8807afc8f12517e0d3bd2a677a`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `camera-flex.physics.toml` (SHA-256 `4e5337bda7766c89…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all camera-flex.kicad_pcb` |
| Run at | 2026-12-22 13:25:57 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

# Impedance: camera-flex

**✓ All 5 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| MIPI clock (pair) | 100 | 100.7 | +0.7 | 20.1 | 1.0 | 2.0 | ok |
| MIPI data 0 (pair) | 100 | 100.7 | +0.7 | 20.1 | 1.0 | 2.0 | ok |
| MIPI data 1 (pair) | 100 | 100.7 | +0.7 | 20.1 | 1.0 | 2.0 | ok |
| MIPI data 2 (pair) | 100 | 100.7 | +0.7 | 20.1 | 1.0 | 2.0 | ok |
| MIPI data 3 (pair) | 100 | 100.7 | +0.7 | 20.1 | 1.0 | 2.0 | ok |

Since the record of 2026-12-22 13:25 UTC (the board file has changed since):

- MIPI clock: 100.7 Ω, was 90.6
- MIPI data 0: 100.7 Ω, was 90.6
- MIPI data 1: 100.7 Ω, was 90.6
- MIPI data 2: 100.7 Ω, was 90.6
- MIPI data 3: 100.7 Ω, was 90.6

## MIPI clock

![MIPI clock: where it runs, and the cross-section most of it has](line1_MIPI_clock.png)

*MIPI clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CLK_P`, `CLK_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 109 ps along the tracks |
| Length of each track | `CLK_P` 20.15 mm, `CLK_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.2 | – | 14.9 | 100.7 | +0.7 |
| 2 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.1 | – | 2.7 | 91.0 | -9.0 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.15 | – | 0.8 | 97.5 | -2.5 |
|  | 2 shorter |  |  |  |  | 0.7 | 93 to 94 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## MIPI data 0

![MIPI data 0: where it runs, and the cross-section most of it has](line2_MIPI_data_0.png)

*MIPI data 0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `D0_P`, `D0_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 109 ps along the tracks |
| Length of each track | `D0_P` 20.15 mm, `D0_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.2 | – | 14.9 | 100.7 | +0.7 |
| 2 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.1 | – | 2.7 | 91.0 | -9.0 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.15 | – | 0.8 | 97.5 | -2.5 |
|  | 2 shorter |  |  |  |  | 0.7 | 93 to 94 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## MIPI data 1

![MIPI data 1: where it runs, and the cross-section most of it has](line3_MIPI_data_1.png)

*MIPI data 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `D1_P`, `D1_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 109 ps along the tracks |
| Length of each track | `D1_P` 20.15 mm, `D1_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.2 | – | 14.9 | 100.7 | +0.7 |
| 2 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.1 | – | 2.7 | 91.0 | -9.0 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.15 | – | 0.8 | 97.5 | -2.5 |
|  | 2 shorter |  |  |  |  | 0.7 | 93 to 94 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## MIPI data 2

![MIPI data 2: where it runs, and the cross-section most of it has](line4_MIPI_data_2.png)

*MIPI data 2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `D2_P`, `D2_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 109 ps along the tracks |
| Length of each track | `D2_P` 20.15 mm, `D2_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.2 | – | 14.9 | 100.7 | +0.7 |
| 2 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.1 | – | 2.7 | 91.0 | -9.0 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.15 | – | 0.8 | 97.5 | -2.5 |
|  | 2 shorter |  |  |  |  | 0.7 | 93 to 94 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## MIPI data 3

![MIPI data 3: where it runs, and the cross-section most of it has](line5_MIPI_data_3.png)

*MIPI data 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `D3_P`, `D3_N` |
| Target | 100 Ω differential, within 20 % |
| Off target | 1.0 mm of 20.1 mm; 2.0 mm are allowed |
| Delay | 109 ps along the tracks |
| Length of each track | `D3_P` 20.15 mm, `D3_N` 20.15 mm: 0.00 mm apart, 0.0 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.2 | – | 14.9 | 100.7 | +0.7 |
| 2 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.1 | – | 2.7 | 91.0 | -9.0 |
| 3 | F.Cu | none | 0.1 | 0.2 | – | 1.0 | no plane | – |
| 4 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.15 | – | 0.8 | 97.5 | -2.5 |
|  | 2 shorter |  |  |  |  | 0.7 | 93 to 94 |  |

1.0 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## Where this came from

|  |  |
|---|---|
| Board file | `camera-flex.kicad_pcb` |
| Board checksum (SHA-256) | `99f4d49c1281ee661aa3caa96adb415bab62b99fe5edf8fa89fb0fb4d62b4bf7` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `camera-flex.physics.toml` (SHA-256 `4e5337bda7766c89…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance camera-flex.kicad_pcb` |
| Run at | 2026-12-25 20:42:06 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

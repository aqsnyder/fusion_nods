# Impedance: sensor-board

**✓ All 5 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| Camera clock (pair) | 100 | 98.9 | -1.1 | 9.5 | 0.0 | 3.0 | ok |
| Camera lane 0 (pair) | 100 | 103.3 | +3.3 | 7.4 | 0.0 | 3.0 | ok |
| Camera lane 1 (pair) | 100 | 98.9 | -1.1 | 11.0 | 0.0 | 3.0 | ok |
| Camera lane 2 (pair) | 100 | 103.3 | +3.3 | 7.2 | 0.0 | 3.0 | ok |
| Camera lane 3 (pair) | 100 | 98.9 | -1.1 | 16.4 | 0.0 | 3.0 | ok |

Since the record of 2026-12-25 20:39 UTC (the board file has changed since):

- Camera clock: 98.9 Ω, was 96.9
- Camera lane 0: 103.3 Ω, was 99.7
- Camera lane 1: 98.9 Ω, was 96.9
- Camera lane 2: 103.3 Ω, was 99.7
- Camera lane 3: 98.9 Ω, was 96.9

## Camera clock

![Camera clock: where it runs, and the cross-section most of it has](line1_Camera_clock.png)

*Camera clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_CLK_P`, `CSI_CLK_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 0.0 mm of 9.5 mm; 3.0 mm are allowed |
| Delay | 52 ps along the tracks |
| Length of each track | `CSI_CLK_P` 9.42 mm, `CSI_CLK_N` 9.60 mm: 0.18 mm apart, 1.2 ps |
| Vias | 4, not in the numbers; nor are 1.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.25 | – | 5.0 | 98.9 | -1.1 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.32 | – | 0.3 | 103.3 | +3.3 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.42 | – | 0.3 | 107.0 | +7.0 |
|  | 14 shorter |  |  |  |  | 2.1 | 92 to 109 |  |

## Camera lane 0

![Camera lane 0: where it runs, and the cross-section most of it has](line2_Camera_lane_0.png)

*Camera lane 0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D0_P`, `CSI_D0_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 0.0 mm of 7.4 mm; 3.0 mm are allowed |
| Delay | 37 ps along the tracks |
| Length of each track | `CSI_D0_P` 7.88 mm, `CSI_D0_N` 6.93 mm: 0.95 mm apart, 6.6 ps |
| Vias | 4, not in the numbers; nor are 1.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.32 | – | 0.9 | 103.3 | +3.3 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.25 | – | 0.7 | 98.9 | -1.1 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.37 | – | 0.3 | 105.5 | +5.5 |
|  | 29 shorter |  |  |  |  | 3.8 | 92 to 107 |  |

## Camera lane 1

![Camera lane 1: where it runs, and the cross-section most of it has](line3_Camera_lane_1.png)

*Camera lane 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D1_P`, `CSI_D1_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 0.0 mm of 11.0 mm; 3.0 mm are allowed |
| Delay | 62 ps along the tracks |
| Length of each track | `CSI_D1_P` 11.23 mm, `CSI_D1_N` 10.71 mm: 0.52 mm apart, 3.5 ps |
| Vias | 4, not in the numbers; nor are 1.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.25 | – | 6.0 | 98.9 | -1.1 |
| 2 | B.Cu | In4.Cu (`GND`) 0.109 mm above | 0.2 | apart | 0.2 | 0.2 | 91.1 | -8.9 |
| 3 | B.Cu | In4.Cu (`GND`) 0.109 mm above | 0.2 | apart | 0.25 | 0.2 | 92.3 | -7.7 |
|  | 22 shorter |  |  |  |  | 2.7 | 92 to 112 |  |

## Camera lane 2

![Camera lane 2: where it runs, and the cross-section most of it has](line4_Camera_lane_2.png)

*Camera lane 2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D2_P`, `CSI_D2_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 0.0 mm of 7.2 mm; 3.0 mm are allowed |
| Delay | 37 ps along the tracks |
| Length of each track | `CSI_D2_P` 7.50 mm, `CSI_D2_N` 6.87 mm: 0.64 mm apart, 4.4 ps |
| Vias | 4, not in the numbers; nor are 1.6 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.32 | – | 1.7 | 103.3 | +3.3 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.25 | – | 0.3 | 98.9 | -1.1 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.25 | 0.15 | 0.3 | 94.3 | -5.7 |
|  | 23 shorter |  |  |  |  | 3.3 | 92 to 111 |  |

## Camera lane 3

![Camera lane 3: where it runs, and the cross-section most of it has](line5_Camera_lane_3.png)

*Camera lane 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D3_P`, `CSI_D3_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 0.0 mm of 16.4 mm; 3.0 mm are allowed |
| Delay | 100 ps along the tracks |
| Length of each track | `CSI_D3_P` 16.95 mm, `CSI_D3_N` 15.81 mm: 1.13 mm apart, 7.8 ps |
| Vias | 4, not in the numbers; nor are 1.7 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.25 | – | 9.9 | 98.9 | -1.1 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.32 | – | 1.1 | 103.3 | +3.3 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.218 mm above, In4.Cu (`GND`) 0.3 mm below | 0.15 | 0.43 | – | 0.4 | 107.3 | +7.3 |
|  | 24 shorter |  |  |  |  | 3.3 | 92 to 112 |  |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `faa1102ec506667716cc7cbb0a5a3c9c26cfe6d1f5a872dee5e3766d834ce8ff` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `7080a243868bef85…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance sensor-board.kicad_pcb` |
| Run at | 2026-12-25 21:03:36 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

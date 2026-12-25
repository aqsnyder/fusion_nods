# Impedance: sensor-board

**✓ All 5 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| Camera clock (pair) | 100 | 89.2 | -10.8 | 9.5 | 1.2 | 3.0 | ok |
| Camera lane 0 (pair) | 100 | 92.6 | -7.4 | 7.4 | 1.4 | 3.0 | ok |
| Camera lane 1 (pair) | 100 | 89.2 | -10.8 | 11.0 | 1.5 | 3.0 | ok |
| Camera lane 2 (pair) | 100 | 92.6 | -7.4 | 7.2 | 1.7 | 3.0 | ok |
| Camera lane 3 (pair) | 100 | 89.2 | -10.8 | 16.4 | 1.5 | 3.0 | ok |

- the stack-up gives the solder mask's thickness and not its permittivity: 3.3 was taken

No line has moved since the record of 2026-12-25 12:58 UTC (the board file has changed since).

## Camera clock

![Camera clock: where it runs, and the cross-section most of it has](line1_Camera_clock.png)

*Camera clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_CLK_P`, `CSI_CLK_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 1.2 mm of 9.5 mm; 3.0 mm are allowed |
| Delay | 54 ps along the tracks |
| Length of each track | `CSI_CLK_P` 9.42 mm, `CSI_CLK_N` 9.60 mm: 0.18 mm apart, 1.3 ps |
| Vias | 4, not in the numbers; nor are 1.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 5.0 | 89.2 | -10.8 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.32 | – | 0.3 | 92.6 | -7.4 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.42 | – | 0.3 | 95.3 | -4.7 |
|  | 15 shorter |  |  |  |  | 2.1 | 90 to 120 | 1.2 mm of them ✗ |

## Camera lane 0

![Camera lane 0: where it runs, and the cross-section most of it has](line2_Camera_lane_0.png)

*Camera lane 0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D0_P`, `CSI_D0_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 1.4 mm of 7.4 mm; 3.0 mm are allowed |
| Delay | 39 ps along the tracks |
| Length of each track | `CSI_D0_P` 7.88 mm, `CSI_D0_N` 6.93 mm: 0.95 mm apart, 6.8 ps |
| Vias | 4, not in the numbers; nor are 1.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.32 | – | 0.9 | 92.6 | -7.4 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 0.8 | 89.2 | -10.8 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.37 | – | 0.3 | 94.2 | -5.8 |
|  | 29 shorter |  |  |  |  | 3.7 | 87 to 120 | 1.4 mm of them ✗ |

## Camera lane 1

![Camera lane 1: where it runs, and the cross-section most of it has](line3_Camera_lane_1.png)

*Camera lane 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D1_P`, `CSI_D1_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 1.5 mm of 11.0 mm; 3.0 mm are allowed |
| Delay | 64 ps along the tracks |
| Length of each track | `CSI_D1_P` 11.23 mm, `CSI_D1_N` 10.71 mm: 0.52 mm apart, 3.7 ps |
| Vias | 4, not in the numbers; nor are 1.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 6.0 | 89.2 | -10.8 |
| 2 | B.Cu | In4.Cu (`GND`) 0.18 mm above | 0.2 | apart | 0.2 | 0.2 | 112.5 | +12.5 |
| 3 | B.Cu | In4.Cu (`GND`) 0.18 mm above | 0.2 | apart | 0.25 | 0.2 | 115.3 | +15.3 ✗ |
|  | 23 shorter |  |  |  |  | 2.7 | 86 to 120 | 1.2 mm of them ✗ |

## Camera lane 2

![Camera lane 2: where it runs, and the cross-section most of it has](line4_Camera_lane_2.png)

*Camera lane 2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D2_P`, `CSI_D2_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 1.7 mm of 7.2 mm; 3.0 mm are allowed |
| Delay | 38 ps along the tracks |
| Length of each track | `CSI_D2_P` 7.50 mm, `CSI_D2_N` 6.87 mm: 0.64 mm apart, 4.6 ps |
| Vias | 4, not in the numbers; nor are 1.6 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.32 | – | 1.7 | 92.6 | -7.4 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 0.3 | 89.2 | -10.8 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | 0.15 | 0.3 | 85.8 | -14.1 |
|  | 23 shorter |  |  |  |  | 3.3 | 88 to 120 | 1.7 mm of them ✗ |

## Camera lane 3

![Camera lane 3: where it runs, and the cross-section most of it has](line5_Camera_lane_3.png)

*Camera lane 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D3_P`, `CSI_D3_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 1.5 mm of 16.4 mm; 3.0 mm are allowed |
| Delay | 103 ps along the tracks |
| Length of each track | `CSI_D3_P` 16.95 mm, `CSI_D3_N` 15.81 mm: 1.13 mm apart, 8.1 ps |
| Vias | 4, not in the numbers; nor are 1.7 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 9.9 | 89.2 | -10.8 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.32 | – | 1.1 | 92.6 | -7.4 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.43 | – | 0.4 | 95.5 | -4.5 |
|  | 25 shorter |  |  |  |  | 3.3 | 86 to 120 | 1.5 mm of them ✗ |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `8d1f588fda0107d4901ae8170fa54ed860e4f6ffa813a562b1c0db5e91830b1f` |
| Board commit | `620a6a601a4806588c2efbff044f4f56b1a8e997`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `7080a243868bef85…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance sensor-board.kicad_pcb` |
| Run at | 2026-12-25 13:04:52 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

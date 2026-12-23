# Impedance: sensor-board

**✓ All 5 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| Camera clock (pair) | 100 | 89.2 | -10.8 | 9.5 | 1.1 | 6.0 | ok |
| Camera lane 0 (pair) | 100 | 115.2 | +15.2 | 3.9 | 2.5 | 6.0 | ok |
| Camera lane 1 (pair) | 100 | 89.2 | -10.8 | 12.0 | 1.3 | 6.0 | ok |
| Camera lane 2 (pair) | 100 | 115.2 | +15.2 | 3.5 | 2.2 | 6.0 | ok |
| Camera lane 3 (pair) | 100 | 89.2 | -10.8 | 14.5 | 1.3 | 6.0 | ok |

- the stack-up gives the solder mask's thickness and not its permittivity: 3.3 was taken

No line has moved since the record of 2026-12-22 12:18 UTC (the board file has changed since).

## Camera clock

![Camera clock: where it runs, and the cross-section most of it has](line1_Camera_clock.png)

*Camera clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_CLK_P`, `CSI_CLK_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 1.1 mm of 9.5 mm; 6.0 mm are allowed |
| Delay | 54 ps along the tracks |
| Length of each track | `CSI_CLK_P` 8.55 mm, `CSI_CLK_N` 10.54 mm: 1.99 mm apart, 14.2 ps |
| Vias | 4, not in the numbers; nor are 1.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 2.4 | 89.2 | -10.8 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | 0.25 | 0.9 | 88.4 | -11.6 |
| 3 | B.Cu | In4.Cu (`GND`) 0.18 mm above | 0.2 | apart | – | 0.6 | 120.5 | +20.5 ✗ |
|  | 28 shorter |  |  |  |  | 3.9 | 89 to 120 | 0.6 mm of them ✗ |

## Camera lane 0

![Camera lane 0: where it runs, and the cross-section most of it has](line2_Camera_lane_0.png)

*Camera lane 0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D0_P`, `CSI_D0_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 2.5 mm of 3.9 mm; 6.0 mm are allowed |
| Delay | 18 ps along the tracks |
| Length of each track | `CSI_D0_P` 5.33 mm, `CSI_D0_N` 2.38 mm: 2.95 mm apart, 17.4 ps |
| Vias | 2, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.18 mm below | 0.2 | 0.55 | – | 0.7 | 115.2 | +15.2 ✗ |
| 2 | B.Cu | In4.Cu (`GND`) 0.18 mm above | 0.2 | apart | – | 0.7 | 120.5 | +20.5 ✗ |
| 3 | F.Cu | In1.Cu (`GND`) 0.18 mm below | 0.2 | 0.37 | – | 0.2 | 111.0 | +11.0 |
|  | 12 shorter |  |  |  |  | 1.4 | 111 to 120 | 1.1 mm of them ✗ |

## Camera lane 1

![Camera lane 1: where it runs, and the cross-section most of it has](line3_Camera_lane_1.png)

*Camera lane 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D1_P`, `CSI_D1_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 1.3 mm of 12.0 mm; 6.0 mm are allowed |
| Delay | 72 ps along the tracks |
| Length of each track | `CSI_D1_P` 10.85 mm, `CSI_D1_N` 13.14 mm: 2.28 mm apart, 16.3 ps |
| Vias | 4, not in the numbers; nor are 1.7 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 4.1 | 89.2 | -10.8 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.35 | – | 0.9 | 93.6 | -6.4 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.6 | – | 0.9 | 97.3 | -2.7 |
| 4 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.42 | – | 0.7 | 95.3 | -4.7 |
| 5 | B.Cu | In4.Cu (`GND`) 0.18 mm above | 0.2 | apart | – | 0.7 | 120.5 | +20.5 ✗ |
|  | 21 shorter |  |  |  |  | 3.0 | 91 to 120 | 0.7 mm of them ✗ |

## Camera lane 2

![Camera lane 2: where it runs, and the cross-section most of it has](line4_Camera_lane_2.png)

*Camera lane 2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D2_P`, `CSI_D2_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 2.2 mm of 3.5 mm; 6.0 mm are allowed |
| Delay | 15 ps along the tracks |
| Length of each track | `CSI_D2_P` 4.72 mm, `CSI_D2_N` 2.30 mm: 2.42 mm apart, 14.3 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.18 mm below | 0.2 | 0.55 | – | 0.7 | 115.2 | +15.2 ✗ |
| 2 | B.Cu | In4.Cu (`GND`) 0.18 mm above | 0.2 | apart | – | 0.7 | 120.5 | +20.5 ✗ |
| 3 | F.Cu | In1.Cu (`GND`) 0.18 mm below | 0.2 | apart | – | 0.2 | 120.5 | +20.5 ✗ |
|  | 8 shorter |  |  |  |  | 0.9 | 111 to 119 | 0.6 mm of them ✗ |

## Camera lane 3

![Camera lane 3: where it runs, and the cross-section most of it has](line5_Camera_lane_3.png)

*Camera lane 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_D3_P`, `CSI_D3_N` |
| Target | 100 Ω differential, within 15 % |
| Off target | 1.3 mm of 14.5 mm; 6.0 mm are allowed |
| Delay | 90 ps along the tracks |
| Length of each track | `CSI_D3_P` 13.31 mm, `CSI_D3_N` 15.68 mm: 2.37 mm apart, 16.9 ps |
| Vias | 4, not in the numbers; nor are 1.7 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 2.6 | 89.2 | -10.8 |
| 2 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | 0.15 | 2.1 | 85.8 | -14.1 |
| 3 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.35 | – | 1.8 | 93.6 | -6.4 |
| 4 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.6 | – | 0.9 | 97.3 | -2.7 |
| 5 | In3.Cu | In2.Cu (`GND`) 0.23 mm above, In4.Cu (`GND`) 0.2 mm below | 0.15 | 0.6 | 0.15 | 0.7 | 93.2 | -6.8 |
| 6 | B.Cu | In4.Cu (`GND`) 0.18 mm above | 0.2 | apart | – | 0.6 | 120.5 | +20.5 ✗ |
|  | 31 shorter |  |  |  |  | 4.2 | 87 to 120 | 0.8 mm of them ✗ |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `251a707cd340b366379e6eb439c06cf8f90c83278ad18c41669f2b87dd0240bd` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `6104a41b1046ebd7…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all sensor-board.kicad_pcb` |
| Run at | 2026-12-23 09:32:09 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

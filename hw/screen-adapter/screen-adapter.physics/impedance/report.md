# Impedance: screen-adapter

**✓ All 10 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| DSI port 1, D3 (pair) | 100 | 98.3 | -1.7 | 14.3 | 0.0 | 5.0 | ok |
| DSI port 1, D0 (pair) | 100 | 98.3 | -1.7 | 15.0 | 0.0 | 5.0 | ok |
| DSI port 1, CLK (pair) | 100 | 98.3 | -1.7 | 15.6 | 0.0 | 5.0 | ok |
| DSI port 1, D1 (pair) | 100 | 98.3 | -1.7 | 16.3 | 0.0 | 5.0 | ok |
| DSI port 1, D2 (pair) | 100 | 98.3 | -1.7 | 16.9 | 0.2 | 5.0 | ok |
| DSI port 2, D3 (pair) | 100 | 97.2 | -2.8 | 9.1 | 0.0 | 5.0 | ok |
| DSI port 2, D0 (pair) | 100 | 97.2 | -2.8 | 8.8 | 0.0 | 5.0 | ok |
| DSI port 2, CLK (pair) | 100 | 98.3 | -1.7 | 8.7 | 0.2 | 5.0 | ok |
| DSI port 2, D1 (pair) | 100 | 98.3 | -1.7 | 9.3 | 0.0 | 5.0 | ok |
| DSI port 2, D2 (pair) | 100 | 98.3 | -1.7 | 9.8 | 0.2 | 5.0 | ok |

- the stack-up gives the solder mask's thickness and not its permittivity: 3.3 was taken

No line has moved since the record of 2026-12-24 09:58 UTC (the board file has changed since).

## DSI port 1, D3

![DSI port 1, D3: where it runs, and the cross-section most of it has](line1_DSI_port_1__D3.png)

*DSI port 1, D3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D3_P`, `DSI_A_D3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 14.3 mm; 5.0 mm are allowed |
| Delay | 78 ps along the tracks |
| Length of each track | `DSI_A_D3_P` 14.35 mm, `DSI_A_D3_N` 14.35 mm: 0.00 mm apart, 0.0 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 11.1 | 98.3 | -1.7 |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 108.4 | +8.4 |
| 3 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | 0.2 | 0.6 | 97.2 | -2.8 |
|  | 8 shorter |  |  |  |  | 1.1 | 98 to 108 |  |

## DSI port 1, D0

![DSI port 1, D0: where it runs, and the cross-section most of it has](line2_DSI_port_1__D0.png)

*DSI port 1, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D0_P`, `DSI_A_D0_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 15.0 mm; 5.0 mm are allowed |
| Delay | 82 ps along the tracks |
| Length of each track | `DSI_A_D0_P` 15.07 mm, `DSI_A_D0_N` 14.99 mm: 0.08 mm apart, 0.5 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 11.2 | 98.3 | -1.7 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.127 | 0.13 | – | 0.9 | 96.7 | -3.3 |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 108.4 | +8.4 |
|  | 8 shorter |  |  |  |  | 1.3 | 95 to 108 |  |

## DSI port 1, CLK

![DSI port 1, CLK: where it runs, and the cross-section most of it has](line3_DSI_port_1__CLK.png)

*DSI port 1, CLK: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_CLK_P`, `DSI_A_CLK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 15.6 mm; 5.0 mm are allowed |
| Delay | 85 ps along the tracks |
| Length of each track | `DSI_A_CLK_P` 15.57 mm, `DSI_A_CLK_N` 15.65 mm: 0.08 mm apart, 0.5 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 11.9 | 98.3 | -1.7 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.127 | 0.13 | – | 1.0 | 96.7 | -3.3 |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 108.4 | +8.4 |
|  | 8 shorter |  |  |  |  | 1.1 | 95 to 108 |  |

## DSI port 1, D1

![DSI port 1, D1: where it runs, and the cross-section most of it has](line4_DSI_port_1__D1.png)

*DSI port 1, D1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D1_P`, `DSI_A_D1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 16.3 mm; 5.0 mm are allowed |
| Delay | 89 ps along the tracks |
| Length of each track | `DSI_A_D1_P` 16.28 mm, `DSI_A_D1_N` 16.30 mm: 0.02 mm apart, 0.1 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 13.2 | 98.3 | -1.7 |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 108.4 | +8.4 |
| 3 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.17 | – | 0.3 | 95.7 | -4.3 |
|  | 8 shorter |  |  |  |  | 1.2 | 92 to 108 |  |

## DSI port 1, D2

![DSI port 1, D2: where it runs, and the cross-section most of it has](line5_DSI_port_1__D2.png)

*DSI port 1, D2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D2_P`, `DSI_A_D2_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.2 mm of 16.9 mm; 5.0 mm are allowed |
| Delay | 92 ps along the tracks |
| Length of each track | `DSI_A_D2_P` 16.86 mm, `DSI_A_D2_N` 16.88 mm: 0.02 mm apart, 0.1 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 8.9 | 98.3 | -1.7 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | 0.2 | 5.1 | 97.2 | -2.8 |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 108.4 | +8.4 |
|  | 11 shorter |  |  |  |  | 1.3 | 85 to 108 | 0.2 mm of them ✗ |

## DSI port 2, D3

![DSI port 2, D3: where it runs, and the cross-section most of it has](line6_DSI_port_2__D3.png)

*DSI port 2, D3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D3_P`, `DSI_B_D3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 9.1 mm; 5.0 mm are allowed |
| Delay | 46 ps along the tracks |
| Length of each track | `DSI_B_D3_P` 9.11 mm, `DSI_B_D3_N` 9.08 mm: 0.03 mm apart, 0.2 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | 0.2 | 2.7 | 97.2 | -2.8 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 1.4 | 98.3 | -1.7 |
| 3 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.127 | 0.13 | – | 1.4 | 96.7 | -3.3 |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | 0.225 | 0.5 | 97.5 | -2.5 |
|  | 16 shorter |  |  |  |  | 2.0 | 95 to 108 |  |

## DSI port 2, D0

![DSI port 2, D0: where it runs, and the cross-section most of it has](line7_DSI_port_2__D0.png)

*DSI port 2, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D0_P`, `DSI_B_D0_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 8.8 mm; 5.0 mm are allowed |
| Delay | 45 ps along the tracks |
| Length of each track | `DSI_B_D0_P` 8.76 mm, `DSI_B_D0_N` 8.85 mm: 0.08 mm apart, 0.5 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | 0.2 | 2.5 | 97.2 | -2.8 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.127 | 0.13 | – | 1.6 | 96.7 | -3.3 |
| 3 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 1.4 | 98.3 | -1.7 |
|  | 17 shorter |  |  |  |  | 2.2 | 95 to 108 |  |

## DSI port 2, CLK

![DSI port 2, CLK: where it runs, and the cross-section most of it has](line8_DSI_port_2__CLK.png)

*DSI port 2, CLK: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_CLK_P`, `DSI_B_CLK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.2 mm of 8.7 mm; 5.0 mm are allowed |
| Delay | 44 ps along the tracks |
| Length of each track | `DSI_B_CLK_P` 8.68 mm, `DSI_B_CLK_N` 8.62 mm: 0.07 mm apart, 0.4 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 3.1 | 98.3 | -1.7 |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | 0.2 | 2.1 | 97.2 | -2.8 |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.65 | 0.35 | 0.5 | 108.4 | +8.4 |
|  | 16 shorter |  |  |  |  | 1.9 | 85 to 107 | 0.2 mm of them ✗ |

## DSI port 2, D1

![DSI port 2, D1: where it runs, and the cross-section most of it has](line9_DSI_port_2__D1.png)

*DSI port 2, D1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D1_P`, `DSI_B_D1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 9.3 mm; 5.0 mm are allowed |
| Delay | 48 ps along the tracks |
| Length of each track | `DSI_B_D1_P` 9.35 mm, `DSI_B_D1_N` 9.28 mm: 0.07 mm apart, 0.4 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 3.3 | 98.3 | -1.7 |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | 0.2 | 2.8 | 97.2 | -2.8 |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.65 | 0.35 | 0.5 | 108.4 | +8.4 |
|  | 16 shorter |  |  |  |  | 1.7 | 93 to 107 |  |

## DSI port 2, D2

![DSI port 2, D2: where it runs, and the cross-section most of it has](line10_DSI_port_2__D2.png)

*DSI port 2, D2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D2_P`, `DSI_B_D2_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.2 mm of 9.8 mm; 5.0 mm are allowed |
| Delay | 51 ps along the tracks |
| Length of each track | `DSI_B_D2_P` 9.87 mm, `DSI_B_D2_N` 9.80 mm: 0.07 mm apart, 0.4 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | 0.2 | – | 3.4 | 98.3 | -1.7 |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | 0.2 | 3.1 | 97.2 | -2.8 |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.65 | 0.35 | 0.5 | 108.4 | +8.4 |
|  | 15 shorter |  |  |  |  | 1.8 | 87 to 107 | 0.2 mm of them ✗ |

## Where this came from

|  |  |
|---|---|
| Board file | `screen-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `30215b1a2079b8549c52ed22a7e897c3ba0477e9d0c537c76fe776db5fb6a945` |
| Board commit | `9bc8fa4a4ad00041738e79fbaf9682842fcdb75a`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `screen-adapter.physics.toml` (SHA-256 `ae78d138ea3c23b1…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance screen-adapter.kicad_pcb` |
| Run at | 2026-12-25 06:02:12 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

## Reader notes

- not read: 1 copper shapes drawn inside footprints

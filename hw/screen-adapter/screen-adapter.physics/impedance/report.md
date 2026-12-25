# Impedance: screen-adapter

**✓ All 10 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| DSI port 1, D3 (pair) | 100 | 93.2 | -6.8 | 14.3 | 0.0 | 5.0 | ok |
| DSI port 1, D0 (pair) | 100 | 93.2 | -6.8 | 15.0 | 0.0 | 5.0 | ok |
| DSI port 1, CLK (pair) | 100 | 93.2 | -6.8 | 15.6 | 0.0 | 5.0 | ok |
| DSI port 1, D1 (pair) | 100 | 93.2 | -6.8 | 16.3 | 0.2 | 5.0 | ok |
| DSI port 1, D2 (pair) | 100 | 93.2 | -6.8 | 16.9 | 0.3 | 5.0 | ok |
| DSI port 2, D3 (pair) | 100 | 92.4 | -7.6 | 9.1 | 0.0 | 5.0 | ok |
| DSI port 2, D0 (pair) | 100 | 92.4 | -7.6 | 8.8 | 0.0 | 5.0 | ok |
| DSI port 2, CLK (pair) | 100 | 93.2 | -6.8 | 8.7 | 0.3 | 5.0 | ok |
| DSI port 2, D1 (pair) | 100 | 93.2 | -6.8 | 9.3 | 0.1 | 5.0 | ok |
| DSI port 2, D2 (pair) | 100 | 93.2 | -6.8 | 9.8 | 0.3 | 5.0 | ok |

Since the record of 2026-12-25 06:16 UTC (the board file has changed since):

- DSI port 1, D3: 93.2 Ω, was 98.3
- DSI port 1, D0: 93.2 Ω, was 98.3
- DSI port 1, CLK: 93.2 Ω, was 98.3
- DSI port 1, D1: 93.2 Ω, was 98.3
- DSI port 1, D2: 93.2 Ω, was 98.3
- DSI port 2, D3: 92.4 Ω, was 97.2
- DSI port 2, D0: 92.4 Ω, was 97.2
- DSI port 2, CLK: 93.2 Ω, was 98.3
- DSI port 2, D1: 93.2 Ω, was 98.3
- DSI port 2, D2: 93.2 Ω, was 98.3

## DSI port 1, D3

![DSI port 1, D3: where it runs, and the cross-section most of it has](line1_DSI_port_1__D3.png)

*DSI port 1, D3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D3_P`, `DSI_A_D3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 14.3 mm; 5.0 mm are allowed |
| Delay | 77 ps along the tracks |
| Length of each track | `DSI_A_D3_P` 14.35 mm, `DSI_A_D3_N` 14.35 mm: 0.00 mm apart, 0.0 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 11.1 | 93.2 | -6.8 |
| 2 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 101.3 | +1.3 |
| 3 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | 0.2 | 0.6 | 92.4 | -7.6 |
|  | 8 shorter |  |  |  |  | 1.1 | 93 to 101 |  |

## DSI port 1, D0

![DSI port 1, D0: where it runs, and the cross-section most of it has](line2_DSI_port_1__D0.png)

*DSI port 1, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D0_P`, `DSI_A_D0_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 15.0 mm; 5.0 mm are allowed |
| Delay | 81 ps along the tracks |
| Length of each track | `DSI_A_D0_P` 15.07 mm, `DSI_A_D0_N` 14.99 mm: 0.08 mm apart, 0.4 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 11.2 | 93.2 | -6.8 |
| 2 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.127 | 0.13 | – | 0.9 | 92.6 | -7.4 |
| 3 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 101.3 | +1.3 |
|  | 8 shorter |  |  |  |  | 1.3 | 91 to 102 |  |

## DSI port 1, CLK

![DSI port 1, CLK: where it runs, and the cross-section most of it has](line3_DSI_port_1__CLK.png)

*DSI port 1, CLK: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_CLK_P`, `DSI_A_CLK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 15.6 mm; 5.0 mm are allowed |
| Delay | 84 ps along the tracks |
| Length of each track | `DSI_A_CLK_P` 15.57 mm, `DSI_A_CLK_N` 15.65 mm: 0.08 mm apart, 0.4 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 11.9 | 93.2 | -6.8 |
| 2 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.127 | 0.13 | – | 1.0 | 92.6 | -7.4 |
| 3 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 101.3 | +1.3 |
|  | 8 shorter |  |  |  |  | 1.1 | 91 to 102 |  |

## DSI port 1, D1

![DSI port 1, D1: where it runs, and the cross-section most of it has](line4_DSI_port_1__D1.png)

*DSI port 1, D1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D1_P`, `DSI_A_D1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.2 mm of 16.3 mm; 5.0 mm are allowed |
| Delay | 88 ps along the tracks |
| Length of each track | `DSI_A_D1_P` 16.28 mm, `DSI_A_D1_N` 16.30 mm: 0.02 mm apart, 0.1 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 13.2 | 93.2 | -6.8 |
| 2 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 101.3 | +1.3 |
| 3 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.17 | – | 0.3 | 90.9 | -9.1 |
|  | 8 shorter |  |  |  |  | 1.2 | 88 to 101 | 0.2 mm of them ✗ |

## DSI port 1, D2

![DSI port 1, D2: where it runs, and the cross-section most of it has](line5_DSI_port_1__D2.png)

*DSI port 1, D2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D2_P`, `DSI_A_D2_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.3 mm of 16.9 mm; 5.0 mm are allowed |
| Delay | 91 ps along the tracks |
| Length of each track | `DSI_A_D2_P` 16.86 mm, `DSI_A_D2_N` 16.88 mm: 0.02 mm apart, 0.1 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 8.9 | 93.2 | -6.8 |
| 2 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | 0.2 | 5.1 | 92.4 | -7.6 |
| 3 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.65 | 0.35 | 0.7 | 101.3 | +1.3 |
|  | 11 shorter |  |  |  |  | 1.3 | 81 to 101 | 0.3 mm of them ✗ |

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
| 1 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.2 | 0.2 | 2.7 | 92.4 | -7.6 |
| 2 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 1.4 | 93.2 | -6.8 |
| 3 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.127 | 0.13 | – | 1.4 | 92.6 | -7.4 |
| 4 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.2 | 0.225 | 0.5 | 92.6 | -7.4 |
|  | 16 shorter |  |  |  |  | 2.0 | 91 to 102 |  |

## DSI port 2, D0

![DSI port 2, D0: where it runs, and the cross-section most of it has](line7_DSI_port_2__D0.png)

*DSI port 2, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D0_P`, `DSI_B_D0_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 8.8 mm; 5.0 mm are allowed |
| Delay | 44 ps along the tracks |
| Length of each track | `DSI_B_D0_P` 8.76 mm, `DSI_B_D0_N` 8.85 mm: 0.08 mm apart, 0.5 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.2 | 0.2 | 2.5 | 92.4 | -7.6 |
| 2 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.127 | 0.13 | – | 1.6 | 92.6 | -7.4 |
| 3 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 1.4 | 93.2 | -6.8 |
|  | 17 shorter |  |  |  |  | 2.2 | 91 to 102 |  |

## DSI port 2, CLK

![DSI port 2, CLK: where it runs, and the cross-section most of it has](line8_DSI_port_2__CLK.png)

*DSI port 2, CLK: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_CLK_P`, `DSI_B_CLK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.3 mm of 8.7 mm; 5.0 mm are allowed |
| Delay | 44 ps along the tracks |
| Length of each track | `DSI_B_CLK_P` 8.68 mm, `DSI_B_CLK_N` 8.62 mm: 0.07 mm apart, 0.4 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 3.1 | 93.2 | -6.8 |
| 2 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.2 | 0.2 | 2.1 | 92.4 | -7.6 |
| 3 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.65 | 0.35 | 0.5 | 101.3 | +1.3 |
|  | 16 shorter |  |  |  |  | 1.9 | 81 to 100 | 0.3 mm of them ✗ |

## DSI port 2, D1

![DSI port 2, D1: where it runs, and the cross-section most of it has](line9_DSI_port_2__D1.png)

*DSI port 2, D1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D1_P`, `DSI_B_D1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.1 mm of 9.3 mm; 5.0 mm are allowed |
| Delay | 47 ps along the tracks |
| Length of each track | `DSI_B_D1_P` 9.35 mm, `DSI_B_D1_N` 9.28 mm: 0.07 mm apart, 0.4 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 3.3 | 93.2 | -6.8 |
| 2 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.2 | 0.2 | 2.8 | 92.4 | -7.6 |
| 3 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.65 | 0.35 | 0.5 | 101.3 | +1.3 |
|  | 16 shorter |  |  |  |  | 1.7 | 89 to 100 | 0.1 mm of them ✗ |

## DSI port 2, D2

![DSI port 2, D2: where it runs, and the cross-section most of it has](line10_DSI_port_2__D2.png)

*DSI port 2, D2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D2_P`, `DSI_B_D2_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.3 mm of 9.8 mm; 5.0 mm are allowed |
| Delay | 50 ps along the tracks |
| Length of each track | `DSI_B_D2_P` 9.87 mm, `DSI_B_D2_N` 9.80 mm: 0.07 mm apart, 0.4 ps |
| Vias | 2, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.0994 mm below | 0.15 | 0.2 | – | 3.4 | 93.2 | -6.8 |
| 2 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.2 | 0.2 | 3.1 | 92.4 | -7.6 |
| 3 | B.Cu | In2.Cu (`GND`) 0.0994 mm above | 0.15 | 0.65 | 0.35 | 0.5 | 101.3 | +1.3 |
|  | 15 shorter |  |  |  |  | 1.8 | 83 to 100 | 0.3 mm of them ✗ |

## Where this came from

|  |  |
|---|---|
| Board file | `screen-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `1602d2e9994047e3dc0585c7a9b1674a08c5d33f2b04af9a655504d6ad0be9e9` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `screen-adapter.physics.toml` (SHA-256 `ae78d138ea3c23b1…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance screen-adapter.kicad_pcb` |
| Run at | 2026-12-25 20:41:35 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

## Reader notes

- not read: 1 copper shapes drawn inside footprints

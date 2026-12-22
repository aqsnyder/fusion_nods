# Impedance: display-board

**✓ All 10 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| DSI port 1, D3 (pair) | 100 | 110.9 | +10.9 | 15.3 | 5.5 | 8.0 | ok |
| DSI port 1, D0 (pair) | 100 | 110.9 | +10.9 | 15.3 | 6.0 | 8.0 | ok |
| DSI port 1, CLK (pair) | 100 | 110.9 | +10.9 | 15.2 | 5.4 | 8.0 | ok |
| DSI port 1, D1 (pair) | 100 | 110.9 | +10.9 | 15.0 | 5.9 | 8.0 | ok |
| DSI port 1, D2 (pair) | 100 | 98.3 | -1.7 | 14.8 | 4.8 | 8.0 | ok |
| DSI port 2, D3 (pair) | 100 | 98.3 | -1.7 | 14.3 | 5.1 | 8.0 | ok |
| DSI port 2, D0 (pair) | 100 | 98.3 | -1.7 | 14.4 | 4.7 | 8.0 | ok |
| DSI port 2, CLK (pair) | 100 | 110.9 | +10.9 | 14.7 | 5.7 | 8.0 | ok |
| DSI port 2, D1 (pair) | 100 | 98.3 | -1.7 | 14.9 | 4.9 | 8.0 | ok |
| DSI port 2, D2 (pair) | 100 | 98.3 | -1.7 | 14.9 | 4.9 | 8.0 | ok |

- the stack-up gives the solder mask's thickness and not its permittivity: 3.3 was taken

No line has moved since the record of 2026-12-22 14:24 UTC (the board file has changed since).

## DSI port 1, D3

![DSI port 1, D3: where it runs, and the cross-section most of it has](line1_DSI_port_1__D3.png)

*DSI port 1, D3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D3_P`, `DSI_A_D3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 5.5 mm of 15.3 mm; 8.0 mm are allowed |
| Delay | 85 ps along the tracks |
| Length of each track | `DSI_A_D3_P` 15.13 mm, `DSI_A_D3_N` 15.53 mm: 0.40 mm apart, 2.4 ps |
| Vias | 4, not in the numbers; nor are 1.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 3.3 | 110.9 | +10.9 ✗ |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 3 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 2.2 | 110.9 | +10.9 ✗ |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 1.4 | 95.7 | -4.3 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.32 | – | 1.1 | 104.3 | +4.3 |
| 6 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 0.9 | 104.6 | +4.6 |
|  | 16 shorter |  |  |  |  | 2.5 | 100 to 110 |  |

## DSI port 1, D0

![DSI port 1, D0: where it runs, and the cross-section most of it has](line2_DSI_port_1__D0.png)

*DSI port 1, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D0_P`, `DSI_A_D0_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 6.0 mm of 15.3 mm; 8.0 mm are allowed |
| Delay | 85 ps along the tracks |
| Length of each track | `DSI_A_D0_P` 12.46 mm, `DSI_A_D0_N` 18.09 mm: 5.63 mm apart, 34.2 ps |
| Vias | 4, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 3.0 | 110.9 | +10.9 ✗ |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 3.0 | 110.9 | +10.9 ✗ |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 1.5 | 95.7 | -4.3 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 1.1 | 104.6 | +4.6 |
|  | 22 shorter |  |  |  |  | 2.9 | 100 to 110 |  |

## DSI port 1, CLK

![DSI port 1, CLK: where it runs, and the cross-section most of it has](line3_DSI_port_1__CLK.png)

*DSI port 1, CLK: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_CLK_P`, `DSI_A_CLK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 5.4 mm of 15.2 mm; 8.0 mm are allowed |
| Delay | 84 ps along the tracks |
| Length of each track | `DSI_A_CLK_P` 18.14 mm, `DSI_A_CLK_N` 12.16 mm: 5.98 mm apart, 36.3 ps |
| Vias | 4, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 3.1 | 110.9 | +10.9 ✗ |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 3 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 2.3 | 110.9 | +10.9 ✗ |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 1.3 | 95.7 | -4.3 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.32 | – | 1.1 | 104.3 | +4.3 |
| 6 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 1.0 | 104.6 | +4.6 |
|  | 18 shorter |  |  |  |  | 2.5 | 100 to 110 |  |

## DSI port 1, D1

![DSI port 1, D1: where it runs, and the cross-section most of it has](line4_DSI_port_1__D1.png)

*DSI port 1, D1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D1_P`, `DSI_A_D1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 5.9 mm of 15.0 mm; 8.0 mm are allowed |
| Delay | 83 ps along the tracks |
| Length of each track | `DSI_A_D1_P` 15.31 mm, `DSI_A_D1_N` 14.73 mm: 0.59 mm apart, 3.6 ps |
| Vias | 4, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 3.2 | 110.9 | +10.9 ✗ |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 3 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 2.6 | 110.9 | +10.9 ✗ |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 1.3 | 95.7 | -4.3 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 1.0 | 104.6 | +4.6 |
|  | 21 shorter |  |  |  |  | 2.9 | 100 to 110 |  |

## DSI port 1, D2

![DSI port 1, D2: where it runs, and the cross-section most of it has](line5_DSI_port_1__D2.png)

*DSI port 1, D2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_A_D2_P`, `DSI_A_D2_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 4.8 mm of 14.8 mm; 8.0 mm are allowed |
| Delay | 82 ps along the tracks |
| Length of each track | `DSI_A_D2_P` 17.74 mm, `DSI_A_D2_N` 11.91 mm: 5.83 mm apart, 33.7 ps |
| Vias | 4, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 2.5 | 110.9 | +10.9 ✗ |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 2.4 | 110.9 | +10.9 ✗ |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 1.3 | 95.7 | -4.3 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.32 | – | 1.1 | 104.3 | +4.3 |
| 6 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 1.0 | 104.6 | +4.6 |
|  | 16 shorter |  |  |  |  | 2.7 | 100 to 110 |  |

## DSI port 2, D3

![DSI port 2, D3: where it runs, and the cross-section most of it has](line6_DSI_port_2__D3.png)

*DSI port 2, D3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D3_P`, `DSI_B_D3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 5.1 mm of 14.3 mm; 8.0 mm are allowed |
| Delay | 79 ps along the tracks |
| Length of each track | `DSI_B_D3_P` 11.38 mm, `DSI_B_D3_N` 17.31 mm: 5.93 mm apart, 34.3 ps |
| Vias | 4, not in the numbers; nor are 1.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 2.5 | 110.9 | +10.9 ✗ |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 2.5 | 110.9 | +10.9 ✗ |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 1.4 | 104.6 | +4.6 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 0.9 | 95.7 | -4.3 |
|  | 22 shorter |  |  |  |  | 3.1 | 100 to 110 |  |

## DSI port 2, D0

![DSI port 2, D0: where it runs, and the cross-section most of it has](line7_DSI_port_2__D0.png)

*DSI port 2, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D0_P`, `DSI_B_D0_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 4.7 mm of 14.4 mm; 8.0 mm are allowed |
| Delay | 79 ps along the tracks |
| Length of each track | `DSI_B_D0_P` 17.18 mm, `DSI_B_D0_N` 11.58 mm: 5.60 mm apart, 32.4 ps |
| Vias | 4, not in the numbers; nor are 1.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 2.8 | 110.9 | +10.9 ✗ |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 2.3 | 104.6 | +4.6 |
| 4 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 1.9 | 110.9 | +10.9 ✗ |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 0.7 | 95.7 | -4.3 |
|  | 19 shorter |  |  |  |  | 2.7 | 100 to 110 |  |

## DSI port 2, CLK

![DSI port 2, CLK: where it runs, and the cross-section most of it has](line8_DSI_port_2__CLK.png)

*DSI port 2, CLK: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_CLK_P`, `DSI_B_CLK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 5.7 mm of 14.7 mm; 8.0 mm are allowed |
| Delay | 82 ps along the tracks |
| Length of each track | `DSI_B_CLK_P` 11.74 mm, `DSI_B_CLK_N` 17.72 mm: 5.98 mm apart, 36.3 ps |
| Vias | 4, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 3.3 | 110.9 | +10.9 ✗ |
| 2 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 3 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 2.4 | 110.9 | +10.9 ✗ |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 1.3 | 104.6 | +4.6 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 1.0 | 95.7 | -4.3 |
|  | 20 shorter |  |  |  |  | 3.0 | 100 to 110 |  |

## DSI port 2, D1

![DSI port 2, D1: where it runs, and the cross-section most of it has](line9_DSI_port_2__D1.png)

*DSI port 2, D1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D1_P`, `DSI_B_D1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 4.9 mm of 14.9 mm; 8.0 mm are allowed |
| Delay | 82 ps along the tracks |
| Length of each track | `DSI_B_D1_P` 14.58 mm, `DSI_B_D1_N` 15.25 mm: 0.67 mm apart, 3.9 ps |
| Vias | 4, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 2.5 | 110.9 | +10.9 ✗ |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 2.4 | 110.9 | +10.9 ✗ |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 1.3 | 104.6 | +4.6 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.32 | – | 1.1 | 104.3 | +4.3 |
| 6 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 1.0 | 95.7 | -4.3 |
|  | 21 shorter |  |  |  |  | 2.9 | 100 to 110 |  |

## DSI port 2, D2

![DSI port 2, D2: where it runs, and the cross-section most of it has](line10_DSI_port_2__D2.png)

*DSI port 2, D2: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_B_D2_P`, `DSI_B_D2_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 4.9 mm of 14.9 mm; 8.0 mm are allowed |
| Delay | 83 ps along the tracks |
| Length of each track | `DSI_B_D2_P` 12.00 mm, `DSI_B_D2_N` 17.90 mm: 5.90 mm apart, 34.1 ps |
| Vias | 4, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.2 | – | 2.9 | 98.3 | -1.7 |
| 2 | F.Cu | In1.Cu (`GND`) 0.12 mm below | 0.15 | apart | – | 2.5 | 110.9 | +10.9 ✗ |
| 3 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | – | 2.4 | 110.9 | +10.9 ✗ |
| 4 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.33 | – | 1.2 | 104.6 | +4.6 |
| 5 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | 0.17 | – | 1.0 | 95.7 | -4.3 |
| 6 | B.Cu | In2.Cu (`GND`) 0.12 mm above | 0.15 | apart | 0.2 on one side | 0.8 | 109.0 | +9.0 |
|  | 21 shorter |  |  |  |  | 3.2 | 100 to 110 |  |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `641f6fca05d63c324f1f53fe3868229cb448124f3095f9c820adc72b8ce49ecd` |
| Board commit | `f8e07bdc6eec52fa72d931ff86b1bbf83bf552b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `2f13b40ddc82df73…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-22 14:27:16 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

# Impedance: main-board

**✓ All 15 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| Camera L, clock (pair) | 100 | 95.4 | -4.6 | 42.7 | 1.6 | 4.3 | ok |
| Camera L, D0 (pair) | 100 | 95.4 | -4.6 | 41.1 | 2.0 | 4.1 | ok |
| Screen L port 1, pair 3 (pair) | 100 | 95.4 | -4.6 | 42.4 | 0.5 | 4.2 | ok |
| Screen L port 1, pair 1 (pair) | 100 | 95.4 | -4.6 | 36.3 | 0.4 | 3.6 | ok |
| Screen L port 2, pair 3 (pair) | 100 | 95.4 | -4.6 | 49.8 | 0.4 | 5.0 | ok |
| Screen L port 2, pair 1 (pair) | 100 | 95.4 | -4.6 | 36.8 | 0.2 | 3.7 | ok |
| Camera R, clock (pair) | 100 | 95.4 | -4.6 | 38.3 | 1.8 | 3.8 | ok |
| Camera R, D0 (pair) | 100 | 95.4 | -4.6 | 36.0 | 2.3 | 3.6 | ok |
| Screen R port 1, pair 3 (pair) | 100 | 96.5 | -3.5 | 36.6 | 0.6 | 3.7 | ok |
| Screen R port 1, pair 1 (pair) | 100 | 95.4 | -4.6 | 39.2 | 0.2 | 3.9 | ok |
| Screen R port 2, pair 3 (pair) | 100 | 99.0 | -1.0 | 26.1 | 0.3 | 2.6 | ok |
| Screen R port 2, pair 1 (pair) | 100 | 95.4 | -4.6 | 32.9 | 0.5 | 3.3 | ok |
| Memory clock (Efinix asks for 80 ohm, Q-58) (pair) | 100 | 95.4 | -4.6 | 26.5 | 0.0 | 2.6 | ok |
| Memory strobe 0 A (Efinix asks for 80 ohm, Q-58) (pair) | 100 | 94.0 | -6.0 | 6.7 | 0.0 | 0.7 | ok |
| Memory data (Efinix asks for 40 ohm, Q-58) | 56 | 63.7 | +13.8 | 37.2 | 0.0 | 3.7 | ok |

- the stack-up gives the solder mask's thickness and not its permittivity: 3.3 was taken

Since the record of 2026-12-22 14:40 UTC (same board file):

- Memory clock (Efinix asks for 80 ohm, Q-58): new, not in that record
- Memory strobe 0 A (Efinix asks for 80 ohm, Q-58): new, not in that record
- Memory data (Efinix asks for 40 ohm, Q-58): new, not in that record
- Memory clock: in that record, not in the sidecar file now
- Memory data: in that record, not in the sidecar file now
- Memory strobe 0 A: in that record, not in the sidecar file now

## Camera L, clock

![Camera L, clock: where it runs, and the cross-section most of it has](line1_Camera_L__clock.png)

*Camera L, clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_L_CK_P`, `CSI_L_CK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 1.6 mm of 42.7 mm; 4.3 mm are allowed |
| Delay | 272 ps along the tracks |
| Length of each track | `CSI_L_CK_P` 43.70 mm, `CSI_L_CK_N` 41.66 mm: 2.04 mm apart, 13.4 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.14 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 33.9 | 95.4 | -4.6 |
| 2 | In7.Cu | In5.Cu (`+3V8`) 0.3052 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 3.4 | 99.0 | -1.0 |
| 3 | In7.Cu | In3.Cu (`GND`) 0.6056 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 0.9 | 99.6 | -0.4 |
| 4 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | 0.1 | 0.8 | 94.0 | -6.0 |
| 5 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | apart | 0.1 | 0.7 | 111.5 | +11.5 ✗ |
|  | 15 shorter |  |  |  |  | 2.2 | 95 to 120 | 0.9 mm of them ✗ |

## Camera L, D0

![Camera L, D0: where it runs, and the cross-section most of it has](line2_Camera_L__D0.png)

*Camera L, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_L_D0_P`, `CSI_L_D0_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 2.0 mm of 41.1 mm; 4.1 mm are allowed |
| Delay | 253 ps along the tracks |
| Length of each track | `CSI_L_D0_P` 42.26 mm, `CSI_L_D0_N` 39.94 mm: 2.32 mm apart, 15.3 ps |
| Vias | 4, not in the numbers; nor are 1.2 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.14 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 28.7 | 95.4 | -4.6 |
| 2 | F.Cu | In1.Cu (`GND`) 0.075 mm below | 0.08 | 0.09 | – | 5.8 | 96.5 | -3.5 |
| 3 | In7.Cu | In3.Cu (`GND`) 0.6056 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 2.8 | 99.6 | -0.4 |
| 4 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | apart | 0.1 | 0.7 | 111.5 | +11.5 ✗ |
|  | 11 shorter |  |  |  |  | 1.9 | 107 to 120 | 1.3 mm of them ✗ |

## Screen L port 1, pair 3

![Screen L port 1, pair 3: where it runs, and the cross-section most of it has](line3_Screen_L_port_1__pair_3.png)

*Screen L port 1, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L1_3_P`, `DSI_L1_3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.5 mm of 42.4 mm; 4.2 mm are allowed |
| Delay | 272 ps along the tracks |
| Length of each track | `DSI_L1_3_P` 42.22 mm, `DSI_L1_3_N` 42.51 mm: 0.29 mm apart, 1.9 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In5.Cu (`+3V8`) 0.14 mm below | 0.08 | 0.09 | – | 31.7 | 95.4 | -4.6 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In6.Cu (`VBAT`) 0.3052 mm below | 0.08 | 0.09 | – | 4.0 | 99.0 | -1.0 |
| 3 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In8.Cu (`GND`) 0.6056 mm below | 0.08 | 0.09 | – | 3.6 | 99.6 | -0.4 |
| 4 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | – | 1.2 | 96.5 | -3.5 |
|  | 9 shorter |  |  |  |  | 1.0 | 98 to 120 | 0.4 mm of them ✗ |

## Screen L port 1, pair 1

![Screen L port 1, pair 1: where it runs, and the cross-section most of it has](line4_Screen_L_port_1__pair_1.png)

*Screen L port 1, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L1_1_P`, `DSI_L1_1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.4 mm of 36.3 mm; 3.6 mm are allowed |
| Delay | 232 ps along the tracks |
| Length of each track | `DSI_L1_1_P` 36.17 mm, `DSI_L1_1_N` 36.43 mm: 0.26 mm apart, 1.7 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBUS`) 0.14 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 28.5 | 95.4 | -4.6 |
| 2 | In7.Cu | In5.Cu (`+3V3`) 0.3052 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 4.5 | 99.0 | -1.0 |
| 3 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | – | 0.8 | 96.5 | -3.5 |
| 4 | In7.Cu | In3.Cu (`GND`) 0.6056 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 0.8 | 99.6 | -0.4 |
|  | 6 shorter |  |  |  |  | 0.8 | 104 to 116 | 0.4 mm of them ✗ |

## Screen L port 2, pair 3

![Screen L port 2, pair 3: where it runs, and the cross-section most of it has](line5_Screen_L_port_2__pair_3.png)

*Screen L port 2, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L2_3_P`, `DSI_L2_3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.4 mm of 49.8 mm; 5.0 mm are allowed |
| Delay | 321 ps along the tracks |
| Length of each track | `DSI_L2_3_P` 50.36 mm, `DSI_L2_3_N` 49.20 mm: 1.16 mm apart, 7.6 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In9.Cu | In8.Cu (`GND`) 0.14 mm above, In10.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 46.9 | 95.4 | -4.6 |
| 2 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | – | 1.1 | 96.5 | -3.5 |
| 3 | In9.Cu | In8.Cu (`GND`) 0.14 mm above, In10.Cu (`GND`) 0.13 mm below | 0.08 | 0.1 | – | 0.1 | 97.9 | -2.1 |
|  | 8 shorter |  |  |  |  | 0.8 | 105 to 116 | 0.4 mm of them ✗ |

## Screen L port 2, pair 1

![Screen L port 2, pair 1: where it runs, and the cross-section most of it has](line6_Screen_L_port_2__pair_1.png)

*Screen L port 2, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L2_1_P`, `DSI_L2_1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.2 mm of 36.8 mm; 3.7 mm are allowed |
| Delay | 235 ps along the tracks |
| Length of each track | `DSI_L2_1_P` 36.99 mm, `DSI_L2_1_N` 36.65 mm: 0.33 mm apart, 2.2 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In2.Cu | In1.Cu (`GND`) 0.13 mm above, In3.Cu (`GND`) 0.14 mm below | 0.08 | 0.09 | – | 34.3 | 95.4 | -4.6 |
| 2 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | – | 0.8 | 96.5 | -3.5 |
| 3 | In2.Cu | In1.Cu (`GND`) 0.13 mm above, In3.Cu (`GND`) 0.14 mm below | 0.08 | 0.15 | – | 0.4 | 106.6 | +6.6 |
|  | 4 shorter |  |  |  |  | 0.4 | 109 to 116 | 0.2 mm of them ✗ |

## Camera R, clock

![Camera R, clock: where it runs, and the cross-section most of it has](line7_Camera_R__clock.png)

*Camera R, clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_R_CK_P`, `CSI_R_CK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 1.8 mm of 38.3 mm; 3.8 mm are allowed |
| Delay | 244 ps along the tracks |
| Length of each track | `CSI_R_CK_P` 39.85 mm, `CSI_R_CK_N` 36.68 mm: 3.17 mm apart, 20.9 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In9.Cu | In8.Cu (`GND`) 0.14 mm above, In10.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 35.1 | 95.4 | -4.6 |
| 2 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | apart | 0.1 | 0.7 | 111.5 | +11.5 ✗ |
| 3 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | apart | 0.2 and 0.225 | 0.2 | 119.5 | +19.5 ✗ |
|  | 10 shorter |  |  |  |  | 1.4 | 104 to 115 | 0.8 mm of them ✗ |

## Camera R, D0

![Camera R, D0: where it runs, and the cross-section most of it has](line8_Camera_R__D0.png)

*Camera R, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_R_D0_P`, `CSI_R_D0_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 2.3 mm of 36.0 mm; 3.6 mm are allowed |
| Delay | 221 ps along the tracks |
| Length of each track | `CSI_R_D0_P` 37.55 mm, `CSI_R_D0_N` 34.40 mm: 3.16 mm apart, 20.8 ps |
| Vias | 4, not in the numbers; nor are 1.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.14 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 12.0 | 95.4 | -4.6 |
| 2 | In7.Cu | In3.Cu (`GND`) 0.6056 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 11.1 | 99.6 | -0.4 |
| 3 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | 0.1 | 4.3 | 94.0 | -6.0 |
| 4 | In7.Cu | In5.Cu (`+3V8`) 0.3052 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 4.3 | 99.0 | -1.0 |
| 5 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | apart | 0.1 | 0.7 | 111.5 | +11.5 ✗ |
|  | 15 shorter |  |  |  |  | 2.5 | 97 to 120 | 1.6 mm of them ✗ |

## Screen R port 1, pair 3

![Screen R port 1, pair 3: where it runs, and the cross-section most of it has](line9_Screen_R_port_1__pair_3.png)

*Screen R port 1, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R1_3_P`, `DSI_R1_3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.6 mm of 36.6 mm; 3.7 mm are allowed |
| Delay | 194 ps along the tracks |
| Length of each track | `DSI_R1_3_P` 36.45 mm, `DSI_R1_3_N` 36.76 mm: 0.31 mm apart, 1.7 ps |
| Vias | 2, not in the numbers; nor are 0.3 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | – | 28.7 | 96.5 | -3.5 |
| 2 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | 0.1 | 6.1 | 94.0 | -6.0 |
| 3 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.13 | 0.1 | 0.2 | 101.9 | +1.9 |
|  | 11 shorter |  |  |  |  | 1.2 | 95 to 116 | 0.6 mm of them ✗ |

## Screen R port 1, pair 1

![Screen R port 1, pair 1: where it runs, and the cross-section most of it has](line10_Screen_R_port_1__pair_1.png)

*Screen R port 1, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R1_1_P`, `DSI_R1_1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.2 mm of 39.2 mm; 3.9 mm are allowed |
| Delay | 242 ps along the tracks |
| Length of each track | `DSI_R1_1_P` 39.18 mm, `DSI_R1_1_N` 39.16 mm: 0.02 mm apart, 0.1 ps |
| Vias | 8, not in the numbers; nor are 2.2 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In5.Cu (`+1V8`) 0.14 mm below | 0.08 | 0.09 | – | 12.5 | 95.4 | -4.6 |
| 2 | In7.Cu | In6.Cu (`+1V1`) 0.14 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 8.9 | 95.4 | -4.6 |
| 3 | In7.Cu | In5.Cu (`+1V8`) 0.3052 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 7.2 | 99.0 | -1.0 |
| 4 | In7.Cu | In3.Cu (`GND`) 0.6056 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 3.2 | 99.6 | -0.4 |
| 5 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In6.Cu (`+1V1`) 0.3052 mm below | 0.08 | 0.09 | – | 3.2 | 99.0 | -1.0 |
| 6 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | 0.1 | 0.9 | 94.0 | -6.0 |
|  | 7 shorter |  |  |  |  | 1.1 | 98 to 116 | 0.2 mm of them ✗ |

## Screen R port 2, pair 3

![Screen R port 2, pair 3: where it runs, and the cross-section most of it has](line11_Screen_R_port_2__pair_3.png)

*Screen R port 2, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R2_3_P`, `DSI_R2_3_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.3 mm of 26.1 mm; 2.6 mm are allowed |
| Delay | 164 ps along the tracks |
| Length of each track | `DSI_R2_3_P` 26.17 mm, `DSI_R2_3_N` 26.13 mm: 0.04 mm apart, 0.3 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In5.Cu (`+5V3`) 0.3052 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 11.3 | 99.0 | -1.0 |
| 2 | In7.Cu | In6.Cu (`+0V95`) 0.14 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 10.1 | 95.4 | -4.6 |
| 3 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | – | 1.6 | 96.5 | -3.5 |
| 4 | In7.Cu | In3.Cu (`GND`) 0.6056 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 1.4 | 99.6 | -0.4 |
|  | 9 shorter |  |  |  |  | 0.9 | 102 to 116 | 0.3 mm of them ✗ |

## Screen R port 2, pair 1

![Screen R port 2, pair 1: where it runs, and the cross-section most of it has](line12_Screen_R_port_2__pair_1.png)

*Screen R port 2, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R2_1_P`, `DSI_R2_1_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.5 mm of 32.9 mm; 3.3 mm are allowed |
| Delay | 205 ps along the tracks |
| Length of each track | `DSI_R2_1_P` 32.92 mm, `DSI_R2_1_N` 32.89 mm: 0.03 mm apart, 0.2 ps |
| Vias | 6, not in the numbers; nor are 1.5 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In2.Cu | In1.Cu (`GND`) 0.13 mm above, In3.Cu (`GND`) 0.14 mm below | 0.08 | 0.09 | – | 24.4 | 95.4 | -4.6 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In5.Cu (`+1V8`) 0.14 mm below | 0.08 | 0.09 | – | 3.9 | 95.4 | -4.6 |
| 3 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | – | 1.4 | 96.5 | -3.5 |
| 4 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In6.Cu (`+0V95`) 0.3052 mm below | 0.08 | 0.09 | – | 0.7 | 99.0 | -1.0 |
|  | 9 shorter |  |  |  |  | 1.0 | 98 to 116 | 0.5 mm of them ✗ |

## Memory clock (Efinix asks for 80 ohm, Q-58)

![Memory clock (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has](line13_Memory_clock__Efinix_asks_for_80_ohm__Q_58.png)

*Memory clock (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DDR_CK_P`, `DDR_CK_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 26.5 mm; 2.6 mm are allowed |
| Delay | 161 ps along the tracks |
| Length of each track | `DDR_CK_P` 26.20 mm, `DDR_CK_N` 26.82 mm: 0.62 mm apart, 4.1 ps |
| Vias | 10, not in the numbers; nor are 2.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In5.Cu (`+1V8`) 0.14 mm below | 0.08 | 0.09 | – | 17.6 | 95.4 | -4.6 |
| 2 | In7.Cu | In5.Cu (`+1V1`) 0.3052 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 2.8 | 99.0 | -1.0 |
| 3 | In7.Cu | In6.Cu (`VBAT`) 0.14 mm above, In8.Cu (`GND`) 0.13 mm below | 0.08 | 0.09 | – | 2.7 | 95.4 | -4.6 |
| 4 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In8.Cu (`GND`) 0.6056 mm below | 0.08 | 0.09 | – | 0.8 | 99.6 | -0.4 |
|  | 2 shorter |  |  |  |  | 0.5 | 98 to 107 |  |

## Memory strobe 0 A (Efinix asks for 80 ohm, Q-58)

![Memory strobe 0 A (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has](line14_Memory_strobe_0_A__Efinix_asks_for_80_ohm__Q_58.png)

*Memory strobe 0 A (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DDR_DQS0_A_P`, `DDR_DQS0_A_N` |
| Target | 100 Ω differential, within 10 % |
| Off target | 0.0 mm of 6.7 mm; 0.7 mm are allowed |
| Delay | 33 ps along the tracks |
| Length of each track | `DDR_DQS0_A_P` 6.75 mm, `DDR_DQS0_A_N` 6.70 mm: 0.05 mm apart, 0.3 ps |
| Vias | 4, not in the numbers; nor are 0.6 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | 0.1 | 3.5 | 94.0 | -6.0 |
| 2 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.09 | – | 2.1 | 96.5 | -3.5 |
| 3 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.08 | 0.14 | 0.1 | 0.2 | 103.2 | +3.2 |
|  | 3 shorter |  |  |  |  | 0.3 | 96 to 104 |  |

## Memory data (Efinix asks for 40 ohm, Q-58)

![Memory data (Efinix asks for 40 ohm, Q-58): where it runs, and the cross-section most of it has](line15_Memory_data__Efinix_asks_for_40_ohm__Q_58.png)

*Memory data (Efinix asks for 40 ohm, Q-58): where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DDR_CA0`, `DDR_DQ0_A`, `DDR_DQ8_B` |
| Target | 56 Ω, within 20 % |
| Off target | 0.0 mm of 37.2 mm; 3.7 mm are allowed |
| Delay | 217 ps along the tracks |
| Vias | 6, not in the numbers; nor are 2.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Pour beside it (mm) | Length (mm) | Ω | Off target (%) |
|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In6.Cu (`+1V8`) 0.3052 mm below | 0.09 | – | 7.6 | 63.7 | +13.8 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In5.Cu (`+1V1`) 0.14 mm below | 0.09 | – | 7.2 | 56.1 | +0.2 |
| 3 | In2.Cu | In1.Cu (`GND`) 0.13 mm above, In3.Cu (`GND`) 0.14 mm below | 0.09 | – | 6.2 | 56.1 | +0.2 |
| 4 | In4.Cu | In3.Cu (`GND`) 0.13 mm above, In8.Cu (`GND`) 0.6056 mm below | 0.09 | – | 3.4 | 66.8 | +19.2 |
| 5 | F.Cu | In1.Cu (`GND`) 0.075 mm below | 0.09 | – | 3.3 | 57.8 | +3.2 |
| 6 | B.Cu | In10.Cu (`GND`) 0.075 mm above | 0.09 | – | 3.1 | 57.8 | +3.2 |
| 7 | F.Cu | In1.Cu (`GND`) 0.075 mm below | 0.09 | 0.1 on one side | 2.4 | 55.4 | -1.0 |
|  | 5 shorter |  |  |  | 1.1 | 53 to 57 |  |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `5e59f4adb909bacd5f553f7f834881f5f60fe2b85c0e667404a3529d245d8442` |
| Board commit | `f890e70dae56a5fa62fb75a2d942fca158ed95ab` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `b23369f4591b5325…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance main-board.kicad_pcb` |
| Run at | 2026-12-22 14:44:45 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

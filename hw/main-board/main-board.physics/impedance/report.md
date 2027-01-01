# Impedance: main-board

**✓ All 15 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| Camera L, clock (pair) | 100 | 96.2 | -3.8 | 39.9 | 1.1 | 4.0 | ok |
| Camera L, D0 (pair) | 100 | 95.3 | -4.7 | 41.0 | 1.6 | 4.1 | ok |
| Screen L port 1, pair 3 (pair) | 100 | 96.2 | -3.8 | 40.5 | 0.3 | 4.0 | ok |
| Screen L port 1, pair 1 (pair) | 100 | 88.7 | -11.3 | 35.2 | 1.0 | 3.5 | ok |
| Screen L port 2, pair 3 (pair) | 100 | 96.2 | -3.8 | 47.8 | 1.7 | 4.8 | ok |
| Screen L port 2, pair 1 (pair) | 100 | 88.7 | -11.3 | 36.5 | 0.5 | 3.6 | ok |
| Camera R, clock (pair) | 100 | 88.7 | -11.3 | 42.5 | 2.7 | 4.2 | ok |
| Camera R, D0 (pair) | 100 | 96.2 | -3.8 | 34.2 | 1.2 | 3.4 | ok |
| Screen R port 1, pair 3 (pair) | 100 | 95.8 | -4.2 | 31.3 | 0.3 | 3.1 | ok |
| Screen R port 1, pair 1 (pair) | 100 | 96.2 | -3.8 | 35.3 | 1.6 | 3.5 | ok |
| Screen R port 2, pair 3 (pair) | 100 | 88.7 | -11.3 | 25.8 | 0.2 | 2.6 | ok |
| Screen R port 2, pair 1 (pair) | 100 | 88.7 | -11.3 | 27.2 | 0.5 | 2.7 | ok |
| Memory clock (Efinix asks for 80 ohm, Q-58) (pair) | 90 | 88.7 | -1.4 | 26.5 | 0.2 | 2.6 | ok |
| Memory strobe 0 A (Efinix asks for 80 ohm, Q-58) (pair) | 90 | 92.2 | +2.5 | 6.7 | 0.4 | 0.7 | ok |
| Memory data (Efinix asks for 40 ohm, Q-58) | 56 | 51.5 | -8.1 | 37.2 | 0.0 | 3.7 | ok |

No line has moved since the record of 2027-01-01 00:57 UTC (the board file has changed since).

## Camera L, clock

![Camera L, clock: where it runs, and the cross-section most of it has](line1_Camera_L__clock.png)

*Camera L, clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_L_CK_P`, `CSI_L_CK_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.1 mm of 39.9 mm; 4.0 mm are allowed |
| Delay | 269 ps along the tracks |
| Length of each track | `CSI_L_CK_P` 41.22 mm, `CSI_L_CK_N` 38.64 mm: 2.59 mm apart, 18.1 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 13.3 | 96.2 | -3.8 |
| 2 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 6.0 | 95.3 | -4.7 |
| 3 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 5.3 | 88.7 | -11.3 |
| 4 | In7.Cu | In5.Cu (`+3V3`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 2.2 | 105.6 | +5.6 |
| 5 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 1.4 | 107.2 | +7.2 |
| 6 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.8 | 94.3 | -5.6 |
| 7 | In7.Cu | In5.Cu (`+3V3`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 0.8 | 107.0 | +7.0 |
| 8 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | 0.1 | 0.7 | 98.0 | -2.0 |
| 9 | In7.Cu | In5.Cu (`+3V8`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.11 | – | 0.7 | 96.4 | -3.6 |
| 10 | In7.Cu | In5.Cu (`+3V8`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.7 | 104.1 | +4.1 |
| 11 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | apart | 0.1 | 0.6 | 109.5 | +9.5 |
| 12 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 0.5 | 108.7 | +8.7 |
|  | 39 shorter |  |  |  |  | 5.9 | 85 to 120 | 1.1 mm of them ✗ |

## Camera L, D0

![Camera L, D0: where it runs, and the cross-section most of it has](line2_Camera_L__D0.png)

*Camera L, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_L_D0_P`, `CSI_L_D0_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.6 mm of 41.0 mm; 4.1 mm are allowed |
| Delay | 268 ps along the tracks |
| Length of each track | `CSI_L_D0_P` 42.15 mm, `CSI_L_D0_N` 39.93 mm: 2.22 mm apart, 15.5 ps |
| Vias | 4, not in the numbers; nor are 1.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 19.0 | 95.3 | -4.7 |
| 2 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 9.6 | 96.2 | -3.8 |
| 3 | F.Cu | In1.Cu (`GND`) 0.0964 mm below | 0.09 | 0.13 | – | 4.5 | 102.4 | +2.4 |
| 4 | F.Cu | In1.Cu (`GND`) 0.0964 mm below | 0.09 | 0.12 | – | 0.9 | 100.4 | +0.4 |
| 5 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.8 | 94.3 | -5.6 |
| 6 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | apart | 0.1 | 0.6 | 109.5 | +9.5 |
| 7 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.11 | – | 0.6 | 89.0 | -11.0 |
|  | 28 shorter |  |  |  |  | 3.8 | 85 to 126 | 1.6 mm of them ✗ |

## Screen L port 1, pair 3

![Screen L port 1, pair 3: where it runs, and the cross-section most of it has](line3_Screen_L_port_1__pair_3.png)

*Screen L port 1, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L1_3_P`, `DSI_L1_3_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.3 mm of 40.5 mm; 4.0 mm are allowed |
| Delay | 275 ps along the tracks |
| Length of each track | `DSI_L1_3_P` 40.25 mm, `DSI_L1_3_N` 40.78 mm: 0.53 mm apart, 3.7 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V8`) 0.1118 mm below | 0.09 | 0.17 | – | 22.1 | 96.2 | -3.8 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V3`) 0.1118 mm below | 0.09 | 0.16 | – | 5.4 | 95.3 | -4.7 |
| 3 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`VBAT`) 0.277 mm below | 0.08 | 0.09 | – | 2.7 | 94.5 | -5.5 |
| 4 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In8.Cu (`GND`) 0.5692 mm below | 0.09 | 0.17 | – | 2.3 | 108.7 | +8.7 |
| 5 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V8`) 0.1118 mm below | 0.09 | 0.15 | – | 1.4 | 94.3 | -5.6 |
| 6 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`VBAT`) 0.277 mm below | 0.09 | 0.17 | – | 1.1 | 107.0 | +7.0 |
| 7 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In8.Cu (`GND`) 0.5692 mm below | 0.09 | 0.16 | – | 0.7 | 107.2 | +7.2 |
| 8 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.6 | 102.4 | +2.4 |
| 9 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.12 | – | 0.5 | 100.4 | +0.4 |
|  | 21 shorter |  |  |  |  | 2.7 | 87 to 117 | 0.3 mm of them ✗ |

## Screen L port 1, pair 1

![Screen L port 1, pair 1: where it runs, and the cross-section most of it has](line4_Screen_L_port_1__pair_1.png)

*Screen L port 1, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L1_1_P`, `DSI_L1_1_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.0 mm of 35.2 mm; 3.5 mm are allowed |
| Delay | 238 ps along the tracks |
| Length of each track | `DSI_L1_1_P` 35.04 mm, `DSI_L1_1_N` 35.36 mm: 0.32 mm apart, 2.2 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 9.5 | 88.7 | -11.3 |
| 2 | In7.Cu | In6.Cu (`+5V3`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 7.4 | 96.2 | -3.8 |
| 3 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 7.2 | 95.2 | -4.8 |
| 4 | In7.Cu | In6.Cu (`+1V1`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 2.7 | 95.3 | -4.7 |
| 5 | In7.Cu | In5.Cu (`+3V8`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 0.9 | 94.5 | -5.5 |
| 6 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.8 | 102.4 | +2.4 |
| 7 | In7.Cu | In6.Cu (`+1V1`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.14 | – | 0.7 | 93.3 | -6.7 |
| 8 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.6 | 94.3 | -5.6 |
|  | 22 shorter |  |  |  |  | 4.5 | 85 to 117 | 1.0 mm of them ✗ |

## Screen L port 2, pair 3

![Screen L port 2, pair 3: where it runs, and the cross-section most of it has](line5_Screen_L_port_2__pair_3.png)

*Screen L port 2, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L2_3_P`, `DSI_L2_3_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.7 mm of 47.8 mm; 4.8 mm are allowed |
| Delay | 326 ps along the tracks |
| Length of each track | `DSI_L2_3_P` 48.46 mm, `DSI_L2_3_N` 47.10 mm: 1.36 mm apart, 9.5 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 22.9 | 96.2 | -3.8 |
| 2 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 8.6 | 95.3 | -4.7 |
| 3 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 5.0 | 88.7 | -11.3 |
| 4 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 2.4 | 94.3 | -5.6 |
| 5 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.14 | – | 1.1 | 93.3 | -6.7 |
| 6 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.11 | – | 1.0 | 89.0 | -11.0 |
| 7 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.13 | – | 1.0 | 92.0 | -8.0 |
| 8 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.1 | – | 0.7 | 87.2 | -12.8 ✗ |
| 9 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.7 | 102.4 | +2.4 |
| 10 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.12 | – | 0.7 | 90.6 | -9.4 |
| 11 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.09 | – | 0.7 | 85.1 | -14.9 ✗ |
|  | 13 shorter |  |  |  |  | 2.1 | 89 to 117 | 0.2 mm of them ✗ |

## Screen L port 2, pair 1

![Screen L port 2, pair 1: where it runs, and the cross-section most of it has](line6_Screen_L_port_2__pair_1.png)

*Screen L port 2, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L2_1_P`, `DSI_L2_1_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.5 mm of 36.5 mm; 3.6 mm are allowed |
| Delay | 232 ps along the tracks |
| Length of each track | `DSI_L2_1_P` 36.38 mm, `DSI_L2_1_N` 36.59 mm: 0.21 mm apart, 1.5 ps |
| Vias | 8, not in the numbers; nor are 2.0 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.08 | 0.09 | – | 12.9 | 88.7 | -11.3 |
| 2 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.08 | 0.1 | – | 4.4 | 91.0 | -9.0 |
| 3 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | 0.1 | 4.1 | 98.0 | -2.0 |
| 4 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V3`) 0.1118 mm below | 0.09 | 0.17 | – | 2.7 | 96.2 | -3.8 |
| 5 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.16 | – | 2.3 | 95.3 | -4.7 |
| 6 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V3`) 0.1118 mm below | 0.09 | 0.16 | – | 1.6 | 95.3 | -4.7 |
| 7 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 1.6 | 102.4 | +2.4 |
| 8 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.17 | – | 0.7 | 96.2 | -3.8 |
|  | 22 shorter |  |  |  |  | 4.2 | 87 to 117 | 0.5 mm of them ✗ |

## Camera R, clock

![Camera R, clock: where it runs, and the cross-section most of it has](line7_Camera_R__clock.png)

*Camera R, clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_R_CK_P`, `CSI_R_CK_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 2.7 mm of 42.5 mm; 4.2 mm are allowed |
| Delay | 274 ps along the tracks |
| Length of each track | `CSI_R_CK_P` 44.18 mm, `CSI_R_CK_N` 40.88 mm: 3.30 mm apart, 23.1 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 10.9 | 88.7 | -11.3 |
| 2 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 8.1 | 95.3 | -4.7 |
| 3 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | 0.1 | 6.0 | 98.0 | -2.0 |
| 4 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 3.9 | 96.2 | -3.8 |
| 5 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 2.0 | 102.4 | +2.4 |
| 6 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.12 | 0.1 | 1.6 | 96.2 | -3.8 |
| 7 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 1.2 | 94.3 | -5.6 |
| 8 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.09 | – | 0.9 | 85.1 | -14.9 ✗ |
| 9 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | apart | 0.1 | 0.6 | 109.5 | +9.5 |
| 10 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.1 | – | 0.5 | 87.2 | -12.8 ✗ |
| 11 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.1 | – | 0.5 | 95.6 | -4.4 |
| 12 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.08 | 0.1 | – | 0.5 | 91.0 | -9.0 |
|  | 32 shorter |  |  |  |  | 5.0 | 87 to 120 | 1.3 mm of them ✗ |

## Camera R, D0

![Camera R, D0: where it runs, and the cross-section most of it has](line8_Camera_R__D0.png)

*Camera R, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_R_D0_P`, `CSI_R_D0_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.2 mm of 34.2 mm; 3.4 mm are allowed |
| Delay | 226 ps along the tracks |
| Length of each track | `CSI_R_D0_P` 35.79 mm, `CSI_R_D0_N` 32.58 mm: 3.21 mm apart, 22.5 ps |
| Vias | 6, not in the numbers; nor are 1.5 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 10.8 | 96.2 | -3.8 |
| 2 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 3.9 | 95.3 | -4.7 |
| 3 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 3.8 | 107.2 | +7.2 |
| 4 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 2.5 | 108.7 | +8.7 |
| 5 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 2.0 | 88.7 | -11.3 |
| 6 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 1.3 | 95.2 | -4.8 |
| 7 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V8`) 0.1118 mm below | 0.09 | 0.17 | – | 1.2 | 96.2 | -3.8 |
| 8 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.7 | 105.6 | +5.6 |
| 9 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`VBUS`) 0.277 mm below | 0.09 | 0.16 | – | 0.6 | 105.6 | +5.6 |
| 10 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | apart | 0.1 | 0.6 | 109.5 | +9.5 |
| 11 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.6 | 94.3 | -5.6 |
|  | 30 shorter |  |  |  |  | 4.8 | 85 to 120 | 1.2 mm of them ✗ |

## Screen R port 1, pair 3

![Screen R port 1, pair 3: where it runs, and the cross-section most of it has](line9_Screen_R_port_1__pair_3.png)

*Screen R port 1, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R1_3_P`, `DSI_R1_3_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.3 mm of 31.3 mm; 3.1 mm are allowed |
| Delay | 176 ps along the tracks |
| Length of each track | `DSI_R1_3_P` 31.70 mm, `DSI_R1_3_N` 30.84 mm: 0.86 mm apart, 4.9 ps |
| Vias | 2, not in the numbers; nor are 0.3 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.08 | 0.09 | – | 13.2 | 95.8 | -4.2 |
| 2 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 6.6 | 102.4 | +2.4 |
| 3 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | 0.1 | 6.5 | 98.0 | -2.0 |
| 4 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.08 | 0.1 | – | 0.7 | 99.0 | -1.0 |
|  | 26 shorter |  |  |  |  | 3.9 | 93 to 117 | 0.3 mm of them ✗ |

## Screen R port 1, pair 1

![Screen R port 1, pair 1: where it runs, and the cross-section most of it has](line10_Screen_R_port_1__pair_1.png)

*Screen R port 1, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R1_1_P`, `DSI_R1_1_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.6 mm of 35.3 mm; 3.5 mm are allowed |
| Delay | 239 ps along the tracks |
| Length of each track | `DSI_R1_1_P` 34.67 mm, `DSI_R1_1_N` 35.96 mm: 1.30 mm apart, 9.1 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 14.4 | 96.2 | -3.8 |
| 2 | In7.Cu | In6.Cu (`+0V85`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 9.0 | 88.7 | -11.3 |
| 3 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 4.4 | 95.3 | -4.7 |
| 4 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.09 | – | 1.2 | 85.1 | -14.9 ✗ |
| 5 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 1.0 | 94.3 | -5.6 |
| 6 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | 0.1 | 0.7 | 98.0 | -2.0 |
| 7 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.12 | – | 0.5 | 90.6 | -9.4 |
|  | 18 shorter |  |  |  |  | 3.2 | 87 to 117 | 0.4 mm of them ✗ |

## Screen R port 2, pair 3

![Screen R port 2, pair 3: where it runs, and the cross-section most of it has](line11_Screen_R_port_2__pair_3.png)

*Screen R port 2, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R2_3_P`, `DSI_R2_3_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.2 mm of 25.8 mm; 2.6 mm are allowed |
| Delay | 172 ps along the tracks |
| Length of each track | `DSI_R2_3_P` 25.86 mm, `DSI_R2_3_N` 25.69 mm: 0.17 mm apart, 1.2 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`+5V3`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 7.1 | 88.7 | -11.3 |
| 2 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 6.7 | 95.2 | -4.8 |
| 3 | In7.Cu | In6.Cu (`+5V3`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 3.9 | 96.2 | -3.8 |
| 4 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 2.5 | 108.7 | +8.7 |
| 5 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.9 | 102.4 | +2.4 |
| 6 | In7.Cu | In6.Cu (`+0V85`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 0.7 | 95.3 | -4.7 |
| 7 | In7.Cu | In5.Cu (`+0V95`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 0.7 | 107.0 | +7.0 |
| 8 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.12 | – | 0.6 | 100.4 | +0.4 |
|  | 11 shorter |  |  |  |  | 1.7 | 91 to 117 | 0.2 mm of them ✗ |

## Screen R port 2, pair 1

![Screen R port 2, pair 1: where it runs, and the cross-section most of it has](line12_Screen_R_port_2__pair_1.png)

*Screen R port 2, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R2_1_P`, `DSI_R2_1_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.5 mm of 27.2 mm; 2.7 mm are allowed |
| Delay | 182 ps along the tracks |
| Length of each track | `DSI_R2_1_P` 27.28 mm, `DSI_R2_1_N` 27.20 mm: 0.08 mm apart, 0.6 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`+0V85`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 7.1 | 88.7 | -11.3 |
| 2 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 5.5 | 96.2 | -3.8 |
| 3 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.1 | – | 4.8 | 91.0 | -9.0 |
| 4 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 2.4 | 95.3 | -4.7 |
| 5 | In7.Cu | In6.Cu (`+0V85`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 1.6 | 94.3 | -5.6 |
| 6 | In7.Cu | In5.Cu (`+1V1`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.7 | 104.1 | +4.1 |
| 7 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.7 | 102.4 | +2.4 |
| 8 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.12 | – | 0.7 | 100.4 | +0.4 |
| 9 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.13 | – | 0.6 | 92.0 | -8.0 |
|  | 17 shorter |  |  |  |  | 2.3 | 85 to 117 | 0.5 mm of them ✗ |

## Memory clock (Efinix asks for 80 ohm, Q-58)

![Memory clock (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has](line13_Memory_clock__Efinix_asks_for_80_ohm__Q_58.png)

*Memory clock (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DDR_CK_P`, `DDR_CK_N` |
| Target | 90 Ω differential, within 12 % |
| Off target | 0.2 mm of 26.5 mm; 2.6 mm are allowed |
| Delay | 171 ps along the tracks |
| Length of each track | `DDR_CK_P` 26.19 mm, `DDR_CK_N` 26.82 mm: 0.63 mm apart, 4.4 ps |
| Vias | 10, not in the numbers; nor are 2.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.08 | 0.09 | – | 8.8 | 88.7 | -1.4 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.08 | 0.09 | – | 6.9 | 94.5 | +5.0 |
| 3 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 5.2 | 88.7 | -1.4 |
| 4 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In8.Cu (`GND`) 0.5692 mm below | 0.08 | 0.09 | – | 1.2 | 95.2 | +5.8 |
| 5 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.09 | 0.09 | – | 0.8 | 91.2 | +1.4 |
| 6 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.08 | 0.1 | – | 0.6 | 97.4 | +8.2 |
|  | 4 shorter |  |  |  |  | 1.0 | 91 to 108 | 0.2 mm of them ✗ |

## Memory strobe 0 A (Efinix asks for 80 ohm, Q-58)

![Memory strobe 0 A (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has](line14_Memory_strobe_0_A__Efinix_asks_for_80_ohm__Q_58.png)

*Memory strobe 0 A (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DDR_DQS0_A_P`, `DDR_DQS0_A_N` |
| Target | 90 Ω differential, within 12 % |
| Off target | 0.4 mm of 6.7 mm; 0.7 mm are allowed |
| Delay | 35 ps along the tracks |
| Length of each track | `DDR_DQS0_A_P` 6.75 mm, `DDR_DQS0_A_N` 6.69 mm: 0.06 mm apart, 0.3 ps |
| Vias | 4, not in the numbers; nor are 0.6 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.08 | 0.09 | 0.1 | 2.4 | 92.2 | +2.5 |
| 2 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.08 | 0.09 | – | 1.8 | 95.8 | +6.5 |
| 3 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.09 | 0.1 | 0.7 | 89.2 | -0.9 |
|  | 6 shorter |  |  |  |  | 1.2 | 91 to 105 | 0.4 mm of them ✗ |

## Memory data (Efinix asks for 40 ohm, Q-58)

![Memory data (Efinix asks for 40 ohm, Q-58): where it runs, and the cross-section most of it has](line15_Memory_data__Efinix_asks_for_40_ohm__Q_58.png)

*Memory data (Efinix asks for 40 ohm, Q-58): where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DDR_CA0`, `DDR_DQ0_A`, `DDR_DQ8_B` |
| Target | 56 Ω, within 20 % |
| Off target | 0.0 mm of 37.2 mm; 3.7 mm are allowed |
| Delay | 232 ps along the tracks |
| Vias | 6, not in the numbers; nor are 2.7 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Pour beside it (mm) | Length (mm) | Ω | Off target (%) |
|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.09 | – | 11.7 | 51.5 | -8.1 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.09 | – | 6.6 | 61.8 | +10.4 |
| 3 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | – | 6.2 | 51.5 | -8.1 |
| 4 | F.Cu | In1.Cu (`GND`) 0.0964 mm below | 0.09 | – | 5.8 | 61.8 | +10.4 |
| 5 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | – | 3.1 | 61.8 | +10.4 |
|  | 3 shorter |  |  |  | 1.2 | 58 to 61 |  |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `b43b932c499e6ad36c70a2535b677a7434f112b863601b85a3309d4d6809ee1e` |
| Board commit | `be943231b4faf62913240e1826bc97f659f95318`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `57468cdb215c95ef…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all main-board.kicad_pcb` |
| Run at | 2027-01-01 01:18:44 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

# Impedance: main-board

**✓ All 15 lines are on their targets**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| Camera L, clock (pair) | 100 | 96.2 | -3.8 | 42.4 | 1.4 | 4.2 | ok |
| Camera L, D0 (pair) | 100 | 95.3 | -4.7 | 41.1 | 6.0 | 6.5 | ok |
| Screen L port 1, pair 3 (pair) | 100 | 96.2 | -3.8 | 41.9 | 0.4 | 4.2 | ok |
| Screen L port 1, pair 1 (pair) | 100 | 88.7 | -11.3 | 36.2 | 1.4 | 3.6 | ok |
| Screen L port 2, pair 3 (pair) | 100 | 96.2 | -3.8 | 47.9 | 1.7 | 4.8 | ok |
| Screen L port 2, pair 1 (pair) | 100 | 88.7 | -11.3 | 36.8 | 0.8 | 3.7 | ok |
| Camera R, clock (pair) | 100 | 96.2 | -3.8 | 38.0 | 0.8 | 3.8 | ok |
| Camera R, D0 (pair) | 100 | 96.2 | -3.8 | 34.2 | 0.8 | 3.4 | ok |
| Screen R port 1, pair 3 (pair) | 100 | 95.8 | -4.2 | 36.5 | 0.3 | 3.6 | ok |
| Screen R port 1, pair 1 (pair) | 100 | 94.5 | -5.5 | 39.2 | 0.6 | 3.9 | ok |
| Screen R port 2, pair 3 (pair) | 100 | 94.5 | -5.5 | 26.0 | 0.2 | 2.6 | ok |
| Screen R port 2, pair 1 (pair) | 100 | 88.7 | -11.3 | 32.6 | 0.6 | 3.3 | ok |
| Memory clock (Efinix asks for 80 ohm, Q-58) (pair) | 90 | 88.7 | -1.4 | 26.5 | 0.0 | 2.6 | ok |
| Memory strobe 0 A (Efinix asks for 80 ohm, Q-58) (pair) | 90 | 92.2 | +2.5 | 6.7 | 0.4 | 0.7 | ok |
| Memory data (Efinix asks for 40 ohm, Q-58) | 56 | 61.8 | +10.4 | 37.3 | 0.0 | 3.7 | ok |

No line has moved since the record of 2026-12-26 01:11 UTC (the board file has changed since).

## Camera L, clock

![Camera L, clock: where it runs, and the cross-section most of it has](line1_Camera_L__clock.png)

*Camera L, clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_L_CK_P`, `CSI_L_CK_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.4 mm of 42.4 mm; 4.2 mm are allowed |
| Delay | 286 ps along the tracks |
| Length of each track | `CSI_L_CK_P` 43.34 mm, `CSI_L_CK_N` 41.42 mm: 1.92 mm apart, 13.4 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 21.3 | 96.2 | -3.8 |
| 2 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 8.1 | 95.3 | -4.7 |
| 3 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 1.9 | 95.2 | -4.8 |
| 4 | In7.Cu | In5.Cu (`+3V8`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 1.6 | 107.0 | +7.0 |
| 5 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 1.3 | 88.7 | -11.3 |
| 6 | In7.Cu | In5.Cu (`+3V8`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 0.9 | 105.6 | +5.6 |
| 7 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.7 | 94.3 | -5.6 |
| 8 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | 0.1 | 0.7 | 98.0 | -2.0 |
| 9 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | apart | 0.1 | 0.6 | 109.5 | +9.5 |
| 10 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.085 | 0.09 | – | 0.6 | 86.9 | -13.1 ✗ |
|  | 26 shorter |  |  |  |  | 3.8 | 85 to 120 | 0.8 mm of them ✗ |

## Camera L, D0

![Camera L, D0: where it runs, and the cross-section most of it has](line2_Camera_L__D0.png)

*Camera L, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_L_D0_P`, `CSI_L_D0_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 6.0 mm of 41.1 mm; 6.5 mm are allowed |
| Delay | 269 ps along the tracks |
| Length of each track | `CSI_L_D0_P` 42.19 mm, `CSI_L_D0_N` 39.95 mm: 2.24 mm apart, 15.7 ps |
| Vias | 4, not in the numbers; nor are 1.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 13.5 | 95.3 | -4.7 |
| 2 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 7.8 | 96.2 | -3.8 |
| 3 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.09 | – | 4.3 | 85.1 | -14.9 ✗ |
| 4 | F.Cu | In1.Cu (`GND`) 0.0964 mm below | 0.09 | 0.13 | – | 4.0 | 102.4 | +2.4 |
| 5 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 2.1 | 108.7 | +8.7 |
| 6 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 1.2 | 94.3 | -5.6 |
| 7 | F.Cu | In1.Cu (`GND`) 0.0964 mm below | 0.09 | 0.12 | – | 1.1 | 100.4 | +0.4 |
| 8 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.1 | – | 0.6 | 87.2 | -12.8 ✗ |
| 9 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | apart | 0.1 | 0.6 | 109.5 | +9.5 |
|  | 32 shorter |  |  |  |  | 4.8 | 89 to 126 | 1.1 mm of them ✗ |

## Screen L port 1, pair 3

![Screen L port 1, pair 3: where it runs, and the cross-section most of it has](line3_Screen_L_port_1__pair_3.png)

*Screen L port 1, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L1_3_P`, `DSI_L1_3_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.4 mm of 41.9 mm; 4.2 mm are allowed |
| Delay | 285 ps along the tracks |
| Length of each track | `DSI_L1_3_P` 41.68 mm, `DSI_L1_3_N` 42.10 mm: 0.42 mm apart, 2.9 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.09 | 0.17 | – | 15.2 | 96.2 | -3.8 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`VBAT`) 0.277 mm below | 0.09 | 0.17 | – | 4.7 | 107.0 | +7.0 |
| 3 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V8`) 0.1118 mm below | 0.09 | 0.16 | – | 4.5 | 95.3 | -4.7 |
| 4 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In8.Cu (`GND`) 0.5692 mm below | 0.08 | 0.09 | – | 2.7 | 95.2 | -4.8 |
| 5 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In8.Cu (`GND`) 0.5692 mm below | 0.09 | 0.17 | – | 2.4 | 108.7 | +8.7 |
| 6 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`VBUS`) 0.277 mm below | 0.09 | 0.16 | – | 2.0 | 105.6 | +5.6 |
| 7 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In8.Cu (`GND`) 0.5692 mm below | 0.09 | 0.16 | – | 1.5 | 107.2 | +7.2 |
| 8 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`VBAT`) 0.277 mm below | 0.09 | 0.09 | – | 0.8 | 91.2 | -8.8 |
| 9 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V8`) 0.1118 mm below | 0.09 | 0.15 | – | 0.8 | 94.3 | -5.6 |
| 10 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`VBAT`) 0.277 mm below | 0.09 | 0.15 | – | 0.8 | 104.1 | +4.1 |
| 11 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.6 | 102.4 | +2.4 |
| 12 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`VBUS`) 0.277 mm below | 0.09 | 0.11 | – | 0.6 | 96.4 | -3.6 |
|  | 26 shorter |  |  |  |  | 4.5 | 92 to 117 | 0.4 mm of them ✗ |

## Screen L port 1, pair 1

![Screen L port 1, pair 1: where it runs, and the cross-section most of it has](line4_Screen_L_port_1__pair_1.png)

*Screen L port 1, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L1_1_P`, `DSI_L1_1_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.4 mm of 36.2 mm; 3.6 mm are allowed |
| Delay | 246 ps along the tracks |
| Length of each track | `DSI_L1_1_P` 35.98 mm, `DSI_L1_1_N` 36.51 mm: 0.53 mm apart, 3.7 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 10.8 | 88.7 | -11.3 |
| 2 | In7.Cu | In6.Cu (`+3V3`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 5.1 | 96.2 | -3.8 |
| 3 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 4.0 | 95.3 | -4.7 |
| 4 | In7.Cu | In5.Cu (`+1V1`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 2.5 | 94.5 | -5.5 |
| 5 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 1.9 | 94.3 | -5.6 |
| 6 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 1.6 | 108.7 | +8.7 |
| 7 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.14 | – | 1.0 | 93.3 | -6.7 |
| 8 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.1 | – | 1.0 | 91.0 | -9.0 |
| 9 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.8 | 102.4 | +2.4 |
| 10 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 0.8 | 95.2 | -4.8 |
| 11 | In7.Cu | In6.Cu (`+1V8`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.13 | – | 0.8 | 92.0 | -8.0 |
|  | 25 shorter |  |  |  |  | 5.2 | 85 to 117 | 1.4 mm of them ✗ |

## Screen L port 2, pair 3

![Screen L port 2, pair 3: where it runs, and the cross-section most of it has](line5_Screen_L_port_2__pair_3.png)

*Screen L port 2, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L2_3_P`, `DSI_L2_3_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 1.7 mm of 47.9 mm; 4.8 mm are allowed |
| Delay | 327 ps along the tracks |
| Length of each track | `DSI_L2_3_P` 48.63 mm, `DSI_L2_3_N` 47.20 mm: 1.43 mm apart, 10.0 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 19.6 | 96.2 | -3.8 |
| 2 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 11.9 | 95.3 | -4.7 |
| 3 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 5.0 | 88.7 | -11.3 |
| 4 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 3.0 | 94.3 | -5.6 |
| 5 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.14 | – | 1.3 | 93.3 | -6.7 |
| 6 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.11 | – | 1.0 | 89.0 | -11.0 |
| 7 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.09 | – | 0.7 | 85.1 | -14.9 ✗ |
| 8 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.1 | – | 0.7 | 87.2 | -12.8 ✗ |
| 9 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.13 | – | 0.7 | 92.0 | -8.0 |
| 10 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.7 | 102.4 | +2.4 |
|  | 13 shorter |  |  |  |  | 2.4 | 89 to 117 | 0.2 mm of them ✗ |

## Screen L port 2, pair 1

![Screen L port 2, pair 1: where it runs, and the cross-section most of it has](line6_Screen_L_port_2__pair_1.png)

*Screen L port 2, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_L2_1_P`, `DSI_L2_1_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.8 mm of 36.8 mm; 3.7 mm are allowed |
| Delay | 250 ps along the tracks |
| Length of each track | `DSI_L2_1_P` 36.98 mm, `DSI_L2_1_N` 36.56 mm: 0.42 mm apart, 2.9 ps |
| Vias | 4, not in the numbers; nor are 0.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.08 | 0.09 | – | 20.2 | 88.7 | -11.3 |
| 2 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.17 | – | 8.0 | 96.2 | -3.8 |
| 3 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.16 | – | 2.1 | 95.3 | -4.7 |
| 4 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.15 | – | 1.1 | 94.3 | -5.6 |
| 5 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.13 | – | 0.6 | 92.0 | -8.0 |
| 6 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.5 | 102.4 | +2.4 |
|  | 18 shorter |  |  |  |  | 3.3 | 85 to 117 | 0.8 mm of them ✗ |

## Camera R, clock

![Camera R, clock: where it runs, and the cross-section most of it has](line7_Camera_R__clock.png)

*Camera R, clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_R_CK_P`, `CSI_R_CK_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.8 mm of 38.0 mm; 3.8 mm are allowed |
| Delay | 256 ps along the tracks |
| Length of each track | `CSI_R_CK_P` 39.56 mm, `CSI_R_CK_N` 36.33 mm: 3.23 mm apart, 22.6 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 16.6 | 96.2 | -3.8 |
| 2 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 11.3 | 88.7 | -11.3 |
| 3 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 4.7 | 95.3 | -4.7 |
| 4 | In9.Cu | In8.Cu (`GND`) 0.1118 mm above, In10.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 1.0 | 94.3 | -5.6 |
| 5 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | apart | 0.1 | 0.6 | 109.5 | +9.5 |
|  | 20 shorter |  |  |  |  | 2.8 | 91 to 120 | 0.8 mm of them ✗ |

## Camera R, D0

![Camera R, D0: where it runs, and the cross-section most of it has](line8_Camera_R__D0.png)

*Camera R, D0: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CSI_R_D0_P`, `CSI_R_D0_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.8 mm of 34.2 mm; 3.4 mm are allowed |
| Delay | 226 ps along the tracks |
| Length of each track | `CSI_R_D0_P` 35.79 mm, `CSI_R_D0_N` 32.57 mm: 3.23 mm apart, 22.5 ps |
| Vias | 6, not in the numbers; nor are 1.5 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 7.2 | 96.2 | -3.8 |
| 2 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 6.9 | 95.3 | -4.7 |
| 3 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 2.2 | 88.7 | -11.3 |
| 4 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 2.2 | 108.7 | +8.7 |
| 5 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 2.1 | 107.2 | +7.2 |
| 6 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+3V3`) 0.1118 mm below | 0.09 | 0.17 | – | 1.9 | 96.2 | -3.8 |
| 7 | In7.Cu | In5.Cu (`+3V8`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 1.4 | 107.0 | +7.0 |
| 8 | In7.Cu | In5.Cu (`+3V8`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 1.1 | 105.6 | +5.6 |
| 9 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 1.0 | 105.6 | +5.6 |
| 10 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 1.0 | 95.2 | -4.8 |
| 11 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.15 | – | 0.8 | 94.3 | -5.6 |
| 12 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | apart | 0.1 | 0.6 | 109.5 | +9.5 |
|  | 26 shorter |  |  |  |  | 4.4 | 91 to 120 | 0.8 mm of them ✗ |

## Screen R port 1, pair 3

![Screen R port 1, pair 3: where it runs, and the cross-section most of it has](line9_Screen_R_port_1__pair_3.png)

*Screen R port 1, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R1_3_P`, `DSI_R1_3_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.3 mm of 36.5 mm; 3.6 mm are allowed |
| Delay | 206 ps along the tracks |
| Length of each track | `DSI_R1_3_P` 36.39 mm, `DSI_R1_3_N` 36.69 mm: 0.30 mm apart, 1.7 ps |
| Vias | 2, not in the numbers; nor are 0.3 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.08 | 0.09 | – | 19.8 | 95.8 | -4.2 |
| 2 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 7.0 | 102.4 | +2.4 |
| 3 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | 0.1 | 6.1 | 98.0 | -2.0 |
| 4 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.12 | – | 0.6 | 100.4 | +0.4 |
|  | 21 shorter |  |  |  |  | 2.8 | 93 to 117 | 0.3 mm of them ✗ |

## Screen R port 1, pair 1

![Screen R port 1, pair 1: where it runs, and the cross-section most of it has](line10_Screen_R_port_1__pair_1.png)

*Screen R port 1, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R1_1_P`, `DSI_R1_1_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.6 mm of 39.2 mm; 3.9 mm are allowed |
| Delay | 257 ps along the tracks |
| Length of each track | `DSI_R1_1_P` 39.36 mm, `DSI_R1_1_N` 39.10 mm: 0.26 mm apart, 1.8 ps |
| Vias | 8, not in the numbers; nor are 2.3 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In5.Cu (`+1V8`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 7.2 | 94.5 | -5.5 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.09 | 0.17 | – | 5.5 | 107.0 | +7.0 |
| 3 | In7.Cu | In6.Cu (`+1V1`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 3.4 | 96.2 | -3.8 |
| 4 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 2.7 | 95.2 | -4.8 |
| 5 | In7.Cu | In6.Cu (`+1V1`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 2.5 | 95.3 | -4.7 |
| 6 | In7.Cu | In6.Cu (`+1V1`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 2.3 | 88.7 | -11.3 |
| 7 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.09 | 0.16 | – | 2.1 | 95.3 | -4.7 |
| 8 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.09 | 0.16 | – | 2.0 | 105.6 | +5.6 |
| 9 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.09 | 0.17 | – | 1.4 | 96.2 | -3.8 |
| 10 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.09 | 0.15 | – | 1.3 | 104.1 | +4.1 |
| 11 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.08 | 0.09 | – | 1.2 | 88.7 | -11.3 |
| 12 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.09 | 0.15 | – | 0.8 | 94.3 | -5.6 |
|  | 20 shorter |  |  |  |  | 4.5 | 85 to 117 | 0.6 mm of them ✗ |

## Screen R port 2, pair 3

![Screen R port 2, pair 3: where it runs, and the cross-section most of it has](line11_Screen_R_port_2__pair_3.png)

*Screen R port 2, pair 3: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R2_3_P`, `DSI_R2_3_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.2 mm of 26.0 mm; 2.6 mm are allowed |
| Delay | 173 ps along the tracks |
| Length of each track | `DSI_R2_3_P` 26.04 mm, `DSI_R2_3_N` 25.89 mm: 0.15 mm apart, 1.1 ps |
| Vias | 4, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In7.Cu | In5.Cu (`+5V3`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 10.5 | 94.5 | -5.5 |
| 2 | In7.Cu | In6.Cu (`+0V95`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.17 | – | 6.2 | 96.2 | -3.8 |
| 3 | In7.Cu | In6.Cu (`+0V95`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 1.9 | 88.7 | -11.3 |
| 4 | In7.Cu | In6.Cu (`VBUS`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.09 | 0.16 | – | 1.1 | 95.3 | -4.7 |
| 5 | In7.Cu | In3.Cu (`GND`) 0.5692 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 1.1 | 95.2 | -4.8 |
| 6 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.9 | 102.4 | +2.4 |
| 7 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.12 | – | 0.6 | 100.4 | +0.4 |
|  | 17 shorter |  |  |  |  | 2.8 | 91 to 117 | 0.2 mm of them ✗ |

## Screen R port 2, pair 1

![Screen R port 2, pair 1: where it runs, and the cross-section most of it has](line12_Screen_R_port_2__pair_1.png)

*Screen R port 2, pair 1: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DSI_R2_1_P`, `DSI_R2_1_N` |
| Target | 100 Ω differential, within 12 % |
| Off target | 0.6 mm of 32.6 mm; 3.3 mm are allowed |
| Delay | 216 ps along the tracks |
| Length of each track | `DSI_R2_1_P` 32.68 mm, `DSI_R2_1_N` 32.62 mm: 0.07 mm apart, 0.5 ps |
| Vias | 6, not in the numbers; nor are 1.5 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.08 | 0.09 | – | 12.4 | 88.7 | -11.3 |
| 2 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.17 | – | 5.5 | 96.2 | -3.8 |
| 3 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.09 | 0.17 | – | 2.6 | 107.0 | +7.0 |
| 4 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.08 | 0.1 | – | 1.9 | 91.0 | -9.0 |
| 5 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.09 | 0.17 | – | 1.2 | 96.2 | -3.8 |
| 6 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.12 | – | 0.9 | 90.6 | -9.4 |
| 7 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.14 | – | 0.8 | 93.3 | -6.7 |
| 8 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.15 | – | 0.8 | 94.3 | -5.6 |
| 9 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | 0.16 | – | 0.7 | 95.3 | -4.7 |
| 10 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.13 | – | 0.7 | 102.4 | +2.4 |
| 11 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.12 | – | 0.7 | 100.4 | +0.4 |
| 12 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V1`) 0.277 mm below | 0.09 | 0.16 | – | 0.6 | 105.6 | +5.6 |
|  | 14 shorter |  |  |  |  | 2.5 | 85 to 117 | 0.6 mm of them ✗ |

## Memory clock (Efinix asks for 80 ohm, Q-58)

![Memory clock (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has](line13_Memory_clock__Efinix_asks_for_80_ohm__Q_58.png)

*Memory clock (Efinix asks for 80 ohm, Q-58): where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DDR_CK_P`, `DDR_CK_N` |
| Target | 90 Ω differential, within 12 % |
| Off target | 0.0 mm of 26.5 mm; 2.6 mm are allowed |
| Delay | 171 ps along the tracks |
| Length of each track | `DDR_CK_P` 26.19 mm, `DDR_CK_N` 26.82 mm: 0.63 mm apart, 4.4 ps |
| Vias | 10, not in the numbers; nor are 2.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V8`) 0.1118 mm below | 0.08 | 0.09 | – | 16.2 | 88.7 | -1.4 |
| 2 | In7.Cu | In5.Cu (`+1V1`) 0.277 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 2.8 | 94.5 | +5.0 |
| 3 | In7.Cu | In6.Cu (`VBAT`) 0.1118 mm above, In8.Cu (`GND`) 0.15 mm below | 0.08 | 0.09 | – | 2.7 | 88.7 | -1.4 |
| 4 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V1`) 0.1118 mm below | 0.08 | 0.1 | – | 0.8 | 91.0 | +1.1 |
| 5 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V1`) 0.1118 mm below | 0.09 | 0.09 | – | 0.8 | 85.1 | -5.4 |
| 6 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In8.Cu (`GND`) 0.5692 mm below | 0.08 | 0.09 | – | 0.8 | 95.2 | +5.8 |
|  | 2 shorter |  |  |  |  | 0.4 | 87 to 99 |  |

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
| 1 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.08 | 0.09 | 0.1 | 2.2 | 92.2 | +2.5 |
| 2 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.08 | 0.09 | – | 2.0 | 95.8 | +6.5 |
| 3 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | 0.09 | 0.1 | 0.7 | 89.2 | -0.9 |
|  | 6 shorter |  |  |  |  | 1.3 | 91 to 105 | 0.4 mm of them ✗ |

## Memory data (Efinix asks for 40 ohm, Q-58)

![Memory data (Efinix asks for 40 ohm, Q-58): where it runs, and the cross-section most of it has](line15_Memory_data__Efinix_asks_for_40_ohm__Q_58.png)

*Memory data (Efinix asks for 40 ohm, Q-58): where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `DDR_CA0`, `DDR_DQ0_A`, `DDR_DQ8_B` |
| Target | 56 Ω, within 20 % |
| Off target | 0.0 mm of 37.3 mm; 3.7 mm are allowed |
| Delay | 231 ps along the tracks |
| Vias | 6, not in the numbers; nor are 2.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Pour beside it (mm) | Length (mm) | Ω | Off target (%) |
|---|---|---|---|---|---|---|---|
| 1 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In6.Cu (`+1V8`) 0.277 mm below | 0.09 | – | 7.6 | 61.8 | +10.4 |
| 2 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In5.Cu (`+1V1`) 0.1118 mm below | 0.09 | – | 7.3 | 51.5 | -8.1 |
| 3 | F.Cu | In1.Cu (`GND`) 0.0964 mm below | 0.09 | – | 6.6 | 61.8 | +10.4 |
| 4 | In2.Cu | In1.Cu (`GND`) 0.15 mm above, In3.Cu (`GND`) 0.1118 mm below | 0.09 | – | 6.2 | 51.5 | -8.1 |
| 5 | In4.Cu | In3.Cu (`GND`) 0.15 mm above, In8.Cu (`GND`) 0.5692 mm below | 0.09 | – | 3.4 | 65.7 | +17.4 |
| 6 | B.Cu | In10.Cu (`GND`) 0.0964 mm above | 0.09 | – | 3.1 | 61.8 | +10.4 |
|  | 1 shorter |  |  |  | 0.2 | 58 to 58 |  |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `689a39af781d344b9aa7d782700cb8f6f6d5fa51aed79119760f4286bf5955c4` |
| Board commit | `a67b08b26c3e2c4bb881518a96707a6b88e3a240`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `4a62d9acc4f73306…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance main-board.kicad_pcb` |
| Run at | 2026-12-26 01:42:31 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

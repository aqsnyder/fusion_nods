# Camera sensor board, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `sensor-board_top.svg` and `sensor-board_bottom.svg`. `sensor-board_assembly.html` shows them beside this list.

- The board takes 68 parts.
- 1 place stays empty on every board (DNP).
- Solder the bottom side first and test it without U1: see Bring-up in the board's README.
- U1 goes on last, by reflow with a profile for its glass. It cannot be soldered by hand.

## Order of the rows

The rows are sorted for kitting and for finding a part. The top side comes first, then the bottom. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | IMX585AAMJ1-C | IMX585-AAMJ1 | Sony_LGA-122_20x16.8mm_P1.5mm | Top | U1 | 1 | One reflow only, within 72 hours of opening its bag: peak 240 ±5 °C, 10 to 30 s above 230 °C. No X-ray, it can damage the sensor. Leave the tape on the glass. |
| 2 | GRM155Z71A105KE01D | 1u | 0402 | Bottom | C1-C3, C50, C54, C60, C67, C68, C70 | 9 |  |
| 3 | GRM155C80J475MEAAD | 4u7 | 0402 | Bottom | C4 | 1 |  |
| 4 | GRM155C80J106ME11D | 10u 6.3V | 0402 | Bottom | C10, C15, C18, C20, C22, C30, C31, C69 | 8 |  |
| 5 | GRM155R71H103KA88D | 10n | 0402 | Bottom | C11-C14, C16, C17, C19, C21, C23, C51-C53, C55 | 13 |  |
| 6 | GRM155R71C104KA88D | 100n | 0402 | Bottom | C32-C41, C65 | 11 |  |
| 7 | GRM155R71C474KE01D | 470n | 0402 | Bottom | C61 | 1 |  |
| 8 | GRM155R71A224KE01D | 220n | 0402 | Bottom | C62 | 1 |  |
| 9 | GRM1555C1H121JA01D | 120p | 0402 | Bottom | C66 | 1 |  |
| 10 | ERJ-2RKF1002X | 10k | 0402 | Bottom | R1, R7 | 2 | R1: Sync slave strap. |
| 11 | ERJ-2RKF33R0X | 33R | 0402 | Bottom | R3, R4 | 2 |  |
| 12 | ERJ-2RKF2201X | 2k2 | 0402 | Bottom | R5, R6 | 2 |  |
| 13 | ERJ-2RKF1003X | 100k | 0402 | Bottom | R10, R13, R15 | 3 |  |
| 14 | ERJ-2RKF8202X | 82k | 0402 | Bottom | R11 | 1 |  |
| 15 | ERJ-2RKF4702X | 47k | 0402 | Bottom | R12 | 1 |  |
| 16 | ERJ-2RKF8252X | 82k5 | 0402 | Bottom | R14 | 1 |  |
| 17 | TPS7A2018PDQNR | TPS7A2018 | Texas_DQN0004A_X2SON-4_1x1mm | Bottom | U3 | 1 |  |
| 18 | TPS7A2033PDQNR | TPS7A2033 | Texas_DQN0004A_X2SON-4_1x1mm | Bottom | U4 | 1 |  |
| 19 | BAT54XV2T1G | BAT54XV2 | D_SOD-523 | Bottom | D1, D2 | 2 |  |
| 20 | CL10X226MQ8QRWC | 22u 6.3V | 0603 | Bottom | C63 | 1 |  |
| 21 | GRM188C81C106MA73D | 10u | 0603 | Bottom | C64 | 1 |  |
| 22 | BLM18KG121TN1D | 120R 3A | 0603 | Bottom | FB1 | 1 |  |
| 23 | TPS62824ADMQR | TPS62824A | Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm | Bottom | U2 | 1 |  |
| 24 | DFE201610E-R47M=P2 | 470n | L_Murata_DFE201610P | Bottom | L1 | 1 |  |
| 25 | FH26W-39S-0.3SHW(60) | TO BOARD A | Hirose_FH26-39S-0.3SHW_2Rows-39Pins-1MP_P0.60mm_Horizontal | Bottom | J1 | 1 | The flex enters from the board's edge, contacts toward the board. |

**Not fitted (DNP): these places stay empty**

| References | Value | Part number | Package | Side | Note |
| --- | --- | --- | --- | --- | --- |
| R2 | 10k | ERJ-2RKF1002X | 0402 | Bottom | Sync master strap. Fit it instead of R1, never with it. |

No part goes on: 5 test points, 4 mounting holes, 4 fiducials.

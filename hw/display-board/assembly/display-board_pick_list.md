# Display board, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `display-board_top.svg`. `display-board_assembly.html` shows them beside this list.

- The board takes 71 parts.
- Nothing has been ordered. This is for revision 0.1. Two boards go into a goggle.
- All parts are on the front. The back stays bare: three soft heat pads press on it in the pod.
- No screen goes on before the first power-up in the README has been done without one.

## Order of the rows

The rows are sorted for kitting and for finding a part. The front side comes first, then the back. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order. Fit J2 and J1 last.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GRM155R71C104KA88D | 100n | 0402 | Front | C2, C4, C5 | 3 |  |
| 2 | GRM155R61A105KE15D | 1u | 0402 | Front | C3, C13, C23, C42-C45, C51-C58 | 15 |  |
| 3 | GRM155R61A225KE95D | 2u2 | 0402 | Front | C40, C41, C46-C48 | 5 |  |
| 4 | GRM155R60J475ME47D | 4u7 | 0402 | Front | C49, C50 | 2 |  |
| 5 | ERJ-2RKF4702X | 47k | 0402 | Front | R1 | 1 |  |
| 6 | ERJ-2RKF1003X | 100k | 0402 | Front | R2-R7, R11, R32 | 8 |  |
| 7 | ERJ-2RKF4701X | 4k7 | 0402 | Front | R8, R9 | 2 |  |
| 8 | ERJ-2RKF2003X | 200k | 0402 | Front | R10 | 1 |  |
| 9 | ERA-2AEB6812X | 68k1 0.1% | 0402 | Front | R20 | 1 | They set +5.9 V, which has only 0.1 V of room either way. Fit the 0.1 % parts named, nothing looser. |
| 10 | ERA-2AEB1072X | 10k7 0.1% | 0402 | Front | R21 | 1 | They set +5.9 V, which has only 0.1 V of room either way. Fit the 0.1 % parts named, nothing looser. |
| 11 | ERJ-2RKF7322X | 73k2 | 0402 | Front | R22 | 1 |  |
| 12 | ERJ-2RKF1002X | 10k | 0402 | Front | R23, R30 | 2 |  |
| 13 | ERJ-2RKF3243X | 324k | 0402 | Front | R24 | 1 |  |
| 14 | ERJ-2RKF1213X | 121k | 0402 | Front | R25 | 1 |  |
| 15 | ERJ-2RKF2201X | 2k2 | 0402 | Front | R26 | 1 |  |
| 16 | ERJ-2RKF33R0X | 33R | 0402 | Front | R31 | 1 |  |
| 17 | RB521CS30L,315 | RB521CS30L | D_SOD-882 | Front | D3 | 1 |  |
| 18 | D8V0L1B2LP-7B | D8V0L1B2LP | D_SOD-882 | Front | D4 | 1 |  |
| 19 | GRM188R61A106KE69D | 10u | 0603 | Front | C10-C12, C20, C22 | 5 |  |
| 20 | GRM188R61C106KAALD | 10u 16V | 0603 | Front | C14, C21, C24, C25 | 4 |  |
| 21 | DMG1012T-7 | DMG1012T | SOT-523 | Front | Q1, Q2 | 2 |  |
| 22 | TPS62A01ADRLR | TPS62A01A | SOT-563 | Front | U2 | 1 |  |
| 23 | GRM21BR61A226ME44L | 22u | 0805 | Front | C1 | 1 |  |
| 24 | SN74LVC1G11DCKR | 74LVC1G11 | SOT-363_SC-70-6 | Front | U5 | 1 |  |
| 25 | SN74LVC1G17DCKR | 74LVC1G17 | SOT-353_SC-70-5 | Front | U6 | 1 |  |
| 26 | DFE201610E-1R0M=P2 | 1u | L_Murata_DFE201610P | Front | L1 | 1 |  |
| 27 | TLV76701DRVR | TLV76701 | WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm | Front | U4 | 1 |  |
| 28 | LM27761DSGR | LM27761 | Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm | Front | U7 | 1 |  |
| 29 | LM3880MF-1AB/NOPB | LM3880-1AB | SOT-23-6 | Front | U1 | 1 |  |
| 30 | TLV61046ADBVR | TLV61046A | SOT-23-6 | Front | U3 | 1 |  |
| 31 | DFE252012F-4R7M=P2 | 4u7 | L_1008_2520Metric | Front | L2 | 1 |  |
| 32 | FF0881SA1 | SCREEN | JAE_FF0881SA1_2Rows-81Pins_P0.40mm_Horizontal | Front | J2 | 1 | The contacts are 0.2 mm wide on 0.4 mm pitch in two rows. Look for bridges before the first power-up. |
| 33 | 20682-030E-02 | TO BOARD A | IPEX_CABLINE-CA-II_20682-030E-02 | Front | J1 | 1 | The shell's pads carry the pull of the cable: check that all 13 are wetted. |

No part goes on: 6 test points, 4 mounting holes, 3 fiducials.

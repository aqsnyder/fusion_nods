# Buttons and IR driver, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `ui-board_top.svg` and `ui-board_bottom.svg`. `ui-board_assembly.html` shows them beside this list.

- The board takes 51 parts.
- Nothing has been ordered. This is for revision 0.1.
- The outer side has the buttons, the inner side the drivers and both connectors. Reflow the inner side first and the buttons last.
- The soft heat pad to the housing (part FN-115) lies over U1, U2, L1 and L2 on the inner side. Leave no solder balls or wires there.

## Order of the rows

The rows are sorted for kitting and for finding a part. The outer side comes first, then the inner. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order. Fit J1 and J2 last on the inner side, and the buttons last on the outer side.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GRM155R61A105KE15D | 1u | 0402 | Outer | C3 | 1 |  |
| 2 | GRM155R71C104KA88D | 100n | 0402 | Outer, Inner | C4-C7, C21, C22, C31, C32 | 8 |  |
| 3 | ERJ-2RKF1003X | 100k | 0402 | Outer, Inner | R1, R21, R24, R31, R34 | 5 |  |
| 4 | ERJ-2RKF1002X | 10k | 0402 | Outer, Inner | R2, R3, R5, R7, R23, R33 | 6 |  |
| 5 | ERJ-2RKF1001X | 1k | 0402 | Outer | R4, R6, R8 | 3 |  |
| 6 | 0467003.NR | 3A | 0603 | Outer | F1 | 1 | 3 A fuse in the battery line. |
| 7 | GRM21BR61E226ME44L | 22u 25V | 0805 | Outer | C1, C2 | 2 |  |
| 8 | SKQGAFE010 | FRONT / REAR / LOWER | SW_SPST_SKQG_WithStem | Outer | SW1-SW3 | 3 | Do not wash the board after these are fitted, unless Alps's data sheet allows it. |
| 9 | GRM155R71H104KE14D | 100n 50V | 0402 | Inner | C24, C25, C34, C35 | 4 |  |
| 10 | ERJ-2RKF1202X | 12k | 0402 | Inner | R22, R32 | 2 |  |
| 11 | GRM188R61E106MA73D | 10u 25V | 0603 | Inner | C23, C26, C33, C36 | 4 |  |
| 12 | ERJ-3BSFR11V | 0R11 | 0603 | Inner | R25, R35 | 2 | Sense resistors, 0.11 Ω. They set the LED current: never fit a lower value. |
| 13 | SN74LV1T08DCKR | 74LV1T08 | SOT-353_SC-70-5 | Inner | U3, U4 | 2 |  |
| 14 | SN74LVC1G3157DCKR | 74LVC1G3157 | SOT-363_SC-70-6 | Inner | U5, U6 | 2 |  |
| 15 | TPS92200D1DDCR | TPS92200D1 | SOT-23-6 | Inner | U1, U2 | 2 |  |
| 16 | DFE252012F-4R7M=P2 | 4u7 | L_1008_2520Metric | Inner | L1, L2 | 2 |  |
| 17 | 0781715006 | LEDS | Molex_Pico-EZmate_78171-0006 | Inner | J2 | 1 | The footprint is KiCad's 5-way made one pitch wider. Check it against Molex's drawing before you order boards. |
| 18 | FH12-20S-0.5SH(55) | TO BOARD A | Hirose_FH12-20S-0.5SH_1x20-1MP_P0.50mm_Horizontal | Inner | J1 | 1 | The flat cable goes in from the lower edge. |

No part goes on: 5 test points, 4 mounting holes, 3 fiducials.

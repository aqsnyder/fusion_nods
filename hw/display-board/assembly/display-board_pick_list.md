# Display board, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `display-board_top.svg`. `display-board_assembly.html` shows them beside this list.

- The board takes 104 parts.
- Nothing has been ordered. This is for revision 0.1. Two boards go into a goggle.
- All parts are on the front. The back stays bare: three soft heat pads press on it in the pod.
- No screen goes on before the first power-up in the README has been done without one.

## Order of the rows

The rows are sorted for kitting and for finding a part. The front side comes first, then the back. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order. Fit J2 and J1 last.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GRM155Z71A105KE01D | 1u | 0402 | Front | C1, C6, C13, C23, C42-C45, C51-C58 | 16 |  |
| 2 | GRM155R71C104KA88D | 100n | 0402 | Front | C2, C4, C5, C7, C8, C66, C67 | 7 |  |
| 3 | GRM155R71C474KE01D | 470n | 0402 | Front | C3 | 1 |  |
| 4 | GRM1555C1E103JE01D | 10n C0G | 0402 | Front | C9, C65 | 2 |  |
| 5 | GRM155C81C225KE11D | 2u2 | 0402 | Front | C40, C41, C46-C48 | 5 |  |
| 6 | GRM155C80J475MEAAD | 4u7 | 0402 | Front | C49, C50 | 2 |  |
| 7 | ERJ-2RKF1202X | 12k | 0402 | Front | R1 | 1 |  |
| 8 | ERJ-2RKF1003X | 100k | 0402 | Front | R2-R4, R6, R7, R11, R14, R15, R19, R29, R32 | 11 |  |
| 9 | ERJ-2RKF4702X | 47k | 0402 | Front | R5, R17, R18, R34 | 4 |  |
| 10 | ERJ-2RKF4701X | 4k7 | 0402 | Front | R8, R9 | 2 |  |
| 11 | ERJ-2RKF2003X | 200k | 0402 | Front | R10 | 1 |  |
| 12 | ERJ-2RKF9762X | 97k6 | 0402 | Front | R12 | 1 |  |
| 13 | ERJ-2RKF1002X | 10k | 0402 | Front | R13, R23, R30 | 3 |  |
| 14 | ERJ-2RKF2201X | 2k2 | 0402 | Front | R16, R26 | 2 |  |
| 15 | ERA-2AEB6812X | 68k1 0.1% | 0402 | Front | R20 | 1 | They set +5.9 V, which has only 0.1 V of room either way. Fit the 0.1 % parts named, nothing looser. |
| 16 | ERA-2AEB1072X | 10k7 0.1% | 0402 | Front | R21 | 1 | They set +5.9 V, which has only 0.1 V of room either way. Fit the 0.1 % parts named, nothing looser. |
| 17 | ERJ-2RKF7322X | 73k2 | 0402 | Front | R22 | 1 |  |
| 18 | ERJ-2RKF3243X | 324k | 0402 | Front | R24 | 1 |  |
| 19 | ERJ-2RKF1213X | 121k | 0402 | Front | R25, R33 | 2 |  |
| 20 | ERJ-2RKF22R0X | 22R | 0402 | Front | R27, R28 | 2 |  |
| 21 | ERJ-2RKF3321X | 3k32 | 0402 | Front | R35 | 1 |  |
| 22 | RB521CS30L,315 | RB521CS30L | D_SOD-882 | Front | D1-D3 | 3 |  |
| 23 | D8V0L1B2LP-7B | D8V0L1B2LP | D_SOD-882 | Front | D4 | 1 |  |
| 24 | GRM188C81C106MA73D | 10u | 0603 | Front | C10-C12, C14, C20-C22, C24, C25 | 9 |  |
| 25 | DMG1012T-7 | DMG1012T | SOT-523 | Front | Q1, Q2 | 2 |  |
| 26 | SSM6L36FE,LM | SSM6L36FE | SOT-563 | Front | Q3, Q4 | 2 |  |
| 27 | TPS62A01ADRLR | TPS62A01A | SOT-563 | Front | U2 | 1 |  |
| 28 | SHT40-AD1B-R2 | SHT40 | DFN-4 | Front | U11 | 1 |  |
| 29 | SN74LVC1G11DCKR | 74LVC1G11 | SOT-363_SC-70-6 | Front | U5 | 1 |  |
| 30 | SN74LVC1G17DCKR | 74LVC1G17 | SOT-353_SC-70-5 | Front | U6 | 1 |  |
| 31 | DFE201610E-1R0M=P2 | 1u | L_Murata_DFE201610P | Front | L1 | 1 |  |
| 32 | TLV76701DRVR | TLV76701 | WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm | Front | U4 | 1 |  |
| 33 | LM27761DSGR | LM27761 | Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm | Front | U7 | 1 |  |
| 34 | TPS259472ARPWR | TPS259472A | Texas_RPW0010A_VQFN-HR-10_2x2mm | Front | U10 | 1 |  |
| 35 | LM3880MF-1AB/NOPB | LM3880-1AB | SOT-23-6 | Front | U1 | 1 |  |
| 36 | TLV61046ADBVR | TLV61046A | SOT-23-6 | Front | U3 | 1 |  |
| 37 | TPS3808EG01DBVR | TPS3808EG01 | SOT-23-6 | Front | U8, U9 | 2 |  |
| 38 | DFE252012F-4R7M=P2 | 4u7 | L_1008_2520Metric | Front | L2 | 1 |  |
| 39 | T520A107M006ATE045 | 100u | CP_EIA-3216-18_Kemet-A | Front | C60-C64 | 5 | C60, C61: Polarised. The bar on the part is plus and faces the middle of the board. The tallest parts here: 2.1 mm. |
| 40 | FF0881SA1 | SCREEN | JAE_FF0881SA1_2Rows-81Pins_P0.40mm_Horizontal | Front | J2 | 1 | The contacts are 0.2 mm wide on 0.4 mm pitch in two rows. Look for bridges before the first power-up. |
| 41 | 20682-030E-02 | TO BOARD A | IPEX_CABLINE-CA-II_20682-030E-02 | Front | J1 | 1 | The shell's pads carry the pull of the cable: check that all 13 are wetted. |

No part goes on: 8 test points, 4 mounting holes, 3 fiducials.

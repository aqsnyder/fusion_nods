# Main board, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `main-board_top.svg` and `main-board_bottom.svg`. `main-board_assembly.html` shows them beside this list.

- The board takes 238 parts.
- Bottom side first (connectors, flash, small parts), then the top side with the two BGAs, so that the BGAs see the last reflow.
- The vias in the pads are filled and plated over. Refuse boards with open ones: they would drain the solder from the balls.
- The microcontroller, the flash and the FPGA are blank. See the bring-up order in the README before any power is applied.

## Order of the rows

The rows are sorted for kitting and for finding a part. The top side comes first, then the bottom. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GRM155R71C104KA88D | 100n | 0402 | Top, Bottom | C1, C7, C13, C17-C19, C90-C92, C96-C98 | 12 |  |
| 2 | GRM155R71E103KA01D | 10n | 0402 | Top | C2 | 1 |  |
| 3 | GRM155Z71A105KE01D | 1u | 0402 | Top, Bottom | C9, C11, C12, C14, C87-C89, C94, C95 | 9 |  |
| 4 | GRM155R71H472KA01D | 4n7 | 0402 | Top, Bottom | C23, C33, C43, C53, C63, C83 | 6 |  |
| 5 | BLM15PG100SN1D | 10R 1A | 0402 | Top, Bottom | FB2-FB4 | 3 |  |
| 6 | ERJ-2RKF5101X | 5k1 | 0402 | Top | R1, R2 | 2 |  |
| 7 | ERJ-2RKF1003X | 100k | 0402 | Top, Bottom | R3, R5, R8, R10-R14, R16-R18, R31, R41, R61 | 14 |  |
| 8 | ERJ-2RKF1002X | 10k | 0402 | Top, Bottom | R7, R15, R71, R100-R104, R107-R116, R120 | 19 |  |
| 9 | ERJ-2RKF4022X | 40k2 | 0402 | Top | R9 | 1 |  |
| 10 | ERJ-2GE0R00X | 0R | 0402 | Top, Bottom | R20, R30, R40, R60, R70 | 5 |  |
| 11 | ERA-2AEB1072X | 10k7 0.1% | 0402 | Top | R21 | 1 | 0.1 %: they set the thermal core's supply to 3.398 V. No 1 % part in their place. |
| 12 | ERJ-2RKF6042X | 60k4 | 0402 | Top | R32 | 1 |  |
| 13 | ERJ-2RKF4322X | 43k2 | 0402 | Top | R42 | 1 |  |
| 14 | ERJ-2RKF2612X | 26k1 | 0402 | Top | R50, R80 | 2 |  |
| 15 | ERJ-2RKF2102X | 21k | 0402 | Top | R51 | 1 |  |
| 16 | ERJ-2RKF8662X | 86k6 | 0402 | Top | R62 | 1 |  |
| 17 | ERJ-2RKF7872X | 78k7 | 0402 | Top | R72 | 1 |  |
| 18 | ERJ-2RKF33R0X | 33R | 0402 | Top, Bottom | R118, R119 | 2 |  |
| 19 | ERJ-2RKF2201X | 2k2 | 0402 | Top, Bottom | R121-R126 | 6 |  |
| 20 | ERJ-2RKF1000X | 100R | 0402 | Top | R127, R128 | 2 |  |
| 21 | BAT54XV2T1G | BAT54XV2 | D_SOD-523 | Top | D2 | 1 |  |
| 22 | C0603C105K3RACTU | 1u 25V | 0603 | Top, Bottom | C3, C4 | 2 |  |
| 23 | GRM188C81C106MA73D | 10u | 0603 | Top, Bottom | C15, C16, C110-C113, C135, C136, C147, C148, C169, C170, C175 | 13 |  |
| 24 | CL10X226MQ8QRWC | 22u 6V3 | 0603 | Top, Bottom | C124, C125, C153, C158 | 4 |  |
| 25 | BLM18KG260TN1D | 26R 6A | 0603 | Top | FB1 | 1 |  |
| 26 | GRM21BZ71E106KE15L | 10u 25V | 0805 | Top, Bottom | C5, C6, C20, C30, C40, C50, C60, C62, C70, C80 | 10 |  |
| 27 | GRM21BC81C226ME44L | 22u | 0805 | Top, Bottom | C10, C21, C22, C31, C32, C41, C42, C51, C52, C61, C71, C72, C81, C82 | 14 |  |
| 28 | TPS22919DCKR | TPS22919 | SOT-363_SC-70-6 | Top, Bottom | U14-U16, U18 | 4 |  |
| 29 | TS3USB30ERSWR | TS3USB30E | Texas_RSW0010A_UQFN-10_1.4x1.8mm_P0.4mm | Top | U20 | 1 |  |
| 30 | TPS22918DBVR | TPS22918 | SOT-23-6 | Top | U17 | 1 |  |
| 31 | USBLC6-2SC6 | USBLC6-2SC6 | SOT-23-6 | Top | U21 | 1 |  |
| 32 | TPS2121RUXR | TPS2121 | Texas_RUX0012A_VQFN-HR-12_2x2.5mm | Top | U13 | 1 |  |
| 33 | LSM6DSV16XTR | LSM6DSV16X | LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y | Top | U5 | 1 |  |
| 34 | TPSM82903SISR | TPSM82903 | Texas_SIS0011A_uSiP-11_3x2.8mm | Top | U6-U12 | 7 | Pin 1 at the black pad. U7 to U10 stand the other way round from U6, U11 and U12. |
| 35 | LMK1C1102PWR | LMK1C1102 | TSSOP-8_4.4x3mm_P0.65mm | Top | U22 | 1 |  |
| 36 | 78171-5006 | BATTERY | Molex_Pico-EZmate_78171-0006 | Top | J1 | 1 |  |
| 37 | STM32G474CEU6 | STM32G474CEU6 | QFN48 | Top | U4 | 1 |  |
| 38 | FH12-20S-0.5SH(55) | BUTTONS, LIGHT | Hirose_FH12-20S-0.5SH_1x20-1MP_P0.50mm_Horizontal | Top | J3 | 1 |  |
| 39 | IS43LQ32256B-053BLI | IS43LQ32256B | BGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm_ViaInPad | Top | U2 | 1 | Turned half round: ball A1 at the rear, wearer's right (black pad). BGA: reflow only, X-ray afterwards. |
| 40 | TI180J484I3 | TI180J484I3 | LFBGA-484_18x18mm_Layout22x22_P0.8mm_ViaInPad | Top | U1 | 1 | Ball A1 at the front edge, wearer's right (black pad). BGA: reflow only, X-ray afterwards. |
| 41 | GRM033C81A105ME05D | 1u 0201 | 0201 | Bottom | C100-C109, C114-C123, C126-C134, C137-C146, C149-C152, C154-C157, C159-C168, C171-C174 | 61 |  |
| 42 | GRM1555C1H221JA01D | 220p | 0402 | Bottom | C8 | 1 |  |
| 43 | C0402C473K3RACTU | 47n | 0402 | Bottom | C73 | 1 |  |
| 44 | ERJ-2RKF3903X | 390k | 0402 | Bottom | R4 | 1 |  |
| 45 | ERJ-2RKF4422X | 44k2 | 0402 | Bottom | R6 | 1 |  |
| 46 | RG1005P-4992-B-T5 | 49k9 0.1% | 0402 | Bottom | R22 | 1 | 0.1 %: they set the thermal core's supply to 3.398 V. No 1 % part in their place. |
| 47 | ERJ-2RKF6192X | 61k9 | 0402 | Bottom | R81 | 1 |  |
| 48 | ERJ-2RKF2400X | 240R | 0402 | Bottom | R105, R106 | 2 |  |
| 49 | GRM188Z71A475KE15D | 4u7 | 0603 | Bottom | C93 | 1 |  |
| 50 | TPD2E2U06DRLR | TPD2E2U06 | SOT-553 | Bottom | U23 | 1 |  |
| 51 | SN74LV1T125DCKR | SN74LV1T125 | SOT-353_SC-70-5 | Bottom | U19 | 1 |  |
| 52 | SG-210STF 27.0000ML3 | 27 MHz | Oscillator_SMD_ECS_2520MV-xxx-xx-4Pin_2.5x2.0mm | Bottom | X1 | 1 |  |
| 53 | SMF9.0A | SMF9.0A | D_SMF | Bottom | D1 | 1 |  |
| 54 | W25Q128JWPIQ | W25Q128JW | WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4.3mm | Bottom | U3 | 1 | 1.8 V flash. A 3.3 V part of the same shape will not work. |
| 55 | FH26W-39S-0.3SHW(60) | CAMERA L / CAMERA R / THERMAL CORE | Hirose_FH26-39S-0.3SHW_2Rows-39Pins-1MP_P0.60mm_Horizontal | Bottom | J6-J8 | 3 | Mouth to the rear. No heat on the lever. |
| 56 | USB4105-GF-A | USB-C | USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal | Bottom | J2 | 1 | Four shell legs go through the board: solder them by hand if they are not filled after reflow. |
| 57 | 20682-030E-02 | SCREEN L / SCREEN R | IPEX_CABLINE-CA-II_20682-030E-02 | Bottom | J4, J5 | 2 | Stencil 0.12 mm, as I-PEX asks. Mouth to the rear. |

No part goes on: 20 test points, 7 mounting holes, 6 fiducials.

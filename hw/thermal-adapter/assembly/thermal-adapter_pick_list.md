# Thermal adapter, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `thermal-adapter_top.svg` and `thermal-adapter_bottom.svg`. `thermal-adapter_assembly.html` shows them beside this list.

- The board takes 78 parts.
- Nothing has been ordered. This is for revision 0.1, for a used Boson 320 on the bench.
- The parts side has the supplies, the buffers and the headers. J2 and the thermal core's decoupling are on the other side.
- J1 (0.4 mm pitch) and U1 (1.5 mm, no leads) need a stencil.

## Order of the rows

The rows are sorted for kitting and for finding a part. The parts side comes first, then the core. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order. Reflow the core side first (J2 and the capacitors), then the parts side, then the headers by hand.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GRM1555C1H102JA01D | 1n | 0402 | Parts | C6 | 1 |  |
| 2 | GRM155Z71A105KE01D | 1u | 0402 | Parts, Core | C9, C13, C14, C16 | 4 |  |
| 3 | GRM1555C1H221JA01D | 220p | 0402 | Parts | C10 | 1 | 220 pF: it sets the rise of the core's supply. A higher value makes it slower than the 1 ms FLIR allows. |
| 4 | GRM155R71C104KA88D | 100n | 0402 | Parts, Core | C17-C20, C24-C30 | 11 |  |
| 5 | ERJ-2RKF5101X | 5k1 | 0402 | Parts | R1, R2 | 2 |  |
| 6 | ERJ-2RKF1003X | 100k | 0402 | Parts | R3, R4, R6, R11, R22, R23 | 6 |  |
| 7 | ERJ-2RKF5602X | 56k | 0402 | Parts | R5 | 1 |  |
| 8 | RG1005P-4992-B-T5 | 49k9 0.1% | 0402 | Parts | R7 | 1 | 0.1 %: they set the core's supply to 3.398 V. No 1 % part in their place. |
| 9 | ERA-2AEB1072X | 10k7 0.1% | 0402 | Parts | R8 | 1 | 0.1 %: they set the core's supply to 3.398 V. No 1 % part in their place. |
| 10 | ERJ-2RKF1002X | 10k | 0402 | Parts | R9, R10, R15-R17, R19-R21, R25 | 9 |  |
| 11 | ERJ-2RKF1001X | 1k | 0402 | Parts | R12, R13 | 2 |  |
| 12 | ERJ-2RKF1000X | 100R | 0402 | Parts | R14, R18 | 2 |  |
| 13 | ERJ-2GE0R00X | 0R | 0402 | Parts | R24 | 1 |  |
| 14 | C0603C105K3RACTU | 1u 25V | 0603 | Parts | C1, C2 | 2 |  |
| 15 | GRM188C81C106MA73D | 10u | 0603 | Parts, Core | C3, C4, C12, C15 | 4 |  |
| 16 | 150060GS75000 | green | 0603 | Parts | D1 | 1 | Green: the core's supply is on. |
| 17 | BLM18KG121TN1D | 120R 3A | 0603 | Parts | FB1 | 1 |  |
| 18 | EXB-28V330JX | 33R | R_Array_Convex_4x0402 | Parts | RN1-RN6 | 6 |  |
| 19 | TPS62826ADMQR | TPS62826A | Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm | Parts | U1 | 1 |  |
| 20 | GRM21BC81C226ME44L | 22u | 0805 | Parts | C5, C7, C8, C11 | 4 |  |
| 21 | DFE201610E-R47M=P2 | 470n | L_Murata_DFE201610P | Parts | L1 | 1 |  |
| 22 | TPS25200DRVR | TPS25200 | WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm | Parts | U4 | 1 |  |
| 23 | TPS22918DBVR | TPS22918 | SOT-23-6 | Parts | U2 | 1 |  |
| 24 | TLV75518PDBVR | TLV75518 | SOT-23-5 | Parts | U3 | 1 |  |
| 25 | USBLC6-2SC6 | USBLC6-2SC6 | SOT-23-6 | Parts | U5 | 1 |  |
| 26 | SN74LVC1T45DBVR | SN74LVC1T45 | SOT-23-6 | Parts | U9, U10 | 2 |  |
| 27 | SN74LVC1G07DBVR | 74LVC1G07 | SOT-23-5 | Parts | U11 | 1 |  |
| 28 | SN74AVC8T245PWR | SN74AVC8T245 | TSSOP-24_4.4x7.8mm_P0.65mm | Parts | U6-U8 | 3 |  |
| 29 | DF40HC(4.0)-80DS-0.4V(51) | Boson / Boson+ | Hirose_DF40HC(4.0)-80DS-0.4V_Boson | Parts | J1 | 1 | Fits one way only for the core: compare the silkscreen 1, 2 and 79 with the core in hand before you solder it. |
| 30 | USB4105-GF-A | USB-C | USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal | Parts | J3 | 1 |  |
| 31 | 61300211121 | I CORE | PinHeader_1x02_P2.54mm_Vertical | Parts | JP3 | 1 | Headers, soldered by hand after reflow. Shunts: JP1 at USB, JP2 off for the first test, JP3 open. |
| 32 | 61300311121 | 5V: USB / HOST / CORE: ON / HOST | PinHeader_1x03_P2.54mm_Vertical | Parts | JP1, JP2 | 2 | Headers, soldered by hand after reflow. Shunts: JP1 at USB, JP2 off for the first test, JP3 open. |
| 33 | QTE-020-01-F-D-A | QTE-020-01-F-D-A | Samtec_QTE-020-01-x-D-A | Core | J2 | 1 | Goes onto QSE1 of Efinix's FMC to QSE card. Do not fit it before the card has been measured. |

No part goes on: 19 test point, bare pads, 2 solder jumpers, 2 slot for an M3 screws, 3 fiducials.

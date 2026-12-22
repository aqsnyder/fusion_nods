# Battery board, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `battery-board_top.svg` and `battery-board_bottom.svg`. `battery-board_assembly.html` shows them beside this list.

- The board takes 63 parts.
- Top side first (charger, USB-C and output), then the bottom side (fuse, FETs and gauge).
- Solder the cell wires last and in this order: W3 (cell -), W2 (middle), W1 (cell +).
- JP1 stays open for 8.4 V. Bridged, the charger stops at 8.2 V.

## Order of the rows

The rows are sorted for kitting and for finding a part. The top side comes first, then the bottom. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GRM155R71C104KA88D | 100n | 0402 | Top, Bottom | C6, C14-C21 | 9 |  |
| 2 | GRM155R71E103KA01D | 10n | 0402 | Top | C12 | 1 |  |
| 3 | ERJ-2RKF5101X | 5k1 | 0402 | Top, Bottom | R1, R2, R17, R18 | 4 |  |
| 4 | ERJ-2RKF3831X | 3k83 | 0402 | Top | R3 | 1 |  |
| 5 | ERJ-2RKF4420X | 442R | 0402 | Top | R4 | 1 |  |
| 6 | ERJ-2RKF5231X | 5k23 | 0402 | Top | R5 | 1 |  |
| 7 | ERJ-2RKF3012X | 30k1 | 0402 | Top | R6 | 1 |  |
| 8 | ERJ-2RKF2201X | 2k2 | 0402 | Top | R7 | 1 |  |
| 9 | ERJ-2RKF3833X | 383k | 0402 | Top | R8 | 1 |  |
| 10 | ERJ-2RKF1003X | 100k | 0402 | Top | R9 | 1 |  |
| 11 | ERJ-2RKF9090X | 909R | 0402 | Top | R10 | 1 |  |
| 12 | ERJ-2RKF1000X | 100R | 0402 | Top, Bottom | R11-R14, R21-R23 | 7 |  |
| 13 | ERJ-2GEJ5R1X | 5R1 | 0402 | Top | R20 | 1 |  |
| 14 | GRM188R71E105KA12D | 1u 25V | 0603 | Top, Bottom | C1, C11, C13, C23 | 4 |  |
| 15 | GRM188R61A475KE15D | 4u7 | 0603 | Top | C5 | 1 |  |
| 16 | 150060RS75000 | red | 0603 | Top | D3 | 1 | Cathode at the black pad. |
| 17 | TPD2E2U06DRLR | TPD2E2U06 | SOT-553 | Top | U4, U5 | 2 |  |
| 18 | GRM21BR61E106KA73L | 10u 25V | 0805 | Top | C2, C3 | 2 |  |
| 19 | TPS259571DSGR | TPS259571 | Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm | Top | U3 | 1 |  |
| 20 | SMF10A | SMF10A | D_SMF | Top | D1, D2 | 2 | Cathode band at the black pad. |
| 21 | GRM31CR61E226KE15L | 22u 25V | 1206 | Top | C7-C10 | 4 |  |
| 22 | BQ25886RGER | BQ25886 | Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm | Top | U1 | 1 | Pin 1 dot at the black pad. The pad under the part carries its heat: check for solder under it. |
| 23 | XAL4020-102MEC | 1u | L_Coilcraft_XAL4020-XXX | Top | L1 | 1 |  |
| 24 | SM06B-GHS-TB | HEAD UNIT | JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal | Top | J2 | 1 |  |
| 25 | USB4105-GF-A | USB-C | USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal | Top | J1 | 1 |  |
| 26 | GRM155R71E473KA88D | 47n | 0402 | Bottom | C4 | 1 |  |
| 27 | ERJ-2GEJ106X | 10M | 0402 | Bottom | R15, R16 | 2 |  |
| 28 | ERJ-2RKF10R0X | 10R | 0402 | Bottom | R19 | 1 |  |
| 29 | GRM188R61E225KA12D | 2u2 25V | 0603 | Bottom | C22 | 1 |  |
| 30 | CSS1206FT3L00 | 3m | 1206 | Bottom | R24 | 1 | Current sensing: no solder blobs on its inner edges. |
| 31 | BQ28Z610DRZR-R1 | BQ28Z610-R1 | Texas_DRZ0012A_VSON-12-1EP_4x2.5mm_P0.4mm | Bottom | U2 | 1 | Gives no output until it is configured (README, First power-up). |
| 32 | CSD17577Q3A | CSD17577Q3A | VSON-8_3.3x3.3mm_P0.65mm_NexFET | Bottom | Q1, Q2 | 2 | The large pad is the drain. Both drains face each other. |
| 33 | 0451005.MRL | 5A | Littelfuse_NANO2_451_453 | Bottom | F1 | 1 | Fitted before any cell is wired. |
| 34 | 103AT-2 | 10k 103AT-2 | Thermistor_Leads_P2.0mm | Bottom | TH1, TH2 | 2 | On leads, by hand, after reflow. Tape each bead to a cell. |

No part goes on: 7 test points, 1 solder jumper, 2 mounting holes, 3 fiducials, 3 cell wire pads.

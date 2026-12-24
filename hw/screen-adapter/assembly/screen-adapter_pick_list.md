# Screen adapter, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `screen-adapter_top.svg` and `screen-adapter_bottom.svg`. `screen-adapter_assembly.html` shows them beside this list.

- The board takes 23 parts.
- Nothing has been ordered. This is for revision 0.1. One adapter per screen board, for the bench only.
- Only J1 is on the kit side.
- J2 (0.4 mm pitch) and U1 (0.65 mm, no leads) need a stencil.

## Order of the rows

The rows are sorted for kitting and for finding a part. The parts side comes first, then the kit. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order. Reflow the kit side first (J1), then the parts side, then the headers by hand.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GRM155Z71A105KE01D | 1u | 0402 | Parts | C3, C4 | 2 |  |
| 2 | ERJ-2RKF5602X | 56k | 0402 | Parts | R1 | 1 | 56 k: it sets the electronic fuse's limit, 1.7 A. |
| 3 | ERJ-2RKF1003X | 100k | 0402 | Parts | R2, R4 | 2 |  |
| 4 | ERJ-2RKF1002X | 10k | 0402 | Parts | R3 | 1 |  |
| 5 | ERJ-2RKF1001X | 1k | 0402 | Parts | R5, R8, R9 | 3 |  |
| 6 | ERJ-2RKF2201X | 2k2 | 0402 | Parts | R6, R7 | 2 |  |
| 7 | C0603C105K3RACTU | 1u 25V | 0603 | Parts | C1 | 1 |  |
| 8 | GRM188C81C106MA73D | 10u | 0603 | Parts | C2 | 1 |  |
| 9 | 150060GS75000 | green | 0603 | Parts | D1 | 1 | Green: the screen board has its supply. |
| 10 | TPS25200DRVR | TPS25200 | WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm | Parts | U1 | 1 |  |
| 11 | TLV75518PDBVR | TLV75518 | SOT-23-5 | Parts | U2 | 1 |  |
| 12 | 20682-030E-02 | SCREEN CABLE | IPEX_CABLINE-CA-II_20682-030E-02 | Parts | J2 | 1 | The shell's pads carry the pull of the cable and the return current: check that all of them are wetted. |
| 13 | 61300311121 | BENCH SUPPLY / EN - RST / SDA - SCL / EXT / KIT / ON / OFF | PinHeader_1x03_P2.54mm_Vertical | Parts | J3-J5, JP1, JP2 | 5 | Headers, soldered by hand after reflow. Shunts: JP1 at EXT, JP2 at OFF for the first test. |
| 14 | QTE-020-01-F-D-A | QTE-020-01-F-D-A | Samtec_QTE-020-01-x-D-A | Kit | J1 | 1 | Goes onto P3 or P4 of Efinix's kit. Hold a bare board beside the kit before you solder it: the board has to reach out over the kit's edge. |

No part goes on: 5 test point, bare pads, 1 solder jumper, 2 slot for an M3 screws, 3 fiducials.

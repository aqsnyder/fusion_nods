# Thermal flex, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `thermal-flex_top.svg`. `thermal-flex_assembly.html` shows them beside this list.

- The board takes 8 parts.
- Nothing has been ordered. This is for revision 0.1.
- All parts are on one side, over the FR4 stiffener. The tail is bare copper.
- Bend it over a 2.4 mm pin before it goes into the goggle. It is made to be bent once.

## Order of the rows

The rows are sorted for kitting and for finding a part. The parts side comes first, then the stiffener. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order. Hold the flex flat on its stiffener in a carrier for the reflow.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GRM155R60J106ME15D | 10u | 0402 | Parts | C1, C2 | 2 |  |
| 2 | GRM155R71C104KA88D | 100n | 0402 | Parts | C3 | 1 |  |
| 3 | ERJ-2RKF1002X | 10k | 0402 | Parts | R1, R3 | 2 | Two dividers that hold UART_SIN and pin 58 at 1.80 V. Never change one alone: no core pin may see more than 1.98 V. |
| 4 | ERJ-2RKF1202X | 12k | 0402 | Parts | R2, R4 | 2 | Two dividers that hold UART_SIN and pin 58 at 1.80 V. Never change one alone: no core pin may see more than 1.98 V. |
| 5 | DF40C-80DS-0.4V(51) | Boson+ / Boson | Hirose_DF40C-80DS-0.4V_Boson | Parts | J1 | 1 | Check pin 1 against a real core before you fit it: 3.3 V belongs on pads 2, 4, 6 and 8. |

No part goes on: 1 other footprint.

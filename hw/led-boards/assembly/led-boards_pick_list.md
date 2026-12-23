# LED boards, Rev 0.1: pick list

Written by `kicad-assembly` from the board, the schematic and `assembly.json`. Do not edit it: change those and run the tool again. The drawings are `led-boards_top.svg`. `led-boards_assembly.html` shows them beside this list.

- The board takes 4 parts.
- 1 place stays empty on every board (DNP).
- Nothing has been ordered. This is for revision 0.1.
- Three boards in one file: flood left, flood right and spot, one of each per goggle.
- Infrared LEDs give no visible sign that they are on. Never look into one: use a camera.

## Order of the rows

The rows are sorted for kitting and for finding a part. The top side comes first, then the bottom. On each side the surface-mount parts run from the smallest body to the largest, and the through-hole parts come last. Rows of one body size are in reference order. Solder the wires after the boards have been bonded to the housing.

## Parts

| Row | Part number | Value | Package | Side | References | Quantity | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | NCU15XH103F60RC | 10k B3380 | 0402 | Top | RT1 | 1 | Thermistor, on the left flood board only. |
| 2 | Q65115A4813 | SFH 4715B | OSRAM_OSLON-Black_SFH4715B_3.75x3.75mm | Top | D1-D3 | 3 | Infrared, 858 nm. The two marks on top of the package point to the wires; the cathode is then at the - pad. |

**Not fitted (DNP): these places stay empty**

| References | Value | Part number | Package | Side | Note |
| --- | --- | --- | --- | --- | --- |
| RT2 | 10k B3380 | NCU15XH103F60RC | 0402 | Top | Stays empty: the right flood board is the same as the left one. |

No part goes on: 10 wire pads.

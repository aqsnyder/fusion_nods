# Register map

Made by gateware/regs/make.py from registers.csv, status.csv and tables.csv. Don't edit it.

The microcontroller writes 32-bit words to 20-bit addresses. The upper four bits choose a block: 0 the registers, the others a table.

| Address | Register | Bits | Starts as | Meaning |
|---|---|---|---|---|
| `0x00000` | `CTRL` | 8 | 0x00 | Bit 0 runs the picture, 1 shows the heat, 2 draws only its outline, 3 uses AGC_LO and AGC_SHIFT. Bits 4, 5 and 6 say that the left camera, the right camera and the thermal core have power: until then their sync lines stay low. Bit 7: the cameras add 2 x 2 pixels and send half the rows and columns |
| `0x00001` | `FRAME` | 22 | 2475000 | Clocks in a frame, 60 Hz at 148.5 MHz |
| `0x00002` | `CAM_AT` | 22 | 0 | Clock of the frame at which the cameras begin |
| `0x00003` | `HEAT_AT` | 22 | 0 | Clock at which the thermal core's sync rises |
| `0x00004` | `SCR_LEFT` | 22 | 0 | Clock at which the left screen's frame begins |
| `0x00005` | `SCR_RIGHT` | 22 | 0 | The same on the right |
| `0x00006` | `CAM_ROW` | 12 | 1100 | Clocks in a camera row, or in half a row when the cameras add 2 x 2 pixels |
| `0x00007` | `SCR_ROW` | 12 | 1387 | Clocks in a screen row |
| `0x00008` | `OUT_AFTER` | 12 | 850 | Clocks from the start of a row's calculation to its first pixel on the link |
| `0x00009` | `BLACK` | 12 | 200 | Black level of the cameras, taken off every pixel |
| `0x0000a` | `HOT` | 12 | 64 | How far a single pixel must stand out before it counts as a hot one. 4095 is off |
| `0x0000b` | `SMOOTH` | 8 | 0 | Night filter: share of each neighbour in 1/256. 0 is off, 64 is 1-2-1, 85 the mean of 3 x 3 |
| `0x0000c` | `GAIN` | 12 | 256 | Gain after the filter in 1/256 |
| `0x0000d` | `PLATEAU` | 16 | 300 | No thermal value counts more often than this when heat is spread over the 8 bits. Together with EVEN at least 512 |
| `0x00018` | `EVEN` | 10 | 400 | Counted for every thermal value between the coldest and the warmest, whether it occurs or not. 0 spreads by how often values occur, a large number in proportion |
| `0x0000e` | `AGC_LO` | 16 | 0 | Lowest thermal value, for the first picture and with bit 3 of CTRL |
| `0x0000f` | `AGC_SHIFT` | 3 | 2 | Thermal values per step, as a power of two, for the first picture and with bit 3 of CTRL |
| `0x00010` | `LIMIT` | 8 | 200 | The outline goes round what is as hot as this |
| `0x00015` | `REACH_RED` | 11 | 1250 | Radius of the round field in red, in screen pixels. Outside it the screen stays dark: nothing there reaches the eye but stray light |
| `0x00016` | `REACH_GREEN` | 11 | 1240 | The same in green |
| `0x00017` | `REACH_BLUE` | 11 | 1230 | The same in blue |
| `0x00011` | `TRIM_LEFT` | 32 | 0 | Moves the left picture on its screen, in 1/256 camera pixels: columns in the lower half, rows in the upper |
| `0x00012` | `TRIM_RIGHT` | 32 | 0 | The same on the right |
| `0x00013` | `HEAT_LEFT` | 32 | 0 | Moves the heat over the left picture, in 1/256 thermal pixels: columns in the lower half, rows in the upper |
| `0x00014` | `HEAT_RIGHT` | 32 | 0 | The same on the right |

Registers and tables can only be written. When read, the lowest addresses hold what the FPGA has to say:

| Address | Name | Meaning |
|---|---|---|
| `0x00000` | `FRAMES` | Frames drawn on the left screen |
| `0x00001` | `LATE` | How often a thermal row came too late to be laid over the camera picture |
| `0x00002` | `ALIVE` | 1 while the thermal core sends pictures |
| `0x00003` | `NAME` | 0x464e4f44, to see that the line works |
| `0x00004` | `LIGHT_LEFT` | Brightness of the left camera's last picture after the tone table, all its 3200 x 2160 pixels added up. The exposure is set by it, so a red dot in the picture hardly counts |
| `0x00005` | `LIGHT_RIGHT` | The same on the right |

| From | Table | Words | Bits | Meaning |
|---|---|---|---|---|
| `0x10000` | `LENS` | 16384 | 20 | Table of each eyepiece: bit 13 is the eye, bits 12 to 1 the point (red, green, blue; 29 rows of 41 points), bit 0 is 0 for the column and 1 for the row. 12.8, counted from 256 |
| `0x20000` | `STORE` | 512 | 14 | For each word of 16 camera columns: rows kept, in eights, and first address. Bit 8 is the eye |
| `0x30000` | `TONE` | 2048 | 8 | Brightness on the screen for each folded camera value. Bit 10 is the eye |
| `0x40000` | `FUSION` | 2048 | 16 | Light added and share of the camera's picture kept: bit 10 is the eye, bits 9 and 8 the colour, bits 7 to 0 the heat |
| `0x50000` | `HEAT` | 2048 | 20 | Where the heat lies for each eye: bits 10 to 1 are the point (left, right; 18 rows of 26 points), bit 0 is 0 for the column and 1 for the row. 12.8, counted from 256 |

# Register map

Made by gateware/regs/make.py from registers.csv, status.csv and tables.csv. Don't edit it.

The microcontroller writes 32-bit words to 20-bit addresses. The upper four bits choose a block: 0 the registers, the others a table.

| Address | Register | Bits | Starts as | Meaning |
|---|---|---|---|---|
| `0x00000` | `CTRL` | 9 | 0x00 | Bit 0 runs the picture, 1 shows the heat, 2 draws only its outline, 3 uses AGC_LO and AGC_SHIFT. Bits 4, 5 and 6 let the sync lines of the left camera, the right camera and the thermal core run. A camera wants them 24 ms after it has left standby. Bit 6 also says that the core has power: until then all lines to it are left alone. Bit 7: the cameras add 2 x 2 pixels and send half the rows and columns. Bit 8, only with bit 7: noise reduction over several pictures |
| `0x00001` | `FRAME` | 22 | 2475000 | Clocks in a frame, 60 Hz at 148.5 MHz |
| `0x00002` | `CAM_AT` | 22 | 0 | Clock of the frame at which the cameras begin |
| `0x00003` | `HEAT_AT` | 22 | 0 | Clock at which the thermal core's sync rises. It may be changed at any moment: a new value is taken over when the next sync is over, and for half a frame after each there is no other |
| `0x00004` | `SCR_LEFT` | 22 | 0 | Clock at which the left screen's frame begins |
| `0x00005` | `SCR_RIGHT` | 22 | 0 | The same on the right |
| `0x00006` | `CAM_ROW` | 12 | 1100 | Clocks in a camera row, or in half a row when the cameras add 2 x 2 pixels |
| `0x0002e` | `CAM_ROWS` | 12 | 2160 | Rows of the cameras' pictures that are kept: a multiple of 16, at most 2160. By day the cameras send one more above and below, and at night, when they add 2 x 2 pixels, half as many and two more |
| `0x00030` | `CAM_SKIP` | 10 | 0x22b | What is left out of the cameras' pictures. An IMX585 sends a margin round its picture: by day 12 rows above and 8 columns on the left, with 2 x 2 pixels added up 6 and 4, and less with a window of its rows. Bits 3 to 0: rows before the one above the picture. Bits 5 and 4: groups of four columns. The margins below and on the right are left out by themselves. Bits 9 to 6: pictures after the start of a camera, 14 at most, that only the light meter sees, because they aren't steady yet |
| `0x00007` | `SCR_ROW` | 12 | 1387 | Clocks in a screen row |
| `0x0002f` | `SCR_SKIP` | 8 | 0 | Rows that the screens leave out above, and as many below: a multiple of 8. They show 1760 less twice as many. A camera lens that draws large shows less of the view, and then fewer rows, each of them drawn more slowly, keep step with the camera |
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
| `0x00031` | `CORE_320` | 1 | 0 | 1: the thermal core sends 320 x 256 pixels, as the one that stands in on the bench does, and not 640 x 512. Of these smaller rows the FPGA keeps the newest 204 instead of 96, and each pixel counts four times for PLATEAU and EVEN, so that both can stay as they are |
| `0x00015` | `REACH_RED` | 11 | 1250 | Radius of the round field in red, in screen pixels. Outside it the screen stays dark: nothing there reaches the eye but stray light |
| `0x00016` | `REACH_GREEN` | 11 | 1240 | The same in green |
| `0x00017` | `REACH_BLUE` | 11 | 1230 | The same in blue |
| `0x00011` | `TRIM_LEFT` | 32 | 0 | Moves the left picture on its screen, in 1/256 camera pixels: columns in the lower half, rows in the upper |
| `0x00012` | `TRIM_RIGHT` | 32 | 0 | The same on the right |
| `0x00013` | `HEAT_LEFT` | 32 | 0 | Moves the heat over the left picture, in 1/256 thermal pixels: columns in the lower half, rows in the upper |
| `0x00014` | `HEAT_RIGHT` | 32 | 0 | The same on the right |
| `0x00019` | `NR_MOST` | 5 | 16 | Noise reduction: pictures averaged at most, 1 to 16 |
| `0x0001a` | `NR_TIME_SHOT` | 12 | 1200 | How far the new picture may differ from the average before the pictures before count for less: 75 x the camera's steps per electron |
| `0x0001b` | `NR_TIME_READ` | 18 | 37632 | The same without any light: 75 x the variance of the camera's own noise, in steps squared |
| `0x0001c` | `NR_SPACE_SHOT` | 8 | 128 | How much noise the smoothing afterwards takes out: 8 x the camera's steps per electron. More smooths more, and 0 here and in NR_SPACE_READ nothing |
| `0x0001d` | `NR_SPACE_READ` | 12 | 502 | The same without any light: variance of the camera's own noise, in steps squared |
| `0x0001e` | `NR_LIFT` | 2 | 2 | The picture leaves the noise reduction 1, 2, 4 or 8 times as bright, so that steps smaller than the camera's are not lost |
| `0x0001f` | `SIGN_LIGHT` | 8 | 60 | How bright the signs for the wearer are, 0 to 255 |
| `0x00020` | `SIGN_A` | 26 | 0 | First window on the picture of signs: bits 25 to 19 its rows, 18 to 12 its words of eight pixels, 11 to 6 the row and 5 to 0 the word where it begins there. 0 is off. The two windows must not touch each other |
| `0x00021` | `SIGN_A_LEFT` | 32 | 0 | Where it stands on the left screen: bits 11 to 0 its first column, 26 to 16 its first row. Bits 31 to 27 and 15 to 12 are rows and columns, with a sign, by which it stands further down and to the right in red, and as much the other way in blue, because the lens shows the colours at different sizes |
| `0x00022` | `SIGN_A_RIGHT` | 32 | 0 | The same on the right |
| `0x00023` | `SIGN_B` | 26 | 0 | Second window on the picture of signs |
| `0x00024` | `SIGN_B_LEFT` | 32 | 0 | Where it stands on the left screen |
| `0x00025` | `SIGN_B_RIGHT` | 32 | 0 | The same on the right |
| `0x00026` | `LINES` | 7 | 0x00 | Switches what hangs on board A. Bits 0 and 1: the left and the right camera; the FPGA itself keeps the order in which their lines come up. Bits 2 and 3: supplies of the left and the right screen. Bits 4 and 5: they leave their reset. Bit 6 pulls the thermal core's reset down |
| `0x00027` | `CAM_WAIT` | 25 | 16335000 | Clocks from a camera's supplies to the end of its reset, and that it stays off at least before it comes on again: 110 ms |
| `0x00028` | `IRQ_AT` | 22 | 0 | Clock of the frame at which the interrupt line rises, for the work that belongs to every picture |
| `0x00029` | `LAMP_EVERY` | 22 | 99000 | Clocks from one pulse of the lights to the next, counted from the start of the frame. It must divide FRAME, and the cameras' exposure must be a whole number of pulses, or some rows get more light than others. 25 pulses a frame, so each lasts a 25th of the camera's rows |
| `0x0002a` | `FLOOD_ON` | 22 | 0 | Clocks that the flood light is on in each of them. As much as LAMP_EVERY is always, 0 never |
| `0x0002b` | `SPOT_ON` | 22 | 0 | The same for the spot light |
| `0x0002c` | `I2C_QUARTER` | 10 | 103 | Clocks in a quarter of a bit on the I2C lines, less one: 357 kHz |
| `0x0002d` | `HOLD` | 5 | 0 | Longer exposures at night while the head holds still. Bit 4, and the lower 4 bits of a picture's number: the cameras get no sync for this picture and go on exposing, and the noise reduction shows what it knows already. One such picture before each that the cameras send makes them expose for two pictures, three in a row for four. The FPGA takes the length into account by itself, so brightness and the other registers stay as they are. It sends the sync all the same while there is nothing to show, and after three pictures without |

Registers and tables can only be written. When read, the lowest addresses hold what the FPGA has to say:

| Address | Name | Meaning |
|---|---|---|
| `0x00000` | `FRAMES` | Frames drawn on the left screen |
| `0x00001` | `LATE` | How often a thermal row came too late to be laid over the camera picture |
| `0x00002` | `ALIVE` | 1 while the thermal core sends pictures |
| `0x00003` | `NAME` | 0x464e4f44, to see that the line works |
| `0x00004` | `LIGHT_LEFT` | Brightness of the left camera's last picture after the tone table, all its pixels added up, 3456 in each of CAM_ROWS rows. The exposure is set by it, so a red dot in the picture hardly counts |
| `0x00005` | `LIGHT_RIGHT` | The same on the right |
| `0x00006` | `PICTURE` | Camera pictures begun. The lower 4 bits are the number that SHIFT wants for the picture that comes in now |
| `0x00007` | `NR_STATE` | Noise reduction: rows whose past came too late from the memory, 24 bits. Bits 30 and 31: the left and the right eye have a picture to average with. Bit 29: the cameras send the picture that comes in now, and don't expose any longer. Bits 28 and 27: the last one they sent was exposed for 1, 2 or 4 pictures (0, 1, 2) |
| `0x00008` | `I2C_WAITING` | Words in the I2C queue that are not done yet, 0 to 512. Bits 16 and 17: the left and the right camera have power and are out of reset, and their I2C and sync lines work |
| `0x00009` | `I2C_READ` | The last four bytes read over I2C, the newest in the lower 8 bits |
| `0x0000a` | `I2C_REFUSED` | Bytes that nobody acknowledged, 8 bits for each bus, the left camera's lowest |
| `0x0000b` | `SENT_LEFT` | Bits 11 to 0: rows with pixels that the left camera sent between the last two syncs. An IMX585 sends 2180 by day and 1090 with 2 x 2 pixels added up, or as many as its window has, and none for a picture during which it exposes. Bits 31 to 12: the clock of the frame at which the first of them came, divided by 4 |
| `0x0000c` | `SENT_RIGHT` | The same on the right |
| `0x0000d` | `TAKEN_LEFT` | How the left camera says that it took its newest picture, in the row that it sends before it. Bits 19 to 0: its register SHR0, the rows of the frame in which it didn't expose. Bits 20 and 21: it read the columns and the rows the other way round. Bits 23 and 22: ADDMODE, 1 for 2 x 2 pixels. Bits 28 to 24: WINMODE, 0x10 for all its pixels and 0x14 for a window |
| `0x0000e` | `TAKEN_RIGHT` | The same on the right |
| `0x0000f` | `CORE_SENT` | When the thermal core's newest picture came. Bits 31 to 12: the clock of the frame at which its first pixel did, divided by 4. Bits 11 to 0: rows of the picture before it, 512 or 256. A core with two more has its telemetry on |

| From | Table | Words | Bits | Meaning |
|---|---|---|---|---|
| `0x10000` | `LENS` | 16384 | 20 | Table of each eyepiece: bit 13 is the eye, bits 12 to 1 the point (red, green, blue; 29 rows of 41 points), bit 0 is 0 for the column and 1 for the row. 12.8, counted from 256 |
| `0x20000` | `STORE` | 512 | 14 | For each word of 16 camera columns: rows kept, in eights, and first address. Bit 8 is the eye |
| `0x30000` | `TONE` | 2048 | 8 | Brightness on the screen for each folded camera value. Bit 10 is the eye |
| `0x40000` | `FUSION` | 2048 | 16 | Light added and share of the camera's picture kept: bit 10 is the eye, bits 9 and 8 the colour, bits 7 to 0 the heat |
| `0x50000` | `HEAT` | 2048 | 20 | Where the heat lies for each eye: bits 10 to 1 are the point (left, right; 18 rows of 28 points), bit 0 is 0 for the column and 1 for the row. 12.8, counted from 256 |
| `0x60000` | `SHIFT` | 512 | 20 | How far each tile of 128 x 128 pixels of a night picture has moved since the last one, written anew for every picture: bit 8 is the eye, bits 7 to 4 the row of tiles, bits 3 to 0 the tile. Bits 19 to 16 hold the picture's number, 15 to 8 the rows down and 7 to 0 the columns to the right where its content stood before, with a sign. -128 rows: start afresh |
| `0x70000` | `BAD` | 2048 | 26 | Bad pixels of each camera, in the order in which they come: bits 25 to 14 the row, counted from the one above the picture, 13 to 4 the group of four, 3 to 0 which of the four. After the last one a row 4095. Bit 10 is the eye. The camera has another list for 2 x 2 pixels |
| `0x80000` | `SIGNS` | 4096 | 16 | Small picture of 512 x 64 pixels with the signs for the wearer: bits 11 to 6 are the row, bits 5 to 0 the word of eight pixels. Two bits for each pixel, the leftmost lowest: 0 nothing, 1 dark, 2 half as bright as 3 |
| `0x90000` | `I2C` | 1 | 16 | Queue for the I2C lines; every word written here goes to its end. Bits 15 to 12 are the buses it goes to (right screen, left screen, right camera, left camera), 11 begins with a start, 10 ends with a stop, 9 reads a byte, 8 declines more of them (for the last one that is read), 7 to 0 the byte to send |

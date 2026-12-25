/* Made by gateware/regs/make.py from registers.csv, status.csv and tables.csv. Don't edit it. */
#ifndef FPGA_REGS_H
#define FPGA_REGS_H

/* Bit 0 runs the picture, 1 shows the heat, 2 draws only its outline, 3 uses AGC_LO and AGC_SHIFT. Bits 4, 5 and 6 let the sync lines of the left camera, the right camera and the thermal core run. A camera wants them 24 ms after it has left standby. Bit 6 also says that the core has power: until then all lines to it are left alone. Bit 7: the cameras add 2 x 2 pixels and send half the rows and columns. Bit 8, only with bit 7: noise reduction over several pictures. 9 bits, starts as 0x00 */
#define FPGA_CTRL 0x00000u
/* Clocks in a frame, 60 Hz at 148.5 MHz. 22 bits, starts as 2475000 */
#define FPGA_FRAME 0x00001u
/* Clock of the frame at which the cameras begin. 22 bits, starts as 0 */
#define FPGA_CAM_AT 0x00002u
/* Clock at which the thermal core's sync rises. It may be changed at any moment: a new value is taken over when the next sync is over, and for half a frame after each there is no other. 22 bits, starts as 0 */
#define FPGA_HEAT_AT 0x00003u
/* Clock at which the left screen's frame begins. 22 bits, starts as 0 */
#define FPGA_SCR_LEFT 0x00004u
/* The same on the right. 22 bits, starts as 0 */
#define FPGA_SCR_RIGHT 0x00005u
/* Clocks in a camera row, or in half a row when the cameras add 2 x 2 pixels. 12 bits, starts as 1100 */
#define FPGA_CAM_ROW 0x00006u
/* Rows of the cameras' pictures that are kept: a multiple of 16, at most 2160. By day the cameras send one more above and below, and at night, when they add 2 x 2 pixels, half as many and two more. 12 bits, starts as 2160 */
#define FPGA_CAM_ROWS 0x0002eu
/* What is left out of the cameras' pictures. An IMX585 sends a margin round its picture: by day 12 rows above and 8 columns on the left, with 2 x 2 pixels added up 6 and 4, and less with a window of its rows. Bits 3 to 0: rows before the one above the picture. Bits 5 and 4: groups of four columns. The margins below and on the right are left out by themselves. Bits 9 to 6: pictures after the start of a camera, 14 at most, that only the light meter sees, because they aren't steady yet. 10 bits, starts as 0x22b */
#define FPGA_CAM_SKIP 0x00030u
/* Clocks in a screen row. 12 bits, starts as 1387 */
#define FPGA_SCR_ROW 0x00007u
/* Rows that the screens leave out above, and as many below: a multiple of 8. They show 1760 less twice as many. A camera lens that draws large shows less of the view, and then fewer rows, each of them drawn more slowly, keep step with the camera. 8 bits, starts as 0 */
#define FPGA_SCR_SKIP 0x0002fu
/* Clocks from the start of a row's calculation to its first pixel on the link. 12 bits, starts as 850 */
#define FPGA_OUT_AFTER 0x00008u
/* Black level of the cameras, taken off every pixel. 12 bits, starts as 200 */
#define FPGA_BLACK 0x00009u
/* How far a single pixel must stand out before it counts as a hot one. 4095 is off. 12 bits, starts as 64 */
#define FPGA_HOT 0x0000au
/* Night filter: share of each neighbour in 1/256. 0 is off, 64 is 1-2-1, 85 the mean of 3 x 3. 8 bits, starts as 0 */
#define FPGA_SMOOTH 0x0000bu
/* Gain after the filter in 1/256. 12 bits, starts as 256 */
#define FPGA_GAIN 0x0000cu
/* No thermal value counts more often than this when heat is spread over the 8 bits. Together with EVEN at least 512. 16 bits, starts as 300 */
#define FPGA_PLATEAU 0x0000du
/* Counted for every thermal value between the coldest and the warmest, whether it occurs or not. 0 spreads by how often values occur, a large number in proportion. 10 bits, starts as 400 */
#define FPGA_EVEN 0x00018u
/* Lowest thermal value, for the first picture and with bit 3 of CTRL. 16 bits, starts as 0 */
#define FPGA_AGC_LO 0x0000eu
/* Thermal values per step, as a power of two, for the first picture and with bit 3 of CTRL. 3 bits, starts as 2 */
#define FPGA_AGC_SHIFT 0x0000fu
/* The outline goes round what is as hot as this. 8 bits, starts as 200 */
#define FPGA_LIMIT 0x00010u
/* 1: the thermal core sends 320 x 256 pixels, as the one that stands in on the bench does, and not 640 x 512. Of these smaller rows the FPGA keeps the newest 204 instead of 96, and each pixel counts four times for PLATEAU and EVEN, so that both can stay as they are. 1 bits, starts as 0 */
#define FPGA_CORE_320 0x00031u
/* Radius of the round field in red, in screen pixels. Outside it the screen stays dark: nothing there reaches the eye but stray light. 11 bits, starts as 1250 */
#define FPGA_REACH_RED 0x00015u
/* The same in green. 11 bits, starts as 1240 */
#define FPGA_REACH_GREEN 0x00016u
/* The same in blue. 11 bits, starts as 1230 */
#define FPGA_REACH_BLUE 0x00017u
/* Moves the left picture on its screen, in 1/256 camera pixels: columns in the lower half, rows in the upper. 32 bits, starts as 0 */
#define FPGA_TRIM_LEFT 0x00011u
/* The same on the right. 32 bits, starts as 0 */
#define FPGA_TRIM_RIGHT 0x00012u
/* Moves the heat over the left picture, in 1/256 thermal pixels: columns in the lower half, rows in the upper. 32 bits, starts as 0 */
#define FPGA_HEAT_LEFT 0x00013u
/* The same on the right. 32 bits, starts as 0 */
#define FPGA_HEAT_RIGHT 0x00014u
/* Noise reduction: pictures averaged at most, 1 to 16. 5 bits, starts as 16 */
#define FPGA_NR_MOST 0x00019u
/* How far the new picture may differ from the average before the pictures before count for less: 75 x the camera's steps per electron. 12 bits, starts as 1200 */
#define FPGA_NR_TIME_SHOT 0x0001au
/* The same without any light: 75 x the variance of the camera's own noise, in steps squared. 18 bits, starts as 37632 */
#define FPGA_NR_TIME_READ 0x0001bu
/* How much noise the smoothing afterwards takes out: 8 x the camera's steps per electron. More smooths more, and 0 here and in NR_SPACE_READ nothing. 8 bits, starts as 128 */
#define FPGA_NR_SPACE_SHOT 0x0001cu
/* The same without any light: variance of the camera's own noise, in steps squared. 12 bits, starts as 502 */
#define FPGA_NR_SPACE_READ 0x0001du
/* The picture leaves the noise reduction 1, 2, 4 or 8 times as bright, so that steps smaller than the camera's are not lost. 2 bits, starts as 2 */
#define FPGA_NR_LIFT 0x0001eu
/* How bright the signs for the wearer are, 0 to 255. 8 bits, starts as 60 */
#define FPGA_SIGN_LIGHT 0x0001fu
/* First window on the picture of signs: bits 25 to 19 its rows, 18 to 12 its words of eight pixels, 11 to 6 the row and 5 to 0 the word where it begins there. 0 is off. The two windows must not touch each other. 26 bits, starts as 0 */
#define FPGA_SIGN_A 0x00020u
/* Where it stands on the left screen: bits 11 to 0 its first column, 26 to 16 its first row. Bits 31 to 27 and 15 to 12 are rows and columns, with a sign, by which it stands further down and to the right in red, and as much the other way in blue, because the lens shows the colours at different sizes. 32 bits, starts as 0 */
#define FPGA_SIGN_A_LEFT 0x00021u
/* The same on the right. 32 bits, starts as 0 */
#define FPGA_SIGN_A_RIGHT 0x00022u
/* Second window on the picture of signs. 26 bits, starts as 0 */
#define FPGA_SIGN_B 0x00023u
/* Where it stands on the left screen. 32 bits, starts as 0 */
#define FPGA_SIGN_B_LEFT 0x00024u
/* The same on the right. 32 bits, starts as 0 */
#define FPGA_SIGN_B_RIGHT 0x00025u
/* Switches what hangs on board A. Bits 0 and 1: the left and the right camera; the FPGA itself keeps the order in which their lines come up. Bits 2 and 3: supplies of the left and the right screen. Bits 4 and 5: they leave their reset. Bit 6 pulls the thermal core's reset down. 7 bits, starts as 0x00 */
#define FPGA_LINES 0x00026u
/* Clocks from a camera's supplies to the end of its reset, and that it stays off at least before it comes on again: 110 ms. 25 bits, starts as 16335000 */
#define FPGA_CAM_WAIT 0x00027u
/* Clock of the frame at which the interrupt line rises, for the work that belongs to every picture. 22 bits, starts as 0 */
#define FPGA_IRQ_AT 0x00028u
/* Clocks from one pulse of the lights to the next, counted from the start of the frame. It must divide FRAME, and the cameras' exposure must be a whole number of pulses, or some rows get more light than others. 25 pulses a frame, so each lasts a 25th of the camera's rows. 22 bits, starts as 99000 */
#define FPGA_LAMP_EVERY 0x00029u
/* Clocks that the flood light is on in each of them. As much as LAMP_EVERY is always, 0 never. 22 bits, starts as 0 */
#define FPGA_FLOOD_ON 0x0002au
/* The same for the spot light. 22 bits, starts as 0 */
#define FPGA_SPOT_ON 0x0002bu
/* Clocks in a quarter of a bit on the I2C lines, less one: 357 kHz. 10 bits, starts as 103 */
#define FPGA_I2C_QUARTER 0x0002cu
/* Longer exposures at night while the head holds still. Bit 4, and the lower 4 bits of a picture's number: the cameras get no sync for this picture and go on exposing, and the noise reduction shows what it knows already. One such picture before each that the cameras send makes them expose for two pictures, three in a row for four. The FPGA takes the length into account by itself, so brightness and the other registers stay as they are. It sends the sync all the same while there is nothing to show, and after three pictures without. 5 bits, starts as 0 */
#define FPGA_HOLD 0x0002du
/* All of their addresses are below this */
#define FPGA_REGISTERS 0x00032u

/* When read, the same addresses hold something else */
/* Frames drawn on the left screen */
#define FPGA_READ_FRAMES 0x00000u
/* How often a thermal row came too late to be laid over the camera picture */
#define FPGA_READ_LATE 0x00001u
/* 1 while the thermal core sends pictures */
#define FPGA_READ_ALIVE 0x00002u
/* 0x464e4f44, to see that the line works */
#define FPGA_READ_NAME 0x00003u
/* Brightness of the left camera's last picture after the tone table, all its pixels added up, 3456 in each of CAM_ROWS rows. The exposure is set by it, so a red dot in the picture hardly counts */
#define FPGA_READ_LIGHT_LEFT 0x00004u
/* The same on the right */
#define FPGA_READ_LIGHT_RIGHT 0x00005u
/* Camera pictures begun. The lower 4 bits are the number that SHIFT wants for the picture that comes in now */
#define FPGA_READ_PICTURE 0x00006u
/* Noise reduction: rows whose past came too late from the memory, 24 bits. Bits 30 and 31: the left and the right eye have a picture to average with. Bit 29: the cameras send the picture that comes in now, and don't expose any longer. Bits 28 and 27: the last one they sent was exposed for 1, 2 or 4 pictures (0, 1, 2) */
#define FPGA_READ_NR_STATE 0x00007u
/* Words in the I2C queue that are not done yet, 0 to 512. Bits 16 and 17: the left and the right camera have power and are out of reset, and their I2C and sync lines work */
#define FPGA_READ_I2C_WAITING 0x00008u
/* The last four bytes read over I2C, the newest in the lower 8 bits */
#define FPGA_READ_I2C_READ 0x00009u
/* Bytes that nobody acknowledged, 8 bits for each bus, the left camera's lowest */
#define FPGA_READ_I2C_REFUSED 0x0000au
/* Bits 11 to 0: rows with pixels that the left camera sent between the last two syncs. An IMX585 sends 2180 by day and 1090 with 2 x 2 pixels added up, or as many as its window has, and none for a picture during which it exposes. Bits 31 to 12: the clock of the frame at which the first of them came, divided by 4 */
#define FPGA_READ_SENT_LEFT 0x0000bu
/* The same on the right */
#define FPGA_READ_SENT_RIGHT 0x0000cu
/* How the left camera says that it took its newest picture, in the row that it sends before it. Bits 19 to 0: its register SHR0, the rows of the frame in which it didn't expose. Bits 20 and 21: it read the columns and the rows the other way round. Bits 23 and 22: ADDMODE, 1 for 2 x 2 pixels. Bits 28 to 24: WINMODE, 0x10 for all its pixels and 0x14 for a window */
#define FPGA_READ_TAKEN_LEFT 0x0000du
/* The same on the right */
#define FPGA_READ_TAKEN_RIGHT 0x0000eu
/* When the thermal core's newest picture came. Bits 31 to 12: the clock of the frame at which its first pixel did, divided by 4. Bits 11 to 0: rows of the picture before it, 512 or 256. A core with two more has its telemetry on */
#define FPGA_READ_CORE_SENT 0x0000fu

/* Table of each eyepiece: bit 13 is the eye, bits 12 to 1 the point (red, green, blue; 29 rows of 41 points), bit 0 is 0 for the column and 1 for the row. 12.8, counted from 256. 20 bits */
#define FPGA_LENS 0x10000u
/* For each word of 16 camera columns: rows kept, in eights, and first address. Bit 8 is the eye. 14 bits */
#define FPGA_STORE 0x20000u
/* Brightness on the screen for each folded camera value. Bit 10 is the eye. 8 bits */
#define FPGA_TONE 0x30000u
/* Light added and share of the camera's picture kept: bit 10 is the eye, bits 9 and 8 the colour, bits 7 to 0 the heat. 16 bits */
#define FPGA_FUSION 0x40000u
/* Where the heat lies for each eye: bits 10 to 1 are the point (left, right; 18 rows of 28 points), bit 0 is 0 for the column and 1 for the row. 12.8, counted from 256. 20 bits */
#define FPGA_HEAT 0x50000u
/* How far each tile of 128 x 128 pixels of a night picture has moved since the last one, written anew for every picture: bit 8 is the eye, bits 7 to 4 the row of tiles, bits 3 to 0 the tile. Bits 19 to 16 hold the picture's number, 15 to 8 the rows down and 7 to 0 the columns to the right where its content stood before, with a sign. -128 rows: start afresh. 20 bits */
#define FPGA_SHIFT 0x60000u
/* Bad pixels of each camera, in the order in which they come: bits 25 to 14 the row, counted from the one above the picture, 13 to 4 the group of four, 3 to 0 which of the four. After the last one a row 4095. Bit 10 is the eye. The camera has another list for 2 x 2 pixels. 26 bits */
#define FPGA_BAD 0x70000u
/* Small picture of 512 x 64 pixels with the signs for the wearer: bits 11 to 6 are the row, bits 5 to 0 the word of eight pixels. Two bits for each pixel, the leftmost lowest: 0 nothing, 1 dark, 2 half as bright as 3. 16 bits */
#define FPGA_SIGNS 0x80000u
/* Queue for the I2C lines; every word written here goes to its end. Bits 15 to 12 are the buses it goes to (right screen, left screen, right camera, left camera), 11 begins with a start, 10 ends with a stop, 9 reads a byte, 8 declines more of them (for the last one that is read), 7 to 0 the byte to send. 16 bits */
#define FPGA_I2C 0x90000u

/* As in gateware/rtl/common/goggle_pkg.sv: columns that it keeps of a camera's 3840, and rows from the cameras' sync to the first one that they send */
#define FPGA_CAM_COLS 3456u
#define FPGA_CAM_FIRST 38u

#endif

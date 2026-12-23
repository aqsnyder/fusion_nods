/* Made by gateware/regs/make.py from registers.csv, status.csv and tables.csv. Don't edit it. */
#ifndef FPGA_REGS_H
#define FPGA_REGS_H

/* Bit 0 runs the picture, 1 shows the heat, 2 draws only its outline, 3 uses AGC_LO and AGC_SHIFT. Bits 4, 5 and 6 say that the left camera, the right camera and the thermal core have power: until then their sync lines stay low. Bit 7: the cameras add 2 x 2 pixels and send half the rows and columns. 8 bits, starts as 0x00 */
#define FPGA_CTRL 0x00000u
/* Clocks in a frame, 60 Hz at 148.5 MHz. 22 bits, starts as 2475000 */
#define FPGA_FRAME 0x00001u
/* Clock of the frame at which the cameras begin. 22 bits, starts as 0 */
#define FPGA_CAM_AT 0x00002u
/* Clock at which the thermal core's sync rises. 22 bits, starts as 0 */
#define FPGA_HEAT_AT 0x00003u
/* Clock at which the left screen's frame begins. 22 bits, starts as 0 */
#define FPGA_SCR_LEFT 0x00004u
/* The same on the right. 22 bits, starts as 0 */
#define FPGA_SCR_RIGHT 0x00005u
/* Clocks in a camera row, or in half a row when the cameras add 2 x 2 pixels. 12 bits, starts as 1100 */
#define FPGA_CAM_ROW 0x00006u
/* Clocks in a screen row. 12 bits, starts as 1387 */
#define FPGA_SCR_ROW 0x00007u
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

/* When read, the same addresses hold something else */
/* Frames drawn on the left screen */
#define FPGA_READ_FRAMES 0x00000u
/* How often a thermal row came too late to be laid over the camera picture */
#define FPGA_READ_LATE 0x00001u
/* 1 while the thermal core sends pictures */
#define FPGA_READ_ALIVE 0x00002u
/* 0x464e4f44, to see that the line works */
#define FPGA_READ_NAME 0x00003u
/* Brightness of the left camera's last picture after the tone table, all its 3200 x 2160 pixels added up. The exposure is set by it, so a red dot in the picture hardly counts */
#define FPGA_READ_LIGHT_LEFT 0x00004u
/* The same on the right */
#define FPGA_READ_LIGHT_RIGHT 0x00005u

/* Table of each eyepiece: bit 13 is the eye, bits 12 to 1 the point (red, green, blue; 29 rows of 41 points), bit 0 is 0 for the column and 1 for the row. 12.8, counted from 256. 20 bits */
#define FPGA_LENS 0x10000u
/* For each word of 16 camera columns: rows kept, in eights, and first address. Bit 8 is the eye. 14 bits */
#define FPGA_STORE 0x20000u
/* Brightness on the screen for each folded camera value. Bit 10 is the eye. 8 bits */
#define FPGA_TONE 0x30000u
/* Light added and share of the camera's picture kept: bit 10 is the eye, bits 9 and 8 the colour, bits 7 to 0 the heat. 16 bits */
#define FPGA_FUSION 0x40000u
/* Where the heat lies for each eye: bits 10 to 1 are the point (left, right; 18 rows of 26 points), bit 0 is 0 for the column and 1 for the row. 12.8, counted from 256. 20 bits */
#define FPGA_HEAT 0x50000u

#endif

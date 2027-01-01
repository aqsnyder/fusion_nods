/* The FPGA's registers and tables, and the I2C lines of cameras and screens that run through it. */
#ifndef FPGA_H
#define FPGA_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "fpga_regs.h"

enum { CTRL_RUN = 1 << 0, CTRL_HEAT = 1 << 1, CTRL_OUTLINE = 1 << 2, CTRL_CAMERA = 1 << 4, CTRL_CORE = 1 << 6, CTRL_HALF = 1 << 7, CTRL_CALM = 1 << 8 };
enum { LINES_CAMERA = 1 << 0, LINES_SCREEN = 1 << 2, LINES_SCREEN_RUNS = 1 << 4, LINES_CORE_RESET = 1 << 6 };
enum { BUS_CAMERA = 1 << 0, BUS_SCREEN = 1 << 2 };      /* the right one is a bit further up, here and above */

/* What it says of itself, read in one go */
struct fpga_status {
    uint32_t frames, late, alive, name, light[2], picture, state, waiting, got, refused, sent[2], taken[2], core;
};
enum { FPGA_NAME = 0x464e4f44, STATE_SENDS = 1 << 29 };

/* When its supplies have come the FPGA loads a small first design, gateware/rtl/first (D-90). That one has another name, in the same place, and
 * goes on to the design in one of two slots of the flash, 1 or 2 */
enum { FPGA_FIRST = 0x46495253 };
void fpga_load(int slot);

void fpga_write(uint32_t address, const uint32_t *words, size_t n);
void fpga_read(uint32_t address, uint32_t *words, size_t n);
void fpga_put(uint32_t address, uint32_t word);
void fpga_look(struct fpga_status *s);

/* Registers that keep their value: written only when it changes. fpga_forget: the FPGA has started anew and knows nothing */
void fpga_set(uint32_t address, uint32_t value);
uint32_t fpga_is(uint32_t address);
void fpga_change(uint32_t address, uint32_t clear, uint32_t set);
void fpga_forget(void);

/* I2C. A message goes to all buses of `buses` at the same time. False: the queue has no room for it now */
bool fpga_say(unsigned buses, uint8_t device, const uint8_t *bytes, size_t n);
bool fpga_ask(unsigned bus, uint8_t device, size_t n);          /* for n bytes. Once nothing waits any more the last four of them stand in fpga_status.got */
size_t fpga_room(void);

#endif

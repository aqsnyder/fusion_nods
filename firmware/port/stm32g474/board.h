#ifndef BOARD_H
#define BOARD_H

#include <stdbool.h>
#include <stdint.h>

struct crash { uint32_t magic, exception, at, from, why; };     /* `why`: the processor's fault register */
bool crash_read(struct crash *c);               /* was there one before this start? */

void board_start(void);
void watchdog_begins(void);
void lines_call(void);                          /* interrupt: the FPGA's or the motion sensor's line rose */

#endif

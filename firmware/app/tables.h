/* The calibration's tables and registers on their way into the FPGA, a piece at a time. */
#ifndef TABLES_H
#define TABLES_H

#include <stdbool.h>
#include <stdint.h>

enum tables { TABLES_COMMON, TABLES_DAY, TABLES_NIGHT };
void tables_begin(enum tables which);
bool tables_go_on(void);                        /* true: all of them are there, up to the first registers */
bool tables_registers(void);                    /* sends the registers that go with them. False: tables_go_on isn't done */

#endif

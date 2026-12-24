/* The work that belongs to every picture, sixty times a second: what the head has done, longer exposures, brightness. */
#ifndef PICTURE_H
#define PICTURE_H

#include <stdbool.h>
#include <stdint.h>

#include "fpga.h"

enum { PICTURE_IRQ_ROW = 2186 };                /* the interrupt comes when the cameras' last row is in: 64 rows, 0.47 ms, before the next picture */

void picture_start(void);                       /* the FPGA begins to count */
void picture_poll(void);
uint32_t picture_waits(void);                   /* so many microseconds until picture_poll has something to do again, if no interrupt comes */
bool picture_fresh(void);                       /* the interrupt has only just come: nothing in the FPGA begins for half a millisecond */
bool picture_lives(void);                       /* interrupts come, and the FPGA answers */
void picture_cameras(unsigned cameras);         /* whose pictures come: bits 0 and 1 */
const struct fpga_status *picture_status(void); /* as the FPGA was in the last picture */
uint32_t picture_count(void);

#endif

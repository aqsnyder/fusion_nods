/* The two low-light cameras: on and off, day and night, and back again when one stops working. Each goes its own way, so that one eye still
 * sees when the other camera is broken; but they are set up with the same messages whenever both are ready. */
#ifndef CAMERAS_H
#define CAMERAS_H

#include <stdbool.h>

void cameras_start(bool night);                 /* the FPGA has its tables and its clock runs */
void cameras_poll(void);
void cameras_change(bool night);                /* they stop and are set up anew */
bool cameras_hold(void);                        /* none of them sends: the FPGA may be told about day or night */
void cameras_go(void);                          /* it has been */
bool cameras_stop(void);                        /* call it until it is true: all of them are off since a while */
unsigned cameras_see(void);                     /* whose pictures come: bits 0 and 1, left and right */

#endif

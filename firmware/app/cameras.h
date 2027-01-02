/* The two low-light cameras: on and off, day and night, and back again when one stops working. Each goes its own way, so that one eye still
 * sees when the other camera is broken; but they are set up with the same messages whenever both are ready. */
#ifndef CAMERAS_H
#define CAMERAS_H

#include <stdbool.h>

void cameras_start(bool night);                 /* the FPGA has its tables and its clock runs */
void cameras_poll(void);
void cameras_change(bool night);                /* they go to sleep ... */
bool cameras_asleep(void);                      /* ... now they do, and the FPGA can be told about day or night ... */
void cameras_go(void);                          /* ... and are set up anew */
void cameras_rest(bool rests);                  /* nobody looks at their pictures: they sleep, and are back within a quarter of a second when this is false again */
bool cameras_rests(void);
bool cameras_stop(void);                        /* call it until it is true: they have gone to sleep, and are off since a while */
unsigned cameras_see(void);                     /* whose pictures come: bits 0 and 1, left and right */

#endif

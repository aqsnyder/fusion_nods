/* The two screens: their supplies in the order that board D wants, their maker's commands, their brightness. */
#ifndef SCREENS_H
#define SCREENS_H

#include <stdbool.h>
#include <stdint.h>

void screens_feed(void);                        /* their switches, before the main supplies: so their 5.3 V fill the store of each screen board while they rise */
void screens_start(uint32_t fed);               /* once the FPGA works. fed: when those supplies had come */
void screens_poll(void);
void screens_bright(int level);                 /* 0 to SCREEN_LEVELS - 1 */
int screens_level(void);                        /* that they have or are about to get, whichever is brighter */
float screens_celsius(void);                    /* the warmer one, by the thermometers beside them. NAN, here and below: neither answers */
float screens_damp(void);                       /* relative humidity there in percent, the damper one */
bool screens_stop(void);                        /* call it until it is true: they are off, and their boards are empty */
unsigned screens_run(void);                     /* bits 0 and 1: left, right */

#endif

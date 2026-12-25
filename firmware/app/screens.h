/* The two screens: their supplies in the order that board D wants, their maker's commands, their brightness. */
#ifndef SCREENS_H
#define SCREENS_H

#include <stdbool.h>

void screens_start(void);
void screens_poll(void);
void screens_bright(int level);                 /* 0 to SCREEN_LEVELS - 1 */
int screens_level(void);                        /* that they have or are about to get, whichever is brighter */
bool screens_stop(void);                        /* call it until it is true: they are off, and their boards are empty */
unsigned screens_run(void);                     /* bits 0 and 1: left, right */

#endif

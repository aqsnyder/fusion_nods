/* The whole goggle: on and off, worn and stowed, day and night, and what is done when a part of it fails. */
#ifndef GOGGLE_H
#define GOGGLE_H

#include <stdbool.h>

void goggle_start(void);                        /* once, after a reset */
void goggle_poll(void);                         /* again and again. Each time a short piece of work, 0.3 ms at most */

enum goggle_phase { GOGGLE_OFF, GOGGLE_SUPPLY, GOGGLE_CONFIGURES, GOGGLE_LOADS, GOGGLE_RUNS, GOGGLE_STOPS, GOGGLE_FALLS };
enum goggle_phase goggle_phase(void);

#endif

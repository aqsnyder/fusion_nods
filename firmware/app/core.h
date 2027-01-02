/* The thermal core, FLIR's Boson or Boson+: on and off, in step with the picture, and its flat-field correction at a moment that suits. */
#ifndef CORE_H
#define CORE_H

#include <stdbool.h>

void core_start(void);                          /* before the picture's clock runs, so that the core's sync is in its place at once. Its supply is on by then (goggle.c) */
void core_poll(void);
void core_flat(void);                           /* the wearer asks for a flat field now */
void core_may_freeze(bool may);                 /* false while aiming: it waits until later */
bool core_stop(void);                           /* call it until it is true: it is off */
void core_rest(bool rests);                     /* nobody looks at the heat: it may go off, and comes back by itself when this is false again. Not while a computer
                                                 * speaks with it */
bool core_rests(void);                          /* it is off for that, or on its way */
bool core_wakes(void);                          /* it comes back from that and has no picture yet */
bool core_runs(void);                           /* its pictures come */
bool core_in_step(void);                        /* and when they are due. False: it doesn't follow our sync, so its output isn't set to one-shot */
bool core_whole(void);                          /* and with as many rows as they should have. False: its telemetry is on */
bool core_flattens(void);                       /* it is just doing it */
bool core_shutter(void);                        /* its shutter moves or may do so any moment, and that takes 2 W more */

#endif

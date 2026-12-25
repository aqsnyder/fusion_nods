/* The thermal core, FLIR's Boson or Boson+: on and off, in step with the screens, and its flat-field correction at a moment that suits. */
#ifndef CORE_H
#define CORE_H

#include <stdbool.h>

void core_start(void);
void core_poll(void);
void core_flat(void);                           /* the wearer asks for a flat field now */
void core_may_freeze(bool may);                 /* false while aiming: it waits until later */
bool core_stop(void);                           /* call it until it is true: it is off */
bool core_runs(void);                           /* its pictures come */
bool core_flattens(void);                       /* it is just doing it */
bool core_shutter(void);                        /* its shutter moves or may do so any moment, and that takes 2 W more */

#endif

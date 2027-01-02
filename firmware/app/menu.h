/* What the three buttons do, and the line of signs below the middle of the view. */
#ifndef MENU_H
#define MENU_H

#include <stdbool.h>

#include "keys.h"

/*  front            aim mode, and back
 *  rear             the next way of showing heat
 *  lower            heat fits near things, and back
 *  rear, held       infrared light on, and off
 *  lower, held      the set-up line. There front and rear change a value, and lower goes to the next one
 *  lower + front    brighter; + rear: darker
 *  front + rear, held       on, and off
 * "Held" is for 0.8 seconds at least, and it counts when the keys are let go, within 4 seconds. */
void menu_start(void);                          /* the picture comes on: no aim mode, not near, no light */
bool menu_key(struct key_event e);              /* true: the wearer switches it off */
void menu_poll(void);
void menu_hidden(bool hidden);                  /* nobody looks: no light leaves the goggle, neither by the eyepieces nor from its lights */
bool menu_aims(void);
bool menu_shows_scene(void);                    /* the cameras' pictures are looked at: not with the heat alone, and not flipped up */
bool menu_shows_heat(void);                     /* and the thermal core's, or they may be wanted at once */

/* What goggle.c knows and the wearer should */
enum menu_fault { FAULT_LEFT = 1, FAULT_RIGHT = 2, FAULT_HEAT = 4, FAULT_MOTION = 8, FAULT_HOT = 16, FAULT_SYNC = 32, FAULT_ROWS = 64, FAULT_KEY = 128, FAULT_DAMP = 256 };    /* SYNC and ROWS: core.h */
void menu_faults(unsigned faults);
void menu_most_bright(int level);               /* the screens are too hot for more, or the battery is nearly empty */

#endif

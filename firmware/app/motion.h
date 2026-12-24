/* Where the head points, from the motion sensor: 960 times a second, and for any moment of the last tenth of a second. */
#ifndef MOTION_H
#define MOTION_H

#include <stdbool.h>
#include <stdint.h>

#include "turn.h"

void motion_start(const float zero[3]);         /* radians per second that the sensor shows at rest, as far as known */
void motion_poll(void);                         /* takes in what the sensor has sent */
void motion_doze(void);                         /* the same while the goggle sleeps and only the acceleration comes, 30 times a second */
bool motion_at(uint32_t when, struct turn *q);  /* false: nothing is known of that moment */
float motion_turns(void);                       /* radians per second: how fast the head has turned at most in the last moments */
bool motion_flipped_up(void);                   /* the goggle has been flipped up, or lies on its back */
void motion_is_down(float seconds);             /* the wearer says that it isn't: believe it for so long, or until it hangs level again */
bool motion_lives(void);                        /* samples come in */
void motion_zero(float zero[3]);                /* what the sensor shows at rest, as far as is known by now */
bool motion_lay(void);                          /* true once, when the goggle has lain still for four seconds: this zero is worth to be kept */
float motion_lies(void);                        /* seconds for which nothing at all has moved it: no head holds that still */
float motion_celsius(void);
void motion_beat(float us);                     /* what port_now counts from one picture to the next. It is 1/60 s, so this says how fast our clock runs */

#endif

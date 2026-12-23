/* The battery pack's gauge, TI BQ28Z610, over the two data lines of the battery's socket. */
#ifndef GAUGE_H
#define GAUGE_H

#include <stdbool.h>
#include <stdint.h>

struct gauge {
    bool there;                                 /* it has answered lately */
    float celsius, volts, amperes;              /* a negative current leaves the battery */
    int percent, minutes;                       /* until it is empty, at the mean current of late; -1: not known */
};
extern struct gauge gauge;
void gauge_poll(void);                          /* asks once a second */

#endif

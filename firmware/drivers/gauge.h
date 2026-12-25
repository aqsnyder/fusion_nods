/* The battery pack's gauge, TI BQ28Z610, over the two data lines of the battery's socket. */
#ifndef GAUGE_H
#define GAUGE_H

#include <stdbool.h>
#include <stdint.h>

struct gauge {
    bool there;                                 /* it has answered lately */
    float celsius, volts, amperes;              /* a negative current leaves the battery */
    float left;                                 /* ampere-hours */
    int percent;                                /* -1: not known, or it hasn't been told yet which cells it has (hw/battery-board/README.md) */
};
extern struct gauge gauge;
void gauge_poll(void);                          /* asks once a second */

#endif

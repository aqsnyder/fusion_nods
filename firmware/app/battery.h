/* How full the battery is: from the gauge in its pack, or from its voltage when that doesn't answer. */
#ifndef BATTERY_H
#define BATTERY_H

#include <stdbool.h>

struct battery {
    float share;                                /* 0 to 1 */
    int minutes;                                /* that it lasts if the goggle goes on as it does now; -1: not known */
    bool low, empty;                            /* time to warn; time to switch off */
    bool hot;                                   /* its cells are too hot, or get warmer faster than use, sun or a warm room make them: one of them may be failing */
    bool usb;                                   /* there is none, it runs from USB on the bench */
};
extern struct battery battery;
void battery_poll(void);
/* Watts that the pack can surely give beyond what the goggle takes without infrared light: with the screens as bright as that, and while the thermal
 * core's shutter moves or not */
float battery_spare(int bright, bool shutter);
/* Watts that it may take beyond what it takes now, or below zero those that it has to do without, for the battery's voltage to stay above the one at which
 * the goggle goes dark */
float battery_slack(void);

#endif

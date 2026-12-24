/* How full the battery is: from the gauge in its pack, or from its voltage when that doesn't answer. */
#ifndef BATTERY_H
#define BATTERY_H

#include <stdbool.h>

struct battery {
    float share;                                /* 0 to 1 */
    int minutes;                                /* that it lasts if the goggle goes on as it does now; -1: not known */
    bool low, empty;                            /* time to warn; time to switch off */
    bool usb;                                   /* there is none, it runs from USB on the bench */
};
extern struct battery battery;
void battery_poll(void);

#endif

#include "battery.h"

#include <math.h>

#include "gauge.h"
#include "port.h"

enum { EVERY = 100000, SURE = 30,               /* us; readings in a row */
       WARN = 30 };                             /* minutes */
#define NONE 4.0f                               /* volts: less than that is no battery */
#define EMPTY 5.8f                              /* two cells in series, under load. The pack's own protection waits below */
struct battery battery = {.share = 1, .minutes = -1};
static uint32_t since;
static float volts;
static int empties;

/* Two lithium cells in series without much load. Only a guess for when the gauge is silent */
static float by_volts(float v) {
    static const float at[][2] = {{6.0f, 0}, {6.6f, 0.05f}, {7.0f, 0.2f}, {7.4f, 0.5f}, {7.8f, 0.75f}, {8.3f, 1}};
    if (v <= at[0][0]) return 0;
    for (int i = 1; i < 6; i++)
        if (v < at[i][0]) return at[i - 1][1] + (at[i][1] - at[i - 1][1]) * (v - at[i - 1][0]) / (at[i][0] - at[i - 1][0]);
    return 1;
}

/* A number that moves all the time catches the eye. So above an hour it goes in steps of ten minutes */
static int in_steps(int shown, int m) {
    int step = m > 60 ? 10 : 1;
    return shown < 0 || m - shown >= step || shown - m >= step ? m - m % step : shown;
}

void battery_poll(void) {
    gauge_poll();
    if (port_now() - since < EVERY) return;
    since = port_now();
    float v = port_volts(BATTERY);
    volts = volts > 0 ? volts + (v - volts) / 8 : v;
    battery.usb = v < NONE && port_get(ON_USB);
    bool knows = gauge.there && gauge.percent >= 0;
    float share = knows ? gauge.percent * 0.01f : by_volts(volts);
    battery.share = knows ? share : battery.share + (share - battery.share) / 16;
    battery.minutes = knows && gauge.minutes >= 0 ? in_steps(battery.minutes, gauge.minutes) : -1;
    battery.low = !battery.usb && (battery.minutes >= 0 ? battery.minutes <= WARN : battery.share < (battery.low ? 0.08f : 0.06f));
    empties = !battery.usb && v < EMPTY ? empties + 1 : 0;
    battery.empty = empties > SURE;
}

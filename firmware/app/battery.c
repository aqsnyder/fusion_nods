#include "battery.h"

#include <math.h>

#include "gauge.h"
#include "motion.h"
#include "port.h"
#include "screen.h"

enum { EVERY = 100000, SURE = 30,               /* us; readings in a row */
       WARN = 30 };                             /* minutes */
/* Degrees C. The cells are made to work up to 60, and the gauge switches the whole pack off at 75. Sun and rooms warm it by less than 2 K a minute, so it stays
 * within 2 K of its own mean of the last minute. A cell that fails warms itself and its neighbours without such a limit */
#define HOT 60
#define COOL 57
#define SUDDEN 5
#define NONE 4.0f                               /* volts: less than that is no battery */
/* Two cells in series, under load. Below that not much is left in them: they have 2.86 V each then, and the pack's own switch may open at 5.0 V on its board, the gauge at 2.6 a
 * cell. Nor would its limiter let enough through for the thermal core's shutter */
#define EMPTY 5.4f
#define AT_LAST 5.85f                           /* volts at the gauge, when there is little left */
#define USUAL 7.7f                              /* watts, with a picture and without infrared light: 7.5 here, and what gets lost on the way from the gauge */
/* The pack's limiter lets 2.05 A through for certain, and above that the whole goggle would go dark. Without infrared light it takes 8.7 W from the battery
 * at the most (docs/power.md). Both screens all white at their brightest take 1.9 W more, one step darker half of that, and so on. And the thermal core's
 * shutter takes 0.55 A at 3.3 V for a moment (table 21 of FLIR's data sheet) */
#define AMPERES 1.95f
#define MOST 8.7f
#define WHITE 1.9f
#define SHUTTER 2.0f
/* Cold cells give their current at a lower voltage, and nearly empty ones too. There a light would pull it below EMPTY though the goggle alone could go on for
 * up to an hour (mechanical/heat/cold.py). So the lights get no more than what leaves DIM volts. Cells at -40 degrees and the way from them have RESISTS ohm at
 * the most. With fewer the lights take a few more steps until they have what they may */
#define DIM 5.55f
#define RESISTS 1.2f
struct battery battery = {.share = 1, .minutes = -1};
static uint32_t since;
static float volts, mean, takes = USUAL, lately;
static bool felt;
static int empties, others;

/* Our cells at the usual load in a warm room: volts here, and the share of their hours that is left (mechanical/heat/cold.py). Only a guess, for when the
 * gauge is silent. In the frost there is more left than it says */
static float by_volts(float v) {
    static const float at[][2] = {{EMPTY, 0}, {6, 0.09f}, {6.5f, 0.2f}, {7.1f, 0.43f}, {7.7f, 0.76f}, {8.15f, 1}};
    if (v <= at[0][0]) return 0;
    for (int i = 1; i < 6; i++)
        if (v < at[i][0]) return at[i - 1][1] + (at[i][1] - at[i - 1][1]) * (v - at[i - 1][0]) / (at[i][0] - at[i - 1][0]);
    return 1;
}

float battery_spare(int bright, bool shutter) {
    float v = port_volts(BATTERY);
    if (v < NONE) return INFINITY;              /* it runs from USB */
    return AMPERES * v - MOST - ldexpf(WHITE, bright - (SCREEN_LEVELS - 1)) - (shutter ? SHUTTER : 0);
}

float battery_slack(void) {
    return mean < NONE ? INFINITY : (mean - DIM) * mean / RESISTS;
}

/* How long the battery lasts. The gauge has a word for that, but it goes by its mean current over 15 s, which begins at nothing: just after the
 * start that would be days. So what the goggle takes is learned here, slowly while it stays the same, and in one step when it is something else
 * for a while, such as with infrared light. What it takes while it hangs flipped up doesn't count */
static int time_left(void) {
    float now = gauge.volts * -gauge.amperes;
    if (!motion_flipped_up()) {
        others = fabsf(now - takes) > 1 ? others + 1 : 0;
        takes = others > SURE ? now : takes + (now - takes) / 300;
    }
    return takes > 1 ? (int)(gauge.left * (gauge.volts + AT_LAST) / 2 / takes * 60) : -1;                /* on USB it takes nothing */
}

static bool too_hot(void) {
    if (!gauge.there) return felt = false;      /* unplugged, or it doesn't answer */
    if (!felt) lately = gauge.celsius;
    felt = true;
    lately += (gauge.celsius - lately) / (60e6f / EVERY);
    return gauge.celsius > (battery.hot ? COOL : HOT) || gauge.celsius - lately > SUDDEN;
}

/* A number that moves all the time catches the eye. So above an hour it goes in steps of ten minutes */
static int in_steps(int shown, int m) {
    int step = m > 60 ? 10 : 1;
    return shown < 0 || m - shown >= step || shown - m >= step ? m - m % step : shown;
}

void battery_poll(void) {
    gauge_poll();
    float v = port_volts(BATTERY);
    mean = mean > 0 ? mean + (v - mean) / 16 : v;       /* over some 10 ms: a light that is dimmed far down goes on and off 25 times a picture, and the voltage with it */
    if (port_now() - since < EVERY) return;
    since = port_now();
    volts = volts > 0 ? volts + (v - volts) / 8 : v;
    battery.usb = v < NONE && port_get(ON_USB);
    bool knows = gauge.there && gauge.percent >= 0;
    float share = knows ? gauge.percent * 0.01f : by_volts(volts);
    battery.share = knows ? share : battery.share + (share - battery.share) / 16;
    int minutes = knows ? time_left() : -1;
    battery.minutes = minutes < 0 ? -1 : in_steps(battery.minutes, minutes);
    battery.low = !battery.usb && (battery.minutes >= 0 ? battery.minutes <= WARN : battery.share < (battery.low ? 0.08f : 0.06f));
    empties = !battery.usb && v < EMPTY ? empties + 1 : 0;
    battery.empty = empties > SURE;
    battery.hot = too_hot();
}

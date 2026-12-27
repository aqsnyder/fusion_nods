#include "lamps.h"

#include <math.h>

#include "battery.h"
#include "core.h"
#include "fpga.h"
#include "light.h"
#include "port.h"
#include "screens.h"

/* A light's driver can lower its current to a twentieth, but by then it is far from exact. So below a fifth the current stays there, and the
 * FPGA switches it on and off 25 times a picture */
#define LOWEST 0.2f
/* Degrees at the thermistor. From here on the current goes down, to a fifth there, and there it is switched off until it has cooled */
#define EASY 70.0f
#define HARD 85.0f
#define OFF 95.0f
#define UNKNOWN 0.3f                            /* without a thermistor no more than this */
static const float takes[2] = {3.1f, 1.6f};     /* watts from the battery. A nearly empty one gives both together less than they ask for */
enum { EVERY = 100000 };

static float wished[2], given[2];
static uint32_t since;
static bool hot, shutter;
static int bright;                              /* the screens and the thermal core's shutter, at the last look */

void lamps_set(float flood, float spot) {
    if (flood == wished[0] && spot == wished[1]) return;
    wished[0] = flood;
    wished[1] = spot;
    since = port_now() - EVERY;
}

bool lamps_lit(void) { return given[0] > 0 || given[1] > 0; }

/* A thermistor of 10 kOhm at 25 degrees with B = 3380 K (Murata NCU15XH103) against 10 kOhm to the chip's own supply */
static float thermistor(float volts) {
    if (volts > 0.97f * RAIL || volts < 0.1f) return -300;
    return 1 / (1 / 298.15f + logf(volts / (RAIL - volts)) / 3380) - 273.15f;
}

float lamps_celsius(void) { return thermistor(port_volts(LIGHT_TEMP)); }

/* Brighter screens and the core wait 40 ms until the lights have given way (GIVES_WAY), and these take back what is left over only at the next look. What they
 * take pulls the battery's voltage down, in the frost by half a volt and more. So of what is still free they take no more than half at a time */
void lamps_poll(void) {
    int level = screens_level();
    bool moves = core_shutter();
    if (level <= bright && moves <= shutter && port_now() - since < EVERY) return;
    since = port_now();
    float has = takes[0] * given[0] + takes[1] * given[1];
    float spare = fminf(battery_spare(level > bright ? level : bright, moves || shutter), has + battery_slack());
    if (spare > has) spare -= (spare - has) / 2;
    bright = level;
    shutter = moves;
    float celsius = lamps_celsius();
    if (celsius > OFF) hot = true;
    else if (celsius < EASY) hot = false;
    float limit = hot ? 0 : celsius < -299 ? UNKNOWN : celsius < EASY ? 1 : fmaxf(LOWEST, 1 - (1 - LOWEST) * (celsius - EASY) / (HARD - EASY));
    float all = takes[0] * (wished[0] > 0) + takes[1] * (wished[1] > 0);
    if (all > 0) limit = fminf(limit, fmaxf(0, spare) / all);
    static const uint8_t on_for[2] = {FPGA_FLOOD_ON, FPGA_SPOT_ON};
    uint32_t every = fpga_is(FPGA_LAMP_EVERY);
    bool pulsed = false, lit = false;
    for (int l = 0; l < 2; l++) {
        float share = fminf(wished[l], limit), current = fmaxf(share, LOWEST);
        given[l] = share;
        if (share > 0) port_level(l, current);
        fpga_set(on_for[l], share <= 0 ? 0 : (uint32_t)lrintf(every * share / current));
        pulsed |= share > 0 && share < current;
        lit |= share > 0;
    }
    port_set(ILLUM_ARM, lit);
    light_pulsed(pulsed);
}

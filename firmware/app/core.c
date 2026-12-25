#include "core.h"

#include "boson.h"
#include "fpga.h"
#include "picture.h"
#include "port.h"

/* us */
enum { MS = 1000, SUPPLY = 20 * MS, BOOT_AT_MOST = 8000 * MS, GONE = 2000 * MS, EMPTIES = 300 * MS, BACK_AFTER = 1000 * MS,
       EVERY = 2000 * MS, AGAIN = 100 * MS, FLATTENS = 700 * MS, SHUTTER = 1500 * MS, GIVES_WAY = 40 * MS, PLUGGED = 100 * MS };
static enum { OFF, RISES, BOOTS, RUNS, FALLS, BROKEN } state;
static uint32_t since, seen, asked, flat;       /* when its last picture was, it was asked last, and its last flat field began */
static int failures;
static bool may = true, wished, stops, flattens;        /* wished: by the wearer */
static bool wants_flat, wants_table;            /* by the core itself. A table belongs to a range of temperatures */
static bool shutter;                            /* it moves, or may do so */
static uint32_t moves;                          /* when that began */
static bool fits, leads;                        /* the USB-C socket: its voltage suits the core, and it leads there */
static uint32_t fitted;

/* It has to follow our sync, and must not correct its flat field by itself: that is told at every start, until it agrees. After that it is
 * asked every other second what it wants */
static enum { SYNC, BY_HAND, WANTS_FLAT, WANTS_TABLE, SWITCH, FLAT } question;
static const struct { uint32_t function; bool numbered; uint32_t number; } asks[] = {
    {BOSON_SET_SYNC, true, 2}, {BOSON_SET_CORRECT_MODE, true, 0}, {BOSON_WANTS_CORRECT, false, 0}, {BOSON_WANTS_TABLE, false, 0},
    {BOSON_TABLE, false, 0}, {BOSON_CORRECT, false, 0}};

static void now(int s) {
    state = s;
    since = port_now();
}

void core_start(void) {
    failures = 0;
    stops = wished = false;
    port_set(CORE_EN, true);
    now(RISES);
}

static void down(void) {                        /* its lines first, then its supply */
    fpga_change(FPGA_CTRL, CTRL_CORE, 0);
    port_set(USB_SEL, leads = false);
    port_set(CORE_EN, false);
    flattens = shutter = false;
    now(FALLS);
}

void core_flat(void) { wished = true; }
void core_may_freeze(bool m) { may = m; }
bool core_runs(void) { return state == RUNS && port_now() - seen < GONE; }
bool core_flattens(void) { return flattens; }
bool core_shutter(void) { return shutter; }

static void flatten(void) {
    question = wants_table ? SWITCH : FLAT;
    flattens = shutter = true;
    flat = moves = port_now();
}

/* While it runs the USB-C socket leads to it, for FLIR's own software. A charger may bring 5.5 V, and FLIR allows 5.25 on that pin, so only what surely
 * is less gets there, once it has stood there for a moment. Measured, 5.1 V are 5.23 at the most */
static void socket(void) {
    float v = port_volts(SOCKET);
    bool fit = v > 4.4f && v < 5.1f;
    if (!fit || !fits) fitted = port_now();
    fits = fit;
    leads = fit && (leads || port_now() - fitted > PLUGGED);
    port_set(USB_SEL, leads);
}

static void hear(bool good) {                   /* what has come of the question */
    switch (question) {
    case SYNC:
    case BY_HAND:
        question += good;
        break;
    case WANTS_FLAT:
        wants_flat = good && boson_number();
        question = WANTS_TABLE;
        break;
    case WANTS_TABLE:
        wants_table = good && boson_number();
        question = WANTS_FLAT;
        if (may && (wants_flat || wants_table) && !flattens) flatten();
        break;
    case SWITCH:
        question = FLAT;
        break;
    case FLAT:
        wished = wants_flat = wants_table = false;
        question = WANTS_FLAT;
        break;
    }
}

static void talk(void) {
    enum boson_state s = boson_poll();
    if (s == BOSON_WAITS) return;
    if (s != BOSON_IDLE) hear(s == BOSON_ANSWERED);
    uint32_t t = port_now() - asked;
    if (wished && !flattens && (question == WANTS_FLAT || question == WANTS_TABLE)) flatten();
    else if ((question < WANTS_FLAT && t < AGAIN) || (question == WANTS_FLAT && t < EVERY)) return;
    if (question >= SWITCH && port_now() - flat < GIVES_WAY) return;            /* on a nearly empty battery the lights do so first (lamps.c) */
    asked = port_now();
    if (asks[question].numbered) boson_ask_number(asks[question].function, asks[question].number);
    else boson_ask(asks[question].function, NULL, 0);
}

void core_poll(void) {
    uint32_t t = port_now() - since;
    bool alive = picture_status()->alive & 1;
    if (alive) seen = port_now();
    if (flattens && port_now() - flat > FLATTENS) flattens = false;
    if (shutter && state == RUNS && port_now() - moves > SHUTTER) shutter = false;
    if (state == BOOTS || state == RUNS) socket();
    switch (state) {
    case RISES:
        if (t > SUPPLY) {
            fpga_change(FPGA_CTRL, 0, CTRL_CORE);
            question = SYNC;
            wants_flat = wants_table = fits = false;
            shutter = true;                     /* by itself, once it has booted */
            now(BOOTS);
        }
        break;
    case BOOTS:
        if (alive && t > 100 * MS) {
            moves = port_now();
            now(RUNS);
        } else if (t > BOOT_AT_MOST) {
            failures += failures < 5;
            port_say("thermal core doesn't start");
            down();
        }
        break;
    case RUNS:
        talk();
        if (port_now() - seen > GONE) {
            failures += failures < 5;
            port_say("thermal core stopped");
            down();
        } else if (t > 10000 * MS) failures = 0;
        break;
    case FALLS:
        if (t > EMPTIES) now(stops ? OFF : BROKEN);
        break;
    case BROKEN:
        if (stops) now(OFF);
        else if (t > (uint32_t)BACK_AFTER << failures) {
            port_set(CORE_EN, true);
            now(RISES);
        }
        break;
    case OFF:
        break;
    }
}

bool core_stop(void) {
    stops = true;
    if (state != OFF && state != FALLS && state != BROKEN) down();
    return state == OFF;
}

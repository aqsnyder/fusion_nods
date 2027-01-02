#include "core.h"

#include "boson.h"
#include "fpga.h"
#include "picture.h"
#include "port.h"
#include "unit.h"

/* us */
enum { MS = 1000, SUPPLY = 20 * MS, BOOT_AT_MOST = 8000 * MS, GONE = 2000 * MS, EMPTIES = 300 * MS, BACK_AFTER = 1000 * MS,
       EVERY = 2000 * MS, AGAIN = 100 * MS, FLATTENS = 700 * MS, SHUTTER = 1500 * MS, GIVES_WAY = 40 * MS, PLUGGED = 100 * MS, FOLLOWS = 3000 * MS };
static enum { OFF, RISES, BOOTS, RUNS, FALLS, BROKEN } state;
static uint32_t since, seen, asked, flat;       /* when its last picture was, it was asked last, and its last flat field began */
static int failures;
static bool may = true, wished, stops = true, flattens; /* wished: by the wearer */
static bool rests, slept;                       /* nobody looks at the heat, so it is off; it has been, and has no picture since */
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

/* From its sync to its first pixel the core takes a time that FLIR only gives as "about", and that varies a little. But each of its rows is wanted at a
 * certain moment, and the FPGA keeps none for long. So the FPGA notes when that pixel comes, and the sync is moved until it comes when it is due. What follows is
 * in clocks of the FPGA, 148.5 to a microsecond */
enum { STEP = 5000,                             /* that it is moved in one picture: 34 us. FLIR wants 60.0 +- 0.25 Hz, and gets that even when two steps fall into one */
       FINE = 3000,                             /* so far off is good enough: 20 us of the 100 that the tables leave */
       ASTRAY = 7500,                           /* 50 us: that isn't found in a core that follows and has been measured before */
       ROUND = 32,                              /* pictures without a step that are looked at together */
       STRAYS = 3,                              /* so many of them at either end don't count: the first still belong to syncs from before the last step, and one may come at quite another time */
       SURE = 3 };                              /* rounds in a row, and it is told to the wearer */
static uint32_t takes;                          /* what is known of that time. It stays while the goggle is off, so the next start begins with it */
static uint32_t looked;                         /* the last picture in which this was done */
static int pictures;                            /* of this round so far */
static int32_t came[ROUND];                     /* how far from when they were due the core's came in them, the earliest first */
static bool odd;                                /* one of them had another number of rows than it should */
static int astray, torn;                        /* rounds in a row with pictures at a wrong time, and with such odd ones */

bool core_in_step(void) { return astray < SURE; }
bool core_whole(void) { return torn < SURE; }

static int32_t apart(uint32_t a, uint32_t b) {  /* from b to a, the shorter way round the frame */
    int32_t frame = (int32_t)fpga_is(FPGA_FRAME), d = (int32_t)(a - b);
    return d > frame / 2 ? d - frame : d < -frame / 2 ? d + frame : d;
}

static uint32_t moved(uint32_t place, int32_t by) {             /* less than a frame */
    uint32_t frame = fpga_is(FPGA_FRAME);
    return (place + frame + (uint32_t)by) % frame;
}

static uint32_t due(void) { return unit->heat_due[(fpga_is(FPGA_CTRL) & CTRL_HALF) != 0]; }

static void keep_step(bool measures) {
    const struct fpga_status *s = picture_status();
    if (s->picture == looked) return;
    looked = s->picture;
    int32_t way = apart(moved(due(), -(int32_t)takes), fpga_is(FPGA_HEAT_AT));
    if (way) fpga_set(FPGA_HEAT_AT, moved(fpga_is(FPGA_HEAT_AT), way > STEP ? STEP : way < -STEP ? -STEP : way));
    if (way || !measures) pictures = 0;
    else {
        int32_t late = apart((s->core >> 12) * 4, due());
        int i = pictures++;
        odd = (odd && i) || (s->core & 4095) != (fpga_is(FPGA_CORE_320) ? 256 : 512);
        for (; i && came[i - 1] > late; i--) came[i] = came[i - 1];
        came[i] = late;
    }
    if (pictures < ROUND) return;
    int32_t off = (came[STRAYS] + came[ROUND - 1 - STRAYS]) / 2;
    if (off > FINE || off < -FINE) takes = moved(takes, off);
    astray = off < ASTRAY && off > -ASTRAY ? 0 : astray < SURE ? astray + 1 : SURE;
    torn = !odd ? 0 : torn < SURE ? torn + 1 : SURE;
    pictures = 0;
}

static void now(int s) {
    state = s;
    since = port_now();
}

static void forget(void) {                      /* what belongs to the time before it was switched off */
    flattens = shutter = leads = false;
    astray = torn = 0;
}

void core_start(void) {
    failures = 0;
    stops = wished = rests = slept = false;
    forget();
    if (!takes) takes = moved(unit->heat_takes, 0);
    fpga_set(FPGA_HEAT_AT, moved(due(), -(int32_t)takes));
    port_set(CORE_EN, true);
    now(RISES);
}

static void down(void) {                        /* its lines first, then its supply */
    fpga_change(FPGA_CTRL, CTRL_CORE, 0);
    port_set(USB_SEL, false);
    port_set(CORE_EN, false);
    forget();
    now(FALLS);
}

void core_flat(void) { wished = true; }
void core_may_freeze(bool m) { may = m; }
bool core_runs(void) { return state == RUNS && port_now() - seen < GONE; }
bool core_flattens(void) { return flattens; }
bool core_shutter(void) { return shutter; }
bool core_rests(void) { return rests; }
bool core_wakes(void) { return slept && !rests; }

void core_rest(bool r) {
    if (r == rests || (r && (leads || (state != RUNS && state != BOOTS)))) return;
    if (r) {
        slept = true;
        down();
    }
    rests = r;
}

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
    keep_step(state == RUNS && alive && !flattens && (question >= WANTS_FLAT || t > FOLLOWS));          /* one that only doesn't answer may follow all the same */
    switch (state) {
    case RISES:
        if (t > SUPPLY) {
            fpga_change(FPGA_CTRL, 0, CTRL_CORE);
            boson_forget();                     /* or an answer to what it was asked before it stopped would do for this question */
            question = SYNC;
            wants_flat = wants_table = fits = false;
            shutter = true;                     /* by itself, once it has booted */
            now(BOOTS);
        }
        break;
    case BOOTS:
        if (alive && t > 100 * MS) {
            moves = port_now();
            slept = false;
            now(RUNS);
        } else if (t > BOOT_AT_MOST) {
            failures += failures < 5;
            port_say("thermal core doesn't start");
            slept = false;                      /* from here on it is a fault like others */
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
        if (t > EMPTIES) now(stops || slept ? OFF : BROKEN);
        break;
    case BROKEN:
        if (stops) now(OFF);
        else if (t > (uint32_t)BACK_AFTER << failures) {
            port_set(CORE_EN, true);
            now(RISES);
        }
        break;
    case OFF:
        if (!stops && !rests) {
            core_start();
            slept = true;
        }
        break;
    }
}

bool core_stop(void) {
    stops = true;
    if (state != OFF && state != FALLS && state != BROKEN) down();
    return state == OFF;
}

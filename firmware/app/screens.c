#include "screens.h"

#include <math.h>

#include "air.h"
#include "fpga.h"
#include "picture.h"
#include "port.h"
#include "screen.h"

/* us. Each screen board counts for 0.19 to 0.47 s from when its 5 V stand (its U10 and U8). From POD_EN on a sequencer brings the screen's supplies up in 90 ms, 104 at
 * most. Then the board itself holds the screen in reset until a capacitor is full: 15 ms as a rule, 45 at most (hw/display-board/README.md, "When the reset
 * goes"). RISES outlasts both, also when this chip's clock is 2 % fast. So our own line ends the reset, and RESET counts from there: a screen loads its own
 * settings first and hears nothing meanwhile */
enum { MS = 1000, FILLS = 500 * MS, RISES = 155 * MS, RESET = 25 * MS, EMPTIES = 500 * MS, LOOK = 2 * MS, ASK = 1000 * MS, LISTEN = 1000 * MS,
       BACK_AFTER = 500 * MS, GOOD_AFTER = 10000 * MS, GIVES_WAY = 40 * MS };
enum state { OFF, FILLING, RISING, FREED, READY, STARTING, RUNS, FALLING, BROKEN };
static struct {
    enum state is;
    uint32_t since;
    int failures;
    uint8_t refused;
} pod[2];
static const enum port_out supply[2] = {POD_L_PWR, POD_R_PWR};

static struct {                                 /* what is being sent, to whom, and when all of it had gone into the queue */
    enum { REST, SENDS, WENT } is;
    unsigned to, part;
    struct screen_play play;
} job;
/* The thermometers beside them share their wires. So every second one of them is asked, for its warmth or for the damp, and only while there is nothing to say to
 * the screens. One that is silent is no fault of its screen */
static struct {
    enum { QUIET, TOLD, MEASURES, ASKED } is;
    unsigned question;                          /* bit 0: of which one, bit 1: how damp it is */
    uint32_t since;
    uint8_t refused, lost[4];                   /* answers in a row, by question */
    float says[4];                              /* by question. NAN: none for a while, or never */
} air;
static struct fpga_status seen;
static uint32_t looked, asked;
static int level, told;                         /* brightness wished, and sent */
static uint32_t wished;                         /* when. On a nearly empty battery the infrared lights give way first (lamps.c), and that takes a few ms */
static bool stops, said;                        /* going off; and the screens' maker's last command has been sent */

static uint8_t refused(int e) { return seen.refused >> (16 + 8 * e) & 255; }

static void now(int e, enum state s) {
    pod[e].is = s;
    pod[e].since = port_now();
}

unsigned screens_run(void) { return (pod[0].is == RUNS) | (pod[1].is == RUNS) << 1; }
int screens_level(void) { return level > told ? level : told; }

void screens_bright(int l) {
    if (l == level) return;
    level = l;
    wished = port_now();
}

static float most(int question) {               /* of what both say. fmaxf() passes over a NAN */
    return fmaxf(pod[0].is == RUNS ? air.says[question] : NAN, pod[1].is == RUNS ? air.says[question + 1] : NAN);
}

float screens_celsius(void) { return most(0); }
float screens_damp(void) { return most(2); }

static void down(int e) {                       /* the sequencer takes its supplies back in order; its 5 V has to stay meanwhile */
    fpga_change(FPGA_LINES, (LINES_SCREEN | LINES_SCREEN_RUNS) << e, 0);
    now(e, FALLING);
}

static void broken(int e) {
    down(e);
    pod[e].failures += pod[e].failures < 4;
    port_say(e ? "right screen broken" : "left screen broken");
}

void screens_feed(void) {
    for (int e = 0; e < 2; e++) port_set(supply[e], true);
}

void screens_start(uint32_t fed) {
    stops = said = false;
    job.is = REST;
    told = -1;
    air.is = QUIET;
    air.question = 0;
    for (int i = 0; i < 4; i++) {
        air.says[i] = NAN;
        air.lost[i] = 0;
    }
    for (int e = 0; e < 2; e++) {
        pod[e].failures = 0;
        pod[e].is = FILLING;
        pod[e].since = fed;
    }
}

static void send(unsigned to, unsigned part) {
    fpga_look(&seen);
    for (int e = 0; e < 2; e++) pod[e].refused = refused(e);
    job.to = to;
    job.part = part;
    job.is = screen_play(&job.play, part) ? SENDS : WENT;       /* no commands for this in the calibration: then none are needed */
    looked = asked = port_now();
}

static void answered(void) {                    /* all has gone out: did both of them acknowledge it? */
    job.is = REST;
    for (int e = 0; e < 2; e++) {
        if (!(job.to >> e & 1)) continue;
        if (refused(e) != pod[e].refused) broken(e);
        else if (pod[e].is == STARTING) {
            now(e, RUNS);
            told = -1;
        }
    }
    if (job.part == SCREEN_STOP) said = true;
}

static void heard(float says) {                 /* NAN: nothing. Once or twice that doesn't matter */
    uint8_t *lost = &air.lost[air.question];
    if (!isnan(says)) *lost = 0;
    else if (*lost < 3) ++*lost;
    if (!*lost || *lost == 3) air.says[air.question] = says;
    air.question = (air.question + 1) & 3;
    air.is = QUIET;
}

static void ask(unsigned run) {                 /* the next question to a thermometer */
    int e = air.question & 1;
    air.since = port_now();
    if (!(run >> e & 1)) {
        heard(NAN);
        return;
    }
    fpga_look(&seen);
    looked = port_now();
    air.refused = refused(e);
    if (air_measure((unsigned)BUS_SCREEN << e)) air.is = TOLD;
}

static void listen(void) {                      /* one step towards its answer */
    int e = air.question & 1;
    bool damp = air.question & 2;
    if (air.is == MEASURES) {
        if (port_now() - looked > AIR_TAKES && air_fetch((unsigned)BUS_SCREEN << e, damp)) air.is = ASKED;
        return;
    }
    if (port_now() - looked <= LOOK) return;
    fpga_look(&seen);
    looked = port_now();
    if (seen.waiting & 1023) return;
    float says;
    if (refused(e) != air.refused) heard(NAN);
    else if (air.is == TOLD) air.is = MEASURES;
    else heard((damp ? air_percent : air_celsius)(seen.got, &says) ? says : NAN);
}

static void talk(void) {
    if (air.is != QUIET) {
        listen();
        return;
    }
    unsigned ready = (pod[0].is == READY) | (pod[1].is == READY) << 1, run = screens_run();
    for (int e = 0; e < 2; e++)
        if (pod[e].is >= FILLING && pod[e].is <= FREED) ready = 0;              /* better both at once */
    if (job.is == SENDS) {
        if (screen_go_on(&job.play, job.to * BUS_SCREEN)) {
            job.is = WENT;
            looked = port_now();
        }
    } else if (job.is == REST) {
        if (stops) {
            if (run && !said) send(run, SCREEN_STOP);
            said |= job.is == REST;             /* nobody listens */
        } else if (ready) {
            for (int e = 0; e < 2; e++)
                if (ready >> e & 1) now(e, STARTING);
            send(ready, SCREEN_START);
        } else if (run) {
            bool changes = told < 0 || (level != told && port_now() - wished > GIVES_WAY);
            if (changes) told = level;
            if (changes || port_now() - asked > ASK) send(run, SCREEN_LEVEL + (unsigned)told);          /* again and again: a screen that lost its supply won't answer */
            else if (port_now() - air.since > LISTEN) ask(run);
        }
    }
    if (job.is != REST && port_now() - looked > LOOK) {
        fpga_look(&seen);
        looked = port_now();
        if (job.is == WENT && (seen.waiting & 1023) == 0) answered();
    }
}

void screens_poll(void) {
    for (int e = 0; e < 2; e++) {
        uint32_t t = port_now() - pod[e].since;
        switch (pod[e].is) {
        case FILLING:
            if (t > FILLS && !stops) {
                fpga_change(FPGA_LINES, 0, LINES_SCREEN << e);
                now(e, RISING);
            }
            break;
        case RISING:
            if (t > RISES) {
                fpga_change(FPGA_LINES, 0, LINES_SCREEN_RUNS << e);
                now(e, FREED);
            }
            break;
        case FREED:
            if (t > RESET) now(e, READY);
            break;
        case RUNS:
            if (t > GOOD_AFTER) pod[e].failures = 0;
            break;
        case FALLING:
            if (t > EMPTIES) now(e, BROKEN);
            break;
        case BROKEN:                            /* once more, later each time */
            if (!stops && t > (uint32_t)BACK_AFTER << pod[e].failures) now(e, FILLING);
            break;
        default:
            break;
        }
    }
    talk();
}

bool screens_stop(void) {
    stops = true;
    if (!said && picture_lives()) return false; /* screens_poll sends the last command first, if the FPGA is still there to do it */
    bool off = true;
    for (int e = 0; e < 2; e++) {
        if (pod[e].is > FILLING && pod[e].is < FALLING) down(e);
        if (pod[e].is == FALLING) off = false;
    }
    if (off)
        for (int e = 0; e < 2; e++) {
            port_set(supply[e], false);
            now(e, OFF);
        }
    return off;
}

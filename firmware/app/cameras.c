#include "cameras.h"

#include "camera.h"
#include "fpga.h"
#include "light.h"
#include "picture.h"
#include "port.h"

/* us. The FPGA itself waits 110 ms from the supplies to the end of the reset (CAM_WAIT) */
enum { MS = 1000, RISE_AT_MOST = 400 * MS, WAKE = 25 * MS, SUPPLY_STAYS = 200 * MS, LOOK = 2 * MS, BACK_AFTER = 250 * MS, GOOD_AFTER = 10000 * MS,
       SAME_AT_MOST = 90,                       /* pictures: the sum of millions of noisy pixels is never the same twice, unless none come ... */
       SAME_SEES = 8,                           /* ... or the FPGA shows an old one for a moment, while the exposure is longer */
       WHITE = 249,                             /* or all of them are blinded: the mean of its pixels */
       REFUSED_AT_MOST = 8 };
enum state { OFF, RISES, READY, TOLD, WAKES, RUNS, BROKEN };
static struct {
    enum state is;
    uint32_t since;
    int failures;                               /* one after the other */
    uint8_t refused;                            /* bytes that it hadn't acknowledged when this state began */
    uint32_t meter;                             /* its last picture's brightness, and for how many pictures it has been the same */
    int same;
} cam[2];
static unsigned told;                           /* those that the light meter goes by */

/* The cameras that are being set up. One job at a time, for all that are ready when it begins */
static struct {
    enum { REST, SENDS, EMPTIES, WAKING } is;
    unsigned who;
    struct camera_setup setup;
} job;
static struct fpga_status seen;
static uint32_t looked, stopped, picture;       /* `looked`: when `seen` was read, or something was sent of which it can't know */
static bool night, held, stops;

static void look(void) {
    fpga_look(&seen);
    looked = port_now();
}

static uint8_t refused(int e) { return seen.refused >> 8 * e & 255; }

static void now(int e, enum state s) {
    cam[e].is = s;
    cam[e].since = port_now();
    cam[e].refused = refused(e);
    cam[e].same = SAME_SEES;                    /* it has yet to show something */
}

static bool sees(int e) { return cam[e].is == RUNS && cam[e].same < SAME_SEES; }
unsigned cameras_see(void) { return sees(0) | sees(1) << 1; }

static void tell(void) {
    if (cameras_see() != told) picture_cameras(told = cameras_see());
}

static void broken(int e) {
    fpga_change(FPGA_CTRL, CTRL_CAMERA << e, 0);
    fpga_change(FPGA_LINES, LINES_CAMERA << e, 0);
    cam[e].failures += cam[e].failures < 5;
    now(e, BROKEN);
    tell();
    port_say(e ? "right camera broken" : "left camera broken");
}

void cameras_start(bool at_night) {
    night = at_night;
    held = stops = false;
    job.is = REST;
    look();
    for (int e = 0; e < 2; e++) {
        cam[e].failures = 0;
        now(e, RISES);
    }
    fpga_change(FPGA_LINES, 0, 3 * LINES_CAMERA);
    light_start(night);
    picture_cameras(told = 0);
}

void cameras_change(bool to_night) {
    night = to_night;
    held = true;
    job.is = REST;
    fpga_change(FPGA_CTRL, 3 * CTRL_CAMERA, 0);
    for (int e = 0; e < 2; e++)
        if (cam[e].is >= TOLD && cam[e].is <= RUNS) now(e, READY);
    tell();
}

void cameras_go(void) {
    held = false;
    light_start(night);
}

/* Refused bytes show a camera that has gone, a sum that never changes one that sends no picture */
static void watch(int e) {
    if (port_now() - cam[e].since > GOOD_AFTER) cam[e].failures = 0;
    const struct fpga_status *s = picture_status();
    if (s->picture == picture) return;
    cam[e].same = s->light[e] == cam[e].meter && s->light[e] < WHITE * FPGA_CAM_COLS * camera_rows() ? cam[e].same + 1 : 0;
    cam[e].meter = s->light[e];
    if (cam[e].same > SAME_AT_MOST || (uint8_t)((s->refused >> 8 * e) - cam[e].refused) > REFUSED_AT_MOST) broken(e);
}

static void set_up(bool fresh) {
    if (job.is == REST) {
        job.who = (cam[0].is == READY) | (cam[1].is == READY) << 1;
        if (!job.who || held) return;
        look();
        for (int e = 0; e < 2; e++)
            if (job.who >> e & 1) now(e, TOLD);
        camera_begin(&job.setup, job.who, night);
        job.is = SENDS;
    }
    if (job.is == SENDS && camera_go_on(&job.setup)) {
        looked = port_now();
        job.is = EMPTIES;
    } else if (job.is >= EMPTIES && fresh && (seen.waiting & 1023) == 0) {      /* all has gone out: whoever refused some of it is left out */
        bool woken = job.is == WAKING;
        for (int e = 0; e < 2; e++) {
            if (!(job.who >> e & 1)) continue;
            if (cam[e].is == TOLD && refused(e) != cam[e].refused) broken(e);
            if (cam[e].is != TOLD) job.who &= ~(1u << e);
            else if (woken) now(e, WAKES);
        }
        job.is = woken || !job.who ? REST : WAKING;
        if (job.is == REST) return;
        light_first(job.who);
        camera_wake(job.who);
        looked = port_now();
    }
}

void cameras_poll(void) {
    bool fresh = false, asks = job.is != REST;
    for (int e = 0; e < 2; e++) {
        uint32_t t = port_now() - cam[e].since;
        asks |= cam[e].is == RISES;
        if (cam[e].is == WAKES && t > WAKE) {
            fpga_change(FPGA_CTRL, 0, CTRL_CAMERA << e);
            now(e, RUNS);
        } else if (cam[e].is == RUNS) watch(e);
        else if (cam[e].is == BROKEN && !stops && t > (uint32_t)BACK_AFTER << cam[e].failures) {
            fpga_change(FPGA_LINES, 0, LINES_CAMERA << e);
            now(e, RISES);
        }
    }
    picture = picture_status()->picture;
    if (asks && port_now() - looked > LOOK) {
        look();
        fresh = true;
    }
    if (fresh)
        for (int e = 0; e < 2; e++) {
            if (cam[e].is != RISES) continue;
            if (seen.waiting >> (16 + e) & 1) now(e, READY);
            else if (port_now() - cam[e].since > RISE_AT_MOST) broken(e);
        }
    set_up(fresh);
    tell();
}

bool cameras_stop(void) {
    if (!stops) {
        stops = true;
        stopped = port_now();
        job.is = REST;
        fpga_change(FPGA_CTRL, 3 * CTRL_CAMERA, 0);
        fpga_change(FPGA_LINES, 3 * LINES_CAMERA, 0);
        for (int e = 0; e < 2; e++) now(e, OFF);
        tell();
    }
    return port_now() - stopped > SUPPLY_STAYS;
}

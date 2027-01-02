#include "cameras.h"

#include "camera.h"
#include "fpga.h"
#include "light.h"
#include "picture.h"
#include "port.h"

/* us. The FPGA itself waits 110 ms from the supplies to the end of the reset (CAM_WAIT). It takes Sony's 8 pictures after a start for not yet steady,
 * and shows none of them (CAM_SKIP) */
enum { MS = 1000, RISE_AT_MOST = 400 * MS, WAKE = 25 * MS, SUPPLY_STAYS = 200 * MS, LOOK = 2 * MS, BACK_AFTER = 250 * MS, GOOD_AFTER = 10000 * MS,
       HEARS_AT_MOST = 100 * MS, ENDS = 18 * MS,        /* the queue takes 15 ms at most, and a picture a little less than 17 */
       BLIND = 8, MISSING_AT_MOST = 30,         /* pictures in a row that it was to send and hasn't */
       REFUSED_AT_MOST = 8 };
/* A camera may only lose its sync and its supplies when it sleeps, and the picture that it was sending is out. So it is told to (TIRED until the
 * queue has room for that, HEARS until all has gone out), sends the rest (DOZES), and `then` it is something else */
enum state { OFF, RISES, READY, TOLD, WAKES, RUNS, TIRED, HEARS, DOZES, BROKEN };
static struct {
    enum state is, then;
    uint32_t since;
    int failures;                               /* one after the other */
    uint8_t refused;                            /* bytes that it hadn't acknowledged when this state began */
    int missing;                                /* its last pictures, in a row */
} cam[2];
static unsigned told;                           /* those that the light meter goes by */

/* The cameras that are being set up. One job at a time, for all that are ready when it begins */
static struct {
    enum { REST, SENDS, EMPTIES, WAKING } is;
    unsigned who;
    struct camera_setup setup;
} job;
static struct fpga_status seen;
static uint32_t looked, picture;                /* `looked`: when `seen` was read, or something was sent of which it can't know */
static bool night, held, rests, stops;

static void look(void) {
    fpga_look(&seen);
    looked = port_now();
}

static uint8_t refused(int e) { return seen.refused >> 8 * e & 255; }

static void now(int e, enum state s) {
    cam[e].is = s;
    cam[e].since = port_now();
    cam[e].refused = refused(e);
    cam[e].missing = BLIND;                     /* it has yet to show something */
}

static bool sees(int e) { return cam[e].is == RUNS && cam[e].missing < BLIND; }
unsigned cameras_see(void) { return sees(0) | sees(1) << 1; }

static void tell(void) {
    if (cameras_see() != told) picture_cameras(told = cameras_see());
}

static void gone(int e) {
    fpga_change(FPGA_CTRL, CTRL_CAMERA << e, 0);
    if (cam[e].then != READY) fpga_change(FPGA_LINES, LINES_CAMERA << e, 0);
    now(e, cam[e].then);
}

static void leave(int e, enum state then) {
    cam[e].then = then;
    if (cam[e].is == WAKES || cam[e].is == RUNS) now(e, TIRED);
    else if (cam[e].is < TIRED || cam[e].is > DOZES) gone(e);
}

static void broken(int e) {
    leave(e, BROKEN);
    cam[e].failures += cam[e].failures < 5;
    tell();
    port_say(e ? "right camera broken" : "left camera broken");
}

void cameras_start(bool at_night) {
    night = at_night;
    held = rests = stops = false;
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

static void sleep(void) {
    job.is = REST;
    for (int e = 0; e < 2; e++)
        if (cam[e].is >= TOLD && cam[e].is <= RUNS) leave(e, READY);
    tell();
}

void cameras_change(bool to_night) {
    night = to_night;
    held = true;
    sleep();
}

bool cameras_asleep(void) {
    for (int e = 0; e < 2; e++)
        if (cam[e].is >= WAKES && cam[e].is <= DOZES) return false;
    return true;
}

void cameras_go(void) {
    held = false;
    light_start(night);
}

void cameras_rest(bool r) {
    if (r == rests) return;
    rests = r;
    if (r) sleep();
    else if (!held) light_start(night);         /* it goes on from the light that there was */
}

bool cameras_rests(void) { return rests; }

/* Refused bytes show a camera that has gone, missing rows one that sends no picture */
static void watch(int e) {
    if (port_now() - cam[e].since > GOOD_AFTER) cam[e].failures = 0;
    const struct fpga_status *s = picture_status();
    if (s->picture == picture) return;
    cam[e].missing = picture_came() >> e & 1 ? 0 : cam[e].missing + 1;
    if (cam[e].missing > MISSING_AT_MOST || (uint8_t)((s->refused >> 8 * e) - cam[e].refused) > REFUSED_AT_MOST) broken(e);
}

static void set_up(bool fresh) {
    if (job.is == REST) {
        job.who = (cam[0].is == READY) | (cam[1].is == READY) << 1;
        if (!job.who || held || rests) return;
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

static void goes_on(int e, bool fresh) {
    uint32_t t = port_now() - cam[e].since;
    switch (cam[e].is) {
    case RISES:
        if (fresh && seen.waiting >> (16 + e) & 1) now(e, READY);
        else if (fresh && t > RISE_AT_MOST) broken(e);
        break;
    case WAKES:
        if (t > WAKE) {
            fpga_change(FPGA_CTRL, 0, CTRL_CAMERA << e);
            now(e, RUNS);
        }
        break;
    case RUNS:
        watch(e);
        break;
    case TIRED:
        if (camera_sleep(1u << e)) {
            looked = port_now();
            now(e, HEARS);
        }
        break;
    case HEARS:
        if ((fresh && (seen.waiting & 1023) == 0) || t > HEARS_AT_MOST) now(e, DOZES);
        break;
    case DOZES:
        if (t > ENDS) gone(e);
        break;
    case BROKEN:
        if (!stops && t > (uint32_t)BACK_AFTER << cam[e].failures) {
            fpga_change(FPGA_LINES, 0, LINES_CAMERA << e);
            now(e, RISES);
        }
        break;
    default:
        break;
    }
}

void cameras_poll(void) {
    bool asks = job.is != REST, fresh;
    for (int e = 0; e < 2; e++) asks |= cam[e].is == RISES || cam[e].is == HEARS;
    fresh = asks && port_now() - looked > LOOK;
    if (fresh) look();
    for (int e = 0; e < 2; e++) goes_on(e, fresh);
    picture = picture_status()->picture;
    set_up(fresh);
    tell();
}

bool cameras_stop(void) {
    if (!stops) {
        stops = true;
        job.is = REST;
        for (int e = 0; e < 2; e++) leave(e, OFF);
    }
    bool lives = picture_lives(), off = true;   /* without the FPGA there is nobody to tell them */
    for (int e = 0; e < 2; e++) {
        if (!lives && cam[e].is != OFF) gone(e);
        off &= cam[e].is == OFF && port_now() - cam[e].since > SUPPLY_STAYS;
    }
    cameras_poll();
    return off;
}

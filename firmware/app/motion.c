#include "motion.h"

#include <math.h>
#include <string.h>

#include "imu.h"
#include "port.h"
#include "unit.h"

#define DEGREE 0.01745329f
enum { PATH = 128 };                            /* 0.13 s */
static struct point {
    uint32_t when;
    struct turn q;                              /* from the head to the world */
    float came[3], rate[3];                     /* mean rate since the point before, and now; radians per second */
} path[PATH];
static unsigned points;                         /* since the last gap */

static float zero[3], up[3];                    /* where the sky is, seen from the head */
static bool upright;                            /* `up` is known */
static float pace = 1, celsius = 25, peak;
static uint32_t last_seen;

/* Half seconds, one after the other, in which the sensor's zero may show itself */
static struct {
    float sum[3], squares[3], g[3], before[3];
    int n, seen;
    float lain;                                 /* seconds that the goggle has lain on a table */
    bool tell;
} rest;

static float swung, beyond, below;              /* radians in the last second about the axis through the ears; seconds up, and down */
static float trusted;                           /* seconds for which the wearer is believed that it isn't flipped up */
static bool flipped;

void motion_start(const float known[3]) {
    memcpy(zero, known, sizeof zero);
    memset(&rest, 0, sizeof rest);
    points = 0;
    peak = swung = beyond = below = trusted = 0;
    upright = flipped = false;
}

void motion_beat(float us) {
    if (us > 16000 && us < 17400) pace += (16666.67f / us - pace) / 64;
}

/* The sensor's zero wanders with its temperature. While the goggle lies on a table it can be read off. On a head that holds still, what is
 * left of the rate when all the wobbling is averaged out must be the zero as well. There it is followed slowly and in small steps, because
 * a head may also turn slowly on purpose */
static void watch_zero(const float rate[3], const float g[3]) {
    enum { HALF = 480 };
    for (int k = 0; k < 3; k++) {
        rest.sum[k] += rate[k];
        rest.squares[k] += rate[k] * rate[k];
        rest.g[k] += g[k];
    }
    if (++rest.n < HALF) return;
    float off[3], wobble = 0, tipped = 0, far = 0;
    for (int k = 0; k < 3; k++) {
        float mean = rest.sum[k] / HALF, now = rest.g[k] / HALF;
        off[k] = mean - zero[k];
        far = fmaxf(far, fabsf(off[k]));
        wobble = fmaxf(wobble, rest.squares[k] / HALF - mean * mean);
        tipped = fmaxf(tipped, fabsf(now - rest.before[k]));
        rest.before[k] = now;
        rest.sum[k] = rest.squares[k] = rest.g[k] = 0;
    }
    rest.n = 0;
    wobble = sqrtf(fmaxf(wobble, 0));
    if (wobble < 0.12f * DEGREE && tipped < 0.01f && far < 3 * DEGREE) {
        for (int k = 0; k < 3; k++) zero[k] += off[k] / 2;
        rest.seen = 32;
        rest.tell |= rest.lain < 4 && rest.lain + 0.5f >= 4;
        rest.lain += 0.5f;
        return;
    }
    rest.lain = 0;
    if (wobble > 2.5f * DEGREE || far > 2.5f * DEGREE) return;
    float most = rest.seen < 16 ? 2.5f * DEGREE : 0.3f * DEGREE;
    rest.seen += rest.seen < 63;
    for (int k = 0; k < 3; k++) zero[k] += fmaxf(-most, fminf(most, off[k])) / (rest.seen + 1);
}

/* 0 degrees is worn upright, 90 looks at the sky. Nobody looks further back than 110 with the goggle down, and flipped up it hangs at 130 */
static void watch_flip(float dt, float about_ears) {
    swung += (about_ears - swung) * dt;
    if (up[1] * up[1] + up[2] * up[2] < 0.3f) return;           /* lies on one side: can't tell */
    float a = atan2f(up[2], -up[1]) / DEGREE;
    beyond = a > 110 || a < -150 ? beyond + dt : 0;
    below = a > -120 && a < 40 ? below + dt : 0;
    trusted = a > -120 && a < 90 ? 0 : fmaxf(trusted - dt, 0);
    if (!flipped) flipped = beyond > 0.3f && trusted <= 0;
    else if (below > 0.2f || (swung < -75 * DEGREE && a > -120 && a < 75)) flipped = false;
}

static void split(const struct imu_sample *s, float rate[3], float g[3]) {
    const float *m = unit->imu_axes;
    for (int k = 0; k < 3; k++, m += 3) {
        rate[k] = (m[0] * s->raw[1] + m[1] * s->raw[2] + m[2] * s->raw[3]) * IMU_RATE * unit->imu_scale;
        g[k] = (m[0] * s->raw[4] + m[1] * s->raw[5] + m[2] * s->raw[6]) * IMU_G;
    }
    celsius = 25 + s->raw[0] / 256.0f;
    last_seen = s->when;
}

static float length(const float v[3]) {
    return sqrtf(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
}

/* The sky: carried along by the turns, and pulled slowly to where the acceleration points while that is about 1 g */
static void find_up(const float angle[3], const float g[3], float share) {
    float size = length(g), x = up[0], y = up[1], z = up[2];
    if (!upright) {
        if (size < 0.7f || size > 1.3f) return;
        upright = true;
        share = 1;
    }
    up[0] = x - (angle[1] * z - angle[2] * y);
    up[1] = y - (angle[2] * x - angle[0] * z);
    up[2] = z - (angle[0] * y - angle[1] * x);
    if (size > 0.7f && size < 1.3f)
        for (int k = 0; k < 3; k++) up[k] += (g[k] / size - up[k]) * share;
}

static void take(const struct imu_sample *s) {
    float rate[3], g[3], angle[3] = {0, 0, 0}, dt = 0;
    split(s, rate, g);
    watch_zero(rate, g);
    uint32_t when = s->when - (uint32_t)unit->imu_late;
    if (points) {
        dt = (int32_t)(when - path[(points - 1) % PATH].when) * 1e-6f * pace;
        if (dt < 0 || dt > 0.02f) dt = points = 0;              /* samples are missing: start afresh */
    }
    struct point *now = &path[points % PATH], *was = &path[(points - 1) % PATH];
    now->when = when;
    now->q = (struct turn){1, 0, 0, 0};
    for (int k = 0; k < 3; k++) {
        now->rate[k] = rate[k] - zero[k];
        now->came[k] = points ? 0.5f * (now->rate[k] + was->rate[k]) : now->rate[k];
        angle[k] = now->came[k] * dt;
    }
    if (points) {
        struct turn q = turn_mul(was->q, turn_by(angle));
        float fix = 1.5f - 0.5f * (q.w * q.w + q.x * q.x + q.y * q.y + q.z * q.z);
        now->q = (struct turn){q.w * fix, q.x * fix, q.y * fix, q.z * fix};
    }
    points++;
    peak = fmaxf(length(now->rate), peak * (1 - dt / 0.3f));
    find_up(angle, g, dt / 0.7f);
    if (upright) watch_flip(dt, now->rate[0]);
}

void motion_poll(void) {
    struct imu_sample s;
    while (imu_next(&s)) take(&s);
}

void motion_doze(void) {
    struct imu_sample s;
    float rate[3], g[3];
    while (imu_next(&s)) {
        split(&s, rate, g);
        find_up((float[3]){0, 0, 0}, g, 0.25f);
        if (upright) watch_flip(1 / 30.0f, 0);
    }
}

bool motion_at(uint32_t when, struct turn *q) {
    if (points < 2) return false;
    unsigned i = points - 1, oldest = points > PATH ? points - PATH : 0;
    const struct point *p = &path[i % PATH];
    const float *rate = p->rate;
    int32_t after = (int32_t)(when - p->when);
    if (after > 10000) return false;
    while (after < 0) {
        rate = p->came;
        if (i-- == oldest) return false;
        p = &path[i % PATH];
        after = (int32_t)(when - p->when);
    }
    float t = after * 1e-6f * pace;
    *q = turn_mul(p->q, turn_by((float[3]){rate[0] * t, rate[1] * t, rate[2] * t}));
    return true;
}

float motion_turns(void) { return peak; }
bool motion_flipped_up(void) { return flipped; }
bool motion_lives(void) { return points > 0 && port_now() - last_seen < 20000; }
float motion_lies(void) { return rest.lain; }
float motion_celsius(void) { return celsius; }

void motion_is_down(float seconds) {
    flipped = false;
    trusted = seconds;
    beyond = 0;
}

void motion_zero(float out[3]) { memcpy(out, zero, sizeof zero); }

bool motion_lay(void) {
    bool tell = rest.tell;
    rest.tell = false;
    return tell;
}

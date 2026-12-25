#include "light.h"

#include <math.h>
#include <string.h>

#include "camera.h"
#include "fpga.h"
#include "unit.h"

/* The tone curve is 255 asinh(x / 90) / asinh(4095 / 90), x the steps above black (gateware/model/tables.py). A picture whose mean stands
 * at 90 of 255 looks right */
#define CURVE 90.0f
#define CURVE_TOP 4.511f                        /* asinh(4095 / 90) */
#define RIGHT 211.0f                            /* 90 sinh(90 / 255 * 4.511) */
#define MOST_LIFT 24.0f                         /* brighter than that only shows more noise */
enum { FULL_STEPS = 16,                         /* of the camera for an electron on a dark night, so that its own steps don't show */
       DELAY = 2,                               /* the second picture that the camera sends after a message is the first to be exposed that way */
       TO_DAY = 400, TO_NIGHT = 100,            /* electrons */
       SURE = 30, SURE_AT_FIRST = 4 };          /* pictures in a row */

struct look {
    int rows[2], gain[2];
    float steps[2];                             /* for an electron, by the gain */
    float lift;                                 /* how many times brighter the FPGA makes it */
};
static struct look now, coming, past[4];
static int waits;                               /* pictures that the camera sends until `coming` holds */
static bool night, pulsed;
static unsigned cameras, unsure, pictures;
static float scene[2] = {5, 5};                 /* log2 of the electrons */
static float strange[2];                        /* how far off the last picture was, if that was more than twice or half as bright */

static float steps_for(float base, int gain) {
    return base * powf(10, gain * CAMERA_GAIN_STEP / 20);
}

static int gain_for(float times, int least) {
    int g = times > 1 ? (int)lrintf(20 * log10f(times) / CAMERA_GAIN_STEP) : 0;
    return g < least ? least : g < CAMERA_GAIN_MOST ? g : CAMERA_GAIN_MOST;
}

static float brighter(void) {                   /* the eye that sees more: the other one may have a flap or a hand before it */
    if (cameras == 1) return scene[0];
    if (cameras == 2) return scene[1];
    return fmaxf(scene[0], scene[1]);
}

/* At night the exposure stays as long as it can be, and the camera's gain moves in steps of two, seldom: every such step makes the noise
 * reduction start afresh. What is between the FPGA does behind it, and what is beyond the camera's least gain. By day each camera goes its own way,
 * without any lift */
static struct look wanted(void) {
    struct look w = now;
    int most = camera_most();
    if (night) {
        float light = exp2f(brighter()), steps = FULL_STEPS, least = steps_for(unit->night_steps, CAMERA_GAIN_QUIET);
        while (steps > 1 && steps / 2 >= least && light * steps > RIGHT * (now.steps[0] < 0.75f * steps ? 0.75f : 1)) steps /= 2;
        int g = gain_for(steps / unit->night_steps, CAMERA_GAIN_QUIET);
        for (int e = 0; e < 2; e++) {
            w.rows[e] = most;
            w.gain[e] = g;
            w.steps[e] = steps_for(unit->night_steps, g);
        }
    } else for (int e = 0; e < 2; e++) {
        float times = RIGHT * 4 / (exp2f(scene[e]) * unit->day_steps);         /* than the longest exposure without gain gives */
        int rows = most, unit_rows = pulsed ? camera_pulse() : 2;
        if (times < 1) rows = (int)lrintf(times * most / unit_rows) * unit_rows;
        w.rows[e] = rows < unit_rows ? unit_rows : rows;
        w.gain[e] = gain_for(times * most / w.rows[e], 0);
        w.steps[e] = steps_for(unit->day_steps, w.gain[e]);
    }
    return w;
}

static bool differs(const struct look *a, const struct look *b) {
    for (int e = 0; e < 2; e++)
        if (fabsf(log2f(a->rows[e] * a->steps[e] / (b->rows[e] * b->steps[e]))) > 0.08f) return true;
    return false;
}

/* One message for both, so that they change in the same picture. A camera that is off or being set up doesn't mind, or gets it anew */
static bool send(const struct look *w, unsigned to) {
    if (to == 3 && w->rows[0] == w->rows[1] && w->gain[0] == w->gain[1]) return camera_expose(3, w->rows[0], w->gain[0]);
    bool sent = true;
    for (int e = 0; e < 2; e++)
        if (to >> e & 1) sent &= camera_expose(1u << e, w->rows[e], w->gain[e]);
    return sent;
}

/* What the noise reduction has to know of the noise: gateware/model/calm.py, settings() */
static void tell_noise(float steps) {
    float own = unit->night_noise * steps;
    fpga_set(FPGA_NR_TIME_SHOT, (uint32_t)lrintf(75 * steps));
    fpga_set(FPGA_NR_TIME_READ, (uint32_t)lrintf(75 * own * own));
    fpga_set(FPGA_NR_SPACE_SHOT, (uint32_t)lrintf(8 * steps));
    fpga_set(FPGA_NR_SPACE_READ, (uint32_t)lrintf(own * own));
    fpga_set(FPGA_HOT, (uint32_t)lrintf(10 * steps));
}

static void show(void) {
    now.lift = 1;
    int twice = 0;
    if (night) {
        now.lift = fminf(RIGHT / (exp2f(brighter()) * now.steps[0]), MOST_LIFT);
        while (twice < 3 && now.lift >= 2 << twice) twice++;
        tell_noise(now.steps[0]);
    }
    fpga_set(FPGA_NR_LIFT, (uint32_t)twice);
    fpga_set(FPGA_GAIN, (uint32_t)lrintf(now.lift * (256 >> twice)));
}

void light_start(bool at_night) {
    night = at_night;
    cameras = 0;
    waits = 0;
    unsure = pictures = 0;
    now = wanted();
}

void light_first(unsigned which) { send(waits ? &coming : &now, which); }
void light_cameras(unsigned which) { cameras = which; }

void light_picture(uint32_t picture, bool sends) {
    if (waits && sends && --waits == 0) now = coming;
    show();
    past[picture % 4] = now;
}

/* One picture alone that is far off is a flash, such as a shot, or a camera's first one. Only a second one like it is believed: otherwise the
 * pictures after a shot would go dark */
void light_meter(uint32_t picture, const uint32_t meter[2]) {
    const struct look *was = &past[picture % 4];
    float pixels = (float)FPGA_CAM_COLS * camera_rows();
    for (int e = 0; e < 2; e++) {
        if (!(cameras >> e & 1) || was->lift == 0) continue;
        float x = fmaxf(CURVE * sinhf(meter[e] / pixels / 255 * CURVE_TOP), 0.25f);
        float light = log2f(x * (night ? 1 : 4) * camera_most() / (was->lift * was->steps[e] * was->rows[e])), off = light - scene[e];
        bool far = fabsf(off) > 1, alone = far && strange[e] * off <= 0;
        strange[e] = far ? off : 0;
        if (alone) continue;
        scene[e] += off * (far ? 1 : fabsf(off) > 0.25f ? 0.5f : 0.1f);
        scene[e] = fmaxf(-5, fminf(24, scene[e]));
    }
    bool wrong = night ? brighter() > log2f(TO_DAY) : brighter() < log2f(TO_NIGHT);
    unsure = wrong ? unsure + 1 : 0;
    pictures++;
    if (waits) return;
    struct look w = wanted();
    if (differs(&w, &now) && send(&w, 3)) {
        coming = w;
        waits = DELAY;
    }
}

void light_pulsed(bool p) { pulsed = p; }
bool light_is_night(void) { return night; }
bool light_should_change(void) { return unsure > (pictures < 60 ? SURE_AT_FIRST : SURE); }
float light_scene(void) { return exp2f(brighter()); }

#include "picture.h"

#include <math.h>
#include <stdatomic.h>

#include "camera.h"
#include "light.h"
#include "motion.h"
#include "port.h"
#include "shifts.h"
#include "unit.h"

/* Times here are microseconds, and rows are the cameras', of 7.41 us or more: camera.h */
enum { PAUSE = 64,                              /* rows from the interrupt to the cameras' sync */
       LOOK = 18,                               /* rows after a picture's first one, now the light meters know about the one before it: at night it takes 14 */
       LEAD = 500 };                            /* before the FPGA asks for a row of tiles, it has to be there */

static atomic_uint calls;                       /* the interrupt's: how many have come, and when the last one did */
static atomic_uint called;
static unsigned seen;
static uint32_t irq, sync, coming;              /* the last interrupt, the sync after it, and the number of the picture that begins there */
/* What port_now counts in a true microsecond. The FPGA has a crystal, this chip has none, and in the cold its clock may be 3 % slow. Then the
 * last shifts of each picture would come too late if it went by its own time */
static float fast = 1;
static int beats;                               /* pictures in a row by which that is known */
static bool numbered, looked = true, broken;
static int row, rows;                           /* of tiles: the next one that is wanted, and how many there are */
static unsigned cameras, came;
static struct fpga_status status;

/* Longer exposures while the head holds still in the dark. `since`: pictures since the cameras sent one, `over`: for how many they expose for
 * the coming one, if they send it. `longs`: longer exposures in a row, for the average must begin afresh with them */
static struct { int since, over, longs; bool holds, metered; } still = {.since = 1, .over = 1};
#define DARK 4.0f                               /* electrons: with more light the camera's own noise hardly counts */
#define TWO 0.0244f                             /* radians per second: 1.4 degrees, so that a pixel doesn't smear in two pictures */

/* Rows from the cameras' sync to the one above the picture, which is the first that the FPGA wants */
static int first_row(void) { return (int)FPGA_CAM_FIRST + (int)(fpga_is(FPGA_CAM_SKIP) & 15) * (light_is_night() ? 2 : 1); }

void picture_calls(uint32_t when) {
    atomic_store_explicit(&called, when, memory_order_relaxed);
    atomic_fetch_add_explicit(&calls, 1, memory_order_release);
}

void picture_start(void) {
    seen = atomic_load(&calls);
    irq = port_now();
    numbered = broken = false;
    came = 0;
    beats = 0;
    looked = true;
    row = rows = shifts_rows();
    still.since = still.over = 1;
    still.longs = 0;
    still.holds = still.metered = false;
    fpga_set(FPGA_IRQ_AT, (fpga_is(FPGA_CAM_AT) + (camera_whole() - PAUSE) * fpga_is(FPGA_CAM_ROW)) % fpga_is(FPGA_FRAME));
}

void picture_cameras(unsigned c) { light_cameras(cameras = c); }
unsigned picture_came(void) { return came; }
const struct fpga_status *picture_status(void) { return &status; }
bool picture_fresh(void) { return numbered && port_now() - irq < 300; }
bool picture_lives(void) { return !broken && (int32_t)(port_now() - irq) < 100000; }

static int32_t after(float r) {                 /* so many rows, as port_now counts */
    return (int32_t)lrintf(r * camera_row_us() * fast);
}

/* Shall the cameras go on exposing during the coming picture, instead of sending it? */
static void plan(void) {
    static int wish = 1;
    float turns = motion_turns(), slack = wish > 1 ? 1.25f : 1;                 /* a little more is forgiven once it has begun */
    bool dark = cameras && light_scene() < DARK * slack;
    wish = !dark || turns > TWO * slack ? 1 : turns > TWO / 2 * slack ? 2 : 4;
    still.holds = still.since < wish || still.since == 3;                       /* after two without a sync the FPGA leaves out the third by itself */
    fpga_set(FPGA_HOLD, still.holds ? 16 | (coming & 15) : 0);
    still.over = still.since;
    if (still.holds) return;
    still.longs = still.over > 1 ? still.longs + 1 : 0;
    int most = still.over == 4 ? 8 : 16;
    fpga_set(FPGA_NR_MOST, still.longs && still.longs < most ? still.longs + 1 : most);
}

static void begins(void) {
    uint32_t when = atomic_load_explicit(&called, memory_order_relaxed);
    unsigned n = atomic_load(&calls);
    float now = (when - irq) / (float)(n - seen) / (camera_whole() * camera_row_us());
    if (numbered && fabsf(now - 1) < 0.045f) {
        beats += beats < 16;
        fast += (now - fast) / beats;
        motion_beat(fast);
    }
    coming += n - seen;
    seen = n;
    irq = when;
    sync = irq + after(PAUSE);
    if (!numbered) {
        fpga_look(&status);
        coming = status.picture + 1;
        numbered = true;
    }
    still.holds = false;
    if (light_is_night()) plan();
    row = light_is_night() ? 0 : rows;
    looked = false;
}

/* At least half of the rows that belong to the last picture */
static unsigned whole_ones(void) {
    int wants = camera_rows() / (light_is_night() ? 4 : 2);
    return ((int)(status.sent[0] & 4095) > wants) | ((int)(status.sent[1] & 4095) > wants) << 1;
}

static void look(void) {
    uint32_t before = status.picture;
    bool asked = status.state & STATE_SENDS;
    looked = true;
    fpga_look(&status);
    if (status.name != FPGA_NAME) { broken = true; return; }
    if (status.picture != coming) numbered = false;             /* we have missed one: count anew at the next interrupt */
    if (asked && status.picture == before + 1) came = whole_ones();
    if (still.metered && still.since == 1 && numbered && cameras & came) {     /* the last one, if the cameras sent it */
        light_cameras(cameras & came);
        light_meter(coming - 1, status.light);
    }
    still.metered = numbered && cameras;
    still.since = status.state & STATE_SENDS ? 1 : still.since + 1;
}

/* The first row of tiles is wanted at the sync, the others when the row above them has come */
static uint32_t wanted(int k) {
    return k ? sync + after(first_row() + 2 * k * TILE - 2) : sync;
}

uint32_t picture_waits(void) {
    if (atomic_load_explicit(&calls, memory_order_relaxed) != seen) return 0;
    if (row == rows && looked) return ~0u;
    int32_t left = (int32_t)((row < rows ? wanted(row) - LEAD : sync + after(first_row() + LOOK)) - port_now());
    return left < 0 ? 0 : (uint32_t)left;
}

void picture_poll(void) {
    if (atomic_load_explicit(&calls, memory_order_acquire) != seen) {
        begins();
        if (row == rows) light_picture(coming, true);
    }
    if (row < rows && (int32_t)(port_now() - (wanted(row) - LEAD)) >= 0) {
        int over = still.holds ? 1 : still.over;
        float exposed = over * camera_whole() - camera_pulse();
        shifts_row(row, coming, sync + after(first_row() + 2 * shifts_middle(row) - exposed / 2));
        if (row++ == 0) light_picture(coming, !still.holds);
    } else if (!looked && (int32_t)(port_now() - sync - after(first_row() + LOOK)) >= 0) look();
}

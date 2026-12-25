#include "camera.h"

#include "fpga.h"
#include "unit.h"

/* Sony's data sheet is public (hw/sensor-board/README.md has the link), but its list of registers isn't. These ones and what they mean are public in
 * the driver for Linux, https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com. It writes
 * about 240 more, values that Sony recommends without saying why. Those come from the calibration (BLOCK_CAMERA), because they aren't ours to publish */
enum { DEVICE = 0x1a, STANDBY = 0x3000, SHR = 0x3050, GAIN = 0x306c, ALL_COLS = 3840, ALL_ROWS = 2160, EDGE = 8,           /* pixels beyond the picture on each side */
       PIECE = 16 };                            /* messages, 0.1 ms on the line to the FPGA: the other camera's picture doesn't wait for this one */
#define BYTES(v) (uint8_t)((v) & 255), (uint8_t)((v) >> 8)
#define SAME(v) ((v) | (v) << 8)                /* the value by day in the lower eight bits, and at night in the upper ones */
static const struct { uint16_t reg, value; } ours[] = {
    {STANDBY, SAME(1)}, {0x3002, SAME(1)},      /* and it is not the one that gives the sync */
    {0x3014, SAME(0x01)},                       /* a clock of 37.125 MHz comes in */
    {0x3015, SAME(0x02)},                       /* four lanes of 1,782 Mbit/s */
    {0x3019, SAME(1)},                          /* without colour filters */
    {0x301a, SAME(0)},                          /* one exposure, not two for more contrast */
    {0x301b, 0x0100},                           /* at night 2 x 2 pixels are added */
    {0x3022, SAME(2)}, {0x3023, SAME(1)},       /* 12 bits */
    {0x3030, 0x0100},                           /* at night the high conversion gain: less noise of its own */
    {0x3040, SAME(3)},                          /* four lanes */
    {0x30a4, SAME(0)}, {0x30a6, SAME(0x0f)},    /* the FPGA gives the start of picture and row */
    {0x30d5, 0x0204},                           /* first row for the black level, another one for 2 x 2 */
    {0x30dc, SAME(50)}, {0x30dd, SAME(0)},      /* black at 200 of 4095 */
    {0x3458, SAME(0)},
};

int camera_rows(void) { return (int)fpga_is(FPGA_CAM_ROWS); }
int camera_whole(void) { return (int)(fpga_is(FPGA_FRAME) / fpga_is(FPGA_CAM_ROW)); }
int camera_pulse(void) { return camera_whole() / CAMERA_PULSES; }
int camera_most(void) { return camera_pulse() * (CAMERA_PULSES - 1); }
float camera_row_us(void) { return fpga_is(FPGA_CAM_ROW) / 148.5f; }

static bool put(unsigned buses, uint16_t reg, const uint8_t *bytes, unsigned n) {
    uint8_t b[8] = {reg >> 8, reg & 255};
    for (unsigned i = 0; i < n; i++) b[2 + i] = bytes[i];
    return fpga_say(buses, DEVICE, b, n + 2);
}

void camera_begin(struct camera_setup *s, unsigned buses, bool night) {
    *s = (struct camera_setup){.buses = buses, .night = night};
}

/* Which way round it reads, how slowly, and how many rows. If that isn't all of them it reads a window. How that is said to it stands in the newer
 * drivers https://github.com/will127534/imx585-v4l2-driver and https://github.com/Kurokesu/imx585-rpi-driver. Theirs holds all 2,160 rows, so one
 * with fewer has still to be tried (Q-98): if something is otherwise, BLOCK_CAMERA comes afterwards and can say so. The FPGA takes a row above and
 * one below the picture, at night two that are twice as high, and a window's rows go by fours. So it has two more on either side, and by day the
 * outermost ones have to be left out */
static bool shape(struct camera_setup *s) {
    int whole = camera_whole(), clocks = (int)fpga_is(FPGA_CAM_ROW) / 2, rows = camera_rows(), top = EDGE + (ALL_ROWS - rows) / 2;
    const struct { uint16_t reg; uint8_t bytes, b[4]; } part[] = {
        {0x3020, 2, {unit->cam_flips & 1, unit->cam_flips >> 1 & 1}},
        {0x3028, 3, {BYTES(whole), 0}},
        {0x302c, 2, {BYTES(clocks)}},           /* of 74.25 MHz in a row */
        {0x3018, 1, {0x14}}, {0x303c, 4, {BYTES(EDGE), BYTES(ALL_COLS)}}, {0x3044, 4, {BYTES(top), BYTES(rows + 4)}},
    };
    const unsigned n = rows < ALL_ROWS ? sizeof part / sizeof *part : 3;
    for (; s->shaped < n; s->shaped++)
        if (!put(s->buses, part[s->shaped].reg, part[s->shaped].b, part[s->shaped].bytes)) return false;
    return true;
}

bool camera_go_on(struct camera_setup *s) {
    const unsigned n = sizeof ours / sizeof *ours;
    if (s->next < n) {
        for (; s->next < n; s->next++) {
            uint8_t v = s->night ? ours[s->next].value >> 8 : ours[s->next].value & 255;
            if (!put(s->buses, ours[s->next].reg, &v, 1)) return false;
        }
        return false;
    }
    if (!shape(s)) return false;
    size_t bytes;
    const uint8_t *b = unit_block(BLOCK_CAMERA, 0, &bytes);
    for (int i = 0; s->further + 3 <= bytes; s->further += 3) {
        const uint8_t *p = b + s->further;
        if (i++ == PIECE || !put(s->buses, (uint16_t)(p[0] | p[1] << 8), p + 2, 1)) return false;
    }
    return true;
}

bool camera_wake(unsigned buses) {
    return put(buses, STANDBY, (uint8_t[]){0}, 1);
}

bool camera_sleep(unsigned buses) {
    return put(buses, STANDBY, (uint8_t[]){1}, 1);
}

bool camera_expose(unsigned buses, int rows, int gain) {
    int shr = camera_whole() - rows;            /* must be even */
    if (fpga_room() < 12) return false;
    return put(buses, SHR, (uint8_t[]){shr & 255, shr >> 8 & 255, 0}, 3) && put(buses, GAIN, (uint8_t[]){gain & 255, gain >> 8}, 2);
}

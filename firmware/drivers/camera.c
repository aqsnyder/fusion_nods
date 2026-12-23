#include "camera.h"

#include "fpga.h"
#include "unit.h"

/* Sony gives its register list only under an agreement. These registers and what they mean are public in the driver for Linux,
 * https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com. It writes about 240 more,
 * values that Sony recommends without saying why. Those come from the calibration (BLOCK_CAMERA), because they aren't ours to publish */
enum { DEVICE = 0x1a, STANDBY = 0x3000, SHR = 0x3050, GAIN = 0x306c };
#define SAME(v) ((v) | (v) << 8)               /* the value by day in the lower eight bits, and at night in the upper ones */
static const struct { uint16_t reg, value; } ours[] = {
    {STANDBY, SAME(1)}, {0x3002, SAME(1)},      /* and it is not the one that gives the sync */
    {0x3014, SAME(0x01)},                       /* a clock of 37.125 MHz comes in */
    {0x3015, SAME(0x02)},                       /* four lanes of 1,782 Mbit/s */
    {0x3019, SAME(1)},                          /* without colour filters */
    {0x301a, SAME(0)},                          /* one exposure, not two for more contrast */
    {0x301b, 0x0100},                           /* at night 2 x 2 pixels are added */
    {0x3022, SAME(2)}, {0x3023, SAME(1)},       /* 12 bits */
    {0x3028, SAME(CAMERA_ROWS & 255)}, {0x3029, SAME(CAMERA_ROWS >> 8)}, {0x302a, SAME(0)},
    {0x302c, SAME(550 & 255)}, {0x302d, SAME(550 >> 8)},        /* a row is 550 clocks of 74.25 MHz */
    {0x3030, 0x0100},                           /* at night the high conversion gain: less noise of its own */
    {0x3040, SAME(3)},                          /* four lanes */
    {0x30a4, SAME(0)}, {0x30a6, SAME(0x0f)},    /* the FPGA gives the start of picture and row */
    {0x30d5, 0x0204},                           /* first row for the black level, another one for 2 x 2 */
    {0x30dc, SAME(50)}, {0x30dd, SAME(0)},      /* black at 200 of 4095 */
    {0x3458, SAME(0)},
};

static bool put(unsigned buses, uint16_t reg, const uint8_t *bytes, unsigned n) {
    uint8_t b[8] = {reg >> 8, reg & 255};
    for (unsigned i = 0; i < n; i++) b[2 + i] = bytes[i];
    return fpga_say(buses, DEVICE, b, n + 2);
}

void camera_begin(struct camera_setup *s, unsigned buses, bool night) {
    *s = (struct camera_setup){.buses = buses, .night = night};
}

bool camera_go_on(struct camera_setup *s) {
    const unsigned n = sizeof ours / sizeof *ours;
    for (; s->next < n; s->next++) {
        uint8_t v = s->night ? ours[s->next].value >> 8 : ours[s->next].value & 255;
        if (!put(s->buses, ours[s->next].reg, &v, 1)) return false;
    }
    size_t bytes;
    const uint8_t *b = unit_block(BLOCK_CAMERA, 0, &bytes);
    for (; s->further + 3 <= bytes; s->further += 3) {
        const uint8_t *p = b + s->further;
        if (!put(s->buses, (uint16_t)(p[0] | p[1] << 8), p + 2, 1)) return false;
    }
    uint8_t flips[2] = {unit->cam_flips & 1, unit->cam_flips >> 1 & 1};
    if (!s->sent) s->sent = put(s->buses, 0x3020, flips, 2);
    return s->sent;
}

bool camera_wake(unsigned buses) {
    return put(buses, STANDBY, (uint8_t[]){0}, 1);
}

bool camera_expose(unsigned buses, int rows, int gain) {
    int shr = CAMERA_ROWS - rows;
    if (fpga_room() < 12) return false;
    return put(buses, SHR, (uint8_t[]){shr & 255, shr >> 8 & 255, 0}, 3) && put(buses, GAIN, (uint8_t[]){gain & 255, gain >> 8}, 2);
}

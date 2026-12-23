#include "shifts.h"

#include <math.h>

#include "fpga.h"
#include "motion.h"
#include "unit.h"

enum { NOWHERE = -128 };
static struct { float right, down, v[3]; } tile[TILE_ROWS][TILES];      /* where a camera sees a tile's middle: two angles, and the direction */
static struct turn camera[2];                   /* from the head's axes to a camera's */
static struct turn before[TILE_ROWS];           /* where the head was for this row in the last picture */
static bool known[TILE_ROWS];
static float left[2][TILE_ROWS][TILES][2];      /* parts of a pixel that are still to be moved: down, right */

/* Angle from the axis over its sine, by the sine's square: asin(s) / s, to 1.3e-6 up to 52 degrees */
static float spread(float q) {
    return 1.0000008f + q * (0.1665435f + q * (0.07798173f + q * (0.01816f + q * (0.1383389f + q * (-0.1878864f + q * 0.1860447f)))));
}

void shifts_start(void) {
    for (int k = 0; k < TILE_ROWS; k++) {
        known[k] = false;
        for (int i = 0; i < TILES; i++) {
            /* a night pixel is two each way of the whole picture's 3840 x 2164; an angle is as long as its place in the picture */
            float x = (2 * (i * TILE + 0.5f * (TILE - 1)) + 0.5f - 1919.5f) / unit->cam_k, y = (2 * shifts_middle(k) + 0.5f - 1081.5f) / unit->cam_k;
            float a = sqrtf(x * x + y * y), s = a > 1e-6f ? sinf(a) / a : 1;
            tile[k][i].right = x;
            tile[k][i].down = y;
            tile[k][i].v[0] = x * s;
            tile[k][i].v[1] = y * s;
            tile[k][i].v[2] = cosf(a);
            for (int e = 0; e < 2; e++) left[e][k][i][0] = left[e][k][i][1] = 0;
        }
    }
    for (int e = 0; e < 2; e++)
        camera[e] = turn_mul(turn_by((float[3]){0, 0, unit->cam_turn[e]}), turn_by((float[3]){unit->cam_off[e][1], -unit->cam_off[e][0], 0}));
}

void shifts_row(int k, uint32_t picture, uint32_t middle) {
    struct turn now;
    uint32_t words[2][TILES];
    bool here = motion_at(middle, &now), both = here && known[k];
    struct turn moved = both ? turn_mul(turn_back(before[k]), now) : now;
    known[k] = here;
    if (here) before[k] = now;
    for (int e = 0; e < 2; e++) {
        float m[9];
        if (both) turn_matrix(turn_mul(turn_mul(camera[e], moved), turn_back(camera[e])), m);
        for (int i = 0; i < TILES; i++) {
            int down = NOWHERE, right = 0;
            float *rest = left[e][k][i];
            if (both) {
                const float *v = tile[k][i].v;
                float x = m[0] * v[0] + m[1] * v[1] + m[2] * v[2], y = m[3] * v[0] + m[4] * v[1] + m[5] * v[2], f = spread(x * x + y * y), scale = unit->cam_k / 2;
                float d = (y * f - tile[k][i].down) * scale + rest[0], r = (x * f - tile[k][i].right) * scale + rest[1];
                down = (int)lrintf(d);
                right = (int)lrintf(r);
                rest[0] = d - down;
                rest[1] = r - right;
            }
            if (down > 127 || down < -127 || right > 127 || right < -127) {
                down = NOWHERE;
                right = rest[0] = rest[1] = 0;
            }
            words[e][i] = (picture & 15) << 16 | (down & 255) << 8 | (right & 255);
        }
        fpga_write(FPGA_SHIFT | e << 8 | k << 4, words[e], TILES);
    }
}

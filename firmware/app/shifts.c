#include "shifts.h"

#include <math.h>

#include "camera.h"
#include "fpga.h"
#include "motion.h"
#include "unit.h"

enum { NOWHERE = -128 };
#define FIELD 0.6283185f                        /* 36 degrees */
#define FLAT 1.234568f                          /* 40 degrees in these, squared: beyond them a bend grows no more */
static struct { float right, down, v[2][3]; } tile[TILE_ROWS][TILES];   /* where a tile's middle lies in the picture, and in which direction each camera sees it */
static struct turn camera[2];                   /* from the head's axes to a camera's */
static struct turn before[TILE_ROWS];           /* where the head was for this row in the last picture */
static bool known[TILE_ROWS];
static float left[2][TILE_ROWS][TILES][2];      /* parts of a pixel that are still to be moved: down, right */

/* What a direction, a unit vector with z along the camera's axis, has to be multiplied by to make two angles from the axis of it: 2 atan(t) / (t (1 + z)),
 * with t the tangent of half the angle. As exact as a float up to 65 degrees */
static float spread(float x, float y, float z) {
    float h = 1 / (1 + z), q = (x * x + y * y) * h * h;
    return 2 * h * (0.9999999f + q * (-0.3333215f + q * (0.1996521f + q * (-0.1390085f + q * (0.09094735f + q * -0.03669559f)))));
}

/* The same direction in the picture, as angles that a lens would have that draws as the design says: gateware/model/goggle.py, powers() */
static void drawn(const float bend[2][10], float x, float y, float at[2]) {
    float u = x * (1 / FIELD), v = y * (1 / FIELD), q = u * u + v * v;
    if (q > FLAT) {
        float k = sqrtf(FLAT / q);
        u *= k;
        v *= k;
        q = FLAT;
    }
    const float p[9] = {u, v, u * u, u * v, v * v, u * u * u, u * u * v, u * v * v, v * v * v};
    at[0] = x + bend[0][9] * u * q * q;
    at[1] = y + bend[1][9] * v * q * q;
    for (int i = 0; i < 9; i++) {
        at[0] += bend[0][i] * p[i];
        at[1] += bend[1][i] * p[i];
    }
}

int shifts_rows(void) { return (camera_rows() / 2 + 2 + TILE - 1) / TILE; }     /* a night picture has a row more above and below */

int shifts_middle(int row) {
    int r = row * TILE + TILE / 2, last = camera_rows() / 2 + 1;
    return r < last ? r : last;
}

void shifts_start(void) {
    for (int k = 0; k < TILE_ROWS; k++) {
        known[k] = false;
        for (int i = 0; i < TILES; i++) {
            /* a night pixel is two each way of what the camera sends: 3840 columns, and two rows more than the FPGA keeps on either side */
            float right = (2 * (i * TILE + 0.5f * (TILE - 1)) + 0.5f - 1919.5f) / unit->cam_k;
            float down = (2 * shifts_middle(k) + 0.5f - 0.5f * (camera_rows() + 3)) / unit->cam_k;
            tile[k][i].right = right;
            tile[k][i].down = down;
            for (int e = 0; e < 2; e++) {
                float x = right, y = down, at[2];
                for (int n = 0; n < 12; n++) {
                    drawn(unit->cam_bend[e], x, y, at);
                    x += right - at[0];
                    y += down - at[1];
                }
                float a = sqrtf(x * x + y * y), s = a > 1e-6f ? sinf(a) / a : 1;
                tile[k][i].v[e][0] = x * s;
                tile[k][i].v[e][1] = y * s;
                tile[k][i].v[e][2] = cosf(a);
                left[e][k][i][0] = left[e][k][i][1] = 0;
            }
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
                const float *v = tile[k][i].v[e], scale = unit->cam_k / 2;
                float to[3], at[2];
                for (int j = 0; j < 3; j++) to[j] = m[3 * j] * v[0] + m[3 * j + 1] * v[1] + m[3 * j + 2] * v[2];
                float f = spread(to[0], to[1], to[2]);
                drawn(unit->cam_bend[e], to[0] * f, to[1] * f, at);
                float d = (at[1] - tile[k][i].down) * scale + rest[0], r = (at[0] - tile[k][i].right) * scale + rest[1];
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

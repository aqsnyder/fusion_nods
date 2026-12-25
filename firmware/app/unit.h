/* What this one goggle is like: measured on the bench, worked out on a computer by tools/calibration.py and kept in the flash. Most of it
 * goes to the FPGA as it is. */
#ifndef UNIT_H
#define UNIT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum { UNIT_LAYOUT = 3 };       /* another number whenever something changes below, or in what the blocks hold: then a program needs a new calibration */
struct unit {
    float imu_axes[9];          /* what the motion sensor calls X, Y, Z, in the head's right, down and forward: by rows */
    float imu_scale;            /* true rate for a measured one */
    float imu_late;             /* us from the middle of what a sample measures to its interrupt */
    float imu_zero[3];          /* radians per second that it shows when nothing turns, head's axes, at 25 degrees C */
    float cam_k;                /* pixels of the whole picture to a radian, at the middle */
    float cam_turn[2];          /* how each camera is turned clockwise about its axis, radians: left, right */
    float cam_off[2][2];        /* and where its axis points: right, down */
    float cam_bend[2][2][10];   /* what each camera's lens draws differently from the design, radians to the right and down: goggle.py in gateware/model, powers */
    uint32_t cam_flips;         /* bit 0 turns the columns round, bit 1 the rows: the uppermost row of what it sees has to come first */
    float day_steps, night_steps;   /* of the camera's 12 bits for an electron without gain: a pixel by day; four added at night, high conversion gain */
    float night_noise;          /* the camera's own noise in such a night pixel, electrons */
    float heat_near;            /* pixels of the thermal core for a metre: how far the two cameras' views of it lie apart from its own */
    float heat_distance;        /* metres for which the tables are right */
    uint32_t heat_due[2];       /* clock of the frame at which the thermal core's first pixel has to come, by day and at night */
    uint32_t heat_takes;        /* clocks from its sync until then, as FLIR says: only about */
    float warmer;               /* degrees C by which the screens end up warmer than the motion sensor */
    float screen_most;          /* degrees C that the screens may have */
    float bright[2];            /* what each screen's picture is dimmed to, so that the two are alike */
};
extern const struct unit *unit;

/* The calibration in flash is a row of blocks */
enum block {
    BLOCK_END, BLOCK_UNIT,
    BLOCK_WORDS,                /* runs of words for the FPGA: address, count, words. Item 0 for both, 1 by day, 2 at night */
    BLOCK_FUSION,               /* item: how the heat is shown. 3 x 256 half words */
    BLOCK_SCREEN,               /* item: enum screen_part in screen.h. Bytes for the screen, as its maker asks for them */
    BLOCK_CAMERA,               /* further registers of the camera, as its maker asks for them: address low, high, value */
};
bool unit_open(void);           /* that of the place from which this program runs. False: there is none, or it is broken */
size_t unit_fits(int place, uint32_t layout);           /* its bytes, if one of this layout lies there whole */
const void *unit_block(enum block kind, unsigned item, size_t *bytes);

#endif

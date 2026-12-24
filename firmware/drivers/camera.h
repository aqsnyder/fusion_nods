/* The low-light cameras, Sony IMX585 mono: both on the FPGA's I2C lines, where one message can go to both. */
#ifndef CAMERA_H
#define CAMERA_H

#include <stdbool.h>
#include <stdint.h>

enum { CAMERA_ROWS = 2250, CAMERA_MOST = 2160, CAMERA_LEAST = 2, CAMERA_GAIN_MOST = 240 };      /* rows of 7.4 us in a picture, and of exposure */
#define CAMERA_GAIN_STEP 0.3f                   /* dB */

struct camera_setup {                           /* sends it piece by piece, as the queue has room */
    unsigned buses, next, further;
    bool night, sent;
};
void camera_begin(struct camera_setup *s, unsigned buses, bool night);  /* leaves the camera in standby */
bool camera_go_on(struct camera_setup *s);      /* true: all of it is in the queue */
bool camera_wake(unsigned buses);               /* end of standby: 24 ms later it wants its sync */
bool camera_expose(unsigned buses, int rows, int gain);

#endif

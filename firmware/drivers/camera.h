/* The low-light cameras, Sony IMX585 mono: both on the FPGA's I2C lines, where one message can go to both.
 *
 * How many rows they read, and how slowly, hangs on the lenses (gateware/model/tables.py, choose). It stands in the FPGA's registers, and all that
 * counts in rows goes by them. The cameras read in rows of their own even when they add 2 x 2 pixels. */
#ifndef CAMERA_H
#define CAMERA_H

#include <stdbool.h>
#include <stdint.h>

enum { CAMERA_PULSES = 25,                      /* of the infrared lights in a picture, PULSES in gateware/model/goggle.py */
       CAMERA_GAIN_MOST = 240,
       CAMERA_GAIN_QUIET = 34 };                /* the least at night: with the high conversion gain and none beside it a pixel is full at 1,204 steps of 4,095,
                                                 * by Sony's data sheet, and the driver for Linux goes no lower than this either */
#define CAMERA_GAIN_STEP 0.3f                   /* dB */

int camera_rows(void);                          /* of the picture that the FPGA keeps */
int camera_whole(void);                         /* rows in the time of a picture, the pause included: an even number for each pulse */
int camera_pulse(void);                         /* rows in the time of a pulse */
int camera_most(void);                          /* the longest exposure for a single picture: all pulses but one */
float camera_row_us(void);                      /* that a row takes */

struct camera_setup {                           /* sends it piece by piece, as the queue has room */
    unsigned buses, next, further, shaped;
    bool night;
};
void camera_begin(struct camera_setup *s, unsigned buses, bool night);  /* leaves the camera in standby */
bool camera_go_on(struct camera_setup *s);      /* some of it at a time. True: all of it is in the queue */
bool camera_wake(unsigned buses);               /* end of standby: 24 ms later it wants its sync */
bool camera_sleep(unsigned buses);              /* standby: it finishes the picture that it is sending, and wants its sync until then */
bool camera_expose(unsigned buses, int rows, int gain);

#endif

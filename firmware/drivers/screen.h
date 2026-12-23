/* The two micro-OLED screens. What has to be sent to them stands in a data sheet marked confidential, so it is not in here: the calibration
 * holds it as rows of bytes, and this file only plays them. */
#ifndef SCREEN_H
#define SCREEN_H

#include <stdbool.h>
#include <stdint.h>

enum { SCREEN_LEVELS = 8 };                     /* of brightness */
enum screen_part { SCREEN_START, SCREEN_STOP, SCREEN_LEVEL };           /* the last one and those after it: one for every level */

/* A part is a row of messages: how many bytes, the device's address, the bytes. 0 and n: a pause of n ms. 0, 0: the end */
struct screen_play {
    const uint8_t *next;
    uint32_t since;
    unsigned pause;
};
bool screen_play(struct screen_play *p, unsigned part);         /* false: the calibration knows nothing of it */
bool screen_go_on(struct screen_play *p, unsigned buses);       /* true: done */

#endif

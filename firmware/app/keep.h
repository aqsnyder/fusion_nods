/* What the wearer has set and what the goggle has learned, kept in the flash. It is written a few seconds after a change, so that a row of
 * presses is one record, and when the goggle is switched off. */
#ifndef KEEP_H
#define KEEP_H

#include <stdbool.h>
#include <stdint.h>

enum { KEEP_LAYOUT = 2 };                       /* another number whenever the fields below change */
struct keep {
    float zero[3];                              /* what the motion sensor showed last at rest: radians per second, head's axes */
    int16_t heat[2];                            /* the heat is moved by so many halves of its pixels: right, down */
    uint8_t mode;                               /* enum mode in view.h */
    uint8_t bright;                             /* of the screens, 0 to SCREEN_LEVELS - 1 */
    uint8_t near;                               /* distance of the near setting: in menu.c's list */
    uint8_t lamp, power;                        /* which infrared light and how strong: there as well */
    uint8_t night : 1;                          /* it was dark when it was last on */
    uint8_t on : 1;                             /* it has not been switched off: after a new battery it comes on by itself */
    int8_t above;                               /* degrees by which the motion sensor shows more than the housing has, once the main board is warm */
    uint8_t layout;                             /* KEEP_LAYOUT: records of a firmware that knew other fields don't count */
};
extern struct keep keep;                        /* change it at will */

void keep_open(void);                           /* the last record, or what a new goggle begins with */
void keep_poll(void);
bool keep_done(void);                           /* writes at once what is still to be written; true when it is */

#endif

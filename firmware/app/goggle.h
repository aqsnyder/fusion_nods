/* The whole goggle: on and off, worn and stowed, day and night, and what is done when a part of it fails. */
#ifndef GOGGLE_H
#define GOGGLE_H

void goggle_start(void);                        /* once, after a reset */
void goggle_poll(void);                         /* again and again. Each time a short piece of work, 0.3 ms at most */

#endif

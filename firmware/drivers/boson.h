/* The serial protocol of FLIR's Boson and Boson+: one command after the other, each answered. The camera's picture doesn't come this way. */
#ifndef BOSON_H
#define BOSON_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* The numbers of its functions and the frame round them are public in the library flirpy, https://pypi.org/project/flirpy/ */
enum boson_function {
    BOSON_SERIAL = 0x00050002, BOSON_CORRECT = 0x00050007,              /* the flat field, now */
    BOSON_SET_CORRECT_MODE = 0x00050012,                                /* 0 when told, 1 by itself, 2 against something in front of the lens */
    BOSON_CELSIUS = 0x00050030,                                         /* in tenths */
    BOSON_WANTS_CORRECT = 0x00050055, BOSON_WANTS_TABLE = 0x0005005f, BOSON_TABLE = 0x00050050,
    BOSON_SET_SYNC = 0x00050098, BOSON_SYNC = 0x00050099,               /* 0 off, 1 gives it, 2 takes it */
};
enum boson_state { BOSON_IDLE, BOSON_WAITS, BOSON_ANSWERED, BOSON_SILENT, BOSON_REFUSED };

void boson_ask(uint32_t function, const uint8_t *data, size_t n);       /* at most 16 bytes */
void boson_ask_number(uint32_t function, uint32_t value);
enum boson_state boson_poll(void);              /* an answer, a refusal or silence is told once, and then it is idle */
uint32_t boson_number(void);                    /* the answer's first four bytes, or fewer */

size_t boson_pack(uint8_t *out, uint32_t sequence, uint32_t function, const uint8_t *data, size_t n);  /* the bytes on the line, at most 2 n + 34 */

#endif

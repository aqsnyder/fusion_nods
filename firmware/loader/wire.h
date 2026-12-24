/* Questions to the computer behind the adapter, and what this one says of itself. The adapter (firmware/adapter/main.py) only is a memory that
 * both can reach: the goggle over the two data lines of the battery's socket, as if it was the battery's gauge, and the computer over USB. The
 * goggle asks and the computer answers, never the other way round. */
#ifndef WIRE_H
#define WIRE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "place.h"

enum { LOADER_VERSION = 1, BOARD = 1 };         /* BOARD: what the program finds round it. Another number as soon as an old program can't run any more */
enum { PIECE = 4096 };                          /* bytes, the most in one answer */

enum what { HELLO, PROGRAM_A, PROGRAM_B, CALIBRATION, DESIGN };
struct question {
    uint32_t what, from, bytes;
    uint32_t order;                             /* the number of the order that this is about */
    uint32_t check;                             /* of the four above */
};

/* What came of the last order. tools/update.py has the words for it, in the same sequence */
enum result { NOTHING_YET, DONE, CALLED_OFF, OTHER_BOARD, TOO_LARGE, NO_CALIBRATION, NO_DESIGN, FPGA_SILENT, NO_FIRST_DESIGN, STORE_SILENT, STORE_FAILS, WRONG_CALIBRATION,
              WRONG_PROGRAM, WENT_BACK, ONLY_ONE };

/* Goes with HELLO, which is answered even if this one came through garbled: it comes again soon */
struct state {
    uint32_t loader, board;
    int32_t starts;                             /* the place that would be started now, or -1 */
    uint32_t order, result;                     /* what came of which order */
    uint32_t marks[PLACES];                     /* a bit for each */
    struct label label[PLACES];                 /* zeros: nothing whole there */
    uint32_t check;
};

struct part { uint32_t bytes, check; };         /* no bytes: what is there already stays in use */
struct order {                                  /* the answer to HELLO */
    enum { WAIT, UPDATE, BACK } what;           /* BACK: to the program in the other place */
    uint32_t number, board, layout;             /* the last one: of the calibration, as the program knows it */
    struct part program[PLACES], calibration, design;
    char name[28];
};

bool wire_ask(enum what what, uint32_t order, uint32_t from, void *answer, uint32_t bytes);     /* false: it is called off */
void wire_state(const struct state *s);         /* before HELLO */
void wire_waits(void);                          /* is called before each new try: the loader looks there whether it is the adapter at all */

#endif

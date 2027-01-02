/* The two places for the program in the chip's flash (D-89). An update goes into the one that can be spared, so a program that has worked before
 * is always there. A place begins with a label, which is written last of all: without it, or with a broken one, nothing in that place counts.
 * Marks stand behind it. The loader makes one each time before it starts a program that is new, and the program one more when it has shown
 * a picture for a while. One that doesn't get that far is given up after a few starts, and the one before it is back. */
#ifndef PLACE_H
#define PLACE_H

#include <stdbool.h>
#include <stdint.h>

struct label {
    uint32_t magic, number;                     /* LABEL; the number goes up by one with each update, so the highest is the newest */
    uint32_t bytes, check;                      /* the program's, which lies PORT_HEAD behind the label */
    uint32_t calibration;                       /* UNIT_LAYOUT of the program */
    uint32_t slot, design, design_bytes;        /* its design in the FPGA's flash: slot 1 or 2, that one's check, its length. Slot 0: the FPGA
                                                 * loads the right one by itself, as on a bench without the first design */
    char name[28];
    uint32_t own;                               /* the check of all this */
};
enum { PLACES = 2, LABEL = 0x4c504e46, TRIES = 5 };
enum mark { MARK_TRIED, MARK_PROVEN = TRIES, MARK_UNWANTED, MARKS };            /* the first TRIES are one each */

const struct label *place_label(int place);     /* NULL: there is none */
bool place_whole(int place);                    /* and the program is as it was written. Takes 5 ms */
bool place_marked(int place, enum mark mark);
void place_mark(int place, enum mark mark);     /* port_flash_busy says when it is done */
int place_tries(int place);

/* An update comes through the battery's socket, from an adapter in the pack's place. That one has only the 5 V of a USB plug, 5.5 at most, less
 * a diode. A pack is looked at here before anything draws on it, and then even one that has just been emptied has about 6 V again */
bool place_on_adapter(void);

#endif

#ifndef LETTERS_H
#define LETTERS_H

#include <stdint.h>

struct letter {
    char c;
    uint8_t step;               /* columns to the next letter */
    int8_t left;                /* its first column, from where it stands */
    uint8_t first, rows;        /* its first row in the line, and how many */
    uint16_t ink;               /* where they are in letter_ink */
};
extern const struct letter letters[];           /* ends with a letter 0 */
extern const uint32_t letter_ink[][2];          /* a row: pixels that are bright, and half bright. The leftmost is bit 0 */

#endif

/* What the FPGA's noise reduction has to know for every night picture: where each tile of 128 x 128 pixels stood in the picture before. */
#ifndef SHIFTS_H
#define SHIFTS_H

#include <stdbool.h>
#include <stdint.h>

enum { TILE_ROWS = 9, TILES = 15, TILE = 128, NIGHT_ROWS = 1082, NIGHT_COLS = 1920 };

void shifts_start(void);

/* Works out one row of tiles for both cameras and writes it. `middle` is when the middle of its exposure was, or will be */
void shifts_row(int row, uint32_t picture, uint32_t middle);

/* The pixel row in the middle of a row of tiles */
static inline int shifts_middle(int row) {
    int r = row * TILE + TILE / 2;
    return r < NIGHT_ROWS ? r : NIGHT_ROWS - 1;
}

#endif

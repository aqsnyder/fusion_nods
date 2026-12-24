/* What the FPGA's noise reduction has to know for every night picture: where each tile of 128 x 128 pixels stood in the picture before. */
#ifndef SHIFTS_H
#define SHIFTS_H

#include <stdbool.h>
#include <stdint.h>

enum { TILE_ROWS = 9, TILES = 15, TILE = 128 }; /* at most nine rows of tiles: fewer when the cameras read fewer rows */

void shifts_start(void);
int shifts_rows(void);                          /* of tiles in a night picture */
int shifts_middle(int row);                     /* the pixel row in the middle of a row of tiles */

/* Works out one row of tiles for both cameras and writes it. `middle` is when the middle of its exposure was, or will be */
void shifts_row(int row, uint32_t picture, uint32_t middle);

#endif

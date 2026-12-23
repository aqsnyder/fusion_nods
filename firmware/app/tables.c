#include "tables.h"

#include "fpga.h"
#include "unit.h"

enum { PIECE = 128, REGISTERS = 0x10000 };      /* words, 0.2 ms on the line; addresses below this are registers and stand last */
static const uint32_t *next, *end;
static uint32_t done;                           /* words of this run */

void tables_begin(enum tables which) {
    size_t bytes;
    next = unit_block(BLOCK_WORDS, which, &bytes);
    end = next + bytes / 4;
    done = 0;
}

bool tables_go_on(void) {
    if (next >= end || next[0] < REGISTERS) return true;
    uint32_t left = next[1] - done, n = left < PIECE ? left : PIECE;
    fpga_write(next[0] + done, next + 2 + done, n);
    done += n;
    if (done == next[1]) {
        next += 2 + done;
        done = 0;
    }
    return next >= end || next[0] < REGISTERS;
}

bool tables_registers(void) {
    if (next < end && next[0] >= REGISTERS) return false;
    for (; next < end; next += 2 + next[1])
        for (uint32_t i = 0; i < next[1]; i++) fpga_set(next[0] + i, next[2 + i]);
    return true;
}

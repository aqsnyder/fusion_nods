#include "view.h"

#include <math.h>

#include "fpga.h"
#include "unit.h"

enum { PIECE = 64 };
static enum mode shown;
static unsigned next = ~0u;                     /* word of the fusion tables that goes out next, 6 x 256 of them */
static uint32_t reach[3];
static const uint16_t reach_at[3] = {FPGA_REACH_RED, FPGA_REACH_GREEN, FPGA_REACH_BLUE};

void view_start(void) {
    for (int c = 0; c < 3; c++) reach[c] = fpga_is(reach_at[c]);
    shown = MODES;
}

void view_mode(enum mode m, bool pause) {
    fpga_change(FPGA_CTRL, CTRL_HEAT | CTRL_OUTLINE, (m == MODE_NO_HEAT || pause ? 0 : CTRL_HEAT) | (m == MODE_OUTLINE ? CTRL_OUTLINE : 0));
    if (m == shown) return;
    shown = m;
    next = 0;
}

static uint32_t dimmed(uint32_t word, float by) {       /* the light that the heat adds, and the share of the camera's picture that is kept */
    return (uint32_t)lrintf((float)(word >> 8) * by) << 8 | (uint32_t)lrintf((float)(word & 255) * by);
}

void view_poll(void) {
    if (next >= 2 * 3 * 256) return;
    size_t bytes;
    const uint16_t *table = unit_block(BLOCK_FUSION, shown, &bytes);
    uint32_t words[PIECE];
    if (bytes == 3 * 256 * sizeof *table) {
        for (unsigned i = 0; i < PIECE; i++) words[i] = dimmed(table[(next + i) % (3 * 256)], unit->bright[next / (3 * 256)]);
        fpga_write(FPGA_FUSION | next / (3 * 256) << 10 | next % (3 * 256), words, PIECE);
    }
    next += PIECE;
}

void view_place(const int16_t halves[2], float metres) {
    float apart = metres > 0 ? unit->heat_near * (1 / metres - 1 / unit->heat_distance) : 0;
    for (int e = 0; e < 2; e++) {
        /* the registers move the place in the thermal picture that is looked up, so the picture goes the other way */
        int col = (int)lrintf(256 * (e ? apart : -apart)) - halves[0] * 128, row = -halves[1] * 128;
        fpga_set(e ? FPGA_HEAT_RIGHT : FPGA_HEAT_LEFT, (uint32_t)row << 16 | (col & 0xffff));
    }
}

void view_dark(bool dark) {
    for (int c = 0; c < 3; c++) fpga_set(reach_at[c], dark ? 0 : reach[c]);
}

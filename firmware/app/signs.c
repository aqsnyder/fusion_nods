#include "signs.h"

#include <math.h>
#include <string.h>

#include "fpga.h"
#include "letters.h"

enum { ROWS = 64, COLS = 512, WIDE = COLS / 32, WORDS = COLS / 8,
       LINE = 32, CROSS = 31, RIM = 2,          /* rows of the line, and of the cross below it; everything has a dark rim */
       TEXTS = 4,
       AT_ONCE = 4 };                           /* letters in a turn. A whole line at once takes 0.3 ms, and the shifts for the noise reduction would wait for it */
static uint32_t bright[ROWS][WIDE], half[ROWS][WIDE];           /* a bit for a pixel, the leftmost lowest */
static uint16_t sent[ROWS][WORDS];
static uint64_t to_send;                        /* rows */
static struct { int col; const char *rest; } texts[TEXTS];
static int unpainted;                           /* so many of them */

static void paint(int row, int col, uint32_t full, uint32_t part) {
    if (row < 0 || row >= ROWS || col < 0 || col >= COLS) return;
    int w = col >> 5, s = col & 31;
    bright[row][w] |= full << s;
    half[row][w] |= part << s;
    if (s && w + 1 < WIDE) {
        bright[row][w + 1] |= full >> (32 - s);
        half[row][w + 1] |= part >> (32 - s);
    }
    to_send |= row >= RIM ? 31ull << (row - RIM) : 31ull >> (RIM - row);
}

static void box(int row, int col, int rows, int cols) {
    for (int r = row; r < row + rows; r++)
        for (int c = 0; c < cols; c += 31) paint(r, col + c, (cols - c < 31 ? 1u << (cols - c) : 1u << 31) - 1, 0);
}

void signs_clear(void) {
    memset(bright, 0, LINE * sizeof *bright);
    memset(half, 0, LINE * sizeof *half);
    unpainted = 0;
    to_send |= (1ull << (LINE + RIM)) - 1;
}

void signs_start(void) {
    signs_clear();
    memset(sent, 0xff, sizeof sent);            /* unlike anything that is painted, so all of it goes out once */
    to_send = ~0ull;
    for (int i = 4; i <= 12; i++)               /* the cross: four arms, and nothing in its middle */
        for (int side = -1; side <= 1; side += 2) {
            paint(LINE + CROSS / 2, CROSS / 2 + side * i, 1, 0);
            paint(LINE + CROSS / 2 + side * i, CROSS / 2, 1, 0);
        }
}

void signs_battery(float full) {                /* a frame with round corners, its pole, and the charge */
    static const uint8_t frame[][4] = {{6, 9, 1, 40}, {7, 7, 1, 44}, {8, 7, 1, 2}, {8, 49, 1, 2}, {9, 6, 15, 2}, {9, 50, 15, 2},
                                       {24, 7, 1, 2}, {24, 49, 1, 2}, {25, 7, 1, 44}, {26, 9, 1, 40}, {12, 52, 9, 4}};
    for (size_t i = 0; i < sizeof frame / sizeof *frame; i++) box(frame[i][0], frame[i][1], frame[i][2], frame[i][3]);
    box(10, 10, 13, (int)lrintf(37 * fmaxf(0, fminf(1, full))) + 1);
}

void signs_text(int col, const char *text) {
    if (unpainted == TEXTS) return;
    texts[unpainted].col = col;
    texts[unpainted++].rest = text;
}

static void paint_letters(void) {
    int t = unpainted - 1;
    for (int n = 0; n < AT_ONCE && *texts[t].rest; n++) {
        const struct letter *l = letters;
        while (l->c && l->c != *texts[t].rest) l++;
        for (int r = 0; r < l->rows; r++) paint(l->first + r, texts[t].col + l->left, letter_ink[l->ink + r][0], letter_ink[l->ink + r][1]);
        texts[t].col += l->step;
        texts[t].rest++;
    }
    if (!*texts[t].rest) unpainted = t;
}

static uint16_t spread(uint32_t eight) {        /* a zero after each bit */
    eight = (eight | eight << 4) & 0x0f0f;
    eight = (eight | eight << 2) & 0x3333;
    return (uint16_t)((eight | eight << 1) & 0x5555);
}

void signs_poll(void) {
    if (unpainted) {                            /* nothing goes out before the line is whole */
        paint_letters();
        return;
    }
    if (!to_send) return;
    int row = 0;
    while (!(to_send >> row & 1)) row++;
    to_send &= to_send - 1;
    uint32_t near[WIDE + 2] = {0}, words[WORDS];
    for (int r = row - RIM; r <= row + RIM; r++)
        for (int w = 0; r >= 0 && r < ROWS && w < WIDE; w++) near[w + 1] |= bright[r][w] | half[r][w];
    bool new = false;
    for (int w = 0; w < WIDE; w++) {
        uint32_t c = near[w + 1], rim = c | c << 1 | c << 2 | c >> 1 | c >> 2 | near[w] >> 31 | near[w] >> 30 | near[w + 2] << 31 | near[w + 2] << 30;
        uint32_t high = bright[row][w] | half[row][w], low = bright[row][w] | (rim & ~high);
        for (int k = 0; k < 4; k++) {
            uint16_t v = (uint16_t)(spread(low >> 8 * k & 255) | spread(high >> 8 * k & 255) << 1);
            words[4 * w + k] = v;
            new |= v != sent[row][4 * w + k];
            sent[row][4 * w + k] = v;
        }
    }
    if (new) fpga_write(FPGA_SIGNS | (uint32_t)row << 6, words, WORDS);
}

void signs_show(bool line, bool cross) {
    fpga_set(FPGA_SIGN_A, line ? LINE << 19 | WORDS << 12 : 0);
    fpga_set(FPGA_SIGN_B, cross ? CROSS << 19 | 4 << 12 | LINE << 6 : 0);
}

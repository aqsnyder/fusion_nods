#include "gauge.h"

#include "port.h"

/* Its standard commands, words with the low byte first: TI SLUUC81, https://www.ti.com/lit/ug/sluuc81/sluuc81.pdf, 12.1. Its longer answers stand at 0x3e,
 * behind the number of the question */
enum { DEVICE = 0x55, TEMPERATURE = 0x06, VOLTAGE = 0x08, CURRENT = 0x0c, LEFT = 0x10, PERCENT = 0x2c, ANSWER = 0x3e, WHICH_CELLS = 6, EVERY = 1000000, FIRST = 100000 };
#define NOT_TOLD 0x1210                         /* lithium cobalt oxide, as TI delivers it. By that our cells pass for empty when they are half full */
struct gauge gauge = {.percent = -1};
static uint8_t words[12], share[2], cells[4];   /* 0x06 to 0x11, 0x2c, 0x3e to 0x41 */
static const uint8_t question[] = {ANSWER, WHICH_CELLS, 0};
static enum { REST, WORDS, SHARE, CELLS, QUESTION } step;
/* The first round comes at once and the second soon after it: only that one brings the answer to the question, and the picture is there in less than a second */
static uint32_t since = 0u - EVERY - 1, rests = FIRST;
static int missed;

static int word(int at) {
    return words[at - TEMPERATURE] | words[at - TEMPERATURE + 1] << 8;
}

static bool answered(void) {
    return cells[0] == WHICH_CELLS && !cells[1];
}

static void ask(uint8_t from, uint8_t *to, size_t n) {
    port_bus(DEVICE, &from, 1, to, n);
}

void gauge_poll(void) {
    enum port_bus bus = port_bus_state();
    if (step != REST && bus == BUS_FAILED) {
        step = REST;
        if (++missed >= 3) gauge = (struct gauge){.percent = -1};
    } else if (step == REST && bus != BUS_BUSY && port_now() - since > rests) {
        since = port_now();
        step = WORDS;
        ask(TEMPERATURE, words, sizeof words);
    } else if (step == WORDS && bus == BUS_DONE) {
        step = SHARE;
        ask(PERCENT, share, sizeof share);
    } else if (step == SHARE && bus == BUS_DONE) {
        step = CELLS;
        ask(ANSWER, cells, sizeof cells);
    } else if (step == CELLS && bus == BUS_DONE) {
        missed = 0;
        gauge.there = true;
        gauge.celsius = word(TEMPERATURE) * 0.1f - 273.15f;
        gauge.volts = word(VOLTAGE) * 0.001f;
        gauge.amperes = (int16_t)word(CURRENT) * 0.001f;
        gauge.left = word(LEFT) * 0.001f;
        gauge.percent = answered() && (cells[2] | cells[3] << 8) != NOT_TOLD ? share[0] | share[1] << 8 : -1;
        step = answered() ? REST : QUESTION;
        rests = answered() || rests >= EVERY / 2 ? EVERY : 2 * rests;
        if (step == QUESTION) port_bus(DEVICE, question, sizeof question, NULL, 0);
    } else if (step == QUESTION && bus == BUS_DONE) step = REST;
}

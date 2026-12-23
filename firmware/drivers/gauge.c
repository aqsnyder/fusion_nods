#include "gauge.h"

#include "port.h"

/* Its standard commands, words with the low byte first: TI SLUUC81, https://www.ti.com/lit/ug/sluuc81/sluuc81.pdf, 12.1 */
enum { DEVICE = 0x55, TEMPERATURE = 0x06, VOLTAGE = 0x08, CURRENT = 0x0c, MINUTES = 0x16, PERCENT = 0x2c, EVERY = 1000000 };
struct gauge gauge = {.percent = -1, .minutes = -1};
static uint8_t words[18], share[2];             /* 0x06 to 0x17, and 0x2c */
static enum { REST, WORDS, SHARE } step;
static uint32_t since;
static int missed;

static int word(int at) {
    return words[at - TEMPERATURE] | words[at - TEMPERATURE + 1] << 8;
}

static void ask(uint8_t from, uint8_t *to, size_t n) {
    port_bus(DEVICE, &from, 1, to, n);
}

void gauge_poll(void) {
    enum port_bus bus = port_bus_state();
    if (step != REST && bus == BUS_FAILED) {
        step = REST;
        if (++missed >= 3) gauge = (struct gauge){.percent = -1, .minutes = -1};
    } else if (step == REST && bus != BUS_BUSY && port_now() - since > EVERY) {
        since = port_now();
        step = WORDS;
        ask(TEMPERATURE, words, sizeof words);
    } else if (step == WORDS && bus == BUS_DONE) {
        step = SHARE;
        ask(PERCENT, share, sizeof share);
    } else if (step == SHARE && bus == BUS_DONE) {
        step = REST;
        missed = 0;
        gauge.there = true;
        gauge.celsius = word(TEMPERATURE) * 0.1f - 273.15f;
        gauge.volts = word(VOLTAGE) * 0.001f;
        gauge.amperes = (int16_t)word(CURRENT) * 0.001f;
        gauge.minutes = word(MINUTES) == 65535 ? -1 : word(MINUTES);
        gauge.percent = share[0] | share[1] << 8;
    }
}

#include "wire.h"

#include <string.h>

#include "crc.h"
#include "port.h"

/* The adapter's memory, 16 bits of address with the high byte first. At ANSWER: a number, the bytes and their check over question and answer */
enum { ADAPTER = 0x4e, ANSWER = 0x0010, QUESTION = 0x0100, STATE = 0x0120, NUMBER = 0x01ff, DATA = 0x1000,
       ONCE = 240,                              /* bytes in one message */
       PATIENCE = 2000000, AGAIN = 20000 };     /* us */
struct answer { uint32_t number, bytes, check; };

static bool moved(void) {
    while (port_bus_state() == BUS_BUSY) port_alive();
    return port_bus_state() == BUS_DONE;
}

static bool put(uint32_t at, const void *bytes, size_t n) {
    for (const uint8_t *p = bytes; n;) {
        uint8_t out[8] = {(uint8_t)(at >> 8), (uint8_t)at};
        size_t now = n < 6 ? n : 6;
        memcpy(out + 2, p, now);
        port_bus(ADAPTER, out, now + 2, NULL, 0);
        if (!moved()) return false;
        p += now;
        at += now;
        n -= now;
    }
    return true;
}

static bool get(uint32_t at, void *bytes, size_t n) {
    for (uint8_t *p = bytes; n;) {
        const uint8_t out[2] = {(uint8_t)(at >> 8), (uint8_t)at};
        size_t now = n < ONCE ? n : ONCE;
        port_bus(ADAPTER, out, 2, p, now);
        if (!moved()) return false;
        p += now;
        at += now;
        n -= now;
    }
    return true;
}

static void pause(uint32_t us) {
    for (uint32_t from = port_now(); port_now() - from < us;) port_alive();
}

/* One try: 0 for no answer or a garbled one, else what the other side says, 1 for yes and -1 for no */
static int tried(const struct question *q, void *to, uint32_t bytes) {
    static uint8_t number;
    static const uint8_t none[4];
    struct answer a;
    number = (uint8_t)(number % 255 + 1);       /* the adapter hands the question on as soon as this one changes */
    if (!put(ANSWER, none, sizeof none) || !put(QUESTION, q, sizeof *q) || !put(NUMBER, &number, 1)) return 0;
    for (uint32_t from = port_now(); port_now() - from < PATIENCE; pause(500)) {
        if (!get(ANSWER, &a, sizeof a)) return 0;
        if (a.number != number) continue;
        if (a.bytes != bytes && a.bytes) return 0;
        if (!get(DATA, to, a.bytes) || crc32_on(q->check, to, a.bytes) != a.check) return 0;
        return a.bytes ? 1 : -1;
    }
    return 0;
}

static void again(void) {
    wire_waits();
    pause(AGAIN);
}

/* Whoever has the adapter in the battery's place has nothing else to do, so it asks until there is an answer */
bool wire_ask(enum what what, uint32_t order, uint32_t from, void *to, uint32_t bytes) {
    struct question q = {what, from, bytes, order, 0};
    q.check = crc32(&q, sizeof q - 4);
    for (;; again()) {
        int is = tried(&q, to, bytes);
        if (is) return is > 0;
    }
}

void wire_state(const struct state *s) {
    while (!put(STATE, s, sizeof *s)) again();
}

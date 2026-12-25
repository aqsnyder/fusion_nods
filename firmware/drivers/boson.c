#include "boson.h"

#include <string.h>

#include "port.h"

/* A frame: 0x8e, channel 0, then sequence, function and status of four bytes each with the highest first, data, a check of two bytes, 0xae.
 * Between the ends the three marks are written as 0x9e and the mark less 13 */
enum { BEGIN = 0x8e, ESCAPE = 0x9e, END = 0xae, LESS = 13, HEAD = 13, DATA = 32, PATIENCE = 250000, TRIES = 3 };
static struct { uint8_t bytes[2 * 16 + 34]; size_t n; uint32_t sequence, function, since; int tries; } sent;
static struct { uint8_t bytes[HEAD + DATA + 2]; size_t n; bool open, escaped; } come;
static enum boson_state state;
static uint32_t answer;

static uint16_t check(const uint8_t *b, size_t n) {             /* CRC-16, polynomial 0x1021, begins with 0x1d0f */
    uint16_t c = 0x1d0f;
    while (n--) {
        c ^= (uint16_t)(*b++ << 8);
        for (int i = 0; i < 8; i++) c = (uint16_t)(c & 0x8000 ? c << 1 ^ 0x1021 : c << 1);
    }
    return c;
}

static void big(uint8_t *to, uint32_t v) {
    for (int i = 0; i < 4; i++) to[i] = (uint8_t)(v >> (24 - 8 * i));
}

static uint32_t from_big(const uint8_t *b) {
    return (uint32_t)b[0] << 24 | (uint32_t)b[1] << 16 | (uint32_t)b[2] << 8 | b[3];
}

size_t boson_pack(uint8_t *out, uint32_t sequence, uint32_t function, const uint8_t *data, size_t n) {
    uint8_t in[HEAD + 16 + 2] = {0};
    if (n > 16) n = 16;
    big(in + 1, sequence);
    big(in + 5, function);
    big(in + 9, ~0u);
    if (n) memcpy(in + HEAD, data, n);
    n += HEAD;
    uint16_t c = check(in, n);
    in[n++] = c >> 8;
    in[n++] = c & 255;
    size_t k = 0;
    out[k++] = BEGIN;
    for (size_t i = 0; i < n; i++) {
        bool mark = in[i] == BEGIN || in[i] == ESCAPE || in[i] == END;
        if (mark) out[k++] = ESCAPE;
        out[k++] = mark ? in[i] - LESS : in[i];
    }
    out[k++] = END;
    return k;
}

static void send(void) {
    come.open = false;
    sent.since = port_now();
    port_serial_put(sent.bytes, sent.n);
}

void boson_ask(uint32_t function, const uint8_t *data, size_t n) {
    sent.n = boson_pack(sent.bytes, ++sent.sequence, function, data, n);
    sent.function = function;
    sent.tries = TRIES;
    state = BOSON_WAITS;
    send();
}

void boson_ask_number(uint32_t function, uint32_t value) {
    uint8_t b[4];
    big(b, value);
    boson_ask(function, b, sizeof b);
}

static void whole(void) {                       /* a frame has come */
    if (come.n < HEAD + 2 || check(come.bytes, come.n - 2) != (come.bytes[come.n - 2] << 8 | come.bytes[come.n - 1])) return;
    if (from_big(come.bytes + 1) != sent.sequence || from_big(come.bytes + 5) != sent.function) return;         /* a late answer to something else */
    answer = 0;
    for (size_t i = HEAD; i < come.n - 2 && i < HEAD + 4; i++) answer = answer << 8 | come.bytes[i];
    state = from_big(come.bytes + 9) ? BOSON_REFUSED : BOSON_ANSWERED;
}

enum boson_state boson_poll(void) {
    int c;
    while ((c = port_serial_get()) >= 0) {
        if (state != BOSON_WAITS) continue;
        if (c == BEGIN) {
            come.open = true;
            come.escaped = false;
            come.n = 0;
        } else if (!come.open) continue;
        else if (c == END) {
            come.open = false;
            whole();
        } else if (c == ESCAPE) come.escaped = true;
        else if (come.n == sizeof come.bytes) come.open = false;
        else {
            come.bytes[come.n++] = (uint8_t)(come.escaped ? c + LESS : c);
            come.escaped = false;
        }
    }
    if (state == BOSON_WAITS && port_now() - sent.since > PATIENCE) {
        if (--sent.tries) send();
        else state = BOSON_SILENT;
    }
    enum boson_state now = state;
    if (state != BOSON_WAITS) state = BOSON_IDLE;
    return now;
}

uint32_t boson_number(void) {
    return answer;
}

void boson_forget(void) {
    state = BOSON_IDLE;
}

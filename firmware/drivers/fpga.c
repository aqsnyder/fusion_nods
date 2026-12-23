#include "fpga.h"

#include <string.h>

#include "port.h"

enum { REGISTERS = 0x30, QUEUE = 512, START = 1 << 11, STOP = 1 << 10, READ = 1 << 9, LAST = 1 << 8 };
static uint32_t held[REGISTERS];
static bool known[REGISTERS];
static size_t room = QUEUE;             /* in the I2C queue, at least */

void fpga_write(uint32_t address, const uint32_t *words, size_t n) {
    port_fpga_begin(false);
    port_fpga_word(address);
    while (n--) port_fpga_word(*words++);
    port_fpga_end();
}

void fpga_read(uint32_t address, uint32_t *words, size_t n) {
    port_fpga_begin(true);
    port_fpga_word(1u << 31 | address);
    while (n--) *words++ = port_fpga_word(0);
    port_fpga_end();
}

void fpga_put(uint32_t address, uint32_t word) {
    fpga_write(address, &word, 1);
}

void fpga_look(struct fpga_status *s) {
    fpga_read(FPGA_READ_FRAMES, (uint32_t *)s, sizeof *s / 4);
    size_t waits = s->waiting & 1023;
    room = waits < QUEUE ? QUEUE - waits : 0;
}

void fpga_set(uint32_t address, uint32_t value) {
    if (known[address] && held[address] == value) return;
    held[address] = value;
    known[address] = true;
    fpga_put(address, value);
}

uint32_t fpga_is(uint32_t address) {
    return held[address];
}

void fpga_change(uint32_t address, uint32_t clear, uint32_t set) {
    fpga_set(address, (held[address] & ~clear) | set);
}

void fpga_forget(void) {
    memset(held, 0, sizeof held);
    memset(known, 0, sizeof known);
    room = QUEUE;
}

size_t fpga_room(void) {
    return room;
}

static bool queue(const uint32_t *words, size_t n) {
    if (n > room) return false;
    fpga_write(FPGA_I2C, words, n);
    room -= n;
    return true;
}

bool fpga_say(unsigned buses, uint8_t device, const uint8_t *bytes, size_t n) {
    uint32_t w[40];
    if (n + 1 > sizeof w / 4) return false;
    w[0] = buses << 12 | START | device << 1;
    for (size_t i = 0; i < n; i++) w[i + 1] = buses << 12 | bytes[i];
    w[n] |= STOP;
    return queue(w, n + 1);
}

bool fpga_ask(unsigned bus, uint8_t device, const uint8_t *bytes, size_t n, size_t n_back) {
    uint32_t w[12];
    if (n + n_back + 2 > sizeof w / 4 || n_back == 0) return false;
    w[0] = bus << 12 | START | device << 1;
    for (size_t i = 0; i < n; i++) w[i + 1] = bus << 12 | bytes[i];
    w[n + 1] = bus << 12 | START | device << 1 | 1;
    for (size_t i = 0; i < n_back; i++) w[n + 2 + i] = bus << 12 | READ;
    w[n + 1 + n_back] |= STOP | LAST;
    return queue(w, n + n_back + 2);
}

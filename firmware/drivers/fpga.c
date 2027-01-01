#include "fpga.h"

#include <string.h>

#include "port.h"

enum { QUEUE = 512, START = 1 << 11, STOP = 1 << 10, TAKES = 1 << 9, LAST = 1 << 8 };
static uint32_t held[FPGA_REGISTERS];
static bool known[FPGA_REGISTERS];
static size_t room = QUEUE;             /* in the I2C queue, at least */

void fpga_write(uint32_t address, const uint32_t *words, size_t n) {
    port_fpga_begin(WRITES);
    port_fpga_word(address);
    while (n--) port_fpga_word(*words++);
    port_fpga_end();
}

void fpga_read(uint32_t address, uint32_t *words, size_t n) {
    port_fpga_begin(READS);
    port_fpga_word(1u << 31 | address);
    while (n--) *words++ = port_fpga_word(0);
    port_fpga_end();
}

void fpga_put(uint32_t address, uint32_t word) {
    fpga_write(address, &word, 1);
}

void fpga_load(int slot) {
    fpga_put(0x10, 0x4c4f4100u | (uint32_t)slot);                       /* "LOA" */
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

bool fpga_say(unsigned buses, uint8_t device, const uint8_t *bytes, size_t n) {
    uint32_t w[40];
    if (n + 1 > sizeof w / 4 || n + 1 > room) return false;
    w[0] = buses << 12 | START | device << 1;
    for (size_t i = 0; i < n; i++) w[i + 1] = buses << 12 | bytes[i];
    w[n] |= STOP;
    fpga_write(FPGA_I2C, w, n + 1);
    room -= n + 1;
    return true;
}

bool fpga_ask(unsigned bus, uint8_t device, size_t n) {
    uint32_t w[8];
    if (n + 1 > sizeof w / 4 || n + 1 > room) return false;
    w[0] = bus << 12 | START | device << 1 | 1;
    for (size_t i = 1; i <= n; i++) w[i] = bus << 12 | TAKES;
    w[n] |= LAST | STOP;
    fpga_write(FPGA_I2C, w, n + 1);
    room -= n + 1;
    return true;
}

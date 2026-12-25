#include "store.h"

#include "crc.h"
#include "fpga.h"
#include "port.h"

enum { MS = 1000, SUPPLY_AT_MOST = 500 * MS, SETTLE = 6 * MS, CONFIGURE_AT_MOST = 1500 * MS, ERASE_AT_MOST = 3000 * MS, WRITE_AT_MOST = 10 * MS };
enum { THROUGH = 0x40000, FIRST_SLOT = 0x400000, PAGE = 256, BLOCK = 0x10000 };

/* Commands of the data sheet, https://www.winbond.com/hq/product/code-storage-flash-memory/serial-nor-flash/?__locale=en&partNo=W25Q128JW */
enum { WRITE_STATUS = 0x01, WRITE_PAGE = 0x02, READ = 0x03, STATUS = 0x05, WRITE_ENABLE = 0x06, VOLATILE = 0x50, ERASE_BLOCK = 0xd8, WAKE = 0xab, WHO = 0x9f };
enum { BUSY = 1 << 0, LOCKED = 0x34, ALL_LOCKS = 0x7c };           /* LOCKED: its lowest quarter */

/* A command of one to four bytes, as one word: the first design leaves out what is filled up in front. Back comes what the flash said meanwhile */
static uint32_t command(uint32_t bytes, uint32_t n) {
    port_fpga_begin(PASSES);
    port_fpga_word(THROUGH + 4 - n);
    uint32_t back = port_fpga_word(bytes);
    port_fpga_end();
    return back;
}

static uint32_t status(void) { return command(STATUS << 8, 2) & 0xff; }

static bool ready(uint32_t at_most) {
    for (uint32_t from = port_now(); status() & BUSY;) {
        if (port_now() - from > at_most) return false;
        port_alive();
    }
    return true;
}

static bool waits_for(enum port_in pin, uint32_t at_most) {
    for (uint32_t from = port_now(); !port_get(pin);) {
        if (port_now() - from > at_most) return false;
        port_alive();
    }
    return true;
}

static void pass(uint32_t time) {
    for (uint32_t from = port_now(); port_now() - from < time;) port_alive();
}

static uint32_t begin(int slot) { return FIRST_SLOT + (uint32_t)(slot - 1) * SLOT; }

enum result store_opens(void) {
    struct fpga_status s;
    port_set(CRESET_N, false);
    port_set(PWR_EN, true);
    if (!waits_for(SYS_PG, SUPPLY_AT_MOST)) return FPGA_SILENT;
    pass(SETTLE);                               /* Efinix wants 4.5 ms from its last supply to its loading, and that begins by itself */
    port_set(CRESET_N, true);
    pass(5 * MS);
    if (!waits_for(CDONE, CONFIGURE_AT_MOST)) return FPGA_SILENT;
    pass(MS);                                   /* and 25 us from there until it is spoken to */
    fpga_look(&s);
    if (s.name == FPGA_NAME) return NO_FIRST_DESIGN;
    if (s.name != FPGA_FIRST) return FPGA_SILENT;
    command(WAKE, 1);                           /* the FPGA may have sent it to sleep after loading */
    pass(MS);
    if ((command((uint32_t)WHO << 24, 4) & 0xff00ff) != 0xef0018) return STORE_SILENT;       /* Winbond, 16 MB */
    command(VOLATILE, 1);                       /* a lock that lasts until the supply goes, and wears nothing out */
    command(WRITE_STATUS << 8 | LOCKED, 2);
    return (status() & ALL_LOCKS) == LOCKED ? DONE : STORE_FAILS;
}

void store_closes(void) {
    port_set(CRESET_N, false);
    port_set(PWR_EN, false);
}

uint32_t store_check(int slot, uint32_t bytes) {
    uint32_t sum = 0, words[64];
    for (uint32_t at = 0; at < bytes; at += sizeof words) {
        port_fpga_begin(PASSES);
        port_fpga_word(THROUGH);
        port_fpga_word((uint32_t)READ << 24 | (begin(slot) + at));
        for (unsigned i = 0; i < sizeof words / 4; i++) words[i] = __builtin_bswap32(port_fpga_word(0));
        port_fpga_end();
        sum = crc32_on(sum, words, bytes - at < sizeof words ? bytes - at : sizeof words);
        port_alive();
    }
    return sum;
}

bool store_write(int slot, uint32_t at, const void *bytes, uint32_t n) {
    const uint32_t *w = bytes;
    for (; n; at += PAGE, n = n < PAGE ? 0 : n - PAGE) {
        uint32_t to = begin(slot) + at;
        if (at % BLOCK == 0) {
            command(WRITE_ENABLE, 1);
            command((uint32_t)ERASE_BLOCK << 24 | to, 4);
            if (!ready(ERASE_AT_MOST)) return false;
        }
        command(WRITE_ENABLE, 1);
        port_fpga_begin(PASSES);
        port_fpga_word(THROUGH);
        port_fpga_word((uint32_t)WRITE_PAGE << 24 | to);
        for (int i = 0; i < PAGE / 4; i++) port_fpga_word(__builtin_bswap32(*w++));
        port_fpga_end();
        if (!ready(WRITE_AT_MOST)) return false;
    }
    return true;
}

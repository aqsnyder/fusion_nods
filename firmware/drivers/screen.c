#include "screen.h"

#include "fpga.h"
#include "port.h"
#include "unit.h"

bool screen_play(struct screen_play *p, unsigned part) {
    size_t bytes;
    *p = (struct screen_play){.next = unit_block(BLOCK_SCREEN, part, &bytes)};
    return p->next != NULL;
}

bool screen_go_on(struct screen_play *p, unsigned buses) {
    while (p->next) {
        const uint8_t *b = p->next;
        if (b[0]) {
            if (!fpga_say(buses, b[1], b + 2, b[0])) return false;
            p->next += 2 + b[0];
        } else if (b[1]) {
            if (!p->pause) {
                if (fpga_room() < 512) return false;            /* the pause counts from when all before it has gone out */
                p->pause = b[1];
                p->since = port_now();
            }
            if (port_now() - p->since < p->pause * 1000) return false;
            p->pause = 0;
            p->next += 2;
        } else p->next = NULL;
    }
    return true;
}

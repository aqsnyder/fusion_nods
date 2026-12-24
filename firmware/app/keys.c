#include "keys.h"

#include <stdint.h>

#include "port.h"

enum { EVERY = 5000, STEADY = 4, IS_LONG = 800000, TOO_LONG = 4000000 };        /* us; readings that must agree */
static unsigned now, last, pressed;             /* keys as they are, as they were read last, and all that this press has had */
static int same;
static uint32_t since, began;
static bool used, locked;                       /* it has counted already; nothing counts until all are let go */

struct key_event keys_poll(void) {
    struct key_event none = {NO_PRESS, 0};
    if (port_now() - since < EVERY) return none;
    since = port_now();
    unsigned read = (port_get(KEY_FRONT) ? FRONT : 0u) | (port_get(KEY_REAR) ? REAR : 0u) | (port_get(KEY_LOWER) ? LOWER : 0u);
    same = read == last ? same + 1 : 0;
    last = read;
    if (same < STEADY || read == now) return none;
    unsigned fresh = read & ~now;
    uint32_t held = since - began;
    now = read;
    if (fresh && !(pressed & ~fresh)) {         /* the first key of a new press */
        began = since;
        used = false;
    }
    pressed |= read;
    if (pressed == (FRONT | REAR | LOWER)) locked = true;
    if (!read) {
        unsigned were = pressed;
        bool counts = !locked && !used && held < TOO_LONG;
        pressed = 0;
        locked = false;
        if (!counts) return none;
        return (struct key_event){held < IS_LONG ? SHORT : LONG, were};
    }
    if (locked || !fresh) return none;
    if (read & LOWER && read != LOWER && !(fresh & LOWER)) {
        used = true;
        return (struct key_event){DOWN, read};
    }
    if (read == FRONT) return (struct key_event){DOWN, FRONT};
    if (read != LOWER) began = since;           /* a second key: the time counts from then on */
    return none;
}

bool keys_quiet(void) { return !now && !last; }

unsigned keys_ripe(void) {
    uint32_t held = port_now() - began;
    return pressed && !locked && !used && held >= IS_LONG && held < TOO_LONG ? pressed : 0;
}

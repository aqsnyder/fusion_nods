#include "keys.h"

#include <stdint.h>

#include "port.h"

enum { EVERY = 5000, STEADY = 4, IS_LONG = 800000, TOO_LONG = 4000000, STICKS = 10000000 };     /* us; readings that must agree */
enum { ALL = FRONT | REAR | LOWER };
static unsigned now, last, pressed;             /* keys as they are, as they were read last, and all that this press has had */
static unsigned stuck;                          /* these are down as well, but the others go on without them */
static int same;
static uint32_t since, began, changed;
static bool used, locked, still;                /* it has counted already; nothing counts until all are let go; and nothing has changed for long */

static unsigned down(void) {
    return (port_get(KEY_FRONT) ? FRONT : 0u) | (port_get(KEY_REAR) ? REAR : 0u) | (port_get(KEY_LOWER) ? LOWER : 0u);
}

/* What a long press of these does. If one of the two that switch the goggle on and off sticks, the other one is enough: whoever presses both can't tell */
static unsigned with_stuck(unsigned keys) { return (keys | stuck) == (FRONT | REAR) ? FRONT | REAR : keys; }

struct key_event keys_poll(void) {
    struct key_event none = {NO_PRESS, 0};
    if (port_now() - since < EVERY) return none;
    since = port_now();
    unsigned read = down();
    same = read == last ? same + 1 : 0;
    last = read;
    if (same < STEADY) return none;
    if (read == now) {
        if (still || since - changed < STICKS) return none;
        still = true;
        locked = now == ALL;                    /* that is water. Whatever else is still down after so long only sticks, after a dive too */
        stuck = locked ? 0 : now;
        pressed = locked ? ALL : 0;
        return none;
    }
    unsigned fresh = read & ~now;
    uint32_t held = since - began;
    now = read;
    changed = since;
    still = false;
    if (pressed && stuck & ~read) pressed = with_stuck(pressed);                /* it comes loose, because somebody presses it as well */
    stuck &= read;
    read &= ~stuck;
    if (!read && !pressed) return none;         /* only one that stuck has come up */
    if (fresh && !(pressed & ~fresh)) {         /* the first key of a new press */
        began = since;
        used = false;
    }
    pressed |= read;
    if (read == ALL || (pressed == ALL && !used)) locked = true;                /* after "brighter" the rear key may follow, for "darker" */
    if (!read) {
        unsigned were = pressed;
        bool counts = !locked && !used && held < TOO_LONG;
        pressed = 0;
        locked = false;
        if (!counts) return none;
        return held < IS_LONG ? (struct key_event){SHORT, were} : (struct key_event){LONG, with_stuck(were)};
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

bool keys_quiet(void) { return down() == now && last == now && (now == stuck || still); }

unsigned keys_stuck(void) { return locked ? ALL : stuck; }

unsigned keys_ripe(void) {
    uint32_t held = port_now() - began;
    return pressed && !locked && !used && held >= IS_LONG && held < TOO_LONG ? with_stuck(pressed) : 0;
}

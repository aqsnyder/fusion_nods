#include "keep.h"

#include <string.h>

#include "crc.h"
#include "port.h"
#include "unit.h"

/* Records lie one after the other in two pages. The newest valid one counts, so a battery pulled while one is written costs only that one.
 * A page is erased only when the other one is full, and holds the newest record */
struct record {
    uint32_t number;                            /* counts up; all bits set where nothing has been written */
    struct keep keep;
    uint32_t check;
};
_Static_assert(sizeof(struct record) % 8 == 0, "the flash is written in pieces of eight bytes");
enum { EACH = PORT_PAGE / sizeof(struct record), PLACES = EACH * PORT_KEEP_PAGES, LATER = 5000000 };

struct keep keep;
static struct keep written;
static struct record out;
static uint32_t number, changed;
static unsigned place;                          /* where the next one goes */
static unsigned at = sizeof out;                /* bytes of `out` that are written */
static bool waits, hurry;

static size_t where(unsigned i) { return i / EACH * PORT_PAGE + i % EACH * sizeof(struct record); }

static const struct record *record(unsigned i) {
    size_t size;
    return (const struct record *)(port_area(AREA_KEEP, &size) + where(i));
}

static bool empty(unsigned i) {
    const uint8_t *b = (const uint8_t *)record(i);
    for (unsigned k = 0; k < sizeof(struct record); k++)
        if (b[k] != 0xff) return false;
    return true;
}

void keep_open(void) {
    int newest = -1;
    keep = (struct keep){.zero = {unit->imu_zero[0], unit->imu_zero[1], unit->imu_zero[2]}, .bright = 4, .near = 2, .power = 2, .night = 1, .above = BOARD == BENCH ? 0 : 10,
                         .layout = KEEP_LAYOUT};
    number = 0;
    for (unsigned i = 0; i < PLACES; i++) {
        const struct record *r = record(i);
        if (r->check != crc32(r, sizeof *r - 4) || r->number == ~0u || r->keep.layout != KEEP_LAYOUT || (newest >= 0 && (int32_t)(r->number - number) <= 0)) continue;
        newest = (int)i;
        number = r->number;
        keep = r->keep;
    }
    written = keep;
    place = newest < 0 ? 0 : ((unsigned)newest + 1) % PLACES;
    at = sizeof out;
    waits = hurry = false;
}

void keep_poll(void) {
    if (port_flash_busy()) return;
    if (at < sizeof out) {
        if (place % EACH == 0 && at == 0 && !empty(place)) {    /* a new page: all of it has to go first */
            port_erase(AREA_KEEP, (int)(place / EACH));
            return;
        }
        if (at == 0 && !empty(place)) {         /* half a record from when the battery was pulled */
            place = (place + 1) % PLACES;
            return;
        }
        port_write(AREA_KEEP, where(place) + at, (const uint8_t *)&out + at);
        at += 8;
        if (at == sizeof out) place = (place + 1) % PLACES;
        return;
    }
    bool differs = memcmp(&keep, &written, sizeof keep) != 0;
    if (!differs) waits = false;
    else if (!waits) {
        waits = true;
        changed = port_now();
    }
    if (!differs || (!hurry && port_now() - changed < LATER)) return;
    written = keep;
    waits = false;
    memset(&out, 0, sizeof out);
    out.number = ++number;
    out.keep = keep;
    out.check = crc32(&out, sizeof out - 4);
    at = 0;
}

bool keep_done(void) {
    hurry = true;
    keep_poll();
    hurry = false;
    return at == sizeof out && !port_flash_busy() && memcmp(&keep, &written, sizeof keep) == 0;
}

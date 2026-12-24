#include "place.h"

#include "crc.h"
#include "port.h"

_Static_assert(sizeof(struct label) == 64, "tools/update.py knows it like this");

static const uint8_t *begin(int place) {
    size_t size;
    return port_area(AREA_PLACE_A + place, &size);
}

const struct label *place_label(int place) {
    const struct label *l = (const struct label *)begin(place);
    return l->magic == LABEL && l->own == crc32(l, sizeof *l - 4) ? l : NULL;
}

bool place_whole(int place) {
    const struct label *l = place_label(place);
    size_t size;
    port_area(AREA_PLACE_A + place, &size);
    return l && l->bytes <= size - PORT_HEAD && crc32(begin(place) + PORT_HEAD, l->bytes) == l->check;
}

static size_t where(enum mark mark) { return sizeof(struct label) + 8 * mark; }

bool place_marked(int place, enum mark mark) {
    const uint8_t *m = begin(place) + where(mark);
    for (int i = 0; i < 8; i++)
        if (m[i] != 0xff) return true;
    return false;
}

void place_mark(int place, enum mark mark) {
    static const uint8_t made[8];
    if (!place_marked(place, mark)) port_write(AREA_PLACE_A + place, where(mark), made);
}

int place_tries(int place) {
    int n = 0;
    while (n < TRIES && place_marked(place, MARK_TRIED + n)) n++;
    return n;
}

bool place_on_adapter(void) {
    float v = port_volts(BATTERY);
    return v > 3.5f && v < 5.5f;
}

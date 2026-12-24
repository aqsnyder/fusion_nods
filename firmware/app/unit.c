#include "unit.h"

#include "crc.h"
#include "port.h"

static struct unit here;                        /* in the RAM, because the flash can't be read while the keep is written */
const struct unit *unit;
static const uint8_t *blocks;

/* The image begins with "FNOD", its layout, the bytes that follow and their CRC. Then every block: kind and item, 16 bits each, its bytes,
 * and the bytes themselves, filled up to four */
enum { MAGIC = 0x444f4e46, HEAD = 16 };
static const uint32_t *image(int place) {
    size_t size;
    return (const uint32_t *)port_area(AREA_CALIBRATION_A + place, &size);
}

size_t unit_fits(int place, uint32_t layout) {
    size_t size;
    port_area(AREA_CALIBRATION_A + place, &size);
    const uint32_t *head = image(place);
    return head[0] == MAGIC && head[1] == layout && head[2] <= size - HEAD && crc32(head + 4, head[2]) == head[3] ? HEAD + head[2] : 0;
}

bool unit_open(void) {
    size_t bytes;
    unit = NULL;
    blocks = NULL;
    if (!unit_fits(port_place(), UNIT_LAYOUT)) return false;
    blocks = (const uint8_t *)image(port_place()) + HEAD;
    const struct unit *u = unit_block(BLOCK_UNIT, 0, &bytes);
    if (bytes != sizeof here) return false;
    here = *u;
    unit = &here;
    return true;
}

const void *unit_block(enum block kind, unsigned item, size_t *bytes) {
    *bytes = 0;
    if (!blocks) return NULL;
    for (const uint8_t *p = blocks;; p += 8 + ((*(const uint32_t *)(p + 4) + 3) & ~3u)) {
        const uint16_t *what = (const uint16_t *)p;
        if (what[0] == BLOCK_END) return NULL;
        if (what[0] == kind && what[1] == item) {
            *bytes = *(const uint32_t *)(p + 4);
            return p + 8;
        }
    }
}

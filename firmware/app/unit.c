#include "unit.h"

#include "port.h"

static struct unit here;                        /* in the RAM, because the flash can't be read while the keep is written */
const struct unit *unit;
static const uint8_t *blocks;

/* The usual one of zip and Ethernet, four bits at a time */
uint32_t crc32(const void *bytes, size_t n) {
    static const uint32_t part[16] = {0x00000000, 0x1db71064, 0x3b6e20c8, 0x26d930ac, 0x76dc4190, 0x6b6b51f4, 0x4db26158, 0x5005713c,
                                      0xedb88320, 0xf00f9344, 0xd6d6a3e8, 0xcb61b38c, 0x9b64c2b0, 0x86d3d2d4, 0xa00ae278, 0xbdbdf21c};
    const uint8_t *p = bytes;
    uint32_t c = ~0u;
    while (n--) {
        c ^= *p++;
        c = c >> 4 ^ part[c & 15];
        c = c >> 4 ^ part[c & 15];
    }
    return ~c;
}

/* The image begins with "FNOD", its version, the bytes that follow and their CRC. Then every block: kind and item, 16 bits each, its bytes,
 * and the bytes themselves, filled up to four */
bool unit_open(void) {
    enum { MAGIC = 0x444f4e46, VERSION = 1, HEAD = 16 };
    size_t size, bytes;
    const uint32_t *head = (const uint32_t *)port_calibration(&size);
    unit = NULL;
    blocks = NULL;
    if (size < HEAD || head[0] != MAGIC || head[1] != VERSION || head[2] > size - HEAD || crc32(head + 4, head[2]) != head[3]) return false;
    blocks = (const uint8_t *)(head + 4);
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

#include "crc.h"

uint32_t crc32_on(uint32_t so_far, const void *bytes, size_t n) {       /* four bits at a time */
    static const uint32_t part[16] = {0x00000000, 0x1db71064, 0x3b6e20c8, 0x26d930ac, 0x76dc4190, 0x6b6b51f4, 0x4db26158, 0x5005713c,
                                      0xedb88320, 0xf00f9344, 0xd6d6a3e8, 0xcb61b38c, 0x9b64c2b0, 0x86d3d2d4, 0xa00ae278, 0xbdbdf21c};
    const uint8_t *p = bytes;
    uint32_t c = ~so_far;
    while (n--) {
        c ^= *p++;
        c = c >> 4 ^ part[c & 15];
        c = c >> 4 ^ part[c & 15];
    }
    return ~c;
}

uint32_t crc32(const void *bytes, size_t n) {
    return crc32_on(0, bytes, n);
}

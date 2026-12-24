/* The usual check of 32 bits, that of zip and Ethernet: over settings, calibration, and everything that an update brings. */
#ifndef CRC_H
#define CRC_H

#include <stddef.h>
#include <stdint.h>

uint32_t crc32(const void *bytes, size_t n);
uint32_t crc32_on(uint32_t so_far, const void *bytes, size_t n);        /* goes on behind what `so_far` is the check of; 0 is that of nothing */

#endif

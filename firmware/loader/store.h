/* The FPGA's flash, Winbond's W25Q128JW with 16 MB. The way there leads through the FPGA's first design (gateware/rtl/first, D-90), which lies at
 * the beginning of this flash and is locked away while anything is written. Two slots for the big design lie behind it. */
#ifndef STORE_H
#define STORE_H

#include <stdint.h>

#include "wire.h"

enum { SLOT = 0x600000 };                       /* bytes: more than any design for the Ti180 has */
enum result store_opens(void);                  /* supplies on, the first design loaded, the flash awake. DONE, or what is wrong */
void store_closes(void);
uint32_t store_check(int slot, uint32_t bytes); /* of what lies there. A second and a half for each megabyte */
bool store_write(int slot, uint32_t at, const void *bytes, uint32_t n);         /* whole pages of 256 bytes. Each 64 KB are erased when their first page comes */

#endif

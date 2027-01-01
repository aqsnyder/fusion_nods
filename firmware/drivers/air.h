/* The thermometer beside each screen, which feels damp as well: Sensirion's SHT40, U11 of board D. It hangs on its screen's two wires and has
 * power while that one's 1.8 V stand.
 *
 * It answers with six bytes: warmth, a check, damp, a check. The FPGA keeps the last four that it has read, so each of the two gets a
 * measurement of its own, and for the warmth only the first three bytes are fetched. */
#ifndef AIR_H
#define AIR_H

#include <stdbool.h>
#include <stdint.h>

enum { AIR_TAKES = 9000 };                      /* us that it measures, 8300 at most. Until then it doesn't answer */
bool air_measure(unsigned bus);                 /* false, here and below: the queue has no room for it now */
bool air_fetch(unsigned bus, bool damp);

/* From fpga_status.got. False: that was no answer */
bool air_celsius(uint32_t got, float *celsius);
bool air_percent(uint32_t got, float *percent); /* relative humidity */

#endif

/* What the wearer sees of the heat, and where it lies on the picture. */
#ifndef VIEW_H
#define VIEW_H

#include <stdbool.h>
#include <stdint.h>

enum mode { MODE_HEAT, MODE_HOT, MODE_OUTLINE, MODE_ONLY_HEAT, MODE_NO_HEAT, MODES };   /* as MODES in gateware/model/tables.py */

void view_start(void);                          /* the FPGA has got its tables */
void view_poll(void);
void view_mode(enum mode m, bool pause);        /* pause: no heat for a moment, whatever the mode */
void view_place(const int16_t halves[2], float metres);        /* the wearer's trim, and how far away heat and picture shall agree; 0: as calibrated */
void view_dark(bool dark);                      /* nothing leaves the eyepieces */

#endif

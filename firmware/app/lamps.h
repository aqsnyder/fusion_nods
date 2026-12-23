/* The two infrared lights on board F: a wide one, the flood, and a narrow one, the spot. Others can see them with night vision, so they are
 * off whenever the goggle isn't worn, and after every start. */
#ifndef LAMPS_H
#define LAMPS_H

#include <stdbool.h>

void lamps_set(float flood, float spot);        /* share of their full current, 0 is off */
void lamps_poll(void);
bool lamps_lit(void);
float lamps_celsius(void);                      /* beside the left flood light; -300: its thermistor isn't there */

#endif

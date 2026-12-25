/* The two infrared lights on board F: a wide one, the flood, and a narrow one, the spot. Others can see them with night vision, so they are
 * off whenever the goggle isn't worn, and after every start. */
#ifndef LAMPS_H
#define LAMPS_H

#include <stdbool.h>

void lamps_set(float flood, float spot);        /* share of their full current, 0 is off */
void lamps_poll(void);
float lamps_celsius(void);                      /* degrees C at the thermistor in the housing's metal beside the flood light; below -299 without one */
bool lamps_lit(void);

#endif

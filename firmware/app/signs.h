/* The signs in the picture: a line below the middle, and a cross while the heat is being trimmed (D-78). They are painted here and sent to
 * the FPGA row by row. Bit for bit the same as gateware/model/signs.py. */
#ifndef SIGNS_H
#define SIGNS_H

#include <stdbool.h>

void signs_start(void);                         /* the FPGA's small picture is empty */
void signs_clear(void);                         /* the line */
void signs_battery(float full);                 /* at its left end, 0 to 1 */
void signs_text(int col, const char *text);     /* four at most. They have to stay where they are until the line is cleared */
void signs_poll(void);                          /* paints some letters, or sends a row if one has changed */
void signs_show(bool line, bool cross);

#endif

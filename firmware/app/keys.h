/* The three buttons on the wearer's left. A short press counts at once or when the key is let go, a long one only when it is let go again within
 * four seconds. So nothing happens while a key stays pressed: under water all three are, and one of them may be before the others.
 * A key that has been down for ten seconds without a change of any is stuck. The others work as if it weren't there, until it comes up. */
#ifndef KEYS_H
#define KEYS_H

#include <stdbool.h>

enum key { FRONT = 1, REAR = 2, LOWER = 4 };
enum press { NO_PRESS, DOWN, SHORT, LONG };     /* DOWN: at once, only for the front key and for keys pressed while the lower one is held */

struct key_event {
    enum press press;
    unsigned keys;                              /* one key, or FRONT | REAR, or LOWER with one of the others */
};
struct key_event keys_poll(void);
bool keys_quiet(void);                          /* none is touched. One that sticks may be down */
unsigned keys_stuck(void);                      /* or all three: they are under water */
unsigned keys_ripe(void);                       /* keys that would count as a long press if they were let go now */

#endif

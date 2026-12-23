/* What the tests want to know and the firmware doesn't tell */
#include "../app/unit.h"

const void *mode_table(int mode, size_t *bytes) { return unit_block(BLOCK_FUSION, (unsigned)mode, bytes); }

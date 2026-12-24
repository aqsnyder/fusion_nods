#include "board.h"
#include "chip.h"
#include "core.h"
#include "goggle.h"
#include "port.h"

__attribute__((section(".about"), used)) static const char about[] = "Fusion NOD's " PROGRAM_NAME;

/* Which program comes next is the loader's to say. This one only gives itself up */
_Noreturn void port_restart(int place) {
    (void)place;
    restart();
}

static void say_why(void) {
    struct crash c;
    port_say(about);
    if (crash_read(&c)) {
        static const char digits[] = "0123456789abcdef";
        char text[] = "it had crashed at ........";
        for (int i = 0; i < 8; i++) text[sizeof text - 2 - i] = digits[c.at >> 4 * i & 15];
        port_say(text);
    } else if (RCC->CSR & RCC_CSR_IWDGRSTF) port_say("it had hung");
    RCC->CSR |= RCC_CSR_RMVF;
}

int main(void) {
    board_start();
    say_why();
    goggle_start();
    for (;;) goggle_poll();
}

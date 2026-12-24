/* The loader's way in, and its way out into a program. That finds the chip as after any reset: the loader notes down which one it is to be and
 * restarts everything, and on the way up, before anything is touched, it goes there */
#include "board.h"
#include "core.h"
#include "loader.h"
#include "port.h"

__attribute__((section(".about"), used)) static const char about[] = "Fusion NOD's loader " PROGRAM_NAME;
__attribute__((section(".noinit"))) static struct { uint32_t magic, place, not_place; } next;
enum { NEXT = 0x4e455854 };

/* Nobody calls while the loader runs */
void imu_calls(uint32_t when) { (void)when; }
void picture_calls(uint32_t when) { (void)when; }

_Noreturn void port_restart(int place) {
    next.magic = place == LOADER ? 0 : NEXT;
    next.place = (uint32_t)place;
    next.not_place = ~(uint32_t)place;
    restart();
}

/* As the processor does it by itself after a reset: the stack first, then the address behind it */
__attribute__((naked, noinline, noreturn)) static void go(__attribute__((unused)) const uint32_t *vectors) {
    __asm volatile("ldr r1, [r0]\n\tmsr msp, r1\n\tldr r1, [r0, #4]\n\tbx r1");
}

int main(void) {
    if (next.magic == NEXT && next.place < 2 && next.not_place == ~next.place) {
        size_t size;
        const uint8_t *program = port_area(AREA_PLACE_A + next.place, &size) + PORT_HEAD;
        next.magic = 0;                         /* only this once */
        watchdog_begins();                      /* one that hangs before it has looked after the watchdog itself comes back here */
        SCB_VTOR = (uint32_t)program;
        barrier();
        go((const uint32_t *)program);
    }
    board_start();
    port_say(about);
    loader();
}

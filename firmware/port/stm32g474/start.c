/* From reset to main(), and what happens when the program goes astray */
#include <string.h>

#include "chip.h"
#include "core.h"
#include "board.h"

extern uint32_t stack_top[], data_from[], data_begin[], data_end[], bss_begin[], bss_end[];
int main(void);

/* Outlives a restart, so that the next start can say what happened */
__attribute__((section(".noinit"))) struct crash crash;
enum { CRASHED = 0x43525348 };

__attribute__((used)) static _Noreturn void run(void) {
    memcpy(data_begin, data_from, (size_t)((char *)data_end - (char *)data_begin));
    memset(bss_begin, 0, (size_t)((char *)bss_end - (char *)bss_begin));
    main();
    restart();
}

/* The first write to a RAM after a reset may fail unless it was read before, and the chip has five of them (ST's errata sheet ES0430, 2.2.6). So nothing
 * may use the stack until then. After that the FPU is switched on */
__attribute__((naked)) static void begin(void) {
    __asm volatile("mov r0, #0x20000000\n\tldr r1, [r0]\n\tadd r0, #0x8000\n\tldr r1, [r0]\n\tadd r0, #0x8000\n\tldr r1, [r0]\n\tadd r0, #0x4000\n\tldr r1, [r0]\n\tadd r0, #0x4000\n\tldr r1, [r0]\n\t"
                   "ldr r0, =0xe000ed88\n\tldr r1, [r0]\n\torr r1, r1, #0xf00000\n\tstr r1, [r0]\n\tdsb\n\tisb\n\tb run\n\t.ltorg");
}

__attribute__((used)) static _Noreturn void astray(const uint32_t *stack) {
    if (DHCSR & DHCSR_DEBUG) __asm volatile("bkpt 0");
    crash = (struct crash){CRASHED, in_interrupt(), stack[6], stack[5], SCB_CFSR};
    restart();
}

/* Hands over what the processor has put on the stack: 5 is the return address, 6 where it happened */
__attribute__((naked)) static void unexpected(void) {
    __asm volatile("mrs r0, msp\n\tb astray");
}

/* Two bits wrong in a piece of eight bytes: a record that was being written when the battery was pulled. Its check will not fit either */
static void flash_error(void) {
    if (!(FLASH->ECCR & FLASH_ECCR_ECCD)) restart();
    FLASH->ECCR |= FLASH_ECCR_ECCD;
    barrier();
}

bool crash_read(struct crash *c) {
    *c = crash;
    crash.magic = 0;
    return c->magic == CRASHED;
}

__attribute__((section(".vectors"), used)) static const struct {
    uint32_t *stack;
    void (*handler[15 + 102])(void);
} vectors = {stack_top, {
    [0 ... 15 + 101] = unexpected,
    [0] = begin,
    [1] = flash_error,
    [15 + TIM2_IRQn] = lines_call,
}};

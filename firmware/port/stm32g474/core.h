/* What every Cortex-M4 has: Arm's architecture manual, https://developer.arm.com/documentation/ddi0403/latest */
#ifndef CORE_H
#define CORE_H

#include <stdint.h>

#define CORE(address) (*(volatile uint32_t *)(address))
#define NVIC_ISER(n) CORE(0xe000e100 + 4 * (n))
#define NVIC_ICER(n) CORE(0xe000e180 + 4 * (n))
#define NVIC_ICPR(n) CORE(0xe000e280 + 4 * (n))
#define SCB_VTOR CORE(0xe000ed08)
#define SCB_AIRCR CORE(0xe000ed0c)
#define SCB_SCR CORE(0xe000ed10)
#define SCB_CFSR CORE(0xe000ed28)
#define DHCSR CORE(0xe000edf0)
enum { SCR_SLEEPDEEP = 1 << 2, DHCSR_DEBUG = 1 << 0 };

static inline void barrier(void) { __asm volatile("dsb\n\tisb" ::: "memory"); }
static inline void interrupts_off(void) { __asm volatile("cpsid i" ::: "memory"); }
static inline void interrupts_on(void) { __asm volatile("cpsie i" ::: "memory"); }
static inline void wait_for_interrupt(void) { __asm volatile("dsb\n\twfi\n\tisb" ::: "memory"); }

static inline uint32_t in_interrupt(void) {
    uint32_t number;
    __asm volatile("mrs %0, ipsr" : "=r"(number));
    return number;
}

static inline void irq_on(int n) { NVIC_ISER(n / 32) = 1u << n % 32; }
static inline void irq_off(int n) { NVIC_ICER(n / 32) = 1u << n % 32; barrier(); }
static inline void irq_forget(int n) { NVIC_ICPR(n / 32) = 1u << n % 32; }

static inline _Noreturn void restart(void) {
    barrier();
    SCB_AIRCR = 0x05fa0004;
    for (;;) {}
}

#endif

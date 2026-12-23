#include "imu.h"

#include <stdatomic.h>

#include "port.h"

/* Registers: ST's data sheet, https://cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf */
enum { INT1_CTRL = 0x0d, WHO_AM_I = 0x0f, CTRL1 = 0x10, CTRL2, CTRL3, CTRL4, CTRL6 = 0x15, CTRL7, CTRL8, OUT_TEMP = 0x20 };
enum { READ = 0x80, IT_IS = 0x70 };

enum { WAITING = 64 };
static struct imu_sample ring[WAITING];
static atomic_uint in, out;
static unsigned lost;

static uint8_t get(uint8_t r) {
    uint8_t o[2] = {READ | r}, i[2];
    port_imu(o, i, 2);
    return i[1];
}

static void put(uint8_t r, uint8_t v) {
    port_imu((uint8_t[]){r, v}, (uint8_t[2]){0}, 2);
}

bool imu_start(enum imu_mode mode) {
    put(INT1_CTRL, 0);
    put(CTRL1, 0);
    put(CTRL2, 0);
    if (get(WHO_AM_I) != IT_IS) return false;
    put(CTRL3, 1 << 6 | 1 << 2);                /* both bytes of a value belong together; the address counts up */
    put(CTRL4, 1 << 1);                         /* a pulse for every sample */
    put(CTRL6, 3);                              /* +-1000 degrees per second */
    put(CTRL7, 0);                              /* no further filter, it would only cost time */
    put(CTRL8, 2);                              /* +-8 g */
    atomic_store(&out, atomic_load(&in));
    if (mode == IMU_RUNS) {
        put(CTRL1, 0x7);                        /* 240 times a second */
        put(CTRL2, 0x9);                        /* 960 times */
        put(INT1_CTRL, 1 << 1);                 /* calls for every rate */
    } else if (mode == IMU_WATCHES) {
        put(CTRL1, 4 << 4 | 0x4);               /* low power, 30 times a second */
        put(INT1_CTRL, 1 << 0);
    }
    return true;
}

void imu_calls(uint32_t when) {
    uint8_t o[15] = {READ | OUT_TEMP}, i[15];
    unsigned n = atomic_load_explicit(&in, memory_order_relaxed);
    port_imu(o, i, sizeof o);
    if (n - atomic_load_explicit(&out, memory_order_acquire) == WAITING) { lost++; return; }
    struct imu_sample *s = &ring[n % WAITING];
    s->when = when;
    for (int k = 0; k < 7; k++) s->raw[k] = (int16_t)(i[1 + 2 * k] | i[2 + 2 * k] << 8);
    atomic_store_explicit(&in, n + 1, memory_order_release);
}

bool imu_next(struct imu_sample *s) {
    unsigned n = atomic_load_explicit(&out, memory_order_relaxed);
    if (n == atomic_load_explicit(&in, memory_order_acquire)) return false;
    *s = ring[n % WAITING];
    atomic_store_explicit(&out, n + 1, memory_order_release);
    return true;
}

unsigned imu_lost(void) {
    return lost;
}

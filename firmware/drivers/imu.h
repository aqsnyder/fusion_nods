/* The motion sensor, ST LSM6DSV16X. It calls for every sample, and the interrupt reads it at once. */
#ifndef IMU_H
#define IMU_H

#include <stdbool.h>
#include <stdint.h>

struct imu_sample {
    uint32_t when;              /* us, port_now */
    int16_t raw[7];             /* temperature; rate about X, Y, Z; acceleration along them */
};
enum imu_mode { IMU_OFF, IMU_WATCHES, IMU_RUNS };       /* WATCHES: only the acceleration, 30 times a second, for a few microamperes */

#define IMU_RATE (0.035f / 57.29578f)           /* radians per second for a step at +-1000 degrees per second */
#define IMU_G (0.000244f)                       /* g for a step at +-8 g */
#define IMU_EVERY 1042                          /* us between two samples while it runs */
#define IMU_LATE 1500                           /* us by which a rate is older than its sample: its filters */

bool imu_start(enum imu_mode mode);             /* false: there is no such sensor */
bool imu_next(struct imu_sample *s);            /* the oldest sample that waits */
unsigned imu_lost(void);                        /* samples for which nobody had room */

#endif

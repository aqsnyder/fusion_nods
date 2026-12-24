/* What the firmware asks of the hardware. port/stm32g474 answers it on board A, sim/ on a computer. Everything else in here is plain C
 * and runs the same on both. */
#ifndef PORT_H
#define PORT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum port_out { PWR_EN, POD_L_PWR, POD_R_PWR, CORE_EN, CRESET_N, ILLUM_ARM, USB_SEL, PORT_OUTS };
enum port_in { KEY_FRONT, KEY_REAR, KEY_LOWER, SYS_PG, CDONE, ON_USB, PORT_INS };       /* a pressed key is true */
enum port_volts { BATTERY, LIGHT_TEMP };
enum port_bus { BUS_IDLE, BUS_BUSY, BUS_DONE, BUS_FAILED };

uint32_t port_now(void);                                /* microseconds since the start; begins anew after 71 minutes */
void port_set(enum port_out pin, bool on);
bool port_get(enum port_in pin);
float port_volts(enum port_volts what);                 /* at the connector, not behind the divider */
void port_level(int light, float share);                /* current of a light: 0 flood, 1 spot; 0.05 to 1 */

/* The FPGA's SPI, 32 bits at a time. Reading goes at half the speed */
void port_fpga_begin(bool reads);
uint32_t port_fpga_word(uint32_t out);
void port_fpga_end(void);

/* The motion sensor's SPI. Called by the interrupt as well, once it runs */
void port_imu(const uint8_t *out, uint8_t *in, size_t n);

/* The serial line that goes through the FPGA to the thermal core, 921,600 baud */
void port_serial_put(const uint8_t *bytes, size_t n);
int port_serial_get(void);                              /* -1: nothing has come */

/* The two data lines of the battery socket, I2C: write up to eight bytes, which are copied, then read. Only one at a time, and it goes on
 * whenever its state is asked */
void port_bus(uint8_t device, const uint8_t *out, size_t n_out, uint8_t *in, size_t n_in);
enum port_bus port_bus_state(void);

/* Flash that isn't code: what this one goggle is like, and what its wearer has set. Pages of 2 KB, written in pieces of 8 bytes */
enum { PORT_PAGE = 2048, PORT_KEEP_PAGES = 2 };
const uint8_t *port_calibration(size_t *size);
const uint8_t *port_keep(void);
void port_keep_erase(int page);
void port_keep_write(size_t at, const uint8_t eight[8]);
bool port_keep_busy(void);

void port_alive(void);                                  /* or else the watchdog starts everything anew after half a second */
void port_rest(uint32_t (*most)(void));                 /* until an interrupt comes, or for so many microseconds. Asked while interrupts wait */
void port_sleep(void);                                  /* until a key is touched or the motion sensor calls */
void port_say(const char *text);                        /* for the bench, read out over the debug lines */

/* What the interrupts call, with the time at which the line rose */
void imu_calls(uint32_t when);
void picture_calls(uint32_t when);

#endif

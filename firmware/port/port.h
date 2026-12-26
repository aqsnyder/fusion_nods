/* What the firmware asks of the hardware. port/stm32g474 answers it on board A, sim/ on a computer. Everything else in here is plain C
 * and runs the same on both. */
#ifndef PORT_H
#define PORT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* The board that a program is built for. The loader refuses an update for another one. As soon as an old program can't run any more on a new board
 * A, that one gets another number */
enum { BENCH = 0, BOARD_A = 1 };                        /* BENCH: a bought board with the same chip, wired to the FPGA's development kit (docs/bench.md) */
#ifndef BOARD                                           /* build.py names it */
#define BOARD BOARD_A
#endif

enum port_out { PWR_EN, POD_L_PWR, POD_R_PWR, CORE_EN, CRESET_N, ILLUM_ARM, USB_SEL, PORT_OUTS };
enum port_in { KEY_FRONT, KEY_REAR, KEY_LOWER, SYS_PG, CDONE, ON_USB, PORT_INS };       /* a pressed key is true */
enum port_volts { BATTERY, LIGHT_TEMP, SOCKET };        /* SOCKET: what stands at the USB-C socket */
/* The chip's own supply. It measures by it, its pulses are as high, and the lights' thermistor hangs on it. On board A it stands a little higher than
 * its name, for the thermal core (hw/main-board/README.md) */
#define RAIL (BOARD == BENCH ? 3.3f : 3.398f)
enum port_bus { BUS_IDLE, BUS_BUSY, BUS_DONE, BUS_FAILED };

uint32_t port_now(void);                                /* microseconds since the start; begins anew after 71 minutes */
void port_set(enum port_out pin, bool on);
bool port_get(enum port_in pin);
float port_volts(enum port_volts what);                 /* at the connector, not behind the divider */
void port_level(int light, float share);                /* current of a light: 0 flood, 1 spot; 0.05 to 1 */

/* The FPGA's SPI, 32 bits at a time. Reading goes at half the speed, and through its first design to its flash at a quarter */
enum port_pace { WRITES, READS, PASSES };
void port_fpga_begin(enum port_pace pace);
uint32_t port_fpga_word(uint32_t out);
void port_fpga_end(void);

/* The motion sensor's SPI. Called by the interrupt as well, once it runs */
void port_imu(const uint8_t *out, uint8_t *in, size_t n);

/* The serial line that goes through the FPGA to the thermal core, 921,600 baud */
void port_serial_put(const uint8_t *bytes, size_t n);
int port_serial_get(void);                              /* -1: nothing has come */

/* The two data lines of the battery socket, I2C: write up to eight bytes, which are copied, then read up to 255, or none. Only one at a
 * time, and it goes on whenever its state is asked. 100 kHz for the pack, 400 kHz for the adapter that brings an update */
void port_bus(uint8_t device, const uint8_t *out, size_t n_out, uint8_t *in, size_t n_in);
enum port_bus port_bus_state(void);
void port_bus_fast(void);

/* The chip's own flash behind the loader: the program twice, each with what this one goggle is like, and what its wearer has set. Pages of 2 KB,
 * written in pieces of 8 bytes. Only one at a time. What lies in the same half of the flash can't be read meanwhile */
enum port_area { AREA_KEEP, AREA_PLACE_A, AREA_PLACE_B, AREA_CALIBRATION_A, AREA_CALIBRATION_B, PORT_AREAS };
enum { PORT_PAGE = 2048, PORT_KEEP_PAGES = 2, PORT_HEAD = 4096 };               /* the program lies behind its place's label, see place.h */
const uint8_t *port_area(enum port_area area, size_t *size);
void port_erase(enum port_area area, int page);
void port_write(enum port_area area, size_t at, const uint8_t eight[8]);
bool port_flash_busy(void);

/* Which of the two places this program runs from, 0 or 1. And the whole chip begins anew: with the loader, or, which only that one asks for,
 * straight with the program of a place */
int port_place(void);
enum { LOADER = -1 };
void port_restart(int place) __attribute__((noreturn));

void port_alive(void);                                  /* or else the watchdog starts everything anew after half a second */
void port_rest(uint32_t (*most)(void));                 /* until an interrupt comes, or for so many microseconds. Asked while interrupts wait */
void port_sleep(bool (*quiet)(void));                   /* until a key goes down or up or the motion sensor calls. Asked while interrupts wait */
void port_say(const char *text);                        /* for the bench, read out over the debug lines */

/* What the interrupts call, with the time at which the line rose */
void imu_calls(uint32_t when);
void picture_calls(uint32_t when);

#endif

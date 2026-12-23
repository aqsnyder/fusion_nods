#include "goggle.h"

#include <math.h>

#include "battery.h"
#include "cameras.h"
#include "core.h"
#include "fpga.h"
#include "imu.h"
#include "keep.h"
#include "keys.h"
#include "lamps.h"
#include "light.h"
#include "menu.h"
#include "motion.h"
#include "picture.h"
#include "port.h"
#include "screen.h"
#include "screens.h"
#include "shifts.h"
#include "signs.h"
#include "tables.h"
#include "unit.h"
#include "view.h"

/* us */
enum { MS = 1000, SECOND = 1000 * MS, SUPPLY_AT_MOST = 500 * MS, CONFIGURE_AT_MOST = 1500 * MS, STOP_AT_MOST = 2000 * MS, FALL = 200 * MS,
       BACK_AFTER = 125 * MS, GOOD_AFTER = 10 * SECOND, STOWED = 300 * SECOND, WARM_AT_MOST = 170 * SECOND };
#define LEFT_ALONE 600.0f                       /* seconds */
#define SLOW 1200.0f                            /* seconds in which the pods follow the housing's temperature */

static enum goggle_phase phase;
static uint32_t since, second, hung, on_since[3];       /* when this phase began; the last full second; it was flipped up; left, right and heat were last there */
static bool on;                                 /* the wearer wants it on */
static bool dozes;                              /* it is off only because it was flipped up for a while: the motion sensor watches */
static bool away, lit, half, senses;            /* flipped up; the screens were started; tables half loaded; the motion sensor answers */
static enum { STEADY, FILLS } change;           /* between day and night */
static bool night;
static int failures;
static float pods;                              /* degrees C, about, at the screens */

enum goggle_phase goggle_phase(void) { return phase; }

static void go(enum goggle_phase p) {
    phase = p;
    since = port_now();
}

static void fail(const char *what) {
    failures += failures < 6;
    port_say(what);
    go(GOGGLE_STOPS);
}

static void switch_off(const char *why) {
    port_say(why);
    on = false;
    keep.on = false;
    go(GOGGLE_STOPS);
}

void goggle_start(void) {
    go(GOGGLE_OFF);
    if (!unit_open()) {
        port_say("no calibration");             /* nothing that it could show */
        return;
    }
    keep_open();
    on = keep.on;
    night = keep.night;
    imu_start(IMU_OFF);
}

static void off(void) {
    if (dozes) {
        motion_doze();
        if (!motion_flipped_up()) dozes = false;
    }
    struct key_event e = keys_poll();
    if (e.press == LONG && e.keys == (FRONT | REAR)) {
        if (dozes) motion_is_down();
        dozes = false;
        on = true;
    }
    if (on && !dozes) {
        if (port_now() - since < (uint32_t)BACK_AFTER << failures && failures) return;
        port_say("on");
        port_set(PWR_EN, true);
        senses = imu_start(IMU_RUNS);
        motion_start(keep.zero);
        go(GOGGLE_SUPPLY);
    } else if (keep_done() && keys_quiet()) port_sleep();
}

static void configures(void) {
    struct fpga_status s;
    uint32_t t = port_now() - since;
    if (port_get(CDONE) && t > 5 * MS) {
        fpga_look(&s);
        if (s.name == FPGA_NAME) {
            fpga_forget();
            tables_begin(TABLES_COMMON);
            half = false;
            go(GOGGLE_LOADS);
            return;
        }
    }
    if (t > CONFIGURE_AT_MOST) fail("the FPGA doesn't start");
}

static void by_night(bool n) {
    fpga_change(FPGA_CTRL, CTRL_HALF | CTRL_CALM, n ? CTRL_HALF | CTRL_CALM : 0);
}

static void loads(void) {
    if (!tables_go_on()) return;
    tables_registers();
    if (!half) {
        half = true;
        tables_begin(night ? TABLES_NIGHT : TABLES_DAY);
        return;
    }
    by_night(night);
    signs_start();
    view_start();
    shifts_start();
    menu_start();
    picture_start();
    fpga_change(FPGA_CTRL, 0, CTRL_RUN);
    cameras_start(night);
    core_start();
    lit = away = false;
    change = STEADY;
    pods = motion_celsius();
    second = port_now();
    for (int i = 0; i < 3; i++) on_since[i] = second;
    keep.on = true;
    go(GOGGLE_RUNS);
}

/* The pods warm up and cool down slowly with the housing, in which the motion sensor lies. The screens may run only between two temperatures.
 * When it is too cold they wait, but no longer than three minutes; when it gets too hot they are dimmed step by step */
static void every_second(void) {
    pods += (motion_celsius() + unit->warmer - pods) / SLOW;
    float over = pods - (unit->screen_range[1] - 10);
    menu_most_bright(over <= 0 ? SCREEN_LEVELS - 1 : (int)fmaxf(0, SCREEN_LEVELS - 1 - ceilf(over / 1.5f)));
    if (!motion_lives()) senses = imu_start(IMU_RUNS);
    motion_new_zero(keep.zero);
}

static unsigned faults(void) {
    enum { CAMERA = 2 * SECOND, CORE = 9 * SECOND };
    uint32_t now = port_now();
    if (cameras_run() & 1 || change != STEADY) on_since[0] = now;
    if (cameras_run() & 2 || change != STEADY) on_since[1] = now;
    if (core_runs()) on_since[2] = now;
    return (now - on_since[0] > CAMERA ? FAULT_LEFT : 0) | (now - on_since[1] > CAMERA ? FAULT_RIGHT : 0) |
           (now - on_since[2] > CORE ? FAULT_HEAT : 0) | (senses && motion_lives() ? 0 : FAULT_MOTION) | (pods > unit->screen_range[1] ? FAULT_HOT : 0);
}

static void mind(void) {
    uint32_t t = port_now() - since;
    if (!port_get(SYS_PG)) { fail("a supply is gone"); return; }
    if (t > 100 * MS && !picture_lives()) { fail("the FPGA is gone"); return; }
    if (t > GOOD_AFTER) failures = 0;
    if (!lit && (pods >= unit->screen_range[0] || t > WARM_AT_MOST)) {
        screens_start();
        lit = true;
    }
    if (port_now() - second > SECOND) {
        second += SECOND;
        every_second();
    }
    if (change == STEADY && light_should_change()) {
        night = !night;
        cameras_change(night);
        tables_begin(night ? TABLES_NIGHT : TABLES_DAY);
        change = FILLS;
    } else if (change == FILLS && tables_go_on() && picture_fresh()) {           /* now none of the screens begins a picture */
        tables_registers();
        by_night(night);
        cameras_go();
        keep.night = night;
        change = STEADY;
    }
    if (motion_flipped_up() && !away) hung = port_now();
    away = motion_flipped_up();
    menu_hidden(away);
    menu_faults(faults());
    if (away && port_now() - hung > STOWED) {
        port_say("stowed");
        dozes = true;
        go(GOGGLE_STOPS);
    } else if (motion_lies() > LEFT_ALONE && !port_get(ON_USB)) switch_off("left alone");
    else if (battery.empty) switch_off("battery empty");
}

static void hands(void) {
    struct key_event e = keys_poll();
    if (away && e.press != NO_PRESS && e.keys != (FRONT | REAR)) {              /* whoever presses a key looks at it, whatever the angle */
        motion_is_down();
        return;
    }
    if (menu_key(e)) switch_off("off");
}

static void runs(void) {
    static void (*const jobs[])(void) = {hands, mind, cameras_poll, screens_poll, core_poll, lamps_poll, menu_poll, signs_poll, view_poll, battery_poll, keep_poll};
    static unsigned next;
    if (next >= sizeof jobs / sizeof *jobs) next = 0;
    jobs[next++]();
}

static void stops(void) {
    uint32_t t = port_now() - since;
    lamps_set(0, 0);
    lamps_poll();
    screens_poll();
    core_poll();
    bool screens = screens_stop(), cameras = cameras_stop(), core = core_stop();
    if (!(screens && cameras && core) && t < STOP_AT_MOST) return;
    static const enum port_out all[] = {ILLUM_ARM, POD_L_PWR, POD_R_PWR, CORE_EN, PWR_EN};             /* even if the FPGA hasn't done as told */
    for (unsigned i = 0; i < sizeof all / sizeof *all; i++) port_set(all[i], false);
    imu_start(dozes ? IMU_WATCHES : IMU_OFF);
    go(GOGGLE_FALLS);
}

void goggle_poll(void) {
    port_alive();
    if (!unit) {
        port_sleep();
        return;
    }
    if (phase > GOGGLE_OFF && phase < GOGGLE_STOPS) motion_poll();
    uint32_t t = port_now() - since;
    switch (phase) {
    case GOGGLE_OFF:
        off();
        break;
    case GOGGLE_SUPPLY:
        if (port_get(SYS_PG)) go(GOGGLE_CONFIGURES);
        else if (t > SUPPLY_AT_MOST) fail("the supplies don't come up");
        break;
    case GOGGLE_CONFIGURES:
        configures();
        break;
    case GOGGLE_LOADS:
        loads();
        break;
    case GOGGLE_RUNS:
        picture_poll();
        runs();
        break;
    case GOGGLE_STOPS:
        stops();
        break;
    case GOGGLE_FALLS:
        if (t > FALL) go(GOGGLE_OFF);
        break;
    }
}

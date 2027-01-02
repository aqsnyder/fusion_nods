#include "goggle.h"

#include <math.h>

#include "battery.h"
#include "cameras.h"
#include "core.h"
#include "fpga.h"
#include "gauge.h"
#include "imu.h"
#include "keep.h"
#include "keys.h"
#include "lamps.h"
#include "light.h"
#include "menu.h"
#include "motion.h"
#include "picture.h"
#include "place.h"
#include "port.h"
#include "screen.h"
#include "screens.h"
#include "shifts.h"
#include "signs.h"
#include "tables.h"
#include "unit.h"
#include "view.h"

/* us */
enum { MS = 1000, SECOND = 1000 * MS, SUPPLY_AT_MOST = 500 * MS, SETTLE = 6 * MS, CONFIGURE_AT_MOST = 1500 * MS, STOP_AT_MOST = 2000 * MS, FALL = 200 * MS,
       BACK_AFTER = 125 * MS, GOOD_AFTER = 10 * SECOND, STOWED = 300 * SECOND, REST = 250, IMU_BOOTS = 12 * MS, TELLS_DAMP = 60 * SECOND };
enum { CALM = 180 };                            /* seconds: then the main board is as warm as it gets, and a light's warmth is gone from its thermistor */
enum { EYES = BOARD == BENCH ? 1 : 3 };         /* that a new version has to give a picture: the bench begins with the left one */
#define LEFT_ALONE 600.0f                       /* seconds */
#define SLOW 1200.0f                            /* seconds in which the pods follow the housing's temperature */
#define WARMS (BOARD == BENCH ? 0.0f : 10.0f)   /* about: degrees by which the main board gets warmer than the housing in its first minutes */
#define SUN 5.0f                                /* about: degrees by which the pods may be warmer by day than this program thinks without the thermometers in them, from the sun and bright pictures */
#define COOKS 6.0f                              /* degrees between the words TOO HOT and the end */
#define DAMP 10.0f                              /* percent of relative humidity in a pod. Behind a fresh bag of drying agent it has less than 1, and its sensor is right within 2 as a rule */
#define SHOWS 10.0f                             /* seconds of picture after switching on by the keys, even if the goggle hangs up */

static enum phase { IS_OFF, SUPPLY, SETTLES, CONFIGURES, LOADS, RUNS, STOPS, FALLS } phase;
static uint32_t since, second, hung, on_since[3];       /* when this phase began; the last full second; it was flipped up; left, right and heat were last there */
static bool on;                                 /* the wearer wants it on */
static bool dozes;                              /* it is off only because it was flipped up for a while: the motion sensor watches */
static bool pressed;                            /* it was switched on by the keys, and not by itself */
static bool away, half;                         /* flipped up; tables half loaded */
static bool asked;                              /* the FPGA's first design was told to load the big one */
static uint32_t loading;                        /* it was still at it then */
static uint32_t fed;                            /* the last of the main supplies had come then, and the screens' and cameras' began to rise */
static bool lost;                               /* something went wrong, and the FPGA is held in reset until its supplies are gone */
static bool proven;                             /* this program has given the EYES a picture for a while, now or before. Until then it is on trial (place.h) */
static enum { STEADY, SLEEPS, FILLS, FILLED } change;   /* between day and night: the cameras do, and then the tables are filled */
static bool night;
static int failures;
static bool booted;                             /* the motion sensor takes orders */
static float pods;                              /* degrees C at the screens, by the thermometers beside them, or else about */
static bool measured;                           /* by those thermometers */
static float above;                             /* by how much the motion sensor shows more than the housing has, once the main board is warm */
static bool guessed;                            /* that is only what a new goggle begins with */
static uint32_t scene_at, heat_at;              /* somebody last looked at the cameras' pictures then, and at the heat */
static int calm;                                /* seconds since the start or since the last light, CALM at most */
static int gives;                               /* the brightest that a nearly empty battery still lets them be. It only gets less until the goggle is switched off */

static void go(enum phase p) {
    phase = p;
    since = port_now();
}

/* Without the FPGA nothing can be stopped in order. It is held in reset, so that it doesn't begin anew in the middle of all this. Then it pulls all of
 * its lines up a little. The cameras' and the screens' boards pull theirs down harder, and the lights need ILLUM_ARM as well */
static void fail(const char *what) {
    failures += failures < 6;
    port_say(what);
    port_set(CRESET_N, false);
    port_set(USB_SEL, false);                   /* from here on nobody looks at what stands in the socket */
    lost = true;
    go(STOPS);
}

static void learn(void) {                       /* what the motion sensor is wrong by */
    motion_zero(keep.zero);
    keep.above = (int8_t)lrintf(above);
}

static void stop(const char *why) {
    port_say(why);
    learn();
    go(STOPS);
}

static void switch_off(const char *why) {
    on = false;
    keep.on = false;
    stop(why);
}

void goggle_start(void) {
    go(IS_OFF);
    proven = !place_label(port_place()) || place_marked(port_place(), MARK_PROVEN);              /* without a label it comes from a debugger */
    if (!unit_open()) {
        port_say("no calibration");             /* nothing that it could show */
        return;
    }
    keep_open();
    on = keep.on;
    night = keep.night;
    above = keep.above;
    guessed = keep.above == (int)WARMS;
}

/* What it has to do takes less than a third of the processor's time. Asked while interrupts wait, so that none is missed */
static uint32_t rest(void) {
    uint32_t left = phase == RUNS || phase == STOPS ? picture_waits() : REST;
    return left < REST ? left : REST;
}

static void off(void) {
    if (!booted) {                              /* it needs 10 ms after its supply has come, and this chip's own clock may be 3 % fast */
        if (port_now() - since < IMU_BOOTS) {
            port_rest(rest);
            return;
        }
        imu_start(IMU_OFF);
        booted = true;
    }
    if (dozes) {
        motion_doze();
        if (!motion_flipped_up()) dozes = false;
    }
    struct key_event e = keys_poll();
    if (e.press != NO_PRESS && place_on_adapter()) port_restart(LOADER);        /* put there so quickly that the chip hasn't noticed */
    if (e.press == LONG && e.keys == (FRONT | REAR)) {
        dozes = false;
        on = pressed = true;
    }
    if (on && !dozes) {
        if (port_now() - since < (uint32_t)BACK_AFTER << failures && failures) return;
        port_say("on");
        lost = false;
        port_set(CRESET_N, false);
        port_set(CORE_EN, true);                /* before the FPGA has its supplies: until that is loaded it pulls the core's lines up, and board A holds the core in reset */
        screens_feed();
        port_set(PWR_EN, true);
        imu_start(IMU_RUNS);
        motion_start(keep.zero);
        if (pressed) motion_is_down(SHOWS);
        pressed = false;
        go(SUPPLY);
    } else if (keep_done() && keys_quiet() && port_bus_state() != BUS_BUSY) port_sleep(keys_quiet);      /* else the battery's clock line would stay low all the while */
    else port_rest(rest);
}

static void configures(void) {
    struct fpga_status s;
    uint32_t now = port_now();
    if (!port_get(CDONE)) loading = now;
    else if (now - loading > MS) {              /* Efinix wants 25 us from there until it is spoken to */
        fpga_look(&s);
        if (s.name == FPGA_NAME) {
            fpga_forget();
            tables_begin(TABLES_COMMON);
            half = false;
            go(LOADS);
            return;
        }
        if (s.name == FPGA_FIRST && !asked) {   /* then CDONE falls, and rises again with the big design */
            const struct label *l = place_label(port_place());
            if (l && l->slot) fpga_load((int)l->slot);
            asked = true;
        }
    }
    if (now - since > CONFIGURE_AT_MOST) fail("the FPGA doesn't start");
}

static void by_night(bool n) {
    fpga_change(FPGA_CTRL, CTRL_HALF | CTRL_CALM, n ? CTRL_HALF | CTRL_CALM : 0);
}

/* The thermistor beside the flood light is right within two degrees and sits in the housing's metal. But a light warms it too. Then the motion sensor has to
 * tell. Its thermometer may be 15 degrees off, always by the same (ST's data sheet, table 6), and it lies on the main board, which gets warmer than the
 * housing. So as long as nothing disturbs the thermistor, the other one is put right by it. cold: what the main board may still lack of its warmth */
static float housing(float cold) {
    float here = motion_celsius(), there = lamps_celsius();
    if (there < -299) return here - above + cold;
    if (calm == CALM) above = fmaxf(WARMS - 20, fminf(WARMS + 25, here - there));
    return fminf(there, here - above + cold);   /* the metal beside a light is never colder than the rest */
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
    core_start();
    fpga_change(FPGA_CTRL, 0, CTRL_RUN);
    cameras_start(night);
    screens_start(fed);
    away = false;
    change = STEADY;
    calm = 0;
    pods = housing(WARMS);
    measured = false;
    gives = SCREEN_LEVELS - 1;
    second = port_now();
    for (int i = 0; i < 3; i++) on_since[i] = second;
    scene_at = heat_at = second;
    keep.on = true;
    go(RUNS);
}

/* From here on it is too hot for the screens */
static float pods_most(void) {
    return unit->screen_most - (night || measured ? 0 : SUN);
}

/* A thermometer sits beside each screen, on board D, and there that is within a degree of the screen (hw/display-board/README.md, "Heat"). If none answers, this reckons:
 * the pods warm up and cool down slowly with the housing. When it gets too hot for the screens they are dimmed
 * step by step. In the cold they start at once: three minutes of waiting would make them less than a degree warmer */
static void every_second(void) {
    float thought = housing(0);
    calm = lamps_lit() ? 0 : calm < CALM ? calm + 1 : CALM;
    if (guessed && calm == CALM) {
        pods += housing(0) - thought;           /* what it had wrong of the housing, it has had wrong of the pods since the start */
        guessed = false;
    }
    pods += (housing(0) + unit->warmer - pods) / SLOW;     /* a cold main board makes too little of it at first. In so short a time that is nothing */
    float there = screens_celsius();
    measured = !isnan(there);
    if (measured) pods = there;
    float over = pods - (unit->screen_most - 10);
    int stands = over <= 0 ? SCREEN_LEVELS - 1 : (int)fmaxf(0, SCREEN_LEVELS - 1 - ceilf(over / 1.5f));
    while (gives > 0 && battery_spare(gives, true) < 0) gives--;
    menu_most_bright(stands < gives ? stands : gives);
    if (!motion_lives()) imu_start(IMU_RUNS);
    if (motion_lay()) learn();                  /* it changes all the time, and the flash wears out */
}

static unsigned faults(void) {
    enum { CAMERA = 2 * SECOND, CORE = 9 * SECOND };
    uint32_t now = port_now();
    bool sleep = cameras_rests() || change != STEADY;
    if (cameras_see() & 1 || sleep) on_since[0] = now;
    if (cameras_see() & 2 || sleep) on_since[1] = now;
    if (core_runs() || core_rests()) on_since[2] = now;
    return (now - on_since[0] > CAMERA ? FAULT_LEFT : 0) | (now - on_since[1] > CAMERA ? FAULT_RIGHT : 0) |
           (now - on_since[2] > CORE ? FAULT_HEAT : 0) | (core_in_step() ? 0 : FAULT_SYNC) | (core_whole() ? 0 : FAULT_ROWS) |
           (motion_lives() ? 0 : FAULT_MOTION) | (pods > pods_most() ? FAULT_HOT : 0) |
           (keys_stuck() && keys_stuck() != (FRONT | REAR | LOWER) ? FAULT_KEY : 0) |
           (now - since < TELLS_DAMP && screens_damp() > DAMP ? FAULT_DAMP : 0);              /* the bag can't be changed outside, so it is said once. And cool air tells best */
}

/* What nobody looks at may sleep, and the battery lasts longer: by 1.6 W without the cameras, by 1.3 W without the thermal core (docs/power.md). The cameras are back before
 * an eye has found the picture, so they sleep after a few seconds. The core needs some seconds to come back, and its first pictures want a few flat fields. So that one
 * waits for a minute. What has begun to sleep goes on until somebody looks: port_now() begins anew every 71 minutes */
static void saves(void) {
    enum { SCENE_AFTER = 5 * SECOND, HEAT_AFTER = 60 * SECOND };
    uint32_t now = port_now();
    if (menu_shows_scene()) {
        scene_at = now;
        cameras_rest(false);
    } else if (now - scene_at > SCENE_AFTER) cameras_rest(true);
    if (menu_shows_heat()) {
        heat_at = now;
        core_rest(false);
    } else if (now - heat_at > HEAT_AFTER) core_rest(true);
}

static void mind(void) {
    uint32_t t = port_now() - since;
    if (!port_get(SYS_PG)) { fail("a supply is gone"); return; }
    if (t > 100 * MS && !picture_lives()) { fail("the FPGA is gone"); return; }
    if (t > GOOD_AFTER) {
        failures = 0;
        if (!proven && (cameras_see() & screens_run() & EYES) == EYES) {        /* writing it holds up everything for a tenth of a millisecond */
            place_mark(port_place(), MARK_PROVEN);
            proven = true;
        }
    }
    if (port_now() - second > SECOND) {
        second += SECOND;
        every_second();
    }
    if (change == STEADY && light_should_change()) {
        night = !night;
        cameras_change(night);
        change = SLEEPS;
    } else if (change == SLEEPS && cameras_asleep()) {
        tables_begin(night ? TABLES_NIGHT : TABLES_DAY);
        change = FILLS;
    } else if (change == FILLS && tables_go_on()) change = FILLED;
    if (motion_flipped_up() && !away) hung = port_now();
    away = motion_flipped_up();
    menu_hidden(away);
    saves();
    menu_faults(faults());
    if (away && port_now() - hung > STOWED) {
        dozes = true;
        stop("stowed");
    } else if (motion_lies() > LEFT_ALONE && !port_get(ON_USB)) switch_off("left alone");
    else if (battery.empty) switch_off("battery empty");
    else if (t > GOOD_AFTER && pods > pods_most() + COOKS) switch_off("too hot");             /* even its darkest picture keeps the goggle warm, and the parts in it bear 80 to 85 */
}

static void hands(void) {
    struct key_event e = keys_poll();
    if (away && e.press != NO_PRESS && e.keys != (FRONT | REAR)) {              /* whoever presses a key looks at it, whatever the angle */
        motion_is_down(INFINITY);
        return;
    }
    if (menu_key(e)) switch_off("off");
}

/* Now it is day or night for the FPGA too. The screens begin their pictures at other moments then, so it may only happen while none of them is about to */
static void turns(void) {
    tables_registers();
    by_night(night);
    cameras_go();
    keep.night = night;
    change = STEADY;
}

/* One of them after every look at the picture. The last four read the calibration. That lies beside the settings, and while a page of these is
 * erased, 22 ms, whoever reads there would hold up everything */
static void runs(void) {
    static void (*const jobs[])(void) = {hands, core_poll, menu_poll, lamps_poll, signs_poll, battery_poll, keep_poll, mind, cameras_poll, screens_poll, view_poll};
    enum { JOBS = sizeof jobs / sizeof *jobs, READERS = 4 };
    static unsigned next;
    bool reads = !port_flash_busy();
    if (change == FILLED && reads && picture_fresh()) {     /* a round of all jobs lasts longer than that moment, and would miss it now and then */
        turns();
        return;
    }
    if (next < JOBS - READERS || reads) jobs[next]();
    next = (next + 1) % JOBS;
    if (!next && change != FILLS) port_rest(rest);
}

static bool core_goes(void) {                   /* without the FPGA it can't be stopped in order. It keeps its supply until the FPGA loses its own */
    if (lost) return true;
    core_poll();
    return core_stop();
}

static void stops(void) {
    uint32_t t = port_now() - since;
    lamps_set(0, 0);
    lamps_poll();
    if (port_flash_busy()) return;
    screens_poll();
    bool screens = screens_stop(), cameras = cameras_stop(), core = core_goes();
    if (!(screens && cameras && core) && t < STOP_AT_MOST) return;
    /* Even if the FPGA hasn't done as told. It lets go of the LPDDR4 before the supplies fall */
    static const enum port_out all[] = {ILLUM_ARM, POD_L_PWR, POD_R_PWR, USB_SEL, CORE_EN, CRESET_N, PWR_EN};
    for (unsigned i = 0; i < sizeof all / sizeof *all; i++) port_set(all[i], false);
    imu_start(dozes ? IMU_WATCHES : IMU_OFF);
    go(FALLS);
}

/* A new program that can't get the goggle going doesn't try for ever. The loader starts it a few times more, and then the one before it */
static void give_up(void) {
    keep.on = on;
    if (keep_done()) port_restart(LOADER);
}

void goggle_poll(void) {
    port_alive();
    if (!unit) {
        port_sleep(keys_quiet);
        return;
    }
    if (phase > IS_OFF && phase < FALLS) motion_poll();
    if (phase > IS_OFF && phase < RUNS) gauge_poll();       /* so that its hours stand there with the first picture. Later battery_poll() asks it */
    if (phase > SUPPLY && phase < RUNS && !port_get(SYS_PG)) fail("a supply is gone");      /* or else the FPGA would begin anew together with it */
    uint32_t t = port_now() - since;
    switch (phase) {
    case IS_OFF:
        off();
        break;
    case SUPPLY:
        asked = false;
        if (port_get(SYS_PG)) {
            fed = port_now();
            go(SETTLES);
        } else if (t > SUPPLY_AT_MOST) fail("the supplies don't come up");
        port_rest(rest);
        break;
    case SETTLES:                               /* Efinix wants 4.5 ms from its last supply to its loading, and that begins by itself */
        if (t > SETTLE) {
            port_set(CRESET_N, true);
            loading = port_now();
            go(CONFIGURES);
        }
        port_rest(rest);
        break;
    case CONFIGURES:
        configures();
        port_rest(rest);
        break;
    case LOADS:
        loads();
        break;
    case RUNS:
        picture_poll();
        runs();
        break;
    case STOPS:
        picture_poll();                         /* the cameras still send for a moment */
        stops();
        port_rest(rest);
        break;
    case FALLS:
        if (t > FALL) {
            if (failures && !proven) give_up();
            else go(IS_OFF);
        }
        port_rest(rest);
        break;
    }
}

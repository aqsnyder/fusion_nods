#include "menu.h"

#include <stdint.h>
#include <string.h>

#include "battery.h"
#include "core.h"
#include "keep.h"
#include "lamps.h"
#include "port.h"
#include "screen.h"
#include "screens.h"
#include "signs.h"
#include "view.h"

enum { MS = 1000, CLOSES = 10000 * MS, TELLS = 2000 * MS, MOST_TRIM = 80 };     /* us; halves of a thermal pixel */
enum { AT_TIME = 66, AT_MODE = 170, AT_NEAR = 312, AT_LAMP = 468 };             /* columns, as in gateware/model/signs.py */
static const char *const mode_text[MODES] = {"HEAT", "HOT", "OUTLINE", "THERMAL", "NO HEAT"};
static const struct { float metres; const char *text; } nears[] = {{1, "1 m"}, {1.5f, "1.5 m"}, {2, "2 m"}, {3, "3 m"}, {5, "5 m"}};
static const struct { float share; const char *text; } powers[] = {{0.03f, "3 %"}, {0.1f, "10 %"}, {0.3f, "30 %"}, {1, "100 %"}};
static const struct { bool on[2]; const char *text; } lights[] = {{{true, false}, "FLOOD"}, {{false, true}, "SPOT"}, {{true, true}, "BOTH"}};
static const struct { unsigned fault; const char *text; } outs[] = {
    {FAULT_LEFT, "LEFT OUT"}, {FAULT_RIGHT, "RIGHT OUT"}, {FAULT_HEAT, "HEAT OUT"}, {FAULT_SYNC, "HEAT SYNC"}, {FAULT_ROWS, "HEAT ROWS"},
    {FAULT_MOTION, "MOTION"}, {FAULT_HOT, "TOO HOT"}, {FAULT_KEY, "KEY STUCK"}, {FAULT_DAMP, "DAMP"}};
#define COUNT(a) ((int)(sizeof(a) / sizeof *(a)))

static enum { CLOSED, LIGHT, POWER, ACROSS, UP_DOWN, FLAT, NEAR, ITEMS } item;  /* of the set-up line */
static bool aims, near, lit, hidden;
static uint32_t touched, brightened;
static bool tells;                              /* the brightness that was just chosen */
static unsigned faults;
static int most;

struct line {
    uint8_t battery;                            /* columns of its charge, and one more; 0: it isn't drawn */
    struct { int16_t at; char text[26]; } part[4];
};
static struct line drawn;

void menu_start(void) {
    aims = near = lit = hidden = tells = false;
    item = CLOSED;
    most = SCREEN_LEVELS - 1;
    faults = 0;
    memset(&drawn, 0xff, sizeof drawn);
}

void menu_hidden(bool h) { hidden = h; }
void menu_faults(unsigned f) { faults = f; }
void menu_most_bright(int level) { most = level; }
bool menu_aims(void) { return aims; }
static enum mode mode(void) { return aims ? MODE_OUTLINE : keep.mode; }
bool menu_shows_scene(void) { return mode() != MODE_ONLY_HEAT && !hidden; }
bool menu_shows_heat(void) { return mode() != MODE_NO_HEAT; }

static int within(int v, int least, int greatest) {
    return v < least ? least : v > greatest ? greatest : v;
}

static void change(int by) {
    switch (item) {
    case LIGHT:
        keep.lamp = (uint8_t)((keep.lamp + by + COUNT(lights)) % COUNT(lights));
        break;
    case POWER:
        keep.power = (uint8_t)within(keep.power + by, 0, COUNT(powers) - 1);
        break;
    case ACROSS:
    case UP_DOWN:
        keep.heat[item == UP_DOWN] = (int16_t)within(keep.heat[item == UP_DOWN] + by, -MOST_TRIM, MOST_TRIM);
        break;
    case FLAT:
        core_flat();
        break;
    case NEAR:
        keep.near = (uint8_t)within(keep.near + by, 0, COUNT(nears) - 1);
        break;
    default:
        break;
    }
}

bool menu_key(struct key_event e) {
    if (e.press == NO_PRESS) return false;
    touched = port_now();
    if (e.press == LONG) {
        if (e.keys == (FRONT | REAR)) return true;
        if (e.keys == REAR) lit = !lit;
        if (e.keys == LOWER) item = item ? CLOSED : LIGHT;
    } else if (e.press == DOWN && e.keys & LOWER) {
        keep.bright = (uint8_t)within(within(keep.bright, 0, most) + (e.keys & FRONT ? 1 : -1), 0, SCREEN_LEVELS - 1);
        brightened = port_now();
        tells = true;
    } else if (item != CLOSED) {
        if (e.press != SHORT) return false;
        if (e.keys == LOWER) item = item + 1 == ITEMS ? LIGHT : item + 1;
        if (e.keys == FRONT) change(-1);
        if (e.keys == REAR) change(1);
    } else if (e.press == DOWN) aims = !aims;
    else if (e.keys == REAR && !aims) keep.mode = (uint8_t)((keep.mode + 1) % MODES);
    else if (e.keys == LOWER) near = !near;
    return false;
}

static char *add(char *p, const char *text) {
    while (*text) *p++ = *text++;
    *p = 0;
    return p;
}

static char *add_number(char *p, int v) {
    if (v >= 10) p = add_number(p, v / 10);
    *p++ = (char)('0' + v % 10);
    *p = 0;
    return p;
}

static void add_time(char *p) {                 /* that the battery lasts, or how full it is */
    if (battery.usb) add(p, "USB");
    else if (battery.minutes >= 0) {
        p = add(add_number(p, battery.minutes / 60), ":");
        add_number(add_number(p, battery.minutes / 10 % 6), battery.minutes % 10);
    } else add(add_number(p, (int)(battery.share * 100 + 0.5f)), " %");
}

static void add_halves(char *p, int halves) {
    p = add(p, halves < 0 ? "-" : "+");
    halves = halves < 0 ? -halves : halves;
    add(add_number(p, halves / 2), halves & 1 ? ".5" : ".0");
}

static void add_item(char *p) {
    switch (item) {
    case LIGHT:
        add(add(p, "LIGHT: "), lights[keep.lamp].text);
        break;
    case POWER:
        add(add(p, "POWER: "), powers[keep.power].text);
        break;
    case ACROSS:
        add_halves(add(p, "HEAT ACROSS: "), keep.heat[0]);
        break;
    case UP_DOWN:
        add_halves(add(p, "HEAT DOWN: "), keep.heat[1]);
        break;
    case FLAT:
        add(p, core_flattens() ? "FLAT FIELD ..." : "FLAT FIELD NOW?");
        break;
    default:
        add(add(p, "NEAR: "), nears[keep.near].text);
        break;
    }
}

static void add_warning(char *p) {              /* one after the other, two seconds each, and what is set as near among them */
    int n = near, which;
    if (core_wakes() && mode() != MODE_NO_HEAT) {
        add(p, "HEAT WAKES");
        return;
    }
    for (int i = 0; i < COUNT(outs); i++) n += (faults & outs[i].fault) != 0;
    if (!n) return;
    which = (int)(port_now() >> 21) % n;
    for (int i = 0; i < COUNT(outs); i++)
        if (faults & outs[i].fault && which-- == 0) {
            add(p, outs[i].text);
            return;
        }
    add(add(p, "NEAR "), nears[keep.near].text);
}

static void compose(struct line *l) {
    unsigned ripe = keys_ripe();
    memset(l, 0, sizeof *l);
    l->part[0].at = AT_TIME;
    l->part[1].at = AT_MODE;
    l->part[2].at = AT_NEAR;
    l->part[3].at = AT_LAMP;
    if (lamps_lit()) add(l->part[3].text, "IR");
    if (!battery.low || port_now() >> 19 & 1) l->battery = (uint8_t)(1 + 37 * battery.share);           /* it blinks when it is time to go home */
    if (ripe == (FRONT | REAR)) add(l->part[0].text, "LET GO: OFF");
    else if (ripe == REAR) add(l->part[0].text, lit ? "LET GO: IR OFF" : "LET GO: IR ON");
    else if (ripe == LOWER) add(l->part[0].text, item ? "LET GO: DONE" : "LET GO: SET UP");
    else if (item) add_item(l->part[0].text);
    else {
        if (l->battery) add_time(l->part[0].text);
        if (tells) add_number(add(l->part[1].text, "BRIGHT "), within(keep.bright, 0, most) + 1);
        else add(l->part[1].text, aims ? "AIM" : mode_text[keep.mode]);
        if (!battery.hot) add_warning(l->part[2].text);
    }
    if (battery.hot && port_now() >> 19 & 1) add(l->part[2].text, "BATTERY HOT");          /* before all others, and while something is set, too */
}

void menu_poll(void) {
    if (item && port_now() - touched > CLOSES) item = CLOSED;
    if (tells && port_now() - brightened > TELLS) tells = false;
    if (keys_stuck() & FRONT) aims = false;     /* it counted when it went down, and nobody can take that back */
    enum mode m = mode();
    view_mode(m, core_flattens() && m != MODE_ONLY_HEAT);      /* a frozen picture of the heat wouldn't turn with the head */
    view_place(keep.heat, near ? nears[keep.near].metres : 0);
    view_dark(hidden);
    screens_bright(within(keep.bright, 0, most));
    core_may_freeze(!aims);
    float share = lit && menu_shows_scene() && screens_run() ? powers[keep.power].share : 0;    /* others see it, so not when the wearer sees nothing by it */
    lamps_set(lights[keep.lamp].on[0] ? share : 0, lights[keep.lamp].on[1] ? share : 0);

    struct line l;
    compose(&l);
    signs_show(true, item == ACROSS || item == UP_DOWN);
    if (!memcmp(&l, &drawn, sizeof l)) return;
    drawn = l;
    signs_clear();
    if (l.battery) signs_battery((float)(l.battery - 1) / 37);
    for (int i = 0; i < COUNT(drawn.part); i++) signs_text(drawn.part[i].at, drawn.part[i].text);
}

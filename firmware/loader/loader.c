#include "loader.h"

#include <string.h>

#include "crc.h"
#include "place.h"
#include "port.h"
#include "store.h"
#include "unit.h"
#include "wire.h"

static uint32_t piece[PIECE / 4];

/* ---- which program? ---- */

static bool may_start(int p) {
    return place_whole(p) && !place_marked(p, MARK_UNWANTED) && (place_marked(p, MARK_PROVEN) || place_tries(p) < TRIES);
}
static bool has_shown(int p) { return place_whole(p) && !place_marked(p, MARK_UNWANTED) && place_marked(p, MARK_PROVEN); }

static int newest(bool (*counts)(int)) {
    int best = -1;
    for (int p = 0; p < PLACES; p++)
        if (counts(p) && (best < 0 || (int32_t)(place_label(p)->number - place_label(best)->number) > 0)) best = p;
    return best;
}

static int starts(void) {                       /* one that has used up its tries is still better than none */
    int p = newest(may_start);
    return p >= 0 ? p : newest(place_whole);
}

static int stays(void) {                        /* while an update takes the other place */
    int p = newest(has_shown);
    return p >= 0 ? p : newest(place_whole);
}

/* ---- the chip's own flash ---- */

static void settle(void) {
    while (port_flash_busy()) port_alive();
}

static void erase(enum port_area area, uint32_t bytes) {
    for (uint32_t at = 0; at < bytes; at += PORT_PAGE) {
        port_erase(area, (int)(at / PORT_PAGE));
        settle();
        port_alive();
    }
}

static void write(enum port_area area, uint32_t at, const void *bytes, uint32_t n) {
    for (uint32_t i = 0; i < n; i += 8) {
        uint8_t eight[8];
        memset(eight, 0xff, sizeof eight);
        memcpy(eight, (const uint8_t *)bytes + i, n - i < 8 ? n - i : 8);
        port_write(area, at + i, eight);
        settle();
        port_alive();
    }
}

/* ---- an update ---- */

/* Takes over a part of it, a piece at a time. False: it was called off */
static bool fetch(enum what what, const struct order *o, uint32_t bytes, enum port_area area, uint32_t behind) {
    erase(area, behind + bytes);
    for (uint32_t at = 0; at < bytes; at += PIECE) {
        uint32_t n = bytes - at < PIECE ? bytes - at : PIECE;
        if (!wire_ask(what, o->number, at, piece, n)) return false;
        write(area, behind + at, piece, n);
    }
    return true;
}

/* The FPGA's design. It is only sent if none of the slots has it already. The one that belongs to the program that stays isn't touched */
static enum result design(const struct order *o, const struct label *is, const struct label *was, struct label *l) {
    bool same = is && is->slot && is->design == l->design && is->design_bytes == l->design_bytes;
    int other = is && is->slot ? 3 - (int)is->slot : 1;
    enum result r = store_opens();
    if (r != DONE) return r;
    if (same && store_check((int)is->slot, l->design_bytes) == l->design) {
        l->slot = is->slot;
        return DONE;
    }
    l->slot = (uint32_t)other;
    if (was->slot == l->slot && was->design == l->design && was->design_bytes == l->design_bytes && store_check(other, l->design_bytes) == l->design) return DONE;
    for (uint32_t at = 0; at < l->design_bytes; at += PIECE) {
        uint32_t n = l->design_bytes - at < PIECE ? l->design_bytes - at : PIECE;
        memset(piece, 0xff, sizeof piece);
        if (!wire_ask(DESIGN, o->number, at, piece, n)) return CALLED_OFF;
        if (!store_write(other, at, piece, n)) return STORE_FAILS;
    }
    return store_check(other, l->design_bytes) == l->design ? DONE : STORE_FAILS;
}

/* Whatever goes wrong, and wherever the plug is pulled: the other place is as it was before, with all that belongs to it */
static enum result update(const struct order *o) {
    int old = stays(), new = old < 0 ? 0 : 1 - old;
    const struct label *is = old < 0 ? NULL : place_label(old);
    const struct part *program = &o->program[new];
    struct label was = {0}, l = {.magic = LABEL, .number = is ? is->number + 1 : 1, .bytes = program->bytes, .check = program->check, .calibration = o->layout,
                                 .design = o->design.check, .design_bytes = o->design.bytes};
    enum port_area place = AREA_PLACE_A + new, calibration = AREA_CALIBRATION_A + new;
    size_t room, more_room;
    const uint8_t *there = port_area(place, &room) + PORT_HEAD, *here = port_area(calibration, &more_room);
    uint32_t takes_over = o->calibration.bytes ? 0 : old < 0 ? 0 : unit_fits(old, o->layout);
    if (place_label(new)) {
        was = *place_label(new);
        if ((int32_t)(was.number - l.number) >= 0) l.number = was.number + 1;
    }
    memcpy(l.name, o->name, sizeof l.name);
    if (o->board != BOARD) return OTHER_BOARD;
    if (!program->bytes || program->bytes > room - PORT_HEAD || o->calibration.bytes > more_room || o->design.bytes > SLOT) return TOO_LARGE;
    if (!o->calibration.bytes && !takes_over) return NO_CALIBRATION;
    if (!o->design.bytes && !is) return NO_DESIGN;

    erase(place, PORT_PAGE);                    /* from here on that place counts for nothing, until it has a label again */
    if (takes_over) {
        erase(calibration, takes_over);
        write(calibration, 0, port_area(AREA_CALIBRATION_A + old, &more_room), takes_over);
    } else {
        if (!fetch(CALIBRATION, o, o->calibration.bytes, calibration, 0)) return CALLED_OFF;
        if (crc32(here, o->calibration.bytes) != o->calibration.check) return WRONG_CALIBRATION;
    }
    if (!unit_fits(new, o->layout)) return WRONG_CALIBRATION;
    if (!fetch(new ? PROGRAM_B : PROGRAM_A, o, program->bytes, place, PORT_HEAD)) return CALLED_OFF;
    if (crc32(there, program->bytes) != program->check) return WRONG_PROGRAM;
    if (o->design.bytes) {                      /* last, because it takes minutes, and all the rest seconds */
        enum result r = design(o, is, &was, &l);
        store_closes();
        if (r != DONE) return r;
    } else {
        l.slot = is->slot;
        l.design = is->design;
        l.design_bytes = is->design_bytes;
    }
    l.own = crc32(&l, sizeof l - 4);
    write(place, 0, &l, sizeof l);
    return place_whole(new) ? DONE : WRONG_PROGRAM;
}

static enum result back(void) {
    int p = starts();
    if (p < 0 || !may_start(1 - p)) return ONLY_ONE;
    place_mark(p, MARK_UNWANTED);
    settle();
    return WENT_BACK;
}

/* ---- all of it ---- */

/* Nobody answers. Was it a battery, whose voltage had only come up half way when it was looked at? */
void wire_waits(void) {
    if (!place_on_adapter() && starts() >= 0) port_restart(LOADER);
}

static _Noreturn void talk(void) {
    struct state s = {.loader = LOADER_VERSION, .board = BOARD, .result = NOTHING_YET};
    struct order o;
    port_bus_fast();
    for (;;) {
        s.starts = starts();
        for (int p = 0; p < PLACES; p++) {
            s.marks[p] = 0;
            for (unsigned m = 0; m < MARKS; m++) s.marks[p] |= (uint32_t)place_marked(p, m) << m;
            memset(&s.label[p], 0, sizeof s.label[p]);
            if (place_whole(p)) s.label[p] = *place_label(p);
        }
        s.check = crc32(&s, sizeof s - 4);
        wire_state(&s);
        if (wire_ask(HELLO, 0, 0, &o, sizeof o) && o.what != WAIT && o.number != s.order) {
            s.order = o.number;
            s.result = o.what == UPDATE ? update(&o) : back();
        } else
            for (uint32_t from = port_now(); port_now() - from < 500000;) port_alive();
    }
}

_Noreturn void loader(void) {
    int p = starts();
    if (p >= 0 && !place_on_adapter()) {
        if (!place_marked(p, MARK_PROVEN) && place_tries(p) < TRIES) {
            place_mark(p, MARK_TRIED + place_tries(p));
            settle();
        }
        port_restart(p);
    }
    port_say(p < 0 ? "no program" : "the adapter is there");
    talk();
}

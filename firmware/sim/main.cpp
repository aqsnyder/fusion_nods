// What the goggle goes through on a computer. Every test is a process of its own, because the firmware has no way back to before its reset.
//
//     sim NAME CALIBRATION [key=value ...]
//
// Built with CHIP, it is not the firmware's source that runs, but the finished program on a simulated microcontroller (chip.hpp). The tests can
// only look at the few of its variables that are mirrored then.
//
// A start begins with the loader, which looks for a program and starts it. The tests of updates are in updates.hpp.
//
// It prints what it saw, one line "= name value" for each number that sim/run.py keeps, and ends with 1 if something wasn't as it should be.
#include <array>
#include <memory>

#include "adapter.hpp"
#include "fpga_model.hpp"
#include "titanium.hpp"
#ifdef RTL
#include "rtl.hpp"
#endif
#ifdef CHIP
#include "chip.hpp"
#endif

extern "C" {
#include "../app/battery.h"
#include "../app/cameras.h"
#include "../app/keep.h"
#include "../app/letters.h"
#include "../app/light.h"
#include "../app/core.h"
#include "../app/menu.h"
#include "../app/motion.h"
#include "../app/unit.h"
#include "../app/view.h"
#include "../drivers/boson.h"
#include "../drivers/place.h"
#include "../loader/loader.h"
const void *mode_table(int mode, size_t *bytes);        // access.c
}

static int wrong = 0;
static std::map<std::string, std::string> given;

static bool expect(bool right, const char *form, ...) {
  char text[300];
  va_list a;
  va_start(a, form);
  vsnprintf(text, sizeof text, form, a);
  va_end(a);
  printf("  %s %s\n", right ? "ok " : "NOT", text);
  wrong += !right;
  return right;
}
static void number(const char *name, double v) { printf("= %s %.6g\n", name, v); }

static std::vector<uint8_t> file(const std::string &name) {
  std::ifstream f(name, std::ios::binary);
  std::vector<uint8_t> b((std::istreambuf_iterator<char>(f)), {});
  if (b.empty()) { printf("NOT the file %s\n", name.c_str()); exit(2); }
  return b;
}

struct Setup : World {
  Titanium titanium{*this};
  Store &store = titanium.store;
  static constexpr size_t LITTLE = 40000;               // bytes of a design, so that nobody waits for it. Only one test takes the full size

  // One set of all that an update brings, as if it had stood there for a while: program, calibration, and the FPGA's design in a slot
  void puts(int place, uint32_t number, const std::vector<uint8_t> &program, const std::vector<uint8_t> &calibration, int slot, const std::vector<uint8_t> &design, bool proven = true) {
    uint8_t *at = &flash[AREAS[AREA_PLACE_A + place].at];
    struct label l = {LABEL, number, (uint32_t)program.size(), crc32(program.data(), program.size()), UNIT_LAYOUT, (uint32_t)slot, crc32(design.data(), design.size()), (uint32_t)design.size(), {}, 0};
    snprintf(l.name, sizeof l.name, "number %u", number);
    l.own = crc32(&l, sizeof l - 4);
    std::fill_n(at, AREAS[AREA_PLACE_A].pages * PORT_PAGE, 0xff);
    memcpy(at, &l, sizeof l);
    if (proven) std::fill_n(at + sizeof l + 8 * MARK_PROVEN, 8, 0);
    std::copy(program.begin(), program.end(), at + PORT_HEAD);
    std::copy(calibration.begin(), calibration.end(), &flash[AREAS[AREA_CALIBRATION_A + place].at]);
    std::copy(design.begin(), design.end(), &store.bytes[Store::SLOTS[slot]]);
  }
  Setup() {
    bought = given.count("bought");
    if (bought) rail = 3.3;
    bool bench = given.count("bench");                  // as it is put on a new board: one image, and no first design, so the FPGA loads the big one by itself
    auto first = bitstream(bench ? BIG_DESIGN : FIRST_DESIGN, LITTLE, 1), whole = bench ? file(given["bench"]) : std::vector<uint8_t>();
    std::copy(first.begin(), first.end(), store.bytes.begin());
#ifdef CHIP
    auto loader = file(given["loader"]);
    std::copy(loader.begin(), loader.end(), flash.begin());
    puts(0, 1, file(given["program_a"]), file(given["calibration"]), 1, bitstream(BIG_DESIGN, LITTLE, 2));
#else
    puts(0, 1, std::vector<uint8_t>(5000, 0x55), file(given["calibration"]), 1, bitstream(BIG_DESIGN, LITTLE, 2));
#endif
    std::copy(whole.begin(), whole.end(), flash.begin());
    if (given.count("keep")) { std::ifstream k(given["keep"], std::ios::binary); k.read((char *)keep.data(), (std::streamsize)keep.size()); }
    if (given.count("head")) {
      std::ifstream h(given["head"], std::ios::binary);
      std::vector<char> a((std::istreambuf_iterator<char>(h)), {});
      head.path.resize(a.size() / 12);
      memcpy(head.path.data(), a.data(), head.path.size() * 12);
    }
  }
#ifdef CHIP
  std::unique_ptr<Micro> micro;
  void start() {
    imu.supplied();
    if (!micro) {
      micro = std::make_unique<Micro>(*this, given["symbols"], given["loader_symbols"]);
      micro->watches = given.count("profile");
    }
    micro->supplied();
  }
  void to(double when) override {
    while (t < when) {
      micro->run(when);
      micro->listen();
    }
    micro->mirror("keep", ::keep);
    micro->mirror("battery", ::battery);
  }
  void watch() { longest = 0; micro->watch(); }         // the numbers about the processor's work are to begin here
  void interrupts() override {
    if (irq_waits) { irq_waits = false; micro->rises(10); }
    if (imu_waits) { imu_waits = false; micro->rises(11); }
  }
#else
  // Its supply comes up: first the loader, then the program that this one starts. -1: none, it stays there itself
  int loads() {
    int which = -1;
    for (int p = 0; p < PORT_OUTS; p++) port_set((enum port_out)p, p == CRESET_N);              // nobody holds the pins: the boards pull them down, and that one up
    blocks = true;
    polled = 0;
    bus_byte = 90;
    for (bool once_more = true; once_more;) {
      once_more = false;
      try { loader(); }
      catch (Restart &r) { which = r.place; once_more = which == LOADER; }
      catch (Enough &) {}
      stopped();
    }
    return which;
  }
  void start() {
    imu.supplied();
    place = loads();
    polled = 0;
    if (place >= 0) goggle_start();
    else expect(false, "the loader starts a program");
  }
  void watch() { longest = 0; }
#endif
  void begin() {                                        // on, and everything runs
    start();
    run(0.2);
    press(3, 1.2);
    run(8);
  }
  template <class F> double until(F what, double at_most) {             // seconds, or -1
    double from = t;
    while (t - from < at_most * SECOND) {
      if (what()) return (t - from) / SECOND;
      run(0.001);
    }
    return -1;
  }
  void wait(double seconds) {                           // long and quiet: its loop turns slower, so the test is faster
    cost = 150;
    run(seconds);
    cost = 25;
  }
};

struct Goggle : Setup {
  FpgaModel fpga{*this};
  bool both() { return drawing(0) && drawing(1) && fpga.shows(0) && fpga.shows(1); }
  uint32_t r(int a) { return fpga.reg[a]; }
  std::string sign() {                                  // is anything painted there: battery, time, mode, near, light
    std::string s;
    for (auto [a, b] : {std::pair{0, 7}, {8, 20}, {21, 38}, {39, 57}, {58, 63}}) {
      bool any = false;
      for (int row = 0; row < 32; row++) for (int c = a; c <= b; c++) any |= fpga.table[8][row << 6 | c] != 0;
      s += any ? '#' : '.';
    }
    return s;
  }
  int pixel(int row, int col) { return col < 0 || col > 511 ? 0 : fpga.table[8][row << 6 | col >> 3] >> 2 * (col & 7) & 3; }
  std::string text(int col) {                           // read off from there on, until nothing is painted for a while
    std::string s;
    for (int gap = 0; col < 512 && gap < 2;) {
      const letter *best = nullptr;
      int most = 0;
      for (const letter *l = letters; l->c; l++) {
        int ink = 0;
        for (int r = 0; r < l->rows && ink >= 0; r++)
          for (int b = 0; b < 32; b++) {
            int want = letter_ink[l->ink + r][0] >> b & 1 ? 3 : letter_ink[l->ink + r][1] >> b & 1 ? 2 : 0;
            if (want && pixel(l->first + r, col + l->left + b) != want) { ink = -1; break; }
            ink += want;
          }
        if (ink > most) { most = ink; best = l; }
      }
      s += best ? best->c : ' ';
      gap = best ? 0 : gap + 1;
      if (!best) for (best = letters; best->c != ' ';) best++;
      col += best->step;
    }
    while (!s.empty() && s.back() == ' ') s.pop_back();
    return s;
  }
  std::string line() { return text(66) + "|" + text(170) + "|" + text(312) + "|" + text(468); }          // the columns of app/menu.c
  // How far from when they were due the thermal core's pictures have come since the last call: the furthest, us. The tables leave 100 (SPARE in gateware/model/tables.py)
  static constexpr double SPARE = 100;
  double heat_off() {
    double most = 0, all = r(FPGA_FRAME), due = atof(given[fpga.half() ? "due_night" : "due_day"].c_str());
    for (double c : fpga.came) most = std::max(most, fabs(c - due - all * std::round((c - due) / all)) / CLOCK);
    fpga.came.clear();
    return most;
  }
  double zero_off() {                                   // how wrong the program is about what the motion sensor shows at rest, degrees per second
    float z[3];
    motion_zero(z);
    double chip[3], worst = 0;
    for (int k = 0; k < 3; k++) chip[k] = imu.zero[k] + 0.006 * (board + chips - 25);
    double want[3] = {chip[0], -chip[2], chip[1]};
    for (int k = 0; k < 3; k++) worst = std::max(worst, fabs(z[k] * 180 / PI - want[k]));
    return worst;
  }
  int finish() {
    expect(complaints.count.empty(), "nothing on the boards was treated wrongly (%zu kinds of complaint)", complaints.count.size());
    number("longest_turn_ms", longest / MS);
#ifdef CHIP
    number("starts", micro->starts);
    number("bites", micro->bites);
    number("option_bytes_written", micro->option_writes);
    number("works_share", micro->works());
    number("interrupts_share", micro->calls());
    number("longest_interrupt_us", (double)micro->longest_call / micro->mhz);
    number("stack_bytes", micro->stack_used());
    if (micro->watches) micro->tell();
#endif
    if (fpga.rows_right + fpga.rows_wrong) {
      number("shift_rows", fpga.rows_right + fpga.rows_wrong);
      number("shift_rows_late", fpga.rows_wrong);
      number("shift_slack_us", fpga.slack);
    }
    return wrong != 0;
  }
};

// Commands to the thermal core as they go over the line, and the check of the calibration and the settings, for sim/run.py to compare
static int frames() {
  std::mt19937 dice(1);
  FILE *f = fopen(given["out"].c_str(), "w");
  for (int i = 0; i < 500; i++) {
    uint8_t data[16], line[2 * sizeof data + 34];
    size_t n = dice() % (sizeof data + 1);
    for (uint8_t &b : data) b = i % 2 ? (uint8_t)dice() : (uint8_t)"\x8e\x9e\xae\x81\x91\xa1\x0d\x00"[dice() % 8];               // the marks, too
    uint32_t sequence = dice(), function = i % 3 ? dice() : 0x00050007;
    size_t m = boson_pack(line, sequence, function, data, n);
    fprintf(f, "%u %u %u ", sequence, function, crc32(data, n));
    for (auto [b, k] : {std::pair{data, n}, {line, m}}) { for (size_t j = 0; j < k; j++) fprintf(f, "%02x", b[j]); fputs(k ? " " : "- ", f); }
    fputc('\n', f);
  }
  return fclose(f);
}

static int start() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.start();
  w.run(1);
  expect(!w.pin[PWR_EN] && w.slept > 0.9 * SECOND, "off and asleep after the battery was plugged in");
  w.press(1, 1.2);
  w.run(1);
  expect(!w.pin[PWR_EN], "one key alone doesn't switch it on");
  w.press(3, 1.2);
  double let_go = w.t;
#ifndef CHIP
  w.until([&] { return w.pin[PWR_EN]; }, 1);
  w.run(0.15);
  double turns = motion_turns() * 180 / PI, first = w.zero_off();
  w.run(0.5);
  expect(turns < 5 && w.zero_off() < first, "what the motion sensor says while it settles isn't believed: %.1f degrees per second, and its zero gets better, %.2f and %.2f off", turns, first, w.zero_off());
#endif
  double s = w.until([&] { return w.both(); }, 5) < 0 ? -1 : (w.t - let_go) / SECOND;
  expect(s > 0 && s < 1.2, "both eyes see %.2f s after the keys are let go", s);
  number("on_s", s);
  int skip = w.r(FPGA_SCR_SKIP), shown = 1760 - 2 * skip, lines = w.r(FPGA_FRAME) / w.r(FPGA_SCR_ROW);
  for (Screen &c : w.screen)
    expect(c.first == (2560 - shown) / 2 && c.last == c.first + shown - 1 && abs(c.pause - (lines - shown)) < 3,
           "the %s screen was told what the FPGA draws: its rows %d to %d, then %d empty ones", c.name.c_str(), c.first, c.last, c.pause);
  s = w.until([&] { return w.core.alive(); }, 6);
  expect(s >= 0, "heat comes %.1f s later", s);
  number("heat_after_s", s);
  w.run(4);
  w.fpga.dump(given["dump"].c_str());
  number("battery_share", battery.share);
  number("battery_minutes", battery.minutes);
  expect(w.core.sync_mode == 2 && w.core.flat_mode == 0, "the thermal core follows our sync and waits to be told about its flat field");
  expect(w.core.flats == 1 && w.core.switches == 1, "its flat field was corrected once, after the table for its temperature");
  expect(w.sign() == "###..", "signs: battery, hours and mode [%s]", w.line().c_str());
  w.heat_off();
  w.run(0.5);
  double off = w.heat_off();
  expect(off < 0.7 * w.SPARE, "its pictures come when they are due, within %.0f us", off);
  w.battery.holds = 5000;                               // a slow gauge, and the keys are let go just when the goggle speaks with it
  w.until([&] { return w.t - w.battery.heard > SECOND / 2; }, 3);
  double before = w.battery.heard;
  w.until([&] { return w.battery.heard > before; }, 3);
  w.press(3, 1);
  s = w.until([&] { return !w.pin[PWR_EN]; }, 3);
  expect(s > 0 && s < 1.5, "off %.2f s after the keys are let go", s);
  number("off_s", s);
  w.run(3);
  expect(!w.pin[POD_L_PWR] && !w.pin[POD_R_PWR] && !w.pin[CORE_EN] && !keep.on, "all supplies are off, and it will stay so after a new battery");
  return w.finish();
}

// How well the shifts follow the head: sim/run.py holds the log against gateware/sim/night.py
static int night() {
  Goggle w;
  w.light[0] = w.light[1] = given.count("light") ? atof(given["light"].c_str()) : 12;
  w.begin();
  w.run(atof(given["settle"].c_str()));
  w.fpga.log = fopen(given["log"].c_str(), "wb");
  w.fpga.watch_from = w.t;
  w.watch();
  w.run(8);
  fclose(w.fpga.log);
  expect(w.fpga.rows_wrong == 0 && w.fpga.rows_right > 3500, "%d rows of shifts came in time, %d too late, the closest %.2f ms before it was wanted", w.fpga.rows_right,
         w.fpga.rows_wrong, w.fpga.slack / MS);
  number("held", w.fpga.held);
  number("exposed_1", w.fpga.longs[0]);
  number("exposed_2", w.fpga.longs[1]);
  number("exposed_4", w.fpga.longs[2]);
  return w.finish();
}

// Longer exposures come and go with the light and with the head
static int still() {
  Goggle w;
  w.head.wobble = 0.25;
  w.light[0] = w.light[1] = 1.2;
  w.begin();
  auto share = [&](double seconds) {
    w.fpga.watch_from = w.t;
    w.fpga.held = w.fpga.longs[0] = w.fpga.longs[1] = w.fpga.longs[2] = 0;
    w.run(seconds);
    double all = w.fpga.held + w.fpga.longs[0] + w.fpga.longs[1] + w.fpga.longs[2];
    return std::array<double, 3>{w.fpga.longs[0] / all, 2 * w.fpga.longs[1] / all, 4 * w.fpga.longs[2] / all};
  };
  w.run(3);
  auto s = share(5);
  expect(s[2] > 0.95, "head at rest in the dark: %.0f %% of the time exposures of four pictures", 100 * s[2]);
  expect(w.r(FPGA_NR_MOST) == 8, "and the average goes over %u of them", w.r(FPGA_NR_MOST));
  w.head.wobble = 0.6;
  w.run(1);
  s = share(6);
  expect(s[1] > 0.4, "a little movement: %.0f %% exposures of two pictures, %.0f %% of four, %.0f %% of one", 100 * s[1], 100 * s[2], 100 * s[0]);
  w.head.wobble = 6;
  w.run(1);
  s = share(5);
  expect(s[0] > 0.97, "the head moves: %.0f %% single pictures", 100 * s[0]);
  expect(w.r(FPGA_NR_MOST) == 16, "and the average goes over %u", w.r(FPGA_NR_MOST));
  w.head.wobble = 0.25;
  w.light[0] = w.light[1] = 30;
  w.run(1);
  s = share(5);
  expect(s[0] > 0.99, "enough light: %.0f %% single pictures", 100 * s[0]);
  expect(w.fpga.rows_wrong == 0, "no row of shifts too late");
  return w.finish();
}

// A flash of light, as from a shot, falls into one picture. Those after it must not be darker for it
static int shot() {
  Goggle w;
  w.light[0] = w.light[1] = 1.2;
  w.begin();
  auto middle = [&] {                                   // of the next picture
    for (uint32_t p = w.fpga.pictures; w.fpga.pictures == p;) w.run(0.001);
    w.run(0.008);
  };
  struct { double light, wobble; const char *what; } cases[] = {{1.2, 0.25, "head at rest in the dark"}, {1.2, 6, "the head moves in the dark"}, {3e3, 6, "by day"}};
  for (auto &c : cases) {
    w.light[0] = w.light[1] = c.light;
    w.head.wobble = c.wobble;
    w.run(4);
    double before = w.fpga.shown(0), least = 255, most = 0;
    bool night = light_is_night(), same = true;
    for (int i = 0; i < 8; i++) {
      middle();
      w.light[0] = w.light[1] = 1000 * c.light;
      middle();
      w.light[0] = w.light[1] = c.light;
      for (int k = 0; k < 22; k++) {
        middle();
        least = std::min(least, w.fpga.shown(0));
        most = std::max(most, w.fpga.shown(0));
        same &= light_is_night() == night;
      }
    }
    expect(least > 0.9 * before && most < 1.1 * before && same, "%s: brightness %.0f before eight flashes, %.0f to %.0f after them", c.what, before, least, most);
  }
  return w.finish();
}

// From daylight into a dark night and back
static int dusk() {
  Goggle w;
  w.light[0] = w.light[1] = 1e6;
  int changes = 0;
  bool was = false;
  double least = 255, most = 0, jump = 0, last[2] = {}, away = 0, longest = 0, changed = 0;
  uint32_t picture = 0;
  bool heat = true;                                     // it stays on both screens all the time
  double off = 0;                                       // and its pictures are never much too late or too early for the others
  int strays = 0;
  w.begin();
  expect(!light_is_night(), "by day it has found out by itself");
  was = light_is_night();
  w.heat_off();
  auto watch = [&] {
    if (light_is_night() != was) { was = !was; changes++; changed = w.t; printf("    %.1f s: %s at %.3g electrons\n", w.t / SECOND, was ? "night" : "day", w.light[0]); }
    bool sees = w.fpga.shows(0) && w.fpga.shows(1);
    away = sees ? 0 : away + 1;
    longest = std::max(longest, away);
    heat &= w.drawing(0) && w.drawing(1) && w.core.alive() && (w.r(FPGA_CTRL) & CTRL_HEAT);
    double o = w.heat_off();
    off = std::max(off, o);
    strays += o > w.SPARE;
    if (w.fpga.pictures == picture) return;
    picture = w.fpga.pictures;
    for (int e = 0; e < 2; e++) {
      double b = w.fpga.shown(e);
      if (sees && w.t - changed > 0.5 * SECOND) {
        least = std::min(least, b);
        most = std::max(most, b);
        if (last[e]) jump = std::max(jump, fabs(b - last[e]));
        last[e] = b;
      } else last[e] = 0;
    }
  };
  w.each_ms = watch;
  auto sweep = [&](double a, double b, double seconds) {
    for (int i = 0; i <= seconds * 50; i++) {
      w.light[0] = a * pow(b / a, i / (seconds * 50));
      w.light[1] = w.light[0] * 0.8;
      w.run(0.02);
    }
  };
  sweep(1e6, 0.7, 60);
  w.run(3);
  expect(changes == 1, "from day to night it changed over %d times", changes);
  expect(least > 60 && most < 130, "mean brightness on the screens stayed between %.0f and %.0f of 255", least, most);
  expect(jump < 12, "and never jumped by more than %.0f from one picture to the next", jump);
  expect(longest < 250 && heat, "the low light was away for %.0f ms while it changed over, and the heat stayed", longest);
  number("changeover_ms", longest);
  number("brightness_least", least);
  number("brightness_most", most);
  least = 255, most = jump = 0, longest = 0;
  sweep(0.7, 1e6, 60);
  w.run(3);
  expect(changes == 2, "and back once");
  expect(least > 60 && most < 140 && jump < 15 && longest < 250 && heat, "brightness %.0f to %.0f, jumps of at most %.0f, the low light away for %.0f ms", least, most, jump, longest);
  number("changeover_back_ms", longest);
  expect(off < 180 && strays < 10, "the thermal core's pictures came %.0f us beside their moment at the most, and %d of them by more than the %.0f that the tables leave", off, strays, w.SPARE);
  number("heat_off_us", off);
  number("heat_strays", strays);
  w.light[0] = w.light[1] = 3e5;                        // out of a dark house into the light, and back: how long until it sees?
  w.run(5);
  auto right = [&] { return w.fpga.shown(0) > 60 && w.fpga.shown(0) < 130; };
  w.light[0] = w.light[1] = 3e3;
  w.run(0.05);
  double s = w.until(right, 5);
  expect(s >= 0 && s < 0.5, "a hundred times darker at once: right again after %.2f s", s);
  w.run(2);
  w.light[0] = w.light[1] = 3e5;
  w.run(0.05);
  s = w.until(right, 5);
  expect(s >= 0 && s < 0.5, "a hundred times brighter: after %.2f s", s);
  w.run(2);
  w.light[0] = w.light[1] = 3;
  w.run(0.05);
  s = w.until([&] { return right() && light_is_night(); }, 5);
  expect(s >= 0 && s < 1.5, "from daylight into a dark room: after %.2f s", s);
  number("into_dark_s", s);
  w.run(2);
  double least_away = 1e9, most_away = 0;               // over and over again, however fast the program's loop goes round: never a picture longer than it has to be
  for (int i = 0; i < 12; i++) {
    longest = 0;
    w.cost = 18 + 1.7 * i;
    w.light[0] = w.light[1] = i & 1 ? 3 : 3e5;
    w.until([&] { return light_is_night() == (i & 1); }, 3);
    w.run(0.4);
    least_away = std::min(least_away, longest);
    most_away = std::max(most_away, longest);
  }
  w.cost = 25;
  expect(most_away < 225, "twelve more changes, and the program's loop slower each time: the low light away for %.0f to %.0f ms", least_away, most_away);
  number("changeover_most_ms", most_away);
  w.light[0] = 3;                                       // a hand before one lens doesn't matter to the other eye
  w.light[1] = 0.01;
  w.run(3);
  expect(w.fpga.shown(0) > 60 && w.fpga.shown(0) < 130, "one lens covered: the other eye still sees at %.0f of 255", w.fpga.shown(0));
  number("screen_frame_shortest_clocks", w.fpga.shortest);
  number("screen_frame_longest_clocks", w.fpga.longest);
  double whole = w.r(FPGA_FRAME), step = 12 * w.r(FPGA_CAM_ROW) + 100;          // at night the screens begin later by a few of the cameras' rows
  expect(w.fpga.shortest >= whole - step && w.fpga.longest <= whole + step, "frames of the screens took %.0f to %.0f clocks", w.fpga.shortest, w.fpga.longest);
  return w.finish();
}

// How far the heat has to move at so many metres, in 256ths of the core's pixels: tables for 100 m, 31 mm between it and a camera, its lens of 9.2 mm, pixels of 12 um
static int closer(double metres) { return (int)lrint(256 * 0.031 * 9.2e-3 / 12e-6 * (1 / metres - 0.01)); }

// FLIR says only about how long the thermal core takes from a sync to its first pixel. The goggle has to find out, and a core that can't keep to its sync gets a sign
static int step() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  double from = 0, last = 0, moved = 0;                 // when its pictures began, when one last came at a wrong time, and when its sync was moved last
  uint32_t place = 0;
  int wrong = 0;
  w.each_ms = [&] {
    if (w.heat_off() > 0.7 * w.SPARE) { last = w.t; wrong++; }
    if (w.r(FPGA_HEAT_AT) != place) { place = w.r(FPGA_HEAT_AT); moved = w.t; }
  };
  auto on = [&](bool knows, double deaf = 0) {          // seconds until they come when they are due
    w.press(3, 1.2);
    w.core.mute = deaf > 0;
    w.until([&] { return w.core.alive(); }, 10);
    if (deaf > 0) { w.run(deaf); w.core.mute = false; }
    if (knows) { w.until([&] { return w.core.sync_mode == 2; }, 2); w.run(0.1); }               // until then it goes by its own clock
    from = last = w.t;
    w.run(7);
    return (last - from) / SECOND;
  };
  auto off = [&] { w.press(3, 1.2); w.run(3); };
  auto says = [&](const char *what, double at_most) { return w.until([&] { return w.text(312) == what; }, at_most); };
  w.start();
  w.run(0.2);
  w.core.takes = 8444 + 2400;
  double s = on(false);
  expect(s < 3 && w.text(312).empty(), "a core that takes 2.4 ms longer than its data sheet says: %.1f s after its first picture they come when they are due [%s]", s, w.line().c_str());
  number("in_step_s", s);
  expect(moved < last + 0.2 * SECOND, "and from then on its sync stays where it is (%.2f s later it was moved last)", (moved - last) / SECOND);
  off();
  s = on(true);
  expect(s == 0, "the next start knows that from the beginning (%.1f s)", s);
  off();
  s = on(true, 1);
  expect(s == 0, "nor is it forgotten when the core only begins to answer a second after its first picture (%.1f s)", s);
  w.core.stumbles = 40;
  wrong = 0;
  w.run(10);
  expect(wrong >= 14 && wrong <= 16, "one in 40 of its pictures comes 1.5 ms late: only those are in a wrong place, %d in 10 s", wrong);
  w.core.stumbles = 0;
  off();
  w.core.frozen = 1500;
  on(true);
  s = (last - w.core.last_flat) / SECOND;
  w.core.frozen = 0;
  expect(s > 0.3 && s < 0.45, "should they come late while it corrects its flat field, they come when they are due right after it (%.2f s after it began)", s);
  off();
  w.core.takes = 8444 - 2900 + 2 * SECOND / 60;
  s = on(false);
  expect(s < 4 && moved < last + 0.2 * SECOND, "another one that takes 2.9 ms less and two whole pictures more, for the older Boson is so slow: after %.1f s, and then its sync stays where it is", s);
  w.core.shakes = 85;
  last = 0;
  w.run(30);
  expect(w.text(312).empty(), "one that varies by almost all that the tables leave isn't said to be out of step");
  w.core.shakes = 40;
  w.core.one_shot = false;
  s = says("HEAT SYNC", 30);
  expect(s >= 0 && w.both() && w.r(FPGA_CTRL) & CTRL_HEAT, "its output isn't set to one-shot: after %.1f s the line says so [%s]", s, w.line().c_str());
  number("astray_s", s);
  w.core.one_shot = true;
  s = says("", 30);
  expect(s >= 0, "and no longer %.1f s after it has been set", s);
  w.run(3);
  last = 0;
  w.run(2);
  expect(!last, "then its pictures come when they are due");
  w.core.rows = 514;
  s = says("HEAT ROWS", 10);
  expect(s >= 0, "its telemetry is on: after %.1f s the line says so [%s]", s, w.line().c_str());
  number("torn_s", s);
  w.core.rows = 512;
  s = says("", 10);
  expect(s >= 0, "and no longer %.1f s after it is off", s);
  off();
  w.core.old = true;
  on(false);
  s = says("HEAT SYNC", 30);
  expect(s >= 0 && w.core.flat_mode == 1 && w.core.alive(), "one that is too old to follow: its pictures stay, it cares for its flat field by itself, and the line says it [%s]", w.line().c_str());
  off();
  w.core.old = false;
  w.press(3, 1.2);
  w.until([&] { return w.both(); }, 5);
  bool silent = true;
  w.each_ms = [&] { silent &= w.text(312).empty(); };
  w.run(8);                                             // the old one's came at any time, so at the worst its sync is half a picture off. That takes 4 s
  w.heat_off();
  w.run(2);
  expect(silent && w.heat_off() < 0.7 * w.SPARE, "with a newer one in its place the line says nothing of that any more, from the start");
  w.core.one_shot = false;
  s = says("HEAT SYNC", 30);
  w.core.one_shot = true;
  w.chip->lose();
  w.run(0.5);
  w.until([&] { return w.both(); }, 5);
  silent = true;
  w.run(8);
  expect(s >= 0 && silent && w.core.alive(), "nor does it when the FPGA has failed while it said so, and the goggle starts anew by itself");
  return w.finish();
}

static int keys() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.begin();
  auto tap = [&](int k, double s = 0.15) { w.press(k, s); w.run(0.3); };
  auto ctrl = [&] { return w.r(FPGA_CTRL) & 7; };
  auto shows = [&](int m) {                             // the table that is in the FPGA is the one of this mode
    size_t n;
    const uint16_t *want = (const uint16_t *)mode_table(m, &n);
    for (int e = 0; e < 2; e++) for (int i = 0; i < 768; i++) if (w.fpga.table[4][e << 10 | i] != want[i]) return false;
    return true;
  };
  expect(ctrl() == 3 && shows(0), "heat laid over the picture at first");
  w.press(1, 0.05);
  expect(ctrl() == 7, "front key: aim mode while it is still pressed");
  w.run(0.3);
  expect(shows(2) && w.r(FPGA_SIGN_B) == 0, "heat is an outline then, and there is no mark in the middle");
  tap(2);
  expect(ctrl() == 7 && shows(2), "the rear key doesn't take it out of aim mode");
  tap(1);
  expect(ctrl() == 3 && shows(0), "front key again: back");
  static const uint32_t want[5] = {3, 7, 3, 1, 3};
  for (int i = 0; i < 5; i++) {
    tap(2);
    expect(ctrl() == want[i] && shows((i + 1) % 5), "rear key: mode %d", (i + 1) % 5);
  }
  tap(4);
  int l = (int16_t)(w.r(FPGA_HEAT_LEFT) & 0xffff), r = (int16_t)(w.r(FPGA_HEAT_RIGHT) & 0xffff);
  expect(l == -closer(2) && r == closer(2), "lower key: heat fits at 2 m, %.2f pixels each way", r / 256.0);
  expect(w.text(312) == "NEAR 2 m", "and the line says so [%s]", w.line().c_str());
  tap(4);
  expect(w.r(FPGA_HEAT_LEFT) == 0 && w.r(FPGA_HEAT_RIGHT) == 0, "and back");
  tap(2, 1.2);
  expect(w.pin[ILLUM_ARM] && w.lamp_watts() > 0.5, "rear key held: infrared light on, %.2f W", w.lamp_watts());
  expect(w.text(468) == "IR", "with its sign [%s]", w.line().c_str());
  tap(2, 1.2);
  expect(!w.pin[ILLUM_ARM] && w.lamp_watts() == 0 && w.sign() == "###..", "and off");
  tap(2, 5);
  expect(!w.pin[ILLUM_ARM], "held too long: nothing");
  int before = w.screen[0].level;
  w.keys[2] = true;
  w.run(0.2);
  for (int i = 0; i < 2; i++) { w.keys[0] = true; w.run(0.15); w.keys[0] = false; w.run(0.15); }
  w.keys[2] = false;
  w.run(0.3);
  expect(w.screen[0].level == before + 2 && w.screen[1].level == before + 2, "lower and front: brighter, from %d to %d", before, w.screen[0].level);
  w.keys[2] = true;
  w.run(0.2);
  for (int i = 0; i < 10; i++) { w.keys[1] = true; w.run(0.1); w.keys[1] = false; w.run(0.1); }
  w.keys[2] = false;
  w.run(0.3);
  expect(w.screen[0].level == 0, "lower and rear: darker, down to %d", w.screen[0].level);
  expect(w.r(FPGA_HEAT_LEFT) == 0, "and letting go of the lower key does nothing else");
  w.keys[2] = true;
  w.run(0.2);
  for (int k : {0, 0, 1}) { w.keys[k] = true; w.run(0.15); w.keys[k] = false; w.run(0.15); }
  w.keys[2] = false;
  w.run(0.3);
  expect(w.screen[0].level == 1, "lower held, twice front and once rear: two steps brighter and one back, to %d", w.screen[0].level);

  tap(4, 1.2);                                          // the set-up line: light, power, across, down, flat field, near
  expect(w.text(66) == "LIGHT: FLOOD", "lower key held: the set-up line [%s]", w.text(66).c_str());
  tap(2);
  expect(keep.lamp == 1, "the light is now the spot [%s]", w.text(66).c_str());
  tap(4);
  tap(2);
  expect(keep.power == 3, "at full power [%s]", w.text(66).c_str());
  tap(4);
  expect(w.r(FPGA_SIGN_B) != 0, "a cross while the heat is trimmed");
  for (int i = 0; i < 3; i++) tap(2);
  expect((int16_t)(w.r(FPGA_HEAT_LEFT) & 0xffff) == -384 && (int16_t)(w.r(FPGA_HEAT_RIGHT) & 0xffff) == -384, "heat 1.5 pixels to the right [%s]", w.text(66).c_str());
  tap(4);
  for (int i = 0; i < 2; i++) tap(1);
  expect((int16_t)(w.r(FPGA_HEAT_LEFT) >> 16) == 256, "and 1 up [%s]", w.text(66).c_str());
  tap(4);
  expect(w.r(FPGA_SIGN_B) == 0, "the cross goes with it");
  int flats = w.core.flats;
  expect(w.text(66) == "FLAT FIELD NOW?", "then the flat field [%s]", w.text(66).c_str());
  tap(2);
  expect(w.core.flats == flats + 1, "a flat field when asked for");
  tap(4);
  tap(2);
  expect(keep.near == 3, "near is now 3 m [%s]", w.text(66).c_str());
  w.run(11);
  expect(w.text(170) == "HEAT", "the line closes by itself [%s]", w.line().c_str());
  tap(4);
  expect((int16_t)(w.r(FPGA_HEAT_RIGHT) & 0xffff) == closer(3) - 384, "the near setting is 3 m, on top of the trim (%d)", (int16_t)(w.r(FPGA_HEAT_RIGHT) & 0xffff));
  tap(4);

  std::string state = std::to_string(w.r(0)) + w.sign() + std::to_string(w.r(FPGA_HEAT_LEFT)) + std::to_string(w.screen[0].level);
  auto same = [&] { return state == std::to_string(w.r(0)) + w.sign() + std::to_string(w.r(FPGA_HEAT_LEFT)) + std::to_string(w.screen[0].level) && w.pin[PWR_EN] && !w.pin[ILLUM_ARM]; };
  tap(7, 2);
  expect(same(), "all three at once: nothing");
  for (int order = 0; order < 6; order++) {             // under water, one after the other. The front key counts at once, and so does a second
    static const int o[6][3] = {{0, 1, 2}, {0, 2, 1}, {1, 0, 2}, {1, 2, 0}, {2, 0, 1}, {2, 1, 0}};              // one beside the lower one
    int mode = keep.mode;
    for (int k : o[order]) { w.keys[k] = true; w.run(0.4); }
    w.run(6);
    for (int k : o[order]) { w.keys[k] = false; w.run(0.4); }
    w.run(2.5);
    expect(w.pin[PWR_EN] && !w.pin[ILLUM_ARM] && keep.mode == mode && !menu_aims() && w.r(FPGA_HEAT_LEFT) == (256u << 16 | 0xfe80), "water presses %d, %d, %d: on, no aim mode, no light, nothing lost",
           o[order][0], o[order][1], o[order][2]);
  }
  for (auto [a, b, c] : {std::array{1, 2, 0}, {2, 0, 1}, {0, 1, 2}}) {                      // the same on a slow way down and up again
    int mode = keep.mode;
    for (int k : {a, b, c}) { w.keys[k] = true; w.run(12); }
    w.run(20);
    for (int k : {c, b, a}) { w.keys[k] = false; w.run(12); }
    expect(w.pin[PWR_EN] && !w.pin[ILLUM_ARM] && keep.mode == mode && !menu_aims() && w.r(FPGA_HEAT_LEFT) == (256u << 16 | 0xfe80), "and slowly %d, %d, %d: the same", a, b, c);
  }
  return w.finish();
}

// One key stays down: dirt beside it, a strap over it, a broken switch. After ten seconds the other two work without it, and so do on and off
static int stuck() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.begin();
  auto hold = [&](int bits, bool down) { for (int i = 0; i < 3; i++) if (bits >> i & 1) w.keys[i] = down; };             // w.press() would let go of that one too
  auto with = [&](int bits, double s) { hold(bits, true); w.run(s); hold(bits, false); w.run(0.3); };
  auto on = [&] { return w.until([&] { return w.both(); }, 5) >= 0; };
  static const char *const names[3] = {"front", "rear", "lower"};
#ifdef CHIP
  enum { FROM = 0, TO = 1 };                            // what the program decides is the same there, and it takes longer
#else
  enum { FROM = 0, TO = 3 };
#endif
  for (int k = FROM; k < TO; k++) {
    hold(k ? 7 : 1, true);                              // from the start, or after a dive that pressed all three
    w.run(5);
    hold(7 & ~(1 << k), false);
    w.run(11);
    int mode = keep.mode, level = w.screen[0].level;
    uint32_t far = w.r(FPGA_HEAT_LEFT);
    expect(w.text(170) != "AIM" && !w.pin[ILLUM_ARM], "the %s key stays down: no aim mode, no light [%s]", names[k], w.line().c_str());
    expect(w.text(312) == "KEY STUCK", "and the line says so [%s]", w.text(312).c_str());
    if (k != 0) {
      with(1, 0.15);
      expect(w.text(170) == "AIM", "the front key: aim mode [%s]", w.text(170).c_str());
      with(1, 0.15);
      expect(w.text(170) != "AIM", "and back");
    }
    if (k != 1) {
      with(2, 0.15);
      expect(keep.mode == (mode + 1) % 5, "the rear key: mode %d", keep.mode);
    }
    if (k != 2) {
      with(4, 0.15);
      expect(w.r(FPGA_HEAT_LEFT) != far, "the lower key: near");
      with(4, 0.15);
      expect(w.r(FPGA_HEAT_LEFT) == far, "and back");
      hold(4, true);
      w.run(0.2);
      with(k ? 1 : 2, 0.15);
      hold(4, false);
      w.run(0.3);
      expect(w.screen[0].level == level + (k ? 1 : -1), "and with the other one %s", k ? "brighter" : "darker");
    } else {
      with(2, 0.15);                                    // on from the heat alone, in which no light goes on (D-151)
      with(2, 1.2);
      expect(w.pin[ILLUM_ARM] && w.lamp_watts() > 0, "the rear key held: infrared light on");
      with(2, 1.2);
      expect(!w.pin[ILLUM_ARM] && w.lamp_watts() == 0, "and off");
    }
    int both = 3 & ~(1 << k);                           // whoever holds front and rear presses the one that is down already, too
    hold(both, true);
    w.run(1.2);
    expect(w.text(66) == "LET GO: OFF" && !w.pin[ILLUM_ARM], "front and rear held: [%s]", w.text(66).c_str());
    hold(both, false);
    w.run(2);
    expect(!w.pin[PWR_EN] && w.lamp_watts() == 0, "let go: off, and no light");
    double slept = w.slept, at = w.t;
    w.run(5);
    expect((w.slept - slept) / (w.t - at) > 0.95, "asleep %.0f %% of the time although the %s key is down", 100 * (w.slept - slept) / (w.t - at), names[k]);
    with(both, 1.2);
    expect(on(), "and on again in the same way");
    w.run(1);
    for (int first = 0; first < 2 && k < 2; first++) {  // whoever presses both may free it by that
      hold(both, true);
      w.run(1.2);
      if (first) hold(1 << k, false);
      if (first) w.run(0.05);
      hold(3, false);
      w.run(2);
      expect(!w.pin[PWR_EN] && !w.pin[ILLUM_ARM], "the %s key comes loose, %s: off, and no light", names[k], first ? "just before the other one is let go" : "together with the other one");
      with(3, 1.2);
      expect(on(), "on again");
      hold(1 << k, true);
      w.run(12);
    }
    mode = keep.mode;
    hold(1 << k, false);
    w.run(1);
    expect(w.pin[PWR_EN] && keep.mode == mode && w.text(170) != "AIM" && w.r(FPGA_HEAT_LEFT) == far && w.text(312) == "", "the %s key comes up at last: nothing else happens [%s]", names[k], w.line().c_str());
    with(1 << k, 0.15);
    expect(k == 0 ? w.text(170) == "AIM" : k == 1 ? keep.mode == (mode + 1) % 5 : w.r(FPGA_HEAT_LEFT) != far, "and it does again what it did");
    if (k != 1) with(1 << k, 0.15);
  }
  with(3, 1.2);
  w.run(3);
  expect(!w.pin[PWR_EN], "off");
  hold(1, true);                                        // in a bag
  w.run(12);
  double slept = w.slept, at = w.t;
  w.run(20);
  expect((w.slept - slept) / (w.t - at) > 0.95, "a key that goes down while it is off keeps it awake for ten seconds: then asleep %.0f %% of the time", 100 * (w.slept - slept) / (w.t - at));
  hold(1, false);
  w.run(2);
  with(1, 0.15);
  with(1, 1.2);
  w.run(1);
  expect(!w.pin[PWR_EN], "it comes up while it sleeps. Pressed again alone it is an ordinary front key");
  with(3, 1.2);
  expect(on(), "and with the rear one it switches on");
  w.run(1);
  with(3, 1.2);
  w.run(3);
  hold(7, true);                                        // it falls into the water
  w.run(12);
  slept = w.slept, at = w.t;
  w.run(20);
  expect((w.slept - slept) / (w.t - at) > 0.95 && !w.pin[PWR_EN], "off and under water: asleep %.0f %% of the time", 100 * (w.slept - slept) / (w.t - at));
  hold(7, false);
  w.run(2);
  with(3, 1.2);
  expect(on(), "out of the water the first press counts");
  w.run(1);
  return w.finish();
}

// The line in the picture at every step, for the page about the buttons: sim/run.py draws it
static int signs() {
  Goggle w;
  FILE *f = fopen(given["out"].c_str(), "wb");
  w.light[0] = w.light[1] = 8;
  auto shows = [&](const char *when, const char *what) {
    fprintf(f, "%-80s", when);
    fwrite(w.fpga.table[8].data(), 4, 2048, f);
    std::string line = w.text(66) + "|" + w.text(170) + "|" + w.text(312) + "|" + w.text(468);
    expect(line.find(what) != std::string::npos, "%s: %s", when, line.c_str());
  };
  auto tap = [&](int k) { w.press(k, 0.15); w.run(0.2); };
  auto holds = [&](int k, const char *when, const char *what) {
    for (int i = 0; i < 3; i++) w.keys[i] = k >> i & 1;
    w.run(1);
    shows(when, what);
    for (bool &key : w.keys) key = false;
    w.run(0.3);
  };
  w.begin();
  shows("On: battery, hours left, how heat is shown", "|HEAT||");
  tap(1);
  shows("Front button: aim mode", "|AIM||");
  tap(1);
  tap(2);
  shows("Rear button: the next way to show heat", "|HOT||");
  tap(4);
  shows("Lower button: heat fits at close range", "NEAR 2 m");
  holds(2, "Rear button held", "LET GO: IR ON");
  shows("and let go: the infrared light is on", "|IR");
  w.keys[2] = true;
  w.run(0.2);
  w.keys[0] = true;
  w.run(0.15);
  shows("Lower button held, front button: brighter", "BRIGHT");
  w.keys[0] = w.keys[2] = false;
  w.run(2.5);
  holds(4, "Lower button held", "LET GO: SET UP");
  shows("and let go: the first line of the settings", "LIGHT: FLOOD");
  tap(4);
  tap(4);
  for (int i = 0; i < 3; i++) tap(2);
  shows("Settings: moving the heat, half a pixel a step", "HEAT ACROSS: +1.5");
  holds(4, "The same button held again", "LET GO: DONE");
  w.camera[0].broken = true;
  w.run(4);
  shows("A fault, here the left camera", "LEFT OUT");
  w.camera[0].broken = false;
  w.battery.last(25 * 60, w.battery.watts);
  w.run(4);
  w.until([&] { return w.sign()[0] == '.'; }, 2);
  w.until([&] { return w.sign()[0] == '#'; }, 2);
  w.run(0.05);
  shows("Half an hour left or less: this blinks", "0:2");
  w.battery.left = 1;
  w.run(4);
  holds(3, "Both upper buttons held", "LET GO: OFF");
  fclose(f);
  return w.finish();
}

static int stow() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.begin();
  w.press(2, 1.2);
  w.run(1);
  expect(w.lamp_watts() > 0, "infrared light on");
  w.head.flip(w.t, 130, 0.5);
  double from = w.t, s = w.until([&] { return !w.drawing(0) && !w.drawing(1) && w.lamp_watts() == 0; }, 3);
  expect(s >= 0 && s < 1.2, "flipped up in 0.5 s: eyepieces and lights dark %.2f s after it began", s);
  number("stowed_dark_s", s);
  w.wait(60);
  expect(!w.drawing(0) && w.lamp_watts() == 0 && w.pin[PWR_EN], "still ready after a minute, at %.1f W", w.battery.watts);
  w.head.flip(w.t, 0, 0.4);
  s = w.until([&] { return w.both(); }, 3);
  expect(s >= 0 && s < 0.7, "flipped down in 0.4 s: a picture %.2f s after it began", s);
  number("unstowed_s", s);
  w.run(1);
  expect(w.lamp_watts() > 0, "the light is on again, as it was");
  for (double a : {-60.0, 45.0, 80.0}) {
    w.head.flip(w.t, a, 1);
    w.run(4);
    expect(w.both(), "looking %.0f degrees %s: the picture stays", fabs(a), a < 0 ? "down" : "up");
  }
  w.head.flip(w.t, 0, 1);
  w.run(2);
  w.head.flip(w.t, 130, 0.5);
  w.run(2);
  w.press(4, 0.15);
  w.run(0.5);
  expect(w.both(), "flipped up, but a key was pressed: somebody looks at it");
  w.run(20);
  expect(w.both(), "and it stays on");
  w.head.flip(w.t, 0, 0.5);
  w.run(3);
  w.head.flip(w.t, 130, 0.5);
  w.run(2);
  expect(!w.drawing(0), "down and up again: dark");
  from = w.t;
  w.wait(285);
  s = w.until([&] { return !w.pin[PWR_EN]; }, 100) + 285;
  expect(s > 290 && s < 310, "off by itself after %.0f s", s);
  w.run(3);
  double slept = w.slept, at = w.t;
  w.run(120);
  expect((w.slept - slept) / (w.t - at) > 0.97, "asleep %.1f %% of the time, and the motion sensor watches", 100 * (w.slept - slept) / (w.t - at));
  expect(keep.on, "it still counts as on");
  w.head.flip(w.t, 0, 0.4);
  s = w.until([&] { return w.both(); }, 5);
  expect(s >= 0 && s < 3, "flipped down: on by itself, a picture after %.2f s", s);
  number("wakes_s", s);
  w.run(1);
  expect(w.lamp_watts() == 0, "but the light stays off after a start");
  w.head.flip(w.t, 130, 0.5);
  w.wait(320);
  expect(!w.pin[PWR_EN], "off again");
  w.press(3, 1.2);
  s = w.until([&] { return w.both(); }, 5);
  expect(s >= 0, "both keys switch it on although it hangs up: a picture after %.2f s", s);
  w.run(12);
  expect(!w.drawing(0) && w.pin[PWR_EN], "but not for longer than ten seconds");
  w.head.flip(w.t, 0, 0.4);
  w.run(0.6);
  expect(w.both(), "flipped down: there it is");
  (void)from;
  return w.finish();
}

#ifdef CHIP
// The same in short, for the simulated chip: the five minutes are left out by moving the moment at which it was flipped up
static int doze() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.begin();
  w.head.flip(w.t, 130, 0.5);
  w.run(2);
  expect(!w.drawing(0) && w.pin[PWR_EN], "flipped up: dark, but ready");
  w.micro->change("hung", -296 * SECOND);
  double s = w.until([&] { return !w.pin[PWR_EN]; }, 10) + 296;
  expect(s > 296 && s < 302, "off by itself after %.0f s", s);
  w.run(3);
  double slept = w.slept, at = w.t;
  w.run(100);
  number("awake_share", 1 - (w.slept - slept) / (w.t - at));
  expect(keep.on && (w.slept - slept) / (w.t - at) > 0.97, "asleep %.2f %% of the time, and the motion sensor watches", 100 * (w.slept - slept) / (w.t - at));
  w.head.flip(w.t, 0, 0.4);
  s = w.until([&] { return w.both(); }, 5);
  expect(s >= 0 && s < 3, "flipped down: on by itself, a picture after %.2f s", s);
  w.run(2);
  return w.finish();
}

// The line in the picture changes again and again, at any moment of a picture. Painting it may not hold up the shifts for the noise reduction
static int paints() {
  Goggle w;
  std::mt19937 dice(1);
  w.light[0] = w.light[1] = 8;
  w.begin();
  w.press(4, 0.15);
  w.run(0.3);
  w.press(2, 1);
  w.run(1);
  expect(w.text(312) == "NEAR 2 m" && w.text(468) == "IR", "a long line [%s]", w.line().c_str());
  w.keys[2] = true;                                     // held, the other two change the brightness
  w.run(0.3);
  int changes = 0;
  for (int i = 0; i < 300; i++) {
    std::string before = w.text(170);
    w.keys[i / 5 % 2] = true;
    w.run(0.04 + 0.017 * (dice() % 1000) / 1000);
    w.keys[0] = w.keys[1] = false;
    w.run(0.04);
    changes += w.text(170) != before;
  }
  w.keys[2] = false;
  expect(changes > 200, "%d times another brightness, and the line said so", changes);
  expect(!w.fpga.rows_wrong && w.fpga.slack > 100, "every row of shifts came in time, the closest %.0f us before it was wanted", w.fpga.slack);
  return w.finish();
}
#endif

static int alone() {
  Goggle w;
  w.head.wobble = 0;
  w.light[0] = w.light[1] = 8;
  w.begin();
  w.wait(550);
  double s = w.until([&] { return !w.pin[PWR_EN]; }, 150) + 550;
  expect(s > 550 && s < 620, "left on a table: off after %.0f s", s);
  w.run(5);
  w.head.wobble = 5;
  w.run(30);
  expect(!w.pin[PWR_EN], "and it doesn't come on when it is carried away");
  float zero[3];
  motion_zero(zero);
  expect(fabs(keep.zero[0] - zero[0]) < 1e-4, "what the motion sensor shows at rest was kept");
  return w.finish();
}

static int faults() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.begin();
  double s;
  auto eyes = [&] { return w.both(); };
  w.camera[0].broken = true;
  s = w.until([&] { return !w.camera[0].on; }, 5);
  expect(s >= 0 && s < 2, "left camera sends nothing: switched off after %.2f s", s);
  w.run(4);
  expect(w.fpga.shows(1) && w.drawing(1) && w.text(312) == "LEFT OUT", "the right eye goes on, and the line says what is missing [%s]", w.line().c_str());
  w.camera[0].broken = false;
  s = w.until(eyes, 20);
  expect(s >= 0, "it comes back after %.1f s", s);
  w.run(11);
  w.camera[1].deaf = true;
  s = w.until([&] { return !w.camera[1].on; }, 60);
  expect(s < 0 || s < 60, "right camera doesn't answer: found %s", s < 0 ? "only when the light changes" : "out");
  w.light[0] = w.light[1] = 400;
  w.run(1);
  w.light[0] = w.light[1] = 8;
  w.run(1);
  w.camera[1].deaf = false;
  s = w.until(eyes, 20);
  expect(s >= 0, "both see again after %.1f s", s);
  w.run(11);
  for (int e = 0; e < 2; e++) {
    w.screen[e].lost = true;                            // a loose cable: its 5 V was gone for a moment
    w.screen[e].started = false;
    s = w.until(eyes, 10);
    expect(s >= 0 && s < 4, "%s screen lost its supply for a moment: back after %.1f s", w.screen[e].name.c_str(), s);
    if (!e) number("screen_back_s", s);
    w.run(11);
  }
  w.core.dead = true;
  w.run(12);
  expect(w.both() && w.text(312) == "HEAT OUT", "thermal core silent: the picture goes on, and the line says so [%s]", w.line().c_str());
  w.core.dead = false;
  s = w.until([&] { return w.core.alive(); }, 60);
  expect(s >= 0, "heat is back after %.1f s", s);
  w.run(11);
  w.core.mute = true;                                   // its pictures come, but it doesn't answer
  w.run(5);
  expect(w.core.power && w.core.alive(), "a core that only doesn't answer is left alone");
  w.core.mute = false;
  w.run(8);
  w.core.mute = true;                                   // a loose cable: it doesn't answer, and is gone while a question still waits
  double last = w.core.spoken;
  w.until([&] { return w.core.spoken > last + SECOND; }, 5);
  w.run(0.9);                                           // it takes two more seconds until that is noticed, and by then the next one waits
  w.core.dead = true;
  s = w.until([&] { return !w.core.power; }, 5);
  w.core.dead = w.core.mute = false;
  expect(s >= 0 && w.until([&] { return w.core.power && w.core.sync_mode == 2 && w.core.flat_mode == 0; }, 20) >= 0, "a core that stopped before it had answered is told everything again");
  w.run(2);
  w.imu.dead = true;
  w.run(3);
  expect(w.both() && w.text(312) == "MOTION", "motion sensor dead: the picture goes on [%s]", w.line().c_str());
  bool nowhere = true;
  for (int i = 0; i < 15; i++) nowhere &= (w.fpga.table[6][i] >> 8 & 255) == 0x80;
  expect(nowhere, "and nothing is averaged over pictures of which it isn't known how the head moved");
  w.imu.dead = false;
  w.run(3);
  expect(!(w.fpga.table[6][0] >> 8 & 255 & 0x80) || (w.fpga.table[6][0] >> 8 & 255) != 0x80, "it is found again");
  w.battery.gauge = false;
  w.run(5);
  expect(w.both() && w.sign() == "###.." && battery.minutes < 0 && battery.share > 0.5, "battery's gauge silent: its voltage has to do [%s]", w.line().c_str());
  w.battery.gauge = true;
  w.run(3);
  expect(battery.minutes > 0, "it answers again: the hours are back [%s]", w.line().c_str());
  w.battery.told = false;                               // another pack, and nobody has told its gauge which cells it has
  w.battery.asked = 0;
  w.run(5);
  expect(w.sign() == "###.." && battery.minutes < 0, "a gauge that takes its cells for others isn't believed: its voltage has to do [%s]", w.line().c_str());
  w.battery.told = true;
  w.battery.asked = 0;
  w.run(3);
  expect(battery.minutes > 0, "a pack that is set up again: the hours are back");
  w.fpga.lose();                                        // the FPGA's configuration
  s = w.until([&] { return !w.pin[PWR_EN]; }, 5);
  expect(s >= 0, "FPGA gone: all off after %.2f s", s);
  s = w.until(eyes, 10);
  expect(s >= 0 && s < 4, "and a picture again after another %.1f s", s);
  number("fpga_back_s", s);
  w.run(11);
  w.supply_broken = true;
  w.run(2);
  expect(!w.pin[POD_L_PWR] && !w.pin[CORE_EN], "a supply fails: the rest is switched off");
  w.supply_broken = false;
  s = w.until(eyes, 20);
  expect(s >= 0, "back after %.1f s", s);
  for (bool late : {false, true}) {
    w.run(11);
    w.press(3, 1.2);
    w.run(3);
    w.press(3, 1.2);
    w.until([&] { return late ? w.pin[CRESET_N] : w.good(); }, 3);
    w.run(late ? 0.05 : 0.003);
    w.supply_broken = true;
    w.run(0.001);
    w.supply_broken = false;
    s = w.until(eyes, 20);
    expect(s >= 0 && s < 3, "a supply gives way for a millisecond %s: a picture after %.1f s", late ? "while the FPGA loads" : "just before the FPGA is let go", s);
  }
  return w.finish();
}

// What nobody looks at sleeps, so that the battery lasts longer: the cameras with the heat alone in the picture or flipped up, the thermal core without any heat
static int saves() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.begin();
  w.run(5);
  auto send = [&] { return w.camera[0].sends() + w.camera[1].sends(); };
  auto rear = [&] { w.press(2, 0.15); w.run(0.1); };
  double all = w.battery.watts, s;
  int minutes = battery.minutes;
  w.press(2, 1.2);                                      // with the infrared light
  w.run(1);
  expect(w.lamp_watts() > 0, "infrared light on");
  for (int i = 0; i < 3; i++) rear();
  expect(w.text(170) == "THERMAL" && w.lamp_watts() == 0, "the heat alone: the infrared light goes off at once, for nobody sees by it [%s]", w.line().c_str());
  s = w.until([&] { return !send(); }, 10);
  expect(s > 4 && s < 6, "the cameras sleep %.1f s later", s);
  w.run(10);
  expect(w.core.alive() && w.drawing(0) && w.drawing(1) && w.text(312).empty(), "the heat goes on, and nothing is said to be out [%s]", w.line().c_str());
  number("without_cameras_w", all - w.battery.watts);
  expect(all - w.battery.watts > 1.4, "%.1f W instead of %.1f", w.battery.watts, all);
  w.run(8);
  expect(battery.minutes > 1.15 * minutes, "and the hours say so: %d minutes instead of %d", battery.minutes, minutes);
  w.press(2, 0.15);
  s = w.until([&] { return w.both(); }, 3);
  number("scene_back_s", s);
  expect(s >= 0 && s < 0.35, "one press further: the cameras' pictures are back after %.2f s [%s]", s, w.line().c_str());
  w.run(1);
  expect(w.lamp_watts() > 0 && w.text(170) == "NO HEAT", "and the infrared light with them [%s]", w.line().c_str());
  w.press(2, 1.2);
  w.run(50);
  expect(w.core.power, "no heat for 50 s: the thermal core still waits");
  s = w.until([&] { return !w.core.power; }, 20) + 52;
  expect(s > 58 && s < 66, "it is off after %.0f s", s);
  w.run(15);
  number("without_core_w", all - w.battery.watts);
  expect(w.both() && w.text(312).empty() && all - w.battery.watts > 1.2, "the picture goes on with %.1f W, and nothing is said to be out [%s]", w.battery.watts, w.line().c_str());
  w.press(1, 0.15);                                     // aim mode wants its outline
  w.run(1);
  expect(w.both() && w.text(170) == "AIM" && w.text(312) == "HEAT WAKES", "aim mode: the scene stays, and the line says that the heat comes [%s]", w.line().c_str());
  s = w.until([&] { return w.core.alive(); }, 10) + 1;
  number("heat_back_s", s);
  expect(s < 4.5, "it is there after %.1f s", s);
  w.run(4);
  w.heat_off();
  w.run(2);
  expect(w.core.sync_mode == 2 && w.core.flat_mode == 0 && w.heat_off() < Goggle::SPARE && w.text(312).empty(), "it has been told everything again, and its pictures come when they are due [%s]", w.line().c_str());
  w.press(1, 0.15);
  s = w.until([&] { return !w.pin[CORE_EN]; }, 70);
  expect(s > 55, "out of aim mode: off again after %.0f s", s);
  w.press(2, 0.15);                                     // just when it goes off
  s = w.until([&] { return w.core.alive(); }, 10);
  expect(s >= 0 && s < 5, "and heat is wanted that very moment: there after %.1f s", s);
  w.run(3);
  expect(w.text(170) == "HEAT" && w.text(312).empty(), "[%s]", w.line().c_str());
  w.head.flip(w.t, 130, 0.5);
  s = w.until([&] { return !send(); }, 10);
  expect(s > 4 && s < 7 && w.core.power, "flipped up: the cameras sleep after %.1f s, the thermal core doesn't", s);
  w.run(5);
  w.head.flip(w.t, 0, 0.4);
  s = w.until([&] { return w.both(); }, 3);
  number("down_again_s", s);
  expect(s >= 0 && s < 0.8, "flipped down in 0.4 s: everything is there %.2f s after it began", s);
  w.run(2);
  for (int i = 0; i < 3; i++) rear();
  w.until([&] { return !send(); }, 10);
  w.light[0] = w.light[1] = 4000;                       // somebody switches the lights on, and nobody measures that
  w.run(5);
  w.press(1, 0.15);
  s = w.until([&] { return w.both() && !light_is_night(); }, 5);
  expect(s >= 0 && s < 1.5, "the cameras sleep through the change to daylight: the right picture after %.2f s", s);
  w.press(1, 0.15);
  w.run(0.5);
  w.light[0] = w.light[1] = 8;
  w.socket = 5;                                         // a computer wants to speak with the thermal core
  rear();
  w.run(75);
  expect(w.text(170) == "NO HEAT" && w.core.power && w.pin[USB_SEL], "with a computer at the socket the thermal core stays awake [%s]", w.line().c_str());
  w.socket = 0;
  s = w.until([&] { return !w.core.power; }, 5);
  expect(s >= 0, "and sleeps when that is gone: after %.1f s", s);
  w.press(3, 1.2);
  s = w.until([&] { return !w.pin[PWR_EN]; }, 5);
  expect(s >= 0, "switched off meanwhile: off in order after %.2f s", s);
  w.run(2);
  w.press(3, 1.2);
  s = w.until([&] { return w.both(); }, 5);
  w.run(8);
  expect(s >= 0 && w.core.alive() && w.text(170) == "NO HEAT" && w.text(312).empty(), "on again after %.2f s, and the thermal core starts with it, though no heat is shown [%s]", s, w.line().c_str());
  return w.finish();
}

// Does the sign tell the truth about the hours left, at once and calmly? Then the warning, and the end
static int battery_runs_out() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  auto truth = [&] { return w.battery.lasts() / 60; };
  auto watched = [&](const char *when, int seconds, int changes_at_most) {
    double off = 0;
    int changes = 0, was = battery.minutes;
    for (int i = 0; i < seconds; i++, was = battery.minutes) {
      w.run(1);
      off = std::max(off, fabs(battery.minutes / truth() - 1));
      changes += battery.minutes != was;
    }
    expect(off < 0.12 && changes <= changes_at_most, "%s it says %d:%02d, all the time within %.0f %% of the truth, with %d changes in %d s", when,
           battery.minutes / 60, battery.minutes % 60, 100 * off, changes, seconds);
  };
  w.start();
  w.run(0.2);
  w.press(3, 1.2);
  w.until([&] { return w.both(); }, 5);
  w.run(5);                                             // until the thermal core runs, too, and has moved its shutter
  watched("full,", 60, 2);
  number("minutes_when_full", battery.minutes);
  keep.power = 3;                                       // the flood light at its brightest
  w.press(2, 1.2);
  w.run(5);
  watched("with the flood light", 40, 2);
  w.press(2, 1.2);
  w.run(5);
  watched("without it", 40, 2);
  w.battery.left = 0.45;
  w.run(2);
  watched("less than half full,", 10, 1);
  w.battery.last(31 * 60, w.battery.watts);
  w.run(2);
  expect(!battery.low, "31 minutes left: no warning yet");
  double s = w.until([&] { return battery.low; }, 200);
  expect(s >= 0 && fabs(truth() - 30) < 4, "warned with %d minutes left, in truth %.0f", battery.minutes, truth());
  int on = 0, off = 0;
  for (int i = 0; i < 40; i++) { w.run(0.1); (w.sign()[0] == '#' ? on : off)++; }
  expect(on > 12 && off > 12, "its sign blinks");
  w.battery.last(8 * 60, w.battery.watts);
  w.press(2, 1.2);                                      // the flood light now would leave no more than 5.3 V
  w.run(10);
  expect(w.both() && w.lamp_watts() < 1, "8 minutes before the end the flood light gets no more than %.1f W, and the goggle goes on with %.2f V", w.lamp_watts(), w.battery.volts());
  w.press(2, 1.2);
  w.run(1);
  w.battery.last(60, w.battery.watts);
  double least = 9;
  s = w.until([&] { return least = std::min(least, w.battery.volts()), !w.pin[PWR_EN]; }, 400);
  expect(s > 0 && least > 5.3, "switched off in order after another %.0f s, at %.2f V", s, least);
  number("empty_volts", least);
  w.run(2);
  expect(!keep.on, "and it stays off");
  w.battery.left = 1;
  w.press(3, 1.2);
  s = w.until([&] { return w.both(); }, 5);
  expect(s >= 0, "with a new battery both keys switch it on: %.2f s", s);
  int from = battery.minutes, to = from;
  for (int i = 0; i < 100; i++) {
    w.run(0.1);
    from = std::min(from, battery.minutes);
    to = std::max(to, battery.minutes);
  }
  expect(from > 0 && to - from <= 20, "and the hours stay as they are while the thermal core still starts: %d to %d minutes", from, to);
  return w.finish();
}

// Its plug is pulled in the middle of everything, and in the middle of a record in the flash. "again" goes on with the same flash
static int pulled() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.begin();
  w.press(2, 0.15);
  w.run(8);
  w.press(2, 0.15);
  int written = w.writes;
  for (double end = w.t + 10 * SECOND; w.writes < written + 2 && w.t < end;) w.run(2e-5);
  expect(w.writes == written + 2, "the plug is pulled while a record is half written");
  std::ofstream(given["save"], std::ios::binary).write((const char *)w.keep.data(), (std::streamsize)w.keep.size());
  return w.finish();
}

// With "used" the flash is almost full, as after many evenings, so a few changes are enough to see a page being erased
static int again() {
  Goggle w;
  w.wraps = 4294967296.0;                               // its clock begins at nothing, as the real chip's does
  w.light[0] = w.light[1] = 8;
  bool used = given.count("used");
  if (used) {
    constexpr size_t EACH = 32, PAGE = PORT_PAGE / EACH;                        // app/keep.c: a number, the settings, and a check
    uint32_t newest[EACH / 4] = {}, r[EACH / 4];
    for (size_t i = 0; i < w.keep.size(); i += EACH) {
      memcpy(r, &w.keep[i], EACH);
      if (r[0] != ~0u && r[0] >= newest[0] && r[EACH / 4 - 1] == crc32(r, EACH - 4)) memcpy(newest, r, EACH);
    }
    for (size_t i = 0; i < 2 * PAGE - 3; i++) {
      newest[0]++;
      newest[EACH / 4 - 1] = crc32(newest, EACH - 4);
      memcpy(&w.keep[(i + PAGE) % (2 * PAGE) * EACH], newest, EACH);
    }
    uint8_t *half = &w.keep[(PAGE - 3) * EACH];         // the next one was half written when the battery was pulled, and one of its pieces is spoiled
    std::fill_n(half, 3 * EACH, 0xff);
    newest[0]++;
    memcpy(half, newest, 16);
    for (size_t i = 16; i < 24; i++) half[i] = (uint8_t)w.random();
    w.torn.insert((size_t)(half - w.flash.begin()) + 16);
    w.erasing = 1.2 * SECOND;                           // 50 times too long: whoever reads the calibration meanwhile is sure to be caught
  }
  w.start();
  double s = w.until([&] { return w.both(); }, 5);
  expect(s >= 0, "a new battery: it comes on by itself after %.2f s", s);
  expect(battery.minutes > 0, "and its hours stand there with the first picture");
  expect(keep.mode == MODE_HOT, "with what was set before (mode %d)", keep.mode);
#ifdef CHIP
  expect(!used || w.micro->spoiled > 0, "a spoiled piece of the flash is skipped, although the processor calls out each time it is read");
#endif
  w.run(7);
  int changes = used ? 6 : 150;
  for (int i = 0; i < changes; i++) {
    w.press(2, 0.12);
    w.wait(5.4);
  }
  expect(w.erases >= 1 && w.erases <= 3, "%d changes later the flash was erased %d times", changes, w.erases);
  expect(w.complaints.count.empty(), "and nothing was treated wrongly meanwhile");
  struct keep want = keep;
  w.start();
  w.run(0.05);
  expect(!memcmp(&want, &keep, sizeof want), "and the last one is there");
  w.complaints.count.clear();
  return w.finish();
}

static int cold() {
  Goggle w;
  w.air = w.board = w.pods = w.battery.celsius = -40;
  w.led = -40;
  w.fast = Goggle::SLOWEST;
  w.light[0] = w.light[1] = 8;
  w.start();
  w.press(3, 1.2);
  double s = w.until([&] { return w.both(); }, 5);
  expect(s >= 0 && s < 2, "at -40 degrees a picture after %.2f s, if the screens can do it", s);
  w.wait(300);
  expect(w.both() && w.screen[0].level == 4 && w.sign() == "###..", "five minutes later all is well [%s]", w.sign().c_str());
  // In the frost the flood light pulls the battery's voltage down a long way. When little is left the light has to give way, not the goggle
  double load = w.battery.watts, least = 9, shines = 9, amperes = 0;
  w.battery.celsius = -36;                              // what it loses inside keeps it above the air: mechanical/heat/cold.json
  keep.power = 3;
  w.press(2, 1.2);
  w.run(5);
  expect(fabs(w.lamp_watts() - 2.8) < 0.01, "a full battery in the frost: the flood light gets its %.1f W", w.lamp_watts());
  w.each_ms = [&] { amperes = std::max(amperes, w.battery.watts / w.battery.volts()); };
  keep.lamp = 2;                                        // both, switched off and on. The voltage only sinks once they shine, and the pack's limiter waits for nobody
  w.battery.greed = 1.145;
  w.rail = 3.36;
  for (double minutes : {240, 200, 160, 120}) {
    w.press(2, 1.2);
    w.battery.last(minutes * 60, load * 1.145);
    w.run(1);
    w.press(2, 1.2);
    w.run(1);
    core_flat();
    w.run(2);
  }
  expect(amperes < Battery::LIMIT && w.both(), "both lights switched on in the frost, with less and less in the battery, and the shutter moves: no more than %.2f A", amperes);
  keep.lamp = 0;
  w.battery.greed = 1;
  w.rail = 3.398;
  w.run(1);
  w.each_ms = [&] { least = std::min(least, w.battery.volts()); };
  for (double minutes : {75, 45, 33, 4}) {
    w.battery.last(minutes * 60, load);
    w.run(4);
    double jumps = 0;
    least = 9;
    for (int i = 0; i < 40; i++) {
      double was = w.lamp_watts();
      w.run(0.1);
      jumps = std::max(jumps, fabs(w.lamp_watts() - was));
    }
    expect(w.both() && w.lamp_watts() < shines && least > Battery::EMPTY - 0.05, "%.0f minutes before the end it gets %.2f W, and the goggle goes on with %.2f V", minutes, w.lamp_watts(), w.battery.volts());
    expect(jumps < 0.02, "and it doesn't flicker: at most %.3f W from one tenth of a second to the next", jumps);
    shines = w.lamp_watts();
  }
  return w.finish();
}

static int pack() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  auto seen = [&] {                                     // of 40 looks in four seconds
    int n = 0;
    for (int i = 0; i < 40; i++) w.run(0.1), n += w.text(312) == "BATTERY HOT";
    return n;
  };
  auto to = [&](double celsius, double seconds) { for (double from = w.battery.celsius, i = 1; i <= seconds; i++) w.battery.celsius = from + (celsius - from) * i / seconds, w.run(1); };
  w.battery.celsius = -30;
  w.begin();
  w.run(3);
  expect(!seen(), "a battery at -30 degrees: no warning [%s]", w.line().c_str());
  to(-15, 450);                                         // brought into a warm room: 2 K a minute
  expect(!battery.hot, "warmer by 15 K in 450 s: none");
  w.battery.celsius = 40;
  w.run(3);
  int n = seen();
  expect(n > 10 && n < 30, "warmer by 55 K at once: it warns, seen in %d of 40 looks", n);
  w.run(240);
  expect(!seen(), "four minutes later at the same 40 degrees: no more");
  to(59.5, 700);
  expect(!seen(), "a hot day, slowly to 59.5 degrees: none");
  w.battery.celsius = 61;
  w.run(3);
  expect(seen() > 10, "at 61 degrees it warns");
  w.press(4, 1.2);                                      // into the settings
  w.run(0.2);
  expect(w.text(66) == "LIGHT: FLOOD" && seen() > 10, "in the settings, too [%s]", w.line().c_str());
  w.battery.celsius = 58;
  w.run(8);
  expect(seen() > 10, "at 58 still");
  w.battery.celsius = 56;
  w.run(3);
  expect(!seen(), "at 56 no longer");
  return w.finish();
}

static int hot() {                                      // without the thermometers beside the screens, by what it reckons from the housing
  Goggle w;
  w.screen[0].air.there = w.screen[1].air.there = false;
  w.fast = Goggle::FASTEST;
  w.light[0] = w.light[1] = 8;
  auto is = [&](double housing, double chips) { w.air = housing - 24; w.board = w.pods = w.led = housing; w.chips = chips; };
  auto on = [&] { w.press(3, 1.2); w.run(3); return w.both() ? w.screen[0].level : -1; };
  auto off = [&] { w.press(3, 1.2); w.run(5); };
  auto change = [&] { w.start(); w.run(0.2); };         // of the battery
  int least = 9;
  auto lit = [&](double seconds) { w.press(2, 1.2); least = 9; for (int i = 0; i < seconds / 5; i++) { w.wait(5); least = std::min(least, w.screen[0].level); } };
  w.imu.thermometer = 15;                               // that much too high, the most that its maker allows
  is(61, 0);                                            // a hot night
  w.begin();
  int before = w.screen[0].level;
  keep.lamp = 2;                                        // both lights as strong as they get: then their thermistor tells of nothing but them
  keep.power = 3;
  w.wait(200);
  off();
  is(61, 0);                                            // an hour later
  on();
  lit(600);
  expect(w.lamp_watts() > 0.5 && w.led > 70 && w.pods < 64 && least == before, "screens at %.0f degrees aren't dimmed because of the lights, which are at %.0f, step %d", w.pods, w.led, least);
  off();
  is(50, 14);
  w.led = 75;
  expect(!w.pin[PWR_EN], "off, and a new battery while the lights are still at %.0f degrees", w.led);
  change();
  on();
  lit(300);
  expect(w.lamp_watts() > 0.5 && w.both() && least >= before - 1 && w.screen[0].level == before, "with that one and the lights on again no lower than step %d, and %d after five minutes", least, w.screen[0].level);
  w.press(2, 1.2);
  off();
  is(58, 14);
  change();
  int quick = on();
  expect(quick == before, "a new battery in a warm goggle without the lights: step %d at once", quick);
  w.imu.thermometer = -15;                              // as if it were another goggle
  is(50, 14);
  w.wait(200);
  off();
  is(70, 0);                                            // that lay in the sun for hours
  int sun = on();
  expect(sun >= 0 && sun < before, "on again at %.0f degrees: dimmed at once from step %d to %d", w.board, before, sun);
  w.air = 51;
  w.board = 75;
  w.wait(600);
  expect(w.both() && w.screen[0].level == 0, "at %.0f degrees they are at their lowest", w.pods);
  return w.finish();
}

static int in_the_sun(bool beside) {                     // with the thermometers beside the screens, and without
  Goggle w;
  w.screen[0].air.there = w.screen[1].air.there = beside;
  w.fast = Goggle::FASTEST;
  w.light[0] = w.light[1] = 1e6;
  w.imu.thermometer = -15;                              // that much too low, and it has never run, so it doesn't know that yet
  w.air = 47;                                           // the hottest hour of the hot dry day, and it lay in the sun, dark
  w.sun = 1;
  w.board = w.led = w.air + 19;
  w.pods = w.air + 23;
  auto runs = [&](double at_most) {                     // seconds until it goes dark by itself, or -1
    double from = w.t;
    while (w.t - from < at_most * SECOND) if (w.wait(5); !w.both()) return (w.t - from) / SECOND;
    return -1.0;
  };
  auto on = [&] { w.press(3, 1.2); w.run(3); return w.both(); };
  w.start();
  w.run(0.2);
  bool lit = on();
  expect(lit && !light_is_night(), "on by day, in the sun and %.0f degrees, the screens at %.0f", w.air, w.pods);
  double from = w.t, warned = -1;
  while (warned < 0 && w.both() && w.t - from < 900 * SECOND) if (w.wait(5); w.both() && w.text(312) == "TOO HOT") warned = (w.t - from) / SECOND;
  int step = w.screen[0].level;
  double dark = runs(1800);
  double most = beside ? 77 : 80.5;
  expect(warned >= 0 && dark > 60 && w.pods < most && (!beside || w.pods > 75), "TOO HOT after %.0f s, the screens at step %d. %.0f s later it goes dark by itself, at %.1f degrees", warned, step, dark, w.pods);
  number("warned_s", warned);
  number("dark_s", dark);
  number("dark_at", w.pods);
  w.run(1);
  lit = on();
  expect(lit && w.text(312) == "TOO HOT", "a press of the keys brings it back, to tell why");
  dark = runs(60);
  expect(dark > 4 && dark < 20 && w.pods < most + 0.5, "and dark again after %.0f s, at %.1f degrees", dark, w.pods);
  w.sun = 0;                                            // the night after it, as hot as it ever has to work in
  w.light[0] = w.light[1] = 8;
  w.air = 49;
  w.wait(1200);
  lit = on();
  dark = runs(3600);
  expect(lit && dark < 0 && light_is_night() && w.text(312) == "TOO HOT", "by night it stays on in %.0f degrees, the screens at %.0f and step %d", w.air, w.pods, w.screen[0].level);
  return w.finish();
}
static int sun() { return in_the_sun(true); }
static int reckons() { return in_the_sun(false); }

// The thermometers beside the screens: what they say counts, one is enough, and a goggle without them goes on as well
static int beside() {
  Goggle w;
  w.light[0] = w.light[1] = 1e6;
  w.sun = 0;
  w.air = 24;
  w.board = w.led = 48;
  w.vapour = 0.05;                                      // the sun stands on the eyepieces alone, and the housing knows nothing of it
  auto hot = [&](double degrees) { w.pods = degrees; w.each_ms = [&w, degrees] { w.pods = degrees; }; };
  hot(65);
  w.begin();
  Air &left = w.screen[0].air, &right = w.screen[1].air;
  double s = w.until([&] { return w.screen[0].level == 3 && w.screen[1].level == 3; }, 10);
  expect(s >= 0 && left.fetched > 1 && right.fetched > 1 && !light_is_night(), "in the sun the screens have %.0f degrees, the housing %.0f: dimmed to step %d. Asked %d and %d times", w.pods, w.board, w.screen[0].level, left.fetched, right.fetched);
  expect(w.text(312) == "", "no warning by day up to 70 degrees [%s]", w.line().c_str());
  left.there = false;
  hot(71);
  s = w.until([&] { return w.text(312) == "TOO HOT"; }, 20);
  w.run(2);
  expect(s >= 0 && w.both() && w.screen[0].level == 0, "only the right one answers: TOO HOT at %.0f degrees after %.1f s", w.pods, s);
  hot(66);
  w.wait(15);
  int step = w.screen[0].level;
  right.garbled = true;
  hot(20);
  w.wait(75);
  int kept = w.screen[0].level, starts = w.screen[0].starts + w.screen[1].starts;
  expect(w.both() && step == 2 && kept == 3 && starts == 2, "neither does: its own reckoning goes on from there, slowly, from step %d to %d after a minute, and no screen is taken for broken", step, kept);
  right.garbled = false;
  s = w.until([&] { return w.screen[0].level == keep.bright; }, 20);
  expect(s >= 0 && w.text(312) == "", "it is back: as bright as it is set after %.1f s, step %d", s, w.screen[0].level);
  left.there = true;
  auto again = [&](double vapour) { w.vapour = vapour; w.press(3, 1.2); w.run(5); w.press(3, 1.2); w.run(3); };
  again(1);
  w.run(5);
  expect(w.both() && w.text(312) == "", "on again, with 4 %% of relative humidity beside the screens: nothing to say");
  again(3.5);
  s = w.until([&] { return w.text(312) == "DAMP"; }, 10);
  double gone = w.until([&] { return w.text(312) == ""; }, 70);
  expect(s >= 0 && gone > 40 && gone < 61, "and with 15 %%: DAMP, for the first minute, %.0f s", s + gone + 3);
  return w.finish();
}

static int lamps() {
  Goggle w;
  w.air = 30;
  w.board = w.pods = 50;
  w.light[0] = w.light[1] = 8;
  w.begin();
  keep.lamp = 2;
  keep.power = 3;
  w.press(2, 1.2);
  w.run(0.5);
  expect(fabs(w.lamp_watts() - 4.2) < 0.01, "both lights at full power: %.2f W", w.lamp_watts());
  double most = 0;
  w.each_ms = [&] { most = std::max(most, w.led); };
  w.run(400);
  expect(most < 92 && w.lamp_watts() > 0.5, "they get no warmer than %.0f degrees, and settle at %.1f W and %.0f degrees", most, w.lamp_watts(), w.led);
  w.led = 97;
  w.run(0.3);
  expect(w.lamp_watts() == 0, "off above 95 degrees");
  w.led = 60;
  w.run(0.3);
  expect(w.lamp_watts() > 3, "and on again when they have cooled");
  w.led = -1000;
  w.run(0.5);
  expect(fabs(w.lamp_watts() - 1.26) < 0.05, "without a thermistor a third: %.2f W", w.lamp_watts());
  w.led = 40;
  static const double share[4] = {0.03, 0.1, 0.3, 1};
  for (int i = 0; i < 4; i++) {
    keep.power = (uint8_t)i;
    w.run(0.3);
    expect(fabs(w.lamp_watts() / 4.2 / share[i] - 1) < 0.02, "%.0f %%: %.3f W, current at %.0f %%, on for %.0f %% of the time", 100 * share[i], w.lamp_watts(), 100 * w.level[0], 100 * w.fpga.lamp(0));
  }
  w.battery.greed = 1.145;                              // a hungry goggle with both lights, down to the last drop: the pack's limiter must never cut it off
  w.rail = 3.36;                                        // and its chip measures too much
  double amperes = 0, dimmest = 9;
  w.each_ms = [&] { amperes = std::max(amperes, w.battery.watts / w.battery.volts()); };
  for (double left = 0.5; left > 0.215; left -= 0.01) {
    w.battery.left = left;
    w.run(1);
    if (w.both()) dimmest = std::min(dimmest, w.lamp_watts());
  }
  expect(amperes < Battery::LIMIT && dimmest > 1.8 && dimmest < 3.5, "battery nearly empty: no more than %.2f A, for which the lights are dimmed to %.1f W", amperes, dimmest);
  for (double left = 0.215; left > 0 && w.both() && w.lamp_watts() > 0.2; left -= 0.004) {
    w.battery.left = left;
    w.run(1);
  }
  expect(w.both() && w.lamp_watts() < 0.2 && amperes < Battery::LIMIT, "at last to %.1f W, with which the goggle goes on at %.2f V", w.lamp_watts(), w.battery.volts());
  number("most_amperes", amperes);
  w.battery.white = 1;                                  // now with all white screens too, that get brighter and darker while the thermal core's shutter moves
  w.air = 0;
  w.board = w.pods = 20;                                // and that aren't dimmed because they are hot
  w.battery.left = 0.4;
  w.press(3, 1.2);                                      // off and on again, as with another battery
  w.run(3);
  w.press(3, 1.2);
  w.run(8);
  w.press(2, 1.2);
  amperes = 0;
  int flats = w.core.flats, asked = 0, brightest = 0, last = 0;
  static const int wish[] = {7, 3, 6, 7, 5, 7, 0, 7};
  for (double left = 0.4; left > 0.17; left -= 0.004) {
    keep.bright = (uint8_t)wish[asked % 8];
    w.battery.left = left;
    w.run(asked % 3 ? 0.4 : 0.01);
    core_flat();
    asked++;
    w.run(1.6);
    if (wish[(asked - 1) % 8] == 7) brightest = std::max(brightest, last = w.screen[0].level);
  }
  expect(amperes < Battery::LIMIT, "all white screens, step after step, and %d flat fields: no more than %.2f A", w.core.flats - flats, amperes);
  expect(w.core.flats - flats == asked, "none of the %d flat fields was left out", asked);
  expect(brightest == 7 && last < 7 && last > 3, "of the steps 0 to 7 there is %d as long as the battery isn't nearly empty, and %d at last", brightest, last);
  number("most_amperes_white", amperes);
  w.battery.greed = 1;
  w.battery.white = 0;
  w.rail = 3.398;
  keep.bright = 4;
  w.battery.left = 1;
  w.each_ms = [] {};
  w.run(5);
  w.light[0] = w.light[1] = 3e4;                        // by day the exposure must be a whole number of pulses while they are dimmed
  keep.power = 0;
  w.run(4);
  int pulse = w.camera[0].whole() / 25;
  expect(!light_is_night() && w.camera[0].shown.rows % pulse == 0, "exposure of %d rows with pulsed lights, one every %d", w.camera[0].shown.rows, pulse);
  return w.finish();
}

// The chip measures by its own supply, and its pulses are as high, but on board A that isn't 3.3 V. And FLIR's own software reaches the thermal core through the
// USB-C socket, but only while no more stands there than FLIR allows
static int volts() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.begin();
  w.battery.gauge = false;
  w.press(2, 1.2);
  for (double rail : {3.36, 3.44}) {
    w.rail = rail;
    w.battery.left = 0.6;
    w.run(8);
    w.led = 84;                                         // then the light may take little more than a quarter of its current
    w.run(0.3);
    double v = w.battery.volts(), share = 0.43 + 0.34 * (v - 7.1) / 0.6, light = 1 - 0.8 * (w.led - 70) / 15;                    // app/battery.c when the gauge is silent, and app/lamps.c
    expect(fabs(battery.share - share) < 0.08, "supply of %.2f V: battery of %.2f V taken for %.0f %% full, it should be %.0f", rail, v, 100 * battery.share, 100 * share);
    expect(fabs(w.level[0] - light) < 0.025, "and light of %.0f degrees dimmed to %.3f, it should be %.3f", w.led, w.level[0], light);
  }
  w.battery.gauge = true;
  w.press(2, 1.2);
  expect(!w.pin[USB_SEL], "nothing in the USB-C socket: it leads to the microcontroller");
  for (auto [there, leads] : {std::pair{5.0, true}, {5.5, false}, {4.5, true}, {5.3, false}, {5.1, true}, {4.1, false}}) {
    bool early = false;
    for (double v = 0; v < there; v += 0.1) {           // it rises within half a tenth of a second, through what would suit
      w.socket = v;
      w.run(0.001);
      early |= w.pin[USB_SEL];
    }
    w.socket = there;
    w.run(0.4);
    expect(w.pin[USB_SEL] == leads && !early, "%.1f V there: it leads to the %s%s", there, w.pin[USB_SEL] ? "thermal core" : "microcontroller", early ? ", and did before that stood still" : "");
    w.socket = 0;
    w.run(0.1);
  }
  w.socket = 5;
  w.run(0.4);
  w.press(3, 1.2);
  w.run(3);
  expect(!w.pin[USB_SEL] && !w.pin[CORE_EN], "switched off: back to the microcontroller");
  w.press(3, 1.2);
  w.run(8);
  bool led = w.pin[USB_SEL];
  w.fpga.lose();
  w.run(0.1);
  w.socket = 5.5;
  w.until([&] { return !w.pin[PWR_EN]; }, 5);
  expect(led && w.complaints.count.empty(), "the FPGA fails, and a charger is plugged in while everything is being switched off: that doesn't reach the core");
  return w.finish();
}

// The sensor's zero is off by almost a degree per second at first, and wanders while the goggle warms up
static int gyro() {
  Goggle w;
  w.board = 5;
  w.air = 5;
  w.light[0] = w.light[1] = 8;
  w.start();
  w.run(0.2);
  w.press(3, 1.2);
  double from = w.t;
  for (double s : {3.0, 5.0, 10.0, 20.0, 60.0, 300.0, 900.0}) {
    w.to(from + s * SECOND);
    double o = w.zero_off();
    printf("    %4.0f s after the start: off by %.3f degrees per second\n", s, o);
    if (s == 10) { expect(o < 0.3, "after 10 s on a head: %.2f degrees per second", o); number("zero_off_10s", o); }
    if (s == 60) { expect(o < 0.15, "after a minute: %.2f", o); number("zero_off_60s", o); }
    if (s == 900) { expect(o < 0.15, "after a quarter of an hour, %.0f degrees warmer: %.2f", w.board - 5, o); number("zero_off_900s", o); }
  }
  expect(w.writes <= 8, "meanwhile %d records were written to the flash, which wears out", w.writes / 4);
  return w.finish();
}

// Keys, flips, light and faults as they come. In the quiet after each storm everything has to be there again, now and then with a key that stays down
static int chance() {
  Goggle w;
  int seed = atoi(given["seed"].c_str());
  std::mt19937 dice((unsigned)seed);
  auto roll = [&](int n) { return (int)(dice() % (unsigned)n); };
  auto between = [&](double a, double b) { return a + (b - a) * dice() / 4294967296.0; };
  w.wraps = between(1, 400) * SECOND;
  w.fast = seed % 2 ? Goggle::SLOWEST : Goggle::FASTEST;
  w.light[0] = w.light[1] = 8;
  w.begin();
  int lost = 0, seen_off = 0, stuck = 0, dozed[2] = {0, 0};
  double worst = 0;
  double shines = 0, shone = 0;
  w.each_ms = [&] { shone = std::max(shone, shines = w.lamp_watts() > 0 && !w.drawing(0) && !w.drawing(1) ? shines + 1 : 0); };
  for (int storm = 0; storm < 40; storm++) {
    std::string what;
    if (storm % 5 == 4) {                               // now and then what isn't shown sleeps when the storm comes (D-151)
      bool heat = storm % 10 == 9;
      keep.mode = heat ? MODE_NO_HEAT : MODE_ONLY_HEAT;
      w.run(heat ? 62 : 6);
      dozed[heat] += heat ? core_rests() : cameras_rests();
    }
    for (int i = 0; i < 14; i++) {
      int e = roll(2);
      switch (roll(9)) {
        case 0: case 1: case 2: { int k = roll(3); w.keys[k] ^= 1; what += "FRL"[k]; break; }
        case 3: { double a = roll(3) ? roll(2) * 130 : between(-60, 90); w.head.flip(w.t, a, between(0.2, 1)); what += " flip " + std::to_string((int)a); break; }
        case 4: w.light[0] = pow(10, between(-1, 6)); w.light[1] = w.light[0] * between(0.3, 3); what += " light"; break;
        case 5: w.camera[e].broken = roll(2); w.camera[e].deaf = roll(2); what += " camera"; break;
        case 6: if (roll(2)) { w.screen[e].lost = true; w.screen[e].started = false; } what += " screen"; break;
        case 7: w.core.dead = roll(2); w.core.mute = roll(2); w.imu.dead = !roll(4); w.battery.gauge = roll(2); what += " core"; break;
        case 8: if (!roll(3)) w.fpga.lose(); else if (!roll(3)) w.supply_broken = !w.supply_broken; what += " fpga"; break;
      }
      w.run(between(0.01, 0.7));
    }
    for (int e = 0; e < 2; e++) w.camera[e].broken = w.camera[e].deaf = false;             // but a screen stays lost until it is started anew
    w.core.dead = w.core.mute = w.imu.dead = w.supply_broken = false;
    w.battery.gauge = true;
    int sticks = roll(12);
    for (int k = 0; k < 3; k++) w.keys[k] = k == sticks;
    stuck += sticks < 3;
    w.head.flip(w.t, 0, 0.5);
    w.run(sticks < 3 ? 13 : 3);
    if (!w.pin[PWR_EN] && !keep.on) {
      seen_off++;
      for (int k = 0; k < 2; k++) w.keys[k] = true;
      w.run(1.2);
      for (int k = 0; k < 2; k++) w.keys[k] = k == sticks;
      w.run(0.3);
    }
    auto says = [&](const char *what) { return w.text(312) == what || w.text(312).substr(0, 4) == "NEAR"; };
    // What isn't shown may sleep (D-151): with the heat alone both screens draw without the cameras, without heat the core may be off
    auto there = [&] { return (menu_shows_scene() ? w.both() : w.drawing(0) && w.drawing(1)) && (w.core.alive() || !menu_shows_heat()); };
    double s = w.until([&] { return there() && w.sign().substr(0, 3) == "###" && says(sticks < 3 ? "KEY STUCK" : ""); }, 60);
    worst = std::max(worst, s);
    if (s < 0) { lost++; printf("    storm %d:%s: it doesn't come back [%s]\n", storm, what.c_str(), w.line().c_str()); }
    for (bool &k : w.keys) k = false;
    w.run(0.3);
    if (menu_aims()) { w.press(1, 0.15); w.run(0.3); }
    for (int i = 0; i < 2 && !(menu_shows_scene() && menu_shows_heat()); i++) {           // and both have to come back when somebody looks
      w.press(2, 0.15);
      w.run(0.3);
      if (w.until([&] { return there() && w.sign().substr(0, 3) == "###" && w.text(312) != "HEAT WAKES"; }, 8) < 0) { lost++; printf("    storm %d:%s: what slept doesn't wake [%s]\n", storm, what.c_str(), w.line().c_str()); }
    }
  }
  expect(!lost, "after 40 storms of keys, flips, light and faults everything came back, %.1f s after the quiet at the latest; %d times it had been switched off, %d times a key stayed down. %d storms met sleeping cameras, %d a sleeping core", worst + 3, seen_off, stuck, dozed[0], dozed[1]);
  expect(shone < 1500, "the infrared lights shone for %.0f ms at most while both eyepieces were dark", shone);
  number("back_after_a_storm_s", worst + 3);
  number("core_pulled_up_s", w.pulled / SECOND);
  return w.finish();
}

// All that the FPGA has to do for the microcontroller, in two seconds: start, day, night, longer exposures, stop. It runs with the model of the
// FPGA and with its real code, and sim/run.py looks whether the same things happen at the same times
static int same() {
#ifdef RTL
  struct Real : Setup { RtlChip fpga{*this}; } w;
#else
  struct Real : Setup { FpgaModel fpga{*this}; } w;
#endif
  auto picture = [&] {                                  // on to 8 ms after the next picture's interrupt
    uint32_t last = w.irq_when;
    w.until([&] { return w.irq_when != last; }, 3);
    w.to(w.t - (uint32_t)(w.clock() - w.irq_when) + 0.008 * SECOND);
  };
  auto says = [&](const char *when) {                   // exposure, 2 x 2 pixels and the way round, out of the row that each camera sends before its picture
#ifndef CHIP                                            // whose program may be speaking to the FPGA just now
    bool right = true;
    for (int e = 0; e < 2; e++) {
      w.fpga.begin(READS);
      w.fpga.word(1u << 31 | (FPGA_READ_TAKEN_LEFT + (uint32_t)e));
      uint32_t taken = w.fpga.word(0);
      w.fpga.end();
      right &= taken && taken == w.camera[e].taken;
    }
    expect(right, "%s the FPGA can tell how each camera has taken its picture", when);
#else
    (void)when;
#endif
  };
  w.core.boots = 0.4 * SECOND;                          // so that the thermal core's pictures get into step meanwhile
  w.notes = fopen(given["notes"].c_str(), "w");
  w.light[0] = w.light[1] = 1e4;
  w.head.wobble = w.imu.loud = 0;                       // nothing by chance, and nothing close to where the firmware decides one way or the other
  w.imu.zero[0] = 1;                                    // as if the head turned slowly: exposures of two pictures
  w.imu.zero[1] = w.imu.zero[2] = 0;
  w.start();
  w.run(0.05);
  w.press(3, 0.9);
  picture();                                            // from here on the world goes by the pictures: the finished program begins a little later
  w.run(0.3);
  w.press(1, 0.1);
  double s = w.until([&] { return !keep.night; }, 1);
  expect(s >= 0, "it has found out that it is day");
  w.run(0.25);                                          // until both cameras send again
  picture();
  says("by day");
  w.light[0] = w.light[1] = 1;                          // it gets dark, and the head holds still
  s = w.until([&] { return keep.night; }, 1);
  expect(s >= 0, "and that it is night");
  picture();
  w.run(0.2);
  w.imu.zero[0] = 0.2;                                  // and now of four
  w.run(0.3);
  picture();
  says("at night");
  w.fpga.dump(given["dump"].c_str());
  w.press(3, 0.840);                                    // let go so that it goes off 2 to 7 ms after a picture's interrupt, whenever the keys are looked at: the core's next sync comes after 8.6
  expect(w.drawing(0) && w.drawing(1), "both screens show something");
  s = w.until([&] { return !w.pin[PWR_EN]; }, 2);
  expect(s >= 0, "off after %.2f s", s);
  fclose(w.notes);
  w.notes = nullptr;
  expect(w.complaints.count.empty(), "nothing on the boards was treated wrongly (%zu kinds of complaint)", w.complaints.count.size());
  return wrong != 0;
}

#include "updates.hpp"

int main(int n, char **a) {
  static const std::map<std::string, int (*)()> tests = {{"frames", frames}, {"start", start}, {"night", night}, {"still", still}, {"shot", shot}, {"dusk", dusk}, {"step", step}, {"keys", keys}, {"stuck", stuck}, {"signs", signs}, {"stow", stow},
    {"saves", saves}, {"alone", alone}, {"faults", faults}, {"battery", battery_runs_out}, {"pulled", pulled}, {"again", again}, {"cold", cold}, {"hot", hot}, {"sun", sun}, {"reckons", reckons}, {"beside", beside}, {"pack", pack}, {"lamps", lamps}, {"volts", volts}, {"gyro", gyro}, {"chance", chance}, {"same", same}, {"update", update},
#ifdef CHIP
    {"doze", doze}, {"paints", paints}, {"crash", crash}, {"bench", bench}, {"kit", kit},
#else
    {"speed", speed}, {"cuts", cuts}, {"line", line}, {"refusals", refusals}, {"choice", choice}, {"trial", trial}, {"wire", wire},
#endif
  };
  if (n < 3 || !tests.count(a[1])) { fprintf(stderr, "sim NAME CALIBRATION [key=value ...]\n"); return 2; }
  given["calibration"] = a[2];
  for (int i = 3; i < n; i++) if (char *e = strchr(a[i], '=')) given[std::string(a[i], e)] = e + 1;
  setvbuf(stdout, nullptr, _IOLBF, 0);
  return tests.at(a[1])();
}

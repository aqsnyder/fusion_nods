// How the FPGA comes to its design, whichever way that one is simulated: out of its flash first the small design, here with its real code
// (gateware/rtl/first), and when that one is asked to, a big one from one of the two slots behind it.
#pragma once
#include <memory>

#include "Vfirst.h"
#include "store.hpp"
#include "verilated.h"

// The first design, between the microcontroller's lines and the flash's
struct First {
  Store &store;
  VerilatedContext context;
  Vfirst v{&context};
  bool selected = false, high = false;
  int loads = 0;                                        // the picture that it has asked for
  First(Store &store, bool failed) : store(store) { v.cs_n = 1; v.failed = failed; tick(8); }
  void eval() {
    v.eval();
    if (selected != !v.flash_cs_n) store.select(selected = !v.flash_cs_n);
    if (selected && v.flash_sck && !high) store.rise(v.flash_mosi);
    if (selected && !v.flash_sck && high) { v.flash_miso = store.fall(); v.eval(); }
    high = v.flash_sck;
  }
  void tick(int n) {
    while (n--) {
      v.clk = 1; eval();
      if (v.go && v.enable && !loads) loads = v.pick;
      v.clk = 0; eval();
    }
  }
  void begin() { v.cs_n = 0; eval(); tick(1); }
  uint32_t word(uint32_t out) {
    uint32_t in = 0;
    for (int i = 31; i >= 0; i--) {
      v.mosi = out >> i & 1;
      eval();
      in = in << 1 | v.miso;
      v.sck = 1;
      eval();
      v.sck = 0;
      eval();
    }
    tick(1);
    return in;
  }
  void end() { v.cs_n = 1; eval(); tick(24); }
};

struct Titanium : Chip {
  World &w;
  Store store{w};
  std::unique_ptr<First> first;
  enum { OFF, LOADS_FIRST, FIRST, LOADS, RUNS, STRANGE, LOST } is = OFF;
  double ready = NEVER;
  int slot = 0, loaded = 0;                             // which one is on its way; how often a big design has begun
  static constexpr double FIRST_TAKES = 150 * MS, BIG_TAKES = 250 * MS, GIVES_UP = 41 * SECOND;      // AN 010: six tries, "up to 41 seconds"
  static constexpr double SETTLES = 4.5 * MS;           // from its supplies to its loading, at least: its data sheet, "Power-Up Sequence"
  static constexpr double WAKES = 25;                   // from CDONE until it may be spoken to, at least: the same, "tUSER"
  double done = 0;                                      // when it had loaded
  bool early = false;
  enum port_pace pace = WRITES;
  int words = 0;
  uint32_t address = 0;

  explicit Titanium(World &w) : w(w) { w.chip = this; }
  bool configured() override { return is == FIRST || is == RUNS || is == STRANGE; }
  bool runs() override { return is == RUNS; }
  void power(bool on) override {
    if (on == (is != OFF)) return;
    if (is == RUNS) w.design->power(false);
    first.reset();
    if (on) store.supplied();
    is = on ? LOADS_FIRST : OFF;
    slot = 0;
    ready = on ? w.t + (w.bought ? 0 : kind(0) == BIG_DESIGN ? BIG_TAKES : FIRST_TAKES) : NEVER;
    if (on && !w.bought && w.t - w.good_at < SETTLES) {                         // the kit's has its supplies long since
      w.complaints.say(w.t, "FPGA: let go %.1f ms after its supplies, and it wants %.1f", (w.t - w.good_at) / MS, SETTLES / MS);
      is = LOST;
      ready = NEVER;
    }
  }
  void lose() override {                                // its configuration is gone: all that it held up falls
    if (is == RUNS) w.design->power(false);
    first.reset();
    is = LOST;
    ready = NEVER;
  }
  uint32_t kind(int slot) { return bitstream_kind(&store.bytes[Store::SLOTS[slot]], slot ? 0x600000 : 0x400000); }
  void loads() {
    uint32_t k = kind(slot);
    done = ready;
    ready = NEVER;
    store.asleep = true;                                // the FPGA may send it to sleep when it has loaded itself
    if (k == FIRST_DESIGN || (is == LOADS && !k)) {
      first = std::make_unique<First>(store, is == LOADS);
      is = FIRST;
    } else if (k == BIG_DESIGN) {
      is = RUNS;
      loaded++;
      w.design->power(true);
    } else is = k ? STRANGE : LOST;
  }

  void begin(enum port_pace p) override {
    pace = p;
    words = 0;
    early = configured() && !w.bought && w.t - done < WAKES;
    if (early) w.complaints.say(w.t, "FPGA: spoken to %.0f us after it has loaded, and it wants %.0f", w.t - done, WAKES);
    if (early) return;
    if (is == FIRST) first->begin();
    if (is == RUNS) w.design->begin(p);
  }
  uint32_t word(uint32_t d) override {
    if (early) return ~0u;
    if (is == RUNS) return w.design->word(d);
    if (is != FIRST) return is == STRANGE ? 0 : ~0u;
    if (words++ == 0) address = d;
    if ((address & 0xffffc) == 0x40000 ? pace != PASSES : pace == PASSES) w.complaints.say(w.t, "FPGA: its first design is spoken to at the wrong speed");
    return first->word(d);
  }
  void end() override {
    if (early) { early = false; return; }
    if (is == RUNS) w.design->end();
    if (is != FIRST) return;
    first->end();
    if (!first->loads) return;
    slot = first->loads;
    first.reset();
    store.supplied();                                   // it wakes it by itself
    is = LOADS;
    ready = w.t + (kind(slot) ? BIG_TAKES : GIVES_UP);
  }
  double next() override { return std::min(ready, is == RUNS ? w.design->next() : NEVER); }
  void to(double t) override {
    if (ready <= t) loads();
    else if (is == RUNS) w.design->to(t);
  }
  double lamp(int l) override { return is == RUNS ? w.design->lamp(l) : 0; }
  bool dark(int e) override { return is != RUNS || w.design->dark(e); }
  void serial(uint8_t b) override { if (is == RUNS) w.design->serial(b); }
  void heat(int rows) override { if (is == RUNS) w.design->heat(rows); }
};

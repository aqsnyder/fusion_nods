// Plays the microcontroller: writes and reads over SPI as fast as it may, and watches the sync lines at the FPGA's pins.
#include <cstdint>
#include <cstdio>

#include "Vtop.h"
#include "verilated.h"

static Vtop *top;
static int64_t t = 0;
static int bad = 0;
struct Line { int64_t high = 0, falls = 0, rises = 0, last_fall = -1, last_rise = -1, low_for = 0, high_for = 0, period = 0; bool was = false; };
static Line line[5];                                    // XVS left, right; XHS left, right; the core's sync

static void watch(Line &l, bool v) {
  if (v) l.high++;
  if (v && !l.was) { l.rises++; if (l.last_fall >= 0) l.low_for = t - l.last_fall; if (l.last_rise >= 0) l.period = t - l.last_rise; l.last_rise = t; }
  if (!v && l.was) { l.falls++; if (l.last_rise >= 0) l.high_for = t - l.last_rise; l.last_fall = t; }
  l.was = v;
}

static void clocks(int n) {
  while (n--) {
    top->clk = 1; top->eval();
    top->clk = 0; top->eval();
    t++;
    for (int e = 0; e < 2; e++) { watch(line[e], top->cam_xvs >> e & 1); watch(line[2 + e], top->cam_xhs >> e & 1); }
    watch(line[4], top->core_sync);
  }
}

static uint32_t word(uint32_t out) {                    // SPI mode 0, three clocks to each half of a bit
  uint32_t in = 0;
  for (int i = 31; i >= 0; i--) {
    top->mosi = out >> i & 1;
    clocks(3);
    top->sck = 1;
    in = in << 1 | top->miso;
    clocks(3);
    top->sck = 0;
  }
  return in;
}

static void put(uint32_t a, const uint32_t *d, int n) {
  top->cs_n = 0; clocks(6);
  word(a);
  for (int i = 0; i < n; i++) word(d[i]);
  clocks(6); top->cs_n = 1; clocks(12);
}

static uint32_t get(uint32_t a) {
  top->cs_n = 0; clocks(6);
  word(1u << 31 | a);
  uint32_t d = word(0);
  clocks(6); top->cs_n = 1; clocks(12);
  return d;
}

static void is(const char *what, int64_t got, int64_t want) {
  bool ok = got == want;
  printf("%s %s: %lld%s", ok ? "ok " : "BAD", what, (long long)got, ok ? "\n" : "");
  if (!ok) { printf(", should be %lld\n", (long long)want); bad++; }
}

int main() {
  top = new Vtop;
  top->cs_n = 1;
  top->rst = 1; clocks(10);
  top->rst = 0; clocks(10);
  is("name", get(3), 0x464e4f44);
  const uint32_t timing[] = {22000, 100, 5000, 700, 900};       // frame, cameras, core, screens, in one go
  put(1, timing, 5);
  uint32_t run = 0x01;
  put(0, &run, 1);
  for (auto &l : line) l = Line();
  clocks(3 * 22000);
  for (int i = 0; i < 5; i++) is("sync line stays low without power, clocks high", line[i].high, 0);
  run = 0x51;                                           // the left camera and the core
  put(0, &run, 1);
  for (auto &l : line) l = Line();
  clocks(4 * 22000);
  is("left XVS low for", line[0].low_for, 256);
  is("left XVS every", line[0].period, 22000);
  is("left XHS low for", line[2].low_for, 64);
  is("left XHS every", line[2].period, 1100);
  is("right XVS, clocks high", line[1].high, 0);
  is("right XHS, clocks high", line[3].high, 0);
  is("core's sync high for", line[4].high_for, 256);
  is("core's sync every", line[4].period, 22000);
  uint32_t a = get(0);
  clocks(2 * 22000);
  uint32_t b = get(0);
  is("frames counted", b - a >= 2 && b - a <= 3, 1);
  is("core alive", get(2), 0);
  delete top;
  return bad != 0;
}

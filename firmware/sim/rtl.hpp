// The FPGA's real code (gateware/rtl), clock by clock, in place of the model in fpga_model.hpp. The microcontroller speaks to it over the four
// wires of the SPI, the cameras and screens hang on the wires of the I2C, and all lines that switch something are watched. Only the picture
// itself is left out (rtl/still.sv). Its clock runs a little ahead while words go over the SPI, two microseconds at most.
#pragma once
#include <memory>

#include "Vtop.h"
#include "Vtop___024root.h"
#include "fpga_model.hpp"
#include "verilated.h"

struct RtlChip : Chip {
  World &w;
  VerilatedContext context;
  std::unique_ptr<Vtop> v;
  bool on = false, runs = false;
  double on_at = 0, began = 0;
  int64_t n = 0;                                        // clocks since then
  double spi = 0;                                       // clocks for half a bit
  double edge = 0;                                      // when the SPI's next one is due, in clocks
  bool reads = false;
  uint32_t was = 0;                                     // the lines that switch
  int64_t highs[2] = {}, frame = 0;
  double share[2] = {};
  uint32_t sum[2] = {};
  uint32_t pictures = 0;
  bool whole = false;                                   // the picture before lies whole in the FPGA's memory

  // A device on two wires. It hears what I2cDevice wants to know
  struct Slave {
    I2cDevice *device;
    std::function<bool()> there;
    bool low = false, was_scl = true, was_sda = true, listens = false, first = false;
    int bit = 0;
    uint8_t byte = 0;
    void see(bool scl, bool sda) {
      if (!there()) listens = low = false;
      else if (scl && was_scl && was_sda && !sda) { listens = first = true; bit = 0; low = false; }
      else if (scl && was_scl && !was_sda && sda) { if (listens) device->stop(); listens = low = false; }
      else if (listens && scl && !was_scl) { if (bit < 8) byte = (uint8_t)(byte << 1 | sda); bit++; }
      else if (listens && !scl && was_scl && bit == 8) {
        low = first ? device->start(byte) : device->byte(byte);
        first = false;
        if (!low) listens = false;
      } else if (listens && !scl && was_scl && bit == 9) { bit = 0; low = false; }
      was_scl = scl;
      was_sda = sda;
    }
  } slave[4];
  int up[4][2] = {};                                    // how long each line has been let go: they rise slowly
  int busy = 0;

  explicit RtlChip(World &w) : w(w) {
    w.chip = this;
    for (int b = 0; b < 4; b++) {
      slave[b].device = b < 2 ? &w.camera[b].bus : &w.screen[b - 2].bus;
      slave[b].there = [this, b] { return b < 2 ? v->cam_xclr >> b & 1 : v->pod_en >> (b - 2) & 1; };
    }
  }

  auto &inside() { return *v->rootp; }
#define SIDE(e, what) (e ? inside().top__DOT__path__DOT__side__BRA__1__KET____DOT__path__DOT__##what : inside().top__DOT__path__DOT__side__BRA__0__KET____DOT__path__DOT__##what)

  double now() const { return began + (double)n / CLOCK; }
  bool configured() override { return on && w.t >= on_at + 250 * MS; }

  void power(bool to) override {
    if (to == on) return;
    on = to;
    on_at = w.t;
    if (!on) { lines(0); v.reset(); runs = false; }
  }

  void wake() {                                         // it has loaded itself
    v = std::make_unique<Vtop>(&context);
    v->cs_n = v->uart_rx = v->core_sout = 1;
    v->scl = v->sda = 15;
    for (auto &b : up) b[0] = b[1] = 1000;
    v->rst = 1;
    for (int e = 0; e < 2; e++) SIDE(e, bright) = 0, SIDE(e, whole) = 0;
    inside().top__DOT__path__DOT__core__DOT__comes = 0;
    for (int i = 0; i < 10; i++) { v->clk = 1; v->eval(); v->clk = 0; v->eval(); }
    v->rst = 0;
    runs = true;
    began = std::max(w.t, on_at + 250 * MS);
    n = 0;
    edge = 0;
    was = 0;
    pictures = 0;
    whole = false;
    sum[0] = sum[1] = 0;
  }

  // What each line does when it moves: cameras' supplies and sync, screens, thermal core, interrupt, the screens' first rows
  enum { ON = 0, XVS = 2, POD = 4, RUN = 6, CORE = 8, IRQ = 9, BEGINS = 10 };
  void lines(uint32_t is) {
    uint32_t up = is & ~was, down = ~is & was;
    was = is;
    double t = w.t;
    for (int e = 0; e < 2; e++) {
      if ((up | down) >> (ON + e) & 1) w.camera[e].power(is >> (ON + e) & 1);
      if (down >> (XVS + e) & 1 && SIDE(e, ctrl) >> (4 + e) & 1) w.camera[e].sync();              // it also falls when it is switched off
      if (down >> (RUN + e) & 1 || up >> (RUN + e) & 1) w.screen[e].release(is >> (RUN + e) & 1);
      if ((up | down) >> (POD + e) & 1) w.screen[e].enable(is >> (POD + e) & 1);
      if (up >> (BEGINS + e) & 1) w.note("%s screen begins\t0", w.screen[e].name.c_str());
    }
    if ((up | down) >> CORE & 1) { w.core.lines = is >> CORE & 1; w.note("core's lines\t%d", is >> CORE & 1); }
    if (up >> IRQ & 1) {
      w.irq_waits = true;
      w.irq_when = w.clock(std::min(now(), t));         // not in the future, when the FPGA is ahead
      w.note("interrupt\t0");
    }
  }

  void clock() {
    if (busy) {
      int scl = 0, sda = 0;
      for (int b = 0; b < 4; b++) {
        up[b][0] = v->scl_low >> b & 1 ? 0 : up[b][0] + 1;
        up[b][1] = (v->sda_low >> b & 1) || slave[b].low ? 0 : up[b][1] + 1;
        bool c = up[b][0] > 25, d = up[b][1] > 25;
        slave[b].see(c, d);
        scl |= c << b;
        sda |= d << b;
      }
      v->scl = scl;
      v->sda = sda;
      busy = v->scl_low || v->sda_low || scl != 15 || sda != 15 ? 100 : busy - 1;
    } else if (v->scl_low || v->sda_low) busy = 100;
    v->clk = 1; v->eval();
    v->clk = 0; v->eval();
    n++;
    uint32_t is = v->cam_en | v->cam_xvs << XVS | v->pod_en << POD | v->pod_rst_n << RUN | v->core_on << CORE | v->irq << IRQ | v->scr_vs << BEGINS;
    if (is != was) lines(is);
    highs[0] += v->flood;
    highs[1] += v->spot;
    if (++frame == 2475000) {
      for (int l = 0; l < 2; l++) share[l] = (double)highs[l] / (double)frame, highs[l] = 0;
      frame = 0;
      inside().top__DOT__path__DOT__core__DOT__comes = w.core.alive();
    }
    uint32_t p = inside().top__DOT__path__DOT__picture;
    if (p != pictures) { pictures = p; picture(); }
  }

  bool sending(int e) { return SIDE(e, ctrl) >> (4 + e) & 1 && v->cam_xclr >> e & 1 && !w.camera[e].broken; }
  // A picture begins. What the path of each eye would find out in it stands there at once: nobody asks for it before the first rows are in
  void picture() {
    bool night = SIDE(0, ctrl) >> 7 & 1, sends = SIDE(0, sent), calm = (SIDE(0, ctrl) & 0x180) == 0x180;
    whole = calm && (sends ? sending(0) && sending(1) : whole);
    for (int e = 0; e < 2; e++) {
      SIDE(e, whole) = whole;
      if (!sending(e)) continue;
      SIDE(e, bright) = sum[e];
      sum[e] = FpgaModel::brightness(w, e, night, night ? 1 << SIDE(e, lift) : 1, SIDE(e, exposed), SIDE(e, gain));
    }
    w.note("picture\t%d %d", (int)sends, (int)SIDE(0, exposed));
  }

  double next() override { return configured() || (on && !runs) ? std::max(runs ? now() + 10 : on_at + 250 * MS, w.t) : NEVER; }
  void to(double t) override {
    if (!configured()) return;
    if (!runs) wake();
    while (now() < t) clock();
  }

  // SPI mode 0. Its clock has nothing to do with the FPGA's, so where the edges fall moves from bit to bit
  void half() {
    edge = ((double)n > edge + 1.5 ? (double)n : edge) + spi;          // between two words time may have passed
    while ((double)n < edge) clock();
  }
  void begin(bool r) override {
    if (!configured()) return;
    to(w.t);
    reads = r;
    spi = CLOCK / ((r ? 10.625 : 21.25) * w.fast) / 2;
    v->cs_n = 0;
    edge = std::max(edge, (double)n + 0.37);
    half(); half();
  }
  uint32_t word(uint32_t out) override {
    if (!configured() || !runs) return ~0u;
    uint32_t in = 0;
    for (int i = 31; i >= 0; i--) {
      v->mosi = out >> i & 1;
      half();
      in = in << 1 | v->miso;
      v->sck = 1;
      half();
      v->sck = 0;
    }
    return in;
  }
  void end() override {
    if (!configured() || !runs) return;
    half();
    v->cs_n = 1;
    half(); half();
  }

  double lamp(int l) override { return runs ? share[l] : 0; }
  bool dark(int e) override { return !runs || !(SIDE(e, ctrl) & 1) || !SIDE(e, lit); }
  void serial(uint8_t b) override { if (runs && v->core_on) w.core.put(b); }

  void dump(const char *file) {                         // registers and tables 1 to 8 as the model has them, but without registers and shifts
    std::vector<uint32_t> t(8 * 65536, 0xdeadbeef);
    std::ofstream f(file, std::ios::binary);
    static const int block[] = {1, 2, 3, 4, 7, 8}, bits[] = {13, 8, 10, 10, 10, 11}, words[] = {13, 8, 10, 10, 10, 11};
    for (int i = 0; i < 6; i++)
      for (int e = 0; e < 2; e++)
        for (int a = 0; a < 1 << words[i]; a++) {
          if (block[i] == 8) { if (!e) for (int h = 0; h < 2; h++) t[7 * 65536 + (h << 11 | a)] = SIDE(0, kept)[8 << 13 | h << 11 | a]; continue; }
          t[(block[i] - 1) * 65536 + (e << bits[i] | a)] = SIDE(e, kept)[block[i] << 13 | (block[i] == 1 ? 0 : e << bits[i]) | a];
        }
    for (int a = 0; a < 2048; a++) t[4 * 65536 + a] = inside().top__DOT__path__DOT__layer__DOT__kept[a];
    f.write((const char *)t.data(), 0x30 * 4);
    f.write((const char *)t.data(), (std::streamsize)t.size() * 4);
  }
};

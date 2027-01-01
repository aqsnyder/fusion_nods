// The real code of the FPGA's big design (gateware/rtl), clock by clock, in place of the model in fpga_model.hpp. The microcontroller speaks to it over the four
// wires of the SPI, the cameras and screens hang on the wires of the I2C, and all lines that switch something are watched. Only the picture
// itself is left out (rtl/still.sv). Its clock runs a little ahead while words go over the SPI, two microseconds at most.
#pragma once
#include <memory>

#include "../../gateware/sim/link.h"
#include "Vtop.h"
#include "Vtop___024root.h"
#include "fpga_model.hpp"
#include "verilated.h"

struct RtlChip : Chip {
  World &w;
  VerilatedContext context;
  std::unique_ptr<Vtop> v;
  bool on = false;
  double began = 0;
  int64_t n = 0;                                        // clocks since then
  double spi = 0;                                       // clocks for half a bit
  double edge = 0;                                      // when the SPI's next one is due, in clocks
  uint32_t was = 0;                                     // the lines that switch
  int64_t highs[2] = {}, frame = 0;
  double share[2] = {};
  uint32_t sum[2] = {};
  uint32_t pictures = 0;
  bool gone = false;                                    // it loses its configuration, and all lines fall at once
  int64_t taken = 0;                                    // the clock in which it has taken over what belongs to this picture

  auto &inside() { return *v->rootp; }
#define SIDE(e, what) (e ? inside().top__DOT__path__DOT__side__BRA__1__KET____DOT__path__DOT__##what : inside().top__DOT__path__DOT__side__BRA__0__KET____DOT__path__DOT__##what)

  // The cameras' links, as thin as its code lets them be: of a row with pixels the first word, and of the row that says how the picture was taken
  // all that somebody looks at
  Link wire[2];
  int64_t fell[2] = {-1, -1}, word_at[2] = {};          // the clock of the sync that a camera answers, and when to look at its link again
  void links() {
    v->cam_valid = 0;
    for (int e = 0; e < 2; e++) {
      if (fell[e] < 0 || n < word_at[e]) continue;
      int c = (int)((n - fell[e] - wire[e].late) % wire[e].row);
      word_at[e] = c < 8 ? n + 1 : n + wire[e].row - c;
      Link::Word x = wire[e].at(n - fell[e]);
      if (!x.valid || (c && x.type != Link::ABOUT)) continue;
      v->cam_valid |= 1 << e;
      v->cam_type = (v->cam_type & ~(63 << 6 * e)) | x.type << 6 * e;
      v->cam_data[2 * e] = (uint32_t)x.data;
      v->cam_data[2 * e + 1] = (uint32_t)(x.data >> 32);
    }
  }
  void answers(int e) {                                 // XVS has fallen
    Camera &c = w.camera[e];
    c.sync((int)SIDE(e, every), SIDE(e, cam_every), SIDE(e, rows));
    fell[e] = c.sends() ? n : -1;
    word_at[e] = n + 20;
    wire[e] = {.rows = c.window() ? c.get(0x3046, 2) - 4 : 2160, .row = SIDE(e, cam_every), .half = c.halved(), .late = 20, .gap = 0,
               .shr = (int)(c.taken & 0xfffff), .columns_round = bool(c.taken >> 20 & 1), .rows_round = bool(c.taken >> 21 & 1)};
  }

  // A device on two wires. It hears what I2cDevice wants to know, and says what that answers
  struct Slave {
    I2cDevice *device = nullptr;
    std::function<bool()> there;
    bool low = false, was_scl = true, was_sda = true, listens = false, first = false, says = false;
    int bit = 0;
    uint8_t byte = 0;
    void see(bool scl, bool sda) {
      if (!there()) listens = low = says = false;
      else if (scl && was_scl && was_sda && !sda) { listens = first = true; bit = 0; low = says = false; device->began = world->t; }
      else if (scl && was_scl && !was_sda && sda) { if (listens) device->stop(); listens = low = says = false; }
      else if (listens && scl && !was_scl) {
        if (bit < 8) byte = (uint8_t)(byte << 1 | sda);
        else if (says && sda) says = listens = false;   // it declines more
        bit++;
      } else if (says && !scl && was_scl) {
        if (bit == 9) { bit = 0; byte = device->read(); }
        low = bit < 8 && !(byte >> 7 & 1);              // and the line brings the same bits back into `byte`, from below
      }
      else if (listens && !scl && was_scl && bit == 8) {
        low = first ? device->start(byte) : device->byte(byte);
        says = first && low && byte & 1;
        first = false;
        if (!low) listens = false;
      } else if (listens && !scl && was_scl && bit == 9) { bit = 0; low = false; }
      was_scl = scl;
      was_sda = sda;
    }
  } slave[6];                                           // the last two are the thermometers beside the screens, on those ones' wires
  int up[4][2] = {};                                    // how long each line has been let go: they rise slowly
  int busy = 0;

  explicit RtlChip(World &w) : w(w) {
    w.design = this;
    context.randSeed(3);                                // for what its memory blocks hold when it has loaded (gateware/rtl/common/ram.sv)
    for (int b = 0; b < 6; b++) {
      slave[b].device = b < 2 ? &w.camera[b].bus : b < 4 ? &w.screen[b - 2].bus : &w.screen[b - 4].air.bus;
      slave[b].there = [this, b] { return b < 2 ? v->cam_xclr >> b & 1 : v->pod_en >> (b & 1) & 1; };
    }
  }

  double now() const { return began + (double)n / CLOCK; }
  bool configured() override { return on; }

  void power(bool to) override {
    if (to == on) return;
    on = to;
    gone = !on;
    if (on) wake();
    else { lines(0); v.reset(); }
  }

  void wake() {                                         // it has loaded itself
    v = std::make_unique<Vtop>(&context);
    v->cs_n = v->uart_rx = v->core_sout = 1;
    v->scl = v->sda = 15;
    for (auto &b : up) b[0] = b[1] = 1000;
    v->rst = 1;
    for (int e = 0; e < 2; e++) SIDE(e, bright) = 0, SIDE(e, whole) = 0;
    inside().top__DOT__path__DOT__core__DOT__rows = 0;
    for (int i = 0; i < 10; i++) { v->clk = 1; v->eval(); v->clk = 0; v->eval(); }
    v->rst = 0;
    began = w.t;
    n = 0;
    edge = 0;
    was = 0;
    pictures = 0;
    taken = -1;
    fell[0] = fell[1] = -1;
    sum[0] = sum[1] = 0;
  }

  // What each line does when it moves: cameras' supplies and sync, screens, thermal core, interrupt, the screens' first rows, the core's sync
  enum { ON = 0, XVS = 2, POD = 4, RUN = 6, CORE = 8, IRQ = 9, BEGINS = 10, SYNC = 12 };
  void lines(uint32_t is) {
    uint32_t up = is & ~was, down = ~is & was;
    was = is;
    double t = w.t;
    for (int e = 0; e < 2; e++) {
      if (down >> (XVS + e) & 1 && is >> (ON + e) & 1) {
        if (SIDE(e, ctrl) >> (4 + e) & 1) answers(e);
        else w.camera[e].leaves("its sync stops");
      }
      if ((up | down) >> (ON + e) & 1) w.camera[e].power(is >> (ON + e) & 1, !gone);
      if (down >> (RUN + e) & 1 || up >> (RUN + e) & 1) w.screen[e].release(is >> (RUN + e) & 1);
      if ((up | down) >> (POD + e) & 1) w.screen[e].enable(is >> (POD + e) & 1);
      if (up >> (BEGINS + e) & 1) w.note("%s screen begins\t0", w.screen[e].name.c_str());
    }
    if ((up | down) >> CORE & 1) { w.core.lines = is >> CORE & 1; w.note("core's lines\t%d", is >> CORE & 1); }
    if (up >> SYNC & 1) { w.note("core's sync\t0"); w.core.sync(now()); }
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
        bool low = slave[b].low || (b > 1 && slave[b + 2].low);
        up[b][1] = (v->sda_low >> b & 1) || low ? 0 : up[b][1] + 1;
        bool c = up[b][0] > 25, d = up[b][1] > 25;
        slave[b].see(c, d);
        if (b > 1) slave[b + 2].see(c, d);
        scl |= c << b;
        sda |= d << b;
      }
      v->scl = scl;
      v->sda = sda;
      busy = v->scl_low || v->sda_low || scl != 15 || sda != 15 ? 100 : busy - 1;
    } else if (v->scl_low || v->sda_low) busy = 100;
    links();
    v->clk = 1; v->eval();
    v->clk = 0; v->eval();
    n++;
    uint32_t is = v->cam_en | v->cam_xvs << XVS | v->pod_en << POD | v->pod_rst_n << RUN | v->core_on << CORE | v->irq << IRQ | v->scr_vs << BEGINS | v->core_sync << SYNC;
    if (is != was) lines(is);
    highs[0] += v->flood;
    highs[1] += v->spot;
    if (++frame >= (int64_t)SIDE(0, every)) {
      for (int l = 0; l < 2; l++) share[l] = (double)highs[l] / (double)frame, highs[l] = 0;
      frame = 0;
    }
    uint32_t p = inside().top__DOT__path__DOT__picture;
    if (p != pictures) { pictures = p; picture(); }
    if (n == taken) rows_come();
  }

  // A picture begins. Its own rows are enough for the noise reduction to have written all of it
  void picture() {
    for (int e = 0; e < 2; e++) SIDE(e, whole) = (SIDE(0, ctrl) & 0x180) == 0x180;
    taken = n + 34 * SIDE(0, cam_every);
    w.note("picture\t%d %d", (int)SIDE(0, sent), (int)SIDE(0, exposed));
  }
  // The first rows are about to come. What the path of each eye would find out in them stands there at once: nobody asks for it before
  void rows_come() {
    bool night = SIDE(0, ctrl) >> 7 & 1;
    for (int e = 0; e < 2; e++) {
      SIDE(e, bright) = sum[e];
      bool line = SIDE(e, ctrl) >> (4 + e) & 1 && v->cam_xclr >> e & 1, comes = fell[e] >= 0 && n - fell[e] < 36 * SIDE(0, cam_every);
      sum[e] = !line || (SIDE(0, sent) && !comes) ? 0 : FpgaModel::brightness(w, e, night, night ? 1 << SIDE(e, lift) : 1, SIDE(e, exposed), SIDE(e, gain),
                                                                             (int)SIDE(e, every) / SIDE(e, cam_every), SIDE(e, rows));
    }
  }

  double next() override { return on ? std::max(now() + 10, w.t) : NEVER; }
  void to(double t) override {
    while (on && now() < t) clock();
  }

  // SPI mode 0. Its clock has nothing to do with the FPGA's, so where the edges fall moves from bit to bit
  void half() {
    edge = ((double)n > edge + 1.5 ? (double)n : edge) + spi;          // between two words time may have passed
    while ((double)n < edge) clock();
  }
  void begin(enum port_pace pace) override {
    if (!on) return;
    to(w.t);
    spi = CLOCK / (21.25 / (1 << pace) * w.fast) / 2;
    v->cs_n = 0;
    edge = std::max(edge, (double)n + 0.37);
    half(); half();
  }
  uint32_t word(uint32_t out) override {
    if (!on) return ~0u;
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
    if (!on) return;
    half();
    v->cs_n = 1;
    half(); half();
  }

  double lamp(int l) override { return on ? share[l] : 0; }
  bool dark(int e) override { return !on || !(SIDE(e, ctrl) & 1) || !SIDE(e, lit); }
  void serial(uint8_t b) override { if (on && v->core_on) w.core.put(b); }
  void heat(int rows) override {
    if (!on) return;
    to(w.t);
    inside().top__DOT__path__DOT__core__DOT__rows = (uint32_t)rows;
  }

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
    f.write((const char *)t.data(), FPGA_REGISTERS * 4);
    f.write((const char *)t.data(), (std::streamsize)t.size() * 4);
  }
};

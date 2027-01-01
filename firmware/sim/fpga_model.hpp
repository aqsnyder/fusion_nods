// The FPGA with its big design (titanium.hpp says how it gets there), as the microcontroller sees it: registers, tables, the queue of the slow lines, and the clockwork that says when the cameras get
// their sync and when a row of shifts has to be there. The picture itself isn't in here, only how bright it is. sim/rtl.cpp holds this
// against the FPGA's real code.
#pragma once
#include "world.hpp"

struct Register { int address, bits; uint32_t start; const char *name; };
static const Register registers[] = {
#include "registers.inc"
};

struct FpgaModel : Chip {
  World &w;
  bool on = false;
  uint32_t reg[FPGA_REGISTERS] = {};
  std::vector<uint32_t> table[16];
  enum port_pace pace = WRITES;
  int words = 0;
  uint32_t at = 0;

  double run_at = NEVER;                                // the frame's clock began
  int64_t frame = -1;
  struct Event { double t; int what, arg; };
  enum { SYNC, TAKES_OVER, FIRST_ROW, TILES, IRQ, SCREEN };
  std::vector<Event> events;
  size_t event = 0;
  uint32_t pictures = 0, frames = 0;
  bool sends = true;
  int passed = 1, over = 0;
  double synced = 0;
  uint32_t light[2] = {}, sum[2] = {};
  struct Eye {                                          // what gateware/rtl/csi_rx/row_in.sv and calm/history.sv know
    bool comes = false, steady = false, safe = false, good = false;             // its camera sends this picture; it is to be seen; one to go back to; the same before it
    int seen = 0;                                       // pictures that the camera has sent since it gets its sync
    uint32_t sent = 0;
  } eye[2];
  uint32_t gain = 0, lift = 0;                          // GAIN and NR_LIFT as they are for this picture

  double core_at = NEVER, core_began = 0, core_over = NEVER;            // the thermal core's next sync, the last one, and when that is over
  double heat_at = -NEVER;                              // its newest picture's first pixel
  int heat_rows = 0;
  uint32_t core_sent = 0;
  std::vector<double> came;                             // for the tests: the clock of the frame at which each of its pictures has begun

  bool cam_en[2] = {}, cam_ready[2] = {};
  double cam_since[2] = {};
  std::deque<uint16_t> queue;
  double word_done = NEVER;                             // the first word is on its way until then. NEVER: it waits
  bool mid = false;                                     // between a start and a stop
  uint8_t refused[4] = {};
  uint32_t got = 0;                                     // the last four bytes that it has read there

  // For the tests
  double written[2][9] = {}, slack = NEVER;             // when each row of shifts came, and how long before it was wanted
  int rows_right = 0, rows_wrong = 0, held = 0, longs[3] = {};
  double screen_began[2] = {-1, -1}, shortest = NEVER, longest = 0;
  double watch_from = 0;                                // before that nothing is counted
  FILE *log = nullptr;

  explicit FpgaModel(World &w) : w(w) { w.design = this; }

  bool configured() override { return on; }
  void lose() override { w.chip->lose(); }
  bool running() const { return reg[0] & 1; }
  bool calm() const { return (reg[0] & 0x180) == 0x180; }
  int whole() const { return (int)(reg[1] / reg[6]); }  // camera rows in the time of a picture
  int rows() const { return (int)reg[0x2e]; }           // and in the picture
  double row() const { return reg[6] / CLOCK; }         // us
  bool half() const { return reg[0] >> 7 & 1; }
  int first() const { return (int)FPGA_CAM_FIRST + (int)(reg[0x30] & 15) * (half() ? 2 : 1); }           // rows from the sync to the one above the picture
  int tile_rows() const { return (rows() / 2 + 2 + 127) / 128; }

  void power(bool now) override {
    if (now == on) return;
    on = now;
    for (auto &r : registers) reg[r.address] = r.start;
    for (auto &t : table) t.assign(65536, 0xdeadbeef);
    run_at = word_done = NEVER;
    frame = -1;
    pictures = frames = 0;
    sends = true;
    mid = false;
    eye[0] = eye[1] = Eye();
    passed = 1;
    light[0] = light[1] = sum[0] = sum[1] = 0;
    queue.clear();
    memset(refused, 0, sizeof refused);
    got = 0;
    events.clear();
    event = 0;
    w.core.lines = false;
    core_at = core_over = NEVER;
    heat_at = -NEVER;
    core_sent = heat_rows = 0;
    for (int e = 0; e < 2; e++) {
      cam_en[e] = cam_ready[e] = false;
      cam_since[e] = w.t;
      w.camera[e].power(false, false);                  // it is gone, and its lines with it
      w.screen[e].enable(false);
      w.screen[e].release(false);
      screen_began[e] = -1;
    }
  }

  // ---- SPI ----
  void begin(enum port_pace p) override { pace = p; words = 0; }
  void end() override {}
  uint32_t word(uint32_t d) override {
    if (!configured()) return ~0u;
    if (words++ == 0) {
      at = d & 0xfffff;
      if (pace != (d >> 31 ? READS : WRITES)) w.complaints.say(w.t, "FPGA: read or written at the wrong speed");
      return 0;
    }
    if (pace == READS) return get(at++);
    put(at++, d);
    return 0;
  }
  uint32_t get(uint32_t a) {
    if (a >= 0x10000) return 0;
    switch (a & 15) {
      case 0: return frames;
      case 1: return 0;
      case 2: return w.t - heat_at < (1 << 22) / CLOCK;
      case 3: return 0x464e4f44;
      case 4: case 5: return light[a & 1];
      case 6: return pictures;
      case 7: return (uint32_t)(eye[1].good << 31 | eye[0].good << 30 | sends << 29 | over << 27);
      case 8: return (uint32_t)(cam_ready[1] << 17 | cam_ready[0] << 16 | queue.size());
      case 9: return got;
      case 10: return (uint32_t)refused[3] << 24 | refused[2] << 16 | refused[1] << 8 | refused[0];
      case 11: case 12: return eye[(a & 15) - 11].sent;
      case 13: case 14: return line((a & 15) - 13) ? w.camera[(a & 15) - 13].taken : 0;
      default: return core_sent;
    }
  }
  const Register *which(uint32_t a) {
    for (auto &r : registers) if ((uint32_t)r.address == a) return &r;
    return nullptr;
  }
  void put(uint32_t a, uint32_t d) {
    if (a >= 0x90000) {
      if (queue.size() >= 512) { w.complaints.say(w.t, "FPGA: a word for the slow lines was lost"); return; }
      queue.push_back((uint16_t)d);
      return;
    }
    if (a >= 0x10000) {
      table[a >> 16][a & 0xffff] = d;
      if (a >> 16 == 6 && (a & 15) == 14) written[a >> 8 & 1][a >> 4 & 15] = w.t;
      return;
    }
    const Register *r = which(a);
    if (!r) { w.complaints.say(w.t, "FPGA: there is no register %02x", a); return; }
    uint32_t was = reg[a], now = r->bits == 32 ? d : d & ((1u << r->bits) - 1);
    if (now != d) w.complaints.say(w.t, "FPGA: %s is too large", r->name);
    if (((a >= 9 && a <= 12) || (a >= 0x19 && a <= 0x1e)) && now != was && frame >= 0 && (line(0) || line(1)) && w.t > synced + 32 * row() && w.t < irq_at())
      w.complaints.say(w.t, "FPGA: %s changed when it was too late for this picture", r->name);
    if ((a == 4 || a == 5) && running() && now != was) {
      double p = (w.t - run_at) * CLOCK - (double)frame * reg[1];
      if ((p > was) != (p > now)) w.complaints.say(w.t, "FPGA: a screen's start was moved over the moment that it is now");
    }
    reg[a] = now;
    if (a == 0) {
      if (now & 1 && !(was & 1)) { run_at = w.t; frame = -1; core_at = clock_is(run_at, reg[3]); }
      if (!(now & 1)) { run_at = core_at = core_over = NEVER; events.clear(); core_sent = heat_rows = 0; }
      if (w.core.lines != (now >> 6 & 1)) w.note("core's lines\t%d", now >> 6 & 1);
      w.core.lines = now >> 6 & 1;
      for (int e = 0; e < 2; e++) if (was & ~now & 16u << e && cam_ready[e]) w.camera[e].leaves("its sync stops");
      if (w.core.lines && (!w.core.power || w.t - w.core.on_at < 5 * MS)) w.complaints.say(w.t, "thermal core: its lines driven before it has power");
      if ((was ^ now) & 0x180 && now & 0x30) w.complaints.say(w.t, "FPGA: day and night changed while cameras send");
    }
    if (a == 0x26) {
      for (int e = 0; e < 2; e++) {
        if (cam_en[e] && !(now >> e & 1)) {
          cam_en[e] = cam_ready[e] = false;
          cam_since[e] = w.t;
          w.camera[e].power(false);
        }
        w.screen[e].enable(now >> (2 + e) & 1);
        w.screen[e].release(now >> (4 + e) & now >> (2 + e) & 1);
      }
    }
  }

  // ---- time ----
  // A byte and its answer on the slow lines, with a start and a stop where they are asked for. The clock line takes time to rise, and the FPGA
  // waits for it: 28 of its clocks, as in rtl.hpp
  double bits(uint16_t word) {
    int stop = word >> 10 & 1;
    return ((9 + (word >> 11 & 1) + stop) * 4 * (reg[0x2c] + 1) + (9 + stop) * 28 + 4) / CLOCK;
  }
  double cam_next(int e) {
    double wait = reg[0x27] / CLOCK;
    if (!cam_en[e]) return reg[0x26] >> e & 1 ? std::max(cam_since[e] + wait, w.t) : NEVER;
    return cam_ready[e] ? NEVER : cam_since[e] + wait + 55;
  }
  double clock_is(double from, double c) const { return run_at + (std::ceil(((from - run_at) * CLOCK - c) / reg[1] - 1e-9) * reg[1] + c) / CLOCK; }               // for the first time from then on
  double irq_at() const { return run_at + ((double)frame * reg[1] + reg[0x28]) / CLOCK; }                // in this frame
  // No message to a camera that runs begins from the interrupt until eight rows after the sync: gateware/rtl/control/lines.sv
  double word_begins() const {
    if (queue.empty()) return NEVER;
    if (mid || !(queue.front() >> 12 & reg[0] >> 4 & 3) || run_at == NEVER || frame < 0) return w.t;
    double open = run_at + ((double)frame * reg[1] + reg[2]) / CLOCK + 8 * row();
    return w.t < open ? open : w.t < irq_at() ? w.t : open + reg[1] / CLOCK;
  }
  double next() override {
    if (!on) return NEVER;
    double n = std::min({word_done == NEVER ? word_begins() : word_done, cam_next(0), cam_next(1), core_at, core_over});
    if (run_at == NEVER) return n;
    return std::min(n, event < events.size() ? events[event].t : run_at + (double)(frame + 1) * reg[1] / CLOCK);
  }
  void to(double t) override {
    if (word_done <= t) sent();
    if (word_done == NEVER && word_begins() <= t) {
      uint16_t d = queue.front();
      if (d >> 11 & 1) for (int b = 0; b < 4; b++) if (d >> (12 + b) & 1) for (I2cDevice *i : bus(b)) i->began = t;
      word_done = t + bits(d);
    }
    for (int e = 0; e < 2; e++) {
      if (cam_next(e) > t) continue;
      if (!cam_en[e]) { cam_en[e] = true; cam_since[e] = t; w.camera[e].power(true); }
      else cam_ready[e] = true;
    }
    if (run_at == NEVER) return;
    if (core_at <= t) {                                 // gateware/rtl/genlock/genlock.sv: the next one's place is taken over when this one is over, and none comes for half a frame
      if (w.core.lines) { w.note("core's sync\t0"); w.core.sync(core_at); }
      core_began = core_at;
      core_over = core_at + 255 / CLOCK;
      core_at = NEVER;
    }
    if (core_over <= t) {
      core_at = clock_is(core_began + reg[1] / 2 / CLOCK, reg[3]);
      core_over = NEVER;
    }
    if (event >= events.size() && run_at + (double)(frame + 1) * reg[1] / CLOCK <= t) begin_frame();
    while (event < events.size() && events[event].t <= t) happens(events[event++]);
  }
  void begin_frame() {
    frame++;
    double from = run_at + (double)frame * reg[1] / CLOCK, sync = from + reg[2] / CLOCK;
    events = {{sync, SYNC, 0}, {sync + 32 * row(), TAKES_OVER, 0}, {sync + (first() + (half() ? 13.3 : 2)) * row(), FIRST_ROW, 0},      // through the noise reduction it takes longer
              {from + reg[0x28] / CLOCK, IRQ, 0}, {from + reg[4] / CLOCK, SCREEN, 0}, {from + reg[5] / CLOCK, SCREEN, 1}};
    for (int k = 1; k < tile_rows(); k++) events.push_back({sync + (first() - 2 + 256 * k) * row(), TILES, k});
    std::sort(events.begin(), events.end(), [](auto &a, auto &b) { return a.t < b.t; });
    event = 0;
  }
  void happens(const Event &e) {
    switch (e.what) {
      case IRQ: w.irq_waits = true; w.irq_when = w.clock(); w.note("interrupt\t0"); break;
      case SCREEN:
        w.note("%s screen begins\t0", w.screen[e.arg].name.c_str());
        if (e.arg == 0) frames++;
        if (screen_began[e.arg] >= 0) {
          shortest = std::min(shortest, (w.t - screen_began[e.arg]) * CLOCK);
          longest = std::max(longest, (w.t - screen_began[e.arg]) * CLOCK);
        }
        screen_began[e.arg] = w.t;
        break;
      case SYNC: sync(); break;
      case TAKES_OVER: gain = reg[0xc]; lift = reg[0x1e]; break;
      case FIRST_ROW: first_row(); break;
      case TILES: tiles(e.arg); break;
    }
  }
  bool line(int e) const { return reg[0] >> (4 + e) & 1 && cam_ready[e]; }              // it gets its sync
  bool shows(int e) const { return line(e) && eye[e].steady; }                          // its picture is on the screen, and not only the heat

  void sync() {
    pictures++;
    synced = w.t;
    bool safe = eye[0].safe && eye[1].safe;
    if (passed == 4 || !safe || (passed != 3 && reg[0x2d] != (16 | (pictures & 15)))) {
      sends = true;
      over = passed >> 1;
      if (w.t > watch_from) longs[over]++;
      passed = 1;
    } else {
      sends = false;
      if (w.t > watch_from) held++;
      passed++;
    }
    for (int e = 0; e < 2; e++) {
      Eye &i = eye[e];
      Camera &c = w.camera[e];
      i.sent = i.comes ? (uint32_t)(38 * reg[6] / 4) << 12 | (uint32_t)(c.window() ? c.get(0x3046, 2) : 2180) >> half() : 0;
      i.good = i.safe;
      if (!line(e)) i.seen = 0;
      if (sends && line(e)) {
        c.sync((int)reg[1], (int)reg[6], rows());
        if (c.halved() != half() && !c.asleep()) w.complaints.say(w.t, "%s camera and FPGA differ about 2 x 2 pixels", c.name.c_str());
      }
      i.comes = sends && line(e) && c.sends();
      if (sends) i.steady = i.comes && i.seen >= (int)(reg[0x30] >> 6);
      if (i.comes) i.seen += i.seen < 15;
      if (i.comes) margins(e);
      if (i.comes && i.steady && c.syncs <= Camera::UNSTEADY) w.complaints.say(w.t, "%s camera: a picture is shown that isn't steady yet", c.name.c_str());
      i.safe = calm() && i.steady;
    }
    w.note("picture\t%d %d", (int)sends, over);
    tiles(0);
  }
  // The rows and groups of four columns that are cut away have to be those that the camera sends round its picture: pages 36 and 38 of its data sheet
  void margins(int e) {
    bool all = !w.camera[e].window();
    int above = all ? half() ? 5 : 11 : half() ? 0 : 1, beside = all ? half() ? 1 : 2 : 0;
    if ((int)(reg[0x30] & 63) != (beside << 4 | above)) w.complaints.say(w.t, "%s camera: the FPGA cuts its picture out at the wrong place", w.camera[e].name.c_str());
  }
  void tiles(int k) {
    if (!calm() || !(eye[0].good || eye[1].good)) return;
    bool right = true;
    for (int e = 0; e < 2; e++)
      for (int i = 0; i < 15; i++) right &= (table[6][e << 8 | k << 4 | i] >> 16 & 15) == (pictures & 15);
    if (w.t < watch_from) return;
    (right ? rows_right : rows_wrong)++;
    for (int e = 0; e < 2; e++) slack = std::min(slack, w.t - written[e][k]);
    if (!right) w.complaints.say(w.t, "FPGA: a row of shifts came too late");
    if (log && k == tile_rows() - 1) {
      float head[4] = {(float)pictures, (float)(synced / SECOND), (float)sends, (float)over};
      fwrite(head, 4, 4, log);
      for (int e = 0; e < 2; e++)
        for (int r = 0; r < 9; r++)
          for (int i = 0; i < 15; i++) {
            uint32_t v = table[6][e << 8 | r << 4 | i];
            float f[2] = {(float)(int8_t)(v >> 8 & 255), (float)(int8_t)(v & 255)};
            fwrite(f, 4, 2, log);
          }
    }
  }

  // ---- how bright the picture is ----
  static double tone(double x) { return 255 * asinh(std::clamp(x, 0.0, 4095.0) / 90) / asinh(4095 / 90.0); }
  void first_row() {
    for (int e = 0; e < 2; e++) {
      light[e] = sum[e];
      if (!line(e) || (sends && !eye[e].comes)) sum[e] = 0;                               // rows of the FPGA's own, and dark
      else sum[e] = brightness(w, e, half(), calm() ? 1 << lift : 1, over, gain, whole(), rows());
    }
  }
  static uint32_t brightness(World &w, int e, bool night, int lift, int over, uint32_t gain, int whole, int rows) {
    auto &shot = w.camera[e].shown;
    int m = 1 << over;
    double electrons = w.light[e] / (night ? 1 : 4) * ((m - 1.0) * whole + shot.rows) / (m * 0.96 * whole);
    double steps = (night ? 0.55 : 0.11) * pow(10, shot.gain * 0.3 / 20), mean = 0;            // a little more than the calibration says
    for (int i = 0; i < 32; i++) {                      // the scene: a third as bright to three times
      double x = std::min(electrons * steps * exp(0.7 * 2.0 * ((i + 0.5) / 16 - 1) - 0.32), 3895.0);
      if (lift > 1) x = std::min(x * lift, 4095.0);
      mean += tone(x * gain / 256) / 32;
    }
    return (uint32_t)(mean * 3200 * rows * (1 + 2e-5 * w.noise()));
  }
  double shown(int e) { return shows(e) ? sum[e] / (3200.0 * rows()) : 0; }     // 0 to 255, of the picture that is on the screen

  // ---- the slow lines ----
  std::span<I2cDevice *const> bus(int b) {                // a thermometer hangs on a screen's two wires as well
    if (!hangs[0][0]) for (int e = 0; e < 2; e++) hangs[e][0] = &w.camera[e].bus, hangs[2 + e][0] = &w.screen[e].bus, hangs[2 + e][1] = &w.screen[e].air.bus;
    return {hangs[b], b < 2 ? 1u : 2u};
  }
  I2cDevice *hangs[4][2] = {};
  void sent() {
    uint16_t d = queue.front();
    queue.pop_front();
    word_done = NEVER;
    mid = !(d >> 10 & 1);
    bool reads = d >> 9 & 1;
    uint8_t all = 0xff;
    for (int b = 0; b < 4; b++) {
      if (!(d >> (12 + b) & 1)) continue;
      bool there = b < 2 ? cam_ready[b] : reg[0x26] >> b & 1;
      bool takes = false;
      if (there) for (I2cDevice *i : bus(b)) {
        if (reads) all &= i->read();
        else takes |= d >> 11 & 1 ? i->start(d & 255) : i->byte(d & 255);
        if (d >> 10 & 1) i->stop();
      }
      if (!takes && !reads) refused[b]++;
    }
    if (reads) got = got << 8 | all;
  }

  double lamp(int l) override { return running() ? std::min(1.0, (double)reg[0x2a + l] / reg[0x29]) : 0; }
  bool dark(int) override { return !running() || !(reg[0x15] || reg[0x16] || reg[0x17]); }
  void serial(uint8_t b) override { if (reg[0] >> 6 & 1) w.core.put(b); }
  void heat(int rows) override {                        // gateware/rtl/thermal/arrival.sv
    heat_at = w.t;
    if (run_at == NEVER) return;
    double c = fmod((w.t - run_at) * CLOCK, reg[1]);
    came.push_back(c);
    core_sent = (uint32_t)c / 4 << 12 | (uint32_t)heat_rows;
    heat_rows = rows;
  }

  void dump(const char *file) {
    FILE *f = fopen(file, "wb");
    fwrite(reg, 4, FPGA_REGISTERS, f);
    for (int i = 1; i < 9; i++) fwrite(table[i].data(), 4, 65536, f);
    fclose(f);
  }
};

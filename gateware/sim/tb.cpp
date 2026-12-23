// Plays the cameras, the thermal core and the screens round the simulated FPGA, at full size and in real time: 148.5 million clocks
// to the second for the FPGA and 27 million for the thermal core.
//
//   tb --cfg words.bin --left camera.raw --right camera.raw --heat thermal.raw --frames 3 --out screens.raw --log log.txt
//
// A camera answers the sync with 2162 rows of 3840 pixels, the first and the last of them beyond the picture. The thermal core answers
// with 512 rows of 640, delayed as in its data sheet. The last frame is written out, and when each row went in and came out.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <string>
#include <vector>

#include "Vgoggle.h"
#include "verilated.h"

static const int CAM_COLS = 3840, CAM_ROWS = 2162, CAM_ROW = 1100, CAM_FIRST = 24;
static const int THM_COLS = 640, THM_ROWS = 512, THM_LINE = 750, THM_BLANK = 88;
static const int THM_DELAY = 162000;                    // clocks of 27 MHz, 6 ms, from the sync to the start of its picture
static const int SCR_COLS = 2560, SCR_ROWS = 1760;

template <class T> static std::vector<T> load(const char *name, size_t want) {
  FILE *f = fopen(name, "rb");
  if (!f) { fprintf(stderr, "can't open %s\n", name); exit(1); }
  fseek(f, 0, SEEK_END);
  size_t n = ftell(f) / sizeof(T);
  rewind(f);
  std::vector<T> v(n);
  if (fread(v.data(), sizeof(T), n, f) != n || (want && n != want)) { fprintf(stderr, "%s has the wrong size\n", name); exit(1); }
  fclose(f);
  return v;
}

// When each row's last pixel went in, for every picture; of these the one that a frame was drawn from, given when its middle was sent
struct Rows {
  size_t rows;
  std::vector<std::vector<int64_t>> all;
  void put(size_t row, int64_t t) {
    if (row == 0) all.emplace_back(rows, -1);
    if (!all.empty()) all.back()[row] = t;
  }
  void print(FILE *f, const char *name, int64_t sent) const {
    const std::vector<int64_t> *best = nullptr;
    for (auto &p : all) if (p[rows / 2] >= 0 && p[rows / 2] < sent) best = &p;
    fprintf(f, "%s", name);
    if (best) for (auto v : *best) fprintf(f, " %lld", (long long)v);
    fprintf(f, "\n");
  }
};

struct Camera {
  std::vector<uint16_t> px;
  int64_t start = -1;                                   // clock of its first row
  Rows in{size_t(CAM_ROWS)};
};

int main(int argc, char **argv) {
  std::string cfg, name[2], hot, out, log;
  int frames = 3, dark = 0;                             // dark: the thermal core is missing
  for (int i = 1; i + 1 < argc; i += 2) {
    std::string k = argv[i], v = argv[i + 1];
    if (k == "--cfg") cfg = v; else if (k == "--left") name[0] = v; else if (k == "--right") name[1] = v;
    else if (k == "--heat") hot = v; else if (k == "--frames") frames = atoi(v.c_str()); else if (k == "--out") out = v;
    else if (k == "--log") log = v; else if (k == "--dark") dark = atoi(v.c_str());
    else { fprintf(stderr, "what is %s?\n", k.c_str()); return 1; }
  }
  auto words = load<uint32_t>(cfg.c_str(), 0);
  Camera cam[2];
  for (int e = 0; e < 2; e++) cam[e].px = load<uint16_t>(name[e].c_str(), size_t(CAM_COLS) * CAM_ROWS);
  auto heat = load<uint16_t>(hot.c_str(), size_t(THM_COLS) * THM_ROWS);
  std::vector<uint8_t> screen(size_t(2) * SCR_ROWS * SCR_COLS * 3), ok(size_t(2) * SCR_ROWS * 960);
  std::vector<int64_t> went[2];
  went[0].assign(SCR_ROWS, -1);
  went[1].assign(SCR_ROWS, -1);

  Vgoggle *top = new Vgoggle;
  top->clk = 0;
  top->rst = 1;
  top->heat_clk = 0;
  int64_t t = 0, thm_tick = 0;
  std::deque<int64_t> thm;                              // when the core begins its next pictures: one is still being read out when the next is asked for
  Rows thm_in{size_t(THM_ROWS)};
  int gap = 0, shown[2] = {0, 0}, y[2] = {-1, -1}, x[2] = {0, 0}, gy[2] = {-1, -1}, gx[2] = {0, 0};
  bool xvs = false, sync = false;
  size_t w = 0;
  while (shown[0] <= frames || shown[1] <= frames) {
    // What the FPGA gives out before this clock's edge
    if (t > 20) {
      if (top->cam_xvs && !xvs) for (int e = 0; e < 2; e++) cam[e].start = t + int64_t(CAM_FIRST) * CAM_ROW + 7 * e;
      if (top->heat_sync && !sync && !dark) thm.push_back(thm_tick + THM_DELAY + int64_t(THM_BLANK) * THM_LINE);
      xvs = top->cam_xvs;
      sync = top->heat_sync;
    }
    for (int e = 0; e < 2; e++) {
      if (top->scr_vs >> e & 1) { shown[e]++; y[e] = gy[e] = -1; gx[e] = 960; }
      bool last = shown[e] == frames;
      if (top->scr_hs >> e & 1) { y[e]++; x[e] = 0; if (last) went[e][y[e]] = -1; }
      if ((top->scr_valid >> e & 1) && last) {
        if (went[e][y[e]] < 0) went[e][y[e]] = t;
        for (int h = 0; h < 2; h++) for (int c = 0; c < 3; c++) {
          int bit = ((e * 2 + h) * 3 + c) * 8;
          screen[((size_t(e) * SCR_ROWS + y[e]) * SCR_COLS + h * SCR_COLS / 2 + x[e]) * 3 + c] = top->scr_px[bit / 32] >> (bit % 32) & 255;
        }
        x[e]++;
      }
      if (top->o_valid >> e & 1) {
        if (gx[e] >= 960) { gx[e] = 0; gy[e]++; }
        if (last && gy[e] < SCR_ROWS) ok[(size_t(e) * SCR_ROWS + gy[e]) * 960 + gx[e]] = top->o_ok >> e & 1;
        gx[e]++;
      }
    }
    top->clk = 1;
    top->eval();

    // What it is given after the edge
    if (t == 10) top->rst = 0;
    top->we = 0;
    if (t > 12 && w < words.size()) {
      top->we = 1;
      top->a = words[w];
      top->d = words[w + 1];
      w += 2;
    }
    for (int e = 0; e < 2; e++) {
      int f = top->cam_frame & ~(1 << e), r = top->cam_row & ~(1 << e), v = top->cam_valid & ~(1 << e);
      int64_t n = cam[e].start < 0 ? -1 : t - cam[e].start;
      if (n >= 0 && n < int64_t(CAM_ROWS) * CAM_ROW) {
        int row = n / CAM_ROW, c = n % CAM_ROW;
        if (c == 0) { r |= 1 << e; if (row == 0) f |= 1 << e; }
        int b = c - 20;                                 // four pixels in ten of eleven clocks
        if (b >= 0 && b % 11 != 10 && b / 11 * 10 + b % 11 < CAM_COLS / 4) {
          int beat = b / 11 * 10 + b % 11;
          const uint16_t *p = &cam[e].px[size_t(row) * CAM_COLS + beat * 4];
          uint64_t d = uint64_t(p[0]) | uint64_t(p[1]) << 12 | uint64_t(p[2]) << 24 | uint64_t(p[3]) << 36;
          v |= 1 << e;
          if (e == 0) { top->cam_px[0] = uint32_t(d); top->cam_px[1] = (top->cam_px[1] & 0xffff0000u) | uint32_t(d >> 32); }
          else { top->cam_px[1] = (top->cam_px[1] & 0xffffu) | uint32_t(d << 16); top->cam_px[2] = uint32_t(d >> 16); }
          if (beat == CAM_COLS / 4 - 1) cam[e].in.put(row, t);
        }
      }
      top->cam_frame = f;
      top->cam_row = r;
      top->cam_valid = v;
    }
    top->clk = 0;
    if ((gap += 4) >= 11) {                             // 27 of 148.5 MHz: 4 edges in 11 clocks
      gap -= 11;
      top->heat_clk = !top->heat_clk;
      if (!top->heat_clk) {
        thm_tick++;
        if (!thm.empty() && thm_tick - thm.front() >= int64_t(THM_ROWS) * THM_LINE) thm.pop_front();
        int64_t n = thm.empty() ? -1 : thm_tick - thm.front();
        bool in = n >= 0;
        top->heat_vsync = in;
        top->heat_valid = in && n % THM_LINE < THM_COLS;
        if (top->heat_valid) top->heat_data = heat[(n / THM_LINE) * THM_COLS + n % THM_LINE];
        if (in && n % THM_LINE == THM_COLS - 1) thm_in.put(n / THM_LINE, t);
      }
    }
    top->eval();
    t++;
  }
  top->a = 1;
  for (int i = 0; i < 4; i++) { top->clk = 1; top->eval(); top->clk = 0; top->eval(); }

  FILE *f = fopen(out.c_str(), "wb");
  fwrite(screen.data(), 1, screen.size(), f);
  fwrite(ok.data(), 1, ok.size(), f);
  fclose(f);
  f = fopen(log.c_str(), "w");
  fprintf(f, "clocks %lld\nlate %u\n", (long long)t, top->q);
  thm_in.print(f, "heat", went[0][SCR_ROWS / 2]);
  for (int e = 0; e < 2; e++) {
    cam[e].in.print(f, e ? "in1" : "in0", went[e][SCR_ROWS / 2]);
    fprintf(f, "out%d", e);
    for (auto v : went[e]) fprintf(f, " %lld", (long long)v);
    fprintf(f, "\n");
  }
  fclose(f);
  delete top;
  return 0;
}

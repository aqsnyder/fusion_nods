// Plays the cameras, the thermal core and the screens round the simulated FPGA, at full size and in real time: 148.5 million clocks
// to the second for the FPGA and 27 million for the thermal core.
//
//   tb --cfg words.bin --left camera.raw --right camera.raw --heat thermal.raw --frames 3 --out screens.raw --log log.txt
//      [--then words.bin]... [--lost 5] [--gone 5] [--half 1] [--shifts words.bin [--hold 4]...] [--rows 2160 --row 1100 --frame 2475000] [--skip 0]
//      [--core 640,512,750,88,162000 [--shakes 2430]]
//
// A camera answers the sync as an IMX585 does, with all that it sends besides the picture (link.h). Its file holds 2162 rows of 3840 pixels, the
// first and the last of them beyond the picture, or as many as --rows says and two more; --row and --frame are the clocks of a row and of a frame.
// The left one's link pauses for a clock after every ten groups, the right one's never. In picture `gone` the left camera doesn't answer.
// The screens show 1760 rows, or as many less above and below as --skip says. The thermal core answers with 512 rows of 640, delayed as in its
// data sheet; from frame `lost` on it no longer does. --core describes another one: columns, rows, clocks in a row, empty rows between two
// pictures, and clocks from the sync to the first of these, all of 27 MHz. With --shakes its pictures come by turns so many clocks too early and too late.
// Frame number `frames` is written out, and when each row went in and came out. For each
// `then` the words are written during the pause after a frame, as when the wearer chooses another picture, and the frame after it is written
// out as well. With --half the cameras add 2 x 2 pixels: 1082 rows of 1920.
// A camera's file may hold several pictures, which come one after the other; the last one stays. --shifts holds 2 x 135 words for each
// picture that is shown, how far every tile has moved, and they are written shortly before the picture begins. --hold is the number of a
// picture for which the cameras are to get no sync, so that they go on exposing: that is written with them.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <string>
#include <vector>

#include "../../firmware/include/fpga_regs.h"
#include "Vgoggle.h"
#include "link.h"
#include "memory.h"
#include "verilated.h"

static const int CAM_COLS = 3840;
struct Core { int cols = 640, rows = 512, line = 750, blank = 88, wait = 162000; };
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
  int pictures = 0, now = -1;                           // in the file, and which one of them comes
  int64_t start = -1;                                   // the clock in which its sync fell
  Link link;
  Rows in{0};
};

int main(int argc, char **argv) {
  std::string name[2], hot, out, log, moved;
  std::vector<std::string> cfg;
  std::vector<int> holds;
  Core core;
  int frames = 3, lost = 1 << 30, gone = 1 << 30, half = 0, shakes = 0, cam_rows = 2160, cam_row = 1100, frame = 2475000, skip = 0;
  for (int i = 1; i + 1 < argc; i += 2) {
    std::string k = argv[i], v = argv[i + 1];
    if (k == "--cfg" || k == "--then") cfg.push_back(v); else if (k == "--left") name[0] = v; else if (k == "--right") name[1] = v;
    else if (k == "--heat") hot = v; else if (k == "--frames") frames = atoi(v.c_str()); else if (k == "--out") out = v;
    else if (k == "--log") log = v; else if (k == "--lost") lost = atoi(v.c_str());
    else if (k == "--gone") gone = atoi(v.c_str());
    else if (k == "--half") half = atoi(v.c_str()); else if (k == "--shifts") moved = v; else if (k == "--hold") holds.push_back(atoi(v.c_str()));
    else if (k == "--rows") cam_rows = atoi(v.c_str()); else if (k == "--row") cam_row = atoi(v.c_str()); else if (k == "--frame") frame = atoi(v.c_str());
    else if (k == "--skip") skip = atoi(v.c_str()); else if (k == "--shakes") shakes = atoi(v.c_str());
    else if (k == "--core") {
      if (sscanf(v.c_str(), "%d,%d,%d,%d,%d", &core.cols, &core.rows, &core.line, &core.blank, &core.wait) != 5) return 1;
    }
    else { fprintf(stderr, "what is %s?\n", k.c_str()); return 1; }
  }
  std::vector<std::vector<uint32_t>> words;
  for (auto &c : cfg) words.push_back(load<uint32_t>(c.c_str(), 0));
  const int last = frames + int(cfg.size()) - 1, below = SCR_ROWS - skip;       // the first row that the screens don't show any more
  Camera cam[2];
  const int cols = half ? CAM_COLS / 2 : CAM_COLS, rows = half ? cam_rows / 2 + 2 : cam_rows + 2;
  for (int e = 0; e < 2; e++) {
    cam[e].px = load<uint16_t>(name[e].c_str(), 0);
    cam[e].pictures = cam[e].px.size() / (size_t(cols) * rows);
    if (!cam[e].pictures) { fprintf(stderr, "%s is too small\n", name[e].c_str()); return 1; }
    cam[e].in.rows = rows;
    cam[e].link = {.rows = cam_rows, .row = cam_row, .half = bool(half), .late = 20, .gap = e ? 0 : 10, .shr = 1000 + e};
  }
  std::vector<uint32_t> shifts;
  if (!moved.empty()) shifts = load<uint32_t>(moved.c_str(), 0);
  static const int TILES = 135;
  int64_t began = -1;                                   // when the last picture began, how many have, and how many of them the cameras were told to send
  int pictures = 0, sent = 0;
  Memory mem[2];
  auto heat = load<uint16_t>(hot.c_str(), size_t(core.cols) * core.rows);
  std::vector<uint8_t> screen[2], ok[2];                // a picture of each, and which groups of it had all they needed
  std::deque<std::vector<uint8_t>> whole[2], good[2];   // those that are ready. One screen may begin its next picture before the other ends its last
  for (int e = 0; e < 2; e++) { screen[e].resize(size_t(SCR_ROWS) * SCR_COLS * 3); ok[e].resize(size_t(SCR_ROWS) * 960); }
  FILE *f = fopen(out.c_str(), "wb");
  std::vector<int64_t> went[2];
  went[0].assign(SCR_ROWS, -1);
  went[1].assign(SCR_ROWS, -1);

  Verilated::randSeed(3);                               // for what the memory blocks hold at first (rtl/common/ram.sv)
  Vgoggle *top = new Vgoggle;
  top->clk = 0;
  top->rst = 1;
  top->heat_clk = 0;
  int64_t t = 0, thm_tick = 0;
  std::deque<int64_t> thm;                              // when the core begins its next pictures: one is still being read out when the next is asked for
  Rows thm_in{size_t(core.rows)};
  int gap = 0, shown[2] = {0, 0}, y[2] = {-1, -1}, x[2] = {0, 0}, gy[2] = {-1, -1}, gx[2] = {0, 0};
  bool vs = false, sync = false;
  size_t w = 0, set = 0;
  int asked = 0, written = frames - 1;                  // pictures asked of the thermal core, and the last one that is in the file
  while (written < last) {
    // What the FPGA gives out before this clock's edge
    if (t > 20) {
      bool told = top->cam_vs && !vs;
      if (told) {
        for (int e = 0; e < 2; e++) { cam[e].start = t + 7 * e; cam[e].now = std::min(sent, cam[e].pictures - 1); }
        if (++sent == gone) cam[0].start = -1;
      }
      if (told || (began >= 0 && t - began == frame)) {
        began = t;
        pictures++;
      }
      if (top->heat_sync && !sync && ++asked < lost) thm.push_back(thm_tick + core.wait + int64_t(core.blank) * core.line + (asked % 2 ? shakes : -shakes));
      vs = top->cam_vs;
      sync = top->heat_sync;
    }
    for (int e = 0; e < 2; e++) {
      if (top->scr_vs >> e & 1) {
        shown[e]++;
        y[e] = gy[e] = skip - 1;
        gx[e] = 960;
      }
      bool keep = shown[e] >= frames && shown[e] <= last;
      if (top->scr_hs >> e & 1) { y[e]++; x[e] = 0; if (keep) went[e][y[e]] = -1; }
      if ((top->scr_valid >> e & 1) && keep) {
        if (went[e][y[e]] < 0) went[e][y[e]] = t;
        for (int h = 0; h < 2; h++) for (int c = 0; c < 3; c++) {
          int bit = ((e * 2 + h) * 3 + c) * 8;
          screen[e][(size_t(y[e]) * SCR_COLS + h * SCR_COLS / 2 + x[e]) * 3 + c] = top->scr_px[bit / 32] >> (bit % 32) & 255;
        }
      }
      if ((top->scr_valid >> e & 1) && ++x[e] == SCR_COLS / 2 && y[e] == below - 1 && keep) {
        whole[e].push_back(screen[e]);
        good[e].push_back(ok[e]);
      }
      if (top->o_valid >> e & 1) {
        if (gx[e] >= 960) { gx[e] = 0; gy[e]++; }
        if (keep && gy[e] < below) ok[e][size_t(gy[e]) * 960 + gx[e]] = top->o_ok >> e & 1;
        gx[e]++;
      }
    }
    if (!whole[0].empty() && !whole[1].empty()) {
      for (auto &q : {whole, good})
        for (int e = 0; e < 2; e++) {
          fwrite(q[e].front().data(), 1, q[e].front().size(), f);
          q[e].pop_front();
        }
      if (++written < last) { set++; w = 0; }
    }
    for (int e = 0; e < 2; e++)
      mem[e].edge(t, top->ar_valid >> e & 1, top->ar_addr >> 24 * e & 0xffffff, top->ar_len >> 3 * e & 7, top->r_ready >> e & 1,
                  top->aw_valid >> e & 1, top->aw_addr >> 24 * e & 0xffffff, top->w_valid >> e & 1, &top->w_data[16 * e]);
    top->clk = 1;
    top->eval();

    // What it is given after the edge
    top->ar_ready = mem[1].ar_ready << 1 | mem[0].ar_ready;
    top->r_valid = mem[1].r_valid << 1 | mem[0].r_valid;
    top->r_last = mem[1].r_last << 1 | mem[0].r_last;
    top->aw_ready = mem[1].aw_ready << 1 | mem[0].aw_ready;
    top->w_ready = mem[1].w_ready << 1 | mem[0].w_ready;
    top->b_valid = mem[1].b_valid << 1 | mem[0].b_valid;
    for (int e = 0; e < 2; e++) mem[e].give(&top->r_data[16 * e]);
    if (t == 10) top->rst = 0;
    top->we = 0;
    if (t > 12 && w < words[set].size()) {
      top->we = 1;
      top->a = words[set][w];
      top->d = words[set][w + 1];
      w += 2;
    } else if (began >= 0 && t - began >= frame - 1000 && t - began < frame - 1000 + 2 * TILES && size_t(pictures + 1) * 2 * TILES <= shifts.size()) {
      int i = t - began - (frame - 1000);
      top->we = 1;
      top->a = FPGA_SHIFT | (i / TILES) << 8 | (i % TILES / 15) << 4 | i % TILES % 15;
      top->d = shifts[size_t(pictures) * 2 * TILES + i];
    } else if (began >= 0 && t - began == frame - 500 && std::count(holds.begin(), holds.end(), pictures + 1)) {
      top->we = 1;
      top->a = FPGA_HOLD;
      top->d = 16 | ((pictures + 1) & 15);
    }
    top->cam_valid = 0;
    for (int e = 0; e < 2; e++) {
      if (cam[e].start < 0) continue;
      Link::Word w = cam[e].link.at(t - cam[e].start);
      if (!w.valid) continue;
      if (w.y >= 0) {
        const uint16_t *p = &cam[e].px[(size_t(cam[e].now) * rows + w.y) * cols + w.x * 4];
        w.data = uint64_t(p[0]) | uint64_t(p[1]) << 12 | uint64_t(p[2]) << 24 | uint64_t(p[3]) << 36 | w.data << 48;
        if (w.x == cols / 4 - 1) cam[e].in.put(w.y, t);
      }
      top->cam_valid |= 1 << e;
      top->cam_type = (top->cam_type & ~(63 << 6 * e)) | w.type << 6 * e;
      top->cam_data[2 * e] = uint32_t(w.data);
      top->cam_data[2 * e + 1] = uint32_t(w.data >> 32);
    }
    top->clk = 0;
    if ((gap += 4) >= 11) {                             // 27 of 148.5 MHz: 4 edges in 11 clocks
      gap -= 11;
      top->heat_clk = !top->heat_clk;
      if (!top->heat_clk) {
        thm_tick++;
        if (!thm.empty() && thm_tick - thm.front() >= int64_t(core.rows) * core.line) thm.pop_front();
        int64_t n = thm.empty() ? -1 : thm_tick - thm.front();
        bool in = n >= 0;
        top->heat_vsync = in;
        top->heat_valid = in && n % core.line < core.cols;
        if (top->heat_valid) top->heat_data = heat[(n / core.line) * core.cols + n % core.line];
        if (in && n % core.line == core.cols - 1) thm_in.put(n / core.line, t);
      }
    }
    top->eval();
    t++;
  }
  uint32_t status[16];                                  // regs/status.csv
  for (int a = 0; a < 16; a++) {
    top->a = a;
    for (int i = 0; i < 2; i++) { top->clk = 1; top->eval(); top->clk = 0; top->eval(); }
    status[a] = top->q;
  }

  fclose(f);
  f = fopen(log.c_str(), "w");
  fprintf(f, "clocks %lld\nlate %u\nlight0 %u\nlight1 %u\npictures %u\npast_late %u\naverages %u\n", (long long)t, status[1], status[4], status[5], status[6],
          status[7] & 0xffffff, status[7] >> 30);
  for (int e = 0; e < 2; e++) fprintf(f, "sent%d %u\ntaken%d %u\n", e, status[11 + e], e, status[13 + e]);
  fprintf(f, "core %u\n", status[15]);
  fprintf(f, "memory %lld\n", (long long)(mem[0].read_words + mem[0].written_words + mem[1].read_words + mem[1].written_words));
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

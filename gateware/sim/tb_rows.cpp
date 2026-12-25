// Plays an IMX585 behind Efinix's receiver, by day and at night, with all of its rows and with a window, and one that fails, for the block that takes
// the picture out of all this. It stands alone here, so that every case costs a moment only.
#include <cstdio>
#include <cstdlib>
#include <vector>

#include "../../firmware/include/fpga_regs.h"
#include "Vrows_bench.h"
#include "link.h"
#include "verilated.h"

static int bad = 0;
static void is(const char *where, const char *what, int64_t got, int64_t want, int64_t give = 0) {
  if (got >= want - give && got <= want + give) return;
  printf("BAD %s: %s is %lld and should be %lld\n", where, what, (long long)got, (long long)want);
  bad++;
}

static uint64_t pixels(int picture, int y, int x) {     // four of them
  return ((uint64_t(Link::rubbish(y * 1024 + x, picture)) << 24) ^ Link::rubbish(x, y + 4096 * picture)) & 0xffffffffffff;
}

enum Camera { SENDS, SILENT, STOPS, LOSES_A_ROW, OFF }; // what it does with a picture. Off: it gets no sync, and the receiver sees rubbish on its lines
struct Case {
  const char *name;
  int rows, row, whole;
  bool half;
  int gap;
  int unsteady;                                         // pictures at the beginning that are not to be seen
  std::vector<Camera> pictures;
  std::vector<int> held;                                // pictures, counted from 1, for which the camera gets no sync
};

static void play(const Case &c) {
  Verilated::randSeed(3);                               // for what the memory blocks hold at first (rtl/common/ram.sv)
  Vrows_bench *top = new Vrows_bench;
  Link link{.rows = c.rows, .row = c.row, .half = c.half, .late = 20, .gap = c.gap};
  const int frame = c.whole * c.row, total = c.pictures.size();
  const uint32_t words[][2] = {{FPGA_FRAME, uint32_t(frame)}, {FPGA_CAM_ROW, uint32_t(c.row)}, {FPGA_CAM_ROWS, uint32_t(c.rows)},
                               {FPGA_CAM_SKIP, uint32_t(c.unsteady << 6 | link.left() << 4 | link.above())}, {FPGA_CTRL, uint32_t(c.half << 7 | 0x11)}};
  size_t w = 0;
  int picture = 0, y = -1, x = 0, wrong = 0, late_first = 1 << 30, seen = 0;
  bool steady = false, wide = true, held = false;
  int64_t began = 0, sync = -1, row_at = 0, first_row = -1;
  auto ends = [&] {                                     // a picture is over: did it come as it should?
    const Camera does = c.pictures[picture - 1];
    const bool own = does == SILENT || does == OFF;
    char where[100];
    snprintf(where, sizeof where, "%s, picture %d", c.name, picture);
    if (held) { is(where, "rows of a picture that was held", y + 1, 0); is(where, "SENT", top->sent, 0); return; }
    seen = does == OFF ? 0 : seen + !own;
    is(where, "rows", y + 1, does == STOPS ? 500 : link.wants());
    is(where, "every row whole", wide, 1);
    is(where, "groups that aren't right", does == LOSES_A_ROW ? 0 : wrong, 0);
    is(where, "steady", steady, !own && seen > c.unsteady);
    is(where, "clocks from a row's beginning to its pixels, at least one", late_first > 0, 1);
    is(where, "first row, in rows after the sync", (first_row - began + c.row / 2) / c.row, Link::FIRST + link.above() * link.step());
    int came = does == STOPS ? 500 + link.above() : does == LOSES_A_ROW ? link.sends() - 1 : own ? 0 : link.sends();
    is(where, "SENT, rows", top->sent & 0xfff, came);
    if (!own) is(where, "SENT, clock of the first row", int64_t(top->sent >> 12) * 4, Link::FIRST * c.row + link.late, 8);
    const bool goes = picture < int(c.pictures.size()) && c.pictures[picture] == OFF;       // it has been switched off already
    if (!own && !goes) is(where, "TAKEN", top->taken, uint32_t((link.all() ? 0x10 : 0x14) << 24 | c.half << 22 | 3 << 20 | (1000 + picture)));
    if (does == OFF || goes) is(where, "TAKEN", top->taken, 0);
  };
  for (int64_t t = -10; picture <= total; t++) {
    top->clk = 1;
    top->eval();
    top->rst = t < -5;
    top->we = t >= 0 && w < sizeof words / sizeof *words;
    if (top->we) { top->a = words[w][0]; top->d = words[w][1]; w++; }
    else if (t - began == frame - 1000) {
      top->we = 1;
      top->a = FPGA_HOLD;
      top->d = 0;
      for (int h : c.held) if (h == picture + 1) top->d = 16 | (h & 15);
    } else if (t - began == frame - 900 && picture < total) {
      top->we = 1;
      top->a = FPGA_CTRL;
      top->d = c.half << 7 | (c.pictures[picture] != OFF) << 4 | 1;
    }
    if (top->begins) {
      const bool asked = top->asked;
      top->clk = 0; top->eval();                        // SENT stands a clock later
      top->clk = 1; top->i_valid = 0; top->eval();
      t++;
      if (picture) ends();
      picture++;
      if (picture > total) break;
      began = t - 1;
      y = -1; x = 0; wrong = 0; late_first = 1 << 30; first_row = -1; steady = held = false; wide = true;
      for (int h : c.held) held |= h == picture;
      is(c.name, "told to send", asked, !held && c.pictures[picture - 1] != OFF);
      sync = !held && c.pictures[picture - 1] != SILENT ? began : -1;
      link.shr = 1000 + picture;
    }
    Link::Word in;
    if (sync >= 0) in = link.at(t - sync);
    const Camera does = picture ? c.pictures[picture - 1] : SILENT;
    if (does == STOPS && in.valid && in.type == Link::PIXELS && (t - sync - link.late) / c.row >= Link::FIRST + (link.above() + 500) * link.step()) in = {};
    if (does == LOSES_A_ROW && (t - sync - link.late) / c.row / link.step() == 700) in.valid = false;
    top->i_valid = in.valid;
    top->i_type = in.type;
    top->i_data = in.y >= 0 ? pixels(picture, in.y, in.x) : in.data;
    top->clk = 0;
    top->eval();
    // What comes out
    if (top->o_row) {
      if (y >= 0 && x != link.groups()) wide = false;
      if (top->o_frame != (y < 0)) wide = false;
      if (first_row < 0) { first_row = t; steady = top->steady; }
      y++;
      x = 0;
      row_at = t;
    }
    if (top->o_valid) {
      if (x == 0) late_first = std::min<int64_t>(late_first, t - row_at);
      wrong += top->o_px != (does == SILENT || does == OFF ? 0 : pixels(picture, y, x));
      x++;
    }
  }
  delete top;
}

int main() {
  const std::vector<Case> cases = {
      {"by day", 2160, 1100, 2250, false, 0, 2, {SENDS, SENDS, SENDS, SILENT, SENDS, STOPS, SENDS, LOSES_A_ROW, SENDS, OFF, SENDS, SENDS, SENDS}, {}},
      {"by day, with gaps", 2160, 1100, 2250, false, 10, 0, {SENDS, SENDS}, {}},
      {"at night", 2160, 1100, 2250, true, 0, 1, {SENDS, SENDS, SENDS, SENDS, SILENT, SENDS}, {3}},
      {"a window by day", 1456, 1598, 1550, false, 0, 0, {SENDS, SILENT, SENDS}, {}},
      {"a window at night", 1456, 1598, 1550, true, 10, 1, {SENDS, SENDS, SILENT, SENDS}, {}},
  };
  int pictures = 0;
  for (auto &c : cases) {
    play(c);
    pictures += c.pictures.size();
  }
  printf("%d pictures out of all that the cameras send, %d things wrong\n", pictures, bad);
  return bad != 0;
}

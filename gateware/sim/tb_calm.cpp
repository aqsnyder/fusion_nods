// Plays one camera at night, the microcontroller that writes the shifts, and the memory, round the noise reduction of one eye.
//
//   tb --cfg words.bin --px pictures.raw --shifts words.bin --frames 6 --out shown.raw --kept kept.raw [--holds words.bin] [--dead 3]... [--rows 1082]
//
// Pictures are 1082 rows of 1920 pixels of 16 bits, or as many as --rows says, one after the other. Shifts are 135 table words for each picture, in the order of the
// tiles. Written out are what is shown, and what lies in the memory after each picture. While a picture `dead` comes in the memory is off.
// Holds are what the microcontroller writes into the register HOLD before each picture. A picture that the camera doesn't send then is left
// out, although it stands in the file.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <string>

#include "../../firmware/include/fpga_regs.h"
#include "Vcalm_bench.h"
#include "memory.h"
#include "verilated.h"

static const int COLS = 1920, ROW = 2200, FIRST = 26400, FRAME = 2475000, TILES = 135;

template <class T> static std::vector<T> load(const std::string &name) {
  FILE *f = fopen(name.c_str(), "rb");
  if (!f) { fprintf(stderr, "can't open %s\n", name.c_str()); exit(1); }
  fseek(f, 0, SEEK_END);
  std::vector<T> v(ftell(f) / sizeof(T));
  rewind(f);
  if (fread(v.data(), sizeof(T), v.size(), f) != v.size()) exit(1);
  fclose(f);
  return v;
}

int main(int argc, char **argv) {
  std::string cfg, px, sh, out, kept, ho;
  std::vector<int> dead;
  int frames = 1, ROWS = 1082;
  for (int i = 1; i + 1 < argc; i += 2) {
    std::string k = argv[i], v = argv[i + 1];
    if (k == "--cfg") cfg = v; else if (k == "--px") px = v; else if (k == "--shifts") sh = v; else if (k == "--out") out = v;
    else if (k == "--kept") kept = v; else if (k == "--frames") frames = atoi(v.c_str()); else if (k == "--dead") dead.push_back(atoi(v.c_str())); else if (k == "--holds") ho = v;
    else if (k == "--rows") ROWS = atoi(v.c_str());
    else { fprintf(stderr, "what is %s?\n", k.c_str()); return 1; }
  }
  auto words = load<uint32_t>(cfg), shifts = load<uint32_t>(sh), holds = ho.empty() ? std::vector<uint32_t>(frames) : load<uint32_t>(ho);
  auto pixels = load<uint16_t>(px);
  FILE *fo = fopen(out.c_str(), "wb"), *fk = fopen(kept.c_str(), "wb");
  Verilated::randSeed(3);                               // for what the memory blocks hold at first (rtl/common/ram.sv)
  auto *top = new Vcalm_bench;
  Memory mem;
  std::vector<uint16_t> shown(size_t(COLS) * ROWS);
  int row = -1, col = 0, late = 0, pictures = 0;
  bool sent = false;
  int64_t delay = 0, words_before = 0, words_most = 0;  // clocks from a row's last pixel to its first one coming out; words of the memory in a picture
  std::vector<int64_t> in(ROWS);
  top->rst = 1;
  size_t w = 0;
  for (int64_t t = -20; t < int64_t(frames) * FRAME; t++) {
    int f = t < 0 ? -1 : t / FRAME;
    int64_t n = t < 0 ? -1 : t % FRAME;
    if (n == FRAME - 1) {                               // the picture is over
      fwrite(shown.data(), 2, shown.size(), fo);
      uint32_t side = uint32_t(pictures & 1) << 23;
      for (int r = 0; r < ROWS; r++) fwrite(&mem.data[side | r << 12 | 256], 2, COLS, fk);
      printf("picture %d %s, %d rows out, averages there %d, rows too late %d\n", f, sent ? "sent" : "held", row + 1, top->good, late);
      row = -1;
      late = 0;
      words_most = std::max(words_most, mem.read_words + mem.written_words - words_before);
      words_before = mem.read_words + mem.written_words;
    }
    mem.dead = std::count(dead.begin(), dead.end(), f);
    late += top->late;
    if (top->o_row) { row++; col = 0; }
    if (top->o_frame) row = 0;
    if (top->o_valid && row >= 0 && row < ROWS && col < COLS) {
      if (col == 0 && sent) delay = std::max(delay, t - in[row]);
      uint64_t v = top->o_px;
      for (int i = 0; i < 4; i++) shown[size_t(row) * COLS + col + i] = v >> 12 * i & 4095;
      col += 4;
    }
    mem.edge(t, top->ar_valid, top->ar_addr, top->ar_len, top->r_ready, top->aw_valid, top->aw_addr, top->w_valid, &top->w_data[0]);
    top->clk = 1;
    top->eval();
    if (n == 0) sent = top->sends;
    top->ar_ready = mem.ar_ready; top->r_valid = mem.r_valid; top->r_last = mem.r_last; mem.give(&top->r_data[0]);
    top->aw_ready = mem.aw_ready; top->w_ready = mem.w_ready; top->b_valid = mem.b_valid;
    top->rst = t < -10;
    top->we = 0;
    if (t >= -10 && w < words.size()) {
      top->we = 1;
      top->a = words[w];
      top->d = words[w + 1];
      w += 2;
    } else if (n >= FRAME - 200 && n <= FRAME - 200 + TILES && f + 1 < frames) {        // the shifts for the next picture, and whether it is held
      int i = n - (FRAME - 200);
      top->we = 1;
      top->a = i == TILES ? FPGA_HOLD : FPGA_SHIFT | (i / 15) << 4 | i % 15;
      top->d = i == TILES ? holds[f + 1] : shifts[size_t(f + 1) * TILES + i];
    }
    top->soon = t == -1 || (n == FRAME - 1 && f + 1 < frames);
    pictures += n == 0;
    int64_t m = n < 0 ? -1 : n - FIRST;
    int r = m < 0 ? -1 : m / ROW, c = m % ROW, b = c - 20;
    top->i_row = sent && m >= 0 && r < ROWS && c == 0;
    top->i_frame = top->i_row && r == 0;
    top->i_valid = sent && m >= 0 && r < ROWS && b >= 0 && b % 11 != 10 && b / 11 * 10 + b % 11 < COLS / 4;
    if (top->i_valid) {
      int beat = b / 11 * 10 + b % 11;
      const uint16_t *p = &pixels[(size_t(f) * ROWS + r) * COLS + beat * 4];
      top->i_px = uint64_t(p[0]) | uint64_t(p[1]) << 12 | uint64_t(p[2]) << 24 | uint64_t(p[3]) << 36;
      in[r] = t;
    }
    top->clk = 0;
    top->eval();
  }
  printf("clocks from a row in to the row out: %lld\nwords of the memory in a picture: %lld\n", (long long)delay, (long long)words_most);
  fclose(fo);
  fclose(fk);
  return 0;
}

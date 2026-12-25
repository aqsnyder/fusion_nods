// Plays a thermal core and writes down the 8 bits that the FPGA makes of its pictures.
//
//   tb --core 640,512,750,88 --px pictures.raw --pictures 3 --plateau 300 --even 400 --out seen.raw
//
// The core: columns, rows, clocks of 27 MHz to a row, empty rows. Its pictures are values of 16 bits, one picture after the other. What comes out is laid down where
// the FPGA says that a picture and its rows begin, and what falls beside the picture is an error.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

#include "Vheat_bench.h"
#include "verilated.h"

int main(int argc, char **argv) {
  int cols = 0, rows = 0, line = 0, blank = 0, pictures = 1, plateau = 0, even = 0;
  std::string px, out;
  for (int i = 1; i + 1 < argc; i += 2) {
    std::string k = argv[i], v = argv[i + 1];
    if (k == "--core") sscanf(v.c_str(), "%d,%d,%d,%d", &cols, &rows, &line, &blank);
    else if (k == "--px") px = v; else if (k == "--out") out = v; else if (k == "--pictures") pictures = atoi(v.c_str());
    else if (k == "--plateau") plateau = atoi(v.c_str()); else if (k == "--even") even = atoi(v.c_str());
    else { fprintf(stderr, "what is %s?\n", k.c_str()); return 1; }
  }
  std::vector<uint16_t> heat(size_t(cols) * rows * pictures);
  std::vector<uint8_t> seen(heat.size());
  FILE *f = fopen(px.c_str(), "rb");
  if (!f || fread(heat.data(), 2, heat.size(), f) != heat.size()) { fprintf(stderr, "can't read %s\n", px.c_str()); return 1; }
  fclose(f);
  Verilated::randSeed(3);                               // for what the memory blocks hold at first (rtl/common/ram.sv)
  auto *top = new Vheat_bench;
  top->is_320 = cols == 320;
  top->plateau = plateau;
  top->even = even;
  int picture = -1, row = 0, col = 0, beside = 0;
  const int64_t whole = int64_t(line) * (rows + blank);
  // The core's clock has 27 MHz and the FPGA's 148.5: a step is a quarter of the FPGA's period and a 22nd part of the core's
  for (int64_t step = 0, tick = -40; tick < whole * pictures; step++) {
    const bool ours = step % 2 == 0;
    if (ours) {
      top->clk = !top->clk;
      if (top->clk) top->rst = tick < -20;
    }
    if (step % 11 == 0) {
      top->heat_clk = !top->heat_clk;
      if (!top->heat_clk) {                             // the core changes its lines with the falling edge
        tick++;
        const int64_t n = tick < 0 ? 0 : tick % whole;
        const bool in = tick >= 0 && n < int64_t(line) * rows;
        top->heat_vsync = in;
        top->heat_valid = in && n % line < cols;
        top->heat_data = top->heat_valid ? heat[(tick / whole * rows + n / line) * cols + n % line] : rand();
      }
    }
    if (!ours && step % 11) continue;
    top->eval();
    if (!ours || !top->clk || !top->o_valid) continue;
    if (top->o_first) { picture++; row = col = 0; } else if (top->o_row) { row++; col = 0; } else col++;
    if (picture < 0 || picture >= pictures || row >= rows || col >= cols) beside++;
    else seen[(size_t(picture) * rows + row) * cols + col] = top->o_px;
  }
  f = fopen(out.c_str(), "wb");
  fwrite(seen.data(), 1, seen.size(), f);
  fclose(f);
  if (beside || picture != pictures - 1 || row != rows - 1 || col != cols - 1 || !top->ready)
    printf("%d pixels beside the picture, the last one at %d, %d of picture %d, ready %d\n", beside, row, col, picture, top->ready);
  return beside || picture != pictures - 1 || row != rows - 1 || col != cols - 1 || !top->ready;
}

// What comes out of Efinix's CSI-2 receiver while an IMX585 sends a picture, for every clock since the fall of its XVS. The order of its rows
// and columns is the one in Sony's data sheet, pages 34 to 38, which board B's page links to. The sheet doesn't say in which row a window
// begins: here it is the same one (Q-98). Everything that isn't picture holds rubbish.
#pragma once
#include <cstdint>

struct Link {
  static constexpr int PIXELS = 0x2c, ABOUT = 0x12, BLACK = 0x37, FIRST = 38;   // CSI-2's data types, and the row in which the first pixels come
  int rows = 2160, row = 1100;                          // of the picture that the FPGA keeps, and clocks from one XHS to the next
  bool half = false;                                    // 2 x 2 pixels are added up: half the rows and columns, and two XHS for a row
  int late = 20;                                        // clocks from XHS to a row's first data
  int gap = 0;                                          // a clock without data comes after so many with them. 0: never
  int shr = 0;                                          // what the camera says of itself
  bool columns_round = true, rows_round = true;

  bool all() const { return rows == 2160; }             // else it reads a window
  int step() const { return half ? 2 : 1; }
  int above() const { return all() ? (half ? 5 : 11) : (half ? 0 : 1); }        // rows and groups of four before those that the FPGA wants
  int left() const { return all() ? (half ? 1 : 2) : 0; }
  int wants() const { return half ? rows / 2 + 2 : rows + 2; }
  int groups() const { return half ? 480 : 960; }
  int sends() const { return all() ? (half ? 1090 : 2180) : (half ? rows / 2 + 2 : rows + 4); }

  static uint32_t rubbish(int a, int b) { return uint32_t(a * 2654435761u ^ b * 2246822519u) * 3266489917u; }
  uint8_t about(int byte) const {
    switch (byte) {
      case 1: return all() ? 0x10 : 0x14;               // WINMODE
      case 3: return columns_round << 5;
      case 12: return rows_round << 5;
      case 16: return half << 1;
      case 34: return shr;
      case 36: return shr >> 8;
      case 37: return shr >> 16;
      default: return byte % 3 == 2 ? 0x55 : rubbish(byte, 1) >> 24;
    }
  }

  // y and x: row and group of four among those that the FPGA wants, or -1. Then the data are the caller's
  struct Word { bool valid = false; int type = 0, y = -1, x = -1; uint64_t data = 0; };
  Word at(int64_t n) const {
    Word w;
    n -= late;
    if (n < 0) return w;
    int h = n / row, ends = FIRST + sends() * step();
    if (h < 18 - step() || h >= ends + step()) return w;                        // before that and after it the link only says that a picture begins and ends
    bool says = h < 18 || h >= ends;
    int c = n - int64_t(h < 18 ? 18 - step() : h & ~(step() - 1)) * row;        // clocks since the XHS with which this row began. At night all of them are even
    if (says) {                                         // eight bytes to a word: more than the link brings in a clock
      if (c % 4 == 3 || c - c / 4 >= groups() * 6 / 8) return w;
      w.valid = true;
      w.type = ABOUT;
      for (int i = 0; i < 8; i++) w.data |= uint64_t(about((c - c / 4) * 8 + i)) << 8 * i;
      return w;
    }
    if (gap && c % (gap + 1) == gap) return w;
    if (gap) c -= c / (gap + 1);
    if (c >= groups() + 2 * left()) return w;
    w.valid = true;
    w.type = h < FIRST ? BLACK : PIXELS;
    w.data = uint64_t(rubbish(h, c)) << 20 ^ rubbish(c, h);
    if (h < FIRST) return w;
    int y = (h - FIRST) / step() - above(), x = c - left();
    if (y >= 0 && y < wants() && x >= 0 && x < groups()) { w.y = y; w.x = x; }
    return w;
  }
};

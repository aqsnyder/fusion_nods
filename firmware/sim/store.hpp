// The FPGA's flash, Winbond's W25Q128JW, bit by bit after its data sheet: commands, pages that wrap, blocks that have to be erased first, locks,
// a sleep out of which it has to be woken, and the time that all of it takes. It complains when it is spoken to while it is busy or asleep, or
// when a command doesn't end where it should.
#pragma once
#include "world.hpp"

struct Store {
  World &w;
  static constexpr size_t SIZE = 16 << 20, SLOTS[3] = {0, 0x400000, 0xa00000};
  Lasting bytes{SIZE};
  double page_takes = 0.4 * MS, block_takes = 150 * MS;                         // typical; at most 3 ms and 2 s
  double busy = -NEVER;
  bool asleep = false, may_write = false, may_lock = false;
  uint8_t locks = 0;
  int writes = 0, erases = 0;
  long broken = -1;                                     // a byte that keeps its lowest bit at 0
  bool dead = false;

  explicit Store(World &w) : w(w) {}
  bool is_busy() const { return w.t < busy; }
  uint8_t status() const { return (uint8_t)(locks | may_write << 1 | is_busy()); }
  bool locked(size_t at) const {                        // data sheet: status register memory protection, with SEC and CMP at 0
    int bp = locks >> 2 & 7;
    size_t part = bp ? SIZE >> (7 - bp) : 0;
    return locks & 0x20 ? at < part : at >= SIZE - part;
  }
  void supplied() { asleep = may_write = may_lock = false; locks = 0; busy = -NEVER; command = -1; }

  // ---- its lines ----
  int command = -1, bits = 0;
  uint8_t in = 0, out = 0, next = 0;
  size_t at = 0;
  std::vector<uint8_t> data;
  void bad(const char *what) { w.complaints.say(w.t, "FPGA's flash: %s", what); }

  void select(bool on) {
    if (on) { command = -1; bits = 0; next = 0xff; data.clear(); return; }
    if (command < 0) return;
    bool whole = bits % 8 == 0;
    size_t n = (size_t)bits / 8;
    auto ends_with = [&](size_t want) { if (!whole || n != want) bad("a command doesn't end where it should"); return whole && n == want; };
    bool may = may_write, lock = may_lock;
    if (command != 0x05 && command != 0x03 && command != 0x9f) may_write = may_lock = false;
    switch (command) {
      case 0x06: may_write = ends_with(1); break;
      case 0x50: may_lock = ends_with(1); break;
      case 0x04: ends_with(1); break;
      case 0xab: if (ends_with(1)) { asleep = false; busy = w.t + 3; } break;
      case 0xb9: if (ends_with(1)) asleep = true; break;
      case 0x01:
        if (!lock) bad(may ? "its locks would stay for good" : "locked without being allowed to");
        else if (ends_with(2)) locks = data[0] & 0x7c;
        break;
      case 0x02:
        if (!may) bad("written without being allowed to");
        else if (locked(at)) bad("written where it is locked");
        else if (whole && n > 4) program();
        else bad("a command doesn't end where it should");
        break;
      case 0xd8:
        if (!may) bad("erased without being allowed to");
        else if (locked(at)) bad("erased where it is locked");
        else if (ends_with(4)) erase();
        break;
    }
    command = -1;
  }
  void rise(bool mosi) {
    in = (uint8_t)(in << 1 | mosi);
    if (++bits % 8 == 0) byte((size_t)bits / 8 - 1, in);
  }
  bool fall() {
    out = bits % 8 ? (uint8_t)(out << 1) : next;
    return dead || out >> 7;
  }
  void byte(size_t n, uint8_t b) {
    if (n == 0) {
      command = b;
      at = 0;
      if (asleep && b != 0xab) { bad("spoken to while it sleeps"); command = -1; bits = 1 << 20; return; }
      if (is_busy() && b != 0x05) { bad("spoken to while it is busy"); command = -1; bits = 1 << 20; return; }
    }
    if (command < 0) return;
    bool has_address = command == 0x02 || command == 0x03 || command == 0xd8;
    if (has_address && n > 0 && n < 4) at = (at << 8 | b) % SIZE;
    else if (n > 0 && command != 0x03 && command != 0x05 && command != 0x9f) data.push_back(b);
    switch (command) {
      case 0x05: next = status(); break;
      case 0x9f: next = n == 0 ? 0xef : n == 1 ? 0x60 : 0x18; break;
      case 0x03: next = n < 3 ? 0xff : bytes[(at + n - 3) % SIZE]; break;
      default: next = 0xff;
    }
  }

  // ---- what it keeps ----
  void program() {
    bool cut = w.last_deed(World::OTHER + at);
    size_t page = at & ~(size_t)255, from = data.size() > 256 ? data.size() - 256 : 0;
    for (size_t i = from; i < data.size(); i++) {
      uint8_t &b = bytes[page | ((at + i) & 255)];
      b = cut ? w.half_done(b, b & data[i]) : b & data[i];
      if ((long)(page | ((at + i) & 255)) == broken) b &= 0xfe;
    }
    busy = w.t + page_takes;
    writes++;
    if (cut) w.pull();
  }
  void erase() {
    bool cut = w.last_deed(World::OTHER + at);
    size_t block = at & ~(size_t)0xffff;
    for (size_t i = block; i < block + 0x10000; i++) bytes[i] = cut ? w.half_done(bytes[i], 0xff) : 0xff;
    busy = w.t + block_takes;
    erases++;
    if (cut) w.pull();
  }
};

// Something that takes the place of a bitstream: the FPGA loads it if its check is right, and then is what `kind` says
enum Kind : uint32_t { FIRST_DESIGN = 1, BIG_DESIGN = 2, STRANGE_DESIGN = 3 };             // the last one loads, too, but isn't ours
extern "C" uint32_t crc32(const void *bytes, size_t n);
inline std::vector<uint8_t> bitstream(Kind kind, size_t n, uint32_t seed) {
  std::vector<uint8_t> b(std::max<size_t>(n, 32));
  std::mt19937 dice(seed);
  for (uint8_t &x : b) x = (uint8_t)dice();
  uint32_t head[4] = {0x42495453, kind, (uint32_t)b.size() - 16, crc32(&b[16], b.size() - 16)};
  memcpy(b.data(), head, 16);
  return b;
}
inline uint32_t bitstream_kind(const uint8_t *b, size_t room) {
  uint32_t head[4];
  memcpy(head, b, 16);
  return head[0] == 0x42495453 && head[2] <= room - 16 && crc32(b + 16, head[2]) == head[3] ? head[1] : 0;
}

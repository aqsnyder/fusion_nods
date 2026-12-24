// What stands in the battery's place during an update: the adapter, a piece of memory on the two data lines as MicroPython's I2CTarget makes it out
// of a Raspberry Pi Pico, and the computer behind it. Here both are models, which can be made to fail. sim/run.py also lets the goggle talk to
// adapter/main.py and tools/update.py themselves ("wire").
#pragma once
#include "store.hpp"

extern "C" {
#include "../app/unit.h"
#include "../loader/wire.h"
}

struct Adapter {
  World &w;
  std::vector<uint8_t> mem = std::vector<uint8_t>(0x2000);
  size_t at = 0;
  int last = 0;
  double due = NEVER, takes = 5 * MS, byte = 10;        // when the computer has answered. A guess: 5 ms, and 100 KB a second through MicroPython
  double errors = 0;                                    // so many of the messages have a wrong bit, or get lost
  int spoiled = 0;
  bool dead = false;                                    // it has its supply, but no program runs
  std::function<std::vector<uint8_t>(const struct question &, const struct state *)> computer;      // the state only if it is whole. Nothing: no answer. Else the bytes, behind four others
  explicit Adapter(World &w) : w(w) { w.adapter = this; }
  virtual ~Adapter() { w.adapter = nullptr; }
  bool goes_wrong() { return errors > 0 && w.random() < errors * 4294967296.0 && ++spoiled; }

  // A message as the memory hears it: address, high byte first, then what is written from there on; and what it says when it is read
  virtual std::vector<uint8_t> talk(std::vector<uint8_t> out, size_t n) {
    if (goes_wrong()) out[w.random() % out.size()] ^= (uint8_t)(1 << w.random() % 8);
    at = (size_t)(out[0] << 8 | out[1]);
    for (size_t i = 2; i < out.size(); i++) mem[at++ % mem.size()] = out[i];
    std::vector<uint8_t> back;
    for (size_t i = 0; i < n; i++) back.push_back(mem[at++ % mem.size()]);
    if (n && goes_wrong()) back[w.random() % n] ^= (uint8_t)(1 << w.random() % 8);
    if (mem[0x1ff] != last) {
      struct question q;
      memcpy(&q, &mem[0x100], sizeof q);
      last = mem[0x1ff];
      due = w.t + takes + std::min(q.bytes, (uint32_t)PIECE) * byte;
    }
    return back;
  }
  virtual void answers() {
    due = NEVER;
    struct question q;
    struct state s;
    memcpy(&q, &mem[0x100], sizeof q);
    memcpy(&s, &mem[0x120], sizeof s);
    if (q.check != crc32(&q, sizeof q - 4) || goes_wrong()) return;
    std::vector<uint8_t> a = computer(q, s.check == crc32(&s, sizeof s - 4) ? &s : nullptr);
    if (a.empty()) return;
    uint32_t head[3] = {(uint32_t)last, (uint32_t)a.size() - 4, crc32_on(q.check, &a[4], a.size() - 4)};
    std::copy(a.begin() + 4, a.end(), mem.begin() + 0x1000);
    memcpy(&mem[0x10], head, sizeof head);
  }
};

// The computer, as tools/update.py does it
struct Computer {
  struct order order = {.what = order::WAIT, .number = 0, .board = BOARD, .layout = UNIT_LAYOUT, .program = {}, .calibration = {}, .design = {}, .name = {}};
  std::map<uint32_t, std::vector<uint8_t>> part;        // by enum what
  struct state seen = {};
  int hellos = 0, pieces = 0;
  bool gone = false;                                    // nobody there
  std::function<void(const struct state &)> told;       // what a test does when the goggle has reported
  std::vector<uint8_t> operator()(const struct question &q, const struct state *s) {
    std::vector<uint8_t> a(4);
    if (gone) return {};
    if (q.what == HELLO) {
      hellos++;
      if (s) seen = *s;                                 // a garbled one comes again soon
      if (s && told) told(*s);
      a.insert(a.end(), (const uint8_t *)&order, (const uint8_t *)(&order + 1));
      return a;
    }
    auto &p = part[q.what];
    pieces++;
    if (q.order == order.number && (size_t)q.from + q.bytes <= p.size()) a.insert(a.end(), p.begin() + q.from, p.begin() + q.from + q.bytes);
    return a;
  }
  void offers(uint32_t number, const char *name) {
    auto tell = [&](uint32_t what) { auto &p = part[what]; return (struct part){(uint32_t)p.size(), p.empty() ? 0 : crc32(p.data(), p.size())}; };
    order.what = order::UPDATE;
    order.number = number;
    order.program[0] = tell(PROGRAM_A);
    order.program[1] = tell(PROGRAM_B);
    order.calibration = tell(CALIBRATION);
    order.design = tell(DESIGN);
    memset(order.name, 0, sizeof order.name);
    strncpy(order.name, name, sizeof order.name - 1);
  }
};

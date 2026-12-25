// The LPDDR4 behind one port of the Ti180's memory controller: AXI4 with 512 bits, whole words. It answers in order and late, takes
// nothing while it refreshes, and can be switched off to see what the picture does without it. When its supplies come it holds anything at all.
#pragma once
#include <array>
#include <cstdint>
#include <cstring>
#include <deque>
#include <random>
#include <vector>

struct Memory {
  static constexpr int DELAY = 40, REFRESH_EVERY = 579, REFRESH_FOR = 57;       // clocks of 148.5 MHz: 3.9 us and 380 ns for all banks
  struct Read { int64_t at; uint32_t addr; bool last; };
  std::vector<uint8_t> data = std::vector<uint8_t>(1 << 24);
  std::deque<Read> reads;
  std::deque<int64_t> answers;
  std::deque<uint32_t> places;                          // addresses and words of writes that have come alone
  std::deque<std::array<uint32_t, 16>> words;
  bool ar_ready = false, r_valid = false, r_last = false, aw_ready = false, w_ready = false, b_valid = false;   // what the FPGA is given
  bool dead = false;
  int64_t read_words = 0, written_words = 0;
  uint32_t dice = 1;

  Memory() {
    std::mt19937 any(5);
    for (size_t i = 0; i < data.size(); i += 4) { uint32_t v = any(); memcpy(&data[i], &v, 4); }
  }

  bool open(int64_t t) {                                // does it take something in this clock?
    dice = dice * 1664525 + 1013904223;
    return !dead && t % REFRESH_EVERY >= REFRESH_FOR && dice >> 30 != 0;
  }

  // To be called before a clock's edge with what the FPGA drives then. What it is given after the edge stands in the variables above
  void edge(int64_t t, bool ar_valid, uint32_t ar_addr, int ar_len, bool r_ready, bool aw_valid, uint32_t aw_addr, bool w_valid, const uint32_t *w_data) {
    if (ar_valid && ar_ready) for (int i = 0; i <= ar_len; i++) reads.push_back({t + DELAY, ar_addr + 64 * i, i == ar_len});
    if (r_valid && r_ready) { reads.pop_front(); read_words++; }
    if (aw_valid && aw_ready) places.push_back(aw_addr);
    if (w_valid && w_ready) { std::array<uint32_t, 16> v; memcpy(v.data(), w_data, 64); words.push_back(v); }
    while (!places.empty() && !words.empty()) {
      memcpy(&data[places.front()], words.front().data(), 64);
      places.pop_front();
      words.pop_front();
      answers.push_back(t + DELAY);
      written_words++;
    }
    b_valid = !answers.empty() && answers.front() <= t;
    if (b_valid) answers.pop_front();
    ar_ready = open(t) && reads.size() < 64;
    aw_ready = open(t);
    w_ready = open(t);
    r_valid = !dead && !reads.empty() && reads.front().at <= t;
    r_last = r_valid && reads.front().last;
  }
  void give(uint32_t *r_data) const { if (r_valid) memcpy(r_data, &data[reads.front().addr], 64); }
};

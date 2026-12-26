// The microcontroller itself: runs the finished programs, the very bytes that are to be flashed, inside the simulated goggle: first the loader,
// and then the one that this starts. Unicorn
// (https://www.unicorn-engine.org) carries out Arm's instructions. Round them stand the parts of the STM32G474 that the port uses, written
// after ST's reference manual RM0440 and not after the port. They complain when something is used in a way that the manual, the data sheet or the
// boards don't allow: a part without its clock, a pin that doesn't lead to it, a flash that is too slow for the clock ...
// Time comes from counting: each instruction by Arm's manual of the Cortex-M4 (DDI0439), and the flash's waits with its two small caches.
#pragma once
#include <unicorn/unicorn.h>

#include <array>
#include <set>

#include "world.hpp"
extern "C" {
#include "../drivers/place.h"
#include "../port/stm32g474/chip.h"
}

#define REG(part, type, name) (part##_BASE + (uint32_t)offsetof(type##_TypeDef, name))

struct Micro {
  static constexpr uint32_t FLASH_AT = 0x08000000, BANK2 = 0x08040000, RAM_AT = 0x20000000, BACK = 0x1fff0000;
  enum { A, B, C, F = 5 };                              // the ports
  struct Region { Micro *me; uint32_t from, size; };
  World &w;
  uc_engine *uc = nullptr;
  uint8_t *flash = &w.flash[0];
  std::vector<uint8_t> ram = std::vector<uint8_t>(0x20000);
  std::map<std::string, uint32_t> symbols, loaders;     // of the program, whose variables lie at the same place in both, and of the loader
  struct Registers {                                    // of all parts, by their address
    std::vector<uint32_t> v = std::vector<uint32_t>(0x10000 + 0x40000);
    uint32_t &operator[](uint32_t a) { return v[a >> 28 == 0xe ? 0x10000 + (a >> 2 & 0x3ffff) : a >> 27 == 9 ? 0xe000 + (a >> 2 & 0xfff) : a >> 28 == 5 ? 0xf000 + (a >> 2 & 0xfff) : a >> 2 & 0xffff]; }
  } reg;
  uint32_t options = 0xffeff8aa;                        // as it comes from the factory
  uint32_t backup = 0;                                  // RCC_BDCR, the only one of the registers that outlive a reset which this board could trip over
  int starts = 0, option_writes = 0, bites = 0, crashes = 0, spoiled = 0;       // the last one: pieces of the flash that were read and couldn't be
  bool is_bad = false;                                  // the program that runs may hang or crash

  // ---- time: clocks of the processor ----
  uint64_t cycles = 0, stop_at = 0, since_c = 0;
  double since_t = 0, mhz = 16;                         // since these clocks and that moment it has run at this speed
  bool asleep = false, look = false;                    // look: something outside the program needs attention
  double now() const { return since_t + (double)(cycles - since_c) / (mhz * w.fast); }
  uint64_t at(double t) const { return since_c + (uint64_t)std::max(0.0, ceil((t - since_t) * mhz * w.fast)); }
  void speed(double m) { since_t = now(); since_c = cycles; mhz = m; }
  void until(double t) { cycles = std::max(cycles, at(t)); }                    // the program does nothing but ask whether it is ready
  void sync() { w.advance(std::max(0.0, now() - w.t)); }
  void plan() { stop_at = std::min(stop_at, std::max(cycles + 1, at(w.next()))); }                    // what was just done may bring the next event nearer

  void bad(const char *form, ...) {
    char text[160];
    va_list a;
    va_start(a, form);
    vsnprintf(text, sizeof text, form, a);
    va_end(a);
    w.complaints.say(w.t, "chip: %s", text);
  }
  [[noreturn]] void lost(const char *why) {
    listen();
    printf("NOT the program at %08x, %.6f s: %s\n", get(UC_ARM_REG_PC), w.t / SECOND, why);
    exit(2);
  }

  // ---- what an instruction costs ----
  struct Cost { uint8_t cycles, kind; };
  enum { PLAIN, IT, WFI, CPSIE };
  struct Block { uint32_t size = 0; bool wfi = false, cpsie = false; std::vector<std::array<uint32_t, 2>> parts; std::vector<uint32_t> literals; };
  std::vector<Block> blocks = std::vector<Block>(0x20000);                      // instructions in a row, by where they begin
  uint16_t half(uint32_t a) const { return (uint16_t)(flash[a - FLASH_AT] | flash[a - FLASH_AT + 1] << 8); }
  static Cost cost(uint16_t a, uint16_t b) {
    auto ones = [](unsigned v) { return (uint8_t)__builtin_popcount(v); };
    if ((a & 0xe000) != 0xe000 || (a & 0xf800) == 0xe000) {                     // 16 bits
      if ((a & 0xff00) == 0xbf00) return {1, (uint8_t)(a & 15 ? IT : a == 0xbf30 ? WFI : PLAIN)};
      if (a == 0xb662) return {1, CPSIE};
      if ((a & 0xf600) == 0xb400 || (a & 0xf000) == 0xc000) return {(uint8_t)(1 + ones(a & 0x1ff)), 0};      // push, pop, ldm, stm
      bool loads = (a & 0xf800) == 0x4800 || ((a & 0xf000) == 0x5000 && (a & 0x0e00) >= 0x0600) || ((a & 0xf000) >= 0x6000 && (a & 0xf000) < 0xa000 && a & 0x0800);
      return {(uint8_t)(loads ? 2 : 1), 0};
    }
    if ((a & 0xfe40) == 0xe800) return {(uint8_t)(1 + ones(b)), 0};             // ldm, stm
    if ((a & 0xfe40) == 0xe840) return {(uint8_t)((a & 0xfff0) == 0xe8d0 ? 2 : 3), 0};                       // tbb; ldrd, strd
    if ((a & 0xfe00) == 0xf800) return {(uint8_t)(a & 0x10 ? 2 : 1), 0};
    if ((a & 0xfe00) == 0xec00) {
      if ((a & 0xffe0) == 0xec40) return {2, 0};                                // two registers at once to or from the FPU
      return {(uint8_t)((a & 0x0120) == 0x0100 ? 2 : 1 + (b & 0xff)), 0};       // one, or many
    }
    if ((a & 0xff00) == 0xee00 && !(b & 0x10)) {
      int what = a >> 4 & 0xb;
      if (what == 8 || (what == 11 && (a & 15) == 1 && (b & 0xc0) == 0xc0)) return {14, 0};                  // divide, root
      return {(uint8_t)(what <= 1 || what == 9 || what == 10 ? 3 : 1), 0};      // multiply and add
    }
    if ((a & 0xff90) == 0xfb90) return {8, 0};                                  // whole numbers divided: 2 to 12
    return {1, 0};
  }
  struct Cache {                                        // of pieces of eight bytes; the oldest goes
    std::vector<uint32_t> line;
    size_t next = 0;
    std::vector<uint8_t> in = std::vector<uint8_t>(0x10000);
    explicit Cache(size_t n) : line(n, ~0u) {}
    bool has(uint32_t l) {
      if (in[l]) return true;
      if (line[next] != ~0u) in[line[next]] = 0;
      line[next] = l;
      in[l] = 1;
      next = (next + 1) % line.size();
      return false;
    }
  } code{128}, data{32};
  uint32_t line = ~0u, ahead = ~0u, expected = 0;
  uint64_t ahead_at = 0;
  int waits = 4;
  void fetch(uint32_t l) {                              // the piece behind the last one is read ahead
    if (l == line) return;
    if (!code.has(l)) cycles = l == ahead ? std::max(cycles, ahead_at) : cycles + (uint64_t)waits;
    line = l;
    if (l + 1 < 0x10000 && !code.in[l + 1]) { ahead = l + 1; ahead_at = cycles + (uint64_t)waits + 1; }
  }

  Block &known(uint32_t pc, uint32_t size) {
    Block &b = blocks[(pc - FLASH_AT) >> 1];
    if (b.size == size) return b;
    b = {};
    b.size = size;
    for (uint32_t p = pc, n; p < pc + size; p += n) {
      uint16_t x = half(p), y = half(p + 2);
      n = (x & 0xe000) == 0xe000 && (x & 0xf800) != 0xe000 ? 4 : 2;
      Cost c = cost(x, y);
      uint32_t l = (p + n - 1 - FLASH_AT) >> 3, from = ((p + 4) & ~3u) - FLASH_AT;
      if (b.parts.empty() || b.parts.back()[0] != l) b.parts.push_back({l, 0});
      b.parts.back()[1] += c.cycles;
      b.wfi |= c.kind == WFI;
      b.cpsie |= c.kind == CPSIE;
      if ((x & 0xf800) == 0x4800) b.literals.push_back((from + 4 * (x & 255)) >> 3);                         // constants that lie behind the code
      if ((x & 0xff7f) == 0xf85f) b.literals.push_back((from + (x & 0x80 ? y & 0xfff : -(y & 0xfff))) >> 3);
      if ((x & 0xff3f) == 0xed1f) b.literals.push_back((from + (x & 0x80 ? 4 * (y & 255) : -4 * (y & 255))) >> 3);
    }
    return b;
  }

  static void each(uc_engine *, uint64_t pc, uint32_t size, void *me) { ((Micro *)me)->step((uint32_t)pc, size); }
  void step(uint32_t pc, uint32_t size) {
    if ((look || cycles >= stop_at || pc == BACK) && !(get(UC_ARM_REG_XPSR) & 0x0600fc00)) { uc_emu_stop(uc); return; }          // not between IT and what hangs on it
    bool loader = pc >= FLASH_AT && pc < FLASH_AT + label_of(0);                // from there it goes to the program with its last few steps
    if (!loader && (running < 0 || pc < here(running) || pc >= FLASH_AT + label_of(running) + World::AREAS[AREA_PLACE_A].pages * PORT_PAGE)) lost("it has run away");
    const Block &b = known(pc, size);
    uint64_t began = cycles;
    if (pc != expected) cycles += 2;                    // a branch that is taken fills the pipeline anew
    for (auto &p : b.parts) { fetch(p[0]); cycles += p[1]; }
    for (uint32_t l : b.literals) if (!data.has(l & 0xffff)) cycles += (uint64_t)waits;
    expected = pc + size;
    if (b.wfi) { asleep = look = true; rest_from = cycles; }
    if (b.cpsie) look = true;
    if (in_call) in_calls += cycles - began;
    if (watches) turn.push_back({pc, (uint32_t)(cycles - began)});
  }

  uint64_t watched_from = 0;
  void watch() { watched_from = cycles; rested = in_calls = longest_call = longest_turn = turn_began = 0; turn.clear(); spent.clear(); }
  double works() const { return 1 - (double)rested / (double)(cycles - watched_from); }
  double calls() const { return (double)in_calls / (double)(cycles - watched_from); }

  // Where the time goes, by the program's functions: altogether, and in the longest turn of the loop
  bool watches = false;
  std::vector<std::array<uint32_t, 2>> turn;
  uint64_t turn_began = 0, longest_turn = 0;
  std::map<std::string, uint64_t> spent, spent_longest;
  std::map<uint32_t, std::string> functions;
  void turns() {
    if (!watches) return;
    std::map<uint32_t, uint64_t> by;
    for (auto &[pc, n] : turn) by[pc] += n;
    std::map<std::string, uint64_t> names;
    for (auto &[pc, n] : by) names[std::prev(functions.upper_bound(pc))->second] += n;
    for (auto &[name, n] : names) spent[name] += n;
    if (cycles - turn_began > longest_turn && turn_began) { longest_turn = cycles - turn_began; spent_longest = names; }
    turn_began = cycles;
    turn.clear();
  }
  void tell() {
    for (auto *which : {&spent, &spent_longest}) {
      std::vector<std::pair<uint64_t, std::string>> most;
      uint64_t all = 0;
      for (auto &[name, n] : *which) { most.push_back({n, name}); all += n; }
      std::sort(most.rbegin(), most.rend());
      printf("%s\n", which == &spent ? "where it worked:" : "the longest turn of the loop:");
      for (size_t i = 0; i < most.size() && i < 24; i++) printf("  %-24s %8.3f ms %5.1f %%\n", most[i].second.c_str(), (double)most[i].first / 170e3, 100.0 * (double)most[i].first / (double)all);
    }
  }

  // ---- interrupts ----
  bool in_call = false;
  uint64_t in_calls = 0, longest_call = 0, call_began = 0;
  uint32_t nvic[4] = {}, pending[4] = {};
  std::array<uint32_t, 34> saved{};
  static constexpr std::array<int, 34> REGS = {UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_R12, UC_ARM_REG_LR, UC_ARM_REG_XPSR, UC_ARM_REG_SP,
      UC_ARM_REG_S0, UC_ARM_REG_S1, UC_ARM_REG_S2, UC_ARM_REG_S3, UC_ARM_REG_S4, UC_ARM_REG_S5, UC_ARM_REG_S6, UC_ARM_REG_S7, UC_ARM_REG_S8, UC_ARM_REG_S9,
      UC_ARM_REG_S10, UC_ARM_REG_S11, UC_ARM_REG_S12, UC_ARM_REG_S13, UC_ARM_REG_S14, UC_ARM_REG_S15, UC_ARM_REG_FPSCR, UC_ARM_REG_PC};
  uint32_t get(int r) const { uint32_t v = 0; uc_reg_read(uc, r, &v); return v; }
  void set(int r, uint32_t v) { uc_reg_write(uc, r, &v); }
  bool wants(int irq) {
    if (irq == TIM2_IRQn && reg[REG(TIM2, TIM, SR)] & reg[REG(TIM2, TIM, DIER)] & (TIM_SR_CC1IF | TIM_SR_CC3IF | TIM_SR_CC4IF)) pending[0] |= 1u << irq;
    return pending[irq / 32] & nvic[irq / 32] & 1u << irq % 32;
  }
  bool nmi() { return reg[REG(FLASH, FLASH, ECCR)] & FLASH_ECCR_ECCD; }
  uint32_t word(uint32_t a) { uint32_t v; memcpy(&v, &flash[a - FLASH_AT], 4); return v; }
  void enter(int exception) {
    for (size_t i = 0; i < REGS.size() && REGS[i]; i++) saved[i] = get(REGS[i]);
    uint32_t sp = (get(UC_ARM_REG_SP) - 104) & ~7u;     // room for all that the processor puts there, and the first eight words of it
    uint32_t frame[8] = {saved[0], saved[1], saved[2], saved[3], saved[4], saved[5], get(UC_ARM_REG_PC), saved[6]};
    if (sp >= RAM_AT && sp + 104 <= RAM_AT + ram.size()) memcpy(&ram[sp - RAM_AT], frame, sizeof frame);
    set(UC_ARM_REG_SP, sp);
    set(UC_ARM_REG_LR, BACK | 1);
    set(UC_ARM_REG_IPSR, (uint32_t)exception);
    set(UC_ARM_REG_PC, word(std::max(reg[0xe000ed08], FLASH_AT) + 4 * (uint32_t)exception) | 1);
    if (exception > 15) pending[(exception - 16) / 32] &= ~(1u << (exception - 16) % 32);
    in_call = true;
    cycles += 12;
    call_began = cycles;
  }
  void leave() {
    set(UC_ARM_REG_IPSR, 0);
    for (size_t i = 0; i < REGS.size() && REGS[i]; i++) set(REGS[i], REGS[i] == UC_ARM_REG_PC ? saved[i] | 1 : saved[i]);
    in_call = false;
    cycles += 12;
    longest_call = std::max(longest_call, cycles - call_began);
  }

  // ---- pins ----
  uint32_t gpio(int port, uint32_t offset) { return reg[GPIOA_BASE + 0x400 * (uint32_t)port + offset]; }
  uint32_t mode(int port, int n) { return gpio(port, offsetof(GPIO_TypeDef, MODER)) >> 2 * n & 3; }
  bool high(int port, int n) { return mode(port, n) == 1 && gpio(port, 0x14) >> n & 1; }
  bool leads(int port, int n, uint32_t function) {      // is that function connected to the pin?
    return mode(port, n) == 2 && (gpio(port, (uint32_t)offsetof(GPIO_TypeDef, AFR) + (n > 7 ? 4 : 0)) >> n % 8 * 4 & 15) == function;
  }
  bool open_drain(int port, int n) { return gpio(port, offsetof(GPIO_TypeDef, OTYPER)) >> n & 1; }
  int jtag_up() {                                       // how many of the four lines to the FPGA's JTAG are pulled up
    int up = 0;
    for (auto [port, n] : std::initializer_list<std::pair<int, int>>{{A, 15}, {B, 3}, {B, 4}, {B, 5}}) up += mode(port, n) == 0 && (gpio(port, offsetof(GPIO_TypeDef, PUPDR)) >> 2 * n & 3) == 1;
    return up;
  }
  bool fpga_selected = false, imu_selected = false, imu_first = false;
  void outputs() {
    static const int outs[PORT_OUTS][2] = {{C, 4}, {C, 10}, {C, 11}, {B, 6}, {A, 8}, {B, 2}, {B, 9}};       // as enum port_out
    for (int i = 0; i < PORT_OUTS; i++) {
      auto [port, n] = outs[i];
      bool on = mode(port, n) == 1 ? high(port, n) : i == CRESET_N;             // the boards pull them down, and that one up
      if (i == CRESET_N && mode(port, n) == 1 && !open_drain(port, n)) bad("CRESET_N is driven high, and its line knows only 1.8 V");
      if (on == w.pin[i]) continue;
      if (i == PWR_EN && !on) fed("PWR_EN falls");
      if (i == CRESET_N && on && w.good() && jtag_up() != 4) bad("the FPGA is let go, and not all of its JTAG lines are pulled up");
      port_set((enum port_out)i, on);
      if (i == PWR_EN) w.by_loader = reg[0xe000ed08] <= FLASH_AT;                    // no program has taken over yet
      plan();
    }
    if (!w.good()) fed("a pin changed");
    bool f = mode(A, 4) == 1 && !high(A, 4), m = mode(B, 12) == 1 && !high(B, 12);
    if (f != fpga_selected && w.good()) {
      if (f) w.chip->begin((enum port_pace)((int)(reg[REG(SPI1, SPI, CR1)] >> SPI_CR1_BR_Pos & 7) - 2));
      else w.chip->end();
      spi1_halves = 0;
    }
    fpga_selected = f;
    if (m && !imu_selected) imu_first = true;
    imu_selected = m;
  }
  void fed(const char *when) {
    if (w.bought) return;                               // the kit has supplies of its own
    if (high(A, 4) || high(A, 5) || high(A, 7) || high(A, 9) || leads(A, 9, 7) || jtag_up()) bad("the FPGA is fed through its pins while it has no supply (%s)", when);
  }

  // ---- clocks ---- Its own 16 MHz are up to 2 % faster in the heat (data sheet, table 43), and its limits count then too
  static constexpr double HOT = World::FASTEST;
  uint32_t field(uint32_t r, uint32_t at, uint32_t bits) { return reg[r] >> at & ((1u << bits) - 1); }
  double pll_ready = NEVER;
  void clocks() {
    uint32_t c = reg[REG(RCC, RCC, CFGR)], p = reg[REG(RCC, RCC, PLLCFGR)];
    double f = 16, from = mhz;
    if ((c & 3) == 3) {
      double in = 16.0 / ((p >> 4 & 15) + 1), vco = in * (p >> 8 & 127);
      if ((p & 3) != 2 || in < 2.66 || in > 16 || vco < 96 || vco * HOT > 344 || !(p & RCC_PLLCFGR_PLLREN)) bad("the PLL is set to something that it can't do");
      if (now() < pll_ready) bad("the PLL is used before it is ready");
      f = vco / (2 * ((p >> 25 & 3) + 1));
    } else if ((c & 3) != 1) bad("a clock that this board doesn't have");
    uint32_t h = c >> 4 & 15;
    double hclk = h < 8 ? f : f / (h < 12 ? 2 << (h - 8) : 8 << (h - 11));
    if (c >> 8 & 63) bad("the peripherals' clocks are divided, which this model doesn't know");
    bool boost = !(reg[REG(PWR, PWR, CR5)] & PWR_CR5_R1MODE);
    waits = (int)field(REG(FLASH, FLASH, ACR), 0, 4);
    if (hclk * HOT > (boost ? 34 : 30) * (waits + 1)) bad("the flash is too slow for %.0f MHz", hclk * HOT);
    if (f * HOT > (boost ? 170 : 150)) bad("%.0f MHz in the heat are more than it can do", f * HOT);
    if (hclk > 80 && h < 8 && from < 80) bad("from %.0f to %.0f MHz without a stop between", from, hclk);
    if (hclk != mhz) speed(hclk);
    reg[REG(RCC, RCC, CFGR)] = (c & ~0xcu) | (c & 3) << 2;
  }
  void clocked(uint32_t a) {
    uint32_t by, bit;
    switch (a & ~0x3ffu) {
      case TIM2_BASE: by = REG(RCC, RCC, APB1ENR1); bit = 0; break;
      case TIM3_BASE: by = REG(RCC, RCC, APB1ENR1); bit = 1; break;
      case SPI2_BASE: by = REG(RCC, RCC, APB1ENR1); bit = 14; break;
      case PWR_BASE: by = REG(RCC, RCC, APB1ENR1); bit = 28; break;
      case I2C4_BASE: by = REG(RCC, RCC, APB1ENR2); bit = 1; break;
      case SYSCFG_BASE: by = REG(RCC, RCC, APB2ENR); bit = 0; break;
      case SPI1_BASE: by = REG(RCC, RCC, APB2ENR); bit = 12; break;
      case USART1_BASE: by = REG(RCC, RCC, APB2ENR); bit = 14; break;
      case DMA1_Channel1_BASE & ~0x3ffu: by = REG(RCC, RCC, AHB1ENR); bit = 0; break;
      case DMAMUX1_Channel0_BASE: by = REG(RCC, RCC, AHB1ENR); bit = 2; break;
      case GPIOA_BASE: case GPIOB_BASE: case GPIOC_BASE: case GPIOF_BASE: by = REG(RCC, RCC, AHB2ENR); bit = (a - GPIOA_BASE) >> 10; break;
      case ADC1_BASE: by = REG(RCC, RCC, AHB2ENR); bit = 13; break;
      default: return;
    }
    if (!(reg[by] >> bit & 1)) bad("%08x is used without its clock", a);
  }

  // ---- TIM2: the time ----
  uint64_t count_c = 0;                                 // it was 0 then
  uint32_t scale = 1;
  uint32_t count(uint64_t c) const { return (uint32_t)((c - count_c) / scale); }
  bool counts() { return reg[REG(TIM2, TIM, CR1)] & TIM_CR1_CEN; }
  bool deep() { return reg[0xe000ed10] & 4; }           // asleep with all clocks off, or only the processor
  uint64_t compared() {                                 // when it reaches the first channel's number
    if (!(reg[REG(TIM2, TIM, DIER)] & TIM_DIER_CC1IE) || !counts()) return ~0ull;
    uint32_t left = reg[REG(TIM2, TIM, CCR1)] - count(rest_from);
    return count_c + ((rest_from - count_c) / scale + left) * scale;
  }
  uint64_t rest_from = 0, rested = 0;                   // since it began, and in all
  void rises(int n) {                                   // the line at PB10 or PB11
    if (n == 11 && reg[REG(EXTI, EXTI, RTSR1)] >> 11 & 1 && field(REG(SYSCFG, SYSCFG, EXTICR) + 8, 12, 4) == 1) edge(11);
    if ((asleep && deep()) || !counts()) return;
    bool third = n == 10;
    if (!leads(B, n, 1) || field(REG(TIM2, TIM, CCMR2), third ? 0 : 8, 2) != 1 || !(reg[REG(TIM2, TIM, CCER)] & (third ? TIM_CCER_CC3E : TIM_CCER_CC4E))) return;
    reg[third ? REG(TIM2, TIM, CCR3) : REG(TIM2, TIM, CCR4)] = count(at(w.t));
    reg[REG(TIM2, TIM, SR)] |= third ? TIM_SR_CC3IF : TIM_SR_CC4IF;
    look = true;
  }
  void edge(int n) {                                    // of a line that can wake it
    if (!(reg[REG(EXTI, EXTI, IMR1)] >> n & 1)) return;
    reg[REG(EXTI, EXTI, PR1)] |= 1u << n;
    if (n >= 10) pending[EXTI15_10_IRQn / 32] |= 1u << EXTI15_10_IRQn % 32;
    look = true;
  }
  bool keys[3] = {};
  void follow_keys() {                                  // the tests move them when they like
    for (int i = 0; i < 3; i++) {
      if (w.keys[i] != keys[i] && reg[w.keys[i] ? REG(EXTI, EXTI, FTSR1) : REG(EXTI, EXTI, RTSR1)] >> (13 + i) & 1 && field(REG(SYSCFG, SYSCFG, EXTICR) + 12, 4 + 4 * (uint32_t)i, 4) == 2) edge(13 + i);
      keys[i] = w.keys[i];
    }
  }

  // ---- both SPI ----
  struct Spi { double free = 0; std::deque<std::pair<double, uint32_t>> in; } spi[2];
  uint32_t spi1_half = 0;
  int spi1_halves = 0;
  void spi_put(int k, uint32_t v, unsigned size) {
    uint32_t base = k ? SPI2_BASE : SPI1_BASE, c1 = reg[base], c2 = reg[base + 4];
    int bits = (int)(c2 >> SPI_CR2_DS_Pos & 15) + 1;
    uint32_t need = SPI_CR1_SPE | SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI;
    if ((c1 & need) != need || c1 & 3) bad("SPI%d isn't ready to send in mode 0", k + 1);
    if (k ? !(leads(B, 13, 5) && leads(B, 14, 5) && leads(B, 15, 5)) : !(leads(A, 5, 5) && leads(A, 6, 5) && leads(A, 7, 5))) bad("SPI%d isn't connected to its pins", k + 1);
    if (k ? bits != 8 || size != 1 || !(c2 & SPI_CR2_FRXTH) : bits != 16 || size == 1) bad("SPI%d: wrong pieces", k + 1);
    if (!(k ? imu_selected : fpga_selected)) bad("SPI%d sends while nobody is selected", k + 1);
    double f = mhz / (2 << (c1 >> SPI_CR1_BR_Pos & 7)) * w.fast;
    if (f > (k ? 10 : 24.75)) bad("SPI%d runs at %.1f MHz", k + 1, f);
    Spi &s = spi[k];
    double begins = std::max(now(), s.free);
    if (begins - now() > 2.5 * bits / f) bad("SPI%d: more than it can store", k + 1);
    s.free = begins + bits / f;
    if (s.in.size() * (size_t)bits > 32) bad("SPI%d: nobody fetched what came", k + 1);
    if (k) { sync(); s.in.push_back({s.free, w.imu.exchange(imu_first, (uint8_t)v)}); imu_first = false; }
    else if (spi1_halves++ % 2 == 0) { spi1_half = v & 0xffff; s.in.push_back({s.free, 0}); }
    else {
      sync();
      if (s.in.empty()) bad("SPI1: the first half was fetched before the second went out");
      uint32_t back = w.chip->word(spi1_half << 16 | (v & 0xffff));
      if (!s.in.empty()) s.in.back().second = back >> 16;
      s.in.push_back({s.free, back & 0xffff});
    }
    plan();
  }
  uint32_t spi_state(int k) {                           // whoever asks waits for an answer
    Spi &s = spi[k];
    if (!s.in.empty()) { until(s.in.front().first); return SPI_SR_RXNE | (s.free > now() ? SPI_SR_BSY : 0); }
    until(s.free);
    return 0;
  }
  uint32_t spi_get(int k) {
    Spi &s = spi[k];
    if (s.in.empty() || s.in.front().first > now()) { bad("SPI%d: fetched before it came", k + 1); return 0; }
    uint32_t v = s.in.front().second;
    s.in.pop_front();
    return v;
  }

  // ---- USART1 with its two DMA channels ----
  double said_until = 0;
  uint8_t *memory(uint32_t a, uint32_t n) {
    if (a < RAM_AT || a + n > RAM_AT + ram.size()) { bad("DMA outside of the RAM"); return ram.data(); }
    return &ram[a - RAM_AT];
  }
  bool serial(bool out) {
    double baud = mhz * w.fast * 1e6 / reg[REG(USART1, USART, BRR)];
    if (fabs(baud / 921600 - 1) > 0.02) bad("USART1 runs at %.0f baud", baud);
    uint32_t c1 = USART_CR1_UE | (out ? USART_CR1_TE : USART_CR1_RE), c3 = out ? USART_CR3_DMAT : USART_CR3_DMAR;
    uint32_t mux = reg[out ? REG(DMAMUX1_Channel1, DMAMUX_Channel, CCR) : REG(DMAMUX1_Channel0, DMAMUX_Channel, CCR)] & 127;
    uint32_t there = reg[out ? REG(DMA1_Channel2, DMA_Channel, CPAR) : REG(DMA1_Channel1, DMA_Channel, CPAR)];
    return (reg[USART1_BASE] & c1) == c1 && reg[REG(USART1, USART, CR3)] & c3 && mux == (out ? 25 : 24) && there == (out ? REG(USART1, USART, TDR) : REG(USART1, USART, RDR));
  }
  void say() {                                          // the second channel was switched on
    uint32_t c = reg[REG(DMA1_Channel2, DMA_Channel, CCR)], n = reg[REG(DMA1_Channel2, DMA_Channel, CNDTR)];
    if (!serial(true) || !(c & DMA_CCR_DIR) || !(c & DMA_CCR_MINC) || c & 0xf00) bad("USART1: what is to be sent doesn't get there");
    if (!leads(A, 9, 7)) bad("USART1 sends, and its pin isn't connected");
    sync();
    const uint8_t *b = memory(reg[REG(DMA1_Channel2, DMA_Channel, CMAR)], n);
    for (uint32_t i = 0; i < n; i++) w.chip->serial(b[i]);
    said_until = now() + n * 10.85;
    plan();
  }
  void hear() {
    uint32_t c = reg[REG(DMA1_Channel1, DMA_Channel, CCR)], &left = reg[REG(DMA1_Channel1, DMA_Channel, CNDTR)];
    if (w.heard.empty()) return;
    if (!(c & DMA_CCR_EN) || !(c & DMA_CCR_CIRC) || !(c & DMA_CCR_MINC) || c & (DMA_CCR_DIR | 0xf00) || !serial(false) || !leads(A, 10, 7)) {
      bad("USART1: what comes doesn't get to the memory");
      return;
    }
    for (; !w.heard.empty(); w.heard.pop_front()) {
      *memory(reg[REG(DMA1_Channel1, DMA_Channel, CMAR)] + heard_all - left, 1) = w.heard.front();
      if (--left == 0) left = heard_all;
    }
  }
  uint32_t heard_all = 0;

  // ---- I2C4: the battery, or the adapter ----
  struct { bool begun = false, reads = false, nobody = false; uint8_t device = 0; double ready = 0, byte = 0; size_t left = 0; std::vector<uint8_t> out, in; uint32_t flags = 1; } i2c;
  void i2c_starts(uint32_t c) {
    uint32_t t = reg[REG(I2C4, I2C, TIMINGR)];
    double tick = ((t >> 28) + 1) / 16.0, low = ((t & 255) + 1) * tick, high = ((t >> 8 & 255) + 1) * tick, clock = 1000 / (low + high + 0.5);               // 0.5 us for the edges
    bool fast = clock > 110;
    if (field(REG(RCC, RCC, CCIPR2), 0, 2) != 2 || clock < 80 || clock > 400 || (fast && (low < 1.3 || high < 0.6))) bad("I2C4 runs at %.0f kHz", clock);
    if (fast && (c >> 1 & 127) != 0x4e) bad("I2C4: the gauge is made for 100 kHz");
    if (!leads(C, 6, 8) || !leads(B, 7, 3) || !open_drain(C, 6) || !open_drain(B, 7)) bad("I2C4 isn't connected to its pins as it should be");
    if (!(reg[I2C4_BASE] & I2C_CR1_PE)) bad("I2C4 is off");
    sync();
    i2c.reads = c & I2C_CR2_RD_WRN;
    i2c.left = c >> I2C_CR2_NBYTES_Pos & 255;
    if (!i2c.reads) i2c.out.clear();
    i2c.begun = true;
    i2c.device = c >> 1 & 127;
    i2c.nobody = !w.bus_hears(i2c.device);
    i2c.byte = 9000 / clock + (i2c.device == 0x4e ? 3 : w.battery.holds);       // the adapter holds the clock for a moment
    i2c.in = i2c.reads && !i2c.nobody ? w.bus_says(i2c.device, i2c.out.empty() ? std::vector<uint8_t>{0} : i2c.out, i2c.left) : std::vector<uint8_t>();
    if (i2c.reads) i2c.out.clear();
    i2c.ready = now() + i2c.byte * 11 / 9;
    plan();
  }
  uint32_t i2c_state() {
    uint32_t f = i2c.flags;
    if (i2c.begun && running < 0) until(i2c.ready);     // the loader does nothing else meanwhile
    if (!i2c.begun || now() < i2c.ready) return f;
    if (i2c.nobody) { i2c.flags |= I2C_ISR_NACKF | I2C_ISR_STOPF; i2c.begun = false; return i2c.flags; }
    if (i2c.left) return f | (i2c.reads ? I2C_ISR_RXNE : I2C_ISR_TXIS);
    if (reg[REG(I2C4, I2C, CR2)] & I2C_CR2_AUTOEND) {
      if (!i2c.reads) { sync(); w.bus_says(i2c.device, i2c.out, 0); plan(); }   // a message that only tells something
      i2c.flags |= I2C_ISR_STOPF;
      i2c.begun = false;
      return i2c.flags;
    }
    return f | I2C_ISR_TC;
  }

  // ---- both ADC ----
  struct Adc { double regulated = NEVER, calibrated = NEVER, ready = NEVER, done = NEVER, last = -NEVER; uint32_t value = 0; } adc[2];
  void adc_control(int k, uint32_t was, uint32_t v) {
    Adc &a = adc[k];
    uint32_t base = k ? ADC2_BASE : ADC1_BASE, &c = reg[base + offsetof(ADC_TypeDef, CR)];
    c = (v & (ADC_CR_DEEPPWD | ADC_CR_ADVREGEN)) | (was & ADC_CR_ADEN);
    if (v & ADC_CR_DEEPPWD || !(v & ADC_CR_ADVREGEN)) { a = {}; c &= ~ADC_CR_ADEN; return; }
    if (a.regulated == NEVER) a.regulated = now() + 20;
    if (v & (ADC_CR_ADCAL | ADC_CR_ADEN) && now() < a.regulated) bad("ADC%d is used before its supply stands", k + 1);
    double f = mhz / (field(REG(ADC12_COMMON, ADC_Common, CCR), ADC_CCR_CKMODE_Pos, 2) == 3 ? 4 : 1);
    if (f > 60) bad("the ADC's clock is too fast");
    if (v & ADC_CR_ADCAL) a.calibrated = now() + 116 / f;
    if (v & ADC_CR_ADEN) {
      if (now() < a.calibrated) bad("ADC%d was switched on without being calibrated", k + 1);
      c |= ADC_CR_ADEN;
      a.ready = now() + 1;
    }
    if (v & ADC_CR_ADDIS) { c &= ~ADC_CR_ADEN; a.ready = NEVER; }
    if (v & ADC_CR_ADSTART) {
      if (now() < a.ready) bad("ADC%d is asked before it is ready", k + 1);
      sync();
      int channel = (int)(reg[base + offsetof(ADC_TypeDef, SQR1)] >> 6 & 31);
      static const double sampled[8] = {2.5, 6.5, 12.5, 24.5, 47.5, 92.5, 247.5, 640.5};
      uint32_t s = channel < 10 ? reg[base + offsetof(ADC_TypeDef, SMPR1)] >> 3 * channel : reg[base + offsetof(ADC_TypeDef, SMPR2)] >> 3 * (channel - 10);
      double volts = 0;
      int port = A, n = channel - 1;                    // PA0 to PA3 are its channels 1 to 4
      if (k == 0 && channel == 1) volts = w.volts(LIGHT_TEMP);
      else if (k == 0 && channel == 2) volts = w.volts(BATTERY) * 40.2 / 140.2;
      else if (k == 0 && channel == 3) {
        volts = port_get(CDONE) ? 1.8 : 0.02;
        if (backup & RCC_BDCR_LSCOEN) bad("a clock of 32 kHz stands at the FPGA's CDONE, ES0430 2.2.5");
      }
      else if (k == 0 && channel == 4 && !w.bought) volts = w.volts(SOCKET) / 2;
      else if (k == 1 && channel == 10 && !w.bought) { volts = port_get(SYS_PG) ? 1.8 : 0.02; port = F; n = 1; }
      else bad("ADC%d measures at channel %d", k + 1, channel);
      if (mode(port, n) != 3) bad("ADC%d measures a pin that isn't set to it", k + 1);
      a.done = now() + (sampled[s & 7] + 12.5) / f;
      a.value = (uint32_t)std::clamp(lround(volts / w.rail * 4095 + w.noise()), 0L, 4095L);
      if (a.done - a.last > 1000) a.value = 4095 - a.value;                     // ES0430, 2.7.9: after a pause it can't be trusted
      a.last = a.done;
    }
  }

  // ---- flash ----
  int key = 0, option_key = 0;
  bool locked = true;
  uint32_t first_half = 0, first_at = 0;
  bool flash_busy() { return port_flash_busy(); }
  void flash_control(uint32_t v) {
    uint32_t &c = reg[REG(FLASH, FLASH, CR)];
    if (locked) { bad("flash: it is locked"); return; }
    if (v & FLASH_CR_LOCK) { locked = true; key = option_key = 0; c = FLASH_CR_LOCK; return; }
    c = v & ~(FLASH_CR_STRT | FLASH_CR_OPTSTRT | FLASH_CR_OBL_LAUNCH);
    if (v & (FLASH_CR_STRT | FLASH_CR_PG) && reg[REG(FLASH, FLASH, ACR)] & FLASH_ACR_DCEN) bad("flash: written with the data cache on, ES0430 2.2.2");
    if (v & FLASH_CR_STRT) {
      uint32_t at = (v & FLASH_CR_BKER ? BANK2 - FLASH_AT : 0) + (v >> FLASH_CR_PNB_Pos & 127) * PORT_PAGE;
      if (!(v & FLASH_CR_PER) || !may_change(at)) { bad("flash: the wrong page would be erased, at %x", at); return; }
      sync();
      w.erase(at);
      works_on(at);
    }
    if (v & FLASH_CR_OPTSTRT) {
      if (option_key != 2) bad("flash: the option bytes are locked");
      options = reg[REG(FLASH, FLASH, OPTR)];
      option_writes++;
      w.flash_busy = now() + 22 * MS;
    }
    if (v & FLASH_CR_OBL_LAUNCH) { restarts = RCC_CSR_OBLRSTF; look = true; }
  }
  // The loader may change all but itself, a program only its marks and the settings
  bool may_change(uint32_t at) {
    static constexpr uint32_t KEEP = World::AREAS[AREA_KEEP].at;
    return running < 0 ? at >= World::AREAS[AREA_PLACE_A].at : at >= KEEP || (at >= label_of(running) && at < label_of(running) + PORT_HEAD);
  }
  void programs(uint32_t a, unsigned size, uint32_t v) {
    if (locked || !(reg[REG(FLASH, FLASH, CR)] & FLASH_CR_PG) || size != 4 || !may_change(a - FLASH_AT)) { bad("flash: written where or when it can't be, at %08x", a); return; }
    if (!(a & 4)) { first_half = v; first_at = a; return; }
    if (first_at != a - 4) bad("flash: half a piece written");
    uint32_t piece[2] = {first_half, v};
    sync();
    w.write(a - 4 - FLASH_AT, (const uint8_t *)piece);
    works_on(a - FLASH_AT);
  }
  // All programs run from the first half. While something is written there they stand still. While it is the second half, nobody may look into that one
  void works_on(uint32_t at) {
    if (at < BANK2 - FLASH_AT) until(w.flash_busy);
    else if (running >= 0) shut(true);
  }
  bool is_shut = false;
  void shut(bool now) {
    if (now != is_shut) uc_mem_protect(uc, BANK2, World::AREAS[AREA_KEEP].at - (BANK2 - FLASH_AT), now ? UC_PROT_NONE : UC_PROT_READ);
    is_shut = now;
  }
  bool stands_still() {
    bad("flash: read while it is written, and everything stands still");
    until(w.flash_busy);
    shut(false);
    return true;
  }
  static bool too_early(uc_engine *, uc_mem_type, uint64_t, int, int64_t, void *me) {
    auto m = (Micro *)me;
    if (m->now() < m->w.flash_busy) return m->stands_still();
    m->shut(false);                                     // it is done by now, and the program has asked
    return true;
  }
  uint32_t kept(uint32_t a, unsigned size) {
    if (flash_busy() && now() < w.flash_busy && a >= BANK2) stands_still();
    if (w.torn.count((a & ~7u) - FLASH_AT)) { reg[REG(FLASH, FLASH, ECCR)] |= FLASH_ECCR_ECCD; look = true; }
    uint32_t v = 0;
    memcpy(&v, &flash[a - FLASH_AT], size);
    return v;
  }

  // ---- what can be run ----
  // The loader runs from its 16 KB and asks for all the rest piece by piece. A program runs from its place, and the labels and the settings
  // are asked for piece by piece
  int running = -1;                                     // the loader, or the program in that place
  static uint32_t label_of(int place) { return (uint32_t)World::AREAS[AREA_PLACE_A + place].at; }
  static uint32_t here(int program) { return FLASH_AT + (program < 0 ? 0 : label_of(program) + PORT_HEAD); }
  std::vector<std::pair<uint32_t, uint32_t>> mapped;    // from, bytes
  std::deque<Region> pieces;
  void map(int program) {
    auto must = [](uc_err e) { if (e) { printf("NOT the emulator: %s\n", uc_strerror(e)); exit(2); } };
    for (auto [from, n] : mapped) must(uc_mem_unmap(uc, from, n));
    mapped.clear();
    pieces.clear();
    auto straight = [&](uint32_t from, uint32_t to, uint32_t how) { must(uc_mem_map_ptr(uc, from, to - from, how, &flash[from - FLASH_AT])); mapped.push_back({from, to - from}); };
    auto in_pieces = [&](uint32_t from, uint32_t to) {
      pieces.push_back({this, from, to - from});
      must(uc_mmio_map(uc, from, to - from, reads, &pieces.back(), writes, &pieces.back()));
      mapped.push_back({from, to - from});
    };
    const uint32_t a = FLASH_AT + label_of(0), b = FLASH_AT + label_of(1), keep = FLASH_AT + World::AREAS[AREA_KEEP].at, end = FLASH_AT + 0x80000;
    straight(FLASH_AT, a, UC_PROT_READ | UC_PROT_EXEC);
    if (program < 0) in_pieces(a, end);
    else {
      in_pieces(a, a + PORT_HEAD);
      straight(a + PORT_HEAD, b, UC_PROT_READ | UC_PROT_EXEC);
      in_pieces(b, b + PORT_HEAD);
      straight(b + PORT_HEAD, BANK2, UC_PROT_READ | UC_PROT_EXEC);
      straight(BANK2, keep, UC_PROT_READ);
      in_pieces(keep, end);
    }
    must(uc_ctl_flush_tb(uc));
    blocks.assign(blocks.size(), {});
    is_shut = false;
    running = program;
    if (program >= 0) w.place = program;
    std::fill_n(&ram[lowest()], stack(), 0xa5);
  }

  // ---- registers ----
  uint32_t restarts = 0;                                // why it is about to begin anew
  uint32_t read(uint32_t a) {
    clocked(a);
    uint32_t v = reg[a];
    switch (a) {
      case REG(TIM2, TIM, CNT): return counts() ? count(cycles) : 0;
      case REG(TIM2, TIM, CCR3): reg[REG(TIM2, TIM, SR)] &= ~TIM_SR_CC3IF; return v;
      case REG(TIM2, TIM, CCR4): reg[REG(TIM2, TIM, SR)] &= ~TIM_SR_CC4IF; return v;
      case REG(RCC, RCC, CR): if (v & RCC_CR_PLLON) { until(pll_ready); v |= RCC_CR_PLLRDY; } return v;
      case REG(GPIOC, GPIO, IDR):
        v = (uint32_t)(!w.keys[0] << 13 | !w.keys[1] << 14 | !w.keys[2] << 15);
        if (backup & RCC_BDCR_LSEON) { bad("the pins of two keys belong to a crystal, ES0430 2.2.5"); v &= 1u << 13; }
        return v;
      case REG(GPIOF, GPIO, IDR): if (w.bought) bad("a pin is read that leads to the crystal"); return !w.on_usb;
      case REG(SPI1, SPI, SR): return spi_state(0);
      case REG(SPI2, SPI, SR): return spi_state(1);
      case REG(SPI1, SPI, DR): return spi_get(0);
      case REG(SPI2, SPI, DR): return spi_get(1);
      case REG(DMA1_Channel1, DMA_Channel, CNDTR): sync(); hear(); return reg[a];
      case REG(DMA1_Channel2, DMA_Channel, CNDTR): return said_until > now() ? (uint32_t)ceil((said_until - now()) / 10.85) : 0;
      case REG(I2C4, I2C, ISR): return i2c_state();
      case REG(I2C4, I2C, RXDR):
        if (!i2c.reads || !i2c.left || now() < i2c.ready) { bad("I2C4: fetched before it came"); return 0; }
        v = i2c.in[i2c.in.size() - i2c.left--];
        i2c.ready = now() + i2c.byte;
        return v;
      case REG(FLASH, FLASH, SR): if (flash_busy()) { if (running < 0) until(w.flash_busy); sync(); } return flash_busy() && now() < w.flash_busy ? FLASH_SR_BSY : 0;
      case REG(FLASH, FLASH, CR): return v | (locked ? FLASH_CR_LOCK : 0);
      case REG(IWDG, IWDG, SR): return 0;
    }
    for (int k = 0; k < 2; k++) {
      uint32_t base = k ? ADC2_BASE : ADC1_BASE;
      Adc &c = adc[k];
      if (a == base + offsetof(ADC_TypeDef, CR) && c.calibrated != NEVER && c.ready == NEVER) until(c.calibrated);
      if (a == base + offsetof(ADC_TypeDef, ISR)) {
        if (c.done != NEVER) { until(c.done); return ADC_ISR_EOC | ADC_ISR_ADRDY; }
        if (c.ready != NEVER) { until(c.ready); return ADC_ISR_ADRDY; }
        return 0;
      }
      if (a == base + offsetof(ADC_TypeDef, DR)) { c.done = NEVER; return c.value; }
    }
    return v;
  }

  void write(uint32_t a, uint32_t v, unsigned size) {
    clocked(a);
    if (a >= GPIOA_BASE && a < GPIOA_BASE + 0x1c00) {
      uint32_t base = a & ~0x3ffu, &out = reg[base + 0x14];
      if (a - base == offsetof(GPIO_TypeDef, BSRR)) out = (out & ~(v >> 16)) | (v & 0xffff);
      else reg[a] = v;
      sync();
      outputs();
      return;
    }
    if (a >= 0xe000e100 && a < 0xe000e110) { nvic[(a & 15) / 4] |= v; look = true; return; }
    if (a >= 0xe000e180 && a < 0xe000e190) { nvic[(a & 15) / 4] &= ~v; return; }
    if (a >= 0xe000e280 && a < 0xe000e290) { pending[(a & 15) / 4] &= ~v; return; }
    uint32_t was = reg[a];
    reg[a] = v;
    switch (a) {
      case 0xe000ed0c: if (v == 0x05fa0004) { restarts = RCC_CSR_SFTRSTF; look = true; } break;
      case 0xe000ed08: look = true; break;              // the loader goes to a program
      case REG(RCC, RCC, CR): if (v & RCC_CR_PLLON && !(was & RCC_CR_PLLON)) pll_ready = now() + 40; break;
      case REG(RCC, RCC, CFGR): case REG(FLASH, FLASH, ACR): case REG(PWR, PWR, CR5): clocks(); if (v & FLASH_ACR_DCRST) data = Cache{32}; break;
      case REG(RCC, RCC, CSR): if (v & RCC_CSR_RMVF) reg[a] = v & 1; break;
      case REG(RCC, RCC, BDCR):
        if (!(reg[REG(PWR, PWR, CR1)] & PWR_CR1_DBP)) { bad("RCC_BDCR is locked"); v = was; }
        backup = reg[a] = v & RCC_BDCR_BDRST ? RCC_BDCR_BDRST : v;
        break;
      case REG(TIM2, TIM, EGR): scale = reg[REG(TIM2, TIM, PSC)] + 1; count_c = cycles; break;
      case REG(TIM2, TIM, CR1):
        if (fabs(mhz / scale - 1) > 0.001 || reg[REG(TIM2, TIM, ARR)] != ~0u) bad("TIM2 doesn't count microseconds in 32 bits");
        count_c = cycles;
        break;
      case REG(TIM2, TIM, SR): reg[a] = was & v; break;
      case REG(TIM3, TIM, CCR3): case REG(TIM3, TIM, CCR4): {
        int l = a == REG(TIM3, TIM, CCR4);
        uint32_t whole = reg[REG(TIM3, TIM, ARR)] + 1, m = field(REG(TIM3, TIM, CCMR2), l ? 8 : 0, 8);
        if (mhz * 1000 / whole / (reg[REG(TIM3, TIM, PSC)] + 1) < 50 || (m >> 4 & 7) != 6 || !(reg[REG(TIM3, TIM, CCER)] & (l ? TIM_CCER_CC4E : TIM_CCER_CC3E)) ||
            !(reg[TIM3_BASE] & 1) || !leads(B, l, 2)) bad("TIM3 doesn't dim light %d", l);
        sync();
        double share = 0.05 + ((double)v / whole * w.rail / 3.3 - 0.46) / 0.385 * 0.95;                     // hw/ui-board/README.md
        port_level(l, (float)(share > 0.995 && share < 1.04 ? 1 : share));                                  // the driver itself allows no more
        break;
      }
      case REG(SPI1, SPI, DR): spi_put(0, v, size); break;
      case REG(SPI2, SPI, DR): spi_put(1, v, size); break;
      case REG(DMA1_Channel1, DMA_Channel, CNDTR): heard_all = v; break;
      case REG(DMA1_Channel2, DMA_Channel, CCR): if (v & DMA_CCR_EN && !(was & DMA_CCR_EN)) say(); break;
      case REG(I2C4, I2C, CR1): if (!(v & I2C_CR1_PE)) i2c = {}; break;
      case REG(I2C4, I2C, CR2): if (v & I2C_CR2_START) i2c_starts(v); break;
      case REG(I2C4, I2C, TXDR):
        if (i2c.reads || !i2c.left || now() < i2c.ready) { bad("I2C4: sent when it can't"); break; }
        i2c.out.push_back((uint8_t)v);
        i2c.left--;
        i2c.ready = now() + i2c.byte;
        break;
      case REG(I2C4, I2C, ICR): i2c.flags &= ~(v & (I2C_ISR_NACKF | I2C_ISR_STOPF)); break;
      case REG(ADC1, ADC, CR): adc_control(0, was, v); break;
      case REG(ADC2, ADC, CR): adc_control(1, was, v); break;
      case REG(FLASH, FLASH, KEYR): key = key == 0 && v == 0x45670123 ? 1 : key == 1 && v == 0xcdef89ab ? 2 : -9; if (key == 2) locked = false; if (key < 0) bad("flash: a wrong key"); break;
      case REG(FLASH, FLASH, OPTKEYR): option_key = option_key == 0 && v == 0x08192a3b ? 1 : option_key == 1 && v == 0x4c5d6e7f ? 2 : -9; break;
      case REG(FLASH, FLASH, CR): reg[a] = was; flash_control(v); plan(); break;
      case REG(FLASH, FLASH, OPTR): if (option_key != 2) { reg[a] = was; bad("flash: the option bytes are locked"); } break;
      case REG(FLASH, FLASH, ECCR): reg[a] = was & ~(v & (FLASH_ECCR_ECCD | 1u << 30)); break;
      case REG(EXTI, EXTI, PR1): reg[a] = was & ~v; break;
      case REG(IWDG, IWDG, KR):
        if (v == 0xaaaa) { sync(); port_alive(); turns(); }
        if (v == 0xcccc) guarded = true;
        fed_at = now();
        break;
      case REG(IWDG, IWDG, RLR): if (reg[REG(IWDG, IWDG, PR)] || v < 3900 || v > 4095) bad("the watchdog isn't set to half a second"); break;
    }
  }
  bool guarded = false;                                 // by the watchdog
  double fed_at = 0;
  Region regions[4] = {{this, 0x40000000, 0x30000}, {this, 0x48000000, 0x2000}, {this, 0x50000000, 0x1000}, {this, 0xe0000000, 0x100000}};
  static uint64_t reads(uc_engine *, uint64_t o, unsigned n, void *region) {
    Region &r = *(Region *)region;
    return r.from >> 24 == 8 ? r.me->kept(r.from + (uint32_t)o, n) : r.me->read(r.from + (uint32_t)o);
  }
  static void writes(uc_engine *, uint64_t o, unsigned n, uint64_t v, void *region) {
    Region &r = *(Region *)region;
    if (r.from >> 24 == 8) r.me->programs(r.from + (uint32_t)o, n, (uint32_t)v);
    else r.me->write(r.from + (uint32_t)o, (uint32_t)v, n);
  }

  // ---- on, off, asleep ----
  Micro(World &w, const std::string &names, const std::string &loaders_names) : w(w) {
    for (auto [file, all] : {std::pair{&names, &symbols}, {&loaders_names, &loaders}}) {
      std::ifstream s(*file);
      std::string at, kind, name;
      while (s >> at >> kind >> name) {
        (*all)[name] = (uint32_t)std::stoul(at, nullptr, 16);
        if ((kind == "t" || kind == "T") && name[0] != '$') functions[(*all)[name]] = name;
      }
    }
    for (uint8_t &b : ram) b = (uint8_t)w.random();
    auto must = [](uc_err e) { if (e) { printf("NOT the emulator: %s\n", uc_strerror(e)); exit(2); } };
    must(uc_open(UC_ARCH_ARM, (uc_mode)(UC_MODE_THUMB | UC_MODE_MCLASS), &uc));
    must(uc_ctl_set_cpu_model(uc, UC_CPU_ARM_CORTEX_M4));
    must(uc_mem_map_ptr(uc, RAM_AT, ram.size(), UC_PROT_READ | UC_PROT_WRITE, ram.data()));
    must(uc_mem_map(uc, BACK, 0x1000, UC_PROT_ALL));
    for (auto &r : regions) must(uc_mmio_map(uc, r.from, r.size, reads, &r, writes, &r));
    static uc_hook h[2];
    must(uc_hook_add(uc, &h[0], UC_HOOK_BLOCK, (void *)each, this, 1, 0));
    must(uc_hook_add(uc, &h[1], UC_HOOK_MEM_READ_PROT, (void *)too_early, this, 1, 0));
  }

  void reset(uint32_t why) {
    reg = {};
    reg[REG(RCC, RCC, CR)] = 0x500;
    reg[REG(RCC, RCC, CFGR)] = 5;
    reg[REG(RCC, RCC, CSR)] = why | RCC_CSR_PINRSTF;
    reg[REG(PWR, PWR, CR1)] = 0x200;
    reg[REG(PWR, PWR, CR5)] = PWR_CR5_R1MODE;
    reg[REG(FLASH, FLASH, ACR)] = 0x40600;
    reg[REG(FLASH, FLASH, OPTR)] = options;
    reg[REG(RCC, RCC, BDCR)] = backup;
    for (uint32_t p = 0; p < 7; p++) reg[GPIOA_BASE + 0x400 * p] = p == 0 ? 0xabffffff : p == 1 ? 0xfffffebf : 0xffffffff;
    reg[REG(ADC1, ADC, CR)] = reg[REG(ADC2, ADC, CR)] = ADC_CR_DEEPPWD;
    reg[REG(TIM2, TIM, ARR)] = ~0u;
    reg[REG(TIM3, TIM, ARR)] = 0xffff;
    reg[REG(IWDG, IWDG, RLR)] = 0xfff;
    reg[REG(EXTI, EXTI, IMR1)] = 0xff820000;
    memset(nvic, 0, sizeof nvic);
    memset(pending, 0, sizeof pending);
    spi[0] = spi[1] = {};
    adc[0] = adc[1] = {};
    i2c = {};
    key = option_key = 0;
    locked = true;
    asleep = look = in_call = guarded = false;
    restarts = 0;
    waits = 0;
    said_until = 0;
    speed(16);
    since_t = w.t;
    since_c = cycles;
    outputs();
    looked_at = 0;
    watch_ram(true);
    map(-1);
    set(UC_ARM_REG_IPSR, 0);
    set(UC_ARM_REG_PRIMASK, 0);
    set(UC_ARM_REG_SP, word(FLASH_AT));
    set(UC_ARM_REG_PC, word(FLASH_AT + 4));
    w.polled = 0;
    starts++;
  }

  void supplied() {                                     // its supply comes up. After a short gap anything may stand in what outlives a reset (ES0430, 2.2.5)
    backup = RCC_BDCR_LSEON | RCC_BDCR_LSCOEN | (uint32_t)w.random() << 8;
    reset(RCC_CSR_BORRSTF);
  }

  // Of each of the five RAMs the first thing after a reset has to be read. What is written instead may be lost (ES0430, 2.2.6)
  uint32_t looked_at = 0;
  uc_hook looks = 0;
  void watch_ram(bool on) {
    if (on == (looks != 0)) return;
    if (on) uc_hook_add(uc, &looks, UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, (void *)first_look, this, RAM_AT, RAM_AT + ram.size() - 1);
    else { uc_hook_del(uc, looks); looks = 0; }
    uc_ctl_flush_tb(uc);
  }
  static void first_look(uc_engine *, uc_mem_type how, uint64_t a, int, int64_t, void *me) {
    auto m = (Micro *)me;
    static constexpr uint32_t from[5] = {0, 0x8000, 0x10000, 0x14000, 0x18000};
    uint32_t bit = 0;
    for (int i = 0; i < 5; i++) if (a - RAM_AT >= from[i]) bit = 1u << i;
    if (m->looked_at & bit) return;
    if (how == UC_MEM_WRITE) m->bad("the RAM at %08x is written before it was read once, ES0430 2.2.6", RAM_AT + from[__builtin_ctz(bit)]);
    m->looked_at |= bit;
    if (m->looked_at == 31) m->look = true;
  }

  void run(double when) {                               // until then, or until something needs attention
    follow_keys();
    if (is_shut && !flash_busy()) shut(false);
    if (guarded && w.t > fed_at + 0.51 * SECOND) {      // 4,096 ticks of 32 kHz, divided by four
      bites++;
      if (!is_bad) bad("the watchdog bites");
      restarts = RCC_CSR_IWDGRSTF;
    }
    if (restarts) reset(restarts);
    if (looked_at == 31) watch_ram(false);
    for (int p = 0; p < PLACES; p++) if (reg[0xe000ed08] == here(p) && running != p) map(p);
    bool waits_for = wants(TIM2_IRQn) || wants(EXTI15_10_IRQn);
    if (asleep && !waits_for && !deep()) {
      uint64_t c = compared();
      if (c == ~0ull) bad("it rests, and only the watchdog will wake it");
      w.advance(std::max(0.0, std::min({when, w.next(), since_t + ((double)c - (double)since_c) / (mhz * w.fast)}) - w.t));
      cycles = std::max(cycles, at(w.t));
      if (cycles >= c) reg[REG(TIM2, TIM, SR)] |= TIM_SR_CC1IF;
      return;
    }
    if (asleep && !waits_for) {
      if ((reg[REG(PWR, PWR, CR1)] & PWR_CR1_LPMS) != PWR_CR1_LPMS_STOP1) bad("asleep, but not in Stop 1");
      if (options & FLASH_OPTR_IWDG_STOP && guarded) bad("the watchdog will wake it");
      if (i2c.begun) bad("asleep in the middle of a message: the battery's clock line stays low, and 1.5 mA flow");
      double from = w.t;
      w.advance(std::max(0.0, std::min(when, w.next()) - w.t));
      w.slept += w.t - from;
      fed_at += w.t - from;
      since_t = w.t;
      since_c = cycles;
      return;
    }
    if (asleep) {
      asleep = false;
      if (!deep()) rested += cycles - rest_from;
      else {                                            // from deep sleep it goes on with the 16 MHz, and the PLL is off
        speed(16);
        reg[REG(RCC, RCC, CFGR)] = 5;
        reg[REG(RCC, RCC, CR)] &= ~(RCC_CR_PLLON | RCC_CR_PLLRDY);
        until(now() + 8);
        code = Cache{128};
        data = Cache{32};
        w.polled = w.t;
      }
    }
    look = false;
    if (!in_call && nmi()) { spoiled++; enter(2); }
    else if (!in_call && wants(TIM2_IRQn) && !get(UC_ARM_REG_PRIMASK)) enter(16 + TIM2_IRQn);
    else if (!in_call && wants(EXTI15_10_IRQn) && !get(UC_ARM_REG_PRIMASK)) enter(16 + EXTI15_10_IRQn);
    stop_at = std::max(cycles + 1, at(std::min(when, w.next())));
    uc_err e = uc_emu_start(uc, get(UC_ARM_REG_PC) | 1, 0xfffffffe, 0, 0);
    if (e && is_bad && running >= 0 && !in_call) {
      crashes++;
      enter(3);
    } else if (e) lost(uc_strerror(e));
    if (in_call && get(UC_ARM_REG_PC) == BACK) leave();
    sync();
  }

  // What the program says goes into a ring in its RAM, as port_say in the port describes it
  void listen() {
    auto &names = running < 0 ? loaders : symbols;
    uint32_t at = names.count("rtt") ? names["rtt"] - RAM_AT : 0, v[4];
    if (!at) return;
    memcpy(v, &ram[at + 28], 16);                       // where, size, written, read
    if (v[0] < RAM_AT || v[1] != 1024 || v[2] >= v[1] || v[3] >= v[1]) return;
    for (; v[3] != v[2]; v[3] = (v[3] + 1) % v[1]) {
      char c = (char)ram[v[0] - RAM_AT + v[3]];
      if (c == '\n') { printf("    %9.3f s  \"%s\"\n", w.t / SECOND, spoken.c_str()); spoken.clear(); }
      else if (c != '\r') spoken += c;
    }
    memcpy(&ram[at + 40], &v[3], 4);
  }
  std::string spoken;

  // Variables of the program, for the tests
  uint8_t *variable(const char *name) {
    if (!symbols.count(name)) { printf("NOT the program: it has no %s\n", name); exit(2); }
    return &ram[symbols[name] - RAM_AT];
  }
  template <class T> void mirror(const char *name, T &to) { memcpy(&to, variable(name), sizeof to); }
  void change(const char *name, double by) {
    uint32_t v;
    memcpy(&v, variable(name), 4);
    v += (uint32_t)(int32_t)by;
    memcpy(variable(name), &v, 4);
  }

  // The stack is at the very beginning of the RAM that belongs to a program, so that one that is too deep crashes and doesn't write over something
  uint32_t lowest() { return running < 0 ? 0x10000 : 0; }
  uint32_t stack() { return word(here(running)) - RAM_AT - lowest(); }
  uint32_t stack_used() {
    uint32_t n = 0;
    while (n < stack() && ram[lowest() + n] == 0xa5) n++;
    return stack() - n;
  }
};

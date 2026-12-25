// Updates through the battery's socket, and all that can go wrong with them. Here the loader's source runs, with the real code of the FPGA's first
// design. chip:update does the same with the finished programs, and "wire" with the adapter's and the computer's own. Part of main.cpp.
#pragma once
#include <sys/wait.h>
#include <unistd.h>

using Bytes = std::vector<uint8_t>;

// All that belongs to one version
struct Set {
  Bytes program[PLACES], calibration, design;
  static Bytes any(size_t n, uint32_t seed) {
    Bytes b(n);
    std::mt19937 dice(seed);
    for (uint8_t &x : b) x = (uint8_t)dice();
    return b;
  }
  explicit Set(uint32_t seed, size_t bytes = Setup::LITTLE, Kind kind = BIG_DESIGN)
      : program{any(3001 + seed, 10 * seed), any(3006 + seed, 10 * seed + 1)}, calibration(file(given["calibration"])), design(bitstream(kind, bytes, 10 * seed + 2)) {}
};

// A goggle that can be connected to the adapter and a computer
struct Connected : Goggle {
  std::unique_ptr<Adapter> line;
  Computer computer;
  void adapter_in() {
    line = std::make_unique<Adapter>(*this);
    line->computer = [this](auto &q, auto *s) { return computer(q, s); };
  }
  void offers(uint32_t number, const Set &s, const char *name, bool calibration = true, bool design = true) {
    for (int p = 0; p < PLACES; p++) computer.part[p ? PROGRAM_B : PROGRAM_A] = s.program[p];
    computer.part[CALIBRATION] = calibration ? s.calibration : Bytes();
    computer.part[DESIGN] = design ? s.design : Bytes();
    computer.offers(number, name);
  }
  bool answered() { return computer.seen.order == computer.order.number; }
  bool came(enum result r) { return answered() && computer.seen.result == r; }
  const struct label &told(int p) { return computer.seen.label[p]; }

  // Is all of that version there, as it was sent, and fit to run?
  bool holds(int p, const Set &s) {
    auto same = [](const Bytes &want, const uint8_t *is) { return !memcmp(want.data(), is, want.size()); };
    const struct label *l = place_label(p);
    return l && place_whole(p) && l->bytes == s.program[p].size() && same(s.program[p], &flash[AREAS[AREA_PLACE_A + p].at + PORT_HEAD]) &&
           same(s.calibration, &flash[AREAS[AREA_CALIBRATION_A + p].at]) && unit_fits(p, l->calibration) && l->slot && l->design == crc32(s.design.data(), s.design.size()) &&
           l->design_bytes == s.design.size() && same(s.design, &store.bytes[Store::SLOTS[l->slot]]);
  }
};

#ifndef CHIP
struct Update : Connected {
  explicit Update(const Set &old) { mute = true; puts(0, 1, old.program[0], old.calibration, 1, old.design); }

  // The supply goes for a while, and comes back with the pack in its place or with the adapter
  void supply(bool by_adapter) {
    for (int i = 0; i < PORT_OUTS; i++) pin[i] = i == CRESET_N;
    titanium.power(false);
    line.reset();
    advance(SECOND);
    flash_busy = store.busy = -NEVER;
    if (by_adapter) adapter_in();
  }
  int on_battery() { supply(false); return loads(); }   // the program that starts then
  // Until the computer has heard what came of its order: seconds. An order that isn't carried out in time gives -1
  double waits(double at_most = 1000) {
    double from = t;
    enough = [this, from, at_most] { return answered() || t > from + at_most * SECOND; };
    int p = loads();
    enough = [] { return false; };
    return p < 0 && answered() ? (t - from) / SECOND : -1;
  }
  double sent() { supply(true); return waits(); }
  void shows(int p) { place_mark(p, MARK_PROVEN); advance(MS); }                // as the program does it when it has shown a picture for a while
  int done(const char *whom) {
    expect(complaints.count.empty(), "%s was treated wrongly (%zu kinds of complaint)", whom, complaints.count.size());
    return wrong != 0;
  }
};

// Good ones, one after the other
static int update() {
  Set a(1), b(2), c(3), d(4), e(5);
  c.design = b.design;
  Update w(a);
  Bytes first(w.store.bytes.begin(), w.store.bytes.begin() + 0x400000);
  expect(w.on_battery() == 0 && w.t < 1.2 * SECOND, "a goggle with one program: the loader starts it");
  w.supply(false);
  w.steady_from = w.t + 60 * MS;
  double from = w.t;
  int p = w.loads();
  expect(p == 0 && w.t > w.steady_from && w.t < from + 0.2 * SECOND, "a battery whose plug bounces looks like the adapter at first: the program starts all the same, %.0f ms later", (w.t - from) / MS);
  w.offers(7, b, "second");
  double s = w.sent();
  int pieces = w.computer.pieces, design = (int)((b.design.size() + PIECE - 1) / PIECE);
  expect(s > 0 && w.came(DONE) && w.holds(1, b), "an update with everything: %.0f s with a design of %zu bytes", s, b.design.size());
  expect(w.holds(0, a) && w.computer.seen.starts == 1 && !strcmp(w.told(0).name, "number 1") && !strcmp(w.told(1).name, "second"), "the old program still has all that it needs, and the new one is next");
  expect(!w.pin[PWR_EN], "and the supplies are off again");
  int n = 0;
  while (n < 20 && w.on_battery() == 1) n++;
  expect(n == TRIES && w.on_battery() == 0, "it never shows a picture: after %d starts the old one is back", n);

  w.offers(8, b, "second");
  s = w.sent();
  expect(s > 0 && w.came(DONE) && w.holds(1, b) && w.holds(0, a) && w.computer.pieces == 2 * pieces - design, "sent again, it goes to the same place, where the design still is: %.1f s", s);
  expect(w.on_battery() == 1, "and starts");
  w.shows(1);
  for (n = 0; n < 20 && w.on_battery() == 1;) n++;
  expect(n == 20, "once it has shown a picture it stays");

  w.offers(9, c, "third");
  s = w.sent();
  expect(s > 0 && w.came(DONE) && w.holds(0, c) && w.holds(1, b) && w.computer.pieces == 3 * pieces - 2 * design, "the next one goes to the other place, but shares the design: %.1f s", s);
  w.computer.order = {.what = order::BACK, .number = 10, .board = BOARD, .layout = UNIT_LAYOUT, .program = {}, .calibration = {}, .design = {}, .name = {}};
  expect(w.sent() > 0 && w.came(WENT_BACK) && w.computer.seen.starts == 1 && w.on_battery() == 1, "called back: the one before it starts");
  w.computer.order.number = 11;
  expect(w.sent() > 0 && w.came(ONLY_ONE) && w.on_battery() == 1, "called back once more: there is no other one, so nothing changes");

  w.offers(12, d, "fourth");
  s = w.sent();
  expect(s > 0 && w.came(DONE) && w.holds(0, d) && w.holds(1, b), "a new design: it goes to the slot that the running one doesn't use");
  expect(w.on_battery() == 0, "starts");
  w.shows(0);
  e.calibration = d.calibration;
  e.design = d.design;
  w.offers(13, e, "fifth", false, false);
  s = w.sent();
  expect(s > 0 && w.came(DONE) && w.holds(1, e) && w.holds(0, d), "a program alone, which takes over calibration and design: %.1f s", s);
  number("program_alone_s", s);

  int known = 0;
  for (double v : {3.9, 5.4}) {                         // the least and the most that USB allows behind the diode, measured 2 % wrong
    w.adapter_volts = v;
    w.offers((uint32_t)(100 * v), e, "fifth", false, false);
    known += w.sent() > 0 && w.came(DONE) && w.holds(1, e);
  }
  w.adapter_volts = 4.7;
  w.battery.energy = 0;
  expect(known == 2 && port_volts(BATTERY) < 5.7f && w.on_battery() == 1, "the adapter is known at 3.9 and at 5.4 V, and a pack that is empty at 5.6 V isn't taken for it");
  w.battery.energy = w.battery.full;

  // Two orders without pulling the plug between them, and the goggle doesn't do the same one twice
  Set f(6), g(7);
  w.offers(14, f, "sixth");
  w.supply(true);
  int orders = 0;
  w.computer.told = [&](const struct state &is) {
    if (is.order == w.computer.order.number && orders++ == 0) w.offers(15, g, "seventh");
  };
  w.enough = [&] { return w.computer.seen.order == 15 && w.computer.hellos > 100; };
  w.loads();
  expect(w.holds(1, g) && w.holds(0, d) && w.computer.seen.result == DONE && orders > 50, "two in one go: the second one is there, and is only written once (%d times asked)", orders);

  // From nothing at all, as it comes from the bench
  w.enough = [] { return false; };
  w.computer.told = nullptr;
  std::fill_n(&w.flash[World::AREAS[AREA_PLACE_A].at], World::AREAS[AREA_CALIBRATION_B].at + 0x1f800 - World::AREAS[AREA_PLACE_A].at, 0xff);
  w.enough = [&] { return w.t > 1000 * SECOND; };
  w.supply(false);
  w.t = 990 * SECOND;
  w.next_ms = w.t;
  expect(w.loads() == -1 && !w.pin[PWR_EN], "no program at all: the loader stays, and switches nothing on");
  w.offers(16, a, "first");
  expect(w.sent() > 0 && w.came(DONE) && w.holds(0, a) && w.on_battery() == 0, "it takes one from the adapter");
  expect(std::equal(first.begin(), first.end(), w.store.bytes.begin()), "after all this the FPGA's first design is still as it was");
  return w.done("neither flash");
}

// How long it takes with a design of that size
static int speed() {
  Set a(1), b(2, (size_t)atol(given["bytes"].c_str()));
  b.program[1] = Set::any(48000, 3);
  Update w(a);
  w.offers(1, b, "new");
  double s = w.sent();
  expect(s > 0 && w.came(DONE) && w.holds(1, b) && w.holds(0, a), "an update with a design of %zu bytes takes %.0f s", b.design.size(), s);
  number(given["as"].c_str(), s);
  return w.done("neither flash");
}

// The plug is pulled at every kind of moment. Whatever comes of it, the old version is whole and starts, and the next try works
static int cuts() {
  Set a(1, 5000), b(2, 5000);
  auto begins = [&](Update &w) { w.offers(1, b, "new"); w.supply(true); };
  std::vector<size_t> deeds;
  {
    Update w(a);
    begins(w);
    w.waits();
    expect(w.holds(1, b), "an update consists of %zu deeds: pages erased or written, in both flashes", w.deeds.size());
    deeds = w.deeds;
  }
  // Of the thousands of pieces with eight bytes only some are looked at; of all others each one, and the label's in five states
  std::mt19937 dice(1);
  std::vector<std::pair<size_t, double>> moments;
  const double states[] = {0, 0.03, 0.5, 0.97, 1};
  size_t label = World::AREAS[AREA_PLACE_B].at;
  for (size_t i = 0; i < deeds.size(); i++) {
    bool near_label = deeds[i] >= label && deeds[i] < label + PORT_PAGE, piece = deeds[i] < World::OTHER && i && deeds[i] != deeds[i - 1] + PORT_PAGE && deeds[i] % PORT_PAGE;
    if (near_label) for (double how : states) moments.push_back({i, how});
    else if (!piece || dice() % 120 == 0) moments.push_back({i, states[dice() % 5]});
  }
  int part = atoi(given["part"].c_str()), parts = atoi(given["parts"].c_str()), bad = 0, tried = 0, early = 0;
  for (size_t k = 0; k < moments.size(); k++) {
    if ((int)(k % (size_t)parts) != part) continue;
    Update w(a);
    w.random.seed((uint32_t)k);
    begins(w);
    w.cut_at = moments[k].first;
    w.changed = moments[k].second;
    bool pulled = false;
    try { w.waits(); } catch (Cut &) { pulled = true; }
    w.stopped();
    bool stays = w.holds(0, a);
    int next = w.on_battery();
    bool starts = next == 0 || (next == 1 && w.holds(1, b));                    // with its label complete the new one is there
    early += next;
    w.offers(2, b, "new");
    bool again = w.sent() > 0 && w.came(DONE) && w.holds(1, b) && w.holds(0, a) && w.on_battery() == 1;
    tried++;
    if (pulled && stays && starts && again && w.complaints.count.empty()) continue;
    if (bad++ < 5) printf("       at deed %zu (%zx), %.0f %% of it done: pulled %d, old one whole %d, starts %d (%d), again %d\n", moments[k].first, deeds[moments[k].first], 100 * moments[k].second, pulled, stays, starts, next, again);
  }
  expect(!bad && tried > 20, "the plug pulled at %d moments of an update: each time the old version is whole, something good starts (%d times the new one), and the next try works", tried, early);
  number("moments", tried);

  // The same while the loader or the program makes its marks
  bad = tried = 0;
  if (part == 0)
    for (double how : states)
      for (size_t start = 0; start < 8; start++) {
        Update w(a);
        begins(w);
        w.waits();
        w.shows(0);
        int p = 1, n = 0;
        for (; n < 20 && p; n++) {
          if (n == (int)start) { w.cut_at = w.deeds.size(); w.changed = how; }
          try { p = w.on_battery(); } catch (Cut &) { w.stopped(); }
          if (p < 0) break;
        }
        tried++;
        bad += p != 0 || n < TRIES || n > TRIES + 2 || !w.holds(0, a);
      }
  if (part == 0) expect(!bad, "pulled while the loader counts its starts, %d times: it still gives up after five or six", tried);
  return wrong != 0;
}

// The line to the adapter has faults, the computer goes away, and the wearer changes their mind
static int line() {
  Set a(1), b(2), c(3);
  {
    Update w(a);
    w.offers(1, b, "new");
    w.supply(true);
    double s = w.waits();
    int pieces = w.computer.pieces;
    for (auto [errors, name] : {std::pair{0.001, "in a thousand"}, {0.01, "in a hundred"}}) {
      Update x(a);
      x.offers(1, b, "new");
      x.supply(true);
      x.line->errors = errors;
      double longer = x.waits();
      expect(longer > 0 && x.came(DONE) && x.holds(1, b) && x.holds(0, a), "one message %s has a wrong bit (%d of them): all arrives, %d pieces again, %.1f s instead of %.1f s", name, x.line->spoiled,
             x.computer.pieces - pieces, longer, s);
    }
  }
  Update w(a);
  w.offers(1, b, "new");
  w.supply(true);
  double away = NEVER;
  w.each_ms = [&] {
    if (away == NEVER && w.computer.pieces == 25) away = w.t;
    w.computer.gone = w.t > away && w.t < away + 60 * SECOND;
  };
  double s = w.waits();
  expect(s > 60 && w.came(DONE) && w.holds(1, b), "the computer is away for a minute in the middle: it goes on where it was (%.0f s)", s);
  w.each_ms = [] {};

  Update x(a);
  x.offers(1, b, "new");
  x.supply(true);
  bool other = false;
  x.each_ms = [&] { if (!other && x.computer.pieces == 25) { other = true; x.offers(2, c, "another"); } };
  s = x.waits();
  expect(s > 0 && x.came(DONE) && x.holds(1, c) && x.holds(0, a), "another order in the middle: the first one is dropped, the second one carried out");
  expect(x.on_battery() == 1, "and starts");

  Update y(a);
  y.offers(1, b, "new");
  y.supply(true);
  double pulled = NEVER;
  y.each_ms = [&] {                                     // the adapter's program ends, and begins anew
    if (y.computer.pieces == 25 && pulled == NEVER) { pulled = y.t; y.line->dead = true; }
    if (y.t > pulled + 3 * SECOND && y.line->dead) { y.line->mem.assign(0x2000, 0); y.line->last = 0; y.line->dead = false; }
  };
  s = y.waits();
  expect(s > 3 && y.came(DONE) && y.holds(1, b), "the adapter begins anew in the middle: it goes on, too (%.1f s)", s);
  w.complaints.count.insert(x.complaints.count.begin(), x.complaints.count.end());
  w.complaints.count.insert(y.complaints.count.begin(), y.complaints.count.end());
  return w.done("nothing");
}

// What the goggle doesn't take, and says why
static int refusals() {
  Set a(1), b(2), c(3);
  struct Case { enum result r; const char *what; std::function<void(Update &)> how; bool touched; };
  auto damage = [](enum what p) { return [p](Update &w) { w.computer.part[p][2000] ^= 4; }; };
  const Case cases[] = {
      {OTHER_BOARD, "an update for another board", [](Update &w) { w.computer.order.board++; }, false},
      {TOO_LARGE, "a program that is too large", [](Update &w) { w.computer.order.program[1].bytes = 0x1e000; }, false},
      {TOO_LARGE, "a design that is too large", [](Update &w) { w.computer.order.design.bytes = 0x600001; }, false},
      {TOO_LARGE, "a calibration that is too large", [](Update &w) { w.computer.order.calibration.bytes = 0x1f801; }, false},
      {TOO_LARGE, "no program", [](Update &w) { w.computer.order.program[1].bytes = 0; }, false},
      {NO_CALIBRATION, "a program that needs a new calibration, without one", [](Update &w) { w.computer.order.calibration = {}; w.computer.order.layout++; }, false},
      {WRONG_CALIBRATION, "one with a calibration for another program", [](Update &w) { w.computer.order.layout++; }, true},
      {WRONG_CALIBRATION, "a damaged calibration", damage(CALIBRATION), true},
      {WRONG_PROGRAM, "a damaged program", damage(PROGRAM_B), true},
      {STORE_FAILS, "a damaged design", damage(DESIGN), true},
      {STORE_FAILS, "the FPGA's flash has a bad place", [&](Update &w) { w.store.broken = 0xa00000 + std::find_if(c.design.begin() + 9999, c.design.end(), [](uint8_t x) { return x & 1; }) - c.design.begin(); }, true},
      {STORE_SILENT, "the FPGA's flash doesn't answer", [](Update &w) { w.store.dead = true; }, true},
      {NO_FIRST_DESIGN, "the FPGA loads a big design by itself", [](Update &w) { auto d = bitstream(BIG_DESIGN, Setup::LITTLE, 9); std::copy(d.begin(), d.end(), w.store.bytes.begin()); }, true},
      {FPGA_SILENT, "the FPGA finds no design", [](Update &w) { std::fill_n(w.store.bytes.begin(), 0x400000, 0xff); }, true},
      {FPGA_SILENT, "the supplies don't come up", [](Update &w) { w.supply_broken = true; }, true},
  };
  std::map<std::string, int> all;
  for (const Case &k : cases) {
    Update w(a);
    w.puts(1, 2, b.program[1], b.calibration, 2, b.design, false);              // and a newer one, on trial
    w.offers(1, c, "new");
    k.how(w);
    double s = w.sent();
    bool right = s > 0 && w.came(k.r), left = w.holds(0, a), other = w.holds(1, b), off = !w.pin[PWR_EN];
    int next = w.on_battery();
    expect(right && left && other == !k.touched && off && next == !k.touched, "%s: refused after %.1f s (%u), the old version is untouched and starts", k.what, s, w.computer.seen.result);
    for (auto &[what, n] : w.complaints.count) all[what] += n;
  }
  Update w(a);
  Bytes nothing(World::AREAS[AREA_PLACE_A].pages * PORT_PAGE, 0xff);
  std::copy(nothing.begin(), nothing.end(), &w.flash[World::AREAS[AREA_PLACE_A].at]);
  w.offers(1, b, "new", true, false);
  expect(w.sent() > 0 && w.came(NO_DESIGN), "a program without a design for a goggle that has none: refused");
  w.complaints.count = all;
  return w.done("nothing");
}

// Which program starts, for all kinds of labels and marks. This says what must hold, and not how loader.c finds it
static int choice() {
  Set a(1);
  Update w(a);
  w.supply(false);
  std::mt19937 dice(1);
  int bad = 0, seen[4] = {}, rounds = 20000;
  Bytes program = Set::any(64, 5);
  for (int round = 0; round < rounds; round++) {
    struct { bool whole, proven, unwanted, given_up; uint32_t number; int tries; } is[PLACES];
    uint32_t base = dice() % 4 ? dice() % 100 : 0u - dice() % 3;
    for (int p = 0; p < PLACES; p++) {
      auto &i = is[p];
      uint8_t *at = &w.flash[World::AREAS[AREA_PLACE_A + p].at];
      i.number = base + (p ? dice() % 5 - 2 : 0);
      if (p && i.number == is[0].number) i.number++;
      struct label l = {LABEL, i.number, (uint32_t)program.size(), crc32(program.data(), program.size()), UNIT_LAYOUT, 0, 0, 0, {}, 0};
      l.own = crc32(&l, sizeof l - 4);
      std::fill_n(at, PORT_HEAD + program.size(), 0xff);
      memcpy(at, &l, sizeof l);
      std::copy(program.begin(), program.end(), at + PORT_HEAD);
      i.whole = dice() % 5;
      if (!i.whole) at[dice() % 2 ? dice() % sizeof l : PORT_HEAD + dice() % program.size()] ^= (uint8_t)(1 << dice() % 8);
      auto mark = [&](unsigned m) { at[sizeof l + 8 * m + dice() % 8] = (uint8_t)(dice() % 255); };             // or half of one
      i.tries = (int)(dice() % (TRIES + 1));
      for (int k = 0; k < i.tries; k++) mark((unsigned)k);
      if ((i.proven = dice() % 2)) mark(MARK_PROVEN);
      if ((i.unwanted = dice() % 4 == 0)) mark(MARK_UNWANTED);
      i.given_up = !i.proven && i.tries == TRIES;
    }
    w.advance(MS);
    w.enough = [&, from = w.t] { return w.t > from + 10 * MS; };
    int p = w.loads();
    bool right;
    if (p < 0) right = !is[0].whole && !is[1].whole, seen[0]++;
    else {
      auto &this_one = is[p], &other = is[1 - p];
      bool good = !this_one.unwanted && !this_one.given_up, other_good = other.whole && !other.unwanted && !other.given_up, newer = (int32_t)(this_one.number - other.number) > 0;
      right = this_one.whole && (good ? !other_good || newer : !other_good && (!other.whole || newer));
      seen[1 + (good ? newer : 2)]++;
      int tries = 0;
      while (tries < TRIES && place_marked(p, (enum mark)(MARK_TRIED + tries))) tries++;
      right &= tries == this_one.tries + (!this_one.proven && this_one.tries < TRIES);
    }
    if (!right && bad++ < 5) printf("       round %d: %d started\n", round, p);
  }
  expect(!bad && seen[0] > 100 && seen[1] > 100 && seen[2] > 100 && seen[3] > 100,
         "%d mixtures of labels and marks: the newest good one starts, else any whole one (%d times), and nothing only where there is none (%d times)", rounds, seen[3], seen[0]);
  return w.done("the flash");
}

// The other end of all this is run.py, with the adapter's and the computer's own programs (wire.py). Each message goes there through a pipe. Back
// come its answer and, in front, a word: go on, or look which program starts now, or end
struct Wire : Adapter {
  int pipe, word = 0;
  Wire(World &w, int pipe) : Adapter(w), pipe(pipe) {}
  void get(void *to, size_t n) { for (uint8_t *p = (uint8_t *)to; n;) { ssize_t k = read(pipe, p, n); if (k <= 0) exit(3); p += k; n -= (size_t)k; } }
  void put(const void *from, size_t n) { if (write(pipe, from, n) != (ssize_t)n) exit(3); }
  std::vector<uint8_t> talk(std::vector<uint8_t> out, size_t n) override {
    uint16_t head[2] = {(uint16_t)out.size(), (uint16_t)n};
    std::vector<uint8_t> back(n);
    uint8_t said;
    put(head, sizeof head);
    put(out.data(), out.size());
    get(&said, 1);
    get(back.data(), n);
    word = said;
    return back;
  }
};

static int wire() {
  Set a(1), b(2);
  b.program[0] = file(given["program_a"]), b.program[1] = file(given["program_b"]), b.design = file(given["design"]);
  Update w(a);
  int pipe = atoi(given["pipe"].c_str());
  for (int word = 0; word != 2;) {
    w.supply(false);
    {
      Wire line(w, pipe);
      w.enough = [&] { return line.word != 0; };
      w.loads();
      word = line.word;
    }
    w.enough = [] { return false; };
    if (word != 1) continue;
    int32_t p = w.on_battery();
    if (write(pipe, &p, sizeof p) != sizeof p) exit(3);
  }
  expect(w.holds(1, b) && w.holds(0, a), "what the computer had is now in the goggle, and the old version is still whole");
  return w.done("neither flash");
}

// A new version on trial, from the wearer's side. Its program works, but its design may not. Each start of the chip is a process of its own here,
// because its RAM begins anew each time, while both flashes and the settings stay
static int trial() {
  Set a(1), b(2);
  struct Seen { double t, saw; int place, starts; bool proven, on; };
  Lasting seen(sizeof(Seen));
  Seen &is = *(Seen *)seen.begin();
  // One start, until the chip is started again by the program itself or so many seconds have passed
  auto lives = [&](Update &w, bool presses, double seconds) {
    fflush(stdout);
    pid_t child = fork();
    if (!child) {
      wrong = 0;
      w.t = is.t;
      w.next_ms = w.t;
      w.light[0] = w.light[1] = 8;
      is.starts++;
      try {
        w.start();
        is.place = w.place;
        if (presses) { w.run(0.2); w.press(3, 1.2); }
        double s = w.until([&] { return w.both(); }, seconds);
        if (s >= 0) is.saw = w.t;
        w.run(std::max(0.0, seconds - std::max(s, 0.0)));
      } catch (Restart &r) {
        is.t = w.t;
        _exit(wrong || r.place != LOADER || !w.complaints.count.empty() ? 1 : 3);
      }
      is.proven = place_marked(w.place, MARK_PROVEN);
      is.on = w.pin[PWR_EN];
      is.t = w.t;
      _exit(wrong || !w.complaints.count.empty());
    }
    int how;
    waitpid(child, &how, 0);
    return WIFEXITED(how) ? WEXITSTATUS(how) : 99;      // 0: still going. 3: it wants to be started again
  };
  {
    Update w(a);
    w.puts(1, 2, b.program[1], b.calibration, 2, b.design, false);
    is = {};
    int how = lives(w, true, 8);
    expect(!how && is.place == 1 && is.saw && !is.proven, "a good one shows a picture, but isn't trusted yet");
    how = lives(w, false, 15);
    expect(!how && is.place == 1 && is.proven, "after ten seconds with a picture it is");
    for (int i = 0; i < 10 && !how && is.place == 1 && is.on; i++) how = lives(w, false, 2);
    expect(!how && is.place == 1 && is.on, "and it comes on again after each of ten new batteries");
  }
  {
    Update w(a);
    w.puts(1, 2, b.program[1], b.calibration, 2, b.design, false);
    w.camera[1].broken = true;
    is = {};
    int how = lives(w, true, 15), n = 1;
    while (!how && is.place == 1 && !is.proven && n < 20) { how = lives(w, false, 15); n++; }
    expect(!how && is.place == 0 && n == TRIES + 1, "one that only brings one eye to life is given up after %d starts", n - 1);
  }
  for (auto [kind, what] : {std::pair{STRANGE_DESIGN, "a design that doesn't know our registers"}, {(Kind)0, "a design that the FPGA doesn't take"}}) {
    Update w(a);
    Set c(3, Setup::LITTLE, STRANGE_DESIGN);
    if (!kind) c.design[100] ^= 1;
    w.puts(1, 2, c.program[1], c.calibration, 2, c.design, false);
    is = {};
    int how = 3;
    for (int n = 0; n < 20 && how == 3; n++) how = lives(w, !n, 60);
    expect(!how && is.place == 0 && is.saw && is.starts == TRIES + 1, "%s: switched on once, it is given up after %d starts, and the old one shows a picture %.0f s after the keys were pressed", what,
           is.starts - 1, is.saw / SECOND);
    number(kind ? "given_up_strange_s" : "given_up_broken_s", is.saw / SECOND);
  }
  return wrong != 0;
}

#else
// The finished loader takes the finished program from the adapter. That one starts, shows a picture for a while, and is trusted from then on
static int update() {
  Set b(2);
  b.program[0] = file(given["program_a"]);
  b.program[1] = file(given["program_b"]);
  Connected w;
  w.light[0] = w.light[1] = 8;
  w.adapter_in();
  w.line->takes = MS;                                   // a quick computer, because this takes long enough
  w.line->byte = 0;
  w.offers(1, b, "the other place");
  w.start();
  double s = w.until([&] { return w.answered(); }, 60);
  expect(s > 0 && w.came(DONE) && w.holds(1, b) && w.computer.seen.starts == 1, "the finished loader takes an update: %.0f s with a design of %zu bytes and a quick computer", s, b.design.size());
  expect(!w.pin[PWR_EN], "and switches the supplies off again");
  number("loader_stack_bytes", w.micro->stack_used());
  w.line.reset();
  w.run(1);
  w.start();
  w.run(0.2);
  expect(w.place == 1 && w.micro->running == 1, "with the battery back the new program runs, in the other place");
  w.press(3, 1.2);
  s = w.until([&] { return w.both(); }, 5);
  expect(s > 0 && s < 2.5 && w.titanium.slot == 2, "it loads its own design, and both eyes see after %.2f s", s);
  expect(!place_marked(1, MARK_PROVEN), "it isn't trusted yet");
  s = w.until([&] { return place_marked(1, MARK_PROVEN); }, 20);
  expect(s > 5, "it is %.0f s later", s);
  w.run(1);
  return w.finish();
}

// Programs that hang or crash as soon as they begin. The wearer only puts the battery in
static int crash() {
  Set b(2);
  size_t at;
  {
    std::ifstream names(given["symbols"]);
    std::string a, kind, name;
    while (names >> a >> kind >> name && name != "main") {}
    at = std::stoul(a, nullptr, 16) - Micro::here(0);
  }
  for (auto [what, does] : {std::pair{0xe7fe, "hangs"}, {0xde00, "crashes"}}) {                 // an endless loop, and an instruction that there isn't
    Goggle w;
    Bytes program = file(given["program_b"]);
    program[at] = (uint8_t)what;
    program[at + 1] = (uint8_t)(what >> 8);
    w.puts(1, 2, program, b.calibration, 2, b.design, false);
    w.light[0] = w.light[1] = 8;
    w.start();
    w.micro->is_bad = true;
    double s = w.until([&] { return w.micro->running == 0; }, 10);
    w.micro->is_bad = false;
    int n = w.micro->bites + w.micro->crashes;
    expect(s >= 0 && place_tries(1) == TRIES && n == TRIES, "a new program that %s at once: %d starts, and after %.2f s the old one runs", does, n, s);
    w.run(0.2);
    w.press(3, 1.2);
    s = w.until([&] { return w.both(); }, 5);
    expect(s > 0 && w.place == 0, "and shows a picture");
    expect(w.complaints.count.empty(), "nothing was treated wrongly (%zu kinds of complaint)", w.complaints.count.size());
  }
  return wrong != 0;
}

// A new board: one image from the debugger, and an FPGA whose flash only holds the big design. And the battery's plug bounces
static int bench() {
  Goggle w;
  w.light[0] = w.light[1] = 8;
  w.steady_from = w.t + 60 * MS;
  w.start();
  w.run(0.2);
  expect(w.place == 0, "a battery whose plug bounces looks like the adapter at first: the program starts all the same");
  w.press(3, 1.2);
  double s = w.until([&] { return w.both(); }, 5);
  expect(s > 0 && s < 2.5 && w.titanium.loaded == 1 && place_label(0)->slot == 0, "goggle.bin on a new board, whose FPGA loads the big design by itself: both eyes see after %.2f s", s);
  return w.finish();
}

// The bench of docs/bench.md: the program that build.py makes for it, on a bought board, wired to the FPGA's development kit. No battery, nothing
// that says how the supplies are, and nothing of the right eye. Then an update, which is trusted although only the left eye sees
static int kit() {
  Set b(2);
  b.program[0] = file(given["bench_a"]);
  b.program[1] = file(given["bench_b"]);
  Connected w;
  w.light[0] = w.light[1] = 8;
  w.battery.plugged = false;
  w.core.rows = 256;                                    // a used Boson 320, which takes three times as long. The calibration says 26444 us
  w.core.takes = 27100;
  w.camera[1].deaf = true;
  w.screen[1].bus.powered = [] { return false; };
  auto left = [&] { return w.drawing(0) && w.fpga.shows(0); };
  w.start();
  w.run(0.2);
  w.press(3, 1.2);
  double s = w.until(left, 5);
  expect(s > 0 && s < 1.5, "a bought board and the development kit: the left eye sees after %.2f s", s);
  w.run(6);
  std::string line = w.Goggle::line();
  w.heat_off();
  w.run(0.5);
  double off = w.heat_off();
  expect(w.r(FPGA_CORE_320) && off < 0.7 * w.SPARE, "the FPGA has been told that the thermal core sends 320 columns, and its pictures come when they are due, within %.0f us", off);
  expect(left() && w.core.alive() && line.find("RIGHT OUT") != line.npos && line.find("USB") != line.npos, "heat is there too, and the line says how things are [%s]", line.c_str());
  w.press(3, 1.2);
  s = w.until([&] { return !w.pin[PWR_EN]; }, 3);
  expect(s > 0 && s < 1.5, "off again after %.2f s", s);
  w.run(4);

  w.adapter_in();                                       // its supply comes from the kit and never goes, so a key has to say that the adapter is there
  w.line->takes = MS;
  w.line->byte = 0;
  w.offers(1, b, "bench", true, false);
  w.computer.order.board = BOARD_A;
  w.press(1, 0.2);
  s = w.until([&] { return w.answered(); }, 10);
  expect(s >= 0 && w.came(OTHER_BOARD), "it doesn't take an update for the goggle");
  w.computer.order.board = BENCH;
  w.computer.order.number++;
  s = w.until([&] { return w.answered(); }, 60);
  expect(s > 0 && w.came(DONE) && !w.pin[PWR_EN], "but one for the bench, without a design for the FPGA");
  w.line.reset();
  w.run(1);
  expect(w.place == 1 && w.micro->running == 1, "as soon as the adapter is gone, the new program starts by itself");
  w.press(3, 1.2);
  s = w.until(left, 5);
  expect(s > 0 && !place_marked(1, MARK_PROVEN), "it shows a picture after %.2f s", s);
  s = w.until([&] { return place_marked(1, MARK_PROVEN); }, 20);
  expect(s > 5, "and is trusted %.0f s later, with one eye", s);
  w.run(1);
  return w.finish();
}
#endif

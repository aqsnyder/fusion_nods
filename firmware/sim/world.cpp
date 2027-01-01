#include "adapter.hpp"

#include <sys/mman.h>

World *world;

Lasting::Lasting(size_t n) : at((uint8_t *)mmap(nullptr, n, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0)), n(n) {
  if (at == MAP_FAILED) { perror("mmap"); exit(2); }
  memset(at, 0xff, n);
}
Lasting::~Lasting() { munmap(at, n); }

static double stop_at = 0;                              // the test wants to go on then, asleep or not
static bool woke;

// ---- the microcontroller's port ----

extern "C" uint32_t port_now(void) { return world->clock(); }

extern "C" void port_set(enum port_out pin, bool on) {
  World &w = *world;
  if (w.pin[pin] == on) return;
  if (pin == PWR_EN && !on && (w.pin[POD_L_PWR] || w.pin[POD_R_PWR] || w.pin[CORE_EN])) w.complaints.say(w.t, "main supplies off before the ones that hang on them");
  if (pin == PWR_EN && !on && w.pin[CRESET_N]) w.complaints.say(w.t, "main supplies off while the FPGA still runs the LPDDR4");        // that one wants its CKE low first
  w.pin[pin] = on;
  w.pin_at[pin] = w.t;
  if (w.pin[USB_SEL] && !w.pin[CORE_EN]) w.complaints.say(w.t, "USB leads to the thermal core while that has no supply");
  if (pin == POD_L_PWR || pin == POD_R_PWR) {
    Screen &s = w.screen[pin == POD_R_PWR];
    if (on && w.good()) w.complaints.say(w.t, "%s screen: its store is filled all at once, by 5 V that stand already", s.name.c_str());
    s.supply(on && w.good());
  }
  if (pin == CORE_EN) w.core.enable(on);
  if ((pin == PWR_EN || pin == CRESET_N) && !on) w.chip->power(false);
}

extern "C" bool port_get(enum port_in pin) {
  World &w = *world;
  switch (pin) {
    case KEY_FRONT: case KEY_REAR: case KEY_LOWER: return w.keys[pin - KEY_FRONT];
    case SYS_PG: return w.good();
    case CDONE: return w.chip->configured();
    default: return w.on_usb;
  }
}

double World::beats() {
  double now = 0, along = fmod(t / (SECOND / 60 / 25), 1);
  if (pin[ILLUM_ARM] && good()) now = 2.8 * glow(0) * (along < chip->lamp(0)) + 1.4 * glow(1) * (along < chip->lamp(1));
  return (now - lamp_watts()) * 1.12;
}
double World::volts(enum port_volts what) {
  if (what == BATTERY) return adapter ? adapter_volts : !battery.plugged ? 0 : t < steady_from ? 4.9 : battery.volts() - Battery::WAY * beats() / battery.volts();
  if (what == SOCKET) return socket;
  if (led < -273) return rail;                          // the cable to the light's board is open
  double r = 1e4 * exp(3380 * (1 / (led + 273.15) - 1 / 298.15));
  return rail * r / (r + 1e4);
}
extern "C" float port_volts(enum port_volts what) { return (float)(world->volts(what) * (double)RAIL / world->rail); }         // the chip measures by its own supply

extern "C" void port_level(int light, float share) {
  if (share < 0.05f || share > 1) world->complaints.say(world->t, "light's level out of range");
  World &w = *world;
  if (share == w.level[light]) return;
  w.level_was[light] = (float)w.glow(light);
  w.level_at[light] = w.t;
  w.level[light] = share;
}

static enum port_pace pace;
extern "C" void port_fpga_begin(enum port_pace p) { pace = p; world->advance(0.4); world->chip->begin(p); }
extern "C" uint32_t port_fpga_word(uint32_t out) {
  world->advance(32 / (21.25 / (1 << pace)));
  return world->chip->word(out);
}
extern "C" void port_fpga_end(void) { world->chip->end(); world->advance(0.2); }

uint8_t World::Imu::exchange(bool first, uint8_t byte) {
  if (first) { asked = byte; return 0; }
  int a = asked & 127;
  bool reads = asked & 128;
  asked = (asked & 128) | ((a + 1) & 127);
  if (dead) return 0xff;
  if (reads) return a >= 0x20 && a < 0x2e ? out[a - 0x20] : a == 0x0f ? 0x70 : reg[a];
  if (world->t < boots) { world->complaints.say(world->t, "motion sensor: register %02x written while it still boots", a); return 0; }
  if (a == 0x11 && byte & 15 && !(reg[a] & 15)) settles = world->t + SETTLES;
  reg[a] = byte;
  double was = period;
  period = (reg[0x11] & 15) == 9 ? SECOND / 960 * 1.008 : reg[0x10] == 0x44 ? SECOND / 30 * 1.008 : 0;
  if (period != was) next = period ? world->t + period : NEVER;
  return 0;
}

extern "C" void port_imu(const uint8_t *out, uint8_t *in, size_t n) {
  World &w = *world;
  bool was = w.busy;
  w.busy = true;
  for (size_t i = 0; i < n; i++) in[i] = w.imu.exchange(!i, out[i]);
  w.advance(n * 1.6 + 1);
  w.busy = was;
  w.interrupts();
}

extern "C" void port_serial_put(const uint8_t *bytes, size_t n) {
  while (n--) world->chip->serial(*bytes++);
}
extern "C" int port_serial_get(void) {
  if (world->heard.empty()) return -1;
  int b = world->heard.front();
  world->heard.pop_front();
  return b;
}

extern "C" void port_bus(uint8_t device, const uint8_t *out, size_t n_out, uint8_t *in, size_t n_in) {
  World &w = *world;
  if (w.bus == BUS_BUSY) w.complaints.say(w.t, "battery's bus asked while it was busy");
  bool there = w.bus_hears(device);
  w.bus = BUS_BUSY;
  w.bus_done = w.t + (there ? n_out + n_in + 3 : 1) * (w.bus_byte + w.battery.holds);
  w.bus_to = in;
  w.bus_fails = !there || n_out > 8 || n_in > 255;
  w.bus_answer = there ? w.bus_says(device, std::vector<uint8_t>(out, out + n_out), n_in) : std::vector<uint8_t>();
}
extern "C" void port_bus_fast(void) { world->bus_byte = 9 / 0.36 + 3; }          // 360 kHz, and the adapter holds the clock for a moment after each byte

bool World::bus_hears(uint8_t device) {
  return device == 0x4e ? adapter && !adapter->dead : device == 0x55 && !adapter && battery.plugged && battery.gauge;
}

std::vector<uint8_t> World::bus_says(uint8_t device, const std::vector<uint8_t> &out, size_t bytes) {
  if (device == 0x4e) return adapter->talk(out, bytes);
  uint8_t command = out[0];
  battery.heard = t;
  std::vector<uint8_t> answer;
  uint8_t map[256] = {};
  auto word = [&](int a, double v) { int i = (int)lround(v); map[a] = i & 255; map[a + 1] = i >> 8 & 255; };
  word(0x06, (battery.celsius + 273.15) * 10);
  word(0x08, battery.inside() * 1000);
  word(0x0c, -battery.watts / battery.volts() * 1000);
  Battery says = battery;                               // TI's manual, "RemainingCapacity": it goes by how cold the cells are and by the load that it has seen before, not by that of this moment
  says.watts = 7.5;
  double share = says.share(), believes = battery.told ? share : std::max(0.0, 2 * share - 1);           // taken for other cells, half full is empty
  word(0x10, says.charge() * believes / std::max(share, 0.01) * 1000);
  word(0x16, std::min(says.lasts() / 60, 65534.0));     // TI: "average current value with a time constant of 15 s"
  word(0x2c, believes * 100);
  if (command == 0x3e && out.size() == 3) { battery.asked = out[1] | out[2] << 8; battery.asked_at = t; }
  if (t > battery.asked_at + 10000) { word(0x3e, battery.asked); word(0x40, battery.asked != 6 ? 0 : battery.told ? 0x4321 : 0x1210); }        // it needs a moment
  for (size_t i = 0; i < bytes; i++) answer.push_back(map[(command + i) & 255]);
  return answer;
}
extern "C" enum port_bus port_bus_state(void) { return world->bus; }

extern "C" const uint8_t *port_area(enum port_area area, size_t *size) {
  *size = World::AREAS[area].pages * PORT_PAGE;
  return &world->flash[World::AREAS[area].at];
}
extern "C" int port_place(void) { return world->place; }
extern "C" [[noreturn]] void port_restart(int place) { throw Restart{place}; }
extern "C" bool port_flash_busy(void) { return world->t < world->flash_busy; }
extern "C" void port_erase(enum port_area area, int page) {
  if (page < 0 || (size_t)page >= World::AREAS[area].pages) { world->complaints.say(world->t, "flash erased at a wrong place"); return; }
  world->erase(World::AREAS[area].at + (size_t)page * PORT_PAGE);
}
extern "C" void port_write(enum port_area area, size_t at, const uint8_t eight[8]) {
  if (at + 8 > World::AREAS[area].pages * PORT_PAGE) { world->complaints.say(world->t, "flash written at a wrong place"); return; }
  world->write(World::AREAS[area].at + at, eight);
}

void World::erase(size_t at) {
  bool cut = last_deed(at &= ~(size_t)(PORT_PAGE - 1));
  if (t < flash_busy) complaints.say(t, "flash asked while it was busy");
  for (size_t i = at; i < at + PORT_PAGE; i++) flash[i] = cut ? half_done(flash[i], 0xff) : 0xff;
  torn.erase(torn.lower_bound(at), torn.lower_bound(at + PORT_PAGE));
  flash_busy = t + erasing;
  erases++;
  if (cut) pull();
}

void World::write(size_t at, const uint8_t eight[8]) {
  static const uint8_t zeros[8] = {};
  bool cut = last_deed(at);
  if (t < flash_busy) complaints.say(t, "flash asked while it was busy");
  if (at % 8) { complaints.say(t, "flash written at a wrong place"); return; }
  for (int i = 0; i < 8; i++) if (flash[at + i] != 0xff && memcmp(eight, zeros, 8)) complaints.say(t, "flash written where it wasn't erased");
  for (int i = 0; i < 8; i++) flash[at + i] = cut ? half_done(flash[at + i], eight[i]) : eight[i];
  flash_busy = t + 85;
  writes++;
  if (cut) { torn.insert(at); pull(); }
}

extern "C" void port_alive(void) {
  World &w = *world;
  if (w.blocks) {
    if (w.enough()) throw Enough{};
    w.advance(std::clamp(w.next() - w.t, 1.0, 100.0));
  }
  double gap = w.t - w.polled;
  if (w.polled > 0 && gap > w.longest) w.longest = gap;
  if (gap > 450 * MS && w.polled > 0) w.complaints.say(w.t, "the watchdog would have bitten");
  w.polled = w.t;
}

extern "C" void port_rest(uint32_t (*most)(void)) {
  World &w = *world;
  double end = std::min(stop_at, w.t + most() / w.fast);
  for (woke = false; !woke && w.t < end;) w.advance(std::min(end, w.next()) - w.t);
}

extern "C" void port_sleep(bool (*quiet)(void)) {
  World &w = *world;
  if (!quiet()) return;                                 // the edge of a key has just woken it
  woke = false;
  while (!woke && w.t < stop_at) {
    double from = w.t;
    w.advance(std::min(50.0, std::max(stop_at - w.t, 1.0)));
    if (!woke) w.slept += w.t - from;
  }
  w.polled = w.t;
}

extern "C" void port_say(const char *text) { if (!world->mute) printf("    %9.3f s  \"%s\"\n", world->t / SECOND, text); }

// ---- time ----

World::World() {
  world = this;
  pin[CRESET_N] = true;                                 // pulled up on the board
  for (int e = 0; e < 2; e++) {
    camera[e].name = screen[e].name = e ? "right" : "left";
    camera[e].bus.address = 0x1a;
    camera[e].bus.powered = [this, e] { return camera[e].on && !camera[e].deaf; };
    camera[e].bus.told = [this, e](auto &m) { camera[e].told(m); };
    screen[e].bus.address = 0x4c;
    screen[e].bus.powered = [this, e] { return screen[e].up(); };                  // in reset it doesn't acknowledge
    screen[e].bus.told = [this, e](auto &m) { screen[e].told(m); };
    Air &a = screen[e].air;
    a.name = screen[e].name;
    a.wrong = e ? -0.2 : 0.2;
    a.bus.address = 0x44;
    a.bus.powered = [this, e] { return screen[e].air.there && screen[e].fed() && t >= screen[e].air.done; };
    a.bus.told = [this, e](auto &m) { screen[e].air.told(m); };
    a.bus.asked = [this, e] { return screen[e].air.answers(pods + 0.5, vapour); };                // board D there is that much warmer than the screen: its README, "Heat"
  }
}

void World::note(const char *form, ...) {
  if (!notes) return;
  fprintf(notes, "%.4f\t", t / MS);
  va_list a;
  va_start(a, form);
  vfprintf(notes, form, a);
  va_end(a);
  fputc('\n', notes);
}
void Camera::noted(const char *what, int v) { if (world) world->note("%s camera %s\t%d", name.c_str(), what, v); }
void Screen::noted(const char *what, int v) { world->note("%s screen %s\t%d", name.c_str(), what, v); }

void World::interrupts() {
  if (irq_waits) { irq_waits = false; woke = true; picture_calls(irq_when); }
  if (imu_waits && !busy) { imu_waits = false; woke = true; imu_calls(imu_when); }
}

double World::next() { return std::min({imu.next, chip->next(), next_ms, bus_done, core.next(), adapter ? adapter->due : NEVER, core.out.empty() ? NEVER : core.out.front().first}); }

void World::advance(double us) {
  double end = t + us;
  for (;;) {
    double n = next();
    if (n > end) break;
    t = std::max(t, n);
    if (n == imu.next) imu.sample();
    else if (n == next_ms) { next_ms += MS; slow_things(); }
    else if (n == bus_done) {
      bus_done = NEVER;
      bus = bus_fails ? BUS_FAILED : BUS_DONE;
      std::copy(bus_answer.begin(), bus_answer.end(), bus_to);
    } else if (n == core.next()) { if (core.begins_one()) chip->heat(core.rows); }
    else if (adapter && n == adapter->due) adapter->answers();
    else if (!core.out.empty() && n == core.out.front().first) {
      if (heard.size() < 256) heard.push_back(core.out.front().second);
      core.out.pop_front();
    } else chip->to(t);
    interrupts();
  }
  t = std::max(t, end);
}

void World::to(double when) {
  stop_at = when;
  while (t < when) {
    goggle_poll();
    advance(cost);
  }
}

void World::press(int which, double seconds) {
  for (int i = 0; i < 3; i++) keys[i] = which >> i & 1;
  run(seconds);
  for (bool &k : keys) k = false;
}

void World::slow_things() {
  if (!good()) good_at = NEVER;
  else if (good_at == NEVER) good_at = t;
  for (int e = 0; e < 2; e++) {
    if (good()) screen[e].supply(pin[POD_L_PWR + e]);
    else screen[e].fails();
  }
  chip->power(fpga_may());
  bool runs = chip->runs();
  core.hold(!chip->configured());
  // As long as it isn't loaded the FPGA pulls all of its pins up (its data sheet, table 116), so the core has its supply before and until after. Only if the FPGA fails
  // just while the core has a fault of its own, and is off or about to be, it can't be helped until the goggle has switched itself off. The loader leaves the core
  // alone: what feeds an update may not be enough for it as well, and there it is over after 0.2 s. On the bench board C stands in between
  if (!pin[PWR_EN] || chip->configured()) core_failed = runs && !core.alive();
  if (!pin[PWR_EN] || t - pin_at[PWR_EN] < MS || chip->configured() || core.power || blocks || by_loader || bought) pulled_from = t;
  else if (t - pulled_from > (core_failed ? SECOND : 2 * MS)) complaints.say(t, "thermal core: its lines are pulled up while it has no supply");
  pulled = std::max(pulled, t - pulled_from);
  double dt = 0.001, lamps = lamp_watts();
  board += ((runs ? air + 24 : air) + 1.9 * lamps + sun * (runs ? 14 : 19) - board) * dt / 700;          // as mechanical/heat/results.json says
  chips += ((runs ? 14 : 0) - chips) * dt / 180;        // that says 5 about board A, and kicad-physics 15
  pods += ((runs ? air + 24 : air) + 1.1 * lamps + sun * (runs ? 19 : 23) - pods) * dt / 1200;
  if (led > -273) led += (board + 12 * lamps - led) * dt / 40;
  core.celsius = board + 8;
  double cameras = 0.85 * (camera[0].sends() + camera[1].sends()), shine = 0;
  for (int e = 0; e < 2; e++) if (drawing(e)) shine += battery.white * 0.95 * exp2(screen[e].level - 7);
  battery.watts = 0.01 + (runs ? battery.greed * (3.0 + cameras + 0.8 * (drawing(0) + drawing(1)) + (core.power ? 1.3 : 0)) + shine + 2.0 * core.stirs() + 1.12 * lamps : 0);
  if (battery.plugged && battery.watts > Battery::LIMIT * battery.volts()) complaints.say(t, "the pack's limiter cuts the goggle off");
  if (battery.plugged && runs && battery.inside() < Battery::CUTS) complaints.say(t, "the battery breaks down under the load, and its switch cuts the goggle off");
  if (pin[USB_SEL] && socket > 5.25) complaints.say(t, "more on the thermal core's USB pin than FLIR allows");
  battery.mean += (battery.watts - battery.mean) * dt / 15;
  battery.left -= battery.watts / battery.volts() * dt / 3600 / Battery::HOURS;
  each_ms();
}

// ---- the parts ----

void World::Imu::supplied() {
  std::fill_n(reg, sizeof reg, 0);
  next = NEVER;
  period = 0;
  boots = world->t + 10 * MS;
}

void World::Imu::sample() {
  World &w = *world;
  bool rates = reg[0x11] & 15;
  next += period;
  double then = w.t - (rates ? late : 0), warm = w.board + w.chips - 25;
  Vec r = w.head.rate(then), g = w.head.up(w.t);
  double chip[2][3] = {{r.x, r.z, -r.y}, {g.x, g.z, -g.y}};              // its X looks right, its Y forward, its Z up
  int16_t raw[7];
  raw[0] = (int16_t)lround((warm + thermometer) * 256);
  double swings = w.t < settles ? 15 * exp((settles - SETTLES - w.t) / (25 * MS)) : 0;
  for (int k = 0; k < 3; k++) {
    double dps = chip[0][k] * 180 / PI * scale + zero[k] + 0.006 * warm + 0.055 * loud * w.noise() + swings;
    raw[1 + k] = rates ? (int16_t)std::clamp(lround(dps / 0.035), -32768L, 32767L) : 0;
    raw[4 + k] = (int16_t)std::clamp(lround((chip[1][k] + 0.0015 * loud * w.noise()) / 0.000244), -32768L, 32767L);
  }
  memcpy(out, raw, sizeof raw);
  if (dead || !(reg[0x0d] & (rates ? 2 : 1))) return;
  w.imu_waits = true;
  w.imu_when = w.clock();
}

void Camera::told(const std::vector<uint8_t> &m) {
  int all = 0;
  for (uint8_t b : m) all = (all * 31 + b) & 0xffffff;
  noted("told", all);
  Complaints &c = world->complaints;
  if (m.size() < 3) { c.say(world->t, "%s camera: message of %zu bytes", name.c_str(), m.size()); return; }
  int at = m[0] << 8 | m[1];
  bool live = at >= 0x3050 && at < 0x3070, sleeps = asleep();
  if (!bus.missed && at != 0x3000) {
    if (!sleeps && !live) c.say(world->t, "%s camera: register %04x written while it runs", name.c_str(), at);
    if (sleeps && world->t < ends) c.say(world->t, "%s camera: register %04x written before its last picture is out", name.c_str(), at);
  }
  if (!sleeps && syncs && bus.began < synced + 5 * row && world->t > synced + 2 * row)                    // page 27: not from the 3rd to the 5th XHS
    c.say(world->t, "%s camera: spoken to while it takes over its registers", name.c_str());
  for (size_t i = 2; i < m.size(); i++) reg[at + (int)i - 2] = m[i];
  others += at >= 0x4000;
  if (at != 0x3000) return;
  if (m[2]) {
    if (!sleeps) slept = world->t;
    woken = NEVER;
    others = syncs = 0;
    return;
  }
  woken = world->t;
  if (bus.missed) return;
  static const std::map<int, std::pair<int, int>> must = {{0x3014, {1, 1}}, {0x3015, {2, 2}}, {0x301a, {0, 0}}, {0x3040, {3, 3}}, {0x30a4, {0, 0}}, {0x30a6, {15, 15}},
                                                          {0x3030, {0, 1}}, {0x30d5, {4, 2}}, {0x3020, {1, 1}}, {0x3021, {1, 1}}};
  for (auto &[r, v] : must)
    if (!reg.count(r) || reg[r] != (halved() ? v.second : v.first)) c.say(world->t, "%s camera: woken with a wrong register %04x", name.c_str(), r);
  if (others != 239) c.say(world->t, "%s camera: woken after %d of its 239 further registers", name.c_str(), others);
}

// Pages 42 to 44: it is sent into its standby first, finishes the picture that it is sending, and only then its sync may stop and its supplies go
void Camera::leaves(const char *what) {
  if (broken || deaf || bus.missed) return;
  if (!asleep()) world->complaints.say(world->t, "%s camera: %s while it runs", name.c_str(), what);
  else if (world->t < ends) world->complaints.say(world->t, "%s camera: %s before its last picture is out", name.c_str(), what);
}

void Camera::sync(int clocks, int pitch, int rows) {
  Complaints &c = world->complaints;
  if (asleep()) {                                       // it may get it for a moment, but not for nothing
    if (world->t - slept > 60 * MS) c.say(world->t, "%s camera: sync while it is in standby", name.c_str());
    return;
  }
  int all = whole(), pace = get(0x302c, 2), wide = 3856, high = 2180;
  if (all * pitch != clocks || 2 * pace != pitch) c.say(world->t, "%s camera: reads %d rows of %d clocks, and the FPGA goes by %d of %d", name.c_str(), all, 2 * pace, clocks / pitch, pitch);
  if (all & 1 || pace < 550) c.say(world->t, "%s camera: an odd number of rows, or faster than it can", name.c_str());
  if (window()) {                                       // its bounds as the public drivers state them, with 70 rows of pause
    int left = get(0x303c, 2), top = get(0x3044, 2);
    wide = get(0x303e, 2);
    high = get(0x3046, 2);
    if (left < 2 || left % 2 || top < 4 || top % 4 || wide % 16 || high % 4 || wide < 64 || high < 240 || left + wide > 3856 || top + high > 2180 || all < high + 70)
      c.say(world->t, "%s camera: a window of %d x %d from %d, %d can't be", name.c_str(), wide, high, left, top);
  } else if (reg[0x3018] != ALL) c.say(world->t, "%s camera: %02x in its register 3018 is neither all its pixels nor a window", name.c_str(), reg[0x3018]);
  if (wide < 3840 || high < rows + 4 || (rows < 2160 && high != rows + 4)) c.say(world->t, "%s camera: sends %d x %d, and the FPGA wants %d rows", name.c_str(), wide, high, rows);
  if (world->t - woken < 24 * MS) c.say(world->t, "%s camera: sync too soon after standby", name.c_str());
  int shr = get(0x3050, 3), gain = get(0x306c, 2);
  if (shr & 1 || shr < all / 25 || shr > all - 2 || gain > 240) c.say(world->t, "%s camera: exposure or gain out of range", name.c_str());
  if (get(0x3030, 1) == 1 && gain < 34) c.say(world->t, "%s camera: a gain of %d x 0.3 dB, and with the high conversion gain it has none below 34", name.c_str(), gain);
  shown = stage[0];
  stage[0] = {all - shr, gain};
  syncs++;
  synced = world->t;
  row = pitch / CLOCK;
  ends = synced + (38 + high + 2) * row;                // pages 36 and 38: 38 rows until the first one with pixels, and two after the last
  taken = (uint32_t)(shr | get(0x3020, 1) << 20 | get(0x3021, 1) << 21 | get(0x301b, 1) << 22 | get(0x3018, 1) << 24);
  noted("sync", shown.rows);
}

void Air::told(const std::vector<uint8_t> &m) {
  if (m.size() != 1 || m[0] != 0xfd) { world->complaints.say(world->t, "%s thermometer: told something else than to measure", name.c_str()); return; }
  world->note("%s thermometer told\t%d", name.c_str(), m[0]);
  done = world->t + 8.3 * MS;                           // at most
  holds = true;
  measured++;
}

std::vector<uint8_t> Air::answers(double celsius, double vapour) {
  std::vector<uint8_t> out;
  if (!holds) return out;
  double damp = std::min(100.0, 100 * vapour / (6.112 * exp(17.62 * celsius / (243.12 + celsius))));
  for (double v : {(celsius + wrong + 45) / 175, (damp + 6) / 125}) {
    uint32_t word = (uint32_t)lrint(65535 * std::clamp(v, 0.0, 1.0)), rest = (word ^ 0xff00) << 8;
    for (int b = 23; b >= 8; b--) if (rest >> b & 1) rest ^= 0x131u << (b - 8);                    // what is left of a division by x^8 + x^5 + x^4 + 1
    for (uint32_t b : {word >> 8, word & 255, rest ^ garbled}) out.push_back((uint8_t)b);
  }
  world->note("%s thermometer asked\t%d", name.c_str(), out[0] << 8 | out[1]);
  holds = false;
  fetched++;
  return out;
}

bool Screen::up() const { return vpod && en && run && !lost && world->t > freed(); }
bool Screen::fed() const { return vpod && en && !lost && world->t > en_at + SUPPLIED; }

void Screen::supply(bool on) {
  if (!on && vpod && (en || world->t - en_at < 480 * MS)) world->complaints.say(world->t, "%s screen: 5 V taken away too early", name.c_str());
  if (on && !vpod) vpod_at = world->t;
  if (on != vpod) noted("supply", on);
  vpod = on;
  if (!on) started = lost = false;
}

void Screen::fails() {
  if (vpod) noted("supply", 0);
  vpod = started = lost = false;
}

void Screen::enable(bool on) {
  if (on == en) return;
  if (on && (!vpod || world->t - vpod_at < 480 * MS)) world->complaints.say(world->t, "%s screen: started before its store was full", name.c_str());
  if (on && world->t - en_at < 480 * MS) world->complaints.say(world->t, "%s screen: started again too soon", name.c_str());
  noted("enable", on);
  en = on;
  en_at = world->t;
  started = false;
  if (on) lost = false;
}

void Screen::release(bool on) {
  if (on && !run) run_at = world->t;
  if (on && !run && world->t - en_at < SUPPLIED) world->complaints.say(world->t, "%s screen: out of reset before its supplies are there", name.c_str());
  else if (on && !run && world->t < en_at + LET_GO) world->complaints.say(world->t, "%s screen: its own board may still hold it in reset", name.c_str());
  if (on != run) noted("reset let go", on);
  run = on;
  if (!on) started = false;
}

void Screen::told(const std::vector<uint8_t> &m) {
  if (!up() || world->t - freed() < DEAF) { world->complaints.say(world->t, "%s screen: spoken to before it can hear", name.c_str()); return; }
  noted("told", m[0] << 8 | m.back());
  if (m[0] == 0x29) { started = true; starts++; }
  else if (m[0] == 0x28) started = false;
  else if (m[0] == 0x51 && m.size() == 2) level = m[1];
  else if (m[0] == 0x11 && m.size() == 7) { first = m[1] << 8 | m[2]; last = m[3] << 8 | m[4]; pause = m[5] << 8 | m[6]; }
}

void Core::enable(bool on) {
  if (!on && lines) world->complaints.say(world->t, "thermal core: its supply off while its lines are driven");
  if (on == power) return;
  power = on;
  afresh();
}
void Core::hold(bool on) {
  if (on == held) return;
  held = on;
  if (power) afresh();
}
void Core::afresh() {
  bool boot = power && !held;
  on_at = boot ? world->t : NEVER;
  own = boot ? world->t + boots : NEVER;
  sync_mode = 0;
  flat_mode = 1;
  synced = -NEVER;
  begins.clear();
  out.clear();
}

bool Core::alive() const { return power && lines && !dead && world->t - on_at >= boots; }

// Pages 82 and 83 of its data sheet
void Core::sync(double t) {
  if (!power || sync_mode != 2) return;
  double since = t - synced;
  if (since < 16.56 * MS) { world->complaints.say(t, "thermal core: a sync so soon after the last one that it doesn't count"); return; }
  if (synced > 0 && (since < SECOND / 60.25 || since > SECOND / 59.75)) world->complaints.say(t, "thermal core: its sync isn't within 60.0 +- 0.25 Hz");
  synced = t;
  if (alive() && one_shot) begins.push_back(t + takes + shakes * std::uniform_real_distribution<double>(-1, 1)(dice) + (stumbles && !(++last % stumbles) ? 1.5 * MS : 0) + (t < freezes ? frozen : 0));
}

bool Core::begins_one() {
  if (!begins.empty() && begins.front() <= own) begins.pop_front();
  else {
    own += SECOND / 60 * (1 + 30e-6);
    if (follows()) return false;
  }
  return alive();
}

// While its shutter moves. By itself it does so once, after its start
bool Core::stirs() const {
  double on = world->t - on_at;
  return power && (world->t < stirred + 500 * MS || (on > boots - 0.1 * SECOND && on < boots + 0.6 * SECOND));
}
bool Core::wants_flat() const { return world->t - last_flat > 300 * SECOND || last_flat < on_at; }

static uint16_t crc16(const uint8_t *b, size_t n) {
  uint32_t c = 0x1d0f;
  for (size_t i = 0; i < n * 8; i++) {
    bool bit = b[i / 8] >> (7 - i % 8) & 1, top = c >> 15 & 1;
    c = (c << 1 & 0xffff) ^ (bit != top ? 0x1021 : 0);
  }
  return (uint16_t)c;
}

void Core::put(uint8_t b) {
  spoken = world->t;
  if (!power || world->t - on_at < boots / 2 || mute) return;
  if (b == 0x8e) in.clear();
  in.push_back(b);
  if (b == 0xae) frame();
}

void Core::frame() {
  std::vector<uint8_t> f;
  for (size_t i = 1; i + 1 < in.size(); i++) f.push_back(in[i] == 0x9e ? (uint8_t)(in[++i] + 13) : in[i]);
  in.clear();
  if (f.size() < 15 || crc16(f.data(), f.size() - 2) != (f[f.size() - 2] << 8 | f.back())) { garbled++; world->complaints.say(world->t, "thermal core: a garbled frame"); return; }
  auto big = [&](size_t at) { return (uint32_t)f[at] << 24 | f[at + 1] << 16 | f[at + 2] << 8 | f[at + 3]; };
  uint32_t function = big(5), value = f.size() >= 19 ? big(13) : 0, status = 0;
  std::vector<uint8_t> data;
  switch (function) {
    case 0x00050098: if (old) status = 0x0161; else if (sync_mode != (int)value) { sync_mode = (int)value; synced = -NEVER; } break;
    case 0x00050012: flat_mode = (int)value; break;
    case 0x00050007: stirred = last_flat = world->t; freezes = world->t + 400 * MS; flats++; flat_times.push_back(world->t); break;
    case 0x00050055: data = {0, 0, 0, wants_flat()}; break;
    case 0x0005005f: data = {0, wants_table()}; break;
    case 0x00050050: stirred = world->t; table = (int)floor((celsius + 40) / 30); switches++; break;
    case 0x00050030: { int v = (int)lround(celsius * 10); data = {(uint8_t)(v >> 8), (uint8_t)v}; break; }
    default: status = 0x0161;
  }
  f.resize(9);
  for (int i = 3; i >= 0; i--) f.push_back((uint8_t)(status >> 8 * i));
  f.insert(f.end(), data.begin(), data.end());
  uint16_t c = crc16(f.data(), f.size());
  f.push_back(c >> 8);
  f.push_back(c & 255);
  double at = std::max(world->t + 3 * MS, line_free);
  auto send = [&](uint8_t b) { out.push_back({at += 10.85, b}); };
  send(0x8e);
  for (uint8_t b : f) {
    if (b == 0x8e || b == 0x9e || b == 0xae) { send(0x9e); send(b - 13); } else send(b);
  }
  send(0xae);
  line_free = at;
}

static const int POINTS = 13;
static const double CHARGED[POINTS] = {0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.95, 1};
static const double RESTS[POINTS] = {4.43, 5.49, 5.86, 6.16, 6.41, 6.79, 7.07, 7.33, 7.55, 7.71, 7.93, 8.19, 8.39};
static double between(double x, const double *from, const double *to) {
  int i = 1;
  while (i < POINTS - 1 && x > from[i]) i++;
  return to[i - 1] + (to[i] - to[i - 1]) * (x - from[i - 1]) / (from[i] - from[i - 1]);
}
double Battery::rest() const { return between(left, CHARGED, RESTS); }
// The goggle takes its watts whatever the voltage. More than a certain load no battery can give, and there it still has half of its volts
double Battery::volts() const {
  double comes = rest() - (watts > 1 ? toll() : 0), root = comes * comes - 4 * ohms() * watts;
  return root > 0 ? (comes + sqrt(root)) / 2 : comes / 2;
}
double Battery::stays() const { return between(EMPTY + ohms() * watts / EMPTY + (watts > 1 ? toll() : 0), RESTS, CHARGED); }
double Battery::lasts() const {
  double seconds = 0, comes = std::max(0.0, left - stays());
  Battery b = *this;
  for (int i = 0; i < 40; i++) {
    b.left = stays() + comes * (i + 0.5) / 40;
    seconds += comes / 40 * HOURS * 3600 * b.volts() / watts;
  }
  return seconds;
}
void Battery::last(double seconds, double load) {
  std::swap(watts, load);
  double low = stays(), high = 1;
  for (int i = 0; i < 40; i++) {
    left = (low + high) / 2;
    (lasts() < seconds ? low : high) = left;
  }
  std::swap(watts, load);
}

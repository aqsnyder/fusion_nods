// Everything round the microcontroller, on a computer: the port's functions (port/port.h), and behind them a head that moves, light that
// comes and goes, a battery, and models of the parts on the boards. The parts complain when they are treated in a way that their makers
// or the boards don't allow. The FPGA is either a model of its registers and its clockwork (fpga_model.hpp), which is fast, or its real
// code (rtl.cpp). Times are true microseconds; the microcontroller's own clock runs a little fast.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <fstream>
#include <functional>
#include <map>
#include <random>
#include <set>
#include <span>
#include <string>
#include <vector>

extern "C" {
#include "../app/goggle.h"
#include "../drivers/crc.h"
#include "../drivers/fpga.h"
#include "../port/port.h"
}

constexpr double MS = 1e3, SECOND = 1e6, NEVER = 1e18, CLOCK = 148.5, PI = 3.14159265358979;    // CLOCK: the FPGA's, per microsecond

struct World;
extern World *world;

// What went wrong. Every sentence is counted, and the first of each kind is printed with its time
struct Complaints {
  std::map<std::string, int> count;
  void say(double t, const char *form, ...) {
    char text[200];
    va_list a;
    va_start(a, form);
    vsnprintf(text, sizeof text, form, a);
    va_end(a);
    if (!count[text]++) printf("  ! %9.3f s  %s\n", t / SECOND, text);
  }
};

struct Vec { double x = 0, y = 0, z = 0; };
struct Mat {
  double m[3][3] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}};
  Mat operator*(const Mat &b) const {
    Mat r;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) r.m[i][j] = m[i][0] * b.m[0][j] + m[i][1] * b.m[1][j] + m[i][2] * b.m[2][j];
    return r;
  }
  Mat back() const {
    Mat r;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) r.m[i][j] = m[j][i];
    return r;
  }
  Vec operator*(const Vec &v) const {
    return {m[0][0] * v.x + m[0][1] * v.y + m[0][2] * v.z, m[1][0] * v.x + m[1][1] * v.y + m[1][2] * v.z, m[2][0] * v.x + m[2][1] * v.y + m[2][2] * v.z};
  }
};

// Memory that keeps what is in it, for a process that came out of this one, too (updates.hpp)
class Lasting {
  uint8_t *at;
  size_t n;
public:
  explicit Lasting(size_t n);
  Lasting(const Lasting &) = delete;
  ~Lasting();
  uint8_t *begin() const { return at; }
  uint8_t &operator[](size_t i) const { return at[i]; }
  size_t size() const { return n; }
};

// The head: right, down and turned clockwise, as Head and world() in gateware/sim/night.py. Axes: right, down, forward
struct Head {
  std::vector<std::array<float, 3>> path;               // degrees, 2,000 times a second, from a file; or else ...
  double wobble = 1;                                    // ... some wobbling, in degrees per second
  double pitch = 0, from = 0, began = 0, takes = 1;     // flipped up or down: from one angle to another
  void angles(double t, double a[3]) const {
    double s = t / SECOND;
    if (!path.empty()) {
      double at = std::min(std::max(s * 2000, 0.0), path.size() - 1.001);
      size_t i = (size_t)at;
      for (int k = 0; k < 3; k++) a[k] = (path[i][k] + (path[i + 1][k] - path[i][k]) * (at - i)) * PI / 180;
    } else {
      static const double f[3][3] = {{0.4, 1.1, 2.3}, {0.5, 1.3, 2.9}, {0.3, 0.9, 2.1}}, strong[3] = {1, 1, 0.5};
      for (int k = 0; k < 3; k++) {
        a[k] = 0;
        for (int j = 0; j < 3; j++) a[k] += sin(2 * PI * f[k][j] * s + 1.3 * j + k) / (2 * PI * f[k][j]) * 0.82;
        a[k] *= wobble * strong[k] * PI / 180;
      }
    }
    double u = std::min(std::max((t - began) / takes, 0.0), 1.0);
    a[1] -= (from + (pitch - from) * (3 * u * u - 2 * u * u * u)) * PI / 180;           // up is minus
  }
  Mat turned(double t) const {                          // from the head to the world
    double a[3];
    angles(t, a);
    double cy = cos(a[0]), sy = sin(a[0]), cp = cos(a[1]), sp = sin(a[1]), cr = cos(a[2]), sr = sin(a[2]);
    Mat yaw{{{cy, 0, sy}, {0, 1, 0}, {-sy, 0, cy}}}, nod{{{1, 0, 0}, {0, cp, sp}, {0, -sp, cp}}}, roll{{{cr, -sr, 0}, {sr, cr, 0}, {0, 0, 1}}};
    return yaw * nod * roll;
  }
  Vec rate(double t) const {                            // radians per second about its own axes
    const double h = 100;
    Mat d = turned(t - h).back() * turned(t + h);
    double k = 1 / (4 * h / SECOND);
    return {(d.m[2][1] - d.m[1][2]) * k, (d.m[0][2] - d.m[2][0]) * k, (d.m[1][0] - d.m[0][1]) * k};
  }
  Vec up(double t) const { return turned(t).back() * Vec{0, -1, 0}; }
  void flip(double now, double to, double seconds) {
    double u = std::min(std::max((now - began) / takes, 0.0), 1.0);
    from = from + (pitch - from) * (3 * u * u - 2 * u * u * u);
    pitch = to;
    began = now;
    takes = seconds * SECOND;
  }
};

// Something on an I2C bus: gets messages and bytes, and says whether it acknowledges. Or it is asked for bytes
struct I2cDevice {
  int address = 0;
  std::function<bool()> powered = [] { return true; };
  std::function<void(const std::vector<uint8_t> &)> told = [](auto &) {};       // a whole message
  std::function<std::vector<uint8_t>()> asked = [] { return std::vector<uint8_t>(); };          // what it answers. Nothing: it declines
  std::vector<uint8_t> message, answer;
  size_t given = 0;
  bool mine = false, missed = false;                    // missed: it was deaf when somebody spoke to it, so nobody can blame the others
  double began = 0;                                     // the last message on its bus
  bool start(uint8_t byte) {
    message.clear();
    answer.clear();
    given = 0;
    mine = byte >> 1 == address && powered();
    missed |= !mine;
    if (mine && byte & 1) { answer = asked(); mine = !answer.empty(); }
    return mine;
  }
  uint8_t read() { return mine && given < answer.size() && powered() ? answer[given++] : 0xff; }          // whoever lets go of the line says ones
  bool byte(uint8_t b) { if (mine && powered()) message.push_back(b); else { mine = false; missed = true; } return mine; }
  void stop() { if (mine && !message.empty()) told(message); mine = false; }
};

// A low-light camera, as far as its registers and its clocks go, by Sony's data sheet of the IMX585, which hw/sensor-board/README.md links to
struct Camera {
  I2cDevice bus;
  bool on = false, broken = false, deaf = false;        // has power and a clock; sends no picture; doesn't answer
  std::map<int, int> reg;
  double woken = NEVER, slept = -NEVER;                 // when it was let out of its standby, and when it was sent there
  double synced = -NEVER, row = 0, ends = -NEVER;       // its last XVS, a row in us, and when the last row of its last picture is out
  static constexpr int UNSTEADY = 8;                    // so many pictures after its start aren't fit to be seen
  static constexpr int ALL = 0x10, WINDOW = 0x14;       // register 3018: it reads all its pixels, as when it gets power, or those within a frame
  int others = 0;                                       // registers written that drivers/camera.c doesn't name
  struct Shot { int rows = 0, gain = 0; } stage[2], shown;
  int syncs = 0;                                        // since it was woken
  uint32_t taken = 0;                                   // what it says of its newest picture, as TAKEN_LEFT in gateware/regs/status.csv
  std::string name;
  void power(bool now, bool in_order = true) {
    if (now == on) return;
    if (!now && in_order) leaves("its supplies go");
    on = now;
    noted(now ? "on" : "off");
    reg = {{0x3000, 1}, {0x3018, ALL}};
    woken = NEVER;
    slept = synced = ends = -NEVER;
    others = syncs = 0;
    taken = 0;
    bus.missed = false;
    stage[0] = stage[1] = shown = {};
  }
  void told(const std::vector<uint8_t> &m);
  void sync(int clocks, int row, int rows);             // XVS: a picture is read out, and the next exposure begins. And what the FPGA goes by: clocks from one to the next, for a row, and rows
  void leaves(const char *what);                        // something is taken away from it that it still may need
  bool sends() { return on && !broken && !asleep(); }
  void noted(const char *what, int v = 0);
  int get(int r, int bytes) { int v = 0; for (int i = 0; i < bytes; i++) v |= reg[r + i] << 8 * i; return v; }
  int whole() { return get(0x3028, 3); }                // rows in the time of a picture
  bool asleep() { return reg[0x3000] & 1; }
  bool halved() { return reg[0x301b] & 1; }
  bool window() { return reg[0x3018] == WINDOW; }
};

// The thermometer beside a screen, which feels damp as well, by Sensirion's data sheet of the SHT40, which hw/display-board/README.md links to. It has power with
// the screen's 1.8 V, and hears while that one is still in reset
struct Air {
  I2cDevice bus;
  std::string name;
  bool there = true, garbled = false;                   // board D's first layout has none
  double wrong = 0;                                     // degrees: 0.2 by its maker
  double done = -NEVER;                                 // with its measurement: until then it doesn't answer
  bool holds = false;                                   // one that hasn't been fetched
  int measured = 0, fetched = 0;
  void told(const std::vector<uint8_t> &m);
  std::vector<uint8_t> answers(double celsius, double vapour);
};

// A screen with its board: a store of 500 uF, which has to fill while the 5 V rise, a sequencer behind POD_EN, and commands that start, stop and dim it. An
// FPGA that isn't loaded can't start it, because the board holds POD_EN down (its README, "What board A must do"). Whatever the FPGA's line
// says, the board holds the screen in reset until a capacitor behind the last supply is full. This one has the slowest parts that their makers allow.
// After its reset a screen loads its own settings and hears nothing until that is done
struct Screen {
  static constexpr double SUPPLIED = 104 * MS, LET_GO = 149 * MS;                // after POD_EN
  static constexpr double DEAF = 20 * MS;                                       // after its reset
  I2cDevice bus;
  Air air;
  std::string name;
  bool vpod = false, en = false, run = false, started = false, lost = false;    // lost: its 5 V fell for a moment, so its board has shut it down
  double vpod_at = -NEVER, en_at = -NEVER, run_at = -NEVER;
  int level = -1, starts = 0, first = -1, last = -1, pause = -1;                 // the rows it was told to show, and the empty ones after them
  bool up() const;
  bool fed() const;                                     // its supplies stand
  double freed() const { return std::max(run_at, en_at + LET_GO); }
  bool lit() const { return started && up(); }
  void supply(bool on);
  void fails();                                         // its 5 V go by themselves. Then its board shuts it down in order, on its store
  void enable(bool on);
  void release(bool on);
  void told(const std::vector<uint8_t> &m);
  void noted(const char *what, int v = 0);
};

// The thermal core: its serial line, written after flirpy's description of the frames and not after drivers/boson.c, and when its pictures begin.
// FLIR says only about how long it takes from a sync to its first pixel (docs/thermal.md). So this one takes its own time, and never quite the same
struct Core {
  bool power = false, lines = false, dead = false, mute = false;
  bool held = true;                                     // in reset: board A's U19 does that while the FPGA isn't loaded
  double on_at = NEVER;                                 // when it had its supply and wasn't held any more: then it boots
  double freezes = -NEVER, last_flat = 0, line_free = 0;
  std::vector<uint8_t> in;
  std::deque<std::pair<double, uint8_t>> out;
  int sync_mode = 0, flat_mode = 1, flats = 0, switches = 0, table = 0, garbled = 0;
  double celsius = 20, stirred = -NEVER;                // it was told to move its shutter
  double spoken = 0;                                    // when it was spoken to last, whether it hears it or not
  bool stirs() const;                                   // it moves: 2 W more
  double boots = 3 * SECOND, takes = 9300, shakes = 40; // us. The calibration says 8444
  int stumbles = 0, last = 0;                           // one picture in so many comes 1.5 ms late,
  double frozen = 0;                                    // and so much later come those that it repeats while it corrects its flat field
  int rows = 512;                                       // of its pictures: two more with its telemetry on
  bool one_shot = true;                                 // as FLIR's app has to set it. If not, its pictures go by its own clock, even when it has been told to follow
  bool old = false;                                     // its software doesn't know yet how to follow
  double synced = -NEVER, own = NEVER;                  // its last sync; and the next picture by its own clock, which is 30 millionths slow
  std::deque<double> begins;                            // the pictures that belong to the last syncs
  std::mt19937 dice{7};
  bool follows() const { return sync_mode == 2 && one_shot; }
  void sync(double t);
  double next() const { return power ? std::min(own, begins.empty() ? NEVER : begins.front()) : NEVER; }
  bool begins_one();                                    // it is time for that: does a picture come?
  std::vector<double> flat_times;
  void enable(bool on);
  void hold(bool on);
  void afresh();
  bool alive() const;
  bool wants_table() const { return table != (int)floor((celsius + 40) / 30); }
  bool wants_flat() const;
  void put(uint8_t b);
  void frame();
};

// Four P50B, two in series and two side by side, as mechanical/heat/cold.py has worked them out
struct Battery {
  double left = 1, celsius = 20;                        // share of its charge. Some of that always stays in the cells, because the goggle switches itself off before, and in the cold more
  bool plugged = true, gauge = true, told = true;       // whether its gauge has been told which cells it has
  int asked = 0;                                        // the last of the longer questions to the gauge, and when it came
  double asked_at = 0, heard = -NEVER, holds = 0;       // when it was spoken to last; and so long it holds the clock after each byte, in us
  double watts = 0, mean = 0.01;                        // now, and as the gauge averages it
  double greed = 1;                                     // 1.145 for a goggle that takes the most that docs/power.md allows
  double white = 0;                                     // of the picture on the screens: 1 is all white
  static constexpr double LIMIT = 2.05, CUTS = 5.04;    // board E's switch: amperes, and volts below which it lets nothing through, both by its tolerances
  static constexpr double HOURS = 10, WAY = 0.23, EMPTY = 5.4;          // ampere-hours; ohm from the cells to the goggle; volts at which that switches itself off
  double ohms() const { return WAY + 0.02 * exp2((23 - celsius) / 13); }
  double toll() const { return 0.4 * exp2((-40 - celsius) / 7); }       // volts that any load costs in the frost, however small it is
  double rest() const;                                  // volts without a load
  double volts() const;                                 // at the goggle
  double inside() const { return volts() + WAY * watts / volts(); }     // at board E
  double stays() const;                                 // share of its charge that this load doesn't get out in this cold
  double share() const { return std::max(0.0, (left - stays()) / (1 - stays())); }      // of what does come out
  double charge() const { return std::max(0.0, left - stays()) * HOURS; }               // ampere-hours of that
  double lasts() const;                                 // seconds, if nothing changes
  void last(double seconds, double load);               // another one, that lasts so long with so many watts
};

// The FPGA, or its big design, either way
struct Chip {
  virtual ~Chip() = default;
  virtual void begin(enum port_pace pace) = 0;
  virtual uint32_t word(uint32_t out) = 0;
  virtual void end() = 0;
  virtual double next() = 0;                            // when something happens by itself
  virtual void to(double t) = 0;                        // let it happen
  virtual void power(bool on) = 0;
  virtual bool configured() = 0;
  virtual bool runs() { return configured(); }          // with the big design
  virtual void lose() {}                                // its configuration
  virtual double lamp(int l) = 0;                       // share of the time that it lets a light shine
  virtual bool dark(int e) = 0;                         // nothing is drawn on this screen
  virtual void serial(uint8_t b) = 0;                   // from the microcontroller to the thermal core
  virtual void heat(int rows) = 0;                      // the thermal core's first pixel comes, and so many rows
};

// The way out of the firmware when nothing goes on after it: the chip begins anew, with the loader or a program; the plug is pulled; the test has seen enough
struct Restart { int place; };
struct Cut {};
struct Enough {};
struct Adapter;

struct World {
  double t = 0;
  double fast = 1.006;                                  // the microcontroller's clock against the true time
  static constexpr double SLOWEST = 0.971, FASTEST = 1.021;                     // at -40 and at 125 degrees, with the worst chip
  double slept = 0, cost = 25;                          // us in deep sleep, when its clock stands still; us of work for each turn of its loop
  Complaints complaints;
  bool mute = false;                                    // what the program says isn't printed
  std::mt19937 random{1};
  double noise() { return std::normal_distribution<double>{}(random); }

  Head head;
  double light[2] = {5, 5};                             // of the scene for each eye: electrons in four pixels in the longest exposure of one picture
  double air = 20, board = 20, pods = 20, led = 20;     // degrees
  double vapour = 0.05;                                 // hPa of water in the pods' air. Behind a fresh bag of drying agent there is next to none; a living room has 13
  double sun = 0;                                       // 1: as strong as it gets, on the whole goggle, and no wind
  bool keys[3] = {};
  bool on_usb = false;
  double socket = 0;                                    // volts at the USB-C socket
  double rail = 3.398;                                  // and of the chip's own supply: 3.36 to 3.44 on board A, by the tolerances in hw/main-board/README.md
  double volts(enum port_volts what);                   // as they are, and not as the chip measures them
  bool bought = false;                                  // the bench: a bought board, whose crystal hangs on PF0 and PF1, and an FPGA that already holds its design

  bool pin[PORT_OUTS] = {};
  bool fpga_may() const { return good() && pin[CRESET_N]; }
  double pin_at[PORT_OUTS] = {};
  bool supply_broken = false;
  bool good() const { return pin[PWR_EN] && !supply_broken && t - pin_at[PWR_EN] > 12 * MS; }
  double good_at = NEVER;                               // since then, on the millisecond

  Camera camera[2];
  Screen screen[2];
  Core core;
  Battery battery;
  Adapter *adapter = nullptr;                           // in the battery's place
  double adapter_volts = 4.7;                           // USB's 5 V, less a diode
  double steady_from = -NEVER;                          // until then the battery's voltage is still on its way up, because its plug bounces
  Chip *chip = nullptr, *design = nullptr;              // the FPGA (titanium.hpp), and what it does once it has loaded all of itself
  float level[2] = {};                                  // current of the lights, as they are told
  float level_was[2] = {};                              // that settles in 2.5 ms (hw/ui-board/README.md), and nobody knows how: until then it counts as the higher one
  double level_at[2] = {-NEVER, -NEVER};
  double glow(int l) { return t - level_at[l] < 2.5 * MS ? std::max(level_was[l], level[l]) : level[l]; }
  double beats();                                       // watts that both take at this moment beyond their mean: dimmed far down, they are switched on and off 25 times a picture
  double lamp_watts() { return pin[ILLUM_ARM] && good() ? 2.8 * glow(0) * chip->lamp(0) + 1.4 * glow(1) * chip->lamp(1) : 0; }

  // The chip's own flash, 2 x 256 KB
  struct Area { size_t at, pages; };
  static constexpr Area AREAS[PORT_AREAS] = {{0x7f000, 2}, {0x4000, 60}, {0x22000, 60}, {0x40000, 63}, {0x5f800, 63}};       // as enum port_area
  Lasting flash{0x80000};
  std::span<uint8_t> keep{&flash[AREAS[AREA_KEEP].at], PORT_KEEP_PAGES * PORT_PAGE};
  std::set<size_t> torn;                                // pieces of eight bytes that were being written when the supply went
  double flash_busy = -NEVER, erasing = 22 * MS;
  int erases = 0, writes = 0;
  int place = 0;                                        // where the program that runs came from
  void erase(size_t at);                                // the page there
  void write(size_t at, const uint8_t eight[8]);

  // The plug is pulled in the middle of one of the deeds. A deed is a page or a block erased, or a piece written, in this flash or, from OTHER on, in
  // the FPGA's. `changed` of the bits that it was to change have changed by then
  static constexpr size_t OTHER = 1 << 24;
  std::vector<size_t> deeds;                            // where
  size_t cut_at = ~(size_t)0;
  double changed = 0.5;
  bool last_deed(size_t at) { deeds.push_back(at); return deeds.size() - 1 == cut_at; }
  uint8_t half_done(uint8_t was, uint8_t to) {
    for (int i = 0; i < 8; i++) if ((was ^ to) >> i & 1 && random() < changed * 4294967296.0) was ^= (uint8_t)(1 << i);
    return was;
  }
  [[noreturn]] void pull() { throw Cut{}; }

  void stopped() { blocks = false; bus = BUS_IDLE; bus_done = NEVER; bus_to = nullptr; }             // no program runs any more, so nobody waits for the bus
  bool blocks = false;                                  // the loader runs: it waits in loops of its own, so time goes on whenever it says that it is alive
  bool by_loader = false;                               // the same with the finished program, where time goes on by itself: the loader has switched the supplies on
  bool core_failed = false;                             // when the FPGA was last seen to run
  double pulled_from = 0, pulled = 0;                   // since then it has pulled at the lines of a thermal core without supply; the longest that this has lasted
  std::function<bool()> enough = [] { return false; };

  std::function<void()> each_ms = [] {};                // what a test does on the side
  FILE *notes = nullptr;                                // everything that moved, to compare the FPGA's model with its real code
  void note(const char *form, ...);
  double next_ms = MS;
  double longest = 0, polled = 0;                       // between two turns of the loop

  World();
  virtual ~World() = default;
  double next();                                        // when something happens by itself
  void advance(double us);
  virtual void to(double when);                         // the goggle runs until then
  void run(double seconds) { to(t + seconds * SECOND); }
  void press(int which, double seconds);                // bits 0 to 2: front, rear, lower
  void slow_things();
  bool drawing(int e) { return screen[e].lit() && !chip->dark(e); }

  // The motion sensor
  struct Imu {
    uint8_t reg[128] = {};
    double next = NEVER, period = 0;
    double zero[3] = {0.7, -0.5, 0.4}, scale = 1.002, late = 1500, loud = 1;    // degrees per second that it shows at rest, chip's axes; us
    // What its maker warns of: its thermometer may be 15 degrees off, for good. For 10 ms after its supply came it takes no orders. And its gyroscope needs 70 ms
    // and six samples to settle, and calls meanwhile
    double thermometer = 13, boots = 0, settles = 0;
    static constexpr double SETTLES = 70 * MS + 6 * SECOND / 960;
    bool dead = false;
    uint8_t out[14] = {};
    int asked = -1;                                     // the first byte of a message, and then the register that is next
    uint8_t exchange(bool first, uint8_t byte);         // one byte each way
    void sample();
    void supplied();                                    // its supply comes up, with the microcontroller's
  } imu;
  double chips = 0;                                     // degrees by which it lies warmer than the housing, on the main board
  bool busy = false, imu_waits = false, irq_waits = false;                      // the main loop holds the motion sensor's line; interrupts wait
  uint32_t imu_when = 0, irq_when = 0;
  virtual void interrupts();
  double wraps = 5 * SECOND;                            // then its clock begins anew: it counts microseconds in 32 bits
  uint32_t clock(double at) const { return (uint32_t)(int64_t)((at - slept) * fast + 4294967296.0 - wraps); }
  uint32_t clock() const { return clock(t); }

  // The battery gauge's bus
  enum port_bus bus = BUS_IDLE;
  double bus_done = NEVER, bus_byte = 90;               // us that a byte takes
  bool bus_fails = false;
  std::vector<uint8_t> bus_answer;
  uint8_t *bus_to = nullptr;
  bool bus_hears(uint8_t device);
  std::vector<uint8_t> bus_says(uint8_t device, const std::vector<uint8_t> &out, size_t n);         // to a message, and then n bytes
  std::deque<uint8_t> heard;                            // from the thermal core
};

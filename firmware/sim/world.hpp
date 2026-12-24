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
#include <string>
#include <vector>

extern "C" {
#include "../app/goggle.h"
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

// Something on an I2C bus: gets messages and bytes, and says whether it acknowledges
struct I2cDevice {
  int address = 0;
  std::function<bool()> powered = [] { return true; };
  std::function<void(const std::vector<uint8_t> &)> told = [](auto &) {};       // a whole message
  std::vector<uint8_t> message;
  bool mine = false, missed = false;                    // missed: it was deaf when somebody spoke to it, so nobody can blame the others
  bool start(uint8_t byte) { message.clear(); mine = powered() && byte >> 1 == address; missed |= !mine; return mine; }
  bool byte(uint8_t b) { if (mine && powered()) message.push_back(b); else { mine = false; missed = true; } return mine; }
  void stop() { if (mine && !message.empty()) told(message); mine = false; }
};

// A low-light camera, as far as its registers and its clocks go
struct Camera {
  I2cDevice bus;
  bool on = false, broken = false, deaf = false;        // has power and a clock; sends no picture; doesn't answer
  std::map<int, int> reg;
  double woken = NEVER;
  int others = 0;                                       // registers written that drivers/camera.c doesn't name
  struct Shot { int rows = 0, gain = 0; } stage[2], shown;
  int syncs = 0;
  std::string name;
  void power(bool now) {
    if (now == on) return;
    on = now;
    noted(now ? "on" : "off");
    reg = {{0x3000, 1}};
    woken = NEVER;
    others = syncs = 0;
    bus.missed = false;
    stage[0] = stage[1] = shown = {};
  }
  void told(const std::vector<uint8_t> &m);
  void sync();                                          // XVS: a picture is read out, and the next exposure begins
  void noted(const char *what, int v = 0);
  int get(int r, int bytes) { int v = 0; for (int i = 0; i < bytes; i++) v |= reg[r + i] << 8 * i; return v; }
  bool asleep() { return reg[0x3000] & 1; }
  bool halved() { return reg[0x301b] & 1; }
};

// A screen with its board: a store of 440 uF behind the 5 V, a sequencer behind POD_EN, and commands that start, stop and dim it
struct Screen {
  I2cDevice bus;
  std::string name;
  bool vpod = false, en = false, run = false, started = false, lost = false;    // lost: its 5 V fell for a moment, so its board has shut it down
  double vpod_at = -NEVER, en_at = -NEVER, run_at = -NEVER;
  int level = -1, starts = 0;
  bool up() const;
  bool lit() const { return started && up(); }
  void supply(bool on);
  void enable(bool on);
  void release(bool on);
  void told(const std::vector<uint8_t> &m);
  void noted(const char *what, int v = 0);
};

// The thermal core's serial line. Written after flirpy's description of the frames, and not after drivers/boson.c
struct Core {
  bool power = false, lines = false, dead = false, mute = false;
  double on_at = NEVER, freezes = -NEVER, last_flat = 0, line_free = 0;
  std::vector<uint8_t> in;
  std::deque<std::pair<double, uint8_t>> out;
  int sync_mode = 0, flat_mode = 1, flats = 0, switches = 0, table = 0, garbled = 0;
  double celsius = 20;
  std::vector<double> flat_times;
  void enable(bool on);
  bool alive() const;
  bool wants_table() const { return table != (int)floor((celsius + 40) / 30); }
  bool wants_flat() const;
  void put(uint8_t b);
  void frame();
};

struct Battery {
  double full = 65 * 3600, energy = full, celsius = 20;                 // joules that can be used
  bool plugged = true, gauge = true;
  double watts = 0, mean = 0.01;                        // now, and as the gauge averages it
  double share() const { return std::max(0.0, energy / full); }
  double rest(double share) const;                      // volts without a load
  double volts() const { return rest(share()) - watts / rest(share()) * 0.06; }
  double charge() const;                                // ampere-hours that are left
};

// The FPGA, either way
struct Chip {
  virtual ~Chip() = default;
  virtual void begin(bool reads) = 0;
  virtual uint32_t word(uint32_t out) = 0;
  virtual void end() = 0;
  virtual double next() = 0;                            // when something happens by itself
  virtual void to(double t) = 0;                        // let it happen
  virtual void power(bool on) = 0;
  virtual bool configured() = 0;
  virtual double lamp(int l) = 0;                       // share of the time that it lets a light shine
  virtual bool dark(int e) = 0;                         // nothing is drawn on this screen
  virtual void serial(uint8_t b) = 0;                   // from the microcontroller to the thermal core
};

struct World {
  double t = 0;
  double fast = 1.006;                                  // the microcontroller's clock against the true time
  static constexpr double SLOWEST = 0.971, FASTEST = 1.021;                     // at -40 and at 125 degrees, with the worst chip
  double slept = 0, cost = 25;                          // us in deep sleep, when its clock stands still; us of work for each turn of its loop
  Complaints complaints;
  std::mt19937 random{1};
  double noise() { return std::normal_distribution<double>{}(random); }

  Head head;
  double light[2] = {5, 5};                             // of the scene for each eye: electrons in four pixels in the longest exposure of one picture
  double air = 20, board = 20, pods = 20, led = 20;     // degrees
  bool keys[3] = {};
  bool on_usb = false;

  bool pin[PORT_OUTS] = {};
  bool fpga_may() const { return good() && pin[CRESET_N]; }
  double pin_at[PORT_OUTS] = {};
  bool supply_broken = false;
  bool good() const { return pin[PWR_EN] && !supply_broken && t - pin_at[PWR_EN] > 12 * MS; }

  Camera camera[2];
  Screen screen[2];
  Core core;
  Battery battery;
  Chip *chip = nullptr;
  float level[2] = {};                                  // current of the lights
  double lamp_watts() { return pin[ILLUM_ARM] && good() ? 2.8 * level[0] * chip->lamp(0) + 1.4 * level[1] * chip->lamp(1) : 0; }

  std::vector<uint32_t> calibration;
  std::vector<uint8_t> keep = std::vector<uint8_t>(PORT_KEEP_PAGES * PORT_PAGE, 0xff);
  double flash_busy = -NEVER, erasing = 22 * MS;
  int erases = 0, writes = 0;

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
    bool dead = false;
    uint8_t out[14] = {};
    int asked = -1;                                     // the first byte of a message, and then the register that is next
    uint8_t exchange(bool first, uint8_t byte);         // one byte each way
    void sample();
  } imu;
  bool busy = false, imu_waits = false, irq_waits = false;                      // the main loop holds the motion sensor's line; interrupts wait
  uint32_t imu_when = 0, irq_when = 0;
  virtual void interrupts();
  double wraps = 5 * SECOND;                            // then its clock begins anew: it counts microseconds in 32 bits
  uint32_t clock(double at) const { return (uint32_t)(int64_t)((at - slept) * fast + 4294967296.0 - wraps); }
  uint32_t clock() const { return clock(t); }

  // The battery gauge's bus
  enum port_bus bus = BUS_IDLE;
  double bus_done = NEVER;
  std::vector<uint8_t> bus_answer;
  uint8_t *bus_to = nullptr;
  std::vector<uint8_t> gauge(uint8_t device, uint8_t command, size_t bytes);    // what it answers, or nothing
  std::deque<uint8_t> heard;                            // from the thermal core
};

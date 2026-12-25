// Plays the microcontroller, which writes and reads over SPI as fast as it may, and everything that hangs on the slow lines: cameras and
// screens on their I2C, the thermal core, the lights. It watches the FPGA's pins all the time.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

#include "Vtop.h"
#include "verilated.h"

static Vtop *top;
static int64_t t = 0;
static int bad = 0;

// A device on an I2C bus with registers behind a register address of one or two bytes
struct Device {
  int address, wide;
  std::vector<uint8_t> reg = std::vector<uint8_t>(65536);
  bool on = false, slow = false, stuck = false;         // has power; holds the clock down after every byte; holds it down for ever
  bool talks = false;                                   // between a start and a stop
  int64_t began = -1;                                   // the last start
  bool scl_low = false, sda_low = false, was_scl = true, was_sda = true, read = false, more = false;
  enum { IDLE, GET, GIVE } state = IDLE;
  int bit = 0, n = 0, hold = 0;
  uint8_t byte = 0;
  uint16_t at = 0;
  Device(int address, int wide) : address(address), wide(wide) {}
  bool take() {                                         // a byte has come: is it for us?
    if (n == 0) { read = byte & 1; return byte >> 1 == address; }
    if (n == 1) at = 0;
    if (n <= wide) at = at << 8 | byte; else reg[at++] = byte;
    return true;
  }
  void see(bool scl, bool sda) {
    if (hold && --hold == 0) scl_low = false;
    if (scl && was_scl && was_sda != sda) { talks = !sda; if (talks) began = t; }
    if (!on) { state = IDLE; scl_low = sda_low = false; }
    else if (stuck) scl_low = true;
    else if (scl && was_scl && was_sda && !sda) { state = GET; bit = n = 0; sda_low = false; }
    else if (scl && was_scl && !was_sda && sda) { state = IDLE; sda_low = false; }
    else if (state != IDLE && scl && !was_scl) {
      if (state == GET && bit < 8) byte = byte << 1 | sda;
      if (state == GIVE && bit == 8) more = !sda;
      bit++;
    } else if (state != IDLE && !scl && was_scl) {
      if (bit == 8) {
        sda_low = state == GET && take();
        if (state == GET && !sda_low) state = IDLE;
        if (slow) { hold = 900; scl_low = true; }
      } else if (bit == 9) {
        bit = 0;
        sda_low = false;
        if (state == GET && n++ == 0 && read) { state = GIVE; byte = reg[at++]; }
        else if (state == GIVE) { if (more) byte = reg[at++]; else state = IDLE; }
      }
      if (state == GIVE && bit < 8) sda_low = !(byte >> (7 - bit) & 1);
    }
    was_scl = scl;
    was_sda = sda;
  }
};
static Device device[4] = {{0x1a, 2}, {0x1a, 2}, {0x2c, 1}, {0x2c, 1}};         // cameras left and right, screens left and right; the screens' address is made up

struct Line {
  int64_t high = 0, falls = 0, rises = 0, last_fall = -1, last_rise = -1, low_for = 0, high_for = 0, period = 0;
  bool was = false;
  void see(bool v) {
    if (v) high++;
    if (v && !was) { rises++; if (last_fall >= 0) low_for = t - last_fall; if (last_rise >= 0) period = t - last_rise; last_rise = t; }
    if (!v && was) { falls++; if (last_rise >= 0) high_for = t - last_rise; last_fall = t; }
    was = v;
  }
};
enum { XVS, XHS = 2, EN = 4, XCLR = 6, INCK = 8, SCL = 10, CORE = 14, FLOOD, SPOT, IRQ, LINES };     // by eye or bus where there are several
static Line line[LINES];
static int64_t up[4][2];                                // how long each bus's lines have been let go: they rise slowly
static int64_t above = 0;                               // clocks in which a line of a camera stood high while it had no power
static int64_t spoken = 0;                              // and in which it was spoken to between the 3rd and the 5th row after its sync, which Sony forbids
static int rows[2];                                     // falls of XHS since XVS fell
static int64_t after[2];                                // clocks from the fall of XVS to the first of them

static void clocks(int64_t n) {
  while (n--) {
    int scl = 0, sda = 0;
    for (int b = 0; b < 4; b++) {
      Device &d = device[b];
      d.on = b < 2 ? (top->cam_xclr >> b & 1) : (top->pod_en >> (b - 2) & 1);
      bool pulled = b >= 2 || (top->cam_en >> b & 1);                           // a camera's pull-ups hang on its own supply
      up[b][0] = !pulled || (top->scl_low >> b & 1) || d.scl_low ? 0 : up[b][0] + 1;
      up[b][1] = !pulled || (top->sda_low >> b & 1) || d.sda_low ? 0 : up[b][1] + 1;
      d.see(up[b][0] > 25, up[b][1] > 25);
      scl |= (up[b][0] > 25) << b;
      sda |= (up[b][1] > 25) << b;
    }
    top->scl = scl;
    top->sda = sda;
    top->clk = 1; top->eval();
    top->clk = 0; top->eval();
    t++;
    for (int e = 0; e < 2; e++) {
      const int64_t vs = line[XVS + e].falls, hs = line[XHS + e].falls;
      const bool v[] = {bool(top->cam_xvs >> e & 1), bool(top->cam_xhs >> e & 1), bool(top->cam_en >> e & 1), bool(top->cam_xclr >> e & 1), bool(top->cam_inck >> e & 1)};
      for (int i = 0; i < 5; i++) line[2 * i + e].see(v[i]);
      above += !v[2] && (v[0] || v[1] || v[3] || v[4] || (top->scl_low >> e & 1) || (top->sda_low >> e & 1));
      rows[e] = line[XVS + e].falls != vs ? 0 : rows[e] + int(line[XHS + e].falls - hs);
      if (rows[e] == 1 && line[XHS + e].falls != hs) after[e] = t - line[XVS + e].last_fall;
      spoken += line[XVS + e].falls && rows[e] >= 3 && rows[e] <= 5 && device[e].talks && !device[e].stuck;
    }
    for (int b = 0; b < 4; b++) line[SCL + b].see(scl >> b & 1);
    line[CORE].see(top->core_sync);
    line[FLOOD].see(top->flood);
    line[SPOT].see(top->spot);
    line[IRQ].see(top->irq);
  }
}
static void forget() { for (auto &l : line) l = Line(); }

static uint32_t word(uint32_t out) {                    // SPI mode 0, three clocks to each half of a bit
  uint32_t in = 0;
  for (int i = 31; i >= 0; i--) {
    top->mosi = out >> i & 1;
    clocks(3);
    top->sck = 1;
    in = in << 1 | top->miso;
    clocks(3);
    top->sck = 0;
  }
  return in;
}
static void put(uint32_t a, const std::vector<uint32_t> &d) {
  top->cs_n = 0; clocks(6);
  word(a);
  for (uint32_t v : d) word(v);
  clocks(6); top->cs_n = 1; clocks(12);
}
static uint32_t get(uint32_t a) {
  top->cs_n = 0; clocks(6);
  word(1u << 31 | a);
  uint32_t d = word(0);
  clocks(6); top->cs_n = 1; clocks(12);
  return d;
}

static void is(const char *what, int64_t got, int64_t want, int64_t give = 0) {
  bool ok = got >= want - give && got <= want + give;
  printf("%s %s: %lld", ok ? "ok " : "BAD", what, (long long)got);
  if (!ok) { printf(", should be %lld", (long long)want); bad++; }
  printf("\n");
}

enum { CTRL = 0x00, FRAME = 0x01, HEAT_AT = 0x03, LINE_SWITCHES = 0x26, CAM_WAIT = 0x27, IRQ_AT = 0x28, I2C = 0x90000 };
enum { START = 1 << 11, STOP = 1 << 10, READ = 1 << 9, LAST = 1 << 8, LEFT = 1 << 12, RIGHT = 2 << 12, LEFT_SCREEN = 4 << 12, RIGHT_SCREEN = 8 << 12 };
static int64_t message(const std::vector<uint32_t> &w) {                        // clocks until the queue is empty
  int64_t from = t;
  put(I2C, w);
  while (get(8) & 1023) {}
  return t - from;
}

int main() {
  Verilated::randSeed(3);                               // for what the memory blocks hold at first (rtl/common/ram.sv)
  top = new Vtop;
  top->cs_n = 1;
  top->uart_rx = top->core_sout = 1;
  top->rst = 1; clocks(10);
  top->rst = 0; clocks(10);
  is("name", get(3), 0x464e4f44);

  const int WAIT = 20000, F = 66000, IRQ_ROWS = 25;     // a short frame of 60 camera rows, and 0.13 ms instead of 110
  put(FRAME, {F, 100, 5000, 700, 900});                 // frame, cameras, core, screens, in one go
  put(CAM_WAIT, {WAIT, F + 100 - IRQ_ROWS * 1100, 1100, 275, 1100});           // and when the interrupt comes, pulses of the lights, flood, spot
  put(CTRL, {0x31});                                    // sync for both cameras, but they are still off, and the core too
  forget();
  clocks(3 * F);
  for (int i = 0; i < SCL; i++) is("off, clocks high", line[i].high, 0);
  is("core off: its sync, clocks high", line[CORE].high, 0);
  is("core off: its lines driven", top->core_on | top->core_reset, 0);
  is("core off: serial line rests", top->uart_tx, 1);
  is("flood light on, clocks in three frames", line[FLOOD].high, 3 * F / 4, 2);
  is("a pulse every", line[FLOOD].period, 1100);
  is("spot light always on", line[SPOT].falls, 0);
  is("interrupt every", line[IRQ].period, F);
  is("interrupt high for", line[IRQ].high_for, 256);

  // The left camera comes up in its order, whatever is asked of it meanwhile
  forget();
  put(LINE_SWITCHES, {0x01});
  put(I2C, {LEFT | START | 0x34, LEFT | 0x30, LEFT | STOP});
  clocks(WAIT + 10000 + 3 * F);
  is("camera out of reset after its supplies", line[XCLR].last_rise - line[EN].last_rise, WAIT, 3);
  is("camera's clock starts after that", line[INCK].rises > 0, 1);
  is("camera's clock, every", line[INCK].period, 4);
  is("left XVS every", line[XVS].period, F);
  is("left XVS low for", line[XVS].low_for, 256);
  is("left XHS every", line[XHS].period, 1100);
  is("left XHS low for", line[XHS].low_for, 64);
  is("left XHS falls after XVS, by", after[0], 5);
  is("right camera still off, clocks high", line[EN + 1].high + line[XCLR + 1].high + line[INCK + 1].high + line[XVS + 1].high + line[XHS + 1].high, 0);
  is("bytes refused while it was off", get(10) & 255, 3);
  put(LINE_SWITCHES, {0x03});
  clocks(WAIT + 10000);
  is("both cameras ready", get(8) >> 16, 3);

  // A message for a camera that begins shortly before the interrupt goes through before the sync. One that comes after it waits until the
  // camera has taken over its registers. Nobody else waits
  const std::vector<uint32_t> six{LEFT | RIGHT | START | 0x34, LEFT | RIGHT | 0x30, LEFT | RIGHT | 0x50, LEFT | RIGHT | 0, LEFT | RIGHT | 0, LEFT | RIGHT | STOP};
  auto until = [](int64_t clock) { const int64_t falls = line[XVS].falls; while (line[XVS].falls == falls) clocks(1); clocks(clock); };
  until(F - IRQ_ROWS * 1100 - 4000);
  put(I2C, six);
  clocks(8000);
  is("message before the interrupt has begun", device[0].talks && device[1].talks, 1);
  until(F - IRQ_ROWS * 1100 + 400);
  put(I2C, six);
  clocks(4000);
  is("the one after it waits", get(8) & 1023, 6);
  until(20000);
  is("and begins so many rows after the sync", (device[0].began - line[XVS].last_fall) / 1100, 8);
  message({LEFT_SCREEN | START | STOP | 0x58});
  is("clocks in which a camera was spoken to when it may not be", spoken, 0);

  // One message for both, and back
  until(9 * 1100);
  int64_t took = message({LEFT | RIGHT | START | 0x34, LEFT | RIGHT | 0x30, LEFT | RIGHT | 0x50, LEFT | RIGHT | 0x12, LEFT | RIGHT | 0x34, LEFT | RIGHT | STOP | 0x56});
  is("clocks for a message of six bytes", took, 6 * 9 * 442, 4000);
  is("I2C clock, every", line[SCL].period, 442, 4);
  for (int b = 0; b < 2; b++) is("exposure in the camera", device[b].reg[0x3050] << 16 | device[b].reg[0x3051] << 8 | device[b].reg[0x3052], 0x123456);
  is("bytes refused", get(10) & 0xffff, 3);
  device[1].reg[0x3008] = 0xa7;
  device[1].reg[0x3009] = 0x5c;
  message({RIGHT | START | 0x34, RIGHT | 0x30, RIGHT | 0x08, RIGHT | START | 0x35, RIGHT | READ, RIGHT | READ | LAST | STOP});
  is("read from the right camera", get(9) & 0xffff, 0xa75c);
  device[1].slow = true;
  message({RIGHT | START | 0x34, RIGHT | 0x30, RIGHT | 0x08, RIGHT | START | 0x35, RIGHT | READ, RIGHT | READ | LAST | STOP});
  is("the same from one that holds the clock down", get(9), 0xa75ca75c);
  device[1].slow = false;
  message({LEFT | START | 0x36, LEFT | STOP});
  is("nobody has this address", get(10) & 0xffff, 5);
  device[0].stuck = true;
  took = message({LEFT | START | STOP | 0x34});
  device[0].stuck = false;
  is("a clock held down for ever doesn't stop the queue", took < 13 * 70000, 1);

  // Screens
  message({LEFT_SCREEN | START | 0x58, LEFT_SCREEN | 0x10, LEFT_SCREEN | STOP | 0x77});
  is("screens off: bytes refused", get(10) >> 16, 4);
  put(LINE_SWITCHES, {0x33 | 1 << 2});                  // supplies of the left one, both let out of their reset
  is("supplies of the left screen", top->pod_en, 1);
  is("no reset let go without supplies", top->pod_rst_n, 1);
  message({LEFT_SCREEN | START | 0x58, LEFT_SCREEN | 0x10, LEFT_SCREEN | STOP | 0x77});
  is("register in the left screen", device[2].reg[0x10], 0x77);
  is("bytes refused", get(10) >> 16, 4);

  // Thermal core
  put(LINE_SWITCHES, {0x43});
  clocks(4);
  is("core off: reset isn't touched", top->core_reset, 0);
  put(CTRL, {0x71});
  is("core on: its lines driven, reset pulled", top->core_on << 1 | top->core_reset, 3);
  put(LINE_SWITCHES, {0x03});
  is("reset let go", top->core_reset, 0);
  int wrong = 0;
  for (int i = 0; i < 40; i++) {
    top->uart_rx = i >> 1 & 1;
    top->core_sout = i >> 2 & 1;
    clocks(4);
    wrong += top->core_sin != (i >> 1 & 1) || top->uart_tx != (i >> 2 & 1);
  }
  is("serial line to and from the core, wrong", wrong, 0);
  forget();
  clocks(4 * F);
  is("core's sync high for", line[CORE].high_for, 256);
  is("core's sync every", line[CORE].period, F);
  auto moved = [&](const char *what, int64_t wait, int from, int to) {          // so long after a sync its place is changed. The next one comes where it was, the others there
    int64_t period[3], n = line[CORE].rises;
    while (line[CORE].rises == n) clocks(1);
    clocks(wait);
    put(HEAT_AT, {uint32_t(to)});
    for (int64_t &p : period) {
      for (n = line[CORE].rises; line[CORE].rises == n;) clocks(1);
      p = line[CORE].period;
    }
    printf("   %s: %lld, %lld, %lld\n", what, (long long)period[0], (long long)period[1], (long long)period[2]);
    is("  off by", std::abs(period[0] - F) + std::abs(period[1] - (F + (to - from + F * 3 / 2) % F - F / 2)) + std::abs(period[2] - F), 0);
  };
  moved("core's sync moved ahead, between the new place and the old one", F - 1400, 5000, 3000);
  moved("moved back just after a sync, before the new place", 300, 3000, 6000);
  moved("moved ahead over the frame's beginning", 9000, 6000, F - 1000);
  moved("moved back over it", 300, F - 1000, 2000);
  is("core's sync high for", line[CORE].high_for, 256);
  is("both cameras begin together", line[XVS].last_fall - line[XVS + 1].last_fall, 0);
  uint32_t a = get(0);
  clocks(2 * F);
  uint32_t b = get(0);
  is("frames counted", b - a >= 2 && b - a <= 3, 1);
  is("core alive", get(2), 0);

  // Off, and at once on again
  forget();
  put(LINE_SWITCHES, {0x01});
  int64_t off = line[EN + 1].last_fall;
  is("right camera: all lines fall with its supplies", line[XCLR + 1].last_fall - off, 0);
  put(LINE_SWITCHES, {0x03});
  clocks(2 * WAIT);
  is("it stays off for", line[EN + 1].last_rise - off, WAIT, 3);
  is("clocks with a line above a camera's supply", above, 0);
  is("clocks in which a camera was spoken to when it may not be", spoken, 0);
  top->rst = 1; clocks(3);
  is("reset: all off", top->cam_en | top->cam_xclr | top->cam_inck | top->cam_xvs | top->cam_xhs | top->pod_en | top->pod_rst_n | top->core_on | top->core_sync
     | top->core_reset | top->scl_low | top->sda_low | top->flood | top->spot, 0);
  delete top;
  return bad != 0;
}

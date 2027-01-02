# Firmware

The program of the STM32G474 on board A (D-45), or of its twin on the same pads, the STM32G473 (D-88): everything that is not a pixel. It is plain C for the bare chip, without the chip maker's library or an operating system (D-86), and it
runs on a computer too, against a simulated goggle. The finished program runs there as well, on a simulated chip. **No real chip has run it yet.** What the wearer gets from
it, how an update goes in, and what came out of the simulation: [docs/firmware.md](../docs/firmware.md).

## What it does

| Function | Detail |
|---|---|
| Start and stop | Supplies, FPGA, tables, cameras, screens, thermal core, each when the one before is ready, and back in reverse. A part that fails is switched off and tried again, later each time |
| FPGA | It loads a small first design from its own flash, and then the big one that it is told to (D-90). Then registers and tables over SPI, listed in [`include/fpga_regs.h`](include/fpga_regs.h): *24,402 words* at every start by night, *47 ms*. The I2C lines, supplies and resets of cameras and screens run through it too |
| Low-light sensors | IMX585 register setup over I2C, both cameras at once. They fall asleep before their signals or supplies go, as Sony asks (D-99). Exposure and gain from the FPGA's light meter, 2 x 2 pixels at night (D-76), longer exposures while the head holds still (D-82) |
| Motion sensor | 960 readings a second over SPI. The noise reduction needs them for every picture: how far has each part of it moved? They also tell when the goggle is flipped up |
| Screens | Start-up and brightness over I2C, turned by 180 degrees; both supplies in turn. The screen boards keep the order of the supplies themselves (D-50). On the same two wires sits a thermometer beside each screen that feels damp too (D-144, [`drivers/air.c`](drivers/air.c)). Every second one of them is asked, while there is nothing to say to the screens. Three lost answers in a row, and it counts as silent |
| Thermal core | FLIR's serial commands: outer sync, flat field, the table for its temperature. Its output format is set [once, with FLIR's own app](../docs/thermal.md#what-has-to-be-set-once), over the USB-C socket. That leads to the core while the goggle runs and 4.4 to 5.1 V stand there |
| Wearer | Three buttons, the line with the signs, five ways to show heat, near setting, trim, brightness (D-84) |
| Infrared lights | Current and pulses for each, dimmed by the thermistor beside the flood light, and on a nearly empty battery by what the pack can still give: its limiter's current (`battery_spare()`) and its voltage (`battery_slack()`) |
| Battery | The pack's gauge over I2C, its voltage if the gauge is silent, warning at 30 minutes, orderly stop at 5.4 V (D-150) |
| Sleep | What isn't shown sleeps (D-151): `saves()` in `app/goggle.c` decides, `cameras_rest()` and `core_rest()` do it. Whatever asks whether a part works takes a sleeping one for a good one |
| Settings | Kept in two pages of the flash, written a few seconds after a change. A battery that is pulled in the middle costs only the last one |
| Update | Of both chips, through the battery's socket: [below](#updates). On the open bench also over the debug pads or the USB-C socket |

## Build it, try it, load it

```bash
pip install -r firmware/requirements.txt      # and from the package manager: gcc-arm-none-eabi libnewlib-arm-none-eabi verilator
python3 firmware/build.py                     # build/goggle.bin for a new board A, build/bench/goggle.bin for the bench, and what a debugger wants. Fetches ST's list of registers the first time
python3 firmware/sim/run.py                   # all tests, five minutes once everything is compiled
python3 firmware/sim/run.py dusk chip:start   # only these
python3 firmware/check.py                     # seconds: does everything that is made from something else still fit?
python3 firmware/tools/calibration.py calibration.bin   # this one goggle's own data. After it was measured: --goggle firmware/tools/goggle.toml aligned.toml
```

After a change to the program, the simulation or what the FPGA is like, run all tests again and commit `docs/simulation.json`; `check.py` and the workflow fail if it is older than the program.

**A new board** gets its first program over the debug pads TP11 to TP14 of board A: `goggle.bin` is the loader with the goggle's program behind it, and the calibration goes into the second half of the flash.

```bash
openocd -f interface/stlink.cfg -f target/stm32g4x.cfg -c "program firmware/build/goggle.bin verify 0x08000000" -c "program calibration.bin verify reset exit 0x08040000"
```

Like this the FPGA may load any design by itself, over JTAG or from its flash. For the closed goggle, write [the first design](../gateware/rtl/first/first.sv) to the beginning of the FPGA's flash with Efinity's
programmer, and send everything else as an [update](#updates), the big design included. From then on both chips know which design belongs to which program.

**On the bench** the chip sits on a bought board beside the development kit: [every wire, and how its first program gets in](../docs/bench.md). It has a program of its own, because nothing there switches or measures
supplies. This one takes them as good, has no battery to watch, and trusts a new version when one eye had a picture. All else is the same code: `BOARD` in [`port/port.h`](port/port.h) makes the difference.
`update.py make goggle.zip --bench` packs an update for it. Neither board takes the other's.

What the program says while it runs ("on", "left camera broken") goes into a ring in memory that OpenOCD, probe-rs and J-Link can read, laid out as SEGGER's RTT.

## Updates

```bash
python3 firmware/tools/calibration.py calibration.bin                                         # only if the new program needs another one, or the goggle was measured
python3 firmware/tools/update.py make goggle.zip --fpga picture.hex --calibration calibration.bin     # what is left out stays as it is in the goggle
python3 firmware/tools/update.py send goggle.zip                                              # needs pyserial, and the adapter
python3 firmware/tools/update.py state                                                        # what is in the goggle
python3 firmware/tools/update.py back                                                         # to the version before
```

The workflow `firmware` keeps a `goggle.zip` with the newest program for two weeks. A file with a calibration can hold what must not be published (D-87), so don't pass it on.

**The adapter** is a Raspberry Pi Pico (any of them) with [MicroPython](https://micropython.org/download/RPI_PICO2/) 1.26 or newer (tried with 1.26.1; in 1.29, the newest, the part it needs is the same) and
[`adapter/main.py`](adapter/main.py), which `update.py adapter` puts there (it needs `mpremote`). Four wires lead to a socket like the pack's (FN-367), so that the battery cable fits:

| Pico | Goggle | |
|---|---|---|
| VBUS | Battery contact | Through a Schottky diode for 1 A or more, so that nothing can flow back into the computer |
| GND | Ground contact | |
| GP4, GP5 | `SDA`, `SCL` | Straight through. Board A pulls both up to 3.3 V |

On the bench the same four wires go to J1 of board A. The goggle takes whatever has 3.5 to 5.5 V there for the adapter: all that USB allows, less the diode. Even an empty pack has about 6 V once the goggle is off.

| In the flash from | Bytes | What | Written by |
|---|---|---|---|
| `0x08000000` | 16 K | The loader | Only the debugger |
| `0x08004000`, `0x08022000` | 120 K each | Place A and place B: 4 K for a label and marks, then the program | The loader |
| `0x08040000`, `0x0805f800` | 126 K each | The calibration for A and for B | The loader |
| `0x0807f000` | 4 K | What the wearer has set | The program |
| The FPGA's flash, `0` | 4 M | The first design | Only the bench. Locked during an update |
| The FPGA's flash, `0x400000`, `0xa00000` | 6 M each | Slot 1 and slot 2 for the big design | The loader, through the first design |

**What starts.** The label says how long the program is, its check, which calibration layout it wants, and which slot holds its design. It is written last of all, so a place without a good one is empty. The loader takes the
newest program that isn't called back, and that has either shown a picture (a mark that the program makes itself, after ten seconds with both cameras and both screens, on the bench with one of each) or has not used up its five starts (a mark for each,
made before it starts). If there is none it takes the newest that is whole.

**How the two talk.** The adapter is a piece of memory with the address 0x4e. The goggle writes a question there and looks until the answer lies in it; the Pico hands both on over USB and understands neither.
[`loader/wire.h`](loader/wire.h) and [`loader/wire.c`](loader/wire.c) say what stands where. Nothing is signed: whoever holds the goggle can put a program in. A goggle for sale would need a loader that checks a signature, and
that before the first one is closed (D-91).

**The loader is there for good.** Whatever it needs of `drivers/` and `port/` is built into it, so a later change there reaches new boards only. If a new program should ever need another board or another language on the
line, `BOARD` in `port/port.h` and `LOADER_VERSION` in `wire.h` say so, and `update.py` refuses before anything is written.

## How it is laid out

```text
firmware/
  loader/     the first program after every start: which one follows, and updates
  app/        what the goggle does: goggle.c is the start, stop and order of all the rest
  drivers/    FPGA, motion sensor, camera, screen, thermal core, battery gauge, the two places
  port/       port.h: what app/ and drivers/ ask of the hardware. stm32g474/ answers it on board A
  include/    fpga_regs.h, made by gateware/regs/make.py
  adapter/    the Pico's own program, in MicroPython
  tools/      update.py, calibration.py with goggle.toml, and letters.py, which draws the letters of the signs
  sim/        the simulated goggle and its tests
  docs/       simulation.json, their results
```

There is one endless loop. Between any two of its other jobs it looks whether something for the picture is due, and a look comes at least every *0.4 ms*. Interrupts only note when a picture begins and
fetch the motion sensor's readings. When nothing is due the processor rests.
No job may take longer than *0.3 ms*: the first shifts for the noise reduction are wanted 0.47 ms after a picture's interrupt, and working them out takes *0.2*. The longest one now is a message to a camera that wakes, *0.27 ms*.

**The calibration** is made by [`tools/calibration.py`](tools/calibration.py) from what is measured on the bench ([`tools/goggle.toml`](tools/goggle.toml), for now all guesses), from what
[photographs through the eyepieces](../calibration/) tell about the finished goggle (a second file of the same kind: what stands in the later one counts), from the [FPGA's tables](../gateware/model/tables.py), and from two files that must not be published: the screen's commands and the register values that Sony recommends. They belong into `firmware/private/`, which git ignores.
The camera's are the tables `common_regs` and `common_normal_mode` of a [public driver](https://github.com/will127534/imx585-v4l2-driver), without those registers that `drivers/camera.c` sets itself. The tool names them if they are still in it: the whole tables would turn round
the lines of the camera's sync, which the FPGA drives, and would silence what it says of each picture.
Each of the screen's eight steps of brightness there has to be at least twice as bright as the one before: what a nearly empty battery allows is counted by that, in `app/battery.c`.
The simulation takes invented ones from `sim/stand_in/` (D-87).

Which thermal core it is and which lens it has stands there too, `core` and `lens` under `[thermal]`. [`tools/bench.toml`](tools/bench.toml) says it for the bench, where a used Boson 320 stands in for the goggle's (D-102).

Which eyepiece its wearer looks through says `kind` under `[eyepieces]`: `"custom"`, or `"ready-made"` for the [one that can be bought](../docs/display-optics.md#the-eyepiece-that-can-be-bought) (D-152), as on the bench. That one draws the picture 15 % smaller on the screen, so all of the FPGA's tables and
the places of the signs hang on it.

Which of the two lenses a goggle has says `lens` in `goggle.toml`, until photographs have measured them. How many rows its screens show, and how many empty ones follow, hangs on them (D-98). So in the screen's commands
words may stand in place of those bytes, such as `"rows high"`: `calibration.py` puts the numbers in.

## The simulated goggle

`sim/world.*` holds the parts around the program: both cameras, screens, thermal core, lights, battery with its gauge, motion sensor, the wearer's head. Each keeps the times of the real one as far as its maker
states them, and complains when it is treated wrongly. For the cameras that is Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf), for the FPGA's start [Efinix's](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf), for the thermometers [Sensirion's](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf). `sim/main.cpp` holds the tests. The FPGA in the middle is either
a model, `sim/fpga_model.hpp`, or its real code (`sim/rtl.hpp`), all but the picture: of that the simulated cameras send only the beginning of each row, and what they write into every picture about themselves.

`sim/chip.hpp` is an STM32G474 as far as this program uses it. [Unicorn](https://www.unicorn-engine.org/) runs the instructions. The rest is ours, after ST's
[reference manual](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) and Arm's counts of cycles: clocks, flash with its waits and caches, interrupts,
timers, serial lines with DMA, converters, watchdog and sleep. It complains about everything that the program does and that it doesn't know. `sim/run.py chip:start` and the others that begin with `chip:` use it.

`sim/updates.hpp` holds the tests of updates, with a model of the adapter and of the computer (`sim/adapter.hpp`), of the FPGA while it loads (`sim/titanium.hpp`) and of its flash (`sim/store.hpp`). The first design runs with
its real code. In the test `wire` the adapter's program and `tools/update.py` themselves take the place of the models (`sim/wire.py`).

Held against calculations that were made before for the FPGA: every word of its tables, the drawing of the signs, and the shifts of the picture while a head stands, walks or turns.

## What the FPGA wants, and when

| When | What |
|---|---|
| Before it loads | The thermal core's supply, because the FPGA pulls all of its lines up until it is loaded (D-104). The screens' switches too, `POD_L_PWR` and `POD_R_PWR`: their stores fill while the 5.3 V rise (D-113). Then its own supplies, by `PWR_EN`, with `CRESET_N` low. 6 ms after `SYS_PG` `CRESET_N` goes high, and the loading begins by itself: Efinix's [data sheet](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf) wants 4.5 ms from the last supply (`SETTLES` in [`app/goggle.c`](app/goggle.c), `store_opens` in [`loader/store.c`](loader/store.c)). After `CDONE` a millisecond of silence, where 25 us are asked for. To stop, `CRESET_N` goes low before `PWR_EN`, so that the FPGA lets go of the LPDDR4 first (D-106) |
| Once, after the bitstream | The tables of this goggle, the lists of bad pixels, the small picture with the signs ([`gateware/model/signs.py`](../gateware/model/signs.py) draws the same) |
| A camera goes on | Bit 0 or 1 of `LINES`. The FPGA gives it supplies, reset and clock in the order that it needs and says after *110 ms*, in bit 16 or 17 of `I2C_WAITING`, that its lines may be used. Then the setup through the queue `I2C`, the end of standby, and 24 ms later bit 4 or 5 of `CTRL`, which starts its sync lines. The FPGA keeps its first 8 pictures to itself (`CAM_SKIP`) |
| A camera goes off, or changes between all pixels and 2 x 2 | First the message that puts it to sleep. When that has left the queue, the picture that it is sending needs up to 17 ms to go out. Only then bit 4 or 5 of `CTRL`, and to switch it off bit 0 or 1 of `LINES` after that (`TIRED`, `HEARS` and `DOZES` in [`app/cameras.c`](app/cameras.c)) |
| Every picture, on the interrupt | The shifts of 2 x 135 tiles with the number of the coming picture (0.5 ms on the line), worked out as in `Night.shifts` of [`gateware/sim/night.py`](../gateware/sim/night.py): whole pixels, and what is left over counts for the next picture. The first row of tiles is wanted when the picture begins, the others a row at a time, 1.9 ms apart. Then the two light meters, and a new exposure as one message to both cameras, so that both change in the same picture. `SENT_LEFT` and `SENT_RIGHT` say how many rows came: the light meter only goes by an eye whose picture has come, and a camera that sends nothing for half a second is started afresh |
| Every picture while the thermal core runs | `CORE_SENT` says when its newest picture has begun, and how many rows the one before it had. `app/core.c` holds that against `heat_due` in the calibration, which is another by day than at night, and moves `HEAT_AT` by at most 34 us a picture: FLIR allows the sync 60.0 +- 0.25 Hz (D-103). It goes by 32 pictures at once, of which the three furthest off at either end don't count |
| Head still on a dark night | Longer exposures (D-82): `HOLD` with the number of the coming picture, on the interrupt of each picture that the cameras shall not send. One before each that they send gives an exposure of two pictures, three in a row one of four. What the head turns meanwhile has to stay under a pixel of the night picture: two below *1.4 degrees per second* by the gyro, four below *0.7*. The shifts go on for every picture and stand for the middle of its exposure. `NR_MOST` begins at 2 and goes up by one with each long exposure, to 16 for two pictures and 8 for four: under clouds that leaves *a fifth less noise* after three of them than if the old average kept its weight |
| Dusk | Cameras to sleep, then to 2 x 2 pixels with about 16 steps to an electron, or half as many again and again where it is lighter, but never less than the 10.2 dB of gain that the sensor has at least with its high conversion gain (`CAMERA_GAIN_QUIET`); bits 7 and 8 of `CTRL`; the list of bad pixels and the tone table for these pixels; `HOT` 160. `NR_LIFT` 2 in starlight, 1 or 0 as it gets brighter. At dawn all of it back. The registers change while neither screen begins a picture |
| A new minute, or a button | The letters that change, and where the signs stand: `SIGN_A` to `SIGN_B_RIGHT` |

**The gyro's zero has to be measured again and again.** The simulation of the noise reduction assumes that it is known to 0.1 degrees per second. Its maker allows
[1 as delivered, and 0.006 more for each degree of warming](https://cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf). With 1 the average is still nearly as quiet, but
what holds still smears over *5 to 6 pixels*, a quarter of a degree. `app/motion.c` learns it while the goggle is worn: in the simulation it is known to *0.05* after ten seconds and to *0.01* after a quarter of an hour.

## Traps

- **Set `UCPD1_DBDIS` in `PWR_CR3` first of all.** PB6 (`CORE_EN`) and PB4 (`JTAG_TDO`) are the microcontroller's USB-C pins as well, and it pulls them down
  [while PA9 and PA10 are high](https://community.st.com/t5/stm32-mcus-products/disabling-the-pull-down-on-pb6-ucpd1-cc1-via-pa9/m-p/57998), which on board A is the serial line to the FPGA at rest.
- **`SYS_PG` and `CDONE` come at 1.8 V,** too little for an input of this chip to be sure of a high level. Both are measured with a converter instead.
- **The FPGA's JTAG lines** (PA15, PB3, PB4, PB5) each want a weak pull-up while it works, and board A has none. `jtag_rests` in `port/stm32g474/board.c` takes the chip's own, and lets go of the lines as long as the FPGA is off.
- **The settings lie beside the calibration,** in the second half of the flash. While a page of the settings is erased, 22 ms, reading the calibration would stop the processor. So whatever reads it waits.
- **What the motion sensor says of the temperature** may be [15 °C off](https://cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf), always by the same, and it lies on the warm main board. `housing()` in `app/goggle.c` goes by the thermistor beside
  the flood light, in the housing's metal. A light warms that too, for three minutes longer than it is on. Meanwhile the motion sensor has to tell, put right by what it was wrong by before (D-107).
  A new goggle can only guess that. Three minutes after its first start it knows better, and puts right what it has thought of its screens since. All this tells how warm the screens are only while the thermometers beside them are silent (D-144).
  `COOKS` says when it goes dark by itself, and `SUN` how much sooner without them (D-134).
- **The gyroscope's first 76 ms are worth nothing** ([application note](https://cdn.sparkfun.com/assets/0/a/c/c/9/an5763-lsm6dsv16x-6axis-imu-with-embedded-sensor-fusion-ai-qvar-for-highend-applications-stmicroelectronics.pdf), tables 23 and 24), and for 10 ms after its supply has come the motion sensor takes no orders. `drivers/imu.c` and `app/goggle.c` wait, a little
  longer than that because of this chip's own clock.
- **The chip has no crystal.** By itself its clock may be [0.75 % slow or 0.5 % fast, and 1 % more either way between 0 and 85 °C](https://community.st.com/stm32-mcus-products-25/stm32g431-hsi16-are-fhsi16-at30-0c-and-dtemp-hsi16-additive-ds12589-rev-2-table-44-168177);
  at -40 °C 3 % slow, at 125 °C 2 % fast. So it is set to 166 MHz and not to the 170 that it can do (D-108). The FPGA has a crystal. So `app/picture.c` counts how long a picture lasts and goes by that, or the last shifts of each picture would come too late.
- **The gauge knows other cells than ours until it has been told.** `drivers/gauge.c` asks it for its chemistry, and while that is still TI's own `app/battery.c` goes by the voltage ([the battery board's page](../hw/battery-board/README.md#the-gauges-settings)).
- **No sleep in the middle of a message to the gauge.** The chip would hold `GAUGE_SCL` low as long as the goggle is off. `off()` in `app/goggle.c` waits for the end.
- **The gauge's own time to empty** goes by [its mean current over 15 s](https://www.ti.com/lit/ug/sluuc81/sluuc81.pdf), which begins at nothing: a few seconds after the start it is four times too long. So
  `app/battery.c` works the time out from the charge that is left, and from what the goggle takes with a picture on.
- **A screen hears nothing at first.** Its own board holds it in reset for up to 148 ms after `POD_EN` ([when the reset goes](../hw/display-board/README.md#when-the-reset-goes)), and then it loads its own settings. `RISES` and `RESET` in
  `app/screens.c` outlast both, also when this chip's clock is fast. What is said sooner is lost, and the screen stays dark (D-111).
- **The chip's own faults** that matter here are in ST's [errata sheet](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf); `port/stm32g474/board.c` and `start.c` say where they go round one. All entries of revision 10, of 2 November 2026, were
  gone through. Two concern every start: after a short gap in the supply the backup circuits may wake in any state, with a crystal at two buttons' pins or 32 kHz at `CDONE` (2.2.5), and the first number written to each of five
  parts of the memory may be lost unless that part was read before (2.2.6).

## What real parts have to show

| Assumed | Where it stands |
|---|---|
| The IMX585 reads fewer of its rows when its window is less high than the public drivers set it, and each row more slowly (Q-98) | `shape` in `drivers/camera.c` |
| The motion sensor's X looks to the wearer's right, its Y forward; its readings are 1.5 ms old (Q-94) | `tools/goggle.toml` |
| The second picture that a camera sends after a message is the first with the new exposure, as its data sheet says (Q-96) | `DELAY` in `app/light.c` |
| The buttons' times, 0.8 and 4 s; flipped up means 110° (Q-95) | `app/keys.c`, `app/motion.c` |
| The screen starts at -40 °C (Q-77) and bears one picture that is about 0.1 ms longer or shorter at dusk and dawn (Q-86) | |
| The FPGA loads its first design in *0.15 s* and a big one in *0.25 s*, the thermal core sends its first picture *3 s* after its supply | `sim/titanium.hpp`, `sim/world.cpp` |
| The core's pictures follow our sync evenly, to *40 us* either way: FLIR says only that it varies. The tables leave 100, and 85 were tried as well | `shakes` in `sim/world.hpp`, `SPARE` in `../gateware/model/tables.py` |
| The FPGA goes from its first design to a big one as its maker describes it, and its flash answers at 5.2 MHz through it (Q-97) | `sim/titanium.hpp`, `sim/store.hpp` |
| The Pico answers at 360 kHz over the battery cable, and hands on 100 KB a second (Q-97) | `sim/adapter.hpp` |

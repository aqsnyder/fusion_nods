# Gateware

The design for the FPGA, an Efinix Titanium Ti180 (J484). It owns every pixel from the sensors to the panels.

**State, 2026-12-25: everything between the cameras' receivers and the screens' transmitters is written for both eyes and simulated at full size, by
day and by starlight. No FPGA has run it.** What came out, with pictures:
[picture path simulation](https://aqsnyder.github.io/fusion_nods/picture-path.html). What each stage is for: [processing](../docs/processing.md).

| | |
|---|---|
| The picture | the picture cut out of all that a camera sends, camera corrections with a list of bad pixels and a 2 x 2 night mode, noise reduction over several night pictures (the only user of the LPDDR4), longer exposures while the head is still, store of camera rows, lens correction per colour, heat with contrast control and outline, five display modes, signs for the wearer, screen timing, frame counter, light meter, the microcontroller's way in |
| The slow lines that board A leads through the FPGA because they are 1.8 V | I2C to cameras and screens, their supplies and resets, the thermal core's serial line, sync and reset, the lights' pulses, the interrupt to the microcontroller |
| The first design | a small one of its own, which the FPGA always loads before this one. It lets the microcontroller write the FPGA's flash, and has the FPGA load one of two big designs (D-90). 197 of the chip's 172,800 cells. It is simulated together with [the firmware's updates](../firmware/README.md#updates) |
| Not written | a correction for every single pixel, in case a warm sensor needs it (Q-87) |
| Needs Efinity, so a free account with Efinix | the two CSI-2 receivers and four DSI transmitters, the memory controller's start, the clock generators, place and route: the real answer to "is it fast enough" |

## Running it

Verilator 5 and Python 3.12 or newer. `apt install verilator`, then `pip install -r requirements.txt`.

```bash
python3 check.py             # seconds: lint, register map, and whether the results below belong to this code
python3 sim/run.py           # a quarter of an hour on four cores: every mode against the exact calculation -> docs/simulation.json and the pictures
python3 sim/run.py --quick   # two minutes: one scene and the grid, writes nothing
python3 synth/count.py       # four minutes, with Yosys: what it takes of the Ti180 -> docs/size.json
python3 model/limits.py      # two to three minutes: how long the screens may pause, how crooked a camera may sit, and which lenses fit. With "heat" only those of a thermal core, half a minute, with "ready" what fits behind the eyepiece that can be bought, two
python3 regs/make.py         # after a change to regs/*.csv: RTL package, firmware header and docs/registers.md
python3 preview/preview.py night.raw       # what the goggle would show of a real camera's night, before there is an FPGA: preview/README.md
python3 preview/outside.py                 # on the Raspberry Pi behind that camera: takes the pictures, worked from a phone
```

The workflow `gateware` does the first, second and fourth for every pull request that changes something here, and the trials of the two programs in `preview/`. After a change to the RTL or the model run
`run.py` and `count.py` and commit their results: `check.py` fails until they fit.

## Layout

```text
gateware/
  rtl/            the design, one folder per block
    csi_rx/         behind each camera's receiver: which rows and columns are the picture, dark rows when a camera sends none, what the camera says about itself
    correct/        bad pixels, black level, hot pixels, night filter, gain, tone table, light meter; 2 x 2 pixels at night
    calm/           noise reduction at night: fetches the average of the last pictures from where the head has moved it, adds the new one, smooths
    lens_map/       store of the newest camera rows, and the lens correction for each eye and colour
    thermal/        capture of the core's pixels and when they come, contrast, laying heat over the camera's pixels, outline
    fusion/         mixing low light and heat by a table for each mode, round field of view, signs for the wearer
    genlock/        the frame counter that starts cameras, thermal core and screens
    control/        the slow lines: the order in which a camera comes up, I2C and when a camera may hear it, the lights' pulses
    dsi_tx/         a finished row in the order in which the screen's two halves want it
    regs/           settings and tables from the microcontroller, over SPI
    top/            one eye, both eyes, and the whole FPGA but for Efinix's own cores
    first/          the small first design, by itself
    common/         memories, delays, and the sizes that all share
  model/          the same path as an exact calculation, and the program that makes the tables for one goggle. How its eyepiece draws
                  stands in lens.json for the custom one and in lens-ready.json for the one that can be bought, both made by lens.py
  regs/           the register map: registers, tables and what can be read
  preview/        takes the raw pictures of a real camera on a Raspberry Pi, and shows what the goggle would make of them, by the model
  sim/            simulated cameras, core and night scene, the test benches, and the run that measures
  synth/          the count of what it takes
  docs/           results and the register map, all written by the scripts
  boards/         pins, lanes and clocks on the development kit and on board A, and the wires of the bench (the Efinity project is still to come)
```

## Rules

- **No whole picture in the way to the eye.** Neither low light nor heat goes through the LPDDR4 (LAT-3, D-75). Noise reduction reads the pictures before from there,
  but the new one never waits for them: what comes too late is left out (D-77).
- **One clock, 148.5 MHz**, for everything between the receivers and the transmitters. It comes from the same oscillator as the cameras' clock (D-74).
- **The first row of every picture is its uppermost.** Cameras and screens are set to it, because nothing here can turn a picture over.
- **What belongs to one goggle stands in the tables**, not in the code: how each camera points, how the lens bends, where each eye's picture lies. [`calibration/`](../calibration/) finds it out by photographs through
  the eyepieces. The simulation runs a second goggle beside the first, with two unequal lenses and one brighter screen, so that nothing holds for the first one only. A third has the smaller thermal core of the
  [bench](../docs/bench.md), behind a lens so long that every row counts that the FPGA can keep of it.
- **Cameras and screens go down the view at the same pace,** because the FPGA keeps only the newest rows. With a lens that draws small the cameras read fewer rows (`CAM_ROWS`, D-93). With one that draws large the
  screens leave out some above and below (`SCR_SKIP`) and pause for longer between two pictures (`SCR_ROW`, D-98). `choose` in `model/tables.py` finds all three for each goggle. Where the memory is
  too short even so, it lets blue light end up to 1.5° before the edge of the round picture (`REACH_BLUE`, D-149).
- **The FPGA goes by its own start signal, never by a camera's** (D-99). `csi_rx/` counts a camera's rows from there and knows them by their kind, as Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf)
  lays them out (page 36 for all pixels, page 38 for 2 x 2). What it cuts away stands in `CAM_SKIP`. When a row doesn't come in time, a dark one takes its place, so that the heat and the other eye go on.
- **The thermal core's sync has no fixed place** (D-103). `thermal/arrival.sv` notes when its picture comes, and the firmware moves `HEAT_AT` until that is when the tables want it. Their schedule leaves 0.1 ms to spare either way
  (`SPARE` in `model/tables.py`). `genlock/` takes over a new place only between two syncs, so that none is lost or doubled.
- **A core with 320 columns** needs only `CORE_320` (D-102). Its rows take twice as long, and the memory that holds 96 rows of 640 pixels holds 204 of them. The simulation sends the core's picture once more by itself and compares
  every pixel's contrast with the exact calculation, for both sizes.
- **By day the FPGA wants one camera row more above and one below,** because each pixel is corrected by its neighbours. A camera that sends all its rows has a margin round its picture for that. One that sends a window can only
  choose its rows four at a time, so it sends two more on either side, and `csi_rx/` leaves out the first and the last.
- **A picture of a camera that has just started isn't shown,** the first 8 by Sony's data sheet, and the noise reduction doesn't go back to one. Only the light meter goes by them, so that the exposure is right by the time that the wearer sees the first one.
- The register map is one set of files that makes both the RTL and the firmware's header.
- Each block runs in simulation before it is used on hardware.
- Both eyes are always built together, so that a shortage on the Ti180 shows early (Q-15).
- Everything is declared above the place where it is used. Verilator doesn't mind, Yosys refuses the rest.
- Memories are written in one of the shapes of `rtl/common/ram.sv` and take two clocks from address to data, so that the block's own output register is used.
  No reset clears them, and after loading they hold anything at all ([Efinix](https://www.efinixinc.com/docs/an046-reset-guidelines-efinix-fpga-v1.1.pdf)). So the simulation fills them, and the LPDDR4, with random bits at the start.
  A DSP block multiplies up to 19 x 18 bits, followed by a register.
- On board A, set the memory's terminations and drive strengths in Efinity [as calculated](../hw/main-board/README.md#the-memory-lines-at-full-speed). The terminations start switched off.

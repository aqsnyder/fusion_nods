# Pins, clocks and wires

Where the FPGA's ports lie, on the development kit and on board A. An Efinity project needs these lists, and the [bench](../../docs/bench.md) is wired by them.

| File | One row for |
|---|---|
| `kit.csv`, `board-a.csv` | every port of the big design and of the first one: where it leads, pin, ball, bank and voltage. A port without a pin says why |
| `clocks.csv` | every clock that comes in: its pin, what it feeds, and what the generators make of it |
| `lanes.csv` | every MIPI link: which block, what lies on its lanes 0 to 4, and whether the two halves of all pairs are exchanged. Both are settings of the block |
| `wires.csv` | every wire of the bench. The tables in `docs/bench.md` are made from it |
| `kit-connectors.csv` | every pin of the kit's P1 to P4 and of QSE1 to QSE3 on its FMC card, with the resistors that Efinix leaves out |

```bash
python3 gateware/boards/pins.py            # compares all of it, and writes the tables of docs/bench.md
python3 gateware/boards/pins.py --check    # the same without writing. gateware/check.py runs it
```

**What it compares:**

- Every port of `rtl/top` and `rtl/first` is there once, on a pin that Efinix's table knows and that nothing else takes, with the voltage of its bank. A clock is on a pin for clocks.
- On board A the net of that ball in the board's file has the name that the list says.
- On the kit the connector's pin leads to that ball, and the 0 ohm resistor on the way is fitted.
- Every lane of a screen, from the FPGA's ball through the adapter's copper and the cable to the contact on board D: does the right lane arrive, and the right half of it? The cameras' lanes of board A the same way, through the flex to board B.
- The thermal core's lines through board C.
- Every wire has the same signal at both ends, in the firmware's pin list, on our boards and in the update adapter's program. None lacks and none is there twice, and 3.3 V meet a 1.8 V pin only behind a divider.

The camera's lanes on the kit are the exception: they go through Efinix's camera card, so their order is read from its [schematic](https://www.efinixinc.com/docs/imx477-daughter-card-schematics-v1.0.pdf).

## What the kit needs around the design

The big design is the same on both. On the kit a small module around it, still to be written, has three ports more and leaves one open:

| Port | |
|---|---|
| `powered` | In, pulled up. While it is low everything is held in reset, the memory's controller too. The microcontroller drives it with the line that switches the FPGA's supplies on board A, so that a start goes the same way on both |
| `configured` | Out. High as soon as the design runs and `powered` is high. It stands in for `CDONE`, which the kit doesn't bring out |
| `core_sync_dir` | Out. Low while `core_on` is high: only then board C hands the FPGA's sync on to the core |
| `cam_inck` | Open. A bought camera module has a clock of its own |

## What to set in Efinity

From the Ti180's [data sheet](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf), version 3.8, and Efinix's [guide to resets](https://www.efinixinc.com/docs/an046-reset-guidelines-efinix-fpga-v1.1.pdf), held against board A on 2026-12-25:

| What | Set to | Why |
|---|---|---|
| Pins that a design doesn't use, in the big one and in the first | Pulled down. Efinity pulls them up by itself | The first design leaves the lines to cameras, screens and thermal core alone |
| `core_reset` | Open drain, no pull at all | It has to float while the core starts |
| `clk`, 148.5 MHz, on board A | Any output of the PLL but CLKOUT0 | That one reaches four times the reference at most, here 108 MHz |
| The PLLs' reset | Low for 10 ns or more, and let go only when the oscillator runs | |
| `rst` of the big design | Let go 25 µs after the chip is loaded, and not before the PLLs are locked | Efinix's time from `CDONE` until a chip is surely ready. The microcontroller waits a millisecond before it says anything |
| The MIPI blocks | `RESET` and `RST0_N` let go together, and the first data 350 µs later at the earliest | They come later by themselves: the tables have to be filled first, *47 ms* |
| The MIPI blocks of the screens | In reset until this eye's `pod_en` has been high for eight pictures, 117 to 133 ms, and again as soon as it falls | Their lanes rest at 1.2 V, and a screen without its supplies shall not get that. The supplies are up 104 ms after `pod_en` at the latest, and the screen's reset ends after 155 (D-111) |
| Loading from the flash | The clock divider that the flash and the traces bear | At DIV1 it runs at 52 to 100 MHz, at DIV2 at 26 to 52 |
| The memory: 4 Gbit for each of its two channels, 32 lines, LPDDR4 | Its times as Efinity begins with them; the drive strengths and terminations as [board A needs them](../../hw/main-board/README.md#the-memory-lines-at-full-speed) | ISSI's data sheet for the IS43LQ32256B, revision 0D. Longer times are only wanted above 95 °C, which this grade isn't made for |

The kit's 74.25 MHz give the same 1,188 MHz as board A's 27, so nothing behind the generator is different. On the left side of the chip Efinity allows eight global clocks. With the four that the transmitters want, one of these goes on a
regional one.

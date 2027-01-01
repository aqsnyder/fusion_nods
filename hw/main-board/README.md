# Main board (board A)

The goggle's computer: takes two cameras and the thermal core, drives the two screens, and makes every supply in the head
unit from the battery. It lies in the bay under the housing, 92.4 x 24.0 mm.

**Revision 0.1 is a draft, drawn and routed. Nothing has been ordered.**

| | |
|---|---|
| Size | 92.4 x 24.0 mm with chamfered ends, 1.6 mm, 12 layers, from `mechanical/ecad/main-board_*` (Onshape v0.4). Parts up to 2.4 mm on top, 2.0 mm below, 1.0 mm in the strip where the screen cables cross |
| Held by | Seven M2 screws against posts of the housing, four of them through the bottom cover. H7, at (-43.4, 5.0), is for [a fall](../../docs/toughness.md#a-fall-and-what-is-inside): without it the left end stands free and bends far (D-117) |
| Ground to the housing | At each screw, on both faces, a bare ring, 2.7 to 4.0 mm wide, meets the bare end of a post, 3.6 mm wide. The heads of the three screws that hold the board while the cover is off are 3.8 mm wide. 33 ground vias stand in and round the rings. The holes themselves have no copper: a plated one would have to be 0.3 mm from the lines inside, and they pass at 0.25 (D-118) |
| Layers | S1 G2 S3 G4 S5 **P6 P7** S8 G9 S10 G11 S12: six for signals, each beside a ground plane, two for supplies |
| Lines | 0.09 mm singles, *51 ohm* inside and *62* outside, up to *66 ohm* over gaps in the supply layer. Pairs of 0.09 mm lines, 0.17 mm apart inside and 0.13 mm outside, *100 ohm* by JLCPCB's calculator. In the fan-outs of U1 and U2 their lines are 0.08 mm wide and 0.09 mm apart, *94 ohm*. Vias 0.33/0.15 mm, filled and plated over, so they may sit in pads |
| Fab | [JLCPCB's JLC12161H-2313](../tools/stackups.py), 1 oz of copper outside, 0.5 oz inside (D-116). Rules `jlcpcb-bga-12layer`, made for this board from JLCPCB's published limits (Q-56) |
| Checks (2027-01-01) | ERC 0 errors. DRC 0 errors, 2 warnings (J3's own silkscreen at the board's edge). Its labels are 1.0 mm high, as JLCPCB prints them; ten chips and three beads have no room for their names, which only stand on the assembly drawing. Every net is connected, schematic parity is clean. `fab.py verify` and `check` pass |
| kicad-physics, [records](main-board.physics) | Input loops of the seven converters 0.4 to 1.7 nH. From each of the FPGA's quiet supply balls that has a capacitor to that capacitor 1.1 to 1.8 nH. Until 2026-12-31 most of these stood round the chip, and 17 of the 23 ways had 2.2 to 10.4. With copper at 60 °C the FPGA's core supply loses 11 mV at 2.5 A and the memory's 1.1 V 21 mV; all fourteen supplies are inside their limits, among them [the thermal core's](#the-thermal-cores-33-v). All thirty pairs of the cameras and screens are inside 12 %, twelve of them in the record: mostly *94 to 103 ohm*, *89* in the fan-outs; JLCPCB's calculator, which counts the etched shape of a line, gives 4 to 6 % more. Of 4.3 m of tracks 5% have no plane under them, all of it at vias and pads; no gap is crossed. Heat: see [Before it is ordered](#before-it-is-ordered) |
| `padheat.py`, [record](main-board.pads) | The board in the goggle on the hottest day, with its soft pads, each part against what its maker allows. All stay below it since the housing touches six converters and not three: [further down](#before-it-is-ordered) |
| `membus.py`, [record](main-board.membus) | The memory lines carry 2.5 Gbit/s even with the worst bits and chips: [further down](#the-memory-lines-at-full-speed) |
| kicad-spice, [records](main-board.spice) | The supplies come up and go down in the order the FPGA and the memory ask for, with typical and with longest delays. The thermal core's 3.3 V is up in 0.55 ms and stays above 3.3 V at J8 while the core's shutter moves. Both screen boards' stores fill while +5V3 rises. A spark of 8 kV onto the [battery socket's contacts](../../docs/toughness.md#when-a-spark-jumps-over) leaves *0.25 A* for U4, which bears 1.3, and U13 never sees more than 15 V once the first 20 ns are over (ENV-17). Our own stand-in models, not TI's |
| kicad-assembly, [drawings](assembly) | Both sides on A2 pages, and the pick list: 238 parts |
| kicad-review, [notes](main-board.review.toml) | Nothing grave. 7 notes on what a reviewer should look at, each at its part |
| kicad-fab-package | `kicad-macrofab-bom` and `kicad-fab-export --fab auto` build the JLCPCB package from the commit with no failed check. All 1,776 vias are listed as filled and capped. One warning stays: no part has an LCSC number, which counts only if JLCPCB fits the parts too. Not committed |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass for the whole library |

Everything here is generated: see [`gen/README.md`](gen/README.md).

![Both sides of the board, drawn by KiCad. The top side is above](../../docs/assets/img/boards/main-board.png)

## Circuit

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/main-board_architecture.svg)

| Block | Parts | Notes |
|---|---|---|
| FPGA | U1 Efinix TI180J484I3 | Two CSI-2 inputs, four DSI outputs, 16-bit thermal video in a 1.8 V bank, light strobes. The industrial grade, for a die of -40 to 100 °C. Its memory port stops at 2.5 Gbit/s per pin (the commercial C4 reaches 3.0), its MIPI blocks at the same 2.5. The Topaz TZ170J484I3 fits the same pads ([part forecast](../../docs/part-forecast.md#a-second-fpga-for-the-same-pads), D-88) |
| Memory | U2 ISSI IS43LQ32256B, LPDDR4 x32, 8 Gbit | Both channels share the address bus, as the FPGA's controller wants. The clock passes channel A's balls, then B's |
| Configuration | U3 W25Q128JW, 1.8 V quad flash | In the closed goggle the microcontroller writes this flash through a small first design in the FPGA (D-90, [updates](../../firmware/README.md#updates)). The FPGA's JTAG lines lead to it as well. So far it only pulls them up, as Efinix asks (D-106) |
| Control | U4 STM32G474CEU6 | Buttons, light levels, battery gauge, supplies, USB. SPI, UART and an interrupt to the FPGA. The STM32G473CEU6 is the same chip without a timer that isn't used, and can be bought (D-88) |
| Motion | U5 LSM6DSV16X | SPI to U4 |
| Clock | X1 27 MHz, U22 LMK1C1102 | One copy to the PLLs at the FPGA's front edge, one to those at the rear. 27 MHz since 2026-12-23: the cameras' timing needs 148.5 MHz, which the FPGA can't make from 25 in one step (D-74, [clocks](../../docs/processing.md#clocks)) |
| USB-C | J2, U20 TS3USB30E | One socket. U20 connects it to the microcontroller, or to the thermal core's own USB when `USB_SEL` is high. Sink, 5 V only |

### Supplies

```text
battery (J1) --+-- TPS2121 (U13) --- VIN_SYS --+-- U6  +3V3   always on: microcontroller, sensor
USB-C (J2) ----+                               +-- U7  +0V95  FPGA core            }  1. PWR_EN
                                               +-- U8  +0V85  LPDDR4 and MIPI PHYs }
                                               +-- U9  +1V8   I/O, flash, LPDDR4      2. with +3V3_FPGA (U14), once 1 is good
                                               +-- U10 +1V1   LPDDR4                  3. once 2 is good
                                               +-- U11 +5V3   screens, by U15 and U16 4. once 3 is good (SYS_PG); also
                                               +-- U12 +3V8   cameras                    lets the FPGA configure
```

The battery plug can be pulled and its two data contacts touched (D-57), so U23 leads static discharge on them to ground and R127 and R128,
100 ohm each, keep the rest away from U4 ([simulated](main-board.spice/a-spark-on-the-battery-socket/report.md)). D1 takes overshoot on the battery line when the plug goes in.

All seven converters are TPSM82903 modules, 3 V to 17 V in, 3 A, 3 x 2.8 x 1.6 mm with the inductor inside. Each step waits for the one
before in hardware; the firmware only raises `PWR_EN`. The battery goes on to board F unswitched.

**+5V3 comes up slowly,** in *15 ms*, by its soft-start capacitor C73. All the others take 1.5. On its way it fills the 440 uF of both screen boards, whose switches U15 and
U16 the firmware closes before it raises `PWR_EN` ([connectors](#connectors)).

**All seven run at 2.5 MHz.** The resistor at a module's `S-CONF` pin sets that, and with it which voltages and how much capacitance TI allows
([data sheet](https://www.ti.com/lit/ds/symlink/tpsm82903.pdf), sections 6.3 and 7.3.1): 0.4 to 5.5 V, and 10 to 100 uF behind the module. At a low voltage it
slows down by itself, to *1.0 to 1.3 MHz* for the three lowest here, so the core supplies lose no more than at 1 MHz.

| | Supply | At `S-CONF` | Voltage set by | Capacitors behind it, by their names |
|---|---|---|---|---|
| U6 | +3V3 | 0 ohm | two resistors | 52 uF |
| U7 | +0V95 | 0 ohm | two resistors | 94 uF |
| U8 | +0V85 | 0 ohm | two resistors | 94 uF |
| U9 | +1V8 | 26.1 k | the module's own table, 21 k | 88 uF |
| U10 | +1V1 | 0 ohm | two resistors | 90 uF |
| U11 | +5V3 | 0 ohm | two resistors | 46 uF. *About half* of it is left at 5.3 V, 14 uF at worst |
| U12 | +3V8 | 26.1 k | the module's own table, 61.9 k | 64 uF |

What lies behind a switch or a bead doesn't count, because TI allows more behind 10 milliohm. Until 2026-12-25 U7, U8, U10 and U11 were set to 1 MHz. That is only allowed
up to 2.0 V, so U11 was outside with its 5.3 V, and only with 50 uF. Behind U7, U9 and U10 stood 124 to 150 uF (D-110).

Four set points are a little above the name, to make up for what the copper takes under load: +0V95 is 0.962 V (the FPGA allows 0.92
to 0.98 V), +0V85 is 0.859 V (0.82 to 0.88 V), +1V1 is 1.120 V (the memory allows 1.06 to 1.17 V), and +3V3 is 3.398 V.

`3V3_CORE` for the thermal core comes from +3V3 through U17 and a bead. The microcontroller switches it on **before** it raises `PWR_EN`. Until it is
loaded the FPGA pulls all of its lines up by itself ([data sheet](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf), table 116), 24 of them into the core, and that shall have its own
supply by then (THM-4, D-104): it is up after 0.55 ms, and +1V8, from which the FPGA pulls, only begins *2.7 ms* after `PWR_EN`. U19, a buffer that is on as long as `CDONE` is low, holds
the core in reset until the FPGA is loaded. Then it lets go of that line, which FLIR wants to float while the core starts.

### The thermal core's 3.3 V

At its pins a Boson+ wants 3.14 to 3.46 V, at most 60 mV of ripple, and the voltage up within 1 ms ([data sheet](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf), table 21).
It takes *0.35 to 0.4 A*, and **1.03 A while its shutter moves**. So +3V3 stands at 3.398 V, set by two resistors of 0.1 %: 3.355 to 3.441 V with every tolerance.
The FPGA's 3.3 V pins take 3.465 V, the microcontroller 3.6 V. This is what the way to the core and back takes from it:

| | Milliohm as a rule | With every part at its worst |
|---|---|---|
| Copper of this board | 27 | 27 |
| Switch U17 | 53 | 71 |
| Bead FB1 | 7 | 7 |
| J8: five contacts there, seven back | *10* | 34 |
| Copper of the [flex](../thermal-flex/README.md) | 43 | 43 |
| The core's connector: four contacts there, 19 back | *9* | 27 |
| **Together** | ***149*** | **209** |
| **At the core while its shutter moves** | ***3.24 V*** | **3.14 V** |

The contacts are counted as they are allowed to be when new ([FH26](https://www.mouser.com/datasheet/3/731/1/FH26_Catalog_D49355_en.pdf),
[DF40](https://cdn-shop.adafruit.com/product-files/2227/ed_DF40_20140305-337786.pdf)). Until 2026-12-25 this supply was laid out for 0.7 A, and *3.08 V* would have come out:
the piece of +3V3 from U6 to the switch alone took 65 mV and stood in no list. Now it lies on its own copper on the supply layers, the bead has 7 milliohm, and the way from
the switch to the bead is one short line on top.

`CORE_VBUS` only tells the core that a computer is there. FLIR allows 5.25 V on that pin, and a USB-C charger may give 5.5 V, so the firmware raises `USB_SEL`, which switches U18 on too,
only after it has measured the socket's voltage.

## Connectors

| Ref | To | Part | Pin list |
|---|---|---|---|
| J1 | Battery pack (board E), by the six short wires of the plug's socket on the housing (D-58) | Molex 78171-5006, as on boards E and F | 1, 2 battery; 3, 4 ground; 5 `SCL`, 6 `SDA`, through U23, R127 and R128 to the pull-ups and the microcontroller |
| J2 | USB-C | GCT USB4105-GF-A | |
| J3 | Board F | Hirose FH12-20S-0.5SH | Pin n here is pin 21 - n in board F's list |
| J4, J5 | Screens, left and right | I-PEX 20682-030E-02 | [A to D](../../docs/boards.md#a-to-d-one-cable-per-eye) |
| J6, J7 | Cameras, left and right | Hirose FH26W-39S-0.3SHW(60) | [B to A](../../docs/boards.md#b-to-a-one-flex-per-camera) |
| J8 | Thermal core | Hirose FH26W-39S-0.3SHW(60) | [Thermal core to A](../../docs/boards.md#thermal-core-to-a) |

The nets from J6 and J7 are called `CSI_L_D0` to `D3` and `CSI_R_D0` to `D3` after their places on the plug. Board B puts the sensor's lanes on them in another order, each pair with P and N exchanged
(D-114): [`lanes.csv`](../../gateware/boards/lanes.csv) says what arrives at which of the FPGA's pins.

`POD_x_EN` (pin 1 to each screen) starts and stops the screen's supplies on board D. Raise `POD_L_PWR` and `POD_R_PWR` **before** `PWR_EN`. Then the 5.3 V fill the
store of each screen board while they rise, with *0.2 A* and at first *up to 1.5 A for half a millisecond*. Raised later, they would find the full 5.3 V, and up to *2.9 A* would flow, more than
a part on board D bears ([its page](../display-board/README.md#the-switch-before-the-store)). Raise `POD_x_EN` 0.5 s after `SYS_PG`, and keep `VPOD` on for 0.5 s after it goes
low. A plug pulled in between is board D's to survive ([its page](../display-board/README.md#circuit)).

Keep the cameras' 3.8 V on for 0.2 s after `CAM_x_EN` goes low, and hold a camera's `INCK`, `XVS`, `XHS`, `XCLR` low until it is on. Before it is loaded the FPGA can't do that,
so board B pulls these four and `CAM_x_EN` down with 2.2 kΩ (D-105).

### Microcontroller pins

| Function | Pins |
|---|---|
| Buttons 1, 2, 3 | PC13, PC14, PC15 |
| Flood level, spot level, arm; LED temperature | PB0, PB1, PB2; PA0 |
| `PWR_EN`, `SYS_PG`, multiplexer status | PC4, PF1, PF0 |
| Battery and USB voltage | PA1 (100k over 40k2), PA3 (100k over 100k) |
| Screen supplies left, right; thermal core; USB select | PC10, PC11; PB6; PB9 |
| FPGA: `CRESET_N` (open drain), `CDONE`, SPI, interrupt, UART | PA8, PA2, PA4-PA7, PB10, PA9 and PA10 |
| FPGA JTAG: TMS, TCK, TDO, TDI, each with the chip's own pull-up while the FPGA works | PA15, PB3, PB4, PB5 |
| Motion sensor: SPI, interrupt | PB12-PB15, PB11 |
| Battery gauge `SCL`, `SDA` | PC6, PB7 |
| USB; debug | PA11, PA12; PA13, PA14, PG10, PB8 on test pads |

- **`SYS_PG` and `CDONE` stand at 1.8 V when they are high.** An input at 3.3 V needs [at least 1.9 V](https://community.st.com/stm32-mcus-products-25/stm32g4-i-o-input-high-level-voltage-129545) for that. PF1 and PA2
  can measure voltages too, so [the firmware](../../firmware/README.md#traps) does that instead of reading them (2026-12-23). Nothing on the board changes.
- **`CRESET_N`** stays low until 6 ms after `SYS_PG`, because Efinix wants 4.5 ms from the FPGA's last supply to its loading. It goes low again before `PWR_EN` does (D-106).
- **`USB_SEL`** leads the USB-C socket to the thermal core while the goggle runs and 4.4 to 5.1 V stand at the socket, for FLIR's own software, and to the microcontroller otherwise.

## The memory lines at full speed

Efinix asks for 40 ohm lines and 80 ohm pairs to the memory. Board A has room only for narrower ones: *51 to 66 ohm*, and pairs of *85 to 95 ohm*.
[`membus.py`](../tools/membus.py) works out from the routed copper whether that does: every track, via and neighbour of the bus as one network, and for each
line the worst picture that any pattern of bits can give ([settings, with their sources](main-board.membus.toml), [record](main-board.membus)).

**By this calculation it works at the full 2.5 Gbit/s.** One bit lasts 400 ps, one command 800 ps:

| | Tightest line | Its worst eye | A whole byte at once | The memory takes | Left | Asked |
|---|---|---|---|---|---|---|
| Writing | `DMI1_B` | *286 ps, 309 mV* | *202 ps* | 100 ps, 140 mV | *102 ps* | 60 ps |
| Reading | `DMI1_B` | *288 ps, 309 mV* | *204 ps* | 120 ps | *84 ps* | 60 ps |
| Commands | `CA3` | *574 ps, 332 mV* | *468 ps* | 240 ps, 155 mV | *228 ps* | 120 ps |

![The tightest line with random bits on all lines, blue; the worst any bits can do, orange; what the memory takes, grey](main-board.membus/eyes.png)

![When each line is open in the worst case, writing. Grey: when the whole byte is](main-board.membus/windows.png)

What is left is for the FPGA's own jitter and for the strobe's place in the eye. It is counted for a byte that is timed as a whole. Efinix's
[debug tool](https://www.efinixinc.com/docs/an056-using-the-lpddr4-debug-tool-v2.3.pdf) finds a window for every single line; if its controller uses them, *186 ps* are left
when writing and *168 ps* when reading. The strobes swing by *651 mV* and the clock by *560 mV*, where the memory asks for 340 and 360.

- **Wider lines wouldn't help much.** With 40 ohm lines three widths apart, as Efinix asks, *130 ps* would be left instead of 102.
- **The memory's termination has to be on.** Efinity starts with it off, and then only *36 ps* are left when writing, less than the 60 that we ask. In its
  [memory settings](https://www.efinixinc.com/docs/titanium-interfaces-ug-v8.0.pdf) (tables 39 and 40): the FPGA's DQ drive strength 40 ohm, up and
  down (it starts at 48); its DQ pull-down termination 48 ohm (starts at 60); the memory's DQ termination RZQ/5 and its CA termination
  RZQ/2 at both channels (both start at *Disable*); its pull-down drive strength RZQ/6 (as it starts).
- **Slower leaves more:** *177 ps* when writing at 2.0 Gbit/s, *288 ps* at 1.6. Noise reduction, all that uses the memory (D-75), needs a fraction of what the bus carries.
  From the 27 MHz clock it runs at 2.484 Gbit/s, which leaves a few picoseconds more than the table.
- **It is not the last word** (Q-58). What is inside the chips was taken from data sheets or guessed, and noise on the supplies is not in
  it. The guess that matters most is the FPGA's pin capacitance, 2 pF at most: with 3 pF only *50 ps* would be left when writing. Slower
  edges or a longer way inside its package change the result by *8 to 14 ps*.

## Before it is ordered

- **The converters can't be bought today.** DigiKey had no TPSM82903SISR on 2026-12-22: 842 expected on 6 May 2027, 26 weeks lead time.
  Only U7 (core, *2.5 A*) needs 3 A. The [TPSM82902](https://www.ti.com/product/TPSM82902) for 2 A has the same pads and does at the
  other six places: [DigiKey](https://www.digikey.ca/en/products/detail/texas-instruments/TPSM82902SISR/17394943) expects 355 on 4 March
  2027 and 2,645 on 16 February 2028. `fab-rules.toml` allows it there and not at U7.
- **The pod cable's wires are thin**, AWG 40. +5.3 V has had three contacts since 2026-12-23, 0.2 A each at most. [I-PEX](https://www.i-pex.com/sites/default/files/downloads/pdf/PRODSPEC_CABLINE-CA_II_PRS-2163-13EN.pdf) allows 0.3 A
  with just this wire. Measure how warm the cable gets on the first one (Q-59).
- **The fab's engineers should look at** the 0.15 mm holes in a 1.6 mm board and at the 0.08 mm lines (Q-56). JLCPCB's [limits](https://jlcpcb.com/capabilities/pcb-capabilities) name such holes for boards of many layers, but say nothing of how deep they may be. It makes such lines
  [only in the fan-out of a BGA](https://jlcpcb.com/help/article/bga-design-guidelines---pcb-layout-recommendations-for-bga-packages), and that is where they are, but for ten places at the contacts of J6 and J7, 0.24 mm long each, eight on the back and two inside. The layers and copper weights are its own,
  read from its calculator on 2026-12-25.
- **Order the precision impedance test.** The free one [only checks ±20 %](https://jlcpcb.com/help/article/multi-layer-pcb-standard-laminated-structures), and the lines to the cameras, the screens and the memory need ±10 %.
- **The core's current is a guess** until the gateware has been through Efinity's power tool (Q-57).
- **Heat**: at full load on the bench the board needs a small fan. In the goggle U1, U2 and the six converters U6, U7, U9 to U12 lie against the housing with
  soft pads ([which](../../docs/mechanical.md#how-the-soft-pads-are-squeezed), D-119). On the hottest day the housing stands at 74 °C, and the board is warmer still: *87 °C* at its hottest converter, where we allow 105. The parts that are made for
  85 °C, J2, J7, U3 and U20 among them, stay at *82 °C* or below. [`padheat.py`](../tools/padheat.py) works that out, with the heat flowing both ways through each padded chip. Without the pads on U6, U10
  and U12, as in the model's v0.14, U6 would have *103 °C* and J7 *92* (Q-60). Nothing under those
  faces may get taller: 2.1 mm over U1, 1.8 mm over U2, 2.35 mm over the converters.
- **The memory bus is off Efinix's guide in its line widths.** It works [in our own calculation](#the-memory-lines-at-full-speed). Repeat
  that with the makers' models before an order (Q-58). Efinix keeps its own [in the support centre](https://www.efinixinc.com/docs/titanium-interfaces-ug-v8.0.pdf), which needs a free account, as Efinity does.

## Bring-up order

1. No cables fitted. 8 V, current limited to 0.1 A, at J1: +3V3 only, at 3.36 to 3.44 V. Program U4 on TP11 to TP14 ([how](../../firmware/README.md#build-it-try-it-load-it)).
   Not 5 V: anything between 3.5 and 5.5 V at J1 looks like the update adapter, and the loader waits for a computer (D-91).
2. Raise `PWR_EN`, with `CRESET_N` low. Check +0V95, +0V85, +1V8, +3V3_FPGA, +1V1, then +5V3 and +3V8, in that order, on TP3 to TP9.
3. `CRESET_N` high. FPGA over JTAG (TP15 to TP18), whose lines U4 pulls up meanwhile: read its ID, load a design that blinks, then write U3: the first design at its beginning, before the housing is closed.
4. LPDDR4 with Efinix's memory test, first at half speed, with the terminations [as calculated](#the-memory-lines-at-full-speed). Then its
   debug tool at full speed: the window of every line belongs next to the calculated one.
5. A screen, then a camera, each with its supply measured before the cable goes in. The thermal core comes last, and not before
   board C's bench tests have passed. First put 3.3 ohm across C1 on the flex for
   a moment, as much as the core takes while its shutter moves: at least 3.18 V must be left there.
6. Before the board goes into the housing, measure how high U1, U2, U6, U7 and U9 to U12 stand above it, and cut their pads by that.

## Possible sources

Distributors that normally carry these makers. Stock and price were not checked, and nothing was ordered.

| Refs | Part | Maker | Look at |
|---|---|---|---|
| U1 | TI180J484I3 | Efinix | DigiKey |
| U2 | IS43LQ32256B-053BLI | ISSI | DigiKey, Mouser |
| U3 | W25Q128JWPIQ | Winbond | DigiKey, Mouser, LCSC |
| U4, U5, U21 | STM32G474CEU6, LSM6DSV16XTR, USBLC6-2SC6 | STMicroelectronics | st.com, DigiKey, Mouser |
| U6-U12 | TPSM82903SISR | Texas Instruments | ti.com, DigiKey, Mouser |
| U13-U20, U22, U23 | TPS2121RUXR, TPS22919DCKR, TPS22918DBVR, SN74LV1T125DCKR, TS3USB30ERSWR, LMK1C1102PWR, TPD2E2U06DRLR | Texas Instruments | ti.com, DigiKey, Mouser |
| J1 | 78171-5006 | Molex | DigiKey, Mouser |
| J2 | USB4105-GF-A | GCT | DigiKey, Mouser |
| J3, J6-J8 | FH12-20S-0.5SH(55), FH26W-39S-0.3SHW(60) | Hirose | DigiKey, Mouser |
| J4, J5 | 20682-030E-02 | I-PEX | DigiKey, Mouser |
| X1 | SG-210STF 27.0000ML3 | Epson | DigiKey, Mouser |
| Passives | ERJ-2RKF, ERA-2A, RG1005, GRM and BLM series | Panasonic, Susumu, Murata | DigiKey, Mouser, LCSC |

Every symbol carries its `MPN` and `Manufacturer`.

### Parts that did not come from the part importer

`kicad-part-importer` needs a vendor's CAD zip, and the sites that have them can't be reached from where this board was drawn. These
footprints were drawn by script instead, and are to be replaced by, or compared with, the vendor's when a zip is at hand.

| Refs | Footprint from | Vendor zip |
|---|---|---|
| U6-U12, U13, U14-U16 and U18, U17, U22, U5 | TI's and ST's data sheets, or KiCad's own library | Exists: TPSM82903SISR, TPS2121RUXR, TPS22919DCKR, TPS22918DBVR, LMK1C1102PWR, LSM6DSV16XTR |
| U1 | KiCad's own 484-ball footprint (18 x 18 mm, 0.8 mm), pads changed for vias; ball names from Efinix's pin table | None found |
| U2 | KiCad's 200-ball footprint (10 x 14.5 mm, 0.8 x 0.65 mm), pads changed for vias; ball names from the JEDEC 200-ball map. Both agree with ISSI's data sheet | None found |
| J4, J5 | I-PEX's [drawing 20682, sheet 5](https://www.i-pex.com/sites/default/files/downloads/pdf/2D_CABLINE-CA_II_RECEPTACLE_20682.pdf), every pad | None found |
| J1 | KiCad's 5-way Pico-EZmate, one pitch wider | None found |

What each footprint was compared with is in [`CHECKED.md`](../lib/CHECKED.md). None is open. Pin 1, entry side and contact
side of every cable connector were compared with the makers' drawings too, and every net lands on the right pin at the other board.

X1 stands on KiCad's footprint for ECS's 2520MV, which the board had before. KiCad's own for the Epson part has the same four pads in the same order, *0.08 mm* off
at most, and the part's terminals lie on ours. ECS makes the same clock for it too, ECS-2520MVLC-270-BN-TR.

U1, U2, U4, U20, X1, the converters, U13, J1, J4 and J5 have plain boxes of the right size as 3D models, because their makers' models may not
be passed on or don't exist.

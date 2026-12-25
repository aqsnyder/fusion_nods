# Screen board (board D)

One behind each 1.03 inch micro-OLED. It joins the screen's 81-way tail to the pod cable from board A and makes the
screen's supplies from 5 V. When a plug is pulled while the picture runs, it takes them down in the right order from its own store.

**Revision 0.1 is a draft, drawn and routed. Nothing has been ordered.**

![Front with all parts, bare back, drawn by KiCad](../../docs/assets/img/boards/display-board.png)

| | |
|---|---|
| Size | 33.4 x 34.1 mm, with a notch above for the screen's tail and one below for the pod cable, 4 layers, 0.8 mm |
| Layers | Front: all parts. L2 ground. L3 ground under the DSI pairs, +5 V beside and below them. Back: DSI pairs and signals, no parts |
| Fab profile | `pcbway-standard` (0.15 mm track and gap, 0.5/0.2 mm vias), 100 ohm pairs on the back over L3 |
| Checks (2026-12-25) | ERC and DRC: no errors, every net connected, layout matches schematic. `fab.py verify` and `check` pass |
| kicad-physics, [records](display-board.physics) | All pass. Pairs 98 ohm along the board and 111 ohm for the last *5 mm*, where their halves part to reach J1 (target 100). Ground under them all the way. Converter loops 0.4 to 1.1 nH, supply drops 1 to 14 mV. Heat: see below |
| kicad-spice, [records](display-board.spice) | The supplies' order is right in all ten cases, a pulled plug and a pulled cable among them, with stand-in models: see Simulation below |
| kicad-assembly, [drawings](assembly) | Assembly drawing and pick list: 94 parts, all on the front |
| kicad-fab-package | `kicad-macrofab-bom` and `--fab auto` build the PCBWay package from the commit with no failed check |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass for the whole library. No part was imported: I-PEX offers a 3D model of J1 but no KiCad footprint, so its pads are drawn from the maker's drawing |

Everything here is generated: see [`gen/README.md`](gen/README.md).

## Circuit

- **Order of the supplies.** The screen can be damaged if its supplies come in the wrong order. A sequencer (U1,
  LM3880) does it without firmware: when `POD_EN` rises it starts 1.8 V, +5.9 V and -4.5 V in steps of 30 ms, and
  takes them back in reverse when `POD_EN` falls. Reset (U5, U6) leaves low only when all three are up, `POD_EN` is
  high and board A releases `POD_RESET`.
- **1.8 V.** TPS62A01A buck.
- **+5.9 V.** The screen accepts only 5.8 to 6.0 V. A boost (U3, TLV61046A) makes 6.6 V and a 1 % regulator (U4,
  TLV767) takes it to 5.89 V, 5.82 to 5.96 V with all tolerances.
- **-4.5 V.** A charge pump with its own regulator (U7, LM27761). It has no inductor, so it is low and quiet, but it
  can give only what comes in, less *about 0.45 V* at full load.
- **A pulled plug.** The cable's 5 V comes in through U10 (NID5100), a switch that lets no current back out, into the store C60 and C61,
  440 uF. U8 (TPS3808) watches the cable's side. When it falls under 4.36 V, U8 pulls reset low, switches the -4.5 V supply off and lets Q3
  empty it. U9 does the same with +5.9 V 2.2 to 2.9 ms later, through Q4. The store holds the 1.8 V up beyond that. It works alone,
  without firmware, for the battery plug, for the pod cable and for a 5 V that board A switches off too early.
- **I2C** passes through Q1 and Q2 only while the screen has its 1.8 V, so board A may keep its pull-ups on.
- **DSI.** Two ports of four lanes and a clock, straight through, no crossings.

## The screen's tail (J2, JAE FF0881SA1, 81 way, 0.2 mm)

J2 opens to the board's top edge. The tail comes over the notch there with its contacts toward the board, and contact n touches finger
n. For that the screen stands upside down in the pod, with its tail leaving at the top, so **the screen must be set to turn the picture
by 180 degrees** (both of its scan directions reversed).

In front of J2 the tail lies 0.3 mm above the board, 17.7 mm wide. Nothing may stand there, from J2 to the top edge.

## Cable to board A (J1, I-PEX CABLINE-CA II 20682-030E-02, 30 way, 0.4 mm)

Pin n here is pin 31 - n on board A.

| Pin here | Net | Pin here | Net |
|---|---|---|---|
| 1 | `POD_SCL` | 7 to 8 | DSI port 2, D2 |
| 2 | `POD_SDA` | 9 | GND |
| 3, 4, 5 | `+5V_IN` | 10 to 17 | DSI port 2: D1, clock, D0, D3 |
| 6 | `POD_RESET` in, 1.8 V, high = run | 18 to 21 | DSI port 1: D2, D1 |
| 30 | `POD_EN` in, 1.8 V, high = supplies on | 22 | GND |
| | | 23 to 26 | DSI port 1: clock, D0 |
| | | 27 | GND |
| | | 28, 29 | DSI port 1, D3 |

N is on the lower number of every pair here, so P is on the lower number at board A. `python3 gen/design.py` prints the table pin
by pin. The shell is ground and carries most of the return current.

**Three contacts carry the 5 V**, 0.19 A each, because the ready-made cable has AWG 40 wires. The frame signal gave up its place for the
third: no board needs it, and its test point `GPIO` stays here.

The two tracks of a pair differ by up to *6 mm*, 34 ps, because of the two rows of J2 and the two sides of J1. At 0.9 Gbit/s that is
3 % of a bit.

## What board A must do

- Give 5.3 V (5.15 to 5.5 V) at up to 0.6 A. The board works from 4.75 V, but then the negative supply sags to
  *-4.2 V* on an all-white picture at full brightness. That is still inside the -4 to -5.5 V the sellers publish.
- Never exceed 5.5 V.
- Switch the two pods on one after the other. Each draws *about 1.5 A for 2 ms* while its store fills; board A's load switches hold it there.
- Raise `POD_EN` 0.5 s after the 5 V. It counts only once U8 has seen the 5 V stand for 0.18 to 0.42 s.
- After a dip under 4.36 V the screen has shut itself down and lost its settings: take `POD_EN` low, wait 0.5 s, start it anew.
- Take `POD_EN` low before switching the 5 V off. A pulled plug doesn't damage the screen, but an orderly end is kinder to it.

## First power-up

1. No screen fitted. Current limit 0.2 A, so the store fills slowly. Raise `POD_EN` 0.5 s later. Check TP `1V8` 1.80 V, `AVDD` 5.82 to 5.96 V, `AVEE`
   -4.4 to -4.6 V, in that order, 30 ms apart. `SCR_RESET` follows *about 25 ms* after AVEE.
2. Lower `POD_EN`. Check the reverse order, and that each rail is below 0.3 V before the next one falls.
3. Repeat with 0.18 A drawn from AVDD and AVEE. AVEE must stay below -4.0 V at the lowest cable voltage.
4. With the same loads, pull the 5 V while the supplies run, five times, and look at all of them with a scope: reset low and AVEE at
   ground at once, AVDD down 2 to 3 ms later, and 1.8 V still up when AVDD has reached ground.
5. Only then fit the screen, with the power off. Its contacts face the board.

## Simulation

`display-board.spice.toml` runs the whole chain from `POD_EN` to the three supplies and the reset, up and down again. The
models in `spice-models/` are our own averages of the chips, from their datasheets: they show order and timing, not ripple
or stability, and the screen is three resistors.

| Case | Result |
|---|---|
| All white, 5.3 V from the cable | 1.8 V, AVDD, AVEE and then the reset, 30 ms apart. Reverse order on the way down |
| All white, 4.75 V | The same. AVEE is -4.3 V |
| Dark screen, 5.3 V | The same. AVEE still has *0.1 V* left when AVDD is switched off |
| Dark screen, 5.5 V, sequencer 15 % fast | The same. *0.2 V* left on AVEE |
| All white, sequencer 15 % slow | The same |
| Battery plug pulled, all white | Reset falls and AVEE goes off 0.2 ms after the pull, AVDD 2.7 ms later. 1.8 V stands *5 ms* longer than AVDD |
| Battery plug pulled, dark screen | The same order. 1.8 V stands longer still |
| Battery plug pulled, battery nearly empty (6.0 V), all white | The same as with a full one |
| Pod cable pulled at 4.75 V, all white | The tightest case: 1.8 V stands *2.5 ms* longer than AVDD, and the store still holds 2.9 V, where U2 needs 2.7 V |
| Battery plug bounces | Down in order at the first bounce. It stays down for at least 0.18 s, then starts anew in order, if board A still holds `POD_EN` high |

The pulled cases put board A behind the cable, with its battery, its other loads and its 5.3 V converter, and take the store 20 % under
its nominal value. What the screen draws while reset is low is not stated anywhere: it is taken as 0.2 A at 1.8 V and 30 mA from AVDD.

The dark cases take 5 mA from AVDD and from AVEE for the screen, which is a guess: step 2 of the first power-up measures it.

## Heat

The converters lose about *0.5 W* on an all-white picture at full brightness, 0.24 W on an ordinary one. Estimates by
`kicad-physics`, without the screen's own 1.6 W:

| Case | Hottest |
|---|---|
| 40 % average picture, still air at 40 C | 69 C |
| All white without end, still air at 40 C | 86 C |
| All white without end, soft pads on the back to a pod at 64 C (24 C above still air, *estimate*) | 81 C |

The [calculation of the whole goggle](../../mechanical/heat/README.md) came later. It puts the pods *24 C* above still air with a night picture and *32 C* with an all-white one, so the
last case would be *8 C* warmer. Before that the firmware dims the screens.

The screen's aluminium carrier has three ribs that press soft pads (t-Global TG-A6200, 0.8 mm squeezed) on the bare back,
behind U3 and L2, behind U7 and behind U4 (CAD model v0.7). They carry about *0.7 W/K*. The case takes a seventh of that,
100 W/m2K averaged over the face. Keep the back free of parts and test points there: x 11.2 to 16.5 mm with z -11.7 to
-5.5 and 3.5 to 9.1, and x -16.5 to -11.2 with z 3.5 to 9.1, from the eye axis, x to the wearer's left, z up.

## Choices

Aaron confirmed all of them on 2026-12-23.

| ID | Choice | Why |
|---|---|---|
| D-50 | The order of the screen's supplies is fixed in hardware by a sequencer, started by one new wire, `POD_EN`, on pin 1 of board A's connector | A firmware or FPGA fault cannot damage the screen |
| D-51 | +5.9 V by a boost and a linear regulator, -4.5 V by a regulated charge pump, instead of one split converter | One inductor instead of three, the only layout that fitted. Quieter supplies. Loses 0.13 W in the regulator |
| D-52 | Both DSI ports are wired, with lanes in the screen's own order | No crossings. The FPGA reorders lanes |
| D-53 | Pod supply of 5.3 V instead of 5.0 V | Keeps the negative supply regulated at full brightness |
| D-71 | The board shuts its screen down by itself when its 5 V goes away: a store of 440 uF, U10, two supervisors, two transistor pairs. The third 5 V contact takes the frame signal's place | The battery plug can be pulled at any moment (D-57). Firmware on board A has no time for it and dies with the supply |

## Open questions

| ID | Question | Closes it |
|---|---|---|
| ~~Q-65~~ | ~~J1's footprint~~ | **Answered 2026-12-22:** drawn from I-PEX drawing 20682, revision 20, and checked against I-PEX's 3D model |
| Q-66 | Is -4.5 V enough for full brightness? The sellers allow -4 to -5.5 V. An older data sheet suggests this value | Measure brightness against AVEE on the first screen |
| Q-67 | Which pad carries the frame signal? The general purpose pin is the likely one. It ends at the test point `GPIO`; no board needs it | Initialisation code from the seller, or a scope |
| Q-68 | The pairs' impedance is an estimate for 0.12 mm between back and L3 | The fab's own stack, at order |
| ~~Q-69~~ | ~~J2's opening and its numbering~~ | **Answered 2026-12-22** from JAE's sheet MB-0202-2: both were the wrong way round in the first layout and are corrected. A real tail is still to be tried in a real connector before boards are ordered |

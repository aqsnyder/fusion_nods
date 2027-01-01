# Screen board (board D)

One behind each 1.03 inch micro-OLED. It joins the screen's 81-way tail to the pod cable from board A and makes the
screen's supplies from 5 V. When a plug is pulled while the picture runs, it takes them down in the right order from its own store.

**Revision 0.1 is a draft, drawn and routed. Nothing has been ordered.**

![Front with all parts, bare back, drawn by KiCad](../../docs/assets/img/boards/display-board.png)

| | |
|---|---|
| Size | 33.4 x 34.1 mm, with a notch above for the screen's tail and one below for the pod cable, 4 layers, 0.8 mm |
| Layers | Front: all parts. L2 ground. L3 ground under the DSI pairs, +5 V beside and below them. Back: DSI pairs and signals, no parts |
| Fab | [JLCPCB's JLC04081H-3313](../tools/stackups.py), 1 oz of copper outside, 0.5 oz inside (D-116). Rules `jlcpcb-multilayer`: 0.15 mm track and gap, 0.5/0.2 mm vias. Also passes `pcbway-standard`. 100 ohm pairs on the back over L3 and on the front over L2 |
| Ground to the housing | By the heads of the four screws, 3.2 mm wide, on pads of 2.5 mm. The solder mask is open to 3.4 mm round them, else the heads would rest on it (D-118). Off centre a head gets to 1.77 mm from a hole's middle. The next other copper, the line `RUN` beside H3, lies at 1.83 |
| Checks (2027-01-01) | Laid out anew for a switch with a limit, five smaller capacitors and a thermometer (D-144). ERC and DRC: no errors and no warnings, every net connected, layout matches schematic. `fab.py verify` and `check` pass. No via's hole opens in a soldered pad ([`holes.py`](../tools/holes.py)). The screws' pads are 2.5 mm wide and end 0.25 mm from the edge. At 2.7 mm it was 0.15, where JLCPCB wants [0.2](https://jlcpcb.com/capabilities/pcb-capabilities), and KiCad's check passes over such pads: a rule of our own looks at them now |
| kicad-physics, [records](display-board.physics) | All pass. Pairs 93 ohm where their halves run side by side, 103 where they part to reach a connector (target 100). Ground under them all the way. Converter loops 0.3 to 1.0 nH, supply drops 2 to 19 mV. Heat: see below |
| `padheat.py`, [record](display-board.pads) | On the hottest day in the goggle, with a night picture, every part stays within what its maker allows. U7 comes nearest, *77* of 85 C: see [Heat](#heat) |
| kicad-spice, [records](display-board.spice) | All fourteen cases pass, with stand-in models: the supplies' order is right, also when a plug or the cable is pulled. The store fills gently, a short behind its switch leaves the other eye alone, and an FPGA without its design can't start a screen. See Simulation below |
| kicad-assembly, [drawings](assembly) | Assembly drawing and pick list: 104 parts, all on the front |
| kicad-review, [notes](display-board.review.toml) | Nothing grave. 5 notes on what a reviewer should look at, each at its part |
| kicad-fab-package | `kicad-macrofab-bom` and `--fab auto` build the JLCPCB package from the commit with no failed check. One warning stays: no part has an LCSC number |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass for the whole library. No part was imported. The pads of J1 and of U10 are drawn from their makers' drawings: I-PEX has no KiCad footprint, and KiCad's library none for U10 |

Everything here is generated: see [`gen/README.md`](gen/README.md).

## Circuit

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/display-board_architecture.svg)

- **Order of the supplies.** The screen can be damaged if its supplies come in the wrong order. A sequencer (U1,
  LM3880) does it without firmware: when `POD_EN` rises it starts 1.8 V, +5.9 V and -4.5 V in steps of 30 ms, and
  takes them back in reverse when `POD_EN` falls. Reset (U5, U6) leaves low only when all three are up, `POD_EN` is
  high and board A releases `POD_RESET`: [when that is](#when-the-reset-goes).
- **1.8 V.** TPS62A01A buck.
- **+5.9 V.** The screen accepts only 5.8 to 6.0 V. A boost (U3, TLV61046A) makes 6.6 V and a 1 % regulator (U4,
  TLV767) takes it to 5.89 V, 5.82 to 5.96 V with all tolerances.
- **-4.5 V.** A charge pump with its own regulator (U7, LM27761). It has no inductor, so it is low and quiet, but it
  can give only what comes in, less *about 0.45 V* at full load.
- **A pulled plug.** The cable's 5 V comes in through U10 (TPS259472A), a [switch](#the-switch-before-the-store) that lets no current back out, into the store C60 to C64,
  500 uF. U8 (TPS3808) watches the cable's side. When it falls under 4.36 V, U8 pulls reset low, switches the -4.5 V supply off and lets Q3
  empty it. U9 does the same with +5.9 V 2.2 to 2.9 ms later, through Q4. The store holds the 1.8 V up beyond that. It works alone,
  without firmware, for the battery plug, for the pod cable and for a 5 V that board A switches off too early.
- **I2C** passes through Q1 and Q2 only while the screen has its 1.8 V, so board A may keep its pull-ups on.
- **Warmth and damp.** U11 (Sensirion SHT40, [data sheet](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf)) hangs on the screen's two I2C wires and has power while the screen has its 1.8 V. It stands at the
  edge, 25 mm from the switching converters, and tells the firmware [how warm the screen is](#heat) (D-134) and how damp the pod (D-135). On its top is a hole, and its
  maker wants [no washing, no coating and no solvent](https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf) near it. So polyimide tape covers it until the [silicone in the pod](../../docs/mechanical.md#glue-sealant-and-grease) has set.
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
- Raise `POD_EN` 0.5 s after the 5 V have begun to rise. It counts only *0.2 to 0.47 s* after they stand: U10 lets them in, then U8 waits for 0.18 to 0.42 s. While the FPGA has no design yet it pulls `POD_EN` up
  by itself, by 18 to 47 k. R1 and R16 keep that at *0.76 V* at most, where U1 begins at 1.0 to 1.4 V.
- Let `POD_RESET` go 155 ms after `POD_EN` or later, and say nothing to the screen for 25 ms after that: it loads its own settings first.
- Keep the DSI lanes at 0 V until the screen's supplies are there, 104 ms after `POD_EN` at the latest.
- After a dip under 4.36 V the screen has shut itself down and lost its settings: take `POD_EN` low, wait 0.5 s, start it anew.
- Take `POD_EN` low before switching the 5 V off. A pulled plug doesn't damage the screen, but an orderly end is kinder to it.

## First power-up

1. No screen fitted. Current limit 0.3 A: the store takes *0.1 A* for *30 ms*. Raise `POD_EN` 0.5 s later. Check TP `1V8` 1.80 V, `AVDD` 5.82 to 5.96 V, `AVEE`
   -4.4 to -4.6 V, in that order, 30 ms apart. `SCR_RESET` follows *about 15 ms* after AVEE, and never less than 5.
2. Lower `POD_EN`. Check the reverse order, and that each rail is below 0.3 V before the next one falls.
3. Repeat with 0.18 A drawn from AVDD and AVEE. AVEE must stay below -4.0 V at the lowest cable voltage.
4. With the same loads, pull the 5 V while the supplies run, five times, and look at all of them with a scope: reset low and AVEE at
   ground at once, AVDD down 2 to 3 ms later, and 1.8 V still up when AVDD has reached ground.
5. Only then fit the screen, with the power off. Its contacts face the board.

## When the reset goes

The screen may leave its reset only when all three supplies stand, and after a pulled plug it has to be back in reset before they return. A capacitor does
both. When the sequencer switches the -4.5 V on, R4 and R5 begin to fill C3, and U6 lets go of the reset when it is *a third* full. When the -4.5 V is
switched off, R5 empties it again.

| | Fastest | As a rule | Slowest |
|---|---|---|---|
| After `POD_EN`: the -4.5 V is switched on | 77 ms | 90 ms | 104 ms |
| It stands ([figure 5-10](https://www.ti.com/lit/ds/symlink/lm27761.pdf)) | | *0.5 ms* later | |
| U6 lets go of the reset | 82 ms | 105 ms | 148 ms |
| After a pull: C3 is empty enough for U6 to hold the screen in reset again | | 48 ms | 101 ms |
| After a pull: the supplies may come back (U8) | 180 ms | 300 ms | 420 ms |

The outer columns have every part at its maker's limit at once: the sequencer 15 % off, C3 10 % and as much as heat and cold take from it, U6's two
thresholds, and the 5 uA that may flow at its input.

Until 2026-12-25 C3 had 1 uF and R5 100 k. Then the reset went after *130 ms* as a rule and 224 at most, and the firmware spoke to the screen after 125: it
would have stayed dark. And C3 needed up to *340 ms* to empty, longer than the supplies stay away after a loose plug. With 5 uA through 100 k U6 might never have
switched back at all (D-111).

## The switch before the store

U10 is TI's [TPS259472A](https://www.ti.com/lit/ds/symlink/tps25947.pdf). It lets the 5 V of the cable up slowly, holds their current, and lets nothing back out (D-144).

| | As a rule | At its limits |
|---|---|---|
| It fills the store in | *30 ms*, with *0.1 A* | *18 to 84 ms*, with *0.19 A* at most |
| The most that it lets through (R35) | 1.0 A | 0.85 to 1.15 A |
| Something behind it is shorted | 2 A for an instant, then *0.5 A* until it is too hot. It lets go and tries again every 0.1 s | |
| It switches on, and off (R33, R34) | 4.3 V, 3.9 V | 4.2 to 4.4 V, 3.8 to 4.0 V |
| It stops a current that flows back within | 1 us | |
| Board A's supply fails and the battery's 8.4 V come: behind U10 stand | 5.7 V | 6.2 V |

So the 5 V may come as suddenly as they like. In the simulation the pod cable is plugged in while they are on: *0.19 A* flow, and the 5.3 V of board A, which feed the
other eye as well, stay over *5.2 V*. **On the bench plug it in with its 5 V off all the same,** else the lines of the picture reach the screen before its supplies.

**C67 keeps U10 on** for *1 ms* or more after the cable has gone. U10 sees that the 5 V fall about as quickly as U8 does, 25 to 64 us against 30. If it alone saw a short dip, it would
let go and take 30 ms to come back, and the screen's supplies would run out in no order. Now U8 always speaks first.

One thing it can't help: a short on this board itself. U8 looks at the side of the cable and doesn't see it.

Until 2027-01-01 a switch without a limit of its own stood here, with 440 uF behind it where its maker recommends 100 at most. So the 5.3 V had to come up slowly, with the pods'
switches closed before them (D-113). Board A and the firmware still do that. What the first board really draws: Q-102.

## Simulation

`display-board.spice.toml` runs the whole chain from `POD_EN` to the three supplies and the reset, up and down again. The
models in `spice-models/` are our own averages of the chips, from their datasheets: they show order and timing, not ripple
or stability, and the screen is three resistors.

| Case | Result |
|---|---|
| All white, 5.3 V from the cable | 1.8 V, AVDD, AVEE and then the reset, 30 ms apart. Reverse order on the way down |
| All white, 4.75 V | The same. AVEE is -4.3 V |
| Dark screen, 5.3 V | The same. AVEE still has *0.1 V* left when AVDD is switched off |
| Dark screen, 5.5 V, sequencer 15 % fast, and all that holds the reset too | The same. The reset goes *5 ms* after AVEE is switched on. *0.2 V* left on AVEE |
| All white, sequencer 15 % slow, and all that holds the reset too | The same. The reset goes 148 ms after `POD_EN` |
| Battery plug pulled, all white | Reset falls and AVEE goes off 0.2 ms after the pull, AVDD 2.8 ms later. 1.8 V stands *5 ms* longer than AVDD |
| Battery plug pulled, dark screen | The same order. 1.8 V stands longer still |
| Battery plug pulled, battery nearly empty (6.0 V), all white | The same as with a full one |
| Pod cable pulled at 4.75 V, all white | The tightest case: 1.8 V stands *2.1 ms* longer than AVDD. When AVDD has gone the store still holds *3.2 V*, and U2 needs 2.7 |
| Battery plug bounces, with U8 as quick and C3 as slow as they may be | Down in order at the first bounce. It stays down for at least 0.18 s, then starts anew in order, if board A still holds `POD_EN` high. U10 lets *0.9 A* through at most |
| The store fills, 20 % over its name and as quickly as U10 may let it | *0.19 A* at most, and nothing else starts |
| The pod cable is plugged in with its 5 V on, the same store | *0.19 A* too. Board A's 5.3 V stay over *5.2 V* |
| A short behind U10 | *2 A* for an instant, *0.5 A* from 1 ms on. Board A's 5.3 V stay over *4.8 V*, so the other eye's U8 stays calm |
| The FPGA has no design yet and pulls `POD_EN` up as hard as it can | *0.76 V* at U1's input: nothing starts. With its design the screen starts as ever |

The pulled cases put board A behind the cable, with its battery, its other loads and its 5.3 V converter, and take the store 20 % under
its nominal value. What the screen draws while reset is low is not stated anywhere: it is taken as 0.2 A at 1.8 V and 30 mA from AVDD.

The dark cases take 5 mA from AVDD and from AVEE for the screen, which is a guess: step 2 of the first power-up measures it.

## Heat

The converters lose about *0.5 W* on an all-white picture at full brightness, 0.26 W on an ordinary one. Estimates by
`kicad-physics`, without the screen's own 1.6 W:

| Case | Hottest |
|---|---|
| 40 % average picture, still air at 40 C | 68 C |
| All white without end, still air at 40 C | 88 C |
| All white without end, soft pads on the back to a pod at 64 C (24 C above still air, *estimate*) | 82 C |

The [calculation of the whole goggle](../../mechanical/heat/README.md) came later. It puts the pods *24 C* above still air with a night picture and *32 C* with an all-white one, so the
last case would be *8 C* warmer. Before that the firmware dims the screens.

On the hottest day, 49 C in still air, the pods stand at *74 C* with a night picture. Then U2 comes to *85 C*, and U7, the part nearest to its maker's limit, to *77* of 85 C. All white and not dimmed
U7 would pass that limit, so the dimming keeps more than the screens from harm. [`padheat.py`](../tools/padheat.py) works that out, with the pads as they are, from `display-board.pads.toml`.

**The thermometer U11 tells the screen's warmth.** By the same calculation the board is *1 C* warmer there than the pod with a night picture and *2 C* with an all-white one. The screen itself is
*1 C* warmer than its pod ([record](../../mechanical/heat/results.json) of the whole goggle). So the firmware takes what U11 says as it is. The chip itself is right within [0.2 C](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf) as a rule.

The screen's aluminium carrier has three ribs that press soft pads (t-Global TG-A6200, 0.8 mm squeezed) on the bare back,
behind U3 and L2, behind U7 and behind U4 (CAD model v0.7). They carry about *0.7 W/K*. The case takes a seventh of that,
100 W/m2K averaged over the face. Keep the back free of parts and test points there: x 11.2 to 16.5 mm with z -11.7 to
-5.5 and 3.5 to 9.1, and x -16.5 to -11.2 with z 3.5 to 9.1, from the eye axis, x to the wearer's left, z up.

## Choices

Aaron confirmed D-50 to D-71 on 2026-12-23. On 2027-01-01 Aaron chose to have the board improved. D-144 says how, and is a proposal.

| ID | Choice | Why |
|---|---|---|
| D-50 | The order of the screen's supplies is fixed in hardware by a sequencer, started by one new wire, `POD_EN`, on pin 1 of board A's connector | A firmware or FPGA fault cannot damage the screen |
| D-51 | +5.9 V by a boost and a linear regulator, -4.5 V by a regulated charge pump, instead of one split converter | One inductor instead of three, the only layout that fitted. Quieter supplies. Loses 0.13 W in the regulator |
| D-52 | Both DSI ports are wired, with lanes in the screen's own order | No crossings. The FPGA reorders lanes |
| D-53 | Pod supply of 5.3 V instead of 5.0 V | Keeps the negative supply regulated at full brightness |
| D-71 | The board shuts its screen down by itself when its 5 V goes away: a store of 500 uF, U10, two supervisors, two transistor pairs. The third 5 V contact takes the frame signal's place | The battery plug can be pulled at any moment (D-57). Firmware on board A has no time for it and dies with the supply |
| D-144 | U10 limits the current. The store is five tantalum capacitors of 100 uF, 1.6 mm high, instead of two of 220. A thermometer that feels damp too sits on each board | However a plug bounces or a cable goes in, nothing bears more than it may. The smaller capacitors stand 0.47 mm or more from the pod's cover, where the two large ones had 0.20 and a [spark](../../docs/toughness.md#when-a-spark-jumps-over) could have jumped over. And the firmware no longer has to guess how warm the screens are |

## Open questions

| ID | Question | Closes it |
|---|---|---|
| ~~Q-65~~ | ~~J1's footprint~~ | **Answered 2026-12-22:** drawn from I-PEX drawing 20682, revision 20, and checked against I-PEX's 3D model |
| Q-66 | Is -4.5 V enough for full brightness? The sellers allow -4 to -5.5 V. An older data sheet suggests this value | Measure brightness against AVEE on the first screen |
| Q-67 | Which pad carries the frame signal? The general purpose pin is the likely one. It ends at the test point `GPIO`; no board needs it | Initialisation code from the seller, or a scope |
| ~~Q-68~~ | ~~The pairs' impedance is an estimate for 0.12 mm between back and L3~~ | **Answered 2026-12-25:** the board is drawn on a stack-up that JLCPCB lists, and the pairs stay as they were |
| ~~Q-69~~ | ~~J2's opening and its numbering~~ | **Answered 2026-12-22** from JAE's sheet MB-0202-2: both were the wrong way round in the first layout and are corrected. A real tail is still to be tried in a real connector before boards are ordered |

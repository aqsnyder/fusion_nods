# Screen adapter

Joins a screen board (board D) to the Efinix development kit, for the bench. It plugs onto the kit's connector P3 or P4, and the same
cable that leads to the screen in the goggle plugs into it. In the goggle that cable goes straight to board A, so no goggle has this board.
One adapter carries one screen. The kit has room for two.

**Revision 0.1 is a draft, drawn and routed. Nothing has been ordered.**

![Front and back with all parts, drawn by KiCad](../../docs/assets/img/boards/screen-adapter.png)

| | |
|---|---|
| Size | 42.0 x 23.1 mm, 4 layers, 1.6 mm |
| Layers | Front: parts, one DSI port. L2 and L3 whole ground planes. Back: the kit's connector, the other DSI port, slow lines |
| Fab | [JLCPCB's JLC04161H-3313](../tools/stackups.py), 1 oz of copper outside, 0.5 oz inside (D-116). Rules `jlcpcb-multilayer`. 100 ohm pairs, 0.15 mm wide and 0.2 mm apart, 0.127 mm for *1.2 mm* between the pads of J2's shell. Vias 0.45/0.2 mm |
| Checks (2026-12-26) | ERC and DRC: no errors, every net connected, layout matches schematic. No warnings from the DRC. `fab.py verify` and `check` pass. No via's hole opens in a soldered pad since one was moved ([`holes.py`](../tools/holes.py)) |
| kicad-physics, [records](screen-adapter.physics) | All pass. Pairs 92 to 93 ohm (target 100). The two halves of a pair differ by 0.1 mm at most. Ground under every track, a ground via beside every change of layer. The screen's 5.3 V loses 7 mV in the copper from J3 to the cable, 18 mV from the kit's pin. Warmest place 38 C in air at 30 C |
| kicad-spice, [records](screen-adapter.spice) | Every limit met: see Simulation below |
| kicad-assembly, [drawings](assembly) | Assembly drawing and pick list: 23 parts, one of them (J1) on the back |
| kicad-review, [notes](screen-adapter.review.toml) | Nothing grave. 3 notes on what a reviewer should look at, each at its part |
| kicad-fab-package | `kicad-macrofab-bom` and `--fab auto` build the JLCPCB package from the commit with no failed check. One warning stays: no part has an LCSC number |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass for the whole library. No part was imported: all of them were on other boards already |

Everything here is generated: see [`gen/README.md`](gen/README.md).

## Why it exists

The kit's P3 and P4 each bring out two of the FPGA's MIPI transmitters with four lanes and a clock ([guide](https://www.efinixinc.com/docs/ti180j484-devkit-ug-v1.5.pdf),
tables 5 and 6; [schematics](https://www.efinixinc.com/docs/ti180j484-dev-board-schematics-v1.0.pdf), page 7). That is exactly what one screen needs. But every card
in the kit's box is for something else, and the screen board has a 30-way micro-coax connector (Q-35). This board is only the plug between the two, with the
screen's supply made safe.

## On the kit

- J1 stands on the back and goes onto P3 or P4. Both are wired alike. The board then lies 5 mm above the kit and reaches out over its edge:
  17.3 mm outwards and 5.8 mm inwards from the middle of the connector. The screen's cable leaves away from the kit.
- Two M3 screws into the 5 mm standoffs that come with the kit, in slots that forgive 1 mm either way.
- **The four slow lines need a way of their own.** Enable, reset and the screen's I2C lie on pins 32, 34, 38 and 40 of P3 and P4, but the kit is sold without
  the 0 ohm resistors that join these to the FPGA (page 8 of the schematics). Its pins lead to the FMC connector instead. So there are two ways, over different pins of the FPGA:

  | Line | Here | By wire, nothing to solder: pin of Efinix's expansion card on J2 of the FMC card. Left eye, on P4 | Right eye, on P3 | Or by a 0 ohm resistor, 0402, on the kit: for P4 | for P3 |
  |---|---|---|---|---|---|
  | `POD_EN` | J4, pin 1 | 32 | 20 | R175 | R163 |
  | `POD_RST_N` | J4, pin 3 | 34 | 22 | R176 | R164 |
  | `POD_SDA` | J5, pin 1 | 38 | 26 | R189 | R171 |
  | `POD_SCL` | J5, pin 3 | 40 | 28 | R190 | R172 |
  | Ground | J4 and J5, pin 2 | 30, 36 | 24, 29 | | |

  The bench uses the wires. Its other ones, and the FPGA pin behind each: [the bench](../../docs/bench.md#every-wire). Both cards come with the kit:
  [FMC card](https://www.efinixinc.com/docs/fmc-to-qse-c-adapter-card-schematics-v2.1.pdf), [expansion card](https://www.efinixinc.com/docs/mipi-lvds-card-schematics-v1.0.pdf).
  With the resistors the lines sit on the FPGA pins of the table under Pins.
- **These lines need 1.8 V:** jumper J10 of the kit on 1-2 and 3-4, as it comes. Bank 4B, which P4 uses too, is fixed at 1.8 V.
- Plug and unplug only with the kit and the bench supply switched off.

## Circuit

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/screen-adapter_architecture.svg)

- **DSI.** Twenty tracks straight through. The kit's lanes 0, 1, 2, 3, 4 meet the screen's lanes 2, 1, clock, 0, 3, and every pair arrives with
  its halves exchanged. Both are [settings of the FPGA's MIPI block](https://www.efinixinc.com/docs-html/intfti/topics/titanium-mipidphy-id-tx.html). So no pair crosses another.
- **Slow lines** at 1.8 V: `POD_EN`, `POD_RST_N` and the screen's I2C, from J4 and J5 or from J1. The kit pulls all four up with 10 k, and the FPGA adds
  its own weak pull-ups while it configures itself. R8 and R9 hold enable and reset under 0.4 V against both, and the screen board needs 1.0 V to start.
- **The screen's 5.3 V** comes from a bench supply at J3. U1, a TPS25200, stands between it and the screen board, which must never see more than
  5.5 V. [By its data sheet](https://www.ti.com/lit/ds/symlink/tps25200.pdf) it holds its output at 5.25 to 5.55 V, opens when its input passes 7.6 V, limits
  the current to 1.6 to 1.9 A and stands 20 V.
- **The kit's own 5 V** can take the bench supply's place with JP1 at `KIT`. Its converter gives 8 A and is set to 5.1 V (page 4 of the schematics), of which
  *about 5.0 V* reach the screen board on a white picture. That one wants 5.15 V and works from 4.75 V.
- **On and off.** JP2 at `ON` follows the kit's 3.3 V: the screen has its supply only while the kit runs. With the microcontroller on the bench, take the shunt
  off and wire its pin PC10 (left eye) or PC11 (right eye) to JP2's middle pin, and ground to the pin beside `OFF`.

| Header | Pins, from the board's outer edge |
|---|---|
| J3, `5.3 V` | ground, +5.3 V, ground: it reads the same from both ends |
| JP1 | shunt at `EXT`: bench supply. At `KIT`: the kit's 5 V |
| JP2 | shunt at `ON`: on while the kit has 3.3 V. At `OFF`: off |
| J4, `EN` `RST` | enable, ground, reset. Also the place to measure them |
| J5, `SDA` `SCL`, from the left | data, ground, clock |

## Pins

J1 pin by pin, from `gen/design.py`, which also checks the names against the FPGA's pin list. Pins 1 and 3 are the kit's 3.3 V and 5 V; 5, 6, 11, 12, 17, 18, 23,
24, 29, 30, 35, 36 and the bar in the middle are ground; 37 and 39 stay free. `A` is the screen's DSI port 1, `B` its port 2.

| J1 pin | Net | J2 contact | On P3 | Ball | On P4 | Ball |
|---|---|---|---|---|---|---|
| 2 | `DSI_B_D2_N` | 24 | MIPI1_TXDP0 | P1 | MIPI3_TXDP0 | T18 |
| 4 | `DSI_B_D2_P` | 23 | MIPI1_TXDN0 | R1 | MIPI3_TXDN0 | T17 |
| 7 | `DSI_A_D2_N` | 13 | MIPI0_TXDP0 | M3 | MIPI2_TXDP0 | K20 |
| 8 | `DSI_B_D1_N` | 21 | MIPI1_TXDP1 | T6 | MIPI3_TXDP1 | R20 |
| 9 | `DSI_A_D2_P` | 12 | MIPI0_TXDN0 | M2 | MIPI2_TXDN0 | K21 |
| 10 | `DSI_B_D1_P` | 20 | MIPI1_TXDN1 | T7 | MIPI3_TXDN1 | T20 |
| 13 | `DSI_A_D1_N` | 11 | MIPI0_TXDP1 | P6 | MIPI2_TXDP1 | K22 |
| 14 | `DSI_B_CLK_N` | 19 | MIPI1_TXDP2 | R4 | MIPI3_TXDP2 | N21 |
| 15 | `DSI_A_D1_P` | 10 | MIPI0_TXDN1 | P5 | MIPI2_TXDN1 | L22 |
| 16 | `DSI_B_CLK_P` | 18 | MIPI1_TXDN2 | T4 | MIPI3_TXDN2 | P21 |
| 19 | `DSI_A_CLK_N` | 8 | MIPI0_TXDP2 | L1 | MIPI2_TXDP2 | M20 |
| 20 | `DSI_B_D0_N` | 17 | MIPI1_TXDP3 | R2 | MIPI3_TXDP3 | N22 |
| 21 | `DSI_A_CLK_P` | 7 | MIPI0_TXDN2 | M1 | MIPI2_TXDN2 | M21 |
| 22 | `DSI_B_D0_P` | 16 | MIPI1_TXDN3 | R3 | MIPI3_TXDN3 | M22 |
| 25 | `DSI_A_D0_N` | 6 | MIPI0_TXDP3 | N3 | MIPI2_TXDP3 | N19 |
| 26 | `DSI_B_D3_N` | 15 | MIPI1_TXDP4 | R6 | MIPI3_TXDP4 | R18 |
| 27 | `DSI_A_D0_P` | 5 | MIPI0_TXDN3 | P3 | MIPI2_TXDN3 | N20 |
| 28 | `DSI_B_D3_P` | 14 | MIPI1_TXDN4 | R5 | MIPI3_TXDN4 | R19 |
| 31 | `DSI_A_D3_N` | 3 | MIPI0_TXDP4 | N2 | MIPI2_TXDP4 | P18 |
| 32 | `POD_EN` | 1 | GPIOT_P_15_CLK18_P | G20 | GPIOT_P_18_CLK21_P | D22 |
| 33 | `DSI_A_D3_P` | 2 | MIPI0_TXDN4 | N1 | MIPI2_TXDN4 | P19 |
| 34 | `POD_RST_N` | 25 | GPIOT_N_15_CLK18_N | H20 | GPIOT_N_18_CLK21_N | E22 |
| 38 | `POD_SDA` | 29 | GPIOT_P_17_CLK20_P | H18 | GPIOB_P_18_CLK5_P | G6 |
| 40 | `POD_SCL` | 30 | GPIOT_N_17_CLK20_N | G18 | GPIOB_N_18_CLK5_N | G5 |

The cable's contacts are those of J4 and J5 on [board A](../main-board/README.md), and contact n here is contact 31 - n on the screen board. Contacts 4, 9 and 22 are
ground, 26, 27 and 28 carry the 5.3 V.

## First power-up

No cable until step 4, no screen until step 6.

1. Everything off. Adapter onto P3 with two screws, nothing in J2. JP1 at `EXT`, JP2 at `OFF`. Bench supply at 5.3 V, limited to 0.2 A, onto J3.
2. Supply on, then the kit, its FPGA still empty. `1V8` reads 1.8 V, `VPOD` 0 V, `EN` and `RST` at J4 less than 0.4 V. JP2 to `ON`: `VPOD` 5.3 V, and the green
   LED lights. Turn the supply up to 6.5 V: `VPOD` stays under 5.55 V. Back to 5.3 V.
3. Load the FPGA's design. When it raises `POD_EN`, `EN` reads 1.8 V and not more: that proves the wire and the bank's voltage before the screen board is on them.
4. All off. The cable to a screen board without a screen. On again: `VPOD` stands at once, and the supply gives *0.1 A* for *30 ms*, while the screen board fills its store of 500 uF.
5. `POD_EN` high, half a second after the 5.3 V. Go on with the screen board's own list ([First power-up](../display-board/README.md#first-power-up)).
6. All off, fit the screen, supply at 5.3 V and 1 A. First a still test pattern, then the camera.

To switch off: `POD_EN` low, then JP2 or the supply. A pulled plug does no harm (D-71), an orderly end is kinder.

## Simulation

`screen-adapter.spice.toml`. U1 and U2 run on TI's own models. The screen board is ours: its switch, its store of 500 uF and a constant current.

| Case | Result |
|---|---|
| Switched on, 5.3 V, the screen board's store empty | Up after *6 ms*. Then the supply gives *0.2 A* for *14 ms*, with that board's switch as quick as it may be |
| White picture, 0.6 A | 5.2 V at the cable with 0.1 ohm of supply leads (limit 5.15 V) |
| The supply jumps to 12 V | 5.36 V at most reach the cable (limit 5.8 V), then U1 opens |
| Cable shorted to ground | U1 limits: the supply sees 1.7 A |
| FPGA configures itself, all pull-ups at their strongest | Enable and reset at 0.39 V (limit 0.45 V) |
| 1.8 V for the I2C pull-ups | 1.83 V in TI's model (limits 1.71 to 1.89 V) |

## Choices

| ID | Choice | Why |
|---|---|---|
| D-95 | A small adapter of our own from the kit's P3 or P4 to the screen's cable, with the 5.3 V behind an electronic fuse | Nothing in the kit's box leads there. The screen board, its cable and the FPGA's DSI design are tried on the bench exactly as they will be in the goggle |

## Before it is ordered

- [ ] Print the outline at full size and hold it beside P3 with J1's place on the connector. The guide gives no drawing: that P3's odd pins look inwards, that 6 mm inwards are free
  and that the screw holes stand 29.65 mm apart was read off its photographs.
- [ ] The I-PEX connector against [the maker's drawing](https://www.i-pex.com/product/cabline-ca-ii), together with board D's.

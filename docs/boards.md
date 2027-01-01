---
title: Electronics and boards
nav_order: 8
---

# Electronics and boards

Six boards, A to F, from section 11 of the [study](01-architecture-study.md), three small parts that join or
light things, two kinds of flex and the LED boards, and an adapter that only the [bench](bench.md) needs. Each is a KiCad 10 project under
[`hw/`](https://github.com/aqsnyder/fusion_nods/tree/main/hw), started from kicad-project-template. Sizes, holes, height
limits and connector places come from the [mechanical model](mechanical.md) through
[`mechanical/ecad/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/ecad). A finished board goes back into the
model component by component, [checked against every part around it](mechanical.md#mcad-and-ecad-stay-in-step).

## The boards

| Board | Folder | Qty | Contents | Size and build | State |
|---|---|---|---|---|---|
| A. Main | `hw/main-board/` | 1 | Ti180 in the J484 package (D-32), LPDDR4, configuration flash, microcontroller, motion sensor, seven converters, the thermal core's clean 3.3 V, USB-C | 92.4 x 24.0 mm, 1.6 mm, 12 layers, filled vias in the BGA pads (D-48) | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/main-board/README.md) |
| B. Low-light sensor | `hw/sensor-board/` | 2 | IMX585 with its three regulators | 23.4 x 23.4 mm, 1.2 mm, 6 layers, 100 ohm pairs | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/sensor-board/README.md). A bought module stands in on the bench |
| C. Thermal adapter, bench | `hw/thermal-adapter/` | 1 | Boson 80-pin mating connector, 1.8 V buffers and series termination, clean 3.3 V, sync, UART, plug for the development kit | 51.5 x 46 mm, 4 layers | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md) |
| C. Thermal flex, goggle | `hw/thermal-flex/` | 1 | The same mating connector on a flex that plugs into board A. No chips: board A has the supply, and its FPGA bank is fixed at 1.8 V | 2-layer flex, 41.0 mm long, 19.6 mm wide at the core, 12.0 mm at the tail | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-flex/README.md) |
| D. Display | `hw/display-board/` | 2 | Screen connector, the screen's supplies, their sequencing, and a watch that takes them down in the right order when a plug is pulled (D-71) | 33.4 x 34.1 mm, 0.8 mm, 4 layers | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md) |
| E. Battery pack | `hw/battery-board/` | 1 | 2S protection with balancing, fuel gauge, USB-C charge, current-limited output | 56.0 x 15.2 mm, 1.2 mm, 4 layers | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/battery-board/README.md) |
| F. Buttons and light drivers | `hw/ui-board/` | 1 | Three buttons, two 0.9 A constant-current LED drivers (flood and spot) | 25.6 x 23.1 mm, 1.0 mm, 4 layers | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/ui-board/README.md) |
| Camera flex | `hw/camera-flex/` | 2 | 39 straight conductors over a ground plane | 2-layer flex, 12.0 x 25.1 mm | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/camera-flex/README.md) |
| LED boards | `hw/led-boards/` | 2 + 1 | One infrared LED each | 1.0 mm aluminium core; 7.4 x 7.9 mm (flood) and 9 mm round (spot) | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/led-boards/README.md) |
| Screen adapter, bench | `hw/screen-adapter/` | none | From the development kit to the cable of board D, with a limit for the screen's supply (D-95) | 42.0 x 23.1 mm, 1.6 mm, 4 layers | **Revision 0.1 drawn and laid out.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/screen-adapter/README.md) |

The thermal adapter and the thermal flex are the two forms of board C. The adapter protects the core from an unproven host, so it
buffers every signal. In the goggle there is no room for that and less need: board A has one fixed 1.8 V bank for the core.
They are the only boards that change if the thermal core changes (THM-3).

![Every board of the goggle and the two adapters for the bench at one scale](assets/img/boards/all.png)

## What joins them in the goggle

```mermaid
flowchart LR
  E["E: battery pack"] -- "6 wires" --> A
  B1["B: camera x2"] -- "39-way flex" --> A["A: main board"]
  T["Boson+ core"] -- "C: 39-way flex" --> A
  A -- "30-way micro-coax" --> D["D: display x2"]
  A -- "20-way flat flex" --> F["F: buttons, light drivers"]
  F -- "6 wires" --> L["LED boards x3"]
```

| Link | Connector | What it is | Why |
|---|---|---|---|
| A to D, one per eye | I-PEX CABLINE-CA II, 30 way, receptacle 20682-030E-02 on both boards | Stock 100 mm micro-coax cable [82287-100B-02-D](https://www.digikey.ca/en/products/detail/i-pex/82287-100B-02-D/26975535), wired in reverse: pin n on A is pin 31 - n on D | Takes the 7 mm slide of each pod in any direction, which a flat flex can't. The run is *78 to 91 mm* in the model, so at least 9 mm of slack is left at every eye spacing |
| B to A, two | [Hirose FH26W-39S-0.3SHW(60)](https://www.hirose.com/en/product/p/CL0580-2412-8-60) on both boards | Our own two-layer flex, 0.2 mm thick at the contacts, contacts on the same face at both ends. Pin n on A is pin 40 - n on B | 1.0 mm high, 13 mm wide |
| Core to A | Hirose DF40C-80DS-0.4V(51) at the core, FH26W-39S-0.3SHW(60) on A | Board C, thermal flex | The core's connector is on its rear face, A lies below it |
| A to F | Hirose FH12-20S-0.5SH on both boards | Stock flat cable, 20 way, 0.5 mm pitch, 50 mm, contacts on the same side ([Würth 687620050002](https://www.digikey.co.uk/en/products/detail/würth-elektronik/687620050002/2811287)). Pin n on A is pin 21 - n on F: a conductor stays at the same distance ahead of the eyes, and the two connectors face opposite ways round | Slow signals and battery power. Pin list in board F's notes (D-40). About 30 mm of it is slack, folded above A's connector, so that it can be plugged |
| E to A | Molex Pico-EZmate 78171-5006 on both boards, Fischer UltiMate with four contacts at the pack and at the goggle | Six-core cable between the two plugs, where the two power pairs share two of the four contacts (D-57, D-58). From each socket six short wires go on to the board | Goggle and pack come off the helmet clean. The two data lines can be touched at the open socket, so A guards them with U23, R127 and R128. New software comes in over them as well (D-91) |
| F to the LEDs | Molex Pico-EZmate, 6 way, on F | Six wires, 28 AWG | |

All of these are proposed (D-33). Logic between A and the cameras, the thermal core and the screens is 1.8 V. Buttons, light
levels and the battery gauge are 3.3 V and go to the microcontroller; the two light strobes come from the FPGA and may be 1.8 V.

### A to D, one cable per eye

Numbers are the pins on board A. On board D count from the other end: 31 minus the number. Two strips of magnetic foil go round each cable, against [what a radio's waves](toughness.md#in-a-radios-waves) drive
along its shields (D-139).

| Pins on A | Signal | Notes |
|---|---|---|
| 1 | `POD_EN` | 1.8 V, from A: high starts the screen's supplies on D in their order, low stops them (D-50). A keeps `VPOD` on for 0.5 s after it goes low |
| 2, 3 | DSI port 1, D3 | P on the lower number of every pair |
| 4 | Ground | |
| 5-8 | DSI port 1: D0, clock | |
| 9 | Ground | |
| 10-13 | DSI port 1: D1, D2 | |
| 14-21 | DSI port 2: D3, D0, clock, D1 | |
| 22 | Ground | |
| 23, 24 | DSI port 2, D2 | |
| 25 | Screen reset | 1.8 V, from A |
| 26-28 | `VPOD`, 5.3 V (D-53) | 5.15 to 5.5 V, 0.6 A at most, so 0.2 A per contact: the stock cable's wires are thin, AWG 40 (Q-59). The screen board works from 4.75 V. They come up in 15 ms, to fill its store gently (D-113) |
| 29, 30 | `SDA`, `SCL` | 1.8 V, pulled up on A. One bus per eye |

The third supply contact had the screen's own frame signal (tearing effect) until 2026-12-23. The FPGA times every picture itself, so
nothing needs it.

The shields and the connector's shell are ground as well. The order of lanes inside a port, and P against N, may change to suit
the layouts, because [the FPGA's MIPI blocks can swap both](https://www.efinixinc.com/docs-html/intfti/topics/titanium-mipidphy-id-tx.html).
Change this table when they do. At 2560 x 1760 pixels, 60 Hz and 24 bits the picture is
6.5 Gbit/s, or 0.8 Gbit/s per lane plus blanking.

### B to A, one flex per camera

Pin n on board B is pin 40 - n on board A (D-44).

| Pins on B | Pins on A | Signal | Notes |
|---|---|---|---|
| 2/3, 6/5, 8/9, 12/11, 14/15 | 38/37, 34/35, 32/31, 28/29, 26/25 | CSI-2 D1, D3, clock, D0, D2, each as P/N | 100 ohm pairs, P on the even pin at both ends, a ground between all pairs. 3840 x 2160 at 60 Hz and 12 bits is 1.5 Gbit/s per lane plus blanking: the sensor is set to 1,782 Mbit/s. [Why in this order](#do-the-lanes-arrive-together) |
| 17 | 23 | `INCK` | The sensor's clock. It comes from board A, so both sensors run from the same one |
| 19, 20 | 21, 20 | `XVS`, `XHS` | Frame and line sync, driven by A (LL-5) |
| 22 | 18 | `XCLR` | Sensor reset. 2.2 kΩ to ground on B, as on `INCK`, `XVS`, `XHS` and `EN` |
| 23, 24 | 17, 16 | `SCL`, `SDA` | One bus per camera, 1.8 V, pulled up on B |
| 25 | 15 | `EN` | Turns on the regulators on B, in order. Keep `VCAM` on for 0.2 s after it goes low |
| 28-31 | 12-9 | `VCAM`, 3.8 V, 0.3 A at most | 0.2 A per contact, 0.14 A when all carry. The net is `+3V8` on B |
| 1, 4, 7, 10, 13, 16, 18, 21, 26, 27, 32-39 | 39, 36, 33, 30, 27, 24, 22, 19, 14, 13, 8-1 | Ground | |

A holds `INCK`, `XVS`, `XHS` and `XCLR` low until B is on: no input of the sensor may stand above its own 1.8 V supply. Until it is loaded the FPGA can't do that, and pulls all of its lines up a little instead. The 2.2 kΩ on B
are there for that (D-105).

### Thermal core to A

Pin 1 is at the wearer's right.

| Pins on A | Signal (core pin) |
|---|---|
| 2-6 | `3V3_CORE` (2, 4, 6, 8), five contacts, *0.4 A*, and 1.03 A while the core's shutter moves |
| 8, 9 | `USB_D_N` (9), `USB_D_P` (11), 90 ohm |
| 11 | `USB_VBUS` (15) |
| 12-20 | `D14` (21), `RESET` (24), `D8` (25), `D5` (28), `D4` (27), `D6` (32), `D7` (31), `UART_SIN` (33), `D15` (38) |
| 22-30 | `D13` (41), `UART_SOUT` (43), `D9` (46), `D10` (45), `D11` (48), `D12` (47), `D2` (51), `VSYNC` (53), `D3` (56) |
| 32 | `PCLK` (55), a ground on each side |
| 34-38 | `D1` (62), `EXT_SYNC` (72), `HSYNC` (73), `D0` (77), `VALID` (78) |
| 1, 7, 10, 21, 31, 33, 39 | Ground |

The order follows the core's own connector, so no conductor crosses another. Board A makes `3V3_CORE` (3.40 V, so that the core
gets its 3.14 V even with every part on the way at its worst; at most 60 mV of ripple, up in 1 ms or less) before the FPGA has any supply, because that pulls all of its lines up until it is loaded, and the core shall have
its own supply by then (D-104). Meanwhile a buffer holds `RESET` low. Later the FPGA may pull it low, and nobody ever pulls it up. The pull-up FLIR asks for on `UART_SIN` is on the flex; A fits none. The core's pins stand 1.98 V at
most, so the bank they reach is fixed at 1.8 V on the board, not by a jumper.

### Battery to A

| Contact of the plug | Pins on A and on E | Signal |
|---|---|---|
| 1 | 1, 2 | Battery, 5.3 to 8.4 V, limited to 2.24 A by board E |
| 2 | 3, 4 | Ground |
| 3 | 5 | Gauge `SCL`, pulled up on A |
| 4 | 6 | Gauge `SDA`, pulled up on A |

The plug is a Fischer UltiMate with 5.5 A per contact, under the helmet mount (D-58, D-65). Contacts that carry voltage are always the hidden, female ones, so nothing live stands
out when it is open. Compare the numbers beside the contacts with the maker's drawing before the first cable is soldered (Q-72).

## Do the lanes arrive together?

A camera sends its picture over four lanes beside a clock, and each of a screen's two ports takes its own the same way. At the camera's 1,782 Mbit/s a bit lasts 561 ps, and above 1 Gbit/s
[the standard](https://www.slideshare.net/slideshow/mipi-devcon-2016-mipi-dphy-physical-layer-test-measurement-challenges/66404878) leaves the wiring a tenth of it:
no lane may come more than 56 ps before or after its clock. A signal takes that long for 8 to 10 mm of track.

No board can tell alone whether that is kept, because a lane that is late on one may be early on the next. So [`lanes.py`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/tools/lanes.py) follows
every line from chip to chip. It adds up the tracks, at the speed that their cross-section gives them, the vias, the plugs, the flex and the cable. `hw/toolcheck.py` asks for it again after
every change of a board on the way.

![For each camera and each port of a screen, when its four lanes arrive before or after the clock, and how much the wiring may take. All stay inside](assets/img/boards/lanes.svg)

Until 2026-12-25 nobody had added them up. The left camera's D2 came *79 ps* before its clock and the right one's D3 *86 ps* after it. Now each pair has the place on the flex where a long way on
board B meets a short one on board A, as far as one order can do that for both cameras, and at most *28 ps* are left (D-114). The FPGA is told which lane lies where:
[`lanes.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/boards/lanes.csv).

P and N of one pair arrive within *12 ps* of each other at the cameras, and within *39 ps*, 4 % of a bit, at the screens. What lies inside the chips is not in all this. They have their own shares of the bit.

## The layers a fab really makes

A fab builds its boards from a short list of stack-ups. An impedance, a voltage drop or a temperature is only worth something on one of them. Until 2026-12-25 our boards stood on layers of our own guess, all but
board A with 1 oz of copper inside. Now each stands on one from JLCPCB's [calculator](https://jlcpcb.com/pcb-impedance-calculator), and the flexes on one from PCBWay's [list](https://pcbway.com/pcb_prototype/Stack_up_for_FPC.html) (D-116).
All were built again and went through every check:

| Board | Stack-up | Thickness | Copper outside and inside | Its fast pairs |
|---|---|---|---|---|
| A, main | JLC12161H-2313, 12 layers | 1.61 mm | 1 oz, 0.5 oz | 100 ohm by JLCPCB's calculator, *94 ohm* in the fan-outs of the two BGAs |
| B, camera | JLC061211-2116, 6 layers | 1.23 mm | 1 oz, **1 oz** | *99 to 103 ohm* |
| C, bench board of the thermal core | JLC04161H-7628, 4 layers | 1.59 mm | 1 oz, 0.5 oz | USB *92 ohm*, 90 wanted |
| D, screen | JLC04081H-3313, 4 layers | 0.80 mm | 1 oz, 0.5 oz | *91 to 98 ohm*, 103 where they part to reach a connector |
| E, battery | JLC041211-3313, 4 layers | 1.14 mm | 1 oz, **1 oz** | |
| F, buttons | JLC04101H-3313, 4 layers | 1.00 mm | 1 oz, 0.5 oz | |
| Screen adapter for the bench | JLC04161H-3313, 4 layers | 1.56 mm | 1 oz, 0.5 oz | *92 to 93 ohm* |
| Both flexes | PCBWay's no. 4, 2 layers | 0.156 mm | 0.5 oz | cameras *101 ohm*, the core's USB *92 ohm* |

**The usual copper inside is 0.5 oz, half of what we had counted on for every rigid board but A.** Boards C, D and F and the screen adapter do with it too. On board B the image sensor would have come to *86 °C* on the hottest day, where Sony allows 85, and board E would
have lost *47 mV* in its supply, where we allow 25. So an order for these two has to ask for 1 oz inside. The order sheets say so.

**Board A had 1.6 m of lines 0.08 mm wide** outside its two BGAs. JLCPCB promises [0.09 mm](https://jlcpcb.com/capabilities/pcb-capabilities), and thinner ones
[only in the fan-out of a BGA](https://jlcpcb.com/help/article/bga-design-guidelines---pcb-layout-recommendations-for-bga-packages). So they are 0.09 mm wide now, and the two lines of each pair lie up to 0.17 mm apart instead of 0.09,
which brings them back to 100 ohm. There was room for that on *93 %* of their way.

**How closely an impedance is kept has to be ordered too.** Efinix asks for [100 ohm ±10 %](https://www.efinixinc.com/docs/pcb-guidelines-mipi-ti-ug-v1.1.pdf) on the lines of cameras and screens, and our calculation of the memory
bus counts on no more than that either. JLCPCB [names the same figure](https://jlcpcb.com/capabilities/pcb-capabilities), but its free test [only checks ±20 %](https://jlcpcb.com/help/article/multi-layer-pcb-standard-laminated-structures).
So the order sheets of boards A, B and D and of the screen adapter ask for its precision test, which costs extra.

All of it stands in one list, [`stackups.py`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/tools/stackups.py). The boards are built from it, and `hw/toolcheck.py` says when one no longer agrees. Which fab gets an order is still
Aaron's choice (Q-10). Another one means other numbers in that list, and the widths worked out again.

## The frame that a board is held in

An assembly line takes no board as small as ours. [JLCPCB's begins at 70 x 70 mm](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), so the fab puts a frame round a board, joins the two by a few tabs, and
[chooses itself](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service) how and where. That won't do here, for two reasons:

- **There is no room for what is left of a tab.** The housing leaves 0.30 mm at the ends of board A and 0.40 mm beside boards B and E. A stub there would push the board out of its place, and on board B the image sensor with it.
  A V-cut won't do either: its edge may be [0.4 mm off](https://jlcpcb.com/capabilities/pcb-capabilities), a routed one 0.2 mm.
- **Ceramic capacitors crack when their board is bent.** Breaking it off along a row of holes strains them [more than any other way](https://ele.kyocera.com/en/product/capacitor/ceramic/mlcc-handling/mounting-02). Four of them stand
  0.5 mm from the left edge of board B.

![The goggle's five boards from the front, with the places where a frame may hold them and the edges that have to stay clear](assets/img/boards/tabs.svg)

So the order sheets name the places: at least *1.5 mm* from a ceramic capacitor, clear of the other parts, and where the housing leaves 0.5 mm or more. At most 0.3 mm of a tab may be left standing. The two bench boards have
their places too. The LED boards need none: aluminium boards are made [from 5 x 5 mm](https://jlcpcb.com/help/article/pcb-dimensions), and each carries a single LED.

The list is [`tabs.py`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/tools/tabs.py). `hw/toolcheck.py` goes through it whenever a part or an outline has moved. How much room the housing leaves is measured in the model, by
[`fit.py edges`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/onshape/fit.py).

**Boards arrive [still in their frame](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order),** unless its removal was ordered. Then cut the tabs with flush cutters or a fine saw and file
off what stands out. Don't break them off: that is the bending that capacitors don't survive.

## Where the boards' ground meets the housing

A spark on the housing, or the waves of a radio beside it, should run off through the metal and not along the lines of cameras and screens (ENV-12, [Q-85](open-questions.md)). So the ground of each board is
joined to the metal that it is screwed to, bare on bare, at every screw (D-118):

| Board | Joined to the housing |
|---|---|
| B, D and F: camera, screen, buttons | By the heads of the four screws, 3.2 mm wide, on ground pads of 2.7 mm, on board D 2.5. The solder mask is open to 3.4 mm round them. Until 2026-12-26 it ended with the pads, so the heads would have rested on the mask |
| A, main board | By a bare ring on both faces round each of its seven holes, with ground vias beside it. The posts of the housing and of the bottom cover end 3.6 mm wide, bare, and touch the board only there. The heads of its three screws are 3.8 mm wide at most: ISO 14580, low, with a Torx drive. Up to version 0.14 of the model they would have pressed on solder mask, at two holes with the 1.8 V supply right under it |
| E, battery board | On purpose nowhere: else part of the goggle's current would return through the case and the cable's braid. Its copper keeps away from the screws' heads and the posts |
| Thermal core | Not yet, FLIR wants it (Q-85) |

[`screws.py`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/tools/screws.py) looks under every head and every post in the board files, and `hw/toolcheck.py` with it: is there bare ground all round, no solder mask on copper, and no other line or supply?
It reckons with a screw that sits as far off centre as its hole lets it, 0.17 mm for M1.6. Until 2026-12-26 it put every screw in the middle, and so it had passed four lines on boards D and F that a head or a
post could have got to, the 1.8 V supply and the flood light's supply among them. They run further away now.

**Covers and caps aren't joined.** They lie on a hard coat, and so do the heads of their screws. A spark gets through that coat under one of them, outside the seals, before it jumps to a board, but on board D only just. So a piece of tape goes over its C60 and C61, which
stand 0.20 and 0.34 mm from the cover of their pod ([when a spark jumps over](toughness.md#when-a-spark-jumps-over), D-143).

With a board screwed in, an ohmmeter from its ground to the housing should show less than *0.1 ohm*. Between the pack's minus pole and its case there must be no connection.

## What the parts have to bear

The chips were held against their data sheets one after the other (D-99 to D-113). On 2026-12-25 every other part followed: the highest voltage on it, the largest current through it, its own heat, and how warm the board
gets where it sits. Nothing had to be exchanged. These come nearest to what their makers allow:

| Part | Gets at most | Allowed |
|---|---|---|
| Two 220 µF polymer capacitors on each screen board | 5.5 V | 5.7 V, which is [90%](https://mfgdatasheets.nlight.net/Kemet%20T520%20Series%20Polymer%20Tantalum.pdf) of the 6.3 V printed on them. Ceramic ones get *63%* at most |
| The thermal core's supply on board A, five contacts of a flex connector | 0.21 A each while the core's shutter moves, else *0.08 A* | [0.2 A](https://www.mouser.com/datasheet/3/731/1/FH26_Catalog_D49355_en.pdf) |
| The same at the core, on the four contacts that FLIR gives it | 0.26 A, as briefly | [0.3 A](https://cdn-shop.adafruit.com/product-files/2227/ed_DF40_20140305-337786.pdf) |
| The pod cable's 5.3 V, three contacts | 0.2 A | [0.3 A](https://www.i-pex.com/sites/default/files/downloads/pdf/PRODSPEC_CABLINE-CA_II_PRS-2163-13EN.pdf) with its thin wire |
| Battery connectors on boards A and E, two contacts | 1.12 A | [1.5 A](https://www.cable-tester.com/references/wire-to-board-connectors/molex-cable-connectors/molex-pico-ezmate/molex-pico-ezmate-1_2mm.pdf), with wires of AWG 28. With AWG 30 it would be 1.0 A |
| The resistors that measure the lights' current, board F | *0.09 W* | [0.25 W](https://www.digikey.ch/en/products/detail/panasonic-industry/ERJ-3BSFR11V/5647481) |
| The right camera's flex connector on board A, on the hottest day | *82 °C*, with soft pads on all the converters | 85 °C. Without three of those pads, as in v0.14, it would have *92 °C* |

How warm the parts of every board get on the hottest day: [toughness](toughness.md#cold-and-heat). How far the boards bend when the goggle falls, and why boards A and E get another screw and board E shorter capacitors:
[a fall, and what is inside](toughness.md#a-fall-and-what-is-inside).

## The bench prototype

The development kit stands in for board A. Board C plugs onto the kit's FMC-to-QSE card (D-22), a bought IMX585 module onto its camera card, and the screen adapter
onto its connector P4 (D-95). A bought board carries the microcontroller. What goes where, every wire, and the first start: [the bench](bench.md).

## Tool flow

| Step | Tool |
|---|---|
| Repository and board skeleton, title block, front pages, fab rules, CI | [kicad-project-template](https://github.com/aqsnyder/kicad-project-template) |
| Symbols, footprints and 3D models in `hw/lib` | [kicad-part-importer](https://github.com/aqsnyder/kicad-part-importer); our own drawings are compared with the makers' files by `hw/vendorcheck.py` |
| Hot loops, rail drops, heat, return paths, impedance | [kicad-physics](https://github.com/aqsnyder/kicad-physics), the former kicad-loop-inductance. The FPGA core rail and the screen's supplies matter most |
| Supplies, switches and sequencing, simulated from the schematic | [kicad-spice](https://github.com/aqsnyder/kicad-spice) |
| What these two can't describe: soft pads against metal, the main board's memory lines, and fast lines over several boards | Our own [`padheat.py`, `membus.py` and `lanes.py`](https://github.com/aqsnyder/fusion_nods/tree/main/hw/tools) |
| Assembly drawings, pick list, order sheet for hand builds | [kicad-assembly-kit](https://github.com/aqsnyder/kicad-assembly-kit) |
| A look through a whole board before it is ordered: sheets, copper, 3D, the records of the tools above and our notes for a reviewer on one page | [kicad-review](https://github.com/aqsnyder/kicad-review) |
| Fab package at a git tag | [kicad-fab-package](https://github.com/aqsnyder/kicad-fab-package) |

Every board goes through every tool; `hw/toolcheck.py` lists what is missing or older than the board.

Which fab builds which board is open (Q-10). kicad-fab-package makes the package for JLCPCB, PCBWay, Fumax or MacroFab, with an order sheet that names the stack-up, the copper and the impedances.

## Rules that hold for every board

- A release is a git tag `hw-v*` and the package built from it, kept under `hw/<board>/mfg/v<revision>/`.
- Every part has a 3D model, because each board's STEP goes back into Onshape for the fit check.
- Outline, mounting holes and connector positions come from the Onshape model through `mechanical/ecad/`.
- Parts that touch the Boson+ or a screen get their rails and sequence measured with the load absent first.
- What is printed on a board is at least 1.0 mm high, with lines of 0.15 mm. JLCPCB calls smaller letters [unidentifiable](https://jlcpcb.com/capabilities/pcb-capabilities). On the main board ten chips and three beads have no
  room for that, and their names stand on the assembly drawing only. The two flexes have 0.8 mm, [which PCBWay prints](https://www.pcbway.com/capabilities.html).
  [`labels.py`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/tools/labels.py) reads them all, and `hw/toolcheck.py` with it.
- The hole of a via stays 0.1 mm off every pad that gets solder paste. An open one draws the joint's solder in: one of 0.2 mm through a board of 0.8 mm takes *0.025 mm³*, and a pad of size 0402 only gets *0.017*. JLCPCB can fill
  and cap such holes, [for nothing from six layers up, for a charge on four](https://jlcpcb.com/blog/five-via-finishes), and does so on the main board. Until 2026-12-26 the screen board had 39 of them, the button board 14,
  the battery board four, camera board and screen adapter three. Now they have none, so any fab can make them without a special step. Under a chip's heat pad holes are wanted, and lacquer
  closes them on the far face. [`holes.py`](https://github.com/aqsnyder/fusion_nods/blob/main/hw/tools/holes.py) looks at all of them, and `hw/toolcheck.py` with it.

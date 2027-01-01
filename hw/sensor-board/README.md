# Camera sensor board (board B)

A Sony IMX585 mono sensor on the front, its three supplies and a 39-way flex connector on the back. There are two in each goggle, one
per eye, both alike. Each is screwed to the rear of its camera cell, and the lens is focused to it once on the bench (LL-1, LL-5,
MEC-6).

**Revision 0.1 is a draft, drawn and routed. Nothing has been ordered.**

![Front with the image sensor, back with everything else, drawn by KiCad](../../docs/assets/img/boards/sensor-board.png)

| | |
|---|---|
| Size | 23.4 x 23.4 mm, 6 layers, 1.2 mm, four M1.6 holes, from `mechanical/ecad/sensor-board_*` (Onshape v0.4) |
| Layers | Front: the sensor. L2 ground. L3 3.3 V, 1.8 V, and ground over the camera pairs. L4 the camera pairs, 1.1 V and 3.8 V. L5 ground. Back: everything else |
| Fab | [JLCPCB's JLC061211-2116](../tools/stackups.py), 1 oz of copper outside **and inside** (D-116). Rules `jlcpcb-multilayer`: 0.15 mm track and gap, 0.5/0.2 mm vias. Also passes `pcbway-standard` |
| Ground to the housing | By the heads of the four screws, 3.2 mm wide, on pads of 2.7 mm. The solder mask is open to 3.4 mm round them, else the heads would rest on it (D-118) |
| Checks (2026-12-26) | ERC 0 errors, 0 warnings. DRC 0 errors, 0 warnings since its two labels are 1.0 mm high, nothing unconnected, schematic parity clean. `fab.py verify` and `check` pass. No via's hole opens in a soldered pad since two were moved ([`holes.py`](../tools/holes.py)) |
| Physics (`sensor-board.physics.toml`) | Buck input loop 1.1 nH. At most 3.6 mV lost in any supply. Every camera pair has a ground plane and a return path at each layer change. Pairs and heat: see below |
| `padheat.py`, [record](sensor-board.pads) | On the hottest day in the goggle, at Sony's highest currents, every part stays within what its maker allows. The sensor comes nearest, *83* of 85 °C: see [Heat](#heat) |
| Supply order (`sensor-board.spice.toml`) | All 8 corner cases pass |
| Fab package (`kicad-fab-package` 0.3.0, trial run) | Every check passes for JLCPCB. One warning stays: no part has an LCSC number. Order settings are in `fab-rules.toml`. The package itself is built from a tag |
| Review (`kicad-review`, [notes](sensor-board.review.toml)) | Nothing grave. 4 notes on what a reviewer should look at, each at its part |
| Library (`kicad-part-importer --verify-3d`) | Every footprint's 3D model loads in KiCad |

Everything here is generated: see [`gen/README.md`](gen/README.md).

| Folder | What it holds |
|---|---|
| `assembly/` | From `kicad-assembly`: a drawing of each side, the pick list, and a page that marks a row's parts on the drawing |
| `sensor-board.physics/`, `sensor-board.pads/`, `sensor-board.spice/` | The study records behind the figures below |

## Circuit

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/sensor-board_architecture.svg)

- **Sensor.** IMX585-AAMJ1 (Sony's order number is IMX585AAMJ1-C), four CSI-2 lanes, I2C address 0x1A. The pin list comes from
  [StarlightEye](https://github.com/will127534/StarlightEye), an open-hardware IMX585 camera by Will Whang (MIT licence). It agrees pin for
  pin with Sony's table in the data sheet that
  [Khadas publishes](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf). The land pattern
  is StarlightEye's as well and agrees with the package drawing on page 54 (Q-50). So do supplies, capacitors and pull-ups with Sony's own circuit on page 46.
- **Supplies.** 3.8 V comes from board A.

  | Rail | Regulator | Sensor's highest current |
  |---|---|---|
  | 1.1 V | TPS62824A buck, 2.2 MHz, always PWM. An LDO would burn 0.75 W here | 276 mA |
  | 1.8 V | TPS7A2018 LDO | 6 mA |
  | 3.3 V, analogue | TPS7A2033 LDO, 7 uV rms, behind a ferrite bead | 176 mA |

- **Supply order.** Sony asks for 1.1, 1.8, then 3.3 V, and the reverse to switch off, each within 200 ms. Resistors, capacitors
  and two diodes on `CAM_EN` do it, so no firmware can get it wrong (D-43).
- **Sync.** Both sensors are slaves: the FPGA on board A drives `XVS` and `XHS` (D-44). Fit R2 instead of R1 to make a sensor the
  master on the bench. Never fit both.
- **Clock.** `INCK` comes over the flex, so both sensors run from the same one.

## Camera flex (J1, Hirose FH26W-39S-0.3SHW(60), 39 way, 0.3 mm)

Pin n here is pin 40 - n on board A. Of every pair, P is the even pin, on both boards.

| Pin | Net | Pin | Net |
|---|---|---|---|
| 2, 3 | `CSI_D1` P, N | 19, 20 | `CAM_XVS`, `CAM_XHS` |
| 5, 6 | `CSI_D3` N, P | 22 | `CAM_XCLR` |
| 8, 9 | `CSI_CLK` P, N | 23, 24 | `CAM_SCL`, `CAM_SDA`, 2.2 k pull-ups to 1.8 V here |
| 11, 12 | `CSI_D0` N, P | 25 | `CAM_EN`, 1.8 V or 3.3 V |
| 14, 15 | `CSI_D2` P, N | 28 to 31 | `+3V8`, 0.3 A at most |
| 17 | `CAM_INCK` | all others | GND |

The flex enters at the lower edge, on the actuator side, contacts toward the board. J1's centre is 8.7 mm below the board's centre, 0.5 mm
lower than in model v0.4, because the vias of the camera pairs need the room above it.

## What board A must do

1. Hold `INCK`, `XVS`, `XHS`, `XCLR`, `SCL` and `SDA` low or floating while the board is off. No input may stand more than
   0.3 V above the sensor's own 1.8 V. Before it is loaded the FPGA can't do that: it pulls all of its lines up by itself then, through 18 to 47 kΩ
   ([data sheet](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf), tables 76 and 116). R7, R10 and R16 to R18, 2.2 kΩ to ground, keep `XCLR`, `EN`, `INCK`, `XVS` and `XHS` under *0.21 V*
   meanwhile (D-105).
2. Raise `CAM_EN`, wait 100 ms, release `XCLR`. The clock may start 1 us later, I2C 20 us after that.
3. Leave standby, wait 24 ms, then send `XVS` and `XHS`. `XHS` falls together with `XVS` or a moment after it, never before, and each stays low for 0.11 us or more. The first 8 pictures
   aren't steady.
4. To switch off, or to change between all pixels and 2 x 2, put the sensor into standby **first** and let the picture that it is sending go out. Only then stop `XVS` and `XHS`.
5. Then `XCLR` low, `INCK` and all other inputs low, `CAM_EN` low, and **keep 3.8 V on for another 0.2 s**. If 3.8 V goes first, the rails fall together.

*Simulated* order, over the spread of the parts: on, 1.1 V stands at 1.4 ms, 1.8 V at 4 to 22 ms, 3.3 V at 14 to 51 ms. Off, 3.3 V is under
10 % after 18 ms, 1.8 V falls at 11 to 38 ms and 1.1 V at 48 to 171 ms. In the slowest corner, with no load at all, the last of
the 3.3 V overlaps the start of the 1.8 V fall. The regulator models are our own simple ones, so measure it (Q-51).

## Camera pairs

All five run on L4 between two ground planes, *99 to 103 ohm* on the layers that JLCPCB lists. A via at the sensor and one at the plug join each to its contacts.
On the front, under the metal of the camera cell, only those at the plug are left.

| Pair | Length on this board, through both vias |
|---|---|
| D0, D2 | 8.6 and 8.4 mm |
| Clock, D1, D3 | 10.7, 12.1 and 17.5 mm |

They differ on purpose. Each lane has the place on the flex where its way here and its way on board A come out most like the clock's, for the left camera and for the right one: at most *28 ps* of the 56 that
[the standard leaves the wiring](../../docs/boards.md#do-the-lanes-arrive-together) (D-114). So a new track for one of them concerns the whole way: run [`lanes.py`](../tools/lanes.py) after it.

## Heat

The board gives off *1.0 W* at Sony's highest currents, and **it needs the camera cell as its heat sink**. *Simulated:*

| Case | Sensor | Hottest copper |
|---|---|---|
| Hanging in 40 °C still air | *163 °C* | *168 °C* |
| Front clamped to a cell at 45 °C | *54 °C* | *59 °C* |

The clamped case takes a guess for the joint. With the film and the gaps as drawn the [calculation of the whole goggle](../../mechanical/heat/README.md) puts the sensor
only *5 °C* above the housing.

On the hottest day, 49 °C in still air, the cell stands at *75 °C*. At Sony's highest currents the sensor's warmest land then comes to *83 °C*, and the sensor is made for 85. The flex connector
comes to *79* of 85, U4 to *89* of 125 °C. [`padheat.py`](../tools/padheat.py) works that out from `sensor-board.pads.toml`.
**The order has to ask for 1 oz of copper inside:** with the usual 0.5 oz the sensor would come to *86 °C*.

So never run it bare on the bench at full rate for long. In the goggle model the cell bears on the board's whole
front face around the sensor, 189 mm2, through a 0.1 mm insulating thermal film. Don't leave the film out: there are live tracks under
the solder mask there. The real temperature is still to be measured (Q-52). A hot sensor is also a noisy one: by [ZWO's measurement](https://www.zwoastro.com/product/asi585mc-mm-pro/)
its dark current doubles every 5 °C ([what that costs at night](https://aqsnyder.github.io/fusion_nods/low-light.html#what-to-expect-at-night)).

## Assembly

- **The sensor takes one reflow only,** within 72 hours after its dry bag was opened. Preheat 60 to 120 s at 150 to 180 °C, then 10 to 30 s above 230 °C, peak 240 ±5 °C. Its cover glass bears 245 °C at most.
  Solder the back first, the sensor last. If it lay open for longer, bake it once, 24 hours at 125 °C.
- **No X-ray of the sensor,** nor of a board that carries it: that can damage it. So the solder joints under it can't be looked at. A bare board with a sensor only laid on shows whether the lands fit.
- Keep the protective tape on the glass until the board is on its cell, and work clean.
- Hand soldering the sensor is not possible: 122 lands under the package.

## Bring-up

1. Build one board **without the sensor** first. Check for shorts at TP1 to TP4 against TP5 (ground).
2. Feed 3.8 V, limited to 50 mA. Raise `CAM_EN`. Expect 1.095 V at TP2, 1.8 V at TP3, 3.3 V at TP4.
3. Record all three rails on and off with a scope, and compare with the order above. No edge may be steeper than 25 mV/us.
4. Only then build one with the sensor. Read a register over I2C at 0x1A before starting the lanes.

## Before an order

- [x] Land pattern and pin 1 against Sony's package drawing: they agree, 2026-12-24 (Q-50).
- [ ] One sensor laid on a bare board, before one is soldered.
- [x] A six-layer stack-up that a fab lists, and the pairs' width on it: they stay as drawn, 2026-12-25 (Q-53).
- [ ] A quote for the bare sensor. [RESTAR FRAMOS](https://www.restarframos.com/amer-en/product/image-sensors-and-vision-components/image-sensors/sony-starvis-2-imx585aamj1-c/) has it in stock, 2026-12-25 (Q-54). What the other parts
  cost and how many there are stands in [the order list](../../order/README.md).
- [ ] U3 and U4 against TI's own CAD file. U2 was compared on 2026-12-22 and matches in pads and pins. TI's files may not be
  published, so the footprints here stay our own drawings; the results of all boards go into `hw/lib/CHECKED.md`.
- [ ] The 3D bodies of U1, U3 and U4 are plain stand-in blocks: check the fit with the real heights. The camera cell in the housing's model has 3.2 mm of room
  for U1, which is 2.62 ±0.2 mm high.
- [ ] Finish and colours in `fab-rules.toml` (ENIG, matte black mask) are proposals.

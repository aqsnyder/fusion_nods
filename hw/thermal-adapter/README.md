# Thermal adapter (board C)

Carries the mate of a Teledyne FLIR Boson or Boson+ (80-pin Hirose DF40) and plugs onto QSE1 of Efinix's
FMC-to-QSE adapter card on the Ti180 J484 development kit. It gives the core a clean, switched 3.3 V, buffers
every core signal at 1.8 V with 33 Ω in series, and routes external sync so that it works in either direction.
The board reaches out over the card's edge, so that the core stands free beside the card and a camera and an
eyepiece fit 31 mm next to it, as in the goggle (D-59).

**Revision 0.1 is a draft for review. Nothing has been ordered.** It is meant to be proven on a used Boson 320
before a Boson+ is connected (D-5, THM-4).

![Both sides of the board, drawn by KiCad](../../docs/assets/img/boards/thermal-adapter.png)

| | |
|---|---|
| Size | 51.5 × 46.0 mm, 4 layers, 1.6 mm |
| Layers | L1 parts and signals, L2 solid ground, L3 supply planes in ground, L4 signals, J2 and the core's decoupling |
| Fab | [JLCPCB's JLC04161H-7628](../tools/stackups.py), 1 oz of copper outside, 0.5 oz inside (D-116). Rules `jlcpcb-multilayer`: 0.15 mm track and gap, 0.5/0.2 mm vias at J1, 0.6/0.3 mm elsewhere. Also passes `pcbway-standard` |
| Parts | 104, all with `MPN` and `Manufacturer`; 0402 passives, one 0.4 mm pitch connector (J1), one 1.5 mm DFN (U1) |
| Checks (2026-12-26) | ERC 0. DRC 0 errors and 0 warnings with schematic parity. 58 of its 61 labels were 0.8 mm high, too small for JLCPCB; now they are 1.0. `fab.py verify` and `check` pass. No via's hole opens in a soldered pad ([`holes.py`](../tools/holes.py)) |
| kicad-physics, [records](thermal-adapter.physics) | Buck hot loops 1.3 and 1.5 nH (limit 3). While the core's shutter moves (1.03 A) the host's 5 V loses 68 mV on its way across the board, the core's 3.3 V 12 mV behind its ferrite bead, every other supply at most 9 mV. 0.48 W, 85 °C at U1 in air of 30 °C. USB pair 92 Ω |
| kicad-spice, [records](thermal-adapter.spice) | Every limit met on TI's own models: see Simulation below |
| kicad-assembly, [drawings](assembly) | Assembly drawings, both sides, and the pick list: 78 parts, 32 part numbers |
| kicad-review, [notes](thermal-adapter.review.toml) | Nothing grave. 3 notes on what a reviewer should look at, each at its part |
| kicad-fab-package | `kicad-macrofab-bom` and `kicad-fab-export` build the JLCPCB package from the commit with no failed check. One warning stays: no part has an LCSC number |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass. No part was imported: J1, J2 and U1 are our own drawings, compared with the makers' drawings and files ([list](../lib/CHECKED.md)) |

The schematic PDF's cover, architecture and mechanical pages come from `frontpages.json`. The sheets, the board
and the library parts are generated: see [`gen/README.md`](gen/README.md) before changing anything by hand.

## What is on it

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/thermal-adapter_architecture.svg)

- **Supply.** 5 V from USB-C (J3) or from the host connector, chosen by JP1. A TPS25200 eFuse (U4) limits the
  input to about 1.7 A and clamps it. A TPS62826A buck (U1) makes 3.40 V, as on [board A](../main-board/README.md#the-thermal-cores-33-v). A TPS22918 load switch (U2) turns the
  core's rail on in about 0.5 ms (FLIR asks for 1 ms or less), then a ferrite bead and 32 µF, and four more
  capacitors under J1. A TLV75518 (U3) makes 1.8 V for the buffers from the switched rail, so the I/O is never
  powered while the core is off.
- **Core enable.** JP2 at `ON` turns the core on when the buck reports power good. At `HOST` the FPGA does it
  through `HOST_PWR_EN`.
- **Video and UART out.** `cmos_data[15:0]`, `pclk`, `vsync`, `hsync`, `valid` and `uart_sout` go through three
  SN74AVC8T245 (U6 to U8, A side at the core, B side at the host, both at 1.8 V) and 33 Ω arrays. Nothing the
  host does reaches a core pin directly, and a core pin never sees more than 1.8 V.
- **UART in and reset.** `uart_sin` through an SN74LVC1T45 (U10). Reset through an open-drain 74LVC1G07 (U11)
  with no pull-up on the core pin, which FLIR requires to float during boot.
- **External sync, either way.** An SN74LVC1T45 (U9) between the core's `EXT_SYNC` and the host.
  `HOST_SYNC_DIR` high (its default, pulled up) drives the host from the core, which is how a Boson that is the
  sync master works. Low drives the core from the host, for a core slaved to the display (Q-4).
- **USB.** The core's USB 2.0 goes to J3 through a USBLC6-2, so FLIR's own software can talk to the core on
  the bench with no FPGA. Its sense pin takes 5.25 V at most, so give this board a computer's port, not a charger, which may
  bring 5.5 V.
## Simulation

[`thermal-adapter.spice.toml`](thermal-adapter.spice.toml) names three circuits. They run on TI's own models, which are
not ours to pass on: [`spice-models/models.toml`](spice-models/models.toml) says where to get them.

- **Input eFuse (U4).** 5 V passes. With 12 V on the 5 V input by mistake, `+5V` rises to 5.4 V (U1 stands 6 V) and then
  U4 switches off.
- **Core switch (U2).** The core's supply is up in *0.5 ms* (FLIR asks for 1 ms or less) and dips to 3.29 V when the core's
  shutter moves and it takes 1.03 A instead of 0.48 A. With every part at its worst *3.20 V* are left at its pins (3.14 V
  asked). `+1V8` peaks at 1.90 V (1.98 V allowed). Both are at 0 V after switching off.
- **Buck (U1).** *0.8 to 1.6 mV* peak to peak of ripple at the core (60 mV allowed). Capacitors at their value under
  voltage are estimates.

## Jumpers and test points

| | |
|---|---|
| JP1 | 5 V source: shunt at `USB` or at `HOST` |
| JP2 | Core enable: `ON` or `HOST`. Where the microcontroller does it, no shunt: its pin PB6 comes to the middle pin through 10 kΩ, because the buck holds this line low until its output is good |
| JP3, JP4 | Core current. JP4 is a closed solder bridge; cut it and put a meter across the JP3 pins |
| JP5 | Closed solder bridge; cut it to turn the green LED (core rail on) off |

Test points are bare 1 mm pads with the net name beside them: `+3V3`, `+3V3_BOSON`, `+1V8`, `+3V3_HOST`,
`CORE_EN`, `FAULT`, `RESET_N`, `OE_N`, `PCLK`, `VSYNC`, `HSYNC`, `VALID`, `D0`, `EXT_SYNC`, `UART_TX`,
`UART_RX` and three `GND`. Everything in the bottom row but `+3V3_HOST` is a 1.8 V signal.

## Host connector J2 (pin map for the gateware)

Samtec QTE-020-01-F-D-A on the bottom, onto J1 "QSE1" of the FMC-to-QSE card, whose jumpers stay as they come, on 5-6 and 7-8.
What else stands on the kit: [the bench](../../docs/bench.md). The table is `HOST` and `FPGA` in [`gen/design.py`](gen/design.py); the
Ti180 names are from Efinix's card and kit schematics and pinout table, read 2026-12-15.

| J2 pin | Net | Core signal (J1 pin) | FMC pin | Ti180 pin name | Ball | Bank |
|---|---|---|---|---|---|---|
| 1 | `+3V3_HOST` (test point only) | | | | | |
| 2 | `HOST_SYNC_DIR` | | H10 | GPIOR_P_23_CLK12_P | A15 | 3B |
| 3 | `+5V_HOST` (to JP1) | | | | | |
| 4 | `HOST_EXT_SYNC` | EXT_SYNC (72) | H11 | GPIOR_N_23_CLK12_N | A16 | 3B |
| 7 | `HOST_D0` | d0 (77) | G15 | GPIOR_P_19 | C14 | 3B |
| 8 | `HOST_VALID` | valid (78) | G12 | GPIOR_P_21_CLK14_P | E13 | 3B |
| 9 | `HOST_D1` | d1 (62) | G16 | GPIOR_N_19 | D14 | 3B |
| 10 | `HOST_HSYNC` | hsync (73) | G13 | GPIOR_N_21_CLK14_N | E14 | 3B |
| 13 | `HOST_D11` | d11 (48) | C18 | GPIOR_P_18 | B13 | 3B |
| 14 | `HOST_D3` | d3 (56) | G2 | GPIOT_P_20_CLK23_P | C22 | 2B |
| 15 | `HOST_D15` | d15 (38) | C19 | GPIOR_N_18 | C13 | 3B |
| 16 | `HOST_D9` | d9 (46) | G3 | GPIOT_N_20_CLK23_N | C21 | 2B |
| 19 | `HOST_PCLK` | pclk (55) | C14 | GPIOR_P_20_CLK15_P | C15 | 3B |
| 20 | `HOST_D6` | d6 (32) | C10 | GPIOR_P_22_CLK13_P | G11 | 3B |
| 21 | `HOST_D2` | d2 (51) | C15 | GPIOR_N_20_CLK15_N | B15 | 3B |
| 22 | `HOST_VSYNC` | vsync (53) | C11 | GPIOR_N_22_CLK13_N | G12 | 3B |
| 25 | `HOST_D10` | d10 (45) | G18 | GPIOR_P_17 | E11 | 3B |
| 26 | `HOST_D12` | d12 (47) | H7 | GPIOR_P_24_CLK11_P | D16 | 3B |
| 27 | `HOST_D13` | d13 (41) | G19 | GPIOR_N_17 | E12 | 3B |
| 28 | `HOST_UART_TX` | uart_sout (43) | H8 | GPIOR_N_24_CLK11_N | C16 | 3B |
| 31 | `HOST_D4` | d4 (27) | G6 | GPIOR_P_16_PLLIN1 | A14 | 3B |
| 32 | `HOST_D7` | d7 (31) | H16 | GPIOT_P_12_EXTFB | G22 | 2B |
| 33 | `HOST_PWR_EN` | | G7 | GPIOR_N_16 | A13 | 3B |
| 34 | `HOST_D5` | d5 (28) | H17 | GPIOT_N_12 | H22 | 2B |
| 37 | `HOST_RESET_N` | RESET (24) | H4 | GPIOT_P_13_CLK16_P | H19 | 2B |
| 38 | `HOST_D8` | d8 (25) | H19 | GPIOB_P_15_CLK2_P | C3 | 4B |
| 39 | `HOST_UART_RX` | uart_sin (33) | H5 | GPIOT_N_13_CLK16_N | J19 | 2B |
| 40 | `HOST_D14` | d14 (21) | H20 | GPIOB_N_15_CLK2_N | B3 | 4B |

Ground: 5, 6, 11, 12, 17, 18, 23, 24, 29, 30, 35, 36 and the centre blades. The card pulls pins 32, 34, 37, 38,
39 and 40 to VADJ through 10 kΩ, so `HOST_PWR_EN` is not on one of them: the core stays off until the FPGA wants
it. The pixel clock is on a clock-capable pin of bank 3B. Six video signals (d3, d5, d7, d8, d9, d14) land in
banks 2B and 4B because QSE1 has only twenty bank 3B pins; at 27 MHz that is a timing constraint to write, not
a problem.

## Bring-up, in this order

1. **Before anything is fitted to J1**, compare the board with the core in hand: the silkscreen `1`, `2` and
   `79` at J1, 3.3 V on pads 2, 4, 6 and 8 (the corner marked `2`), ground on pad 1. The footprint's numbering
   follows figure 5 of FLIR's datasheet, not a measured part. A connector turned by 180° puts 3.3 V on signal
   pins.
2. No core, JP2 open, 5 V on USB-C: `+3V3` reads 3.36 to 3.44 V, `FAULT` is high, `+3V3_BOSON` and `+1V8` read 0 V.
3. JP2 at `ON`: `+3V3_BOSON` 3.36 to 3.44 V and `+1V8` 1.8 V. With a 3.3 Ω load on `+3V3_BOSON`, as much as the core's shutter
   takes, measure the voltage (3.25 V or more), the rise time (1 ms or less) and the ripple (60 mVpp or less) there.
4. On the kit, before this board is plugged on: jumper off PT10, as Efinix's
   [guide](https://www.efinixinc.com/docs/ti180j484-devkit-ug-v1.5.pdf) asks before the first power-up; bank jumpers J10
   to J13 at 1.8 V, which is how they come. **Erase the kit's flash:** the example design in it starts by itself and drives
   these very pins, where Efinix's HDMI card sits. The kit's `FMC_VADJ`, 3.3 V, doesn't reach the card as the kit is sold;
   if R140 to R143 are fitted, turn it down to 1.8 V with VR1 first, measured at J8. Then check that no signal pin of
   QSE1 sits above *2 V*.
5. Fit the Boson 320. Measure the core's current across JP3. Talk to it over USB with FLIR's software and
   make [its settings](../../docs/thermal.md#what-has-to-be-set-once), then talk to it over the UART from the FPGA, then look at `PCLK`,
   `VSYNC` and `VALID` on the test points.

## Open before an order

- **J1 orientation and the core's mounting holes (Q-28).** The Boson's rear M1.6 hole positions are in FLIR's
  Mechanical IDD, which needs a login. Revision 0.1 has no holes for the core; it is held by the connector
  alone. The silkscreen corner marks show the body from datasheet figure 5, ±1 mm.
- **The FMC-to-QSE card (Q-29).** H1 and H2 are M3 slots on J2's axis, 29.6 mm apart ±1 mm. In the photographs of
  Efinix's [user guide](https://www.efinixinc.com/docs/ti180j484-devkit-ug-v1.5.pdf) the holes beside every
  such connector are 29.65 mm apart, measured by the 0.8 mm pitch of its pins, and the numbers printed there show
  the even pins at the card's outer edge. J2 is turned accordingly since 2026-12-24: J1 lies 16 mm outside the card's edge.
  Before that the board would have lain over the card. Compare with the card in hand before ordering.
- **Stack-up.** The USB pair is drawn for 90 Ω on the layers that JLCPCB lists. Another fab means other layers in
  [`stackups.py`](../tools/stackups.py) and the pair's width worked out again (Q-10).
- **3D models.** J1 and J2 are stand-in blocks of the right size; J3 and the rest are KiCad's.
- **Signal tracks.** An autorouter's list, corrected by hand and not length matched. 43 places where a track crosses from
  ground to a supply plane, or changes layer away from a capacitor, are accepted: 1.8 V signals of 27 MHz or less, with
  33 Ω in series, and lines that are set once and then rest.

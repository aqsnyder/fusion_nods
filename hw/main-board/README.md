# Main board (board A)

The goggle's computer: takes two cameras and the thermal core, drives the two screens, and makes every supply in the head
unit from the battery. It lies in the bay under the housing, 92.4 x 24.0 mm.

**Revision 0.1 is a draft. Nothing has been ordered.** @STATE@

| | |
|---|---|
| Size | 92.4 x 24.0 mm with chamfered ends, 1.6 mm, 12 layers, from `mechanical/ecad/main-board_*` (Onshape v0.4). Parts up to 2.4 mm on top, 2.0 mm below, 1.0 mm in the strip where the screen cables cross |
| Layers | S1 G2 S3 G4 S5 **P6 P7** S8 G9 S10 G11 S12: six for signals, each beside a ground plane, two for supplies |
| Lines | 0.09 mm singles, about 53 ohm. 0.08 mm pairs with a 0.09 mm gap, about 97 ohm. Vias 0.33/0.15 mm, filled and plated over, so they may sit in pads |
| Fab profile | `jlcpcb-bga-12layer`, made for this board from JLCPCB's published limits (Q-56) |
@CHECKS@

Everything here is generated: see [`gen/README.md`](gen/README.md).

## Circuit

| Block | Parts | Notes |
|---|---|---|
| FPGA | U1 Efinix TI180J484C4 | Two CSI-2 inputs, four DSI outputs, 16-bit thermal video in a 1.8 V bank, light strobes |
| Memory | U2 ISSI IS43LQ32256B, LPDDR4 x32, 8 Gbit | Both channels share the address bus, as the FPGA's controller wants. The clock passes channel A's balls, then B's |
| Configuration | U3 W25Q128JW, 1.8 V quad flash | The microcontroller can also load the FPGA and program the flash through the FPGA's JTAG |
| Control | U4 STM32G474CEU6 | Buttons, light levels, battery gauge, supplies, USB. SPI, UART and an interrupt to the FPGA |
| Motion | U5 LSM6DSV16X | SPI to U4 |
| Clock | X1 25 MHz, U22 LMK1C1102 | One copy to the PLLs at the FPGA's front edge, one to those at the rear |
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

All seven converters are TPSM82903 modules, 3 V to 17 V in, 3 A, 3 x 2.8 x 1.6 mm with the inductor inside. Each step waits for the one
before in hardware; the firmware only raises `PWR_EN`. The battery goes on to board F unswitched.

`3V3_CORE` for the thermal core comes from +3V3 through U17 and a bead. U17 turns on only when the microcontroller asks **and** the
FPGA has finished configuring, so that nothing drives the core's 1.8 V pins while it is off (THM-4).

## Connectors

| Ref | To | Part | Pin list |
|---|---|---|---|
| J1 | Battery pack (board E) | Molex 78171-0006 | 1, 2 battery; 3, 4 ground; 5 `SCL`, 6 `SDA`, pulled up here |
| J2 | USB-C | GCT USB4105-GF-A | |
| J3 | Board F | Hirose FH12-20S-0.5SH | Pin n here is pin 21 - n in board F's list |
| J4, J5 | Screens, left and right | I-PEX 20682-030E-02 | [A to D](../../docs/boards.md#a-to-d-one-cable-per-eye) |
| J6, J7 | Cameras, left and right | Hirose FH26W-39S-0.3SHW(60) | [B to A](../../docs/boards.md#b-to-a-one-flex-per-camera) |
| J8 | Thermal core | Hirose FH26W-39S-0.3SHW(60) | [Thermal core to A](../../docs/boards.md#thermal-core-to-a) |

`POD_x_EN` (pin 9 to each screen) starts and stops the screen's supplies on board D: keep `VPOD` on for 0.5 s after it goes low. Keep
the cameras' 3.8 V on for 0.2 s after `CAM_x_EN` goes low, and hold a camera's `INCK`, `XVS`, `XHS`, `XCLR` low until it is on.

### Microcontroller pins

| Function | Pins |
|---|---|
| Buttons 1, 2, 3 | PC13, PC14, PC15 |
| Flood level, spot level, arm; LED temperature | PB0, PB1, PB2; PA0 |
| `PWR_EN`, `SYS_PG`, multiplexer status | PC4, PF1, PF0 |
| Battery and USB voltage | PA1 (100k over 40k2), PA3 (100k over 100k) |
| Screen supplies left, right; thermal core; USB select | PC10, PC11; PB6; PB9 |
| FPGA: `CRESET_N` (open drain), `CDONE`, SPI, interrupt, UART | PA8, PA2, PA4-PA7, PB10, PA9 and PA10 |
| FPGA JTAG: TMS, TCK, TDO, TDI | PA15, PB3, PB4, PB5 |
| Motion sensor: SPI, interrupt | PB12-PB15, PB11 |
| Battery gauge `SCL`, `SDA` | PC6, PB7 |
| USB; debug | PA11, PA12; PA13, PA14, PG10, PB8 on test pads |

## Before it is ordered

- **J4 and J5 stand on a guessed land pattern** and the board says PROVISIONAL beside them. I-PEX's drawing is needed (Q-55).
- **The fab must confirm** 0.15 mm holes in a 1.6 mm board, 0.08 mm lines, and the stack-up with its impedances (Q-56).
- **The core's current is a guess** until the gateware has been through Efinity's power tool (Q-57).
- **The memory bus has not been simulated**, only its lengths checked (Q-58).
- Check the Pico-EZmate footprint and the way round of every cable on the makers' drawings, as for board F.

## Bring-up order

1. No cables fitted. 8 V, current limited to 0.1 A, at J1: +3V3 only. Program U4 on TP11 to TP14.
2. Raise `PWR_EN`. Check +0V95, +0V85, +1V8, +3V3_FPGA, +1V1, then +5V3 and +3V8, in that order, on TP3 to TP9.
3. FPGA over JTAG (TP15 to TP18): read its ID, load a design that blinks, then write U3.
4. LPDDR4 with Efinix's memory test, first at half speed.
5. A screen, then a camera, each with its supply measured before the cable goes in. The thermal core comes last, and not before
   board C's bench tests have passed.

## Possible sources

Distributors that normally carry these makers. Stock and price were not checked, and nothing was ordered.

| Refs | Part | Maker | Look at |
|---|---|---|---|
| U1 | TI180J484C4 | Efinix | DigiKey |
| U2 | IS43LQ32256B-053BLI | ISSI | DigiKey, Mouser |
| U3 | W25Q128JWPIQ | Winbond | DigiKey, Mouser, LCSC |
| U4, U5, U21 | STM32G474CEU6, LSM6DSV16XTR, USBLC6-2SC6 | STMicroelectronics | st.com, DigiKey, Mouser |
| U6-U12 | TPSM82903SISR | Texas Instruments | ti.com, DigiKey, Mouser |
| U13-U20, U22 | TPS2121RUXR, TPS22919DCKR, TPS22918DBVR, SN74LV1T08DCKR, TS3USB30ERSWR, LMK1C1102PWR | Texas Instruments | ti.com, DigiKey, Mouser |
| J1 | 78171-0006 | Molex | DigiKey, Mouser |
| J2 | USB4105-GF-A | GCT | DigiKey, Mouser |
| J3, J6-J8 | FH12-20S-0.5SH(55), FH26W-39S-0.3SHW(60) | Hirose | DigiKey, Mouser |
| J4, J5 | 20682-030E-02 | I-PEX | DigiKey, Mouser |
| X1 | ECS-2520MV-250-BN-TR | ECS | DigiKey, Mouser |
| Passives | ERJ-2RKF, GRM and BLM series | Panasonic, Murata | DigiKey, Mouser, LCSC |

Every symbol carries its `MPN` and `Manufacturer`. The 3D models of U1, U2, the converters, U13 and J1 are plain boxes of the right size where
KiCad has none.

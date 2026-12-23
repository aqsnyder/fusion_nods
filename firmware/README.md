# Firmware

Microcontroller firmware: everything that is not a pixel. Not started, except for the list of the FPGA's registers, which the gateware writes. The
microcontroller is an STM32G474 on board A (D-45). Design notes: [docs/processing.md](../docs/processing.md).

## What it does

| Function | Detail |
|---|---|
| Thermal core | FLIR Boson UART command protocol: configuration, flat-field correction, status |
| Low-light sensors | IMX585 register setup over I2C, with the uppermost row first. Exposure and gain from the FPGA's light meter, 2 x 2 pixels at night (D-76) |
| Screens | Start-up commands over I2C, turned by 180 degrees; supply sequencing enables |
| FPGA | Bitstream load; registers and tables over SPI, listed in [`include/fpga_regs.h`](include/fpga_regs.h): 29,184 words of tables at every start, *47 ms* at 20 MHz. The I2C lines, supplies and resets of cameras and screens run through it too |
| Calibration | The tables of this one goggle, made on a computer by [`gateware/model/tables.py`](../gateware/model/tables.py), stored in flash |
| UI | Buttons or encoder: mode, brightness, boresight trim, near preset, illuminator |
| IMU | Gyro over SPI. The noise reduction needs it for every picture: how far has each part of it moved? |
| Battery | Fuel gauge readout for the signs in the picture |
| Update | USB for firmware and FPGA bitstream |

## What the FPGA wants, and when

| When | What |
|---|---|
| Once, after the bitstream | The tables of this goggle, the lists of bad pixels, the small picture with the signs ([`gateware/model/signs.py`](../gateware/model/signs.py) draws it) |
| A camera goes on | Bit 0 or 1 of `LINES`. The FPGA gives it supplies, reset and clock in the order that it needs and says after *110 ms*, in bit 16 or 17 of `I2C_WAITING`, that its lines may be used. Then the setup through the queue `I2C`, the end of standby, and 24 ms later bit 4 or 5 of `CTRL`, which starts its sync lines |
| Every picture, on the interrupt | The shifts of 2 x 135 tiles with the number of the coming picture (0.5 ms on the line), worked out as in `Night.shifts` of [`gateware/sim/night.py`](../gateware/sim/night.py): whole pixels, and what is left over counts for the next picture. Then the two light meters, and a new exposure as one message to both cameras, so that both change in the same picture |
| Head still on a dark night | Longer exposures (D-82): `HOLD` with the number of the coming picture, on the interrupt of each picture that the cameras shall not send. One before each that they send gives an exposure of two pictures, three in a row one of four. What the head turns meanwhile has to stay under a pixel of the night picture: two below *1.4 degrees per second* by the gyro, four below *0.7*. The shifts go on for every picture and stand for the middle of its exposure. `NR_MOST` begins at 2 and goes up by one with each long exposure, to 16 for two pictures and 8 for four: under clouds that leaves *a fifth less noise* after three of them than if the old average kept its weight |
| Dusk | Cameras to 2 x 2 pixels with about 16 steps to an electron; bits 7 and 8 of `CTRL`; the list of bad pixels and the tone table for these pixels; `HOT` 160. `NR_LIFT` 2 in starlight, 1 or 0 as it gets brighter. At dawn all of it back |
| A new minute, or a button | The letters that change, and where the signs stand: `SIGN_A` to `SIGN_B_RIGHT` |

**The gyro's zero has to be measured again and again.** The simulation of the noise reduction assumes that it is known to 0.1 degrees per second. Its maker allows
[1 as delivered, and 0.006 more for each degree of warming](https://cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf). With 1 the average is still nearly as quiet, but
what holds still smears over *5 to 6 pixels*, a quarter of a degree.

**Set `UCPD1_DBDIS` in `PWR_CR3` first of all.** PB6 (`CORE_EN`) and PB4 (`JTAG_TDO`) are the microcontroller's USB-C pins as well, and it pulls them down
[while PA9 and PA10 are high](https://community.st.com/t5/stm32-mcus-products/disabling-the-pull-down-on-pb6-ucpd1-cc1-via-pa9/m-p/57998), which on board A is the serial line to the FPGA at rest.

## Planned layout

```text
firmware/
  include/    fpga_regs.h, made by gateware/regs/make.py
  app/        application
  drivers/    boson, imx585, screen, fpga, gauge, imu
  tests/      host-side unit tests (protocol encode and decode, calibration storage)
  tools/      PC-side scripts for calibration and register access
```

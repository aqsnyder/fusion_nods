# Firmware

Microcontroller firmware: everything that is not a pixel. Not started, except for the list of the FPGA's registers, which the gateware writes. The
microcontroller is an STM32G474 on board A (D-45). Design notes: [docs/processing.md](../docs/processing.md).

## What it does

| Function | Detail |
|---|---|
| Thermal core | FLIR Boson UART command protocol: configuration, flat-field correction, status |
| Low-light sensors | IMX585 register setup over I2C, with the uppermost row first. Exposure and gain from the FPGA's light meter, 2 x 2 pixels at night (D-76) |
| Screens | Start-up commands over I2C, turned by 180 degrees; supply sequencing enables |
| FPGA | Bitstream load; registers and tables over SPI, listed in [`include/fpga_regs.h`](include/fpga_regs.h): 23,040 words of tables at every start, *40 ms* at 20 MHz |
| Calibration | The tables of this one goggle, made on a computer by [`gateware/model/tables.py`](../gateware/model/tables.py), stored in flash |
| UI | Buttons or encoder: mode, brightness, boresight trim, near preset, illuminator |
| IMU | Gyro over SPI (for reprojection, if used) |
| Battery | Fuel gauge readout for the symbology overlay |
| Update | USB for firmware and FPGA bitstream |

## Planned layout

```text
firmware/
  include/    fpga_regs.h, made by gateware/regs/make.py
  app/        application
  drivers/    boson, imx585, screen, fpga, gauge, imu
  tests/      host-side unit tests (protocol encode and decode, calibration storage)
  tools/      PC-side scripts for calibration and register access
```

# Firmware

Microcontroller firmware: everything that is not a pixel. Not started. The MCU is not chosen yet (STM32G4/H5 or
RP2350, Q-9). Design notes: [docs/processing.md](../docs/processing.md).

## What it does

| Function | Detail |
|---|---|
| Thermal core | FLIR Boson UART command protocol: configuration, flat-field correction, status |
| Low-light sensors | IMX585 register setup over I2C |
| Displays | ECX335S SPI initialisation; rail sequencing enables |
| FPGA | Bitstream load, register access (mode, gains, LUTs, warp mesh) |
| Calibration | Stored in flash; loaded into the FPGA at boot |
| UI | Buttons or encoder: mode, brightness, boresight trim, near preset, illuminator |
| IMU | Gyro over SPI (for reprojection, if used) |
| Battery | Fuel gauge readout for the symbology overlay |
| Update | USB for firmware and FPGA bitstream |

## Planned layout

```text
firmware/
  app/        application
  drivers/    boson, imx585, ecx335s, fpga, gauge, imu
  tests/      host-side unit tests (protocol encode and decode, calibration storage)
  tools/      PC-side scripts for calibration and register access
```

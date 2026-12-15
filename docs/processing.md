---
title: Processing and latency
nav_order: 7
---

# Processing and latency

The working page for the FPGA, the microcontroller and the delay budget. Reasoning is in sections 6 and 7 of
the [study](01-architecture-study.md). Requirements: LAT-1 to LAT-5, SYS-3, SYS-6.

## Who does what

| | FPGA: Efinix Titanium Ti180 J484 with LPDDR4 | MCU: STM32G4/H5 or RP2350 (Q-9) |
|---|---|---|
| Owns | Every pixel | Everything else |
| Inputs | 2 x MIPI CSI-2 (low light), 1 x 16-bit parallel (thermal) | Buttons or encoder, IMU over SPI, battery gauge |
| Outputs | 2 x LVDS to the displays, sync to the thermal core and second sensor | Boson UART, sensor I2C, OLED SPI, illuminator PWM |
| Stores | Frame stores in LPDDR4 (noise reduction, thermal) | Calibration in flash |
| Updated by | Bitstream loaded by the MCU or from flash | USB |

The prototype uses the TI180J484C-DK development kit ($825, 75 week factory lead time). The custom main board
uses the same device, so the gateware carries over.

## Pixel pipeline

```mermaid
flowchart LR
  S[IMX585<br/>CSI-2 RX] --> C1[black level, defect,<br/>fixed pattern, gain, tone LUT]
  C1 --> F[spatial filter<br/>and blend]
  F --> X[FIFO to<br/>display timing] --> L[LVDS TX] --> P[ECX335S]
  C1 -. "previous frame, in parallel" .- M[(LPDDR4)]
  T[Boson<br/>parallel capture] --> M
  M --> A[AGC or CLAHE<br/>on 16-bit] --> U[upscale 2.58x<br/>and projective warp] --> F
  S -. frame timing .-> PLL[PLL / genlock] -.-> X
  PLL -. sync .-> T
```

The low-light path has line buffers only. Temporal noise reduction reads the previous frame from memory in
parallel and adds no delay. The thermal path is the only one with a frame buffer. In the binocular unit each eye
adds a small shift, rotate and scale stage of about 20-40 lines (0.3-0.6 ms).

## Latency budget

{: .guess }
All design figures. The latency rig replaces them with measurements.

| Low-light stage | Delay |
|---|---|
| Sensor readout and MIPI packetisation | under 0.1 ms |
| CSI-2 receive and corrections | 3-5 lines |
| Spatial filter and blend | 3-5 lines |
| Clock-domain FIFO | 2-8 lines |
| LVDS and panel source driver | 1-2 lines |
| **Total at 15.4 us per line** | **10-20 lines, 0.15-0.3 ms** (budget 5 ms) |

| Thermal stage | Boson+ | Boson 320 (prototype) |
|---|---|---|
| Core pipeline | about 6 ms | 24-25 ms |
| Wait for the next display frame, core slaved | about 1 ms | about 1 ms |
| Upscale, warp, blend | under 1 ms | under 1 ms |
| **Total** | **7-8 ms** | **26-27 ms** |

If the Boson+ cannot be slaved (Q-4) it free-runs at 6-23 ms, 14 ms on average.

| Measured | Low light | Thermal | Date | Setup |
|---|---|---|---|---|
| | not yet | not yet | | |

## Measuring it

An LED and a hot resistor in front of the lenses, a photodiode on the eyepiece, a scope on both. This rig is
built early in stage 1 and is the acceptance test for any thermal core.

## Low-light front end, two sensors

The front end is written with the sensor as a parameter so the prototype can run either the IMX585 or the SiOnyx
XRB-1350S (D-21, study 4.4): CSI-2 lane rate, crop, scale (1:1 for the IMX585, 1.226x polyphase for the XQE
with a 16 mm lens), defect correction (static map or dynamic), and sync direction (sensor as master, or the FPGA
timing generator driving both sensors and the Boson). The XQE adds 2-3 lines for the scaler, and up to about
2 ms of FIFO at the top of the frame if it cannot window its readout to the used rows (Q-26).

## Gateware function list

CSI-2 receive; fixed-pattern, defect and gain correction; temporal noise reduction; thermal capture, frame
buffer, AGC or CLAHE on 14/16-bit data, bicubic upscale and projective warp; fusion modes (alpha blend, thermal
threshold highlight, edge outline, thermal only, low light only); symbology overlay (battery, mode, boresight
reticle); LVDS transmit; display genlock. Source goes in [`gateware/`](https://github.com/aqsnyder/fusion_nods/tree/main/gateware).

## Firmware function list

Boson UART protocol; sensor I2C; OLED SPI initialisation; IMU; buttons; battery gauge; calibration in flash;
USB for firmware and bitstream update. Source goes in [`firmware/`](https://github.com/aqsnyder/fusion_nods/tree/main/firmware).

## Why there is no SoC in the path

A Jetson, RK3588 or Pi CM5 pipeline puts a full frame in memory, composes on a GPU and scans out on its own
vsync: 35-70 ms, about 25-30 ms when tuned, at 5-10 W. An SoC may be added later as a recording side channel
from a second MIPI output (SYS-8).

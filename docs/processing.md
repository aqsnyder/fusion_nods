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
| Inputs | 2 x MIPI CSI-2 (low light), 1 x 16-bit parallel (thermal) | Buttons, IMU over SPI, battery gauge |
| Outputs | 4 x MIPI DSI, two per screen; sync to the thermal core and both cameras; light strobes | Boson UART, camera and screen I2C, illuminator arm and level |
| Stores | Frame stores in LPDDR4 (noise reduction, thermal) | Calibration in flash |
| Updated by | Bitstream loaded by the MCU or from flash | USB |

The prototype uses the TI180J484C-DK development kit ($825, 75 week factory lead time). The custom main board
uses the same device in the same package (D-32), so the gateware carries over. The J484 package has four hard MIPI receivers and four
hard transmitters, each of four lanes at up to 2.5 Gbit/s ([datasheet](https://www.efinixinc.com/docs/titanium180-ds-v3.5.pdf)). Two
cameras use two receivers, two screens use all four transmitters. Efinix has a
[DSI transmitter core](https://www.efinixinc.com/docs/mipi-2-5g-dsi-tx-core-ug-v1.0.pdf) for them.

## Pixel pipeline

```mermaid
flowchart LR
  S[IMX585<br/>CSI-2 RX] --> C1[black level, defect,<br/>fixed pattern, gain, tone LUT]
  C1 --> W[scale and lens map<br/>about 35 rows]
  W --> F[blend and<br/>symbols]
  F --> X[FIFO to<br/>display timing] --> L[2 x DSI TX] --> P[1.03 inch screen]
  C1 -. "previous frame, in parallel" .- M[(LPDDR4)]
  T[Boson<br/>parallel capture] --> M
  M --> A[AGC or CLAHE<br/>on 16-bit] --> U[upscale 2.9x<br/>and projective warp] --> F
  S -. frame timing .-> PLL[PLL / genlock] -.-> X
  PLL -. sync .-> T
```

The low-light path has line buffers only. Temporal noise reduction reads the previous frame from memory in
parallel and adds no delay. The thermal path is the only one with a frame buffer.

**Scale and lens map** is the stage the wide goggle adds. Camera and screen have different pixel counts, and the pancake lens stretches
the picture by 8 % less at the edge than in the middle, so every screen pixel is looked up from a table and interpolated. From the
[ray trace](display-optics.md#eyepiece-ray-trace-results-2026-12-22), one screen row needs at most 33 camera rows at a time. The
same stage does the per-eye shift, turn and scale (DSP-6), and one table per colour removes the lens's colour fringes.

## Latency budget

{: .guess }
All design figures. The latency rig replaces them with measurements.

| Low-light stage | Delay |
|---|---|
| Sensor readout and MIPI packetisation | under 0.1 ms |
| CSI-2 receive and corrections | 3-5 rows |
| Scale and lens map, alignment | 35-45 rows |
| Spatial filter and blend | 3-5 rows |
| Clock-domain FIFO | 2-8 rows |
| DSI and the screen's own driver | 1-2 rows, and whatever the screen adds (Q-14) |
| **Total at 7.4 us per camera row** | **45-65 rows, 0.3-0.5 ms** (budget 5 ms) |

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
XRB-1350S (D-21, study 4.4): CSI-2 lane rate, crop, the lens map's table, defect correction (static map or dynamic), and sync
direction (sensor as master, or the FPGA timing generator driving both sensors and the Boson). The XQE may add up to about
2 ms of FIFO at the top of the frame if it cannot window its readout to the used rows (Q-26).

## Gateware function list

CSI-2 receive; fixed-pattern, defect and gain correction; temporal noise reduction; thermal capture, frame
buffer, AGC or CLAHE on 14/16-bit data, bicubic upscale and projective warp; scale and lens map per colour; fusion modes (alpha
blend, thermal threshold highlight, edge outline, thermal only, low light only); symbology overlay (battery, mode, boresight
reticle); DSI transmit on two ports per screen; display genlock. Source goes in [`gateware/`](https://github.com/aqsnyder/fusion_nods/tree/main/gateware).

## Firmware function list

Boson UART protocol; sensor I2C; screen start-up over I2C; IMU; buttons; illuminator; battery gauge; calibration in flash;
USB for firmware and bitstream update. Source goes in [`firmware/`](https://github.com/aqsnyder/fusion_nods/tree/main/firmware).

## Why there is no SoC in the path

A Jetson, RK3588 or Pi CM5 pipeline puts a full frame in memory, composes on a GPU and scans out on its own
vsync: 35-70 ms, about 25-30 ms when tuned, at 5-10 W. An SoC may be added later as a recording side channel
from a second MIPI output (SYS-8).

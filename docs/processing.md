---
title: Processing and latency
nav_order: 7
---

# Processing and latency

The working page for the FPGA, the microcontroller and the delay budget. Reasoning is in sections 6 and 7 of
the [study](01-architecture-study.md). Requirements: LAT-1 to LAT-5, SYS-3, SYS-6.

## Who does what

| | FPGA: Efinix Titanium Ti180 J484 with LPDDR4 | MCU: STM32G474 (D-45) |
|---|---|---|
| Owns | Every pixel | Everything else |
| Inputs | 2 x MIPI CSI-2 (low light), 1 x 16-bit parallel (thermal) | Buttons, IMU over SPI, battery gauge |
| Outputs | 4 x MIPI DSI, two per screen; clock and sync to both cameras, sync to the thermal core; the lights' pulses; I2C, supplies and resets of cameras and screens (D-79) | What is said over those lines, the thermal core's serial line, illuminator arm and level |
| Stores | The newest rows of each camera in its own memory blocks. LPDDR4 only for noise reduction (D-75) | Calibration in flash, sent to the FPGA at every start |
| Loaded from | Its own flash chip: first a small design that never changes, then one of two big ones (D-90) | Its own flash: a small loader that never changes, then one of two programs (D-89) |
| Updated | On the bench over JTAG, in the closed goggle by the microcontroller through the first design | On the bench over its debug pads or USB-C, in the closed goggle [through the battery's socket](firmware.md#updates-without-opening-the-goggle) (D-91) |

The prototype uses the TI180J484C-DK development kit ($825, 75 week factory lead time). Chip and kit have a sister on the same pads, in case they
are sold out: the Topaz Tz170 ([part forecast](part-forecast.md#a-second-fpga-for-the-same-pads), D-88). The custom main board
uses the same device in the same package (D-32), so the gateware carries over. The J484 package has four hard MIPI receivers and four
hard transmitters, each of four lanes at up to 2.5 Gbit/s ([datasheet](https://www.efinixinc.com/docs/titanium180-ds-v3.5.pdf)). Two
cameras use two receivers, two screens use all four transmitters. Efinix has a
[DSI transmitter core](https://www.efinixinc.com/docs/mipi-2-5g-dsi-tx-core-ug-v1.0.pdf) for them.

## Pixel pipeline

```mermaid
flowchart LR
  S[IMX585<br/>CSI-2 RX] --> C1[picture cut out, bad pixels, noise reduction,<br/>night filter, gain, tone LUT]
  C1 --> R[(up to 83<br/>camera rows)] --> W[scale and lens map<br/>per colour]
  W --> F[blend, round field<br/>and symbols] --> L[2 x DSI TX] --> P[1.03 inch screen]
  C1 -. "average of the last night pictures, beside the path" .- M[(LPDDR4)]
  T[Boson<br/>parallel capture] --> A[contrast<br/>on 16-bit] --> U[96 rows, upscale<br/>and projective warp] --> R
  G[one frame counter] -. sync .-> S
  G -. sync .-> T
  G -. sync .-> L
```

**Neither path keeps a whole picture.** Each has only the rows it needs at the moment. At night the [noise reduction](picture-path.md#by-starlight) reads the average of the last
pictures from the memory beside the path. It adds 0.09 ms, and the picture never waits for the memory. All of this is written and
[simulated at full size](picture-path.md).

**Scale and lens map** is the stage the wide goggle adds. Camera and screen have different pixel counts, and the pancake lens stretches
the picture by 8 % less at the edge than in the middle, so every screen pixel is looked up from a table and interpolated. Near the top
and the bottom one screen row runs over *about 100* camera rows from its middle to its ends. Every column keeps only those that it still needs, at most 63 in the
simulated goggles, because cameras and screens go down the view at the same pace ([which lens fits](picture-path.md#which-lens-fits)). The
same stage does the per-eye shift, turn and scale (DSP-6), and one table per colour removes the lens's colour fringes.

## Latency budget

{: .guess }
All design figures. The FPGA's own share comes from the [simulation](picture-path.md). The latency rig replaces them with measurements.

| Low-light stage | Delay |
|---|---|
| Sensor readout and MIPI packetisation | under 0.1 ms |
| CSI-2 receiver | 1-2 rows |
| Corrections, lens map, blend, in simulation | 17-68 rows, 41 on average |
| DSI and the screen's own driver | 1-2 rows, and whatever the screen adds (Q-14) |
| **Total at 7.4 us per camera row** | **0.1-0.6 ms, 0.4 ms on average,** at night up to 0.7 ms (budget 5 ms) |

The delay differs over the picture, because the lens bends the screen's rows against the camera's. At night, with 2 x 2 pixels added and noise
reduction, it is about 0.09 ms longer. All this is with the [longer lens](low-light.md#the-lens). Behind the shorter one the low-light picture is up to 0.9 ms old by day and 1.0 at night.

| Thermal stage | Boson+ | Boson 320 (prototype) |
|---|---|---|
| Core, from reading a pixel to sending it | about 8 ms: 6 ms of its own and 88 empty rows before the first of its picture | about 24 ms, *26* with its 44 empty rows |
| Contrast, warp, lens map, blend, in simulation | 0.6-1.0 ms, 0.8 ms on average, behind the shorter lens up to 2.0 | *Up to 5 ms, 2.7 on average,* with [its 6.3 mm lens](thermal.md#which-lens-the-stand-in-should-have) |
| **Total** | **8-10 ms** | **27-31 ms** |

If the Boson+ cannot be slaved (Q-4), whole thermal pictures have to wait in the memory chip for the camera's: *8 to 27 ms*, 17 on average.

| Measured | Low light | Thermal | Date | Setup |
|---|---|---|---|---|
| | not yet | not yet | | |

## Measuring it

A blink of light or of heat goes in at the front, a photodiode stands where the eye's pupil would be, and a scope shows both (LAT-4). The rig is built early in stage 1 and is the
acceptance test for any thermal core.

{: .guess }
Worked out on 2026-12-24, not built yet.

| | Light | Heat |
|---|---|---|
| **What blinks** | A white LED behind a piece of paper, a few millimetres before the camera's lens, so that it fills the picture | A closed mug of hot water, close before the core's lens. Between them a card with a hole of 3 mm, and a cardboard disc with a quarter cut out that turns on a PC fan at 5 V |
| **How fast it comes** | At once. A pixel that it reaches is white in less than *0.1 ms* | At 600 turns a minute the disc's edge runs at *2.5 m/s*, 40 mm from the middle, and opens the hole in *1.2 ms*. The core's own pixels then take *8 to 12 ms* to warm up |
| **Where the scope starts** | At the LED's voltage | At a second photodiode beside the hole, with an LED on the other side of the disc |
| **What should come out** | *0.1 to 0.6 ms*, and what the screen adds (Q-14): *17 ms* more if it keeps a whole picture | *27 to 31 ms* with the Boson 320, *8 to 10* with the Boson+ |

**The photodiode** is a BPW34 in a box of black card on the eyepiece. With a 9 V battery in series and a plain lead, not a 10:1 probe, the scope's own 1 MΩ is all it needs. A white picture of *200 cd/m²* gives it *1.4 µA*, so 1.4 V. The camera
reads row after row and the screen lights up the same way, so the voltage climbs by *80 mV* in every millisecond, beginning with the row that the camera was reading when the light came on. **The time from the LED
to the foot of that climb is the delay.** Heat fills only a small part of the view and gives so much less.

**The LED blinks 11 times a second.** That doesn't go into 60, so it comes on at another row each time, and the foot still has to stay where it is. If camera and screen didn't follow the same counter (LAT-3), it would
wander. Only a blink in the camera's pause between two pictures shows up to *0.8 ms* later. A Raspberry Pi Pico makes the blinks with
[one line of MicroPython](https://docs.micropython.org/en/latest/rp2/quickref.html): `PWM(Pin(15), freq=11, duty_u16=20000)`.

The study wanted a hot resistor instead. Even at ten times the power it is made for, one warms up by no more than *1 °C in a millisecond*, and the small ones that are so fast cover *0.3 %* of what the lens collects.

## Low-light front end, two sensors

The FPGA has to be able to run either the IMX585 or SiOnyx's camera (D-21, D-81). What differs between them stands in constants, registers and
tables: CSI-2 lane rate, rows and columns, the lens map's table, and defect correction (static map or dynamic). The FPGA's frame counter drives either
sensor and the Boson (D-44). What is written so far has the IMX585's rows and columns; the 1280 x 1024 of SiOnyx's fit inside the night picture of 1920 x 1082. What may not fit is
the time. The FPGA holds 90 rows, so the camera's have to come over *15 ms* or more, as the screen draws them. If they come faster, they have to wait in the LPDDR4 (Q-26).

## Gateware function list

Written, in [`gateware/`](https://github.com/aqsnyder/fusion_nods/tree/main/gateware), and [simulated](picture-path.md): one frame counter for cameras, core and
screens; the picture cut out of all that a camera sends (D-99); a list of bad pixels, black level, hot pixels, noise reduction over several night pictures with the LPDDR4, night filter, gain and tone; thermal capture, contrast
on 16-bit data, bicubic upscale and warp; scale and lens map per colour; the fusion modes (alpha blend, thermal threshold highlight, edge outline, thermal only, low light
only); signs for the wearer; a light meter for the exposure; the microcontroller's way in over SPI; the slow 1.8 V lines that board A leads through the FPGA.

Still to come: Efinix's CSI-2 receivers, DSI transmitters and memory controller in an Efinity project; perhaps a correction for every single pixel, if a warm sensor
shows a pattern of its own (Q-87).

**The slow lines** (D-79). The FPGA itself keeps the order in which a camera's supplies, reset, clock and data lines come up and go down, because no input of the sensor
may stand above its supply. Until it is loaded it can't: as all of its family it pulls its lines up a little then, and the boards hold against that (D-104, D-105). It has one I2C master with four buses and a queue: one message can go to both cameras, so a new exposure starts in the same picture on both sides.
A message to a camera waits while that takes over its settings, in the first rows after its start signal (page 27 of Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf)).
The lights are dimmed by 25 pulses in every picture. The cameras expose one row after the other, and when the exposure is a whole number of pulses, every row gets the
same light and there are no bands.

## Clocks

One of the FPGA's clock generators makes everything the picture needs from board A's 27 MHz (D-74): 27 x 44 = 1,188 MHz, divided by 8 for the picture path
(148.5 MHz), by 12 for the link cores (99 MHz) and by 60 for the screens' commands (19.8 MHz). A quarter of the picture path's clock goes to the cameras as `INCK`: 37.125 MHz, one of the five that the
[IMX585 takes](https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com). Cameras and FPGA must come from the same clock, or their rows drift against each
other. A second generator makes the memory's clock, for 2,484 Mbit/s.

From 25 MHz this can't be done in one step: the generators [take no less than 16 MHz and multiply by 255 at most](https://www.efinixinc.com/docs/titanium180-ds-v3.5.pdf), and
148.5 MHz is 297/50 of 25. Two in a row would do it, by way of 99 MHz. The development kit has [an oscillator of 74.25 MHz](https://www.efinixinc.com/products-devkits-titaniumti180j484.html) for this. Where each clock comes in, on board A and on the kit, and what is made of it:
[`gateware/boards/`](https://github.com/aqsnyder/fusion_nods/tree/main/gateware/boards).

## Firmware function list

Written, in [`firmware/`](https://github.com/aqsnyder/fusion_nods/tree/main/firmware), and [simulated](firmware.md): start, stop and what to do when a part fails; the setup of cameras, screens and
thermal core; the exposure; how far each piece of the night picture has moved, from the motion sensor; buttons, settings and signs; infrared lights; battery; calibration and settings in the flash. Off
when the goggle is flipped up, and on again when it comes down. Updates of both chips [without opening the goggle](firmware.md#updates-without-opening-the-goggle).

## Why there is no SoC in the path

A Jetson, RK3588 or Pi CM5 pipeline puts a full frame in memory, composes on a GPU and scans out on its own
vsync: 35-70 ms, about 25-30 ms when tuned, at 5-10 W. An SoC may be added later as a recording side channel
from a second MIPI output (SYS-8).

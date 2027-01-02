---
title: The bench
nav_order: 8.5
---

# The bench
{: .no_toc }

**The first prototype is one eye on a table** ([roadmap](roadmap.md#phase-1-monocular-bench-prototype), phase 1): Efinix's development kit with the same FPGA as board A, one camera, one screen,
a used Boson 320, and a bought board with our microcontroller. This page has every plug and every wire of it, worked out on 2026-12-24 so that nothing is missing when the parts are ordered.
Nothing has been bought, and nothing here has been tried.

1. TOC
{:toc}

## What plugs in where

![The kit seen from above. At its lower edge the left camera and the left screen, at its upper edge a card that brings out wires to the microcontroller, and on the right the FMC card with board C and the expansion card](assets/img/bench/wiring.svg)

Every connector is drawn where it really is.

| Connector | What goes there | |
|---|---|---|
| **P4** | Our [screen adapter](https://github.com/aqsnyder/fusion_nods/blob/main/hw/screen-adapter/README.md), then the goggle's own cable, and [board D](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md) with the left screen | The screen's 5.3 V come from a bench supply |
| **P2** | One of the two IMX477 camera cards. The left camera goes to the socket on its top side, by the 100 mm cable from the kit's box | All its jumpers on, as it comes. Compare pin 1 at both ends of the cable before anything gets power |
| **P1** | The other camera card, nothing at its sockets | All its jumpers off. It only brings out the microcontroller's SPI and 3.3 V |
| **J5** | The FMC-to-QSE card | Its jumpers stay on 5-6 and 7-8 |
| J1 of that card | [Board C](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md) with the Boson on it | |
| J2 of that card | The MIPI and LVDS expansion card | Nearly all wires start from its 40 pins |
| **P3** | Later a second screen adapter, for the right eye | |

**Jumpers on the kit:** the one on PT10 comes off before the kit gets power, as Efinix's [guide](https://www.efinixinc.com/docs/ti180j484-devkit-ug-v1.5.pdf) demands. J10 to J13 stay on 1-2 and
3-4, which gives the FPGA's pins 1.8 V.

{: .important }
The slow lines of P3 and P4, and two of P1, lead nowhere as the kit is sold. The guide lists them, but the [schematics](https://www.efinixinc.com/docs/ti180j484-dev-board-schematics-v1.0.pdf)
(page 8) show that their 0 ohm resistors aren't fitted: the FPGA's pins lead to the FMC connector instead. So the wires start from the cards on that connector, and nothing has to be soldered on the kit.

## Every wire

The numbers are those in the picture. *SPI card* is the camera card in P1, *expansion card 13* is pin 13 of the 40 on the expansion card, and *kit J9.8* is pin 8 of the kit's J9. The signals have the names that they
have on board A.

{: .important }
Most of the FPGA's pins here work at 1.8 V and stand no more, but the microcontroller works at 3.3 V. Where the two meet, the table asks for two resistors. Measure those pins before the FPGA is wired to them.

<!-- wires: made by gateware/boards/pins.py -->

**1. Microcontroller and FPGA**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `+3V3` | SPI card J3.2 | microcontroller 3V3 | 3.3 | its own USB socket stays empty, or two supplies feed the board |
| `GND` | SPI card J3.3 | microcontroller GND | 0 |  |
| `FPGA_SPI_SCK` | SPI card J1.9 | microcontroller PA5 | 3.3 | at most 10 cm, all four, with the ground beside them |
| `FPGA_SPI_CS_N` | SPI card J1.7 | microcontroller PA4 | 3.3 |  |
| `FPGA_SPI_MOSI` | SPI card J1.3 | microcontroller PA7 | 3.3 |  |
| `FPGA_SPI_MISO` | SPI card J1.1 | microcontroller PA6 | 3.3 |  |
| `FPGA_IRQ` | expansion card 37 | microcontroller PB10 | 3.3 |  |
| `FPGA_UART_TX` | expansion card 39 | microcontroller PA10 | 3.3 |  |
| `FPGA_UART_RX` | expansion card 8 | microcontroller PA9 | 1.8 | 1 kΩ in the wire, then 1.2 kΩ from pin 8 to ground: this pin stands 1.8 V only |
| `CDONE` | expansion card 10 | microcontroller PA2 | 1.8 | 1 kΩ to ground keeps it low until the FPGA has loaded |
| `PWR_EN` | expansion card 13 | microcontroller PC4 | 1.8 | 1 kΩ in the wire, then 1.2 kΩ from pin 13 to ground. The kit's FPGA can't be switched off: this holds its design in reset instead |
| `CRESET_N` | expansion card 13 | microcontroller PA8 | 1.8 | straight to the same pin, because it only pulls down |
| `GND` | expansion card 12 | microcontroller GND | 0 |  |

**2. Left camera**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `CAM_L_EN` | expansion card 7 | left camera XMASTER | 1.8 | high: the module follows |
| `CAM_L_XVS` | expansion card 2 | left camera XVS | 1.8 | starts each picture |
| `CAM_L_XHS` | expansion card 4 | left camera XHS | 1.8 | starts each row |
| `GND` | expansion card 6 | left camera GND | 0 |  |

**3. Left screen**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `POD_L_EN` | expansion card 32 | left screen adapter J4.1 | 1.8 |  |
| `GND` | expansion card 30 | left screen adapter J4.2 | 0 |  |
| `POD_L_RST_N` | expansion card 34 | left screen adapter J4.3 | 1.8 |  |
| `POD_L_SDA` | expansion card 38 | left screen adapter J5.1 | 1.8 |  |
| `GND` | expansion card 36 | left screen adapter J5.2 | 0 |  |
| `POD_L_SCL` | expansion card 40 | left screen adapter J5.3 | 1.8 |  |
| `POD_L_PWR` | microcontroller PC10 | left screen adapter JP2.2 | 3.3 | on the middle pin in place of the shunt |

**4. Thermal core**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `CORE_EN` | microcontroller PB6 | board C JP2.2 | 3.3 | on the middle pin in place of the shunt, with 10 kΩ in the wire: the board holds this line low until its supply is up |

**5. Motion sensor**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `+3V3` | microcontroller 3V3 | motion sensor 3V3 | 3.3 | cut the address jumper on its back, so that it speaks SPI |
| `GND` | microcontroller GND | motion sensor GND | 0 |  |
| `IMU_SPI_CS_N` | microcontroller PB12 | motion sensor CS | 3.3 |  |
| `IMU_SPI_SCK` | microcontroller PB13 | motion sensor SCK | 3.3 |  |
| `IMU_SPI_MOSI` | microcontroller PB15 | motion sensor SDI | 3.3 |  |
| `IMU_SPI_MISO` | microcontroller PB14 | motion sensor SDO | 3.3 |  |
| `IMU_INT1` | microcontroller PB11 | motion sensor INT1 | 3.3 |  |

**6. Buttons and what the microcontroller measures**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `BTN1` | microcontroller PC13 | front button | 3.3 | to ground through 1 kΩ, because the board's own key joins this pin to 3.3 V |
| `BTN2` | microcontroller PC14 | rear button | 3.3 | to ground. Close the board's solder bridge SB1 |
| `BTN3` | microcontroller PC15 | lower button | 3.3 | to ground. Close the board's solder bridge SB2 |
| `VBAT_SENSE` | microcontroller PA1 | microcontroller GND | 0 | through 39 kΩ. It means that there is no battery, and the line in the picture says USB |
| `LED_TEMP` | microcontroller PA0 | microcontroller GND | 0 | reads as no thermistor, so the lights stay at 30 % at most |

**7. For updates of the microcontroller, later**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `VBAT_SENSE` | microcontroller PA1 | adapter VBUS | 4.7 | through a Schottky diode and 100 kΩ. The 39 kΩ to ground stay |
| `GND` | microcontroller GND | adapter GND | 0 |  |
| `GAUGE_SDA` | microcontroller PB7 | adapter GP4 | 3.3 | 2.2 kΩ to 3.3 V |
| `GAUGE_SCL` | microcontroller PC6 | adapter GP5 | 3.3 | 2.2 kΩ to 3.3 V. The board's own lamp hangs on this pin and does no harm |

**8. Once the design lies in the kit's flash**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `CRESET_N` | microcontroller PA8 | kit J9.8 | 1.8 | instead of pin 13: the program restarts the FPGA with it whenever it goes on, which would wipe a design loaded over JTAG |

**9. For the second eye**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `CAM_R_EN` | expansion card 9 | right camera XMASTER | 1.8 |  |
| `CAM_R_XVS` | expansion card 14 | right camera XVS | 1.8 |  |
| `CAM_R_XHS` | expansion card 16 | right camera XHS | 1.8 |  |
| `GND` | expansion card 18 | right camera GND | 0 |  |
| `POD_R_EN` | expansion card 20 | right screen adapter J4.1 | 1.8 |  |
| `GND` | expansion card 24 | right screen adapter J4.2 | 0 |  |
| `POD_R_RST_N` | expansion card 22 | right screen adapter J4.3 | 1.8 |  |
| `POD_R_SDA` | expansion card 26 | right screen adapter J5.1 | 1.8 |  |
| `GND` | expansion card 29 | right screen adapter J5.2 | 0 |  |
| `POD_R_SCL` | expansion card 28 | right screen adapter J5.3 | 1.8 |  |
| `POD_R_PWR` | microcontroller PC11 | right screen adapter JP2.2 | 3.3 | on the middle pin in place of the shunt |
<!-- end of the wires -->

The lists behind these tables are in [`gateware/boards/`](https://github.com/aqsnyder/fusion_nods/tree/main/gateware/boards), together with the FPGA's pins on the kit and on board A, its clocks, and what every fast lane
carries. A program there follows each line through the boards as they are drawn.

## What is different from the goggle

The FPGA gets the same design, and the microcontroller nearly the same program: `python3 firmware/build.py` puts the bench's into `firmware/build/bench/`.

| | In the goggle | On the bench |
|---|---|---|
| **Supplies** | The microcontroller switches the FPGA's on and sees when they are good | The kit's are always on. The same line holds the FPGA's design in reset instead, so that a start goes the same way |
| **Eyes** | Both | The left one. The line in the picture says RIGHT OUT, and a new program is trusted when one eye had a picture |
| **Battery** | Its voltage, and what the pack says | None. The line says USB, and nothing switches itself off when it lies still |
| **FPGA's design** | From board A's flash | From a computer, each time the kit is switched on. The kit's flash is of another make, which our loader doesn't know |
| **Camera's clock** | 37.125 MHz from the FPGA | The module has its own. That is one register, a line in `firmware/private/camera.csv` |
| **Infrared lights** | On board F | The kit's lamps LED6 and LED7 blink in their place |
| **Thermal core** | Boson+, 640 x 512 | [Boson 320](thermal.md#which-lens-the-stand-in-should-have), 320 x 256. One bit in the calibration tells the FPGA, and [`bench.toml`](https://github.com/aqsnyder/fusion_nods/blob/main/firmware/tools/bench.toml) names the core and its lens |
| **Eyepiece** | The custom lens | The [ready-made one](display-optics.md#the-eyepiece-that-can-be-bought), which draws the picture *15 %* smaller on the screen. `bench.toml` says so, and the FPGA's tables follow |
| **Motion sensor** | On board A | On a small board that can lie any way round. Its axes go into `bench.toml` too |

## The camera's module

It needs a mono IMX585, all four lanes, and the sensor's sync pins on pads, because cameras, screens and thermal core all follow one counter in the FPGA (LAT-3). One that has all of it is Kurokesu's
[CAM-CSI](https://www.kurokesu.com/item/CAM-CSI): a board of 26 x 26 mm with a 22-pin plug, which fits the kit's camera card, and five pads for sync. The
[pinout](https://wiki.kurokesu.com/books/462x-csi-camera/page/pinout) is that of its sister with another sensor. Its [driver](https://github.com/Kurokesu/imx585-rpi-driver) knows the mono sensor, and a mode in which both sync lines come
from outside. With a colour IMX585 and without a mount it is [€227](https://www.kurokesu.com/item/585C-CSI) with tax. Its shop lists the mono version too, but neither the price nor the stock of the two together,
so that was asked on 2026-12-24. The [StarlightEye](https://shop.willwhang.dev/shop/p/starlighteye-v20), from $199, was sold out on 2026-12-24.

For the [first step](#what-to-buy-first), on a Raspberry Pi, no sync is needed, and InnoMaker's [CAM-IMX585-Mono](https://github.com/INNO-MAKER/CAM-IMX585) would do as well: a board of 38 x 38 mm with a CS mount, made for the Raspberry Pi 5.
Its [manual](https://github.com/INNO-MAKER/CAM-IMX585/blob/main/CAM-IMX585-Mono-Color-User-Manual.pdf) says nothing of sync pads, nor of the module's clock, so for the FPGA it would have to be asked, or another module bought.
On 2026-12-25 only one other shop had a mono one for a Raspberry Pi: [Camera Hacks](https://camerahacksbymalcolmjay.com/products/imx585-monochrome-sensor) in Winnipeg, CAD 459. It comes with a C mount, for which the ring would have to
be drawn anew.

## The lens on the camera

![The camera taken apart: cap, lens, printed ring, the stand with its hole, the camera with its CS mount, and the Raspberry Pi held by two straps](assets/img/bench/camera-stand.png)

**A printed ring brings the lens's M16 thread into the camera's CS mount.** So the camera is bought with one: InnoMaker's has it, and Kurokesu's shop offers it. On its way in, the ring goes through a stand and clamps
the camera to it. The stand goes on a table or on a tripod, and carries the Raspberry Pi behind the camera, so that their cable stays short. A cap makes it dark for the picture without light.

The plastic holder that comes with each lens stays in its bag. Inside it is 17.3 mm wide, but the sensor's package is 20 mm long, so the holder would have to stand on a plate above it, and there the lens ends *0.7 mm*
short of its focus. Besides, its little pane keeps infrared away above 650 nm, *three quarters or more* of what the camera sees by at night.

[`camera-stand.3mf`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/camera-stand/camera-stand.3mf) is a project for Bambu Studio and a Bambu Lab X1 Carbon: two plates, 2 hours and 39 minutes. Take black PLA. Nobody has printed it yet.

| Plate | What is on it | Time | Plastic |
|---|---|---|---|
| 1. Rings and cap | `ring-1.stl`, `ring-2.stl`, `ring-3.stl`, `cap.stl` | 1 h 25 min | 27 g of PLA |
| 2. Stand | `stand.stl` | 1 h 14 min | 39 g of PLA |

![Cut through the lens, the ring in the camera's CS mount, the stand between them, and the sensor](assets/img/bench/camera-ring.png)

1. **Choose the ring.** The lens cuts its thread into the plastic by itself. How wide a printed hole comes out differs from printer to printer, so there are three. Begin with the one that has two dots, start the lens
   straight, and turn it in by hand. It has to go tightly. If it wobbles take the ring with one dot, if it sticks the one with three.
2. **Clamp the camera.** The ring goes through the stand into the camera's mount and is tightened by hand while the camera is held level. A mount that also takes C lenses comes with a spacer ring of 5 mm: that stays off.
3. **Focus** on something 12 m away, as in [the goggle](low-light.md): then everything is sharp from *6 m* on. `rpicam-hello -t 0 --roi 0.45,0.45,0.1,0.1` shows the middle ten times larger, and
   [on a phone](evening.md#what-the-phone-shows) numbers tell how sharp it is. At f/1.0 the lens is choosy: a turn of *4 degrees* already blurs a point over one pixel of the night picture.
4. **Compare the edges.** If the camera sits tilted by a tenth of a millimetre across its mount, one edge of the picture blurs over *three pixels*. Then a strip of paper between stand and camera, on the one side or on the
   other, evens it out.
5. **Is it dark under the cap?** Some black plastics let infrared through. An old light bulb close by must not change the picture. If it does, wrap kitchen foil round cap and ring.

Such a ring of metal is [$13.29](https://www.ebay.com/itm/395035233321) with free shipping. It comes between January 8 and 19, and its thread, *about 4 mm* long, is too short to go through the stand as well.

The single files, for any printer with a 0.4 mm nozzle, are in [`stl/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/camera-stand/stl). They lie the right way up and need no supports. Print rings and cap in layers of
0.12 mm and solid.

| File | What it is | On the bed, mm | Solid, g |
|---|---|---|---|
| `ring-1.stl` | Ring for the lens, bore 15.70 mm, 1 dot | 36 x 36 x 12 | 6 |
| `ring-2.stl` | Ring for the lens, bore 15.85 mm, 2 dots | 36 x 36 x 12 | 6 |
| `ring-3.stl` | Ring for the lens, bore 16.00 mm, 3 dots | 36 x 36 x 12 | 6 |
| `stand.stl` | Stand with the Raspberry Pi's place | 84 x 166 x 63 | 61 |
| `cap.stl` | Cap, for the picture without light | 40 x 40 x 19 | 8 |

## The first time on

{: .important }
**The kit comes with an example design in its flash,** which starts by itself whenever the kit is switched on. It drives the pins on which board C, the screen and our wires will sit. So that flash is erased before anything
of ours is plugged in.

Never plug or unplug anything while the kit or a supply is on. One step works before the next one begins.

1. **The kit alone,** with that example, the Raspberry Pi camera and the HDMI card from its box, as its guide shows. That proves its memory, its MIPI inputs and the camera cards. Then the flash is erased.
2. **The cards,** as in the picture, still without wires. No pin of the expansion card may stand above *2 V*, except 1, 37 and 39 at 3.3 V and 3 at 5 V.
3. **The microcontroller alone,** on its own USB socket (below).
4. **Both together,** the USB cable out and tables 1, 5 and 6 wired, but not yet pins 8 and 13 of the expansion card: their wires may show no more than 1.8 V while the program runs. Then those too, and the FPGA's
   design. The program finds it and says so.
5. **The screen,** by the lists of the [adapter](https://github.com/aqsnyder/fusion_nods/blob/main/hw/screen-adapter/README.md#first-power-up) and of [board D](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md#first-power-up): both boards first, the screen last. A still
   picture, then the signs.
6. **The camera.** Its sync pads are measured before their wires go on. First all its rows, then only those that are shown (Q-98). The FPGA says at once whether the camera does what it was told. It counts the rows
   of every picture, 2,180 by day and 1,090 with 2 x 2 pixels, and reads out of it the exposure, the way round and the mode with which it was taken. A debugger shows them as `sent` and `taken` in `status`, in `app/picture.c`.
7. **The thermal core,** by the [list of board C](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md#bring-up-in-this-order): the empty board, the board on the kit, the core last. Before the FPGA
   gets its picture, [two of its settings](thermal.md#what-has-to-be-set-once) have to be made with FLIR's app.
8. **An update** of the program, with a Pico as the adapter and table 7 (Q-97).

**The microcontroller's first program** goes in over the board's USB-C socket. Its BOOT0 key is held while it is plugged in, and [dfu-util](https://dfu-util.sourceforge.net/) does the rest.
None of our wires may be on it yet: the chip's own loader listens on other pins too, and [a signal on PA3 can hold it up](https://community.st.com/stm32-mcus-products-25/stm32g474vet6-dfu-usb-169398).

```bash
python3 firmware/build.py
python3 firmware/tools/calibration.py bench.bin --goggle firmware/tools/goggle.toml firmware/tools/bench.toml
dfu-util -a 0 -s 0x08000000 -D firmware/build/bench/goggle.bin
dfu-util -a 0 -s 0x08040000 -D bench.bin
```

`bench.toml` holds only what is different from `goggle.toml`: the thermal core with its lens, and how the motion sensor lies. A debugger on the board's four pins does the same, and it shows what the program says while it runs. A Raspberry Pi Pico with
[debugprobe](https://github.com/raspberrypi/debugprobe) is one.

## What it has to prove

[Thirty requirements](requirements.md) hold for the prototype too. This is how each of them is tried, and what counts as good.

| | How it is tried | Good when |
|---|---|---|
| **Delay** (LAT-1, LAT-3, LAT-4, Q-14) | A light blinks before the camera and hot water before the core, and a photodiode stands where the eye would be: [the rig](processing.md#measuring-it) | Light takes less than 5 ms to come through, in no case 20. An hour later it is still the same |
| **Life size and straight** (SYS-2, DSP-1) | [The board with dots](calibration.md#on-the-bench-with-one-eye), photographed through the eyepiece and without it | Everything is within *0.1°* of where it really is |
| **Heat on its source** (REG-1, REG-2) | The same photographs. Then a chimney or a street lamp 100 m away, and heat moved onto it with the buttons (Q-99) | Within *0.1°*, and still there after switching off and on |
| **Low light and heat together** (SYS-3, SYS-4, SYS-6, THM-2) | The rear button through all five modes. Then without a core, while a core starts, and while its shutter clicks | Low light never stops or blinks, and the signs can be read. The line says neither HEAT SYNC nor HEAT ROWS, and the FPGA's count of rows that came too late (`LATE`) stands still |
| **The core's board** (THM-4) | [Board C's own list](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md#bring-up-in-this-order) | Every step passed with the Boson 320, before a Boson+ comes near it |
| **Camera** (LL-1, Q-90, Q-96, Q-98) | All its rows, then only those that are shown, then longer and changed exposures | 60 whole pictures a second in all of it, 3,840 pixels wide |
| **Lens** (LL-2, Q-34, Q-84) | Three of them: size and sharpness [from a window](evening.md#which-two-belong-together), a chart by 858 nm light, and the camera cold and hot | Sharp in both lights at one setting. Two of them draw alike [to 3 or 8 %](picture-path.md#which-lens-fits) |
| **Night** (LL-3, LL-4, Q-12) | A scene with a grey card by [the light of a small bulb](#light-for-the-night-test), first on a [Raspberry Pi](#what-to-buy-first) | At 10 mlux a pixel gets *6 to 8 electrons* of the card, and what gives so many stands at least 5 times above what is left of the noise, *8 to 10* are expected. At 1 mlux *about 2* |
| **Infrared light** (LL-6) | The kit's lamp LED6, which blinks in its place, held before the camera with paper between them, in the dark, dimmed to a tenth | No bands run through the picture |
| **Close work** (LL-7, Q-92) | Reading glasses of +2.00, +2.25 and +2.50 held before the lens | With one of them a map 45 cm ahead can be read |
| **Dark enough** (DSP-2) | A white picture at the screen's darkest step, seen through the eyepiece, beside white paper under 10 lux, both in one photograph | It is no brighter than the paper, which has *2.5 cd/m²*. *1.2* are [worked out](display-optics.md#the-optical-chain-per-eye) |
| **Order of the supplies** (PWR-3) | A scope on [board D](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md#first-power-up) and on board C, without a screen or a core: on, off, and the plug pulled | The order holds each time, whatever the program does |
| **Aiming** (AIM-1, AIM-3, AIM-4, AIM-7) | A red dot sight on the table before the camera, at its night settings, and a warm mug behind it. Instead of a laser an infrared LED 10 m away | The dot is a point of at most 3 mrad without a halo, *6 pixels* of the screen. The outline round the mug is at most 2 mrad wide. The LED is a point too |

The other six are rules for what is bought and built, with nothing to measure: SYS-5, THM-3, AIM-6 and EXP-1 to EXP-3.

### Light for the night test

No ordinary meter reads 10 mlux well, but distance divides light by a known number. A torch bulb goes into a box behind white paper with a hole before it. Where the meter shows 1 lux 0.5 m from
the hole, there are 10 mlux at 5 m, and 1 mlux with a hole 3.2 times narrower. It has to be a bulb: for the same lux a white LED, which has no infrared, gives the camera only *a sixth to a fourth* of the light. With
a bulb a grey card shines for the camera about as [grass does under a quarter moon](low-light.md#what-to-expect-at-night).

## What it takes

| Part | | |
|---|---|---|
| Development kit TI180J484C-DK | $825 | In its box: all grey cards, the camera's cable, the 12 V supply, standoffs and screws. The cheaper [Tz170 kit](part-forecast.md#a-second-fpga-for-the-same-pads) comes without the cards |
| Used Boson 320, 60 Hz, bare core | $340 to $400 | With its [6.3 or 4.3 mm lens](thermal.md#which-lens-the-stand-in-should-have), at most 13.8 mm |
| Camera module with sync pads, mono | *$150 to $350* | The price of the one above has to be asked |
| Two kinds of M16 lenses, 8.45 and 5.1 mm f/1.0, three of each | [$49 for all six](https://www.aliexpress.us/item/3256808493002556.html) | To choose between them at night, and to find two that draw alike (Q-34) |
| Screen with a pancake lens, and one with its HDMI board | $569 to $595, $342 to $475 | |
| Boards C and D and the screen adapter, with the screen's cable | *$380 to $620* | [All three are drawn](boards.md) |
| [WeAct's board with the STM32G474CEU6](https://www.cnx-software.com/2024/03/01/weact-stm32g4-tiny-board-stm32g4-mixed-signal-microcontroller/) | $5.79 | The same chip in the same package as on board A |
| [Motion sensor LSM6DSV16X on SparkFun's small board](https://www.sparkfun.com/sparkfun-6dof-imu-breakout-lsm6dsv16x-qwiic.html) | $24.54 | |
| Two Raspberry Pi Picos | *$5* each | One as the debugger, one as the adapter for updates |
| Three push buttons, wires, a Schottky diode, and resistors: four of 1 k, two of 1.2 k and of 2.2 k, one of 10 k, 39 k and 100 k | *$20* | |
| Bench supply for 5.3 V, 1 A | | Its current limit is used |

All of it with its sources: [cost](cost.md). What the trials above take besides, from the photodiode to the reading glasses, is in the row "Printed housing, latency rig, things for the trials" there.

### What to buy first

Not everything at once. In this order each step answers questions that decide on the next, and the cheapest step comes first. Aaron began with it on 2026-12-24 (D-96).

| | What | Costs | What it answers |
|---|---|---|---|
| **1** | The camera module with a [CS mount](#the-lens-on-the-camera), three of each of the [two lenses](low-light.md#the-lens), and a [Raspberry Pi 5 with card, supply and cables](https://www.pishop.us/product/raspberry-pi-5-starter-kit-4gb/), which the [calibration](calibration.md#what-it-takes) needs anyway | *$370 to $570* | Is the night picture good enough (Q-12)? Which lens (Q-34, Q-84), high or bright (Q-78)? Does a warm camera show a pattern (Q-87)? How strong a near lens (Q-92)? |
| **2** | The screen with the pancake lens and the one with the HDMI board, on a computer | $911 to $1,070 | How sharp [such a lens](display-optics.md#the-eyepiece-that-can-be-bought) is (Q-119), and whether the custom pair is worth it (Q-21) |
| **3** | The used Boson 320 [with a short lens](thermal.md#which-lens-the-stand-in-should-have) and board C, on a computer by USB | $340 to $400, and the board | Is board C right (THM-4)? Is the core's software new enough to follow a sync? |
| **4** | The kit and all the rest | The rest of *$3,275 to $4,664* | Everything above |

**The one part that may be gone by then is the kit.** DigiKey had 6 of them on 2026-12-24, and the next ones take 75 weeks. Its [sister with the Tz170](part-forecast.md#a-second-fpga-for-the-same-pads) then does it
too: 22 in stock, about $400, without the cards.

**The camera on a Raspberry Pi 5** needs none of our boards. The [public driver](https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/) for the IMX585, also for the mono one, was tried there: four lanes,
60 pictures a second. It knows five clocks (24, 27, 37.125, 72 and 74.25 MHz), and the module has to have one of them, which is worth asking together with its price.

**What the goggle would make of those pictures** shows [`preview.py`](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/preview/README.md). It takes one second of raw pictures of a scene, sends them through the
goggle's own noise reduction, tone curve and lens map, calculated, and writes what the eye would see, as a picture and as a film. It also finds out how many electrons a pixel really gets and how far things stand above
the noise, which is what the trial at night asks for. So Q-12 can be answered by looking, before there is an FPGA.

**[An evening outside](evening.md)** says how to go about it: a program on the Raspberry Pi is worked from a phone, takes those pictures with one tap, and shows soon after what the goggle would make of the same place
through either lens.

## What only the parts can show

| | |
|---|---|
| **The module's sync pads** | At which voltage they work. The sensor's own pins are at 1.8 V, like the FPGA's here |
| **Its clock, and whether its I2C lines have pull-ups** | With the kit's alone, 10 k, the lines rise slowly. The FPGA waits for that, so it only takes longer |
| **Whether it takes the start of each row from outside** | The module has a clock of its own. Between two StarlightEye boards, each with its own clock too, [it works](https://github.com/will127534/StarlightEye/wiki/IMX585-Camera-Clock-Synchronization-Guide): led by both lines, their pictures were nearly the same. If this module only takes the start of each picture, its rows drift by up to *1.7 µs* until the next one, and the FPGA reads a row 1.0 µs after its last pixel has come. Then that wait has to grow: `MARGIN` in [`tables.py`](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/model/tables.py) |
| **The screen's lanes** | Whether *0.9 Gbit/s* on each arrives clean through three plugs and a cable. On paper the adapter's copper is right: 97 to 98 ohm |
| **The SPI over a header and 10 cm of wire** | Whether it runs at 21 MHz. If not, the program can halve that |
| **The camera's rows** | In which row a picture begins when it reads only those that are shown (Q-98). The FPGA counts them, and which it takes is a number in the calibration (`CAM_SKIP`) |

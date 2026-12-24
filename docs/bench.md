---
title: The bench
nav_order: 8.5
---

# The bench

<!-- wires: made by gateware/boards/pins.py -->

**Microcontroller and FPGA**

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

**Left camera**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `CAM_L_EN` | expansion card 7 | left camera XMASTER | 1.8 | high: the module follows |
| `CAM_L_XVS` | expansion card 2 | left camera XVS | 1.8 | starts each picture |
| `CAM_L_XHS` | expansion card 4 | left camera XHS | 1.8 | starts each row |
| `GND` | expansion card 6 | left camera GND | 0 |  |

**Left screen**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `POD_L_EN` | expansion card 32 | left screen adapter J4.1 | 1.8 |  |
| `GND` | expansion card 30 | left screen adapter J4.2 | 0 |  |
| `POD_L_RST_N` | expansion card 34 | left screen adapter J4.3 | 1.8 |  |
| `POD_L_SDA` | expansion card 38 | left screen adapter J5.1 | 1.8 |  |
| `GND` | expansion card 36 | left screen adapter J5.2 | 0 |  |
| `POD_L_SCL` | expansion card 40 | left screen adapter J5.3 | 1.8 |  |
| `POD_L_PWR` | microcontroller PC10 | left screen adapter JP2.2 | 3.3 | on the middle pin in place of the shunt |

**Thermal core**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `CORE_EN` | microcontroller PB6 | board C JP2.2 | 3.3 | on the middle pin in place of the shunt, with 10 kΩ in the wire: the board holds this line low until its supply is up |

**Motion sensor**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `+3V3` | microcontroller 3V3 | motion sensor 3V3 | 3.3 | cut the address jumper on its back, so that it speaks SPI |
| `GND` | microcontroller GND | motion sensor GND | 0 |  |
| `IMU_SPI_CS_N` | microcontroller PB12 | motion sensor CS | 3.3 |  |
| `IMU_SPI_SCK` | microcontroller PB13 | motion sensor SCK | 3.3 |  |
| `IMU_SPI_MOSI` | microcontroller PB15 | motion sensor SDI | 3.3 |  |
| `IMU_SPI_MISO` | microcontroller PB14 | motion sensor SDO | 3.3 |  |
| `IMU_INT1` | microcontroller PB11 | motion sensor INT1 | 3.3 |  |

**Buttons and what the microcontroller measures**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `BTN1` | microcontroller PC13 | front button | 3.3 | to ground through 1 kΩ, because the board's own key joins this pin to 3.3 V |
| `BTN2` | microcontroller PC14 | rear button | 3.3 | to ground. Close the board's solder bridge SB1 |
| `BTN3` | microcontroller PC15 | lower button | 3.3 | to ground. Close the board's solder bridge SB2 |
| `VBAT_SENSE` | microcontroller PA1 | microcontroller GND | 0 | through 39 kΩ. It means that there is no battery, and the line in the picture says USB |
| `LED_TEMP` | microcontroller PA0 | microcontroller GND | 0 | reads as no thermistor, so the lights stay at 30 % at most |

**For updates of the microcontroller, later**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `VBAT_SENSE` | microcontroller PA1 | adapter VBUS | 4.7 | through a Schottky diode and 100 kΩ. The 39 kΩ to ground stay |
| `GND` | microcontroller GND | adapter GND | 0 |  |
| `GAUGE_SDA` | microcontroller PB7 | adapter GP4 | 3.3 | 2.2 kΩ to 3.3 V |
| `GAUGE_SCL` | microcontroller PC6 | adapter GP5 | 3.3 | 2.2 kΩ to 3.3 V. The board's own lamp hangs on this pin and does no harm |

**Once the design lies in the kit's flash**

| Signal | From | To | Volts | |
|---|---|---|---|---|
| `CRESET_N` | microcontroller PA8 | kit J9.8 | 1.8 | instead of pin 13: the program restarts the FPGA with it, which would wipe a design loaded over JTAG |

**For the second eye**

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

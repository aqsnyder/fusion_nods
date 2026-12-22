# Buttons and IR driver (board F)

Three buttons and two constant-current drivers for 850 nm LEDs, a wide flood and a narrow spot (LL-6). It hangs
under the bridge lid and connects to board A by one flat cable.

**Revision 0.1 is a draft. The schematic is complete. The board is a trial placement with only its supply copper
drawn: 61 connections are open, so DRC fails on purpose until the outline is settled.** Nothing has been ordered.

| | |
|---|---|
| Size | 52 x 7.8 mm, 4 layers, 0.8 mm, from `mechanical/ecad/ui-board_*` (no longer valid since the wide goggle layout was chosen on 2026-12-22; a deeper outline is coming) |
| Fab profile | `pcbway-standard` |
| Checks (2026-12-22) | ERC 0 errors, 2 harmless warnings (the grounded input of U5 and U6). DRC on the placement fails: 61 open connections and 5 ground pads with too few thermal spokes, both left for the routing. Schematic parity clean |
| Not run yet | Hot loop, copper drop and board temperature: they need the routed board |

Everything here is generated: see [`gen/README.md`](gen/README.md).

## Circuit

- **Supply.** 2S battery (6.0-8.4 V) through a 3 A fuse. 3.3 V from board A for the logic.
- **Drivers.** One TPS92200D1 buck per channel. It holds 99 mV across a 0.11 ohm resistor, so 0.90 A, and 0.94 A
  at most, whatever the FPGA or firmware does.
- **One LED or two in series.** *A pair at 2.9 V each stays regulated down to about 6.2 V at the battery; a
  worst-case 3.4 V pair to about 7.1 V. Below that the light only dims.* With 0.22 ohm (0.45 A) *a pair should hold
  over the whole battery range.* Estimates, to be measured.
- **Arm and strobe.** An LED is on only while `ILLUM_ARM` (microcontroller) and its strobe (FPGA) are both high.
  Both are pulled low. They accept 1.8 V or 3.3 V logic.
- **Level.** A 3.3 V PWM of 50 kHz or more per channel; duty 43 % to 80 % is 5 % to 100 % current.
- **Buttons.** Three Alps SKQG switches, active low, filtered.
- **Temperature.** A 10 k thermistor beside the flood LED. An open cable reads 3.3 V: treat it as a fault.

## Cable to board A (J1, Hirose FH12-20S-0.5SH, 20 way, 0.5 mm)

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1, 2, 19, 20 | GND | 10 | `ILLUM_ARM` |
| 3, 4, 17, 18 | `VBAT_IN` | 11 | `SPOT_LEVEL` |
| 5, 16 | not connected | 12 | `FLOOD_LEVEL` |
| 6 | `+3V3` | 13 | `SPOT_STROBE` |
| 7, 8, 9 | `BTN1`, `BTN2`, `BTN3` | 14 | `FLOOD_STROBE` |
| | | 15 | `LED_TEMP` |

Supply and ground are symmetrical, so a cable fitted the wrong way round does not short the battery. J2 (flood:
anode, cathode, thermistor, ground) and J3 (spot: anode, cathode) are Molex Pico-EZmate.

## Before it is used

- **Strobe timing.** TI recommends 100 Hz to 2 kHz for this driver's PWM dimming. A 60 Hz strobe is below that;
  the driver starts in about 0.5 ms and shuts down fully after 36 ms off. Measure the turn-on delay (Q-46).
- **Rolling shutter.** A strobe saves power only in the time all rows expose together. Otherwise the light must be
  steady over the whole frame, or the picture shows bands.
- **Never plug an LED in live.** With no LED the output sits at the battery voltage.
- **Heat.** *About 0.45 W per channel* when continuously on, taken to the lid through the two screws.
- **Eye safety.** The current limit is not an exposure limit. The IEC 62471 check needs the final LED and lens.

## Possible sources

Distributors that normally carry these makers. Stock and price were not checked, and nothing was ordered.

| Refs | Part | Maker | Look at |
|---|---|---|---|
| U1, U2 | TPS92200D1DDCR | Texas Instruments | ti.com, DigiKey, Mouser |
| U3, U4 | SN74LV1T08DCKR | Texas Instruments | ti.com, DigiKey, Mouser, LCSC |
| U5, U6 | SN74LVC1G3157DCKR | Texas Instruments | ti.com, DigiKey, Mouser, LCSC |
| L1, L2 | DFE252012F-4R7M=P2 | Murata | DigiKey, Mouser |
| J1 | FH12-20S-0.5SH(55) | Hirose | DigiKey, Mouser, LCSC |
| J2, J3 | 78171-0004, 78171-0002 | Molex | DigiKey, Mouser |
| SW1-SW3 | SKQGAFE010 | Alps Alpine | Mouser, RS, LCSC |
| F1 | 0467003.NR | Littelfuse | DigiKey, Mouser |
| R25, R35 | ERJ-3BSFR11V | Panasonic | DigiKey, Mouser |
| Other resistors | ERJ-2RKF series | Panasonic | DigiKey, Mouser |
| Capacitors | GRM155, GRM188, GRM21 series | Murata | DigiKey, Mouser, LCSC |

Every symbol carries its `MPN` and `Manufacturer`. The Molex 3D models are plain stand-in boxes.

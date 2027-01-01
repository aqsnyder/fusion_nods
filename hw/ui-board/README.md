# Buttons and IR driver (board F)

Three buttons and two constant-current drivers for 850 nm LEDs, a wide flood and a narrow spot (LL-6). It stands on
the wearer's left side of the housing and connects to board A by one flat cable.

**Revision 0.1 is a draft, drawn and routed. Nothing has been ordered.**

![Outer side with the buttons, inner side with the drivers, drawn by KiCad](../../docs/assets/img/boards/ui-board.png)

| | |
|---|---|
| Size | 25.6 x 23.1 mm, 4 layers, 1.0 mm, from `mechanical/ecad/ui-board_*` (Onshape v0.3) |
| Layers | Outer side: buttons, their filters, fuse, bulk capacitors. L2 battery plane with a few signals, L3 solid ground. Inner side: drivers, logic, J1, J2 |
| Fab | [JLCPCB's JLC04101H-3313](../tools/stackups.py), 1 oz of copper outside, 0.5 oz inside (D-116). Rules `jlcpcb-multilayer`: 0.15 mm track and gap, 0.5/0.2 mm vias. Also passes `pcbway-standard` |
| Ground to the housing | By the heads of the four screws, 3.2 mm wide, on pads of 2.7 mm. The solder mask is open to 3.4 mm round them, else the heads would rest on it (D-118). Off centre a head gets to 1.77 mm from a hole's middle and a post of the housing to 1.92. The next other line lies at 2.02 |
| Checks (2026-12-26) | ERC 0 errors, 2 harmless warnings (the grounded input of U5 and U6). DRC 0 errors, 0 warnings since its three labels are 1.0 mm high, nothing unconnected, schematic parity clean. `fab.py verify` and `check` pass. No via's hole opens in a soldered pad: until this day 14 did, and would have drained the solder, so its logic lines were routed anew ([`holes.py`](../tools/holes.py)) |
| kicad-physics, [records](ui-board.physics) | Hot loops 0.6 nH each. At most 15 mV lost in any supply or LED track. Temperature: see Heat below |
| `padheat.py`, [record](ui-board.pads) | On the hottest day in the goggle, both lights on and held back by the program, every part stays within what its maker allows. The drivers' capacitors come nearest, *84.4* of 85 °C: see Heat below |
| kicad-spice, [records](ui-board.spice) | Every limit met, with stand-in models: see Simulation below |
| kicad-assembly, [drawings](assembly) | Assembly drawings, both sides, and the pick list: 51 parts, 18 part numbers |
| kicad-review, [notes](ui-board.review.toml) | Nothing grave. 4 notes on what a reviewer should look at, each at its part |
| kicad-fab-package | `kicad-macrofab-bom` and `kicad-fab-export --fab auto` build the JLCPCB package from the commit with no failed check. One warning stays: no part has an LCSC number |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass for the whole library. No part was imported: only J2 is not in KiCad's own library, and no vendor file for its 6-way version was found |

Everything here is generated: see [`gen/README.md`](gen/README.md).

## Circuit

![Architecture: what is on it, what runs between, and where each supply comes from](architecture/ui-board_architecture.svg)

- **Supply.** 2S battery (6.0-8.4 V) through a 3 A fuse. 3.4 V from board A for the logic.
- **Drivers.** One TPS92200D1 buck per channel. It holds 99 mV across a 0.11 ohm resistor, so 0.90 A, and 0.94 A
  at most, whatever the FPGA or firmware does.
- **Inductors.** 2.2 uH. For a steady loop TI wants the inductor's current to [swing by more than 300 mA](https://www.ti.com/lit/ds/symlink/tps92200.pdf)
  (section 8.2.1.2.1). With the 4.7 uH of the first drawing it was *0.22 to 0.42 A*, too little for the spot light. Now it is
  *0.46 to 0.95 A*, 1.4 A at the peak, where the part bears 2.3 A for good and 3.3 A before it saturates (D-112).
- **Lights.** ams OSRAM SFH 4715B, 1.55 V typical and 1.85 V at most at 1 A. The flood is two in series, 3.7 V at
  most, so both channels stay regulated down to an empty pack.
- **Arm and strobe.** An LED is on only while `ILLUM_ARM` (microcontroller) and its strobe (FPGA) are both high.
  Both are pulled low. They accept 1.8 V or 3.3 V logic.
- **Level.** A 3.3 V PWM of 50 kHz or more per channel; duty 46 % to 84.5 % is 5 % to 100 % current. Board A's pulses are
  3.4 V high, and its program makes them shorter in return. Stay above 10 %: the
  LED's datasheet allows a dimming range of 10 at most. For less light, shorten the strobe.
- **Buttons.** Three Alps SKQG switches, active low, filtered: `BTN1` front, `BTN2` rear, `BTN3` lower. SKQGADE010 takes 2.55 N. Its
  lighter twin of the same size, SKQGAFE010 with 0.98 N, would be pressed by the cold alone ([D-124](../../docs/decisions.md)).
- **Temperature.** A 10 k thermistor beside the flood LEDs. An open cable reads as much as the microcontroller's own supply: treat it as a fault.

## Cable to board A (J1, Hirose FH12-20S-0.5SH, 20 way, 0.5 mm)

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1, 2, 19, 20 | GND | 10 | `ILLUM_ARM` |
| 3, 4, 17, 18 | `VBAT_IN` | 11 | `SPOT_LEVEL` |
| 5, 16 | not connected | 12 | `FLOOD_LEVEL` |
| 6 | `+3V3` | 13 | `SPOT_STROBE` |
| 7, 8, 9 | `BTN1`, `BTN2`, `BTN3` | 14 | `FLOOD_STROBE` |
| | | 15 | `LED_TEMP` |

Supply and ground are symmetrical, so a cable fitted the wrong way round does not short the battery.

## Light cable (J2, Molex Pico-EZmate, 6 way, 1.2 mm)

| Pin | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Net | Flood anode | Flood cathode | GND | `LED_TEMP` | Spot cathode | Spot anode |

Pin 6 is nearest the front edge. The cable's plug is Molex 78172-0006. The wires leave downwards. KiCad's library stops at 5 ways, so the 6-way footprint
is its 5-way made one pitch wider. It was compared with the part's file from SnapMagic on 2026-12-22: all six contacts and
both anchor pads lie at the same places (Q-48, see [`hw/lib/CHECKED.md`](../lib/CHECKED.md)).

## Simulation

`ui-board.spice.toml` names the circuits. [TI has no SPICE model of the TPS92200](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/952238/tps92200-spice-or-tina-ti-model), so
`spice-models/` holds stand-ins made from the data sheets. They answer whether the parts round the driver suit it, not
how stable TI's own control loop is.

- The LED current holds at 0.90 A from an empty pack (6.0 V, highest LED voltage) to a full one, and does not overshoot.
- Light is steady *about 0.6 ms* after a cold start and gone *about 0.05 ms* after the strobe ends.
- Level: 100 k at DIM loads the divider, so full current needs 84.5 % duty. At the 80 % first noted here it is 89 %.
- The level settles in 2.5 ms and keeps between strobes. Without arm, the strobe does nothing.

## Before it is used

- **Strobe timing.** [TI recommends](https://www.ti.com/lit/ds/symlink/tps92200.pdf) 100 Hz to 2 kHz for this driver's
  PWM dimming, and the FPGA's 1.5 kHz lies inside. In TI's own picture at 2 kHz the LED current needs *about 0.1 ms* to
  rise and as long to fall, so below about a sixth of the time a pulse gives less light than its length says. The soft
  start of 0.5 ms comes back only after a pause of 36 ms. One thing TI doesn't show: its pulses are above 1.4 V, ours go
  from 0 V up to the level of 0.65 to 1.2 V. Measure that on a bench board (Q-46). If it doesn't work, the light stays on
  without pulses and the level alone dims it.
- **Rolling shutter.** The camera exposes its rows one after the other, and at night there is no moment when all of them
  do. So the FPGA dims the light by 25 pulses in every picture, 1.5 kHz, and the exposure is a whole number of them.
  Every row then gets the same light, and the picture shows no bands (D-79).
- **Never plug an LED in live.** With no LED the output sits at the battery voltage.
- **Heat.** With both channels on without a pause the board gives off *about 1.0 W*, most of it in U1. In still air
  that is far too hot (*over 150 K rise*). The housing model has a
  2.4 mm soft pad (3.5 W/m.K, part FN-115) over the drivers and inductors, 18 x 13.4 mm. With it the hottest copper
  is *about 70 °C* against a 45 °C housing, and *about 77 °C* if the pad works half as well as assumed.
  **Fit the pad, or keep the light well below full time.**
  On the hottest day, 49 °C in still air, the program holds both lights to [about half their power](../../docs/firmware.md#what-it-does-by-itself), and the housing stands at *78 °C*. U1 then comes to
  *91 °C*, and the drivers' capacitors, made for 85, to *84.4* ([`padheat.py`](../tools/padheat.py)). At full power they would pass it.
- **Eye safety.** The current limit is not an exposure limit. The IEC 62471 check needs the final LED and lens.

## Possible sources

Distributors that normally carry these makers. Stock and price were not checked, and nothing was ordered.

| Refs | Part | Maker | Look at |
|---|---|---|---|
| U1, U2 | TPS92200D1DDCR | Texas Instruments | ti.com, DigiKey, Mouser |
| U3, U4 | SN74LV1T08DCKR | Texas Instruments | ti.com, DigiKey, Mouser, LCSC |
| U5, U6 | SN74LVC1G3157DCKR | Texas Instruments | ti.com, DigiKey, Mouser, LCSC |
| L1, L2 | DFE252012F-2R2M=P2 | Murata | DigiKey, Mouser |
| J1 | FH12-20S-0.5SH(55) | Hirose | DigiKey, Mouser, LCSC |
| J2 | 78171-5006 | Molex | [DigiKey](https://www.digikey.ca/en/products/detail/molex/0781715006/2754171), Mouser |
| SW1-SW3 | SKQGADE010 | Alps Alpine | [DigiKey](https://www.digikey.com/en/products/result?keywords=SKQGADE010), [RS](https://uk.rs-online.com/web/p/tactile-switches/7582067) |
| F1 | 0467003.NR | Littelfuse | DigiKey, Mouser |
| R25, R35 | ERJ-3BSFR11V | Panasonic | DigiKey, Mouser |
| Other resistors | ERJ-2RKF series | Panasonic | DigiKey, Mouser |
| Capacitors | GRM155, GRM188, GRM21 series | Murata | DigiKey, Mouser, LCSC |

Every symbol carries its `MPN` and `Manufacturer`. The Molex 3D model is a plain stand-in box.

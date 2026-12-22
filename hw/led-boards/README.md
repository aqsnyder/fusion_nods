# Infrared light boards

Three small aluminium core boards, one ams OSRAM SFH 4715B each (858 nm): two flood boards behind sapphire windows on the chin, one
spot board behind a 10 mm lens (LL-6, D-34). Board F drives them. One KiCad file holds the three outlines.

**Revision 0.1 is a draft for review. Nothing has been ordered.**

> **The LED's land pattern is provisional.** The pads are estimated from the package size, because the drawing in the datasheet is a
> picture that could not be read here. Put the numbers of "Recommended solder pad" into `LAND` in `gen/mklib.py` before an order (Q-70).

| | |
|---|---|
| Size | Flood 7.4 x 7.9 mm, two needed. Spot 9.0 mm round with a 2.0 mm notch for its wires, one needed |
| Build | One copper layer, 35 um, on a 1.0 mm aluminium core, black mask, lead-free HASL |
| Fab profile | `jlcpcb-aluminium` (0.2 mm track and gap, 0.3 mm to the edge, no holes) |
| Checks (2026-12-22) | ERC 0. DRC 0 with schematic parity. `fab.py verify` passes |

## Wires

Seven, 28 AWG. J2 is the light connector of [board F](https://github.com/aqsnyder/fusion_nods/pull/5).

| From | To |
|---|---|
| Board F, J2 pin 1 | Flood left, `+` |
| Flood left, `-` | Flood right, `+` |
| Flood right, `-` | Board F, J2 pin 2 |
| Board F, J2 pins 3 and 4 | Flood left, the two `T` pads (thermistor, either way round) |
| Board F, J2 pin 5 | Spot, `-` |
| Board F, J2 pin 6 | Spot, `+` |

Both flood boards are the same; the thermistor (Murata NCP15XH103F03RC, 10 k) is fitted on the left one only. Never plug a light into a
live driver: with no LED its output stands at the battery voltage.

## Heat

Each LED takes 1.4 W at 0.90 A and sends out most of it as light, so *0.5 W* stays as heat. Bonded with 0.1 mm of thermal epoxy to the
housing, an LED's solder point runs *about 5 K* above the metal behind it.

## Changing it

The sheet and the board are generated. Edit the scripts in `gen/`, not the KiCad files, then run, with KiCad 10's Python:

```sh
python3 hw/led-boards/gen/mklib.py          # the LED's footprint
python3 hw/led-boards/gen/gen_sch.py && python3 hw/tools/frontpages.py hw/led-boards
python3 hw/led-boards/gen/layout.py
```

Sources: [SFH 4715B, ams OSRAM](https://ams-osram.com/products/leds/ir-leds/osram-oslon-black-sfh-4715b),
[JLCPCB aluminium core boards](https://jlcpcb.com/pcb-fabrication/metal-core-pcb).

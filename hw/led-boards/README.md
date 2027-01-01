# Infrared light boards

Three small aluminium core boards, one ams OSRAM SFH 4715B each (858 nm): two flood boards behind sapphire windows on the chin, one
spot board behind a 10 mm lens (LL-6, D-34). Board F drives them. One KiCad file holds the three outlines.

**Revision 0.1 is a draft for review. Nothing has been ordered.**

![The two flood boards and the round spot board, both sides, drawn by KiCad](../../docs/assets/img/boards/led-boards.png)

| | |
|---|---|
| Size | Flood 7.4 x 7.9 mm, two needed. Spot 9.0 mm round with a 2.0 mm notch for its wires, one needed |
| Build | One copper layer, 35 um, on a 1.0 mm aluminium core, black mask, lead-free HASL |
| Fab profile | `jlcpcb-aluminium` (0.2 mm track and gap, 0.3 mm to the edge, no holes) |
| Checks (2026-12-26) | ERC 0. DRC 0 with schematic parity, no warnings. The signs at the wires are 1.0 mm high, as JLCPCB asks. `fab.py verify` passes |
| LED pads | Pads, solder mask and paste after the drawing on page 12 of the [datasheet](https://look.ams-osram.com/m/1205c28e2c06128c/original/SFH-4715B.pdf), version 1.3. The middle pad is the anode |
| kicad-physics, [records](led-boards.physics) | 0.9 mV at most lost in any track at 0.94 A. Temperature: see Heat below |
| kicad-spice | Not needed: the three LEDs and the thermistor are part of [board F's simulation](../ui-board/README.md#simulation) |
| kicad-assembly, [drawings](assembly) | One drawing, 8 times enlarged, and the pick list: three LEDs and one thermistor |
| kicad-review, [notes](led-boards.review.toml) | Nothing grave. 2 notes on what a reviewer should look at, each at its part |
| kicad-fab-package | `kicad-macrofab-bom` and `kicad-fab-export` build the JLCPCB package from the commit with no failed check. One warning stays: no part has an LCSC number, which counts only if JLCPCB fits the parts too |
| kicad-part-importer | `--check-3d` and `--verify-3d` pass. No part was imported: the LED's maker offers no KiCad file |

![Architecture: what is on them, what runs between, and where each supply comes from](architecture/led-boards_architecture.svg)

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

Both flood boards are the same; the thermistor (Murata NCU15XH103F60RC, 10 k) is fitted on the left one only. Never plug a light into a
live driver: with no LED its output stands at the battery voltage.

Order the LED by its code, Q65115A4813. The same LED under Q65113A9877 is ending: ams OSRAM takes the last orders on 15 April 2027
([part forecast](../../docs/part-forecast.md)).

## Heat

Each LED takes 1.46 W at 0.94 A, the most that board F lets through. 68 % of it leaves as light (datasheet), so *0.5 W* stays as heat.
Simulated with kicad-physics, on the housing with 0.1 mm between them that conducts 1 W/m·K, half of it voids. The
[paste chosen since](../../docs/mechanical.md#glue-sealant-and-grease) conducts 3.5 W/m·K, so the boards stay a little cooler:

| All three on without a pause, housing at 45 °C | Hottest copper | Limit |
|---|---|---|
| Normal | *55 °C* | 60 °C |
| A cap on the window, so that the light stays inside as well | *75 °C* | 85 °C |

The chip is 4 K warmer than its solder point (2.6 K/W) and may reach 145 °C.

## Changing it

The sheet and the board are generated. Edit the scripts in `gen/`, not the KiCad files, then run, with KiCad 10's Python:

```sh
python3 hw/led-boards/gen/mklib.py          # the LED's footprint
python3 hw/led-boards/gen/gen_sch.py && python3 hw/tools/frontpages.py hw/led-boards
python3 hw/led-boards/gen/layout.py
```

Sources: [SFH 4715B, ams OSRAM](https://ams-osram.com/products/leds/ir-leds/osram-oslon-black-sfh-4715b),
[JLCPCB aluminium core boards](https://jlcpcb.com/pcb-fabrication/metal-core-pcb).

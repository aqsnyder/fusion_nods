# How warm the goggle gets

The whole head unit in 2.3 million cells of 0.5 mm: heat where the parts make it, conduction through what is there, air and radiation outside. Results and what they mean:
[docs/toughness.md](../../docs/toughness.md#cold-and-heat).

## Run it

```bash
python3 -m venv ~/heat && ~/heat/bin/pip install manifold3d numpy scipy pyamg matplotlib pillow requests
~/heat/bin/python mechanical/heat/heat.py       # about ten minutes on four cores: results.json and docs/assets/img/heat.png
```

It takes the shapes from Onshape, with the same access as `mechanical/onshape/`. Four calculations run side by side and take up to 3 GB of memory each.

## What goes in

| Heat | W | From |
|---|---|---|
| Thermal core | 1.3 | Figure 72 of FLIR's [data sheet](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf), for a core that is itself at 60 °C or more |
| Both image sensors, their regulators | 1.8, 0.3 | Their highest currents, page 15 of Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf) |
| FPGA, memory, microcontroller | 1.9, 0.4, 0.15 | [Power budget](../../docs/power.md), upper end, *estimate* |
| Seven converters | 1.05 | The same |
| Both screens, a night picture; all white | 2.0; 3.2 | The same |
| Their supplies, a night picture; all white | 0.4; 1.0 | Simulated in `hw/display-board` |
| Three infrared LEDs, their drivers | 2.7, 0.5 | 4.2 W go in, a third leaves as light |

| Conductivity, W/mK | | From |
|---|---|---|
| 6061-T6, 7075-T6, stainless, brass | 167, 130, 16, 110 | Handbook |
| Germanium, sapphire | 58, 35 | Handbook |
| Thermal pads | 6.2 | Maker |
| Boards, along and through | 50 and 1 for board A, 30 and 1 for the small ones | *Estimate* from their copper |
| Chips and connectors on their solder | 15 | *Estimate* |
| Rubber and plastic | 0.2 | Handbook |
| Cables | 5 | *Estimate* |
| Air in narrow gaps, with the radiation across | 0.05 | *Estimate* |
| Gaps narrower than a cell: image sensor to its cell 0.3 mm, board B to the housing 0.2, board D to the pod 0.5, thermal core to the housing 0.1 | 0.026, and radiation | As drawn |
| Polyimide film before board B, clamped dry | 0.6, and 0.5 cm²K/W on each face | Maker, *estimate* |

| Outside | | From |
|---|---|---|
| Still air | 5 W/m²K, more as it gets warmer | Handbook, for bodies of this size |
| A breeze of 1 m/s | 12 W/m²K | The same |
| Radiation | 0.9 of a black body | Handbook: hard anodised metal, rubber |
| Behind the eyecups | Nothing | The wearer's face is there, and it is warm |

Air reaches 395 cm²: every face that a ball of 2.5 mm radius touches from outside. Narrower gaps, such as the one between pods and housing, hold still air.

## What to know about it

- **0.5 mm is needed.** With cells of 0.8 mm some gaps close, and one pod came out 1 °C warmer than the other.
- **Even so the cells close gaps that are narrower.** Until 2026-12-24 the image sensors touched the metal round them in this calculation and came out *4 °C* too cool. `JOINTS` in `heat.py` holds such gaps back; a new part
  that stands less than 0.5 mm from another needs a line there, if heat goes that way.
- **The cold start** runs in steps of 30 s from -40 °C. The screens gain only *0.5 °C* in three minutes from the electronics around them. Each watt of a heater on each screen's carrier would add *2.7 °C* in the
  same time, so a heater of a few watts doesn't bring them from -40 to -20 °C either (Q-77).
- **It adds up.** Every result is so many degrees above the air. Air of 49 °C and 24.6 °C of warming make a screen of 74 °C.
- **It leaves out** the sun, which can add *10 to 20 °C* to anything black, and the helmet mount, which takes a little heat away.
- **The boards go by it.** Their own calculations, `hw/<board>/<board>.pads.toml` with [`padheat.py`](../../hw/tools/padheat.py), start from the warmth of housing, pods and camera cells found here and look
  at every part: the image sensor's warmest solder joints come to *84 °C* there, where this one has *79 °C* for the sensor as a whole. After a change here, change those files and run them again.
- **A heater in the machined housing replaces it:** 9.3 W and a few thermocouples ([test plan](../../docs/toughness.md#how-it-will-be-tested)).

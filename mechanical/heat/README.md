# How warm the goggle gets

The whole head unit in 2.2 million cells of 0.5 mm: heat where the parts make it, conduction through what is there, air and radiation outside. Results and what they mean:
[docs/toughness.md](../../docs/toughness.md#cold-and-heat).

## Run it

```bash
python3 -m venv ~/heat && ~/heat/bin/pip install manifold3d numpy scipy pyamg matplotlib pillow requests
~/heat/bin/python mechanical/heat/heat.py       # about a quarter of an hour: results.json and docs/assets/img/heat.png
```

It takes the shapes from Onshape, with the same access as `mechanical/onshape/`.

## What goes in

| Heat | W | From |
|---|---|---|
| Thermal core | 1.0 | Maker |
| Both image sensors, their regulators | 0.8, 0.2 | [Power budget](../../docs/power.md), upper end, *estimate* |
| FPGA, memory, microcontroller | 1.9, 0.4, 0.15 | The same |
| Seven converters | 1.0 | The same |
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

| Outside | | From |
|---|---|---|
| Still air | 5 W/m²K, more as it gets warmer | Handbook, for bodies of this size |
| A breeze of 1 m/s | 12 W/m²K | The same |
| Radiation | 0.9 of a black body | Handbook: hard anodised metal, rubber |
| Behind the eyecups | Nothing | The wearer's face is there, and it is warm |

Air reaches 430 cm²: every face that a ball of 2.5 mm radius touches from outside. Narrower gaps, such as the one between pods and housing, hold still air.

## What to know about it

- **0.5 mm is needed.** With cells of 0.8 mm some gaps close, and one pod came out 1 °C warmer than the other.
- **The cold start** runs in steps of 30 s from -40 °C. The screens gain only *0.4 °C* in three minutes from the electronics around them. Each watt of a heater on each screen's carrier would add *2.8 °C* in the
  same time, so a heater of a few watts doesn't bring them from -40 to -20 °C either (Q-77).
- **It adds up.** Every result is so many degrees above the air. Air of 49 °C and 21.4 °C of warming make a screen of 70 °C.
- **It leaves out** the sun, which can add *10 to 20 °C* to anything black, and the helmet mount, which takes a little heat away.
- **A heater in the machined housing replaces it:** 7.8 W and a few thermocouples ([test plan](../../docs/toughness.md#how-it-will-be-tested)).

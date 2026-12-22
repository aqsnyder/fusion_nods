# Heat: display-board

**✓ All 3 heat cases are solved, and the 2 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| All-white picture at full brightness without end, still air at 40 C, no pad | 40 | 0.508 | 93.1 | 53.1 | U3 on F.Cu | no limit set |
| Picture at 40 % average, full brightness, still air at 40 C, no pad | 40 | 0.24 | 70.6 | 30.6 | U2 on F.Cu | ok |
| All-white picture without end, soft pads on the back to a pod at 64 C | 64 | 0.508 | 82.7 | 18.7 | U3 on F.Cu | ok |

No heat case has moved since the record of 2026-12-22 14:24 UTC (the board file has changed since).

## All-white picture at full brightness without end, still air at 40 C, no pad

![All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_All_white_picture_at_full_brightness_without_end.png)

*All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.508 W: 0.5 W from the parts and 7.55 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 93.1 °C, 53.1 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.255 W, the bottom face 0.253 W |
| Grid | 0.3 mm, 64832 nodes; on a 0.6 mm grid the hottest point is at 92.7 °C (-0.9 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 89.5 | 93.1 |
| `L2` | 0.03 | 86.1 | 87.5 |
| `U4` | 0.13 | 85.8 | 87.4 |
| `U7` | 0.13 | 86.7 | 89.1 |
| `U2` | 0.04 | 86.3 | 92.2 |
| `L1` | 0.01 | 85.1 | 85.7 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V: J1 to the three converters | 0.56 | 1.0 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.1 |
| AVDD: U4 to the screen connector | 0.18 | 1.8 |
| AVEE: U7 to the screen connector | 0.18 | 0.7 |
| +1V8: L1 to the screen connector | 0.2 | 2.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 92.9 |
| `U2` | 92.2 |
| `U7` | 89.0 |
| `R23` | 88.2 |
| `C23` | 88.1 |
| `C21` | 87.8 |
| `U4` | 87.2 |
| `L2` | 86.9 |
| `R22` | 86.9 |
| `R24` | 86.3 |

- the rails were solved with their copper at 25 °C; where it is at the 93 °C found here, copper has 26 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Picture at 40 % average, full brightness, still air at 40 C, no pad

![Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat2_Picture_at_40___average__full_brightness__still_.png)

*Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.24 W |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 70.6 °C, 30.6 K over the air, on F.Cu at (147.0, 114.0) mm, by `U2:6` |
| Heat leaves by | the top face 0.12 W, the bottom face 0.12 W |
| Grid | 0.3 mm, 64832 nodes; on a 0.6 mm grid the hottest point is at 68.7 °C (-6.2 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.07 | 63.5 | 65.2 |
| `L2` | 0.01 | 61.8 | 62.4 |
| `U4` | 0.055 | 61.1 | 61.7 |
| `U7` | 0.055 | 61.6 | 62.6 |
| `U2` | 0.04 | 64.5 | 70.6 |
| `L1` | 0.01 | 62.6 | 63.4 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U2` | 70.6 |
| `U3` | 65.1 |
| `L1` | 63.4 |
| `R23` | 63.0 |
| `C21` | 62.8 |
| `U7` | 62.6 |
| `R22` | 62.4 |
| `R11` | 62.3 |
| `C23` | 62.2 |
| `L2` | 62.1 |

- the hottest point's rise moves 6 % between a 0.6 mm and a 0.3 mm grid, so this grid has not settled it. Set mesh = 0.15

## All-white picture without end, soft pads on the back to a pod at 64 C

![All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer](heat3_All_white_picture_without_end__soft_pads_on_the_.png)

*All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.508 W: 0.5 W from the parts and 7.55 mW made in the rails' copper |
| Air | 64 °C; the top face loses 8 W/(m² K) to it and the bottom face 100 |
| Hottest copper | 82.7 °C, 18.7 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.0407 W, the bottom face 0.467 W |
| Grid | 0.3 mm, 64832 nodes; on a 0.6 mm grid the hottest point is at 82.3 °C (-2.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 79.1 | 82.7 |
| `L2` | 0.03 | 75.7 | 77.2 |
| `U4` | 0.13 | 76.7 | 78.3 |
| `U7` | 0.13 | 75.9 | 78.4 |
| `U2` | 0.04 | 76.0 | 82.1 |
| `L1` | 0.01 | 74.7 | 75.4 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V: J1 to the three converters | 0.56 | 1.0 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.1 |
| AVDD: U4 to the screen connector | 0.18 | 1.8 |
| AVEE: U7 to the screen connector | 0.18 | 0.7 |
| +1V8: L1 to the screen connector | 0.2 | 2.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 82.5 |
| `U2` | 82.1 |
| `U7` | 78.3 |
| `U4` | 78.1 |
| `R23` | 77.9 |
| `C23` | 77.3 |
| `C21` | 77.3 |
| `L2` | 76.7 |
| `R22` | 76.6 |
| `R24` | 75.7 |

- the rails were solved with their copper at 25 °C; where it is at the 83 °C found here, copper has 22 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.12 mm | 0.3 |
| In1.Cu | copper | 35 µm | 390 |
| dielectric 2 | sheet | 0.42 mm | 0.3 |
| In2.Cu | copper | 35 µm | 390 |
| dielectric 3 | sheet | 0.12 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `641f6fca05d63c324f1f53fe3868229cb448124f3095f9c820adc72b8ce49ecd` |
| Board commit | `f8e07bdc6eec52fa72d931ff86b1bbf83bf552b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `2f13b40ddc82df73…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-22 14:27:16 UTC |

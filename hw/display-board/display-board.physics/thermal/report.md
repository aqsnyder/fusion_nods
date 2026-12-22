# Heat: display-board

**✓ All 3 heat cases are solved, and the 2 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| All-white picture at full brightness without end, still air at 40 C, no pad | 40 | 0.51 | 93.0 | 53.0 | U3 on F.Cu | no limit set |
| Picture at 40 % average, full brightness, still air at 40 C, no pad | 40 | 0.24 | 70.4 | 30.4 | U2 on F.Cu | ok |
| All-white picture without end, soft pads on the back to a pod at 64 C | 64 | 0.51 | 82.5 | 18.6 | U3 on F.Cu | ok |

No heat case has moved since the record of 2026-12-22 12:32 UTC (the board file has changed since).

## All-white picture at full brightness without end, still air at 40 C, no pad

![All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_All_white_picture_at_full_brightness_without_end.png)

*All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.51 W: 0.5 W from the parts and 9.92 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 93.0 °C, 53.0 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.256 W, the bottom face 0.254 W |
| Grid | 0.3 mm, 64772 nodes; on a 0.6 mm grid the hottest point is at 92.5 °C (-0.9 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 89.4 | 93.0 |
| `L2` | 0.03 | 86.0 | 87.4 |
| `U4` | 0.13 | 85.8 | 87.2 |
| `U7` | 0.13 | 86.2 | 88.6 |
| `U2` | 0.04 | 86.2 | 92.2 |
| `L1` | 0.01 | 85.0 | 85.6 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V: J1 to the three converters | 0.56 | 0.9 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.2 |
| AVDD: U4 to the screen connector | 0.18 | 1.5 |
| AVEE: U7 to the screen connector | 0.18 | 0.5 |
| +1V8: L1 to the screen connector | 0.2 | 4.8 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 92.8 |
| `U2` | 92.2 |
| `U7` | 88.5 |
| `R23` | 88.0 |
| `C21` | 87.7 |
| `C23` | 87.6 |
| `U4` | 87.1 |
| `L2` | 86.9 |
| `R22` | 86.8 |
| `R24` | 86.0 |

- the rails were solved with their copper at 25 °C; where it is at the 93 °C found here, copper has 26 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Picture at 40 % average, full brightness, still air at 40 C, no pad

![Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat2_Picture_at_40___average__full_brightness__still_.png)

*Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.24 W |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 70.4 °C, 30.4 K over the air, on F.Cu at (147.0, 114.0) mm, by `U2:6` |
| Heat leaves by | the top face 0.12 W, the bottom face 0.12 W |
| Grid | 0.3 mm, 64772 nodes; on a 0.6 mm grid the hottest point is at 68.5 °C (-6.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.07 | 63.4 | 65.0 |
| `L2` | 0.01 | 61.7 | 62.3 |
| `U4` | 0.055 | 61.0 | 61.6 |
| `U7` | 0.055 | 61.4 | 62.4 |
| `U2` | 0.04 | 64.3 | 70.4 |
| `L1` | 0.01 | 62.5 | 63.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U2` | 70.4 |
| `U3` | 64.9 |
| `L1` | 63.2 |
| `R23` | 62.8 |
| `C21` | 62.6 |
| `U7` | 62.4 |
| `R22` | 62.2 |
| `R11` | 62.2 |
| `L2` | 62.0 |
| `C23` | 62.0 |

- the hottest point's rise moves 6 % between a 0.6 mm and a 0.3 mm grid, so this grid has not settled it. Set mesh = 0.15

## All-white picture without end, soft pads on the back to a pod at 64 C

![All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer](heat3_All_white_picture_without_end__soft_pads_on_the_.png)

*All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.51 W: 0.5 W from the parts and 9.92 mW made in the rails' copper |
| Air | 64 °C; the top face loses 8 W/(m² K) to it and the bottom face 100 |
| Hottest copper | 82.5 °C, 18.6 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.041 W, the bottom face 0.469 W |
| Grid | 0.3 mm, 64772 nodes; on a 0.6 mm grid the hottest point is at 82.1 °C (-2.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 79.0 | 82.5 |
| `L2` | 0.03 | 75.5 | 77.1 |
| `U4` | 0.13 | 76.4 | 77.8 |
| `U7` | 0.13 | 75.6 | 78.0 |
| `U2` | 0.04 | 75.9 | 82.0 |
| `L1` | 0.01 | 74.6 | 75.2 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V: J1 to the three converters | 0.56 | 0.9 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.2 |
| AVDD: U4 to the screen connector | 0.18 | 1.5 |
| AVEE: U7 to the screen connector | 0.18 | 0.5 |
| +1V8: L1 to the screen connector | 0.2 | 4.8 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 82.3 |
| `U2` | 82.0 |
| `U7` | 78.0 |
| `R23` | 77.7 |
| `U4` | 77.7 |
| `C21` | 77.1 |
| `C23` | 77.0 |
| `L2` | 76.5 |
| `R22` | 76.4 |
| `R24` | 75.5 |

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
| Board checksum (SHA-256) | `97b46fd65bb67ad403a9b2a1f2eab5c2baa110c70f9be655336a89d06b35d651` |
| Board commit | `1a6923816ddebfd0a1234f4301530e0784a1bc9d`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `ae4a002b1c99b960…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-22 12:35:30 UTC |

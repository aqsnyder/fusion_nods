# Heat: display-board

**✓ All 3 heat cases are solved, and the 2 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| All-white picture at full brightness without end, still air at 40 C, no pad | 40 | 0.539 | 86.3 | 46.3 | U3 on F.Cu | no limit set |
| Picture at 40 % average, full brightness, still air at 40 C, no pad | 40 | 0.27 | 68.6 | 28.6 | U2 on F.Cu | ok |
| All-white picture without end, soft pads on the back to a pod at 64 C | 64 | 0.539 | 80.9 | 16.9 | U3 on F.Cu | ok |

Since the record of 2026-12-22 14:27 UTC (the board file has changed since):

- All-white picture at full brightness without end, still air at 40 C, no pad: hottest 86.3 °C, was 93.1
- Picture at 40 % average, full brightness, still air at 40 C, no pad: hottest 68.6 °C, was 70.6
- All-white picture without end, soft pads on the back to a pod at 64 C: hottest 80.9 °C, was 82.7

## All-white picture at full brightness without end, still air at 40 C, no pad

![All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_All_white_picture_at_full_brightness_without_end.png)

*All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.539 W: 0.53 W from the parts and 8.91 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 86.3 °C, 46.3 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.27 W, the bottom face 0.269 W |
| Grid | 0.3 mm, 80763 nodes; on a 0.6 mm grid the hottest point is at 85.8 °C (-0.9 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 82.8 | 86.3 |
| `L2` | 0.03 | 79.5 | 81.0 |
| `U4` | 0.13 | 78.6 | 80.0 |
| `U7` | 0.13 | 81.1 | 83.5 |
| `U2` | 0.04 | 79.8 | 85.8 |
| `L1` | 0.01 | 78.1 | 78.7 |
| `U10` | 0.03 | 77.2 | 80.2 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V_IN: J1's three contacts to U10 | 0.56 | 0.7 |
| +5V: U10 to the three converters | 0.56 | 0.5 |
| +5V: the store to the three converters, after a plug is pulled | 0.56 | 0.4 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.2 |
| AVDD: U4 to the screen connector | 0.18 | 1.9 |
| AVEE: U7 to the screen connector | 0.18 | 0.6 |
| +1V8: L1 to the screen connector | 0.2 | 2.7 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 86.0 |
| `U2` | 85.8 |
| `U7` | 83.4 |
| `C23` | 82.4 |
| `R23` | 81.6 |
| `C21` | 80.9 |
| `R24` | 80.5 |
| `L2` | 80.5 |
| `R22` | 80.4 |
| `U10` | 80.2 |

- the rails were solved with their copper at 25 °C; where it is at the 86 °C found here, copper has 24 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Picture at 40 % average, full brightness, still air at 40 C, no pad

![Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat2_Picture_at_40___average__full_brightness__still_.png)

*Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.27 W |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 68.6 °C, 28.6 K over the air, on F.Cu at (147.0, 114.0) mm, by `U2:6` |
| Heat leaves by | the top face 0.135 W, the bottom face 0.135 W |
| Grid | 0.3 mm, 80763 nodes; on a 0.6 mm grid the hottest point is at 66.8 °C (-6.5 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.07 | 61.3 | 62.9 |
| `L2` | 0.01 | 59.6 | 60.3 |
| `U4` | 0.055 | 58.6 | 59.1 |
| `U7` | 0.055 | 59.9 | 60.9 |
| `U2` | 0.04 | 62.5 | 68.6 |
| `L1` | 0.01 | 60.3 | 61.1 |
| `U10` | 0.03 | 60.3 | 63.3 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U2` | 68.6 |
| `U10` | 63.3 |
| `U3` | 62.8 |
| `L1` | 61.1 |
| `R23` | 60.9 |
| `U7` | 60.9 |
| `C21` | 60.5 |
| `C23` | 60.5 |
| `R22` | 60.3 |
| `R11` | 60.2 |

- the hottest point's rise moves 6 % between a 0.6 mm and a 0.3 mm grid, so this grid has not settled it. Set mesh = 0.15

## All-white picture without end, soft pads on the back to a pod at 64 C

![All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer](heat3_All_white_picture_without_end__soft_pads_on_the_.png)

*All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.539 W: 0.53 W from the parts and 8.91 mW made in the rails' copper |
| Air | 64 °C; the top face loses 8 W/(m² K) to it and the bottom face 100 |
| Hottest copper | 80.9 °C, 16.9 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.0433 W, the bottom face 0.496 W |
| Grid | 0.3 mm, 80763 nodes; on a 0.6 mm grid the hottest point is at 80.5 °C (-2.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 77.4 | 80.9 |
| `L2` | 0.03 | 74.0 | 75.7 |
| `U4` | 0.13 | 74.7 | 76.0 |
| `U7` | 0.13 | 75.2 | 77.6 |
| `U2` | 0.04 | 74.5 | 80.6 |
| `L1` | 0.01 | 72.7 | 73.4 |
| `U10` | 0.03 | 72.2 | 75.3 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V_IN: J1's three contacts to U10 | 0.56 | 0.7 |
| +5V: U10 to the three converters | 0.56 | 0.5 |
| +5V: the store to the three converters, after a plug is pulled | 0.56 | 0.4 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.2 |
| AVDD: U4 to the screen connector | 0.18 | 1.9 |
| AVEE: U7 to the screen connector | 0.18 | 0.6 |
| +1V8: L1 to the screen connector | 0.2 | 2.7 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 80.7 |
| `U2` | 80.6 |
| `U7` | 77.5 |
| `C23` | 76.6 |
| `R23` | 76.3 |
| `U4` | 75.9 |
| `C21` | 75.5 |
| `U10` | 75.3 |
| `L2` | 75.1 |
| `R22` | 75.1 |

- the rails were solved with their copper at 25 °C; where it is at the 81 °C found here, copper has 22 % more resistance and makes that much more heat. Set temp_C for the rails and run again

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
| Board checksum (SHA-256) | `4ff7aeca606ae4d4dce7c35c06a18e1bea9c2742a8ec15dd7a52d4fcc607c4d8` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all hw/display-board/display-board.kicad_pcb` |
| Run at | 2026-12-23 09:09:50 UTC |

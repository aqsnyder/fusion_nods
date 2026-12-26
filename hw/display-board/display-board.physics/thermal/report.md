# Heat: display-board

**✓ All 3 heat cases are solved, and the 2 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| All-white picture at full brightness without end, still air at 40 C, no pad | 40 | 0.539 | 87.7 | 47.7 | U3 on F.Cu | no limit set |
| Picture at 40 % average, full brightness, still air at 40 C, no pad | 40 | 0.27 | 68.7 | 28.7 | U2 on F.Cu | ok |
| All-white picture without end, soft pads on the back to a pod at 64 C | 64 | 0.539 | 81.4 | 17.4 | U3 on F.Cu | ok |

No heat case has moved since the record of 2026-12-26 09:29 UTC (the board file has changed since).

## All-white picture at full brightness without end, still air at 40 C, no pad

![All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_All_white_picture_at_full_brightness_without_end.png)

*All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.539 W: 0.53 W from the parts and 9.33 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 87.7 °C, 47.7 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.271 W, the bottom face 0.269 W |
| Grid | 0.3 mm, 81075 nodes; on a 0.6 mm grid the hottest point is at 87.1 °C (-1.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 84.7 | 87.7 |
| `L2` | 0.03 | 81.5 | 82.9 |
| `U4` | 0.13 | 79.7 | 81.1 |
| `U7` | 0.13 | 83.4 | 85.5 |
| `U2` | 0.04 | 80.9 | 86.1 |
| `L1` | 0.01 | 79.6 | 80.0 |
| `U10` | 0.03 | 78.0 | 80.9 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V_IN: J1's three contacts to U10 | 0.56 | 0.7 |
| +5V: U10 to the three converters | 0.56 | 0.7 |
| +5V: the store to the three converters, after a plug is pulled | 0.56 | 0.7 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.2 |
| AVDD: U4 to the screen connector | 0.18 | 1.8 |
| AVEE: U7 to the screen connector | 0.18 | 0.6 |
| +1V8: L1 to the screen connector | 0.2 | 2.7 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 87.5 |
| `U2` | 86.1 |
| `U7` | 85.4 |
| `C23` | 84.5 |
| `C21` | 82.9 |
| `R23` | 82.9 |
| `L2` | 82.3 |
| `R24` | 82.3 |
| `R22` | 81.7 |
| `R25` | 81.6 |

- the rails were solved with their copper at 25 °C; where it is at the 88 °C found here, copper has 24 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Picture at 40 % average, full brightness, still air at 40 C, no pad

![Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat2_Picture_at_40___average__full_brightness__still_.png)

*Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.27 W |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 68.7 °C, 28.7 K over the air, on F.Cu at (147.0, 114.0) mm, by `U2:6` |
| Heat leaves by | the top face 0.135 W, the bottom face 0.135 W |
| Grid | 0.3 mm, 81075 nodes; on a 0.6 mm grid the hottest point is at 66.9 °C (-6.2 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.07 | 62.4 | 63.9 |
| `L2` | 0.01 | 60.7 | 61.3 |
| `U4` | 0.055 | 58.8 | 59.4 |
| `U7` | 0.055 | 60.8 | 61.6 |
| `U2` | 0.04 | 63.3 | 68.7 |
| `L1` | 0.01 | 61.3 | 62.0 |
| `U10` | 0.03 | 61.0 | 63.9 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U2` | 68.7 |
| `U10` | 63.9 |
| `U3` | 63.8 |
| `L1` | 62.0 |
| `R23` | 61.7 |
| `C21` | 61.7 |
| `U7` | 61.6 |
| `R11` | 61.3 |
| `C23` | 61.2 |
| `R22` | 61.2 |

- the hottest point's rise moves 6 % between a 0.6 mm and a 0.3 mm grid, so this grid has not settled it. Set mesh = 0.15

## All-white picture without end, soft pads on the back to a pod at 64 C

![All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer](heat3_All_white_picture_without_end__soft_pads_on_the_.png)

*All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.539 W: 0.53 W from the parts and 9.33 mW made in the rails' copper |
| Air | 64 °C; the top face loses 8 W/(m² K) to it and the bottom face 100 |
| Hottest copper | 81.4 °C, 17.4 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.0435 W, the bottom face 0.496 W |
| Grid | 0.3 mm, 81075 nodes; on a 0.6 mm grid the hottest point is at 80.9 °C (-2.9 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 78.4 | 81.4 |
| `L2` | 0.03 | 75.2 | 76.8 |
| `U4` | 0.13 | 76.0 | 77.4 |
| `U7` | 0.13 | 76.3 | 78.4 |
| `U2` | 0.04 | 74.9 | 80.2 |
| `L1` | 0.01 | 73.3 | 73.8 |
| `U10` | 0.03 | 72.5 | 75.3 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V_IN: J1's three contacts to U10 | 0.56 | 0.7 |
| +5V: U10 to the three converters | 0.56 | 0.7 |
| +5V: the store to the three converters, after a plug is pulled | 0.56 | 0.7 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.2 |
| AVDD: U4 to the screen connector | 0.18 | 1.8 |
| AVEE: U7 to the screen connector | 0.18 | 0.6 |
| +1V8: L1 to the screen connector | 0.2 | 2.7 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 81.2 |
| `U2` | 80.2 |
| `U7` | 78.3 |
| `C23` | 77.4 |
| `U4` | 77.3 |
| `R23` | 76.8 |
| `C21` | 76.5 |
| `L2` | 76.2 |
| `R22` | 75.6 |
| `R24` | 75.4 |

- the rails were solved with their copper at 25 °C; where it is at the 81 °C found here, copper has 22 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.0994 mm | 0.3 |
| In1.Cu | copper | 15 µm | 390 |
| dielectric 2 | sheet | 0.5 mm | 0.3 |
| In2.Cu | copper | 15 µm | 390 |
| dielectric 3 | sheet | 0.0994 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `a6cd9faf6c06ca94d6563e1eadec3a38936bfe87ad5237723c3a098c02e8bb5f` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-26 10:37:29 UTC |

# Heat: display-board

**✓ All 3 heat cases are solved, and the 2 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| All-white picture at full brightness without end, still air at 40 C, no pad | 40 | 0.541 | 87.9 | 47.9 | U3 on F.Cu | no limit set |
| Picture at 40 % average, full brightness, still air at 40 C, no pad | 40 | 0.27 | 68.8 | 28.8 | U2 on F.Cu | ok |
| All-white picture without end, soft pads on the back to a pod at 64 C | 64 | 0.541 | 81.4 | 17.4 | U3 on F.Cu | ok |

Since the record of 2026-12-25 09:57 UTC (the board file has changed since):

- All-white picture at full brightness without end, still air at 40 C, no pad: hottest 87.9 °C, was 86.3
- All-white picture without end, soft pads on the back to a pod at 64 C: hottest 81.4 °C, was 80.9

## All-white picture at full brightness without end, still air at 40 C, no pad

![All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_All_white_picture_at_full_brightness_without_end.png)

*All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.541 W: 0.53 W from the parts and 10.5 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 87.9 °C, 47.9 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.271 W, the bottom face 0.269 W |
| Grid | 0.3 mm, 80906 nodes; on a 0.6 mm grid the hottest point is at 87.3 °C (-1.2 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 85.0 | 87.9 |
| `L2` | 0.03 | 81.7 | 83.1 |
| `U4` | 0.13 | 79.5 | 80.8 |
| `U7` | 0.13 | 84.4 | 86.6 |
| `U2` | 0.04 | 81.2 | 86.2 |
| `L1` | 0.01 | 79.8 | 80.2 |
| `U10` | 0.03 | 78.1 | 81.0 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V_IN: J1's three contacts to U10 | 0.56 | 0.7 |
| +5V: U10 to the three converters | 0.56 | 0.8 |
| +5V: the store to the three converters, after a plug is pulled | 0.56 | 0.7 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.2 |
| AVDD: U4 to the screen connector | 0.18 | 1.9 |
| AVEE: U7 to the screen connector | 0.18 | 0.6 |
| +1V8: L1 to the screen connector | 0.2 | 3.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 87.7 |
| `U7` | 86.5 |
| `U2` | 86.2 |
| `C23` | 85.6 |
| `R23` | 83.3 |
| `R24` | 83.3 |
| `C21` | 83.2 |
| `R25` | 82.6 |
| `L2` | 82.5 |
| `C24` | 82.4 |

- the rails were solved with their copper at 25 °C; where it is at the 88 °C found here, copper has 24 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Picture at 40 % average, full brightness, still air at 40 C, no pad

![Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat2_Picture_at_40___average__full_brightness__still_.png)

*Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.27 W |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 68.8 °C, 28.8 K over the air, on F.Cu at (147.0, 114.0) mm, by `U2:6` |
| Heat leaves by | the top face 0.135 W, the bottom face 0.135 W |
| Grid | 0.3 mm, 80906 nodes; on a 0.6 mm grid the hottest point is at 67.0 °C (-6.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.07 | 62.5 | 64.0 |
| `L2` | 0.01 | 60.8 | 61.4 |
| `U4` | 0.055 | 58.6 | 59.2 |
| `U7` | 0.055 | 61.2 | 62.1 |
| `U2` | 0.04 | 63.5 | 68.8 |
| `L1` | 0.01 | 61.4 | 62.1 |
| `U10` | 0.03 | 61.1 | 63.9 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U2` | 68.8 |
| `U10` | 63.9 |
| `U3` | 63.9 |
| `L1` | 62.1 |
| `U7` | 62.0 |
| `R23` | 61.9 |
| `C21` | 61.8 |
| `C23` | 61.6 |
| `R22` | 61.4 |
| `R11` | 61.3 |

- the hottest point's rise moves 6 % between a 0.6 mm and a 0.3 mm grid, so this grid has not settled it. Set mesh = 0.15

## All-white picture without end, soft pads on the back to a pod at 64 C

![All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer](heat3_All_white_picture_without_end__soft_pads_on_the_.png)

*All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.541 W: 0.53 W from the parts and 10.5 mW made in the rails' copper |
| Air | 64 °C; the top face loses 8 W/(m² K) to it and the bottom face 100 |
| Hottest copper | 81.4 °C, 17.4 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.0435 W, the bottom face 0.497 W |
| Grid | 0.3 mm, 80906 nodes; on a 0.6 mm grid the hottest point is at 80.9 °C (-2.7 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 78.5 | 81.4 |
| `L2` | 0.03 | 75.2 | 76.7 |
| `U4` | 0.13 | 75.8 | 77.2 |
| `U7` | 0.13 | 76.8 | 78.9 |
| `U2` | 0.04 | 75.0 | 80.2 |
| `L1` | 0.01 | 73.3 | 73.9 |
| `U10` | 0.03 | 72.5 | 75.3 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V_IN: J1's three contacts to U10 | 0.56 | 0.7 |
| +5V: U10 to the three converters | 0.56 | 0.8 |
| +5V: the store to the three converters, after a plug is pulled | 0.56 | 0.7 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.2 |
| AVDD: U4 to the screen connector | 0.18 | 1.9 |
| AVEE: U7 to the screen connector | 0.18 | 0.6 |
| +1V8: L1 to the screen connector | 0.2 | 3.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 81.2 |
| `U2` | 80.2 |
| `U7` | 78.9 |
| `C23` | 77.9 |
| `U4` | 77.1 |
| `R23` | 77.1 |
| `C21` | 76.6 |
| `L2` | 76.1 |
| `R24` | 75.9 |
| `R22` | 75.9 |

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
| Board checksum (SHA-256) | `f8ce6a5d4e13867e4f7f379941f6aa3ba2c9a4c51a1495b5fa63bd9fc1ff23d2` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal display-board.kicad_pcb` |
| Run at | 2026-12-25 20:40:54 UTC |

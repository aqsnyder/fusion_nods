# Heat: display-board

**✓ All 3 heat cases are solved, and the 2 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| All-white picture at full brightness without end, still air at 40 C, no pad | 40 | 0.532 | 87.9 | 47.9 | U3 on F.Cu | no limit set |
| Picture at 40 % average, full brightness, still air at 40 C, no pad | 40 | 0.26 | 67.8 | 27.8 | U2 on F.Cu | ok |
| All-white picture without end, soft pads on the back to a pod at 64 C | 64 | 0.532 | 81.6 | 17.6 | U3 on F.Cu | ok |

No heat case has moved since the record of 2027-01-01 05:56 UTC (the board file has changed since).

## All-white picture at full brightness without end, still air at 40 C, no pad

![All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_All_white_picture_at_full_brightness_without_end.png)

*All-white picture at full brightness without end, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.532 W: 0.52 W from the parts and 12.4 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 87.9 °C, 47.9 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.267 W, the bottom face 0.265 W |
| Grid | 0.3 mm, 80911 nodes; on a 0.6 mm grid the hottest point is at 87.2 °C (-1.4 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 84.8 | 87.9 |
| `L2` | 0.03 | 81.5 | 82.8 |
| `U4` | 0.13 | 79.8 | 81.2 |
| `U7` | 0.13 | 83.5 | 85.6 |
| `U2` | 0.04 | 80.6 | 85.5 |
| `L1` | 0.01 | 79.6 | 80.1 |
| `U10` | 0.02 | 78.0 | 79.3 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V_IN: J1's three contacts to U10 | 0.56 | 1.9 |
| +5V: U10 to the three converters | 0.56 | 1.2 |
| +5V: the store to the three converters, after a plug is pulled | 0.56 | 0.7 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.1 |
| AVDD: U4 to the screen connector | 0.18 | 3.0 |
| AVEE: U7 to the screen connector | 0.18 | 0.6 |
| +1V8: L1 to the screen connector | 0.2 | 2.8 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 87.7 |
| `U2` | 85.5 |
| `U7` | 85.5 |
| `C23` | 84.5 |
| `C21` | 83.1 |
| `R23` | 82.9 |
| `R24` | 82.3 |
| `L2` | 82.1 |
| `R22` | 81.7 |
| `R25` | 81.6 |

- the rails were solved with their copper at 25 °C; where it is at the 88 °C found here, copper has 24 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Picture at 40 % average, full brightness, still air at 40 C, no pad

![Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat2_Picture_at_40___average__full_brightness__still_.png)

*Picture at 40 % average, full brightness, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.26 W |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 67.8 °C, 27.8 K over the air, on F.Cu at (147.0, 114.0) mm, by `U2:6` |
| Heat leaves by | the top face 0.13 W, the bottom face 0.13 W |
| Grid | 0.3 mm, 80911 nodes; on a 0.6 mm grid the hottest point is at 66.0 °C (-6.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.07 | 62.0 | 63.5 |
| `L2` | 0.01 | 60.3 | 60.8 |
| `U4` | 0.055 | 58.4 | 59.0 |
| `U7` | 0.055 | 60.4 | 61.3 |
| `U2` | 0.04 | 62.6 | 67.8 |
| `L1` | 0.01 | 61.0 | 61.6 |
| `U10` | 0.02 | 60.4 | 61.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U2` | 67.8 |
| `U3` | 63.5 |
| `L1` | 61.6 |
| `U10` | 61.6 |
| `R23` | 61.3 |
| `C21` | 61.3 |
| `U7` | 61.3 |
| `R11` | 61.0 |
| `C23` | 60.9 |
| `R22` | 60.8 |

- the hottest point's rise moves 6 % between a 0.6 mm and a 0.3 mm grid, so this grid has not settled it. Set mesh = 0.15

## All-white picture without end, soft pads on the back to a pod at 64 C

![All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer](heat3_All_white_picture_without_end__soft_pads_on_the_.png)

*All-white picture without end, soft pads on the back to a pod at 64 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.532 W: 0.52 W from the parts and 12.4 mW made in the rails' copper |
| Air | 64 °C; the top face loses 8 W/(m² K) to it and the bottom face 100 |
| Hottest copper | 81.6 °C, 17.6 K over the air, on F.Cu at (154.5, 110.1) mm, by `U3:4` |
| Heat leaves by | the top face 0.0427 W, the bottom face 0.49 W |
| Grid | 0.3 mm, 80911 nodes; on a 0.6 mm grid the hottest point is at 81.0 °C (-3.0 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U3` | 0.16 | 78.5 | 81.6 |
| `L2` | 0.03 | 75.2 | 76.8 |
| `U4` | 0.13 | 76.2 | 77.6 |
| `U7` | 0.13 | 76.4 | 78.5 |
| `U2` | 0.04 | 74.7 | 79.8 |
| `L1` | 0.01 | 73.3 | 73.9 |
| `U10` | 0.02 | 72.0 | 73.3 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +5V_IN: J1's three contacts to U10 | 0.56 | 1.9 |
| +5V: U10 to the three converters | 0.56 | 1.2 |
| +5V: the store to the three converters, after a plug is pulled | 0.56 | 0.7 |
| VPOS: U3 to the 5.9 V regulator | 0.18 | 2.1 |
| AVDD: U4 to the screen connector | 0.18 | 3.0 |
| AVEE: U7 to the screen connector | 0.18 | 0.6 |
| +1V8: L1 to the screen connector | 0.2 | 2.8 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 81.4 |
| `U2` | 79.8 |
| `U7` | 78.4 |
| `U4` | 77.5 |
| `C23` | 77.5 |
| `R23` | 77.0 |
| `C21` | 76.7 |
| `L2` | 76.2 |
| `R22` | 75.7 |
| `R24` | 75.4 |

- the rails were solved with their copper at 25 °C; where it is at the 82 °C found here, copper has 22 % more resistance and makes that much more heat. Set temp_C for the rails and run again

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
| Board checksum (SHA-256) | `d33c1e6d303fd82162a85e74b04ba4a8af2ccdd6071844cd3a8dc5ec298b145d` |
| Board commit | `ac9c3ed235c5708f61451e8851fb130d0d5363cd`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `e8d988a631b4cb56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2027-01-01 06:02:36 UTC |

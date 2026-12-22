# Heat: battery-board

**✓ All 3 heat cases are solved, and the 2 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Charging at 1.0 A from USB, inside of the case at 35 C | 35 | 0.576 | 90.5 | 55.5 | U1 on F.Cu | ok |
| USB input at 2.5 A, inside of the case at 35 C | 35 | 0.907 | 121.6 | 86.6 | U1 on F.Cu | no limit set |
| Head unit at 8 W from the cells, inside of the case at 35 C | 35 | 0.171 | 49.6 | 14.6 | U3 on F.Cu | ok |

No heat case has moved since the record of 2026-12-22 12:24 UTC (the board file has changed since).

## Charging at 1.0 A from USB, inside of the case at 35 C

![Charging at 1.0 A from USB, inside of the case at 35 C: the temperature of the copper, layer by layer](heat1_Charging_at_1_0_A_from_USB__inside_of_the_case_a.png)

*Charging at 1.0 A from USB, inside of the case at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.576 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 90.5 °C, 55.5 K over the air, on F.Cu at (128.5, 97.5) mm, by `U1:25` |
| Heat leaves by | the top face 0.289 W, the bottom face 0.287 W |
| Grid | 0.5 mm, 26008 nodes; on a 1 mm grid the hottest point is at 89.2 °C (-2.4 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) | Junction (°C) |
|---|---|---|---|---|
| `U1:25` | 0.5 | 89.7 | 90.5 | 91.2 (at 3 K/W) |
| `L1` | 0.06 | 82.7 | 83.9 | – |
| `F1` | 0.013 | 79.3 | 80.3 | – |
| `R24` | 0.003 | 77.7 | 78.0 | – |

| Part with a limit | At (°C) | Limit (°C) | Measured at |
|---|---|---|---|
| `U1` | 91.2 | 100 | junction |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 89.8 |
| `R3` | 83.9 |
| `L1` | 83.9 |
| `R4` | 83.6 |
| `C4` | 83.6 |
| `C5` | 82.6 |
| `R5` | 81.6 |
| `C10` | 81.3 |
| `Q2` | 81.2 |
| `Q1` | 81.2 |

## USB input at 2.5 A, inside of the case at 35 C

![USB input at 2.5 A, inside of the case at 35 C: the temperature of the copper, layer by layer](heat2_USB_input_at_2_5_A__inside_of_the_case_at_35_C.png)

*USB input at 2.5 A, inside of the case at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.907 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 121.6 °C, 86.6 K over the air, on F.Cu at (128.5, 97.5) mm, by `U1:25` |
| Heat leaves by | the top face 0.456 W, the bottom face 0.451 W |
| Grid | 0.5 mm, 26008 nodes; on a 1 mm grid the hottest point is at 119.6 °C (-2.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) | Junction (°C) |
|---|---|---|---|---|
| `U1:25` | 0.75 | 120.4 | 121.6 | 122.6 (at 3 K/W) |
| `L1` | 0.12 | 111.2 | 113.5 | – |
| `F1` | 0.03 | 105.2 | 106.7 | – |
| `R24` | 0.007 | 102.5 | 102.9 | – |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 120.4 |
| `L1` | 113.5 |
| `R3` | 111.7 |
| `C4` | 111.6 |
| `R4` | 111.1 |
| `C5` | 109.6 |
| `R5` | 108.1 |
| `C10` | 107.8 |
| `Q1` | 107.6 |
| `Q2` | 107.6 |

## Head unit at 8 W from the cells, inside of the case at 35 C

![Head unit at 8 W from the cells, inside of the case at 35 C: the temperature of the copper, layer by layer](heat3_Head_unit_at_8_W_from_the_cells__inside_of_the_c.png)

*Head unit at 8 W from the cells, inside of the case at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.171 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 49.6 °C, 14.6 K over the air, on F.Cu at (151.0, 95.0) mm, by `U3:2` |
| Heat leaves by | the top face 0.0855 W, the bottom face 0.0855 W |
| Grid | 0.5 mm, 26008 nodes; on a 1 mm grid the hottest point is at 50.0 °C (+2.6 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1:25` | 0.05 | 47.8 | 47.9 |
| `U3:9` | 0.07 | 49.3 | 49.6 |
| `Q1:5` | 0.01 | 48.5 | 48.5 |
| `Q2:5` | 0.01 | 48.5 | 48.5 |
| `F1` | 0.025 | 47.8 | 48.1 |
| `R24` | 0.006 | 46.6 | 46.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 49.5 |
| `C12` | 48.7 |
| `Q1` | 48.5 |
| `Q2` | 48.5 |
| `F1` | 48.1 |
| `U1` | 47.8 |
| `R15` | 47.6 |
| `C4` | 47.5 |
| `C15` | 47.5 |
| `C10` | 47.5 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.2 mm | 0.3 |
| In1.Cu | copper | 35 µm | 390 |
| dielectric 2 | sheet | 0.64 mm | 0.3 |
| In2.Cu | copper | 35 µm | 390 |
| dielectric 3 | sheet | 0.2 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `1c5755d396be811aa4c4e9f60f75496cde7f1338732e93c05d10325dc8049b98` |
| Board commit | `19f83550df6ad57292b6fa42f70ee22988f8d5a3`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `64e9bd8bdf25c41a…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all battery-board.kicad_pcb` |
| Run at | 2026-12-22 12:41:47 UTC |

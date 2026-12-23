# Heat: battery-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Charging at 1.5 A on the bench, no pad under U1, air at 35 C | 35 | 0.907 | 121.5 | 86.5 | U1 on F.Cu | no limit set |
| Head unit at 8 W from the cells, inside of the case at 35 C | 35 | 0.171 | 48.8 | 13.8 | U3 on F.Cu | ok |

Since the record of 2026-12-23 09:31 UTC (same board file):

- Charging at 1.5 A in the pack, soft pad from U1 to the tray, 35 C outside: in that record, not in the sidecar file now

## Charging at 1.5 A on the bench, no pad under U1, air at 35 C

![Charging at 1.5 A on the bench, no pad under U1, air at 35 C: the temperature of the copper, layer by layer](heat1_Charging_at_1_5_A_on_the_bench__no_pad_under_U1_.png)

*Charging at 1.5 A on the bench, no pad under U1, air at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.907 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 121.5 °C, 86.5 K over the air, on F.Cu at (128.5, 97.5) mm, by `U1:25` |
| Heat leaves by | the top face 0.456 W, the bottom face 0.451 W |
| Grid | 0.5 mm, 26132 nodes; on a 1 mm grid the hottest point is at 119.5 °C (-2.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) | Junction (°C) |
|---|---|---|---|---|
| `U1:25` | 0.75 | 120.3 | 121.5 | 122.5 (at 3 K/W) |
| `L1` | 0.12 | 111.0 | 113.3 | – |
| `F1` | 0.03 | 105.1 | 106.6 | – |
| `R24` | 0.007 | 102.3 | 102.7 | – |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 120.3 |
| `L1` | 113.3 |
| `R3` | 111.6 |
| `C4` | 111.5 |
| `R4` | 111.0 |
| `C5` | 109.5 |
| `R5` | 108.0 |
| `C10` | 107.7 |
| `Q2` | 107.5 |
| `Q1` | 107.5 |

## Head unit at 8 W from the cells, inside of the case at 35 C

![Head unit at 8 W from the cells, inside of the case at 35 C: the temperature of the copper, layer by layer](heat2_Head_unit_at_8_W_from_the_cells__inside_of_the_c.png)

*Head unit at 8 W from the cells, inside of the case at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.171 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 48.8 °C, 13.8 K over the air, on F.Cu at (151.0, 95.0) mm, by `U3:2` |
| Heat leaves by | the top face 0.0855 W, the bottom face 0.0855 W |
| Grid | 0.5 mm, 26132 nodes; on a 1 mm grid the hottest point is at 49.1 °C (+2.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1:25` | 0.05 | 47.8 | 47.9 |
| `U3:9` | 0.07 | 48.5 | 48.8 |
| `Q1:5` | 0.01 | 48.5 | 48.5 |
| `Q2:5` | 0.01 | 48.5 | 48.5 |
| `F1` | 0.025 | 47.8 | 48.1 |
| `R24` | 0.006 | 46.6 | 46.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 48.8 |
| `Q1` | 48.5 |
| `Q2` | 48.5 |
| `C12` | 48.2 |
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
| Board checksum (SHA-256) | `3bf38289456a2873ec013877adc3b4951514f254689e305b82521f89a6f4ae24` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `a90c44ea29c391f0…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all battery-board.kicad_pcb` |
| Run at | 2026-12-23 09:39:29 UTC |

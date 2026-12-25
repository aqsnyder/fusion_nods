# Heat: battery-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Charging at 1.5 A on the bench, no pad under U1, air at 35 C | 35 | 0.907 | 120.2 | 85.2 | U1 on F.Cu | no limit set |
| Head unit at 8 W from the cells, inside of the case at 35 C | 35 | 0.171 | 48.5 | 13.5 | U3 on F.Cu | ok |

Since the record of 2026-12-25 06:01 UTC (the board file has changed since):

- Head unit at 8 W from the cells, inside of the case at 35 C: hottest 48.5 °C, was 48.8

## Charging at 1.5 A on the bench, no pad under U1, air at 35 C

![Charging at 1.5 A on the bench, no pad under U1, air at 35 C: the temperature of the copper, layer by layer](heat1_Charging_at_1_5_A_on_the_bench__no_pad_under_U1_.png)

*Charging at 1.5 A on the bench, no pad under U1, air at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.907 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 120.2 °C, 85.2 K over the air, on F.Cu at (128.5, 97.5) mm, by `U1:25` |
| Heat leaves by | the top face 0.455 W, the bottom face 0.452 W |
| Grid | 0.5 mm, 26143 nodes; on a 1 mm grid the hottest point is at 118.3 °C (-2.2 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) | Junction (°C) |
|---|---|---|---|---|
| `U1:25` | 0.75 | 118.9 | 120.2 | 121.2 (at 3 K/W) |
| `L1` | 0.12 | 109.2 | 110.8 | – |
| `F1` | 0.03 | 105.1 | 106.6 | – |
| `R24` | 0.007 | 102.4 | 102.8 | – |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 119.1 |
| `R3` | 111.8 |
| `R4` | 111.2 |
| `C4` | 111.1 |
| `L1` | 110.6 |
| `C5` | 109.7 |
| `R5` | 108.9 |
| `C6` | 108.1 |
| `C10` | 107.8 |
| `Q1` | 107.7 |

## Head unit at 8 W from the cells, inside of the case at 35 C

![Head unit at 8 W from the cells, inside of the case at 35 C: the temperature of the copper, layer by layer](heat2_Head_unit_at_8_W_from_the_cells__inside_of_the_c.png)

*Head unit at 8 W from the cells, inside of the case at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.171 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 48.5 °C, 13.5 K over the air, on F.Cu at (151.0, 95.0) mm, by `U3:2` |
| Heat leaves by | the top face 0.0856 W, the bottom face 0.0854 W |
| Grid | 0.5 mm, 26143 nodes; on a 1 mm grid the hottest point is at 48.7 °C (+1.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1:25` | 0.05 | 47.7 | 47.8 |
| `U3:9` | 0.07 | 48.2 | 48.5 |
| `Q1:5` | 0.01 | 48.1 | 48.1 |
| `Q2:5` | 0.01 | 48.0 | 48.0 |
| `F1` | 0.025 | 47.6 | 47.8 |
| `R24` | 0.006 | 46.6 | 46.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 48.5 |
| `Q1` | 48.1 |
| `Q2` | 48.0 |
| `F1` | 47.8 |
| `C12` | 47.8 |
| `U1` | 47.7 |
| `C4` | 47.5 |
| `C15` | 47.4 |
| `C10` | 47.4 |
| `R3` | 47.3 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.092 mm | 0.3 |
| In1.Cu | copper | 30 µm | 390 |
| dielectric 2 | sheet | 0.83 mm | 0.3 |
| In2.Cu | copper | 30 µm | 390 |
| dielectric 3 | sheet | 0.092 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `363cb69fd3934f74c3cc0fc2de6e70c86beadcba2e6116a1b4775a3e635431b7` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `a90c44ea29c391f0…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal battery-board.kicad_pcb` |
| Run at | 2026-12-25 20:38:56 UTC |

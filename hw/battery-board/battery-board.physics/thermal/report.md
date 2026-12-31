# Heat: battery-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Charging at 1.5 A on the bench, no pad under U1, air at 35 C | 35 | 0.907 | 120.5 | 85.5 | U1 on F.Cu | no limit set |
| Head unit at 8 W from the cells, inside of the case at 35 C | 35 | 0.171 | 49.0 | 14.0 | U3 on F.Cu | ok |

No heat case has moved since the record of 2026-12-26 01:40 UTC (the board file has changed since).

## Charging at 1.5 A on the bench, no pad under U1, air at 35 C

![Charging at 1.5 A on the bench, no pad under U1, air at 35 C: the temperature of the copper, layer by layer](heat1_Charging_at_1_5_A_on_the_bench__no_pad_under_U1_.png)

*Charging at 1.5 A on the bench, no pad under U1, air at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.907 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 120.5 °C, 85.5 K over the air, on F.Cu at (128.5, 97.5) mm, by `U1:25` |
| Heat leaves by | the top face 0.455 W, the bottom face 0.452 W |
| Grid | 0.5 mm, 25646 nodes; on a 1 mm grid the hottest point is at 118.6 °C (-2.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) | Junction (°C) |
|---|---|---|---|---|
| `U1:25` | 0.75 | 119.3 | 120.5 | 121.5 (at 3 K/W) |
| `L1` | 0.12 | 109.5 | 111.3 | – |
| `F1` | 0.03 | 105.9 | 107.8 | – |
| `R24` | 0.007 | 102.7 | 103.1 | – |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 119.5 |
| `R3` | 112.2 |
| `R4` | 111.6 |
| `C4` | 111.5 |
| `L1` | 110.9 |
| `C5` | 110.2 |
| `R5` | 109.4 |
| `C6` | 108.5 |
| `Q1` | 108.3 |
| `Q2` | 108.3 |

## Head unit at 8 W from the cells, inside of the case at 35 C

![Head unit at 8 W from the cells, inside of the case at 35 C: the temperature of the copper, layer by layer](heat2_Head_unit_at_8_W_from_the_cells__inside_of_the_c.png)

*Head unit at 8 W from the cells, inside of the case at 35 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.171 W |
| Air | 35 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 49.0 °C, 14.0 K over the air, on F.Cu at (151.0, 95.0) mm, by `U3:2` |
| Heat leaves by | the top face 0.0855 W, the bottom face 0.0855 W |
| Grid | 0.5 mm, 25646 nodes; on a 1 mm grid the hottest point is at 49.1 °C (+0.8 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1:25` | 0.05 | 47.7 | 47.8 |
| `U3:9` | 0.07 | 48.7 | 49.0 |
| `Q1:5` | 0.01 | 48.1 | 48.1 |
| `Q2:5` | 0.01 | 48.0 | 48.0 |
| `F1` | 0.025 | 47.7 | 48.1 |
| `R24` | 0.006 | 46.5 | 46.5 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U3` | 48.9 |
| `Q1` | 48.1 |
| `F1` | 48.1 |
| `C12` | 48.1 |
| `Q2` | 48.0 |
| `U1` | 47.7 |
| `C4` | 47.5 |
| `R15` | 47.4 |
| `C15` | 47.4 |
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
| Board checksum (SHA-256) | `5dc06d7f9e033810ca76c0cc5c6be0c16c18ddea68c55fca266e09544da46a9f` |
| Board commit | `1fa86563bc9d2153770c1fbd80580ad2315a0c35`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `5a8dc83c54030ab1…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal battery-board.kicad_pcb` |
| Run at | 2026-12-26 13:20:34 UTC |

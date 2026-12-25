# Heat: main-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| On the bench at full load, still air at 25 C, no fan | 25 | 3.38 | 144.0 | 119.0 | U7 on F.Cu | no limit set |
| On the bench at full load, small fan, air at 25 C | 25 | 3.38 | 82.5 | 57.5 | U7 on F.Cu | ok |

Since the record of 2026-12-25 09:58 UTC (same board file):

- In the goggle, pad on the FPGA only, walls at 57 C: in that record, not in the sidecar file now
- In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C: in that record, not in the sidecar file now
- The same with both infrared lights at full power, walls at 68 C: in that record, not in the sidecar file now

## On the bench at full load, still air at 25 C, no fan

![On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer](heat1_On_the_bench_at_full_load__still_air_at_25_C__no.png)

*On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.38 W |
| Air | 25 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 144.0 °C, 119.0 K over the air, on F.Cu at (162.0, 98.5) mm, by `U7:7` |
| Heat leaves by | the top face 1.69 W, the bottom face 1.69 W |
| Grid | 0.5 mm, 231982 nodes; on a 1 mm grid the hottest point is at 141.9 °C (-1.8 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 128.1 | 136.5 |
| `U2` | 0.35 | 114.4 | 122.8 |
| `U4` | 0.15 | 104.2 | 106.5 |
| `U6` | 0.2 | 126.5 | 132.6 |
| `U7` | 0.4 | 133.8 | 144.0 |
| `U8` | 0.08 | 128.9 | 131.1 |
| `U9` | 0.08 | 125.8 | 128.2 |
| `U10` | 0.12 | 125.7 | 128.6 |
| `U11` | 0.2 | 125.8 | 131.9 |
| `U12` | 0.1 | 124.6 | 127.7 |
| `U13` | 0.1 | 125.2 | 127.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 144.0 |
| `U1` | 136.5 |
| `U6` | 132.6 |
| `U11` | 131.9 |
| `R30` | 131.5 |
| `U8` | 131.1 |
| `C33` | 130.0 |
| `R32` | 129.9 |
| `R31` | 129.6 |
| `C144` | 129.5 |

## On the bench at full load, small fan, air at 25 C

![On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer](heat2_On_the_bench_at_full_load__small_fan__air_at_25_.png)

*On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.38 W |
| Air | 25 °C; the top face loses 25 W/(m² K) to it and the bottom face 25 |
| Hottest copper | 82.5 °C, 57.5 K over the air, on F.Cu at (162.0, 98.5) mm, by `U7:7` |
| Heat leaves by | the top face 1.7 W, the bottom face 1.68 W |
| Grid | 0.5 mm, 231982 nodes; on a 1 mm grid the hottest point is at 80.7 °C (-3.0 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 68.2 | 75.4 |
| `U2` | 0.35 | 57.7 | 65.0 |
| `U4` | 0.15 | 49.9 | 51.5 |
| `U6` | 0.2 | 64.5 | 70.5 |
| `U7` | 0.4 | 72.3 | 82.5 |
| `U8` | 0.08 | 67.3 | 69.5 |
| `U9` | 0.08 | 64.0 | 66.4 |
| `U10` | 0.12 | 63.7 | 66.6 |
| `U11` | 0.2 | 63.8 | 69.9 |
| `U12` | 0.1 | 62.7 | 65.7 |
| `U13` | 0.1 | 63.2 | 65.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 82.5 |
| `U1` | 75.4 |
| `U6` | 70.5 |
| `U11` | 69.9 |
| `R30` | 69.8 |
| `U8` | 69.5 |
| `C137` | 68.6 |
| `C109` | 68.5 |
| `R32` | 68.5 |
| `C154` | 68.4 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.075 mm | 0.3 |
| In1.Cu | copper | 15 µm | 390 |
| dielectric 2 | sheet | 0.13 mm | 0.3 |
| In2.Cu | copper | 15 µm | 390 |
| dielectric 3 | sheet | 0.14 mm | 0.3 |
| In3.Cu | copper | 15 µm | 390 |
| dielectric 4 | sheet | 0.13 mm | 0.3 |
| In4.Cu | copper | 15 µm | 390 |
| dielectric 5 | sheet | 0.14 mm | 0.3 |
| In5.Cu | copper | 15 µm | 390 |
| dielectric 6 | sheet | 0.15 mm | 0.3 |
| In6.Cu | copper | 15 µm | 390 |
| dielectric 7 | sheet | 0.14 mm | 0.3 |
| In7.Cu | copper | 15 µm | 390 |
| dielectric 8 | sheet | 0.13 mm | 0.3 |
| In8.Cu | copper | 15 µm | 390 |
| dielectric 9 | sheet | 0.14 mm | 0.3 |
| In9.Cu | copper | 15 µm | 390 |
| dielectric 10 | sheet | 0.13 mm | 0.3 |
| In10.Cu | copper | 15 µm | 390 |
| dielectric 11 | sheet | 0.075 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `7b36741a2d7611da7c21e11dec86b40340847a47c42fbea42f4ac81a7af4c460` |
| Board commit | `3a0bc0a912a8ada45a2f152ba13cd93a3899ccde` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `ba5ad54bb088a596…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal main-board.kicad_pcb` |
| Run at | 2026-12-25 11:21:37 UTC |

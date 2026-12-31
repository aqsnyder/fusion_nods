# Heat: main-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| On the bench at full load, still air at 25 C, no fan | 25 | 3.38 | 147.6 | 122.5 | U7 on F.Cu | no limit set |
| On the bench at full load, small fan, air at 25 C | 25 | 3.38 | 85.9 | 60.9 | U7 on F.Cu | ok |

No heat case has moved since the record of 2026-12-26 01:10 UTC (the board file has changed since).

## On the bench at full load, still air at 25 C, no fan

![On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer](heat1_On_the_bench_at_full_load__still_air_at_25_C__no.png)

*On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.38 W |
| Air | 25 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 147.6 °C, 122.5 K over the air, on F.Cu at (162.0, 99.0) mm, by `U7:8` |
| Heat leaves by | the top face 1.69 W, the bottom face 1.69 W |
| Grid | 0.5 mm, 232356 nodes; on a 1 mm grid the hottest point is at 145.3 °C (-1.9 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 128.5 | 138.2 |
| `U2` | 0.35 | 114.5 | 124.0 |
| `U4` | 0.15 | 104.2 | 106.5 |
| `U6` | 0.2 | 126.9 | 134.7 |
| `U7` | 0.4 | 134.3 | 147.6 |
| `U8` | 0.08 | 129.0 | 131.8 |
| `U9` | 0.08 | 125.9 | 129.0 |
| `U10` | 0.12 | 125.8 | 129.6 |
| `U11` | 0.2 | 126.1 | 134.1 |
| `U12` | 0.1 | 124.8 | 128.8 |
| `U13` | 0.1 | 125.3 | 127.5 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 147.6 |
| `U1` | 138.2 |
| `U6` | 134.7 |
| `U11` | 134.1 |
| `R30` | 132.6 |
| `U8` | 131.8 |
| `C33` | 131.2 |
| `R32` | 129.9 |
| `R31` | 129.7 |
| `U10` | 129.6 |

## On the bench at full load, small fan, air at 25 C

![On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer](heat2_On_the_bench_at_full_load__small_fan__air_at_25_.png)

*On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.38 W |
| Air | 25 °C; the top face loses 25 W/(m² K) to it and the bottom face 25 |
| Hottest copper | 85.9 °C, 60.9 K over the air, on F.Cu at (162.0, 99.0) mm, by `U7:8` |
| Heat leaves by | the top face 1.7 W, the bottom face 1.68 W |
| Grid | 0.5 mm, 232356 nodes; on a 1 mm grid the hottest point is at 84.0 °C (-3.1 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 68.6 | 77.0 |
| `U2` | 0.35 | 57.8 | 66.1 |
| `U4` | 0.15 | 49.9 | 51.6 |
| `U6` | 0.2 | 64.8 | 72.6 |
| `U7` | 0.4 | 72.7 | 85.9 |
| `U8` | 0.08 | 67.4 | 70.2 |
| `U9` | 0.08 | 64.1 | 67.1 |
| `U10` | 0.12 | 63.8 | 67.5 |
| `U11` | 0.2 | 64.0 | 72.0 |
| `U12` | 0.1 | 62.8 | 66.7 |
| `U13` | 0.1 | 63.4 | 65.5 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 85.9 |
| `U1` | 77.0 |
| `U6` | 72.6 |
| `U11` | 72.0 |
| `R30` | 70.8 |
| `U8` | 70.2 |
| `C33` | 69.4 |
| `C137` | 68.7 |
| `C109` | 68.6 |
| `R32` | 68.5 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.0964 mm | 0.3 |
| In1.Cu | copper | 15 µm | 390 |
| dielectric 2 | sheet | 0.15 mm | 0.3 |
| In2.Cu | copper | 15 µm | 390 |
| dielectric 3 | sheet | 0.1118 mm | 0.3 |
| In3.Cu | copper | 15 µm | 390 |
| dielectric 4 | sheet | 0.15 mm | 0.3 |
| In4.Cu | copper | 15 µm | 390 |
| dielectric 5 | sheet | 0.1118 mm | 0.3 |
| In5.Cu | copper | 15 µm | 390 |
| dielectric 6 | sheet | 0.15 mm | 0.3 |
| In6.Cu | copper | 15 µm | 390 |
| dielectric 7 | sheet | 0.1118 mm | 0.3 |
| In7.Cu | copper | 15 µm | 390 |
| dielectric 8 | sheet | 0.15 mm | 0.3 |
| In8.Cu | copper | 15 µm | 390 |
| dielectric 9 | sheet | 0.1118 mm | 0.3 |
| In9.Cu | copper | 15 µm | 390 |
| dielectric 10 | sheet | 0.15 mm | 0.3 |
| In10.Cu | copper | 15 µm | 390 |
| dielectric 11 | sheet | 0.0964 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `689a39af781d344b9aa7d782700cb8f6f6d5fa51aed79119760f4286bf5955c4` |
| Board commit | `a67b08b26c3e2c4bb881518a96707a6b88e3a240`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `4a62d9acc4f73306…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal main-board.kicad_pcb` |
| Run at | 2026-12-26 01:41:24 UTC |

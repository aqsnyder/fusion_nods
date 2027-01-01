# Heat: main-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| On the bench at full load, still air at 25 C, no fan | 25 | 3.38 | 147.0 | 122.0 | U7 on F.Cu | no limit set |
| On the bench at full load, small fan, air at 25 C | 25 | 3.38 | 85.5 | 60.5 | U7 on F.Cu | ok |

No heat case has moved since the record of 2027-01-01 00:57 UTC (the board file has changed since).

## On the bench at full load, still air at 25 C, no fan

![On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer](heat1_On_the_bench_at_full_load__still_air_at_25_C__no.png)

*On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.38 W |
| Air | 25 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 147.0 °C, 122.0 K over the air, on F.Cu at (162.0, 99.0) mm, by `U7:8` |
| Heat leaves by | the top face 1.69 W, the bottom face 1.69 W |
| Grid | 0.5 mm, 229951 nodes; on a 1 mm grid the hottest point is at 144.8 °C (-1.8 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 128.3 | 137.5 |
| `U2` | 0.35 | 114.8 | 124.4 |
| `U4` | 0.15 | 104.3 | 106.5 |
| `U6` | 0.2 | 126.8 | 134.6 |
| `U7` | 0.4 | 133.8 | 147.0 |
| `U8` | 0.08 | 128.7 | 131.5 |
| `U9` | 0.08 | 125.8 | 128.8 |
| `U10` | 0.12 | 125.7 | 129.5 |
| `U11` | 0.2 | 126.0 | 134.0 |
| `U12` | 0.1 | 124.8 | 128.7 |
| `U13` | 0.1 | 125.2 | 127.4 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 147.0 |
| `U1` | 137.5 |
| `U6` | 134.6 |
| `U11` | 133.9 |
| `R30` | 132.3 |
| `U8` | 131.5 |
| `C33` | 130.9 |
| `U10` | 129.5 |
| `R32` | 129.5 |
| `C155` | 129.2 |

## On the bench at full load, small fan, air at 25 C

![On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer](heat2_On_the_bench_at_full_load__small_fan__air_at_25_.png)

*On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.38 W |
| Air | 25 °C; the top face loses 25 W/(m² K) to it and the bottom face 25 |
| Hottest copper | 85.5 °C, 60.5 K over the air, on F.Cu at (162.0, 99.0) mm, by `U7:8` |
| Heat leaves by | the top face 1.7 W, the bottom face 1.68 W |
| Grid | 0.5 mm, 229951 nodes; on a 1 mm grid the hottest point is at 83.7 °C (-3.1 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 68.3 | 76.5 |
| `U2` | 0.35 | 57.9 | 66.4 |
| `U4` | 0.15 | 49.9 | 51.5 |
| `U6` | 0.2 | 64.8 | 72.6 |
| `U7` | 0.4 | 72.4 | 85.5 |
| `U8` | 0.08 | 67.3 | 70.1 |
| `U9` | 0.08 | 64.1 | 67.1 |
| `U10` | 0.12 | 63.8 | 67.6 |
| `U11` | 0.2 | 64.0 | 72.0 |
| `U12` | 0.1 | 62.9 | 66.8 |
| `U13` | 0.1 | 63.4 | 65.5 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 85.5 |
| `U1` | 76.5 |
| `U6` | 72.6 |
| `U11` | 72.0 |
| `R30` | 70.7 |
| `U8` | 70.1 |
| `C33` | 69.3 |
| `C155` | 68.5 |
| `C117` | 68.4 |
| `C100` | 68.2 |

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
| Board checksum (SHA-256) | `b43b932c499e6ad36c70a2535b677a7434f112b863601b85a3309d4d6809ee1e` |
| Board commit | `be943231b4faf62913240e1826bc97f659f95318`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `57468cdb215c95ef…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all main-board.kicad_pcb` |
| Run at | 2027-01-01 01:18:44 UTC |

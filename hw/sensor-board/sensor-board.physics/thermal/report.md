# Heat: sensor-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Highest currents, air at 40 C on both sides, no contact with the camera cell | 40 | 1.04 | 167.6 | 127.6 | U4 on B.Cu | no limit set |
| Highest currents, board clamped to the camera cell at 45 C | 45 | 1.04 | 59.2 | 14.2 | U4 on B.Cu | ok |

Since the record of 2026-12-25 20:39 UTC (the board file has changed since):

- Highest currents, air at 40 C on both sides, no contact with the camera cell: hottest 167.6 °C, was 170.4
- Highest currents, board clamped to the camera cell at 45 C: hottest 59.2 °C, was 62.6

## Highest currents, air at 40 C on both sides, no contact with the camera cell

![Highest currents, air at 40 C on both sides, no contact with the camera cell: the temperature of the copper, layer by layer](heat1_Highest_currents__air_at_40_C_on_both_sides__no_.png)

*Highest currents, air at 40 C on both sides, no contact with the camera cell: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.04 W |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 167.6 °C, 127.6 K over the air, on B.Cu at (129.2, 101.2) mm, by `U4:3` |
| Heat leaves by | the top face 0.521 W, the bottom face 0.519 W |
| Grid | 0.4 mm, 41578 nodes; on a 0.8 mm grid the hottest point is at 167.7 °C (+0.1 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.9 | 161.0 | 163.5 |
| `U4` | 0.09 | 166.3 | 167.6 |
| `U2` | 0.04 | 161.7 | 163.4 |
| `L1` | 0.01 | 161.1 | 162.1 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U4` | 167.6 |
| `C69` | 164.3 |
| `U1` | 163.5 |
| `U2` | 163.2 |
| `FB1` | 162.8 |
| `C70` | 162.5 |
| `L1` | 162.1 |
| `C1` | 161.0 |
| `TP4` | 160.9 |
| `C32` | 160.5 |

## Highest currents, board clamped to the camera cell at 45 C

![Highest currents, board clamped to the camera cell at 45 C: the temperature of the copper, layer by layer](heat2_Highest_currents__board_clamped_to_the_camera_ce.png)

*Highest currents, board clamped to the camera cell at 45 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.04 W |
| Air | 45 °C; the top face loses 300 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 59.2 °C, 14.2 K over the air, on B.Cu at (129.2, 100.8) mm, by `U4:4` |
| Heat leaves by | the top face 1.01 W, the bottom face 0.028 W |
| Grid | 0.4 mm, 41578 nodes; on a 0.8 mm grid the hottest point is at 59.6 °C (+2.5 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.9 | 52.3 | 54.2 |
| `U4` | 0.09 | 58.2 | 59.2 |
| `U2` | 0.04 | 54.0 | 55.8 |
| `L1` | 0.01 | 53.3 | 54.5 |

| Part with a limit | At (°C) | Limit (°C) | Measured at |
|---|---|---|---|
| `U1` | 54.2 | 60 | its hottest pad |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U4` | 59.1 |
| `C69` | 56.6 |
| `U2` | 55.6 |
| `FB1` | 55.0 |
| `C70` | 54.5 |
| `L1` | 54.5 |
| `U1` | 54.2 |
| `TP4` | 53.0 |
| `C1` | 52.6 |
| `R15` | 52.5 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.109 mm | 0.3 |
| In1.Cu | copper | 30 µm | 390 |
| dielectric 2 | sheet | 0.3 mm | 0.3 |
| In2.Cu | copper | 30 µm | 390 |
| dielectric 3 | sheet | 0.218 mm | 0.3 |
| In3.Cu | copper | 30 µm | 390 |
| dielectric 4 | sheet | 0.3 mm | 0.3 |
| In4.Cu | copper | 30 µm | 390 |
| dielectric 5 | sheet | 0.109 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `faa1102ec506667716cc7cbb0a5a3c9c26cfe6d1f5a872dee5e3766d834ce8ff` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `7080a243868bef85…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal sensor-board.kicad_pcb` |
| Run at | 2026-12-25 21:03:28 UTC |

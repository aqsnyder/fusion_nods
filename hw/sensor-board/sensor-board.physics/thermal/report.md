# Heat: sensor-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Highest currents, air at 40 C on both sides, no contact with the camera cell | 40 | 1.04 | 168.4 | 128.4 | U4 on B.Cu | no limit set |
| Highest currents, board clamped to the camera cell at 45 C | 45 | 1.04 | 60.9 | 15.9 | U4 on B.Cu | ok |

No heat case has moved since the record of 2026-12-25 05:37 UTC (the board file has changed since).

## Highest currents, air at 40 C on both sides, no contact with the camera cell

![Highest currents, air at 40 C on both sides, no contact with the camera cell: the temperature of the copper, layer by layer](heat1_Highest_currents__air_at_40_C_on_both_sides__no_.png)

*Highest currents, air at 40 C on both sides, no contact with the camera cell: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.04 W |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 168.4 °C, 128.4 K over the air, on B.Cu at (129.2, 100.8) mm, by `U4:4` |
| Heat leaves by | the top face 0.521 W, the bottom face 0.519 W |
| Grid | 0.4 mm, 41444 nodes; on a 0.8 mm grid the hottest point is at 168.2 °C (-0.2 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.9 | 161.3 | 164.8 |
| `U4` | 0.09 | 166.8 | 168.4 |
| `U2` | 0.04 | 162.3 | 164.9 |
| `L1` | 0.01 | 161.8 | 163.5 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U4` | 168.3 |
| `C69` | 165.7 |
| `U1` | 164.8 |
| `U2` | 164.7 |
| `FB1` | 164.0 |
| `L1` | 163.4 |
| `C70` | 163.0 |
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
| Hottest copper | 60.9 °C, 15.9 K over the air, on B.Cu at (129.2, 100.8) mm, by `U4:4` |
| Heat leaves by | the top face 1.01 W, the bottom face 0.0283 W |
| Grid | 0.4 mm, 41444 nodes; on a 0.8 mm grid the hottest point is at 60.6 °C (-1.9 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.9 | 52.6 | 55.1 |
| `U4` | 0.09 | 58.7 | 60.9 |
| `U2` | 0.04 | 54.6 | 57.5 |
| `L1` | 0.01 | 54.1 | 56.1 |

| Part with a limit | At (°C) | Limit (°C) | Measured at |
|---|---|---|---|
| `U1` | 55.1 | 60 | its hottest pad |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U4` | 60.8 |
| `C69` | 58.2 |
| `U2` | 57.3 |
| `FB1` | 56.4 |
| `L1` | 56.0 |
| `U1` | 55.1 |
| `C70` | 55.0 |
| `R15` | 53.1 |
| `TP4` | 53.0 |
| `C1` | 52.7 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.18 mm | 0.3 |
| In1.Cu | copper | 35 µm | 390 |
| dielectric 2 | sheet | 0.2 mm | 0.3 |
| In2.Cu | copper | 35 µm | 390 |
| dielectric 3 | sheet | 0.23 mm | 0.3 |
| In3.Cu | copper | 35 µm | 390 |
| dielectric 4 | sheet | 0.2 mm | 0.3 |
| In4.Cu | copper | 35 µm | 390 |
| dielectric 5 | sheet | 0.18 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `54cd6822a97129a3f68a062fbf09d06547109c5ec2305d5639ba3bd5c547395f` |
| Board commit | `12c74c7ae2c99db3e5b232e314e78cd6b6c4a2a2`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `6104a41b1046ebd7…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal sensor-board.kicad_pcb` |
| Run at | 2026-12-25 06:16:03 UTC |

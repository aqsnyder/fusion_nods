# Heat: camera-flex

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Camera at 0.3 A, air in the housing at 60 C | 60 | 0.00284 | 61.0 | 1.0 | J2 on F.Cu | ok |

No heat case has moved since the record of 2026-12-22 13:25 UTC (the board file has changed since).

## Camera at 0.3 A, air in the housing at 60 C

![Camera at 0.3 A, air in the housing at 60 C: the temperature of the copper, layer by layer](heat1_Camera_at_0_3_A__air_in_the_housing_at_60_C.png)

*Camera at 0.3 A, air in the housing at 60 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.00284 W: 0 W from the parts and 2.84 mW made in the rails' copper |
| Air | 60 °C; the top face loses 5 W/(m² K) to it and the bottom face 5 |
| Hottest copper | 61.0 °C, 1.0 K over the air, on F.Cu at (137.0, 114.5) mm, by `J2:10` |
| Heat leaves by | the top face 0.00142 W, the bottom face 0.00142 W |
| Grid | 0.25 mm, 15029 nodes; on a 0.5 mm grid the hottest point is at 61.0 °C (-0.2 % of the rise) |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VCAM: board A to board B, 3.8 V | 0.3 | 2.5 |
| GND: board B's return | 0.3 | 0.4 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `J2` | 61.0 |
| `J1` | 61.0 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 18 µm | 390 |
| dielectric 1 | sheet | 0.065 mm | 0.3 |
| B.Cu | copper | 18 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `camera-flex.kicad_pcb` |
| Board checksum (SHA-256) | `99f4d49c1281ee661aa3caa96adb415bab62b99fe5edf8fa89fb0fb4d62b4bf7` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `camera-flex.physics.toml` (SHA-256 `4e5337bda7766c89…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal camera-flex.kicad_pcb` |
| Run at | 2026-12-25 20:42:10 UTC |

# Heat: thermal-flex

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Core at 0.7 A, air in the housing at 60 C | 60 | 0.021 | 64.3 | 4.3 | J2 on F.Cu | ok |

No heat case has moved since the record of 2026-12-22 13:54 UTC (the board file has changed since).

## Core at 0.7 A, air in the housing at 60 C

![Core at 0.7 A, air in the housing at 60 C: the temperature of the copper, layer by layer](heat1_Core_at_0_7_A__air_in_the_housing_at_60_C.png)

*Core at 0.7 A, air in the housing at 60 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.021 W: 0 W from the parts and 21 mW made in the rails' copper |
| Air | 60 °C; the top face loses 5 W/(m² K) to it and the bottom face 5 |
| Hottest copper | 64.3 °C, 4.3 K over the air, on F.Cu at (136.0, 135.8) mm, by `J2:6` |
| Heat leaves by | the top face 0.0105 W, the bottom face 0.0105 W |
| Grid | 0.25 mm, 27202 nodes; on a 0.5 mm grid the hottest point is at 64.3 °C (-0.5 % of the rise) |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +3V3_CORE: the tail's five contacts to the core's four pins | 0.7 | 16.2 |
| GND: the core's return to the tail | 0.7 | 4.8 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `J2` | 64.3 |
| `C2` | 64.2 |
| `C1` | 64.2 |
| `C3` | 64.2 |
| `J1` | 64.0 |
| `R3` | 63.5 |
| `R4` | 63.4 |
| `R1` | 63.3 |
| `R2` | 63.3 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 18 µm | 390 |
| dielectric 1 | sheet | 0.05 mm | 0.3 |
| B.Cu | copper | 18 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `e4db77fc22f91ad718cbe19b9f2f7fd46c9feb6182ad1c4daa56441dcf1ce2f2` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `96727b7c49a721c0…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all thermal-flex.kicad_pcb` |
| Run at | 2026-12-23 09:40:24 UTC |

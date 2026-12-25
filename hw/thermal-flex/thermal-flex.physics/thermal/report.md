# Heat: thermal-flex

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| As if the shutter never stood still, air in the housing at 60 C | 60 | 0.0454 | 69.4 | 9.4 | J2 on F.Cu | ok |

No heat case has moved since the record of 2026-12-25 20:44 UTC (the board file has changed since).

## As if the shutter never stood still, air in the housing at 60 C

![As if the shutter never stood still, air in the housing at 60 C: the temperature of the copper, layer by layer](heat1_As_if_the_shutter_never_stood_still__air_in_the_.png)

*As if the shutter never stood still, air in the housing at 60 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.0454 W: 0 W from the parts and 45.4 mW made in the rails' copper |
| Air | 60 °C; the top face loses 5 W/(m² K) to it and the bottom face 5 |
| Hottest copper | 69.4 °C, 9.4 K over the air, on F.Cu at (136.0, 135.8) mm, by `J2:6` |
| Heat leaves by | the top face 0.0227 W, the bottom face 0.0227 W |
| Grid | 0.25 mm, 27190 nodes; on a 0.5 mm grid the hottest point is at 69.4 °C (-0.5 % of the rise) |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +3V3_CORE: the tail's five contacts to the core's four pins | 1.03 | 35.0 |
| GND: the core's return to the tail | 1.03 | 10.5 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `J2` | 69.4 |
| `C2` | 69.3 |
| `C1` | 69.2 |
| `C3` | 69.2 |
| `J1` | 68.8 |
| `R3` | 67.6 |
| `R4` | 67.4 |
| `R1` | 67.2 |
| `R2` | 67.1 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 18 µm | 390 |
| dielectric 1 | sheet | 0.065 mm | 0.3 |
| B.Cu | copper | 18 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `bf08ac805e6e00170f99fba1dcd7a0750d1bce4bc9e4326fe95f80aca67e0c27` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `dcde88d508273e72…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal thermal-flex.kicad_pcb` |
| Run at | 2026-12-25 20:52:54 UTC |

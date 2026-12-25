# Heat: thermal-flex

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| As if the shutter never stood still, air in the housing at 60 C | 60 | 0.0454 | 69.4 | 9.4 | J2 on F.Cu | ok |

Since the record of 2026-12-23 09:40 UTC (same board file):

- As if the shutter never stood still, air in the housing at 60 C: new, not in that record
- Core at 0.7 A, air in the housing at 60 C: in that record, not in the sidecar file now

## As if the shutter never stood still, air in the housing at 60 C

![As if the shutter never stood still, air in the housing at 60 C: the temperature of the copper, layer by layer](heat1_As_if_the_shutter_never_stood_still__air_in_the_.png)

*As if the shutter never stood still, air in the housing at 60 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.0454 W: 0 W from the parts and 45.4 mW made in the rails' copper |
| Air | 60 °C; the top face loses 5 W/(m² K) to it and the bottom face 5 |
| Hottest copper | 69.4 °C, 9.4 K over the air, on F.Cu at (136.0, 135.8) mm, by `J2:6` |
| Heat leaves by | the top face 0.0227 W, the bottom face 0.0227 W |
| Grid | 0.25 mm, 27202 nodes; on a 0.5 mm grid the hottest point is at 69.3 °C (-0.5 % of the rise) |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| +3V3_CORE: the tail's five contacts to the core's four pins | 1.03 | 35.0 |
| GND: the core's return to the tail | 1.03 | 10.5 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `J2` | 69.4 |
| `C2` | 69.2 |
| `C1` | 69.2 |
| `C3` | 69.2 |
| `J1` | 68.7 |
| `R3` | 67.6 |
| `R4` | 67.4 |
| `R1` | 67.2 |
| `R2` | 67.1 |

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
| Board commit | `d576b3b66d1743f7a9d3354de950ac79ccbf0e2e` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `3479b2cbd666ddc7…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal thermal-flex.kicad_pcb` |
| Run at | 2026-12-25 00:35:16 UTC |

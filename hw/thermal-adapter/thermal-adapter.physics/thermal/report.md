# Heat: thermal-adapter

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Core at 0.7 A, on the bench at 30 C | 30 | 0.421 | 79.5 | 49.5 | U1 on F.Cu | ok |

No heat case has moved since the record of 2026-12-24 08:45 UTC (same board file).

## Core at 0.7 A, on the bench at 30 C

![Core at 0.7 A, on the bench at 30 C: the temperature of the copper, layer by layer](heat1_Core_at_0_7_A__on_the_bench_at_30_C.png)

*Core at 0.7 A, on the bench at 30 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.421 W: 0.38 W from the parts and 41.4 mW made in the rails' copper |
| Air | 30 °C; the top face loses 10 W/(m² K) to it and the bottom face 10 |
| Hottest copper | 79.5 °C, 49.5 K over the air, on F.Cu at (165.0, 101.5) mm, by `U1:2` |
| Heat leaves by | the top face 0.213 W, the bottom face 0.209 W |
| Grid | 0.5 mm, 68190 nodes; on a 1 mm grid the hottest point is at 79.8 °C (+0.6 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.25 | 67.4 | 79.5 |
| `L1` | 0.03 | 55.0 | 66.0 |
| `U4` | 0.02 | 42.5 | 43.0 |
| `U2` | 0.03 | 44.5 | 45.7 |
| `U3` | 0.05 | 44.9 | 47.7 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBUS: USB-C to the source jumper | 0.55 | 1.4 |
| +5V_HOST: Efinix's card to the source jumper | 0.55 | 24.1 |
| 5 V in: source jumper to the eFuse | 0.55 | 3.4 |
| +5V: eFuse to the buck | 0.55 | 2.4 |
| +3V3: inductor to the core switch | 0.75 | 4.0 |
| +3V3_CORE: core switch to the current jumper and the 1.8 V regulator | 0.73 | 0.2 |
| Current jumper to the ferrite bead | 0.7 | 0.6 |
| +3V3_BOSON: ferrite bead to the core's four supply pins | 0.7 | 3.9 |
| GND: the core's return to the buck | 0.7 | 1.4 |
| +1V8: regulator to the buffers | 0.03 | 0.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 78.4 |
| `L1` | 64.8 |
| `R8` | 54.2 |
| `R7` | 53.8 |
| `C6` | 52.2 |
| `C4` | 50.6 |
| `U3` | 47.7 |
| `C5` | 46.9 |
| `U2` | 45.7 |
| `C10` | 45.2 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.2 mm | 0.3 |
| In1.Cu | copper | 35 µm | 390 |
| dielectric 2 | sheet | 1.065 mm | 0.3 |
| In2.Cu | copper | 35 µm | 390 |
| dielectric 3 | sheet | 0.2 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `3caad65e28541946527f38db7ec88b0cbd6156e67f5522eb8931dd3451374a9b` |
| Board commit | `b60011d9838ddaa9ac24fe09452dec0a3391048a`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `ac09dbbb631a53fc…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all thermal-adapter.kicad_pcb` |
| Run at | 2026-12-24 08:55:16 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

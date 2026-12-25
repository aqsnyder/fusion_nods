# Heat: thermal-adapter

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Core at 0.7 A, on the bench at 30 C | 30 | 0.467 | 80.7 | 50.7 | U1 on F.Cu | ok |

Since the record of 2026-12-25 00:32 UTC (same board file):

- Core at 0.7 A, on the bench at 30 C: new, not in that record
- Core at 1.03 A all the time, on the bench at 30 C: in that record, not in the sidecar file now

## Core at 0.7 A, on the bench at 30 C

![Core at 0.7 A, on the bench at 30 C: the temperature of the copper, layer by layer](heat1_Core_at_0_7_A__on_the_bench_at_30_C.png)

*Core at 0.7 A, on the bench at 30 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.467 W: 0.38 W from the parts and 87.4 mW made in the rails' copper |
| Air | 30 °C; the top face loses 10 W/(m² K) to it and the bottom face 10 |
| Hottest copper | 80.7 °C, 50.7 K over the air, on F.Cu at (165.0, 101.5) mm, by `U1:2` |
| Heat leaves by | the top face 0.235 W, the bottom face 0.232 W |
| Grid | 0.5 mm, 67510 nodes; on a 1 mm grid the hottest point is at 81.0 °C (+0.6 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.25 | 68.5 | 80.7 |
| `L1` | 0.03 | 56.1 | 67.1 |
| `U4` | 0.02 | 43.5 | 44.0 |
| `U2` | 0.03 | 45.6 | 46.8 |
| `U3` | 0.05 | 45.9 | 48.8 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBUS: USB-C to the source jumper | 0.8 | 3.0 |
| +5V_HOST: Efinix's card to the source jumper | 0.8 | 51.0 |
| 5 V in: source jumper to the eFuse | 0.8 | 7.2 |
| +5V: eFuse to the buck | 0.8 | 5.2 |
| +3V3: inductor to the core switch | 1.06 | 7.9 |
| +3V3_CORE: core switch to the current jumper and the 1.8 V regulator | 1.06 | 0.4 |
| Current jumper to the ferrite bead | 1.03 | 1.4 |
| +3V3_BOSON: ferrite bead to the core's four supply pins | 1.03 | 8.4 |
| GND: the core's return to the buck | 1.03 | 3.0 |
| +1V8: regulator to the buffers | 0.03 | 0.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 79.5 |
| `L1` | 65.9 |
| `R8` | 55.2 |
| `R7` | 54.9 |
| `C6` | 53.2 |
| `C4` | 51.8 |
| `U3` | 48.8 |
| `C5` | 48.0 |
| `U2` | 46.7 |
| `C10` | 46.3 |

- the rails were solved with their copper at 60 °C; where it is at the 81 °C found here, copper has 7 % more resistance and makes that much more heat. Set temp_C for the rails and run again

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
| Board checksum (SHA-256) | `d7bce53b5c43bfd7a6f7be6ca54745b021ac3ba2976a60381489ff987eda954e` |
| Board commit | `d576b3b66d1743f7a9d3354de950ac79ccbf0e2e`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `96888095346a7d3d…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal thermal-adapter.kicad_pcb` |
| Run at | 2026-12-25 00:34:35 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

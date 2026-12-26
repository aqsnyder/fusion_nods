# Heat: thermal-adapter

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Core at 0.7 A, on the bench at 30 C | 30 | 0.478 | 85.4 | 55.4 | U1 on F.Cu | ok |

No heat case has moved since the record of 2026-12-25 20:52 UTC (the board file has changed since).

## Core at 0.7 A, on the bench at 30 C

![Core at 0.7 A, on the bench at 30 C: the temperature of the copper, layer by layer](heat1_Core_at_0_7_A__on_the_bench_at_30_C.png)

*Core at 0.7 A, on the bench at 30 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.478 W: 0.38 W from the parts and 98.2 mW made in the rails' copper |
| Air | 30 °C; the top face loses 10 W/(m² K) to it and the bottom face 10 |
| Hottest copper | 85.4 °C, 55.4 K over the air, on F.Cu at (165.0, 101.5) mm, by `U1:2` |
| Heat leaves by | the top face 0.241 W, the bottom face 0.238 W |
| Grid | 0.5 mm, 68992 nodes; on a 1 mm grid the hottest point is at 85.8 °C (+0.7 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.25 | 73.2 | 85.4 |
| `L1` | 0.03 | 60.4 | 72.6 |
| `U4` | 0.02 | 44.8 | 45.3 |
| `U2` | 0.03 | 48.0 | 49.5 |
| `U3` | 0.05 | 47.9 | 50.8 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBUS: USB-C to the source jumper | 0.8 | 3.0 |
| +5V_HOST: Efinix's card to the source jumper | 0.8 | 54.4 |
| 5 V in: source jumper to the eFuse | 0.8 | 7.2 |
| +5V: eFuse to the buck | 0.8 | 6.4 |
| +3V3: inductor to the core switch | 1.06 | 9.1 |
| +3V3_CORE: core switch to the current jumper and the 1.8 V regulator | 1.06 | 0.4 |
| Current jumper to the ferrite bead | 1.03 | 1.4 |
| +3V3_BOSON: ferrite bead to the core's four supply pins | 1.03 | 12.7 |
| GND: the core's return to the buck | 1.03 | 3.6 |
| +1V8: regulator to the buffers | 0.03 | 0.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 84.3 |
| `L1` | 71.3 |
| `R8` | 59.6 |
| `R7` | 59.2 |
| `C6` | 57.5 |
| `C4` | 55.7 |
| `C5` | 51.7 |
| `U3` | 50.8 |
| `C7` | 49.7 |
| `U2` | 49.5 |

- the rails were solved with their copper at 60 °C; where it is at the 85 °C found here, copper has 9 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.2104 mm | 0.3 |
| In1.Cu | copper | 15 µm | 390 |
| dielectric 2 | sheet | 1.065 mm | 0.3 |
| In2.Cu | copper | 15 µm | 390 |
| dielectric 3 | sheet | 0.2104 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `19f4d0aa413e43b40f2b97db575b83d298ab5f815fcf92bfc387b8556faf4258` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `2e0a97f0683c897a…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all thermal-adapter.kicad_pcb` |
| Run at | 2026-12-26 08:44:22 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

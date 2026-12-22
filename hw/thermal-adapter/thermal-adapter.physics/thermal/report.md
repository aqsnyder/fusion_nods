# Heat: thermal-adapter

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Core at 0.7 A, on the bench at 30 C | 30 | 0.397 | 79.0 | 49.0 | U1 on F.Cu | ok |

No heat case has moved since the record of 2026-12-22 13:26 UTC (the board file has changed since).

## Core at 0.7 A, on the bench at 30 C

![Core at 0.7 A, on the bench at 30 C: the temperature of the copper, layer by layer](heat1_Core_at_0_7_A__on_the_bench_at_30_C.png)

*Core at 0.7 A, on the bench at 30 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.397 W: 0.38 W from the parts and 17.3 mW made in the rails' copper |
| Air | 30 °C; the top face loses 10 W/(m² K) to it and the bottom face 10 |
| Hottest copper | 79.0 °C, 49.0 K over the air, on F.Cu at (165.0, 101.5) mm, by `U1:2` |
| Heat leaves by | the top face 0.201 W, the bottom face 0.197 W |
| Grid | 0.5 mm, 68271 nodes; on a 1 mm grid the hottest point is at 79.3 °C (+0.6 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.25 | 66.9 | 79.0 |
| `L1` | 0.03 | 54.6 | 65.6 |
| `U4` | 0.02 | 42.0 | 42.5 |
| `U2` | 0.03 | 44.0 | 45.2 |
| `U3` | 0.05 | 44.4 | 47.2 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBUS: USB-C to the source jumper | 0.55 | 1.4 |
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
| `U1` | 77.9 |
| `L1` | 64.3 |
| `R8` | 53.7 |
| `R7` | 53.3 |
| `C6` | 51.7 |
| `C4` | 50.1 |
| `U3` | 47.2 |
| `C5` | 46.4 |
| `U2` | 45.2 |
| `C10` | 44.8 |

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
| Board checksum (SHA-256) | `25aa960e99c1de9457b13944d3d1c47c011392e40c13323d1cb3e97435642b1b` |
| Board commit | `f8e07bdc6eec52fa72d931ff86b1bbf83bf552b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `5ad07e2a00ff4ae4…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal thermal-adapter.kicad_pcb` |
| Run at | 2026-12-22 13:54:49 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

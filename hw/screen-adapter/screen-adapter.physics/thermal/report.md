# Heat: screen-adapter

**✓ The heat case is within its limits**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| White picture without end, on the bench at 30 C | 30 | 0.0867 | 38.0 | 8.0 | U2 on F.Cu | ok |

Since the record of 2026-12-25 06:16 UTC (the board file has changed since):

- White picture without end, on the bench at 30 C: hottest 38.0 °C, was 38.1

## White picture without end, on the bench at 30 C

![White picture without end, on the bench at 30 C: the temperature of the copper, layer by layer](heat1_White_picture_without_end__on_the_bench_at_30_C.png)

*White picture without end, on the bench at 30 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 0.0867 W: 0.075 W from the parts and 11.6 mW made in the rails' copper |
| Air | 30 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 38.0 °C, 8.0 K over the air, on F.Cu at (149.0, 98.5) mm, by `U2:4` |
| Heat leaves by | the top face 0.0436 W, the bottom face 0.0431 W |
| Grid | 0.5 mm, 29561 nodes; on a 1 mm grid the hottest point is at 37.9 °C (-0.4 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.035 | 36.8 | 37.5 |
| `U2` | 0.03 | 37.2 | 38.0 |
| `D1` | 0.01 | 37.2 | 37.3 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VEXT: header of the bench supply to the source jumper | 0.6 | 1.0 |
| +5V_KIT: the kit's pin 3 to the source jumper | 0.6 | 7.5 |
| VIN: source jumper to the electronic fuse | 0.6 | 1.5 |
| VPOD: electronic fuse to the cable's three contacts | 0.6 | 1.5 |
| GND: the cable's shell back to the bench supply | 0.6 | 0.1 |
| +3V3: the kit's pin 1 to the 1.8 V regulator | 0.02 | 0.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U2` | 38.0 |
| `U1` | 37.4 |
| `D1` | 37.3 |
| `R1` | 37.0 |
| `R5` | 36.8 |
| `C3` | 36.5 |
| `R2` | 36.4 |
| `C1` | 36.3 |
| `C2` | 36.2 |
| `JP3` | 36.2 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.0994 mm | 0.3 |
| In1.Cu | copper | 15 µm | 390 |
| dielectric 2 | sheet | 1.265 mm | 0.3 |
| In2.Cu | copper | 15 µm | 390 |
| dielectric 3 | sheet | 0.0994 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `screen-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `1602d2e9994047e3dc0585c7a9b1674a08c5d33f2b04af9a655504d6ad0be9e9` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `screen-adapter.physics.toml` (SHA-256 `ae78d138ea3c23b1…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal screen-adapter.kicad_pcb` |
| Run at | 2026-12-25 20:41:35 UTC |

## Reader notes

- not read: 1 copper shapes drawn inside footprints

# Heat: ui-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Both channels without a pause, still air at 40 C, no pad | 40 | 1.04 | 190.4 | 150.4 | U1 on B.Cu | no limit set |
| Both channels without a pause, soft pad to the housing at 45 C | 45 | 1.04 | 70.8 | 25.8 | U1 on B.Cu | ok |

Since the record of 2026-12-25 09:04 UTC (the board file has changed since):

- Both channels without a pause, still air at 40 C, no pad: hottest 190.4 °C, was 184.3

## Both channels without a pause, still air at 40 C, no pad

![Both channels without a pause, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_Both_channels_without_a_pause__still_air_at_40_C.png)

*Both channels without a pause, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.04 W: 1.01 W from the parts and 33.8 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 190.4 °C, 150.4 K over the air, on B.Cu at (141.8, 93.0) mm, by `U1:2` |
| Heat leaves by | the top face 0.519 W, the bottom face 0.525 W |
| Grid | 0.25 mm, 60372 nodes; on a 0.5 mm grid the hottest point is at 187.0 °C (-2.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.36 | 180.6 | 190.4 |
| `U2` | 0.19 | 167.8 | 173.9 |
| `L1` | 0.13 | 172.9 | 176.6 |
| `L2` | 0.13 | 173.3 | 173.6 |
| `R25` | 0.1 | 173.4 | 175.3 |
| `R35` | 0.1 | 164.8 | 169.6 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBAT_IN: J1 to the fuse | 1.08 | 2.9 |
| +BATT: fuse to both drivers | 1.08 | 6.3 |
| Spot LED anode: L2 to J2 | 0.94 | 13.4 |
| Flood LED anode: L1 to J2 | 0.94 | 11.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 190.3 |
| `C25` | 178.0 |
| `L1` | 175.3 |
| `R25` | 174.3 |
| `U2` | 173.8 |
| `L2` | 173.4 |
| `C35` | 171.8 |
| `C24` | 171.0 |
| `C36` | 170.7 |
| `C23` | 169.8 |

- the rails were solved with their copper at 25 °C; where it is at the 190 °C found here, copper has 64 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Both channels without a pause, soft pad to the housing at 45 C

![Both channels without a pause, soft pad to the housing at 45 C: the temperature of the copper, layer by layer](heat2_Both_channels_without_a_pause__soft_pad_to_the_h.png)

*Both channels without a pause, soft pad to the housing at 45 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.04 W: 1.01 W from the parts and 33.8 mW made in the rails' copper |
| Air | 45 °C; the top face loses 8 W/(m² K) to it and the bottom face 600 |
| Hottest copper | 70.8 °C, 25.8 K over the air, on B.Cu at (141.8, 93.0) mm, by `U1:2` |
| Heat leaves by | the top face 0.0141 W, the bottom face 1.03 W |
| Grid | 0.25 mm, 60372 nodes; on a 0.5 mm grid the hottest point is at 68.2 °C (-10.1 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.36 | 63.4 | 70.8 |
| `U2` | 0.19 | 55.7 | 58.7 |
| `L1` | 0.13 | 57.0 | 59.7 |
| `L2` | 0.13 | 56.8 | 57.5 |
| `R25` | 0.1 | 58.8 | 60.0 |
| `R35` | 0.1 | 54.8 | 57.4 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBAT_IN: J1 to the fuse | 1.08 | 2.9 |
| +BATT: fuse to both drivers | 1.08 | 6.3 |
| Spot LED anode: L2 to J2 | 0.94 | 13.4 |
| Flood LED anode: L1 to J2 | 0.94 | 11.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 70.8 |
| `C25` | 60.6 |
| `R25` | 59.4 |
| `L1` | 58.7 |
| `U2` | 58.5 |
| `L2` | 57.4 |
| `R35` | 57.1 |
| `C35` | 56.0 |
| `C24` | 55.4 |
| `C23` | 54.3 |

- the hottest point's rise moves 10 % between a 0.5 mm and a 0.25 mm grid, so this grid has not settled it. Set mesh = 0.125
- the rails were solved with their copper at 25 °C; where it is at the 71 °C found here, copper has 18 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.0994 mm | 0.3 |
| In1.Cu | copper | 15 µm | 390 |
| dielectric 2 | sheet | 0.7 mm | 0.3 |
| In2.Cu | copper | 15 µm | 390 |
| dielectric 3 | sheet | 0.0994 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `ui-board.kicad_pcb` |
| Board checksum (SHA-256) | `4c013ebf247c86ad27b519287f2b03afb2fefdbbe573f541a5d9c995100aa27c` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `0131e94514bb77ae…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal ui-board.kicad_pcb` |
| Run at | 2026-12-25 20:41:55 UTC |

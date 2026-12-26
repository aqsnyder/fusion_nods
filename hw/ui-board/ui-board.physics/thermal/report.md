# Heat: ui-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Both channels without a pause, still air at 40 C, no pad | 40 | 1.05 | 188.2 | 148.2 | U1 on B.Cu | no limit set |
| Both channels without a pause, soft pad to the housing at 45 C | 45 | 1.05 | 68.9 | 23.9 | U1 on B.Cu | ok |

Since the record of 2026-12-26 09:29 UTC (the board file has changed since):

- Both channels without a pause, soft pad to the housing at 45 C: hottest 68.9 °C, was 70.8

## Both channels without a pause, still air at 40 C, no pad

![Both channels without a pause, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_Both_channels_without_a_pause__still_air_at_40_C.png)

*Both channels without a pause, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.05 W: 1.01 W from the parts and 36 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 188.2 °C, 148.2 K over the air, on B.Cu at (141.5, 93.0) mm, by `U1:2` |
| Heat leaves by | the top face 0.52 W, the bottom face 0.526 W |
| Grid | 0.25 mm, 60345 nodes; on a 0.5 mm grid the hottest point is at 186.3 °C (-1.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.36 | 180.7 | 188.2 |
| `U2` | 0.19 | 168.2 | 173.3 |
| `L1` | 0.13 | 173.7 | 177.5 |
| `L2` | 0.13 | 173.1 | 173.6 |
| `R25` | 0.1 | 174.0 | 176.1 |
| `R35` | 0.1 | 165.0 | 169.3 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBAT_IN: J1 to the fuse | 1.08 | 2.9 |
| +BATT: fuse to both drivers | 1.08 | 8.6 |
| Spot LED anode: L2 to J2 | 0.94 | 13.4 |
| Flood LED anode: L1 to J2 | 0.94 | 11.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 188.1 |
| `C25` | 178.9 |
| `L1` | 176.2 |
| `R25` | 175.1 |
| `L2` | 173.2 |
| `U2` | 173.2 |
| `C35` | 171.4 |
| `C24` | 171.3 |
| `C36` | 170.6 |
| `C23` | 170.2 |

- the rails were solved with their copper at 25 °C; where it is at the 188 °C found here, copper has 63 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Both channels without a pause, soft pad to the housing at 45 C

![Both channels without a pause, soft pad to the housing at 45 C: the temperature of the copper, layer by layer](heat2_Both_channels_without_a_pause__soft_pad_to_the_h.png)

*Both channels without a pause, soft pad to the housing at 45 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.05 W: 1.01 W from the parts and 36 mW made in the rails' copper |
| Air | 45 °C; the top face loses 8 W/(m² K) to it and the bottom face 600 |
| Hottest copper | 68.9 °C, 23.9 K over the air, on B.Cu at (141.5, 93.0) mm, by `U1:2` |
| Heat leaves by | the top face 0.0141 W, the bottom face 1.03 W |
| Grid | 0.25 mm, 60345 nodes; on a 0.5 mm grid the hottest point is at 67.4 °C (-6.0 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.36 | 63.0 | 68.9 |
| `U2` | 0.19 | 55.9 | 58.4 |
| `L1` | 0.13 | 57.0 | 59.8 |
| `L2` | 0.13 | 56.7 | 57.3 |
| `R25` | 0.1 | 58.8 | 60.0 |
| `R35` | 0.1 | 54.8 | 57.2 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBAT_IN: J1 to the fuse | 1.08 | 2.9 |
| +BATT: fuse to both drivers | 1.08 | 8.6 |
| Spot LED anode: L2 to J2 | 0.94 | 13.4 |
| Flood LED anode: L1 to J2 | 0.94 | 11.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 68.7 |
| `C25` | 60.7 |
| `R25` | 59.5 |
| `L1` | 58.8 |
| `U2` | 58.3 |
| `L2` | 57.2 |
| `R35` | 57.0 |
| `C35` | 55.9 |
| `C24` | 55.2 |
| `C23` | 54.1 |

- the hottest point's rise moves 6 % between a 0.5 mm and a 0.25 mm grid, so this grid has not settled it. Set mesh = 0.125
- the rails were solved with their copper at 25 °C; where it is at the 69 °C found here, copper has 17 % more resistance and makes that much more heat. Set temp_C for the rails and run again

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
| Board checksum (SHA-256) | `99f49dbd9f78e63276f850b5ea3d60a77152b58740c8f657d19dfb1add3120dd` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `0131e94514bb77ae…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all ui-board.kicad_pcb` |
| Run at | 2026-12-26 10:21:36 UTC |

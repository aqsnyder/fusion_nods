# Heat: ui-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Both channels without a pause, still air at 40 C, no pad | 40 | 1.04 | 184.3 | 144.3 | U1 on B.Cu | no limit set |
| Both channels without a pause, soft pad to the housing at 45 C | 45 | 1.04 | 70.5 | 25.5 | U1 on B.Cu | ok |

No heat case has moved since the record of 2026-12-25 09:03 UTC (same board file).

## Both channels without a pause, still air at 40 C, no pad

![Both channels without a pause, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_Both_channels_without_a_pause__still_air_at_40_C.png)

*Both channels without a pause, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.04 W: 1.01 W from the parts and 30.8 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 184.3 °C, 144.3 K over the air, on B.Cu at (141.5, 93.0) mm, by `U1:2` |
| Heat leaves by | the top face 0.518 W, the bottom face 0.523 W |
| Grid | 0.25 mm, 60354 nodes; on a 0.5 mm grid the hottest point is at 181.1 °C (-2.2 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.36 | 174.0 | 184.3 |
| `U2` | 0.19 | 163.7 | 168.1 |
| `L1` | 0.13 | 167.2 | 170.4 |
| `L2` | 0.13 | 166.9 | 167.5 |
| `R25` | 0.1 | 167.2 | 169.9 |
| `R35` | 0.1 | 161.7 | 165.9 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBAT_IN: J1 to the fuse | 1.08 | 2.9 |
| +BATT: fuse to both drivers | 1.08 | 3.4 |
| Spot LED anode: L2 to J2 | 0.94 | 13.4 |
| Flood LED anode: L1 to J2 | 0.94 | 11.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 184.2 |
| `C25` | 172.4 |
| `L1` | 169.3 |
| `R25` | 169.1 |
| `U2` | 167.9 |
| `L2` | 167.4 |
| `C35` | 165.9 |
| `R35` | 165.6 |
| `C36` | 163.9 |
| `C24` | 162.9 |

- the rails were solved with their copper at 25 °C; where it is at the 184 °C found here, copper has 61 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Both channels without a pause, soft pad to the housing at 45 C

![Both channels without a pause, soft pad to the housing at 45 C: the temperature of the copper, layer by layer](heat2_Both_channels_without_a_pause__soft_pad_to_the_h.png)

*Both channels without a pause, soft pad to the housing at 45 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.04 W: 1.01 W from the parts and 30.8 mW made in the rails' copper |
| Air | 45 °C; the top face loses 8 W/(m² K) to it and the bottom face 600 |
| Hottest copper | 70.5 °C, 25.5 K over the air, on B.Cu at (141.5, 93.0) mm, by `U1:2` |
| Heat leaves by | the top face 0.0142 W, the bottom face 1.03 W |
| Grid | 0.25 mm, 60354 nodes; on a 0.5 mm grid the hottest point is at 67.9 °C (-10.0 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.36 | 62.6 | 70.5 |
| `U2` | 0.19 | 55.4 | 58.8 |
| `L1` | 0.13 | 56.5 | 58.9 |
| `L2` | 0.13 | 56.2 | 56.8 |
| `R25` | 0.1 | 57.7 | 59.5 |
| `R35` | 0.1 | 54.6 | 57.4 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBAT_IN: J1 to the fuse | 1.08 | 2.9 |
| +BATT: fuse to both drivers | 1.08 | 3.4 |
| Spot LED anode: L2 to J2 | 0.94 | 13.4 |
| Flood LED anode: L1 to J2 | 0.94 | 11.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 70.4 |
| `C25` | 60.3 |
| `R25` | 58.9 |
| `U2` | 58.8 |
| `L1` | 58.0 |
| `R35` | 57.1 |
| `L2` | 56.7 |
| `C35` | 55.4 |
| `C24` | 53.9 |
| `C36` | 53.3 |

- the hottest point's rise moves 10 % between a 0.5 mm and a 0.25 mm grid, so this grid has not settled it. Set mesh = 0.125
- the rails were solved with their copper at 25 °C; where it is at the 70 °C found here, copper has 18 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.12 mm | 0.3 |
| In1.Cu | copper | 35 µm | 390 |
| dielectric 2 | sheet | 0.62 mm | 0.3 |
| In2.Cu | copper | 35 µm | 390 |
| dielectric 3 | sheet | 0.12 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `ui-board.kicad_pcb` |
| Board checksum (SHA-256) | `2c5353dff7c2bc2a7ce705ad7fdac3c4d23992db244db7ad94a8d68a5a172ee9` |
| Board commit | `7cffd119a685e6a47fc1401638293c54989f3cf7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `0131e94514bb77ae…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all ui-board.kicad_pcb` |
| Run at | 2026-12-25 09:04:33 UTC |

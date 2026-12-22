# Heat: ui-board

**✓ All 2 heat cases are solved, and the 1 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| Both channels without a pause, still air at 40 C, no pad | 40 | 1.12 | 193.5 | 153.5 | U1 on B.Cu | no limit set |
| Both channels without a pause, soft pad to the housing at 45 C | 45 | 1.12 | 70.8 | 25.8 | U1 on B.Cu | ok |

No heat case has moved since the record of 2026-12-22 12:25 UTC (the board file has changed since).

## Both channels without a pause, still air at 40 C, no pad

![Both channels without a pause, still air at 40 C, no pad: the temperature of the copper, layer by layer](heat1_Both_channels_without_a_pause__still_air_at_40_C.png)

*Both channels without a pause, still air at 40 C, no pad: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.12 W: 1.09 W from the parts and 30.8 mW made in the rails' copper |
| Air | 40 °C; the top face loses 8 W/(m² K) to it and the bottom face 8 |
| Hottest copper | 193.5 °C, 153.5 K over the air, on B.Cu at (141.5, 93.0) mm, by `U1:2` |
| Heat leaves by | the top face 0.557 W, the bottom face 0.563 W |
| Grid | 0.25 mm, 60354 nodes; on a 0.5 mm grid the hottest point is at 190.3 °C (-2.1 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.36 | 183.6 | 193.5 |
| `U2` | 0.19 | 172.8 | 178.6 |
| `L1` | 0.17 | 178.6 | 181.5 |
| `L2` | 0.17 | 178.2 | 178.8 |
| `R25` | 0.1 | 176.4 | 179.1 |
| `R35` | 0.1 | 170.4 | 174.8 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBAT_IN: J1 to the fuse | 1.08 | 2.9 |
| +BATT: fuse to both drivers | 1.08 | 3.4 |
| Spot LED anode: L2 to J2 | 0.94 | 13.4 |
| Flood LED anode: L1 to J2 | 0.94 | 11.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 193.4 |
| `C25` | 181.8 |
| `L1` | 180.7 |
| `L2` | 178.6 |
| `U2` | 178.4 |
| `R25` | 178.2 |
| `C35` | 176.8 |
| `R35` | 174.4 |
| `C36` | 174.4 |
| `C26` | 172.4 |

- the rails were solved with their copper at 25 °C; where it is at the 193 °C found here, copper has 65 % more resistance and makes that much more heat. Set temp_C for the rails and run again

## Both channels without a pause, soft pad to the housing at 45 C

![Both channels without a pause, soft pad to the housing at 45 C: the temperature of the copper, layer by layer](heat2_Both_channels_without_a_pause__soft_pad_to_the_h.png)

*Both channels without a pause, soft pad to the housing at 45 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.12 W: 1.09 W from the parts and 30.8 mW made in the rails' copper |
| Air | 45 °C; the top face loses 8 W/(m² K) to it and the bottom face 600 |
| Hottest copper | 70.8 °C, 25.8 K over the air, on B.Cu at (141.5, 93.0) mm, by `U1:2` |
| Heat leaves by | the top face 0.0151 W, the bottom face 1.11 W |
| Grid | 0.25 mm, 60354 nodes; on a 0.5 mm grid the hottest point is at 68.3 °C (-9.9 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.36 | 63.1 | 70.8 |
| `U2` | 0.19 | 55.9 | 59.1 |
| `L1` | 0.17 | 58.5 | 60.7 |
| `L2` | 0.17 | 58.2 | 58.9 |
| `R25` | 0.1 | 58.1 | 59.8 |
| `R35` | 0.1 | 54.9 | 57.6 |

| Rail whose copper loss is in the case | A | mW |
|---|---|---|
| VBAT_IN: J1 to the fuse | 1.08 | 2.9 |
| +BATT: fuse to both drivers | 1.08 | 3.4 |
| Spot LED anode: L2 to J2 | 0.94 | 13.4 |
| Flood LED anode: L1 to J2 | 0.94 | 11.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U1` | 70.7 |
| `C25` | 60.7 |
| `L1` | 60.1 |
| `R25` | 59.3 |
| `U2` | 59.0 |
| `L2` | 58.8 |
| `R35` | 57.4 |
| `C35` | 57.2 |
| `C36` | 54.6 |
| `C24` | 54.3 |

- the hottest point's rise moves 10 % between a 0.5 mm and a 0.25 mm grid, so this grid has not settled it. Set mesh = 0.125
- the rails were solved with their copper at 25 °C; where it is at the 71 °C found here, copper has 18 % more resistance and makes that much more heat. Set temp_C for the rails and run again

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
| Board checksum (SHA-256) | `8a3d803cdc8f4cc5174f75b39571f29d9ad7a87ee71c31920c4ef8e16264b60d` |
| Board commit | `ff63625330ccba458827a88e3e502c78d1be39b5`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `9b6f2da4be491c9a…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics all hw/ui-board/ui-board.kicad_pcb` |
| Run at | 2026-12-22 12:41:11 UTC |

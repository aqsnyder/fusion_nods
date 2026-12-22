# Loop inductance: battery-board

**✓ All 2 loops are closed and within their limits**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| 8.4 V boost: U1 SYS-GND, output cap C6 (100n 0402) | 1.1 | 3 | 6 | 1.1 | ok |
| 8.4 V boost: U1 SYS-GND, bulk output cap C7 (22u 1206) | 1.3 | 5 | 7 | 2.4 | ok |

No loop has moved since the record of 2026-12-22 12:24 UTC (the board file has changed since).

## 8.4 V boost: U1 SYS-GND, output cap C6 (100n 0402)

![8.4 V boost: U1 SYS-GND, output cap C6 (100n 0402): the copper of the loop's nets on each layer](loop1_8_4_V_boost__U1_SYS_GND__output_cap_C6__100n_040.png)

*8.4 V boost: U1 SYS-GND, output cap C6 (100n 0402): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:16-19` |
| Path (parts shorted pad to pad) | `C6:2-1` |
| Nets | `+SYS`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 2.5 mm around the loop's pads (7.3 x 6.7 mm) |
| Model | 886 filaments, kept as `inputs/loop1_8_4_V_boost__U1_SYS_GND__output_cap_C6__100n_040.inp` |
| Area the current encloses | 1.1 mm² (0.7 flat on the board, 0.8 standing between the layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 1 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## 8.4 V boost: U1 SYS-GND, bulk output cap C7 (22u 1206)

![8.4 V boost: U1 SYS-GND, bulk output cap C7 (22u 1206): the copper of the loop's nets on each layer](loop2_8_4_V_boost__U1_SYS_GND__bulk_output_cap_C7__22u.png)

*8.4 V boost: U1 SYS-GND, bulk output cap C7 (22u 1206): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:15-19` |
| Path (parts shorted pad to pad) | `C7:2-1` |
| Nets | `+SYS`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 2.5 mm around the loop's pads (9.0 x 8.2 mm) |
| Model | 1156 filaments, kept as `inputs/loop2_8_4_V_boost__U1_SYS_GND__bulk_output_cap_C7__22u.inp` |
| Area the current encloses | 2.4 mm² (2.1 flat on the board, 1.2 standing between the layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 1 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `1c5755d396be811aa4c4e9f60f75496cde7f1338732e93c05d10325dc8049b98` |
| Board commit | `19f83550df6ad57292b6fa42f70ee22988f8d5a3`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `64e9bd8bdf25c41a…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `b9b552fec6336a40…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics all battery-board.kicad_pcb` |
| Run at | 2026-12-22 12:41:47 UTC |

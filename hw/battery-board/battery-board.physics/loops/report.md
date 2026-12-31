# Loop inductance: battery-board

**✓ All 2 loops are closed and within their limits**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| 8.4 V boost: U1 SYS-GND, output cap C6 (100n 0402) | 0.8 | 3 | 6 | 1.2 | ok |
| 8.4 V boost: U1 SYS-GND, bulk output cap C7 (22u 0805) | 1.1 | 5 | 8 | 0.9 | ok |

No loop has moved since the record of 2026-12-26 01:40 UTC (the board file has changed since).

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
| Model | 930 filaments, kept as `inputs/loop1_8_4_V_boost__U1_SYS_GND__output_cap_C6__100n_040.inp` |
| Area the current encloses | 1.2 mm² (1.1 flat on the board, 0.4 standing between the layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 2 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## 8.4 V boost: U1 SYS-GND, bulk output cap C7 (22u 0805)

![8.4 V boost: U1 SYS-GND, bulk output cap C7 (22u 0805): the copper of the loop's nets on each layer](loop2_8_4_V_boost__U1_SYS_GND__bulk_output_cap_C7__22u.png)

*8.4 V boost: U1 SYS-GND, bulk output cap C7 (22u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:15-19` |
| Path (parts shorted pad to pad) | `C7:2-1` |
| Nets | `+SYS`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 2.5 mm around the loop's pads (9.0 x 7.5 mm) |
| Model | 1163 filaments, kept as `inputs/loop2_8_4_V_boost__U1_SYS_GND__bulk_output_cap_C7__22u.inp` |
| Area the current encloses | 0.9 mm² (0.4 flat on the board, 0.8 standing between the layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 3 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `5dc06d7f9e033810ca76c0cc5c6be0c16c18ddea68c55fca266e09544da46a9f` |
| Board commit | `1fa86563bc9d2153770c1fbd80580ad2315a0c35`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `5a8dc83c54030ab1…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `e5fea5b028da12e0…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics loops battery-board.kicad_pcb` |
| Run at | 2026-12-26 13:20:34 UTC |

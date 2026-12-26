# Loop inductance: sensor-board

**✓ All 2 loops are closed, and the 1 with a limit are within it**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| 1V1 buck: U2 VIN-GND, input cap C65 (100n 0402) | 0.8 | 3 | 6 | 1.2 | ok |
| 1V1 buck: U2 VIN-GND, bulk input cap C64 (10u 0603) | 0.8 | – | 6 | 4.0 | measured |

No loop has moved since the record of 2026-12-25 21:03 UTC (the board file has changed since).

## 1V1 buck: U2 VIN-GND, input cap C65 (100n 0402)

![1V1 buck: U2 VIN-GND, input cap C65 (100n 0402): the copper of the loop's nets on each layer](loop1_1V1_buck__U2_VIN_GND__input_cap_C65__100n_0402.png)

*1V1 buck: U2 VIN-GND, input cap C65 (100n 0402): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U2:6-4` |
| Path (parts shorted pad to pad) | `C65:2-1` |
| Nets | `+3V8`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 4.5 mm around the loop's pads (10.0 x 11.0 mm) |
| Model | 1702 filaments, kept as `inputs/loop1_1V1_buck__U2_VIN_GND__input_cap_C65__100n_0402.inp` |
| Area the current encloses | 1.2 mm² (0.4 flat on the board, 1.1 standing between the layers) |

- 7 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 18 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each
- the result moved when the box the pours are meshed in was widened, so the box was taken out from 1.5 to 4.5 mm round the loop's pads: set margin = 4.5 on this loop to start there

## 1V1 buck: U2 VIN-GND, bulk input cap C64 (10u 0603)

![1V1 buck: U2 VIN-GND, bulk input cap C64 (10u 0603): the copper of the loop's nets on each layer](loop2_1V1_buck__U2_VIN_GND__bulk_input_cap_C64__10u_06.png)

*1V1 buck: U2 VIN-GND, bulk input cap C64 (10u 0603): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U2:6-4` |
| Path (parts shorted pad to pad) | `C64:2-1` |
| Nets | `+3V8`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 4.5 mm around the loop's pads (11.8 x 11.4 mm) |
| Model | 2078 filaments, kept as `inputs/loop2_1V1_buck__U2_VIN_GND__bulk_input_cap_C64__10u_06.inp` |
| Area the current encloses | 4.0 mm² (3.8 flat on the board, 1.5 standing between the layers) |

- 7 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 13 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each
- the result moved when the box the pours are meshed in was widened, so the box was taken out from 1.5 to 4.5 mm round the loop's pads: set margin = 4.5 on this loop to start there

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `9a171624e3ab9e229f570fff8c395e667d63728272ace0ddb990d87aa46add8a` |
| Board commit | `a67b08b26c3e2c4bb881518a96707a6b88e3a240`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `7080a243868bef85…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `e5fea5b028da12e0…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics loops sensor-board.kicad_pcb` |
| Run at | 2026-12-26 01:35:54 UTC |

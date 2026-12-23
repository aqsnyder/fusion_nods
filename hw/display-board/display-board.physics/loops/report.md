# Loop inductance: display-board

**✓ All 4 loops are closed and within their limits**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| Boost: U3 VOUT-GND, output cap C21 (10u 0603) | 1.1 | 5 | 7 | 4.0 | ok |
| Buck: U2 VIN-GND, input cap C10 (10u 0603) | 0.4 | 3 | 3 | 0.9 | ok |
| Inverter: U7 VIN-GND, input cap C22 (10u 0603) | 1.0 | 3 | 5 | 1.6 | ok |
| Inverter: U7 CPOUT-GND, C24 (10u 0603) | 0.7 | 3 | 8 | 0.5 | ok |

No loop has moved since the record of 2026-12-22 14:27 UTC (the board file has changed since).

## Boost: U3 VOUT-GND, output cap C21 (10u 0603)

![Boost: U3 VOUT-GND, output cap C21 (10u 0603): the copper of the loop's nets on each layer](loop1_Boost__U3_VOUT_GND__output_cap_C21__10u_0603.png)

*Boost: U3 VOUT-GND, output cap C21 (10u 0603): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U3:5-2` |
| Path (parts shorted pad to pad) | `C21:2-1` |
| Nets | `GND`, `VPOS` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 7.5 mm around the loop's pads (19.0 x 16.7 mm) |
| Model | 2898 filaments, kept as `inputs/loop1_Boost__U3_VOUT_GND__output_cap_C21__10u_0603.inp` |
| Area the current encloses | 4.0 mm² (flat on the board: the current goes round on its layers) |

- 9 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 17 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each
- the result moved when the box the pours are meshed in was widened, so the box was taken out from 1.5 to 7.5 mm round the loop's pads: set margin = 7.5 on this loop to start there

## Buck: U2 VIN-GND, input cap C10 (10u 0603)

![Buck: U2 VIN-GND, input cap C10 (10u 0603): the copper of the loop's nets on each layer](loop2_Buck__U2_VIN_GND__input_cap_C10__10u_0603.png)

*Buck: U2 VIN-GND, input cap C10 (10u 0603): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U2:3-1` |
| Path (parts shorted pad to pad) | `C10:2-1` |
| Nets | `+5V`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (4.3 x 4.6 mm) |
| Model | 319 filaments, kept as `inputs/loop2_Buck__U2_VIN_GND__input_cap_C10__10u_0603.inp` |
| Area the current encloses | 0.9 mm² (flat on the board: the current goes round on its layers) |

- 4 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 3 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Inverter: U7 VIN-GND, input cap C22 (10u 0603)

![Inverter: U7 VIN-GND, input cap C22 (10u 0603): the copper of the loop's nets on each layer](loop3_Inverter__U7_VIN_GND__input_cap_C22__10u_0603.png)

*Inverter: U7 VIN-GND, input cap C22 (10u 0603): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U7:1-2` |
| Path (parts shorted pad to pad) | `C22:2-1` |
| Nets | `+5V`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 4.5 mm around the loop's pads (10.3 x 12.1 mm) |
| Model | 1319 filaments, kept as `inputs/loop3_Inverter__U7_VIN_GND__input_cap_C22__10u_0603.inp` |
| Area the current encloses | 1.6 mm² (1.3 flat on the board, 0.8 standing between the layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 4 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each
- the result moved when the box the pours are meshed in was widened, so the box was taken out from 1.5 to 4.5 mm round the loop's pads: set margin = 4.5 on this loop to start there

## Inverter: U7 CPOUT-GND, C24 (10u 0603)

![Inverter: U7 CPOUT-GND, C24 (10u 0603): the copper of the loop's nets on each layer](loop4_Inverter__U7_CPOUT_GND__C24__10u_0603.png)

*Inverter: U7 CPOUT-GND, C24 (10u 0603): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U7:3-2` |
| Path (parts shorted pad to pad) | `C24:2-1` |
| Nets | `/Supplies/CPOUT`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (4.3 x 4.6 mm) |
| Model | 207 filaments, kept as `inputs/loop4_Inverter__U7_CPOUT_GND__C24__10u_0603.inp` |
| Area the current encloses | 0.5 mm² (flat on the board: the current goes round on its layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 1 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `4ff7aeca606ae4d4dce7c35c06a18e1bea9c2742a8ec15dd7a52d4fcc607c4d8` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `e5fea5b028da12e0…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics all hw/display-board/display-board.kicad_pcb` |
| Run at | 2026-12-23 09:09:50 UTC |

# Loop inductance: main-board

**✓ All 7 loops are closed and within their limits**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| 3V3: U6 VIN-GND, input cap C20 (10u 0805) | 0.5 | 3 | 4 | 1.5 | ok |
| 0V95: U7 VIN-GND, input cap C30 (10u 0805) | 0.8 | 3 | 5 | 2.9 | ok |
| 0V85: U8 VIN-GND, input cap C40 (10u 0805) | 1.1 | 3 | 8 | 2.0 | ok |
| 1V8: U9 VIN-GND, input cap C50 (10u 0805) | 0.4 | 3 | 4 | 1.0 | ok |
| 1V1: U10 VIN-GND, input cap C60 (10u 0805) | 0.4 | 3 | 4 | 1.8 | ok |
| 5V3: U11 VIN-GND, input cap C70 (10u 0805) | 2.0 | 3 | 18 | 2.0 | ok |
| 3V8: U12 VIN-GND, input cap C80 (10u 0805) | 0.5 | 3 | 4 | 1.3 | ok |

No loop has moved since the record of 2026-12-23 09:42 UTC (the board file has changed since).

## 3V3: U6 VIN-GND, input cap C20 (10u 0805)

![3V3: U6 VIN-GND, input cap C20 (10u 0805): the copper of the loop's nets on each layer](loop1_3V3__U6_VIN_GND__input_cap_C20__10u_0805.png)

*3V3: U6 VIN-GND, input cap C20 (10u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U6:1-11` |
| Path (parts shorted pad to pad) | `C20:2-1` |
| Nets | `GND`, `VIN_SYS` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (4.9 x 6.0 mm) |
| Model | 2339 filaments, kept as `inputs/loop1_3V3__U6_VIN_GND__input_cap_C20__10u_0805.inp` |
| Area the current encloses | 1.5 mm² (1.5 flat on the board, 0.3 standing between the layers) |

- 2 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 3 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## 0V95: U7 VIN-GND, input cap C30 (10u 0805)

![0V95: U7 VIN-GND, input cap C30 (10u 0805): the copper of the loop's nets on each layer](loop2_0V95__U7_VIN_GND__input_cap_C30__10u_0805.png)

*0V95: U7 VIN-GND, input cap C30 (10u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U7:1-11` |
| Path (parts shorted pad to pad) | `C30:2-1` |
| Nets | `GND`, `VIN_SYS` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (5.9 x 6.4 mm) |
| Model | 2442 filaments, kept as `inputs/loop2_0V95__U7_VIN_GND__input_cap_C30__10u_0805.inp` |
| Area the current encloses | 2.9 mm² (2.5 flat on the board, 1.6 standing between the layers) |

- 7 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 4 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## 0V85: U8 VIN-GND, input cap C40 (10u 0805)

![0V85: U8 VIN-GND, input cap C40 (10u 0805): the copper of the loop's nets on each layer](loop3_0V85__U8_VIN_GND__input_cap_C40__10u_0805.png)

*0V85: U8 VIN-GND, input cap C40 (10u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U8:1-11` |
| Path (parts shorted pad to pad) | `C40:2-1` |
| Nets | `GND`, `VIN_SYS` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (5.8 x 5.7 mm) |
| Model | 2215 filaments, kept as `inputs/loop3_0V85__U8_VIN_GND__input_cap_C40__10u_0805.inp` |
| Area the current encloses | 2.0 mm² (2.0 flat on the board, 0.5 standing between the layers) |

- 4 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 15 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## 1V8: U9 VIN-GND, input cap C50 (10u 0805)

![1V8: U9 VIN-GND, input cap C50 (10u 0805): the copper of the loop's nets on each layer](loop4_1V8__U9_VIN_GND__input_cap_C50__10u_0805.png)

*1V8: U9 VIN-GND, input cap C50 (10u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U9:1-11` |
| Path (parts shorted pad to pad) | `C50:2-1` |
| Nets | `GND`, `VIN_SYS` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (6.4 x 6.0 mm) |
| Model | 2510 filaments, kept as `inputs/loop4_1V8__U9_VIN_GND__input_cap_C50__10u_0805.inp` |
| Area the current encloses | 1.0 mm² (standing between the layers: out on one and back on another) |

- 3 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 10 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## 1V1: U10 VIN-GND, input cap C60 (10u 0805)

![1V1: U10 VIN-GND, input cap C60 (10u 0805): the copper of the loop's nets on each layer](loop5_1V1__U10_VIN_GND__input_cap_C60__10u_0805.png)

*1V1: U10 VIN-GND, input cap C60 (10u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U10:1-11` |
| Path (parts shorted pad to pad) | `C60:2-1` |
| Nets | `GND`, `VIN_SYS` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (5.8 x 6.3 mm) |
| Model | 2302 filaments, kept as `inputs/loop5_1V1__U10_VIN_GND__input_cap_C60__10u_0805.inp` |
| Area the current encloses | 1.8 mm² (1.7 flat on the board, 0.5 standing between the layers) |

- 2 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## 5V3: U11 VIN-GND, input cap C70 (10u 0805)

![5V3: U11 VIN-GND, input cap C70 (10u 0805): the copper of the loop's nets on each layer](loop6_5V3__U11_VIN_GND__input_cap_C70__10u_0805.png)

*5V3: U11 VIN-GND, input cap C70 (10u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U11:1-11` |
| Path (parts shorted pad to pad) | `C70:2-1` |
| Nets | `GND`, `VIN_SYS` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (6.9 x 5.6 mm) |
| Model | 2276 filaments, kept as `inputs/loop6_5V3__U11_VIN_GND__input_cap_C70__10u_0805.inp` |
| Area the current encloses | 2.0 mm² (1.2 flat on the board, 1.6 standing between the layers) |

- 4 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 1 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## 3V8: U12 VIN-GND, input cap C80 (10u 0805)

![3V8: U12 VIN-GND, input cap C80 (10u 0805): the copper of the loop's nets on each layer](loop7_3V8__U12_VIN_GND__input_cap_C80__10u_0805.png)

*3V8: U12 VIN-GND, input cap C80 (10u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U12:1-11` |
| Path (parts shorted pad to pad) | `C80:2-1` |
| Nets | `GND`, `VIN_SYS` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (5.3 x 6.0 mm) |
| Model | 2358 filaments, kept as `inputs/loop7_3V8__U12_VIN_GND__input_cap_C80__10u_0805.inp` |
| Area the current encloses | 1.3 mm² (1.2 flat on the board, 0.5 standing between the layers) |

- 5 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 6 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `7314b9704248a8b58d5aad09cf3a13ced899701ac308bfc0b23d027da2a06268` |
| Board commit | `ae41169d7074924dce0b7ce9366424c397e4a867`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `661a2b099170fcce…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `e5fea5b028da12e0…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics loops hw/main-board/main-board.kicad_pcb` |
| Run at | 2026-12-23 14:17:04 UTC |

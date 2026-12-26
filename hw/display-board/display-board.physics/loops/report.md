# Loop inductance: display-board

**✓ All 4 loops are closed and within their limits**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| Boost: U3 VOUT-GND, output cap C21 (10u 0603) | 1.0 | 5 | 9 | 4.5 | ok |
| Buck: U2 VIN-GND, input cap C10 (10u 0603) | 0.4 | 3 | 3 | 1.1 | ok |
| Inverter: U7 VIN-GND, input cap C22 (10u 0603) | 1.0 | 3 | 8 | 0.8 | ok |
| Inverter: U7 CPOUT-GND, C24 (10u 0603) | 0.7 | 3 | 9 | 0.5 | ok |

No loop has moved since the record of 2026-12-26 09:29 UTC (the board file has changed since).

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
| Model | 2743 filaments, kept as `inputs/loop1_Boost__U3_VOUT_GND__output_cap_C21__10u_0603.inp` |
| Area the current encloses | 4.5 mm² (flat on the board: the current goes round on its layers) |

- 8 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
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
| Area the current encloses | 1.1 mm² (flat on the board: the current goes round on its layers) |

- 3 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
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
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (4.3 x 6.1 mm) |
| Model | 487 filaments, kept as `inputs/loop3_Inverter__U7_VIN_GND__input_cap_C22__10u_0603.inp` |
| Area the current encloses | 0.8 mm² (standing between the layers: out on one and back on another) |

- 6 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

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
| Model | 222 filaments, kept as `inputs/loop4_Inverter__U7_CPOUT_GND__C24__10u_0603.inp` |
| Area the current encloses | 0.5 mm² (flat on the board: the current goes round on its layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 1 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `a6cd9faf6c06ca94d6563e1eadec3a38936bfe87ad5237723c3a098c02e8bb5f` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `e5fea5b028da12e0…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-26 10:37:29 UTC |

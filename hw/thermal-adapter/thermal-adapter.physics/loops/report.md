# Loop inductance: thermal-adapter

**✓ All 2 loops are closed, and the 1 with a limit are within it**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| 3V3 buck: U1 VIN-GND, input cap C4 (10u 0603) | 1.3 | 3 | 9 | 3.6 | ok |
| 3V3 buck: U1 VIN-GND, bulk input cap C5 (22u 0805) | 1.5 | – | 10 | 3.2 | measured |

No loop has moved since the record of 2026-12-25 20:52 UTC (the board file has changed since).

## 3V3 buck: U1 VIN-GND, input cap C4 (10u 0603)

![3V3 buck: U1 VIN-GND, input cap C4 (10u 0603): the copper of the loop's nets on each layer](loop1_3V3_buck__U1_VIN_GND__input_cap_C4__10u_0603.png)

*3V3 buck: U1 VIN-GND, input cap C4 (10u 0603): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:6-4` |
| Path (parts shorted pad to pad) | `C4:2-1` |
| Nets | `+5V`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 7.5 mm around the loop's pads (18.2 x 16.6 mm) |
| Model | 5471 filaments, kept as `inputs/loop1_3V3_buck__U1_VIN_GND__input_cap_C4__10u_0603.inp` |
| Area the current encloses | 3.6 mm² (2.9 flat on the board, 2.2 standing between the layers) |

- 3 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 9 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each
- the result moved when the box the pours are meshed in was widened, so the box was taken out from 1.5 to 7.5 mm round the loop's pads: set margin = 7.5 on this loop to start there

## 3V3 buck: U1 VIN-GND, bulk input cap C5 (22u 0805)

![3V3 buck: U1 VIN-GND, bulk input cap C5 (22u 0805): the copper of the loop's nets on each layer](loop2_3V3_buck__U1_VIN_GND__bulk_input_cap_C5__22u_080.png)

*3V3 buck: U1 VIN-GND, bulk input cap C5 (22u 0805): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:6-4` |
| Path (parts shorted pad to pad) | `C5:2-1` |
| Nets | `+5V`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 4.5 mm around the loop's pads (12.6 x 12.5 mm) |
| Model | 3255 filaments, kept as `inputs/loop2_3V3_buck__U1_VIN_GND__bulk_input_cap_C5__22u_080.inp` |
| Area the current encloses | 3.2 mm² (2.3 flat on the board, 2.3 standing between the layers) |

- 3 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 7 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each
- the result moved when the box the pours are meshed in was widened, so the box was taken out from 1.5 to 4.5 mm round the loop's pads: set margin = 4.5 on this loop to start there

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `19f4d0aa413e43b40f2b97db575b83d298ab5f815fcf92bfc387b8556faf4258` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `2e0a97f0683c897a…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `e5fea5b028da12e0…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics all thermal-adapter.kicad_pcb` |
| Run at | 2026-12-26 08:44:22 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

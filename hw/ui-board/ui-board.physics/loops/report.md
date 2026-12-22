# Loop inductance: ui-board

**✓ All 2 loops are closed and within their limits**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| Flood: U1 VIN-GND, input cap C24 (100n 0402) | 0.6 | 3 | 3 | 2.8 | ok |
| Spot: U2 VIN-GND, input cap C34 (100n 0402) | 0.6 | 3 | 3 | 2.5 | ok |

No loop has moved since the record of 2026-12-22 12:25 UTC (the board file has changed since).

## Flood: U1 VIN-GND, input cap C24 (100n 0402)

![Flood: U1 VIN-GND, input cap C24 (100n 0402): the copper of the loop's nets on each layer](loop1_Flood__U1_VIN_GND__input_cap_C24__100n_0402.png)

*Flood: U1 VIN-GND, input cap C24 (100n 0402): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:4-3` |
| Path (parts shorted pad to pad) | `C24:2-1` |
| Nets | `+BATT`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.4 mm grid, in a box 1.5 mm around the loop's pads (5.3 x 4.2 mm) |
| Model | 575 filaments, kept as `inputs/loop1_Flood__U1_VIN_GND__input_cap_C24__100n_0402.inp` |
| Area the current encloses | 2.8 mm² (flat on the board: the current goes round on its layers) |

- 6 neck(s) in the pours are narrower than the 0.4 mm grid and were bridged with a single bar; a finer mesh models them better
- 3 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Spot: U2 VIN-GND, input cap C34 (100n 0402)

![Spot: U2 VIN-GND, input cap C34 (100n 0402): the copper of the loop's nets on each layer](loop2_Spot__U2_VIN_GND__input_cap_C34__100n_0402.png)

*Spot: U2 VIN-GND, input cap C34 (100n 0402): the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U2:4-3` |
| Path (parts shorted pad to pad) | `C34:2-1` |
| Nets | `+BATT`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.4 mm grid, in a box 1.5 mm around the loop's pads (5.3 x 4.2 mm) |
| Model | 606 filaments, kept as `inputs/loop2_Spot__U2_VIN_GND__input_cap_C34__100n_0402.inp` |
| Area the current encloses | 2.5 mm² (flat on the board: the current goes round on its layers) |

- 2 neck(s) in the pours are narrower than the 0.4 mm grid and were bridged with a single bar; a finer mesh models them better
- 1 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Where this came from

|  |  |
|---|---|
| Board file | `ui-board.kicad_pcb` |
| Board checksum (SHA-256) | `8a3d803cdc8f4cc5174f75b39571f29d9ad7a87ee71c31920c4ef8e16264b60d` |
| Board commit | `ff63625330ccba458827a88e3e502c78d1be39b5`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `9b6f2da4be491c9a…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `b9b552fec6336a40…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics all hw/ui-board/ui-board.kicad_pcb` |
| Run at | 2026-12-22 12:41:11 UTC |

# Loop inductance: main-board

**✓ All 12 loops are closed and within their limits**

Loop inductance at the copper: each part in a loop is replaced by a short between its pads, and the tracks, vias and poured copper between the parts are solved as they are drawn in the board file. Package and capacitor inductance come on top.

| Loop | L (nH) | Limit (nH) | R (mΩ) | Area (mm²) | Result |
|---|---|---|---|---|---|
| 3V3: U6 VIN-GND, input cap C20 (10u 0805) | 0.5 | 3 | 4 | 1.5 | ok |
| 0V95: U7 VIN-GND, input cap C30 (10u 0805) | 0.5 | 3 | 4 | 1.7 | ok |
| 0V85: U8 VIN-GND, input cap C40 (10u 0805) | 1.3 | 3 | 9 | 2.5 | ok |
| 1V8: U9 VIN-GND, input cap C50 (10u 0805) | 0.4 | 3 | 4 | 1.0 | ok |
| 1V1: U10 VIN-GND, input cap C60 (10u 0805) | 0.4 | 3 | 4 | 1.7 | ok |
| 5V3: U11 VIN-GND, input cap C70 (10u 0805) | 1.7 | 3 | 17 | 1.8 | ok |
| 3V8: U12 VIN-GND, input cap C80 (10u 0805) | 0.5 | 3 | 4 | 1.3 | ok |
| FPGA 0V95_A: C117 at U1 H10, VCCA, bottom right | 1.3 | 2 | 4 | 0.9 | ok |
| FPGA 0V85_PLL: C126 at U1 T11, the memory's PLL | 1.2 | 2 | 4 | 0.9 | ok |
| FPGA 1V8: C146 at U1 D21, lines of banks 2A to 2C | 1.8 | 2 | 7 | 2.5 | ok |
| FPGA 1V8_MIPI: C151 at U1 P4, MIPI 0 and 1, sending | 1.4 | 2 | 5 | 0.8 | ok |
| FPGA 3V3_FPGA: C155 at U1 G8, 3.3 V lines, bottom right | 1.3 | 2 | 4 | 0.4 | ok |

No loop has moved since the record of 2027-01-01 00:57 UTC (the board file has changed since).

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
| Model | 2218 filaments, kept as `inputs/loop1_3V3__U6_VIN_GND__input_cap_C20__10u_0805.inp` |
| Area the current encloses | 1.5 mm² (1.5 flat on the board, 0.4 standing between the layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 4 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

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
| Model | 2534 filaments, kept as `inputs/loop2_0V95__U7_VIN_GND__input_cap_C30__10u_0805.inp` |
| Area the current encloses | 1.7 mm² (1.4 flat on the board, 1.1 standing between the layers) |

- 1 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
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
| Model | 2282 filaments, kept as `inputs/loop3_0V85__U8_VIN_GND__input_cap_C40__10u_0805.inp` |
| Area the current encloses | 2.5 mm² (flat on the board: the current goes round on its layers) |

- 7 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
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
| Model | 2517 filaments, kept as `inputs/loop4_1V8__U9_VIN_GND__input_cap_C50__10u_0805.inp` |
| Area the current encloses | 1.0 mm² (0.3 flat on the board, 0.9 standing between the layers) |

- 2 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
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
| Model | 2395 filaments, kept as `inputs/loop5_1V1__U10_VIN_GND__input_cap_C60__10u_0805.inp` |
| Area the current encloses | 1.7 mm² (1.6 flat on the board, 0.6 standing between the layers) |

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
| Model | 2302 filaments, kept as `inputs/loop6_5V3__U11_VIN_GND__input_cap_C70__10u_0805.inp` |
| Area the current encloses | 1.8 mm² (1.3 flat on the board, 1.2 standing between the layers) |

- 3 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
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
| Model | 2374 filaments, kept as `inputs/loop7_3V8__U12_VIN_GND__input_cap_C80__10u_0805.inp` |
| Area the current encloses | 1.3 mm² (1.2 flat on the board, 0.5 standing between the layers) |

- 6 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 6 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## FPGA 0V95_A: C117 at U1 H10, VCCA, bottom right

![FPGA 0V95_A: C117 at U1 H10, VCCA, bottom right: the copper of the loop's nets on each layer](loop8_FPGA_0V95_A__C117_at_U1_H10__VCCA__bottom_right.png)

*FPGA 0V95_A: C117 at U1 H10, VCCA, bottom right: the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:H10-J9` |
| Path (parts shorted pad to pad) | `C117:2-1` |
| Nets | `+0V95_A`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (3.8 x 4.4 mm) |
| Model | 708 filaments, kept as `inputs/loop8_FPGA_0V95_A__C117_at_U1_H10__VCCA__bottom_right.inp` |
| Area the current encloses | 0.9 mm² (0.2 flat on the board, 0.9 standing between the layers) |

- 3 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 10 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## FPGA 0V85_PLL: C126 at U1 T11, the memory's PLL

![FPGA 0V85_PLL: C126 at U1 T11, the memory's PLL: the copper of the loop's nets on each layer](loop9_FPGA_0V85_PLL__C126_at_U1_T11__the_memory_s_PLL.png)

*FPGA 0V85_PLL: C126 at U1 T11, the memory's PLL: the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:T11-R12` |
| Path (parts shorted pad to pad) | `C126:2-1` |
| Nets | `+0V85_PLL`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (4.2 x 3.9 mm) |
| Model | 457 filaments, kept as `inputs/loop9_FPGA_0V85_PLL__C126_at_U1_T11__the_memory_s_PLL.inp` |
| Area the current encloses | 0.9 mm² (0.2 flat on the board, 0.8 standing between the layers) |

- 13 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 1 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## FPGA 1V8: C146 at U1 D21, lines of banks 2A to 2C

![FPGA 1V8: C146 at U1 D21, lines of banks 2A to 2C: the copper of the loop's nets on each layer](loop10_FPGA_1V8__C146_at_U1_D21__lines_of_banks_2A_to_2.png)

*FPGA 1V8: C146 at U1 D21, lines of banks 2A to 2C: the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:D21-F22` |
| Path (parts shorted pad to pad) | `C146:2-1` |
| Nets | `+1V8`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (5.0 x 3.9 mm) |
| Model | 2345 filaments, kept as `inputs/loop10_FPGA_1V8__C146_at_U1_D21__lines_of_banks_2A_to_2.inp` |
| Area the current encloses | 2.5 mm² (2.3 flat on the board, 0.9 standing between the layers) |

- 2 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 7 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## FPGA 1V8_MIPI: C151 at U1 P4, MIPI 0 and 1, sending

![FPGA 1V8_MIPI: C151 at U1 P4, MIPI 0 and 1, sending: the copper of the loop's nets on each layer](loop11_FPGA_1V8_MIPI__C151_at_U1_P4__MIPI_0_and_1__send.png)

*FPGA 1V8_MIPI: C151 at U1 P4, MIPI 0 and 1, sending: the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:P4-P2` |
| Path (parts shorted pad to pad) | `C151:2-1` |
| Nets | `+1V8_MIPI`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (3.5 x 4.7 mm) |
| Model | 676 filaments, kept as `inputs/loop11_FPGA_1V8_MIPI__C151_at_U1_P4__MIPI_0_and_1__send.inp` |
| Area the current encloses | 0.8 mm² (0.4 flat on the board, 0.7 standing between the layers) |

- 7 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better

## FPGA 3V3_FPGA: C155 at U1 G8, 3.3 V lines, bottom right

![FPGA 3V3_FPGA: C155 at U1 G8, 3.3 V lines, bottom right: the copper of the loop's nets on each layer](loop12_FPGA_3V3_FPGA__C155_at_U1_G8__3_3_V_lines__botto.png)

*FPGA 3V3_FPGA: C155 at U1 G8, 3.3 V lines, bottom right: the copper of the loop's nets on each layer*

|  |  |
|---|---|
| Port (the part the loop is opened at) | `U1:G8-F9` |
| Path (parts shorted pad to pad) | `C155:2-1` |
| Nets | `+3V3_FPGA`, `GND` |
| Solved at | 10 MHz |
| Pours meshed | on a 0.5 mm grid, in a box 1.5 mm around the loop's pads (4.2 x 4.2 mm) |
| Model | 863 filaments, kept as `inputs/loop12_FPGA_3V3_FPGA__C155_at_U1_G8__3_3_V_lines__botto.inp` |
| Area the current encloses | 0.4 mm² (0.3 flat on the board, 0.2 standing between the layers) |

- 2 neck(s) in the pours are narrower than the 0.5 mm grid and were bridged with a single bar; a finer mesh models them better
- 9 pad or via connection(s) to a pour are narrower than the grid and are modelled as a single bar each

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `b43b932c499e6ad36c70a2535b677a7434f112b863601b85a3309d4d6809ee1e` |
| Board commit | `be943231b4faf62913240e1826bc97f659f95318`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `57468cdb215c95ef…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | FastHenry (binary SHA-256 `e5fea5b028da12e0…`; `kicad-physics fasthenry` builds it from https://github.com/ediloren/FastHenry2.git at commit 363e43e) |
| Command | `kicad-physics all main-board.kicad_pcb` |
| Run at | 2027-01-01 01:18:44 UTC |

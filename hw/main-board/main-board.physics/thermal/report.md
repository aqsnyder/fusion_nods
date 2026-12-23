# Heat: main-board

**✓ All 5 heat cases are solved, and the 3 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| On the bench at full load, still air at 25 C, no fan | 25 | 3.3 | 141.5 | 116.5 | U7 on F.Cu | no limit set |
| On the bench at full load, small fan, air at 25 C | 25 | 3.3 | 81.6 | 56.6 | U7 on F.Cu | ok |
| In the goggle, pad on the FPGA only, walls at 57 C | 57 | 2.1 | 113.7 | 56.7 | U7 on F.Cu | no limit set |
| In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C | 57 | 1.07 | 85.0 | 28.0 | U6 on F.Cu | ok |
| The same with both infrared lights at full power, walls at 68 C | 68 | 1.07 | 96.0 | 28.0 | U6 on F.Cu | ok |

No heat case has moved since the record of 2026-12-23 09:42 UTC (the board file has changed since).

## On the bench at full load, still air at 25 C, no fan

![On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer](heat1_On_the_bench_at_full_load__still_air_at_25_C__no.png)

*On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.3 W |
| Air | 25 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 141.5 °C, 116.5 K over the air, on F.Cu at (162.0, 98.5) mm, by `U7:7` |
| Heat leaves by | the top face 1.65 W, the bottom face 1.65 W |
| Grid | 0.5 mm, 233709 nodes; on a 1 mm grid the hottest point is at 139.4 °C (-1.8 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 126.1 | 134.3 |
| `U2` | 0.35 | 113.0 | 121.3 |
| `U4` | 0.15 | 103.1 | 105.3 |
| `U6` | 0.12 | 120.7 | 124.2 |
| `U7` | 0.4 | 131.3 | 141.5 |
| `U8` | 0.08 | 126.4 | 128.7 |
| `U9` | 0.08 | 122.8 | 125.4 |
| `U10` | 0.12 | 122.5 | 125.5 |
| `U11` | 0.2 | 122.2 | 128.2 |
| `U12` | 0.1 | 120.6 | 123.5 |
| `U13` | 0.1 | 121.8 | 123.7 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 141.5 |
| `U1` | 134.3 |
| `R30` | 128.9 |
| `U8` | 128.7 |
| `U11` | 128.2 |
| `R32` | 127.5 |
| `C33` | 127.3 |
| `R31` | 127.3 |
| `C144` | 127.1 |
| `C137` | 127.1 |

## On the bench at full load, small fan, air at 25 C

![On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer](heat2_On_the_bench_at_full_load__small_fan__air_at_25_.png)

*On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.3 W |
| Air | 25 °C; the top face loses 25 W/(m² K) to it and the bottom face 25 |
| Hottest copper | 81.6 °C, 56.6 K over the air, on F.Cu at (162.0, 98.5) mm, by `U7:7` |
| Heat leaves by | the top face 1.66 W, the bottom face 1.64 W |
| Grid | 0.5 mm, 233709 nodes; on a 1 mm grid the hottest point is at 79.8 °C (-3.1 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 67.6 | 74.7 |
| `U2` | 0.35 | 57.3 | 64.6 |
| `U4` | 0.15 | 49.7 | 51.4 |
| `U6` | 0.12 | 60.6 | 64.2 |
| `U7` | 0.4 | 71.3 | 81.6 |
| `U8` | 0.08 | 66.4 | 68.7 |
| `U9` | 0.08 | 62.8 | 65.3 |
| `U10` | 0.12 | 62.3 | 65.3 |
| `U11` | 0.2 | 62.0 | 68.1 |
| `U12` | 0.1 | 60.6 | 63.4 |
| `U13` | 0.1 | 61.7 | 63.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 81.6 |
| `U1` | 74.7 |
| `R30` | 68.8 |
| `U8` | 68.7 |
| `U11` | 68.1 |
| `C109` | 67.9 |
| `C137` | 67.9 |
| `C154` | 67.7 |
| `C104` | 67.7 |
| `C107` | 67.7 |

## In the goggle, pad on the FPGA only, walls at 57 C

![In the goggle, pad on the FPGA only, walls at 57 C: the temperature of the copper, layer by layer](heat3_In_the_goggle__pad_on_the_FPGA_only__walls_at_57.png)

*In the goggle, pad on the FPGA only, walls at 57 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 2.1 W |
| Air | 57 °C; the top face loses 15 W/(m² K) to it and the bottom face 15 |
| Hottest copper | 113.7 °C, 56.7 K over the air, on F.Cu at (162.0, 98.5) mm, by `U7:7` |
| Heat leaves by | the top face 1.05 W, the bottom face 1.05 W |
| Grid | 0.5 mm, 233709 nodes; on a 1 mm grid the hottest point is at 112.0 °C (-2.9 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.4 | 93.4 | 98.2 |
| `U2` | 0.35 | 89.1 | 93.7 |
| `U4` | 0.15 | 84.8 | 85.8 |
| `U6` | 0.12 | 99.9 | 103.5 |
| `U7` | 0.4 | 104.1 | 113.7 |
| `U8` | 0.08 | 98.5 | 100.3 |
| `U9` | 0.08 | 98.8 | 101.0 |
| `U10` | 0.12 | 100.0 | 102.8 |
| `U11` | 0.2 | 101.2 | 107.4 |
| `U12` | 0.1 | 99.2 | 102.3 |
| `U13` | 0.1 | 99.7 | 101.2 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 113.7 |
| `U11` | 107.4 |
| `U6` | 103.5 |
| `U10` | 102.8 |
| `R30` | 102.8 |
| `U12` | 102.3 |
| `C33` | 101.5 |
| `U13` | 101.2 |
| `U9` | 101.0 |
| `U8` | 100.3 |

## In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C

![In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C: the temperature of the copper, layer by layer](heat4_In_the_goggle__pads_on_U1__U2__U7__U9_and_U11__w.png)

*In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.07 W |
| Air | 57 °C; the top face loses 15 W/(m² K) to it and the bottom face 15 |
| Hottest copper | 85.0 °C, 28.0 K over the air, on F.Cu at (188.0, 109.0) mm, by `U6:6` |
| Heat leaves by | the top face 0.537 W, the bottom face 0.533 W |
| Grid | 0.5 mm, 233709 nodes; on a 1 mm grid the hottest point is at 84.0 °C (-3.4 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.4 | 76.1 | 78.9 |
| `U4` | 0.15 | 71.6 | 71.9 |
| `U6` | 0.12 | 81.2 | 85.0 |
| `U8` | 0.08 | 78.6 | 80.6 |
| `U10` | 0.12 | 80.3 | 83.1 |
| `U12` | 0.1 | 80.5 | 83.7 |
| `U13` | 0.1 | 80.0 | 81.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U6` | 85.0 |
| `U12` | 83.7 |
| `U10` | 83.1 |
| `U13` | 81.5 |
| `C23` | 81.0 |
| `U8` | 80.6 |
| `R20` | 80.6 |
| `R21` | 80.4 |
| `C83` | 79.8 |
| `C21` | 79.6 |

## The same with both infrared lights at full power, walls at 68 C

![The same with both infrared lights at full power, walls at 68 C: the temperature of the copper, layer by layer](heat5_The_same_with_both_infrared_lights_at_full_power.png)

*The same with both infrared lights at full power, walls at 68 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.07 W |
| Air | 68 °C; the top face loses 15 W/(m² K) to it and the bottom face 15 |
| Hottest copper | 96.0 °C, 28.0 K over the air, on F.Cu at (188.0, 109.0) mm, by `U6:6` |
| Heat leaves by | the top face 0.537 W, the bottom face 0.533 W |
| Grid | 0.5 mm, 233709 nodes; on a 1 mm grid the hottest point is at 95.0 °C (-3.4 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.4 | 87.1 | 89.9 |
| `U4` | 0.15 | 82.6 | 82.9 |
| `U6` | 0.12 | 92.2 | 96.0 |
| `U8` | 0.08 | 89.6 | 91.6 |
| `U10` | 0.12 | 91.3 | 94.1 |
| `U12` | 0.1 | 91.5 | 94.7 |
| `U13` | 0.1 | 91.0 | 92.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U6` | 96.0 |
| `U12` | 94.7 |
| `U10` | 94.1 |
| `U13` | 92.5 |
| `C23` | 92.0 |
| `U8` | 91.6 |
| `R20` | 91.6 |
| `R21` | 91.4 |
| `C83` | 90.8 |
| `C21` | 90.6 |

## The board as it was modelled

| Layer |  | Thickness | Conductivity, W/(m K) |
|---|---|---|---|
| F.Cu | copper | 35 µm | 390 |
| dielectric 1 | sheet | 0.075 mm | 0.3 |
| In1.Cu | copper | 15 µm | 390 |
| dielectric 2 | sheet | 0.13 mm | 0.3 |
| In2.Cu | copper | 15 µm | 390 |
| dielectric 3 | sheet | 0.14 mm | 0.3 |
| In3.Cu | copper | 15 µm | 390 |
| dielectric 4 | sheet | 0.13 mm | 0.3 |
| In4.Cu | copper | 15 µm | 390 |
| dielectric 5 | sheet | 0.14 mm | 0.3 |
| In5.Cu | copper | 15 µm | 390 |
| dielectric 6 | sheet | 0.15 mm | 0.3 |
| In6.Cu | copper | 15 µm | 390 |
| dielectric 7 | sheet | 0.14 mm | 0.3 |
| In7.Cu | copper | 15 µm | 390 |
| dielectric 8 | sheet | 0.13 mm | 0.3 |
| In8.Cu | copper | 15 µm | 390 |
| dielectric 9 | sheet | 0.14 mm | 0.3 |
| In9.Cu | copper | 15 µm | 390 |
| dielectric 10 | sheet | 0.13 mm | 0.3 |
| In10.Cu | copper | 15 µm | 390 |
| dielectric 11 | sheet | 0.075 mm | 0.3 |
| B.Cu | copper | 35 µm | 390 |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `7314b9704248a8b58d5aad09cf3a13ced899701ac308bfc0b23d027da2a06268` |
| Board commit | `ae41169d7074924dce0b7ce9366424c397e4a867`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `661a2b099170fcce…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal hw/main-board/main-board.kicad_pcb` |
| Run at | 2026-12-23 14:17:03 UTC |

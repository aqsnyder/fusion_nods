# Heat: main-board

**✓ All 5 heat cases are solved, and the 3 with limits are within them**

Steady state: the temperature of the board's copper once it has stopped changing, with the parts giving off the heat the sidecar file says and both faces of the board losing it to the air. The parts' own bodies, and anything bolted to the board, are not in it.

| Case | Air (°C) | Heat (W) | Hottest (°C) | Rise (K) | Hottest at | Result |
|---|---|---|---|---|---|---|
| On the bench at full load, still air at 25 C, no fan | 25 | 3.38 | 144.0 | 119.0 | U7 on F.Cu | no limit set |
| On the bench at full load, small fan, air at 25 C | 25 | 3.38 | 82.5 | 57.5 | U7 on F.Cu | ok |
| In the goggle, pad on the FPGA only, walls at 57 C | 57 | 2.18 | 115.1 | 58.1 | U7 on F.Cu | no limit set |
| In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C | 57 | 1.15 | 92.2 | 35.2 | U6 on F.Cu | ok |
| The same with both infrared lights at full power, walls at 68 C | 68 | 1.15 | 103.2 | 35.2 | U6 on F.Cu | ok |

No heat case has moved since the record of 2026-12-25 00:46 UTC (the board file has changed since).

## On the bench at full load, still air at 25 C, no fan

![On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer](heat1_On_the_bench_at_full_load__still_air_at_25_C__no.png)

*On the bench at full load, still air at 25 C, no fan: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.38 W |
| Air | 25 °C; the top face loses 9 W/(m² K) to it and the bottom face 9 |
| Hottest copper | 144.0 °C, 119.0 K over the air, on F.Cu at (162.0, 98.5) mm, by `U7:7` |
| Heat leaves by | the top face 1.69 W, the bottom face 1.69 W |
| Grid | 0.5 mm, 231982 nodes; on a 1 mm grid the hottest point is at 141.9 °C (-1.8 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 128.1 | 136.5 |
| `U2` | 0.35 | 114.4 | 122.8 |
| `U4` | 0.15 | 104.2 | 106.5 |
| `U6` | 0.2 | 126.5 | 132.6 |
| `U7` | 0.4 | 133.8 | 144.0 |
| `U8` | 0.08 | 128.9 | 131.1 |
| `U9` | 0.08 | 125.8 | 128.2 |
| `U10` | 0.12 | 125.7 | 128.6 |
| `U11` | 0.2 | 125.8 | 131.9 |
| `U12` | 0.1 | 124.6 | 127.7 |
| `U13` | 0.1 | 125.2 | 127.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 144.0 |
| `U1` | 136.5 |
| `U6` | 132.6 |
| `U11` | 131.9 |
| `R30` | 131.5 |
| `U8` | 131.1 |
| `C33` | 130.0 |
| `R32` | 129.9 |
| `R31` | 129.6 |
| `C144` | 129.5 |

## On the bench at full load, small fan, air at 25 C

![On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer](heat2_On_the_bench_at_full_load__small_fan__air_at_25_.png)

*On the bench at full load, small fan, air at 25 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 3.38 W |
| Air | 25 °C; the top face loses 25 W/(m² K) to it and the bottom face 25 |
| Hottest copper | 82.5 °C, 57.5 K over the air, on F.Cu at (162.0, 98.5) mm, by `U7:7` |
| Heat leaves by | the top face 1.7 W, the bottom face 1.68 W |
| Grid | 0.5 mm, 231982 nodes; on a 1 mm grid the hottest point is at 80.7 °C (-3.0 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 1.6 | 68.2 | 75.4 |
| `U2` | 0.35 | 57.7 | 65.0 |
| `U4` | 0.15 | 49.9 | 51.5 |
| `U6` | 0.2 | 64.5 | 70.5 |
| `U7` | 0.4 | 72.3 | 82.5 |
| `U8` | 0.08 | 67.3 | 69.5 |
| `U9` | 0.08 | 64.0 | 66.4 |
| `U10` | 0.12 | 63.7 | 66.6 |
| `U11` | 0.2 | 63.8 | 69.9 |
| `U12` | 0.1 | 62.7 | 65.7 |
| `U13` | 0.1 | 63.2 | 65.0 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 82.5 |
| `U1` | 75.4 |
| `U6` | 70.5 |
| `U11` | 69.9 |
| `R30` | 69.8 |
| `U8` | 69.5 |
| `C137` | 68.6 |
| `C109` | 68.5 |
| `R32` | 68.5 |
| `C154` | 68.4 |

## In the goggle, pad on the FPGA only, walls at 57 C

![In the goggle, pad on the FPGA only, walls at 57 C: the temperature of the copper, layer by layer](heat3_In_the_goggle__pad_on_the_FPGA_only__walls_at_57.png)

*In the goggle, pad on the FPGA only, walls at 57 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 2.18 W |
| Air | 57 °C; the top face loses 15 W/(m² K) to it and the bottom face 15 |
| Hottest copper | 115.1 °C, 58.1 K over the air, on F.Cu at (162.0, 98.5) mm, by `U7:7` |
| Heat leaves by | the top face 1.09 W, the bottom face 1.09 W |
| Grid | 0.5 mm, 231982 nodes; on a 1 mm grid the hottest point is at 113.5 °C (-2.8 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.4 | 94.5 | 99.5 |
| `U2` | 0.35 | 89.8 | 94.4 |
| `U4` | 0.15 | 85.3 | 86.4 |
| `U6` | 0.2 | 104.6 | 110.8 |
| `U7` | 0.4 | 105.6 | 115.1 |
| `U8` | 0.08 | 100.0 | 101.7 |
| `U9` | 0.08 | 100.7 | 102.8 |
| `U10` | 0.12 | 102.1 | 104.9 |
| `U11` | 0.2 | 103.7 | 110.0 |
| `U12` | 0.1 | 102.1 | 105.4 |
| `U13` | 0.1 | 101.9 | 103.6 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U7` | 115.1 |
| `U6` | 110.8 |
| `U11` | 110.0 |
| `U12` | 105.4 |
| `U10` | 104.9 |
| `R30` | 104.4 |
| `C23` | 104.1 |
| `U13` | 103.6 |
| `R20` | 103.4 |
| `C33` | 103.1 |

## In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C

![In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C: the temperature of the copper, layer by layer](heat4_In_the_goggle__pads_on_U1__U2__U7__U9_and_U11__w.png)

*In the goggle, pads on U1, U2, U7, U9 and U11, walls at 57 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.15 W |
| Air | 57 °C; the top face loses 15 W/(m² K) to it and the bottom face 15 |
| Hottest copper | 92.2 °C, 35.2 K over the air, on F.Cu at (188.0, 109.0) mm, by `U6:6` |
| Heat leaves by | the top face 0.577 W, the bottom face 0.573 W |
| Grid | 0.5 mm, 231982 nodes; on a 1 mm grid the hottest point is at 90.7 °C (-4.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.4 | 77.1 | 80.2 |
| `U4` | 0.15 | 72.1 | 72.4 |
| `U6` | 0.2 | 85.9 | 92.2 |
| `U8` | 0.08 | 80.1 | 82.0 |
| `U10` | 0.12 | 82.4 | 85.2 |
| `U12` | 0.1 | 83.4 | 86.8 |
| `U13` | 0.1 | 82.3 | 83.9 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U6` | 92.2 |
| `U12` | 86.8 |
| `C23` | 85.6 |
| `U10` | 85.2 |
| `R20` | 84.8 |
| `R21` | 84.1 |
| `U13` | 83.9 |
| `C21` | 83.4 |
| `FID2` | 83.3 |
| `J7` | 83.1 |

## The same with both infrared lights at full power, walls at 68 C

![The same with both infrared lights at full power, walls at 68 C: the temperature of the copper, layer by layer](heat5_The_same_with_both_infrared_lights_at_full_power.png)

*The same with both infrared lights at full power, walls at 68 C: the temperature of the copper, layer by layer*

|  |  |
|---|---|
| Heat into the board | 1.15 W |
| Air | 68 °C; the top face loses 15 W/(m² K) to it and the bottom face 15 |
| Hottest copper | 103.2 °C, 35.2 K over the air, on F.Cu at (188.0, 109.0) mm, by `U6:6` |
| Heat leaves by | the top face 0.577 W, the bottom face 0.573 W |
| Grid | 0.5 mm, 231982 nodes; on a 1 mm grid the hottest point is at 101.7 °C (-4.3 % of the rise) |

| Heat from | W | Its pads (°C) | Hottest of them (°C) |
|---|---|---|---|
| `U1` | 0.4 | 88.1 | 91.2 |
| `U4` | 0.15 | 83.1 | 83.4 |
| `U6` | 0.2 | 96.9 | 103.2 |
| `U8` | 0.08 | 91.1 | 93.0 |
| `U10` | 0.12 | 93.4 | 96.2 |
| `U12` | 0.1 | 94.4 | 97.8 |
| `U13` | 0.1 | 93.3 | 94.9 |

| The ten hottest parts, by their pads | °C |
|---|---|
| `U6` | 103.2 |
| `U12` | 97.8 |
| `C23` | 96.6 |
| `U10` | 96.2 |
| `R20` | 95.8 |
| `R21` | 95.1 |
| `U13` | 94.9 |
| `C21` | 94.4 |
| `FID2` | 94.3 |
| `J7` | 94.1 |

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
| Board checksum (SHA-256) | `025a76ca4da3d9a8e6b0e5a3d3515bd67b33a1f0a8cb0fa30952a7ffaebd3d84` |
| Board commit | `b8ff9b3860dace7e258145ea2514a4277fadf3b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `61ade17276336e71…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the board as a network of thermal conductances, solved by conjugate gradients (SciPy) |
| Command | `kicad-physics thermal main-board.kicad_pcb` |
| Run at | 2026-12-25 05:36:08 UTC |

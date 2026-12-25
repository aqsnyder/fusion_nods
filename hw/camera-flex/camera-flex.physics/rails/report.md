# DC rails: camera-flex

**✓ All 2 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| VCAM: board A to board B, 3.8 V | `VCAM` | 0.3 | 27.43 | 8.2 | 2 | 21 | – | ok |
| GND: board B's return | `GND` | 0.3 | 4.10 | 1.2 | 0 | 10 | 0.03 | ok |

No rail has moved since the record of 2026-12-22 13:25 UTC (the board file has changed since).

## VCAM: board A to board B, 3.8 V

![VCAM: board A to board B, 3.8 V: current density and voltage drop in the copper of VCAM](rail1_VCAM__board_A_to_board_B__3_8_V.png)

*VCAM: board A to board B, 3.8 V: current density and voltage drop in the copper of VCAM*

|  |  |
|---|---|
| Net | `VCAM` |
| Current in at | `J2:10`, `J2:11`, `J2:12`, `J2:9` |
| Current out at | `J1:28, J1:29, J1:30, J1:31`, 0.3 A |
| Resistance | 27.435 mΩ |
| Drop | 8.23 mV |
| Heat in the copper | 2.5 mW |
| Peak current density | 21 A/mm² on F.Cu near (137.2, 102.8) mm, averaged over 0.5 mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 685 nodes; on a 0.5 mm grid the drop is 8.14 mV (-1.1 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J2:9` | 0.076 |
| `J2:10` | 0.076 |
| `J2:11` | 0.076 |
| `J2:12` | 0.072 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J1:28` | 0.073 |
| `J1:29` | 0.076 |
| `J1:30` | 0.076 |
| `J1:31` | 0.075 |

## GND: board B's return

![GND: board B's return: current density and voltage drop in the copper of GND](rail2_GND__board_B_s_return.png)

*GND: board B's return: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J1:1`, `J1:10`, `J1:13`, `J1:16`, `J1:18`, `J1:21`, `J1:26`, `J1:27`, `J1:32`, `J1:33`, `J1:34`, `J1:35`, `J1:36`, `J1:37`, `J1:38`, `J1:39`, `J1:4`, `J1:7` |
| Current out at | `J2:39, J2:36, J2:33, J2:30, J2:27, J2:24, J2:22, J2:19, J2:14, J2:13, J2:8, J2:7, J2:6, J2:5, J2:4, J2:3, J2:2, J2:1`, 0.3 A |
| Resistance | 4.099 mΩ |
| Drop | 1.23 mV |
| Heat in the copper | 0.4 mW |
| Peak current density | 10 A/mm² on F.Cu near (141.2, 117.8) mm, averaged over 0.5 mm |
| Vias | 31 carry 1 % of the current or more; the largest carries 0.03 A at (134.35, 106.30) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 7045 nodes; on a 0.5 mm grid the drop is 1.26 mV (+2.7 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 0.018 |
| `J1:4` | 0.022 |
| `J1:7` | 0.011 |
| `J1:10` | 0.022 |
| `J1:13` | 0.011 |
| `J1:16` | 0.021 |
| `J1:18` | 0.016 |
| `J1:21` | 0.021 |
| `J1:26` | 0.017 |
| `J1:27` | 0.010 |
| `J1:32` | 0.018 |
| `J1:33` | 0.012 |
| `J1:34` | 0.015 |
| `J1:35` | 0.020 |
| `J1:36` | 0.015 |
| `J1:37` | 0.012 |
| `J1:38` | 0.018 |
| `J1:39` | 0.019 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J2:39` | 0.021 |
| `J2:36` | 0.019 |
| `J2:33` | 0.014 |
| `J2:30` | 0.019 |
| `J2:27` | 0.014 |
| `J2:24` | 0.017 |
| `J2:22` | 0.020 |
| `J2:19` | 0.019 |
| `J2:14` | 0.021 |
| `J2:13` | 0.011 |
| `J2:8` | 0.014 |
| `J2:7` | 0.011 |
| `J2:6` | 0.020 |
| `J2:5` | 0.016 |
| `J2:4` | 0.020 |
| `J2:3` | 0.011 |
| `J2:2` | 0.019 |
| `J2:1` | 0.016 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (134.35, 106.30) | 0.2 | 0.03 |
| (138.20, 117.90) | 0.2 | 0.02 |
| (136.10, 106.30) | 0.2 | 0.02 |
| (141.20, 106.30) | 0.2 | 0.02 |
| (143.00, 106.30) | 0.2 | 0.02 |

## Where this came from

|  |  |
|---|---|
| Board file | `camera-flex.kicad_pcb` |
| Board checksum (SHA-256) | `99f4d49c1281ee661aa3caa96adb415bab62b99fe5edf8fa89fb0fb4d62b4bf7` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `camera-flex.physics.toml` (SHA-256 `4e5337bda7766c89…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics rails camera-flex.kicad_pcb` |
| Run at | 2026-12-25 20:42:08 UTC |

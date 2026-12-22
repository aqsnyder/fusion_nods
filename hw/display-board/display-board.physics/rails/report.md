# DC rails: display-board

**✓ All 5 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +5V: J1 to the three converters | `+5V` | 0.56 | – | 2.0 | 1 | 37 | 0.25 | ok |
| VPOS: U3 to the 5.9 V regulator | `VPOS` | 0.18 | 69.21 | 12.5 | 2 | 19 | 0.18 | ok |
| AVDD: U4 to the screen connector | `AVDD` | 0.18 | – | 10.1 | 1 | 33 | 0.18 | ok |
| AVEE: U7 to the screen connector | `AVEE` | 0.18 | – | 4.9 | 1 | 18 | 0.07 | ok |
| +1V8: L1 to the screen connector | `+1V8` | 0.2 | – | 25.7 | 5 | 38 | 0.20 | ok |

No rail has moved since the record of 2026-12-22 12:29 UTC (the board file has changed since).

## +5V: J1 to the three converters

![+5V: J1 to the three converters: current density and voltage drop in the copper of +5V](rail1_5V__J1_to_the_three_converters.png)

*+5V: J1 to the three converters: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `J1:3`, `J1:4` |
| Loads | 3, 0.56 A together |
| Largest drop | 1.99 mV |
| Heat in the copper | 0.9 mW |
| Peak current density | 37 A/mm² on F.Cu near (145.2, 110.2) mm, averaged over 0.5 mm |
| Vias | 15 carry 1 % of the current or more; the largest carries 0.25 A at (145.09, 112.27) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 4750 nodes; on a 0.5 mm grid the drop is 2.03 mV (+2.0 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `L2:1` | 0.29 | 1.53 |
| `U7:1` | 0.18 | 1.99 |
| `U2:3` | 0.09 | 1.32 |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:3` | 0.429 |
| `J1:4` | 0.131 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (145.09, 112.27) | 0.2 | 0.25 |
| (146.90, 111.75) | 0.2 | 0.17 |
| (147.60, 111.75) | 0.2 | 0.14 |
| (153.76, 107.77) | 0.2 | 0.09 |
| (152.93, 92.17) | 0.2 | 0.08 |

## VPOS: U3 to the 5.9 V regulator

![VPOS: U3 to the 5.9 V regulator: current density and voltage drop in the copper of VPOS](rail2_VPOS__U3_to_the_5_9_V_regulator.png)

*VPOS: U3 to the 5.9 V regulator: current density and voltage drop in the copper of VPOS*

|  |  |
|---|---|
| Net | `VPOS` |
| Current in at | `U3:5` |
| Current out at | `U4:6`, 0.18 A |
| Resistance | 69.207 mΩ |
| Drop | 12.46 mV |
| Heat in the copper | 2.2 mW |
| Peak current density | 19 A/mm² on F.Cu near (150.8, 107.8) mm, averaged over 0.5 mm |
| Vias | 6 carry 1 % of the current or more; the largest carries 0.18 A at (133.80, 91.60) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 518 nodes; on a 0.5 mm grid the drop is 12.71 mV (+2.1 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (133.80, 91.60) | 0.2 | 0.18 |
| (150.25, 104.45) | 0.2 | 0.18 |
| (150.55, 108.40) | 0.2 | 0.18 |
| (152.85, 108.65) | 0.2 | 0.18 |
| (149.05, 95.45) | 0.2 | 0.18 |

## AVDD: U4 to the screen connector

![AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD](rail3_AVDD__U4_to_the_screen_connector.png)

*AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD*

|  |  |
|---|---|
| Net | `AVDD` |
| Current in at | `U4:1` |
| Loads | 5, 0.18 A together |
| Largest drop | 10.14 mV |
| Heat in the copper | 1.5 mW |
| Peak current density | 33 A/mm² on F.Cu near (124.8, 93.2) mm, averaged over 0.5 mm |
| Vias | 8 carry 1 % of the current or more; the largest carries 0.18 A at (124.80, 95.65) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 595 nodes; on a 0.5 mm grid the drop is 10.41 mV (+2.6 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:6` | 0.036 | 10.13 |
| `J2:7` | 0.036 | 9.79 |
| `J2:8` | 0.036 | 10.14 |
| `J2:71` | 0.036 | 5.54 |
| `J2:72` | 0.036 | 5.35 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (124.80, 95.65) | 0.2 | 0.18 |
| (127.15, 96.00) | 0.2 | 0.18 |
| (143.60, 92.95) | 0.2 | 0.11 |
| (146.75, 96.85) | 0.2 | 0.11 |
| (133.25, 94.15) | 0.2 | 0.11 |

## AVEE: U7 to the screen connector

![AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE](rail4_AVEE__U7_to_the_screen_connector.png)

*AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE*

|  |  |
|---|---|
| Net | `AVEE` |
| Current in at | `U7:4` |
| Loads | 5, 0.18 A together |
| Largest drop | 4.93 mV |
| Heat in the copper | 0.5 mW |
| Peak current density | 18 A/mm² on F.Cu near (150.8, 96.2) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.07 A at (145.35, 93.25) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 564 nodes; on a 0.5 mm grid the drop is 4.92 mV (-0.2 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:2` | 0.036 | 2.06 |
| `J2:3` | 0.036 | 1.04 |
| `J2:4` | 0.036 | 2.08 |
| `J2:79` | 0.036 | 4.70 |
| `J2:80` | 0.036 | 4.93 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (145.35, 93.25) | 0.2 | 0.07 |
| (147.95, 93.55) | 0.2 | 0.07 |
| (152.30, 99.65) | 0.2 | 0.07 |
| (151.20, 100.75) | 0.2 | 0.07 |

## +1V8: L1 to the screen connector

![+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8](rail5_1V8__L1_to_the_screen_connector.png)

*+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `L1:2` |
| Loads | 4, 0.2 A together |
| Largest drop | 25.67 mV |
| Heat in the copper | 4.8 mW |
| Peak current density | 38 A/mm² on B.Cu near (125.8, 107.2) mm, averaged over 0.5 mm |
| Vias | 15 carry 1 % of the current or more; the largest carries 0.20 A at (152.00, 114.05) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1291 nodes; on a 0.5 mm grid the drop is 25.93 mV (+1.0 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:26` | 0.05 | 25.67 |
| `J2:27` | 0.05 | 25.42 |
| `J2:64` | 0.05 | 21.89 |
| `J2:65` | 0.05 | 22.14 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (152.00, 114.05) | 0.2 | 0.20 |
| (143.60, 114.25) | 0.2 | 0.20 |
| (134.15, 113.30) | 0.2 | 0.20 |
| (137.95, 113.30) | 0.2 | 0.20 |
| (128.85, 113.55) | 0.2 | 0.20 |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `765449681cf5aa55dc0186578a3eb7678ceba6cc450bcc7c435d50db3aa2e513` |
| Board commit | `9e976ac7b03392e252c912c7efa2e99ed9f319b5`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `ae4a002b1c99b960…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-22 12:32:44 UTC |

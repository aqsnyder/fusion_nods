# DC rails: display-board

**✓ All 5 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +5V: J1 to the three converters | `+5V` | 0.56 | – | 2.2 | 1 | 37 | 0.23 | ok |
| VPOS: U3 to the 5.9 V regulator | `VPOS` | 0.18 | 65.06 | 11.7 | 2 | 22 | 0.18 | ok |
| AVDD: U4 to the screen connector | `AVDD` | 0.18 | – | 11.5 | 2 | 33 | 0.18 | ok |
| AVEE: U7 to the screen connector | `AVEE` | 0.18 | – | 5.8 | 1 | 30 | – | ok |
| +1V8: L1 to the screen connector | `+1V8` | 0.2 | – | 10.4 | 2 | 24 | 0.14 | ok |

No rail has moved since the record of 2026-12-22 14:24 UTC (the board file has changed since).

## +5V: J1 to the three converters

![+5V: J1 to the three converters: current density and voltage drop in the copper of +5V](rail1_5V__J1_to_the_three_converters.png)

*+5V: J1 to the three converters: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `J1:3`, `J1:4` |
| Loads | 3, 0.56 A together |
| Largest drop | 2.23 mV |
| Heat in the copper | 1.0 mW |
| Peak current density | 37 A/mm² on F.Cu near (145.2, 110.2) mm, averaged over 0.5 mm |
| Vias | 14 carry 1 % of the current or more; the largest carries 0.23 A at (145.09, 112.27) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 4125 nodes; on a 0.5 mm grid the drop is 2.26 mV (+1.5 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `L2:1` | 0.29 | 1.63 |
| `U7:1` | 0.18 | 2.23 |
| `U2:3` | 0.09 | 1.38 |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:3` | 0.429 |
| `J1:4` | 0.131 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (145.09, 112.27) | 0.2 | 0.23 |
| (146.90, 111.75) | 0.2 | 0.18 |
| (147.60, 111.75) | 0.2 | 0.16 |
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
| Resistance | 65.064 mΩ |
| Drop | 11.71 mV |
| Heat in the copper | 2.1 mW |
| Peak current density | 22 A/mm² on F.Cu near (150.2, 107.8) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.18 A at (144.75, 92.90) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 459 nodes; on a 0.5 mm grid the drop is 11.69 mV (-0.2 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (144.75, 92.90) | 0.2 | 0.18 |
| (150.55, 108.40) | 0.2 | 0.18 |
| (152.85, 108.65) | 0.2 | 0.18 |
| (149.95, 103.35) | 0.2 | 0.18 |

## AVDD: U4 to the screen connector

![AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD](rail3_AVDD__U4_to_the_screen_connector.png)

*AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD*

|  |  |
|---|---|
| Net | `AVDD` |
| Current in at | `U4:1` |
| Loads | 5, 0.18 A together |
| Largest drop | 11.53 mV |
| Heat in the copper | 1.8 mW |
| Peak current density | 33 A/mm² on F.Cu near (124.8, 93.2) mm, averaged over 0.5 mm |
| Vias | 6 carry 1 % of the current or more; the largest carries 0.18 A at (129.40, 98.75) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 515 nodes; on a 0.5 mm grid the drop is 11.60 mV (+0.6 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:76` | 0.036 | 11.36 |
| `J2:75` | 0.036 | 11.53 |
| `J2:74` | 0.036 | 11.35 |
| `J2:11` | 0.036 | 7.75 |
| `J2:10` | 0.036 | 7.57 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (129.40, 98.75) | 0.2 | 0.18 |
| (124.80, 95.65) | 0.2 | 0.18 |
| (126.20, 95.65) | 0.2 | 0.18 |
| (128.00, 97.80) | 0.2 | 0.18 |
| (133.80, 95.15) | 0.2 | 0.18 |

## AVEE: U7 to the screen connector

![AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE](rail4_AVEE__U7_to_the_screen_connector.png)

*AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE*

|  |  |
|---|---|
| Net | `AVEE` |
| Current in at | `U7:4` |
| Loads | 5, 0.18 A together |
| Largest drop | 5.79 mV |
| Heat in the copper | 0.7 mW |
| Peak current density | 30 A/mm² on F.Cu near (150.8, 96.2) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 564 nodes; on a 0.5 mm grid the drop is 5.77 mV (-0.3 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:80` | 0.036 | 2.14 |
| `J2:79` | 0.036 | 2.40 |
| `J2:78` | 0.036 | 2.22 |
| `J2:3` | 0.036 | 5.79 |
| `J2:2` | 0.036 | 5.42 |

## +1V8: L1 to the screen connector

![+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8](rail5_1V8__L1_to_the_screen_connector.png)

*+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `L1:2` |
| Loads | 4, 0.2 A together |
| Largest drop | 10.37 mV |
| Heat in the copper | 2.0 mW |
| Peak current density | 24 A/mm² on In2.Cu near (143.2, 94.2) mm, averaged over 0.5 mm |
| Vias | 18 carry 1 % of the current or more; the largest carries 0.14 A at (142.10, 94.90) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1402 nodes; on a 0.5 mm grid the drop is 10.38 mV (+0.1 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:56` | 0.05 | 9.72 |
| `J2:55` | 0.05 | 9.97 |
| `J2:18` | 0.05 | 10.05 |
| `J2:17` | 0.05 | 10.37 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (142.10, 94.90) | 0.2 | 0.14 |
| (149.10, 95.40) | 0.2 | 0.14 |
| (146.75, 102.65) | 0.2 | 0.14 |
| (148.30, 94.80) | 0.2 | 0.14 |
| (147.25, 103.35) | 0.2 | 0.14 |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `641f6fca05d63c324f1f53fe3868229cb448124f3095f9c820adc72b8ce49ecd` |
| Board commit | `f8e07bdc6eec52fa72d931ff86b1bbf83bf552b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `2f13b40ddc82df73…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-22 14:27:16 UTC |

# DC rails: display-board

**✓ All 7 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +5V_IN: J1's three contacts to U10 | `+5V_IN` | 0.56 | 5.94 | 3.3 | 2 | 83 | – | ok |
| +5V: U10 to the three converters | `+5V` | 0.56 | – | 2.8 | 1 | 23 | 0.23 | ok |
| +5V: the store to the three converters, after a plug is pulled | `+5V` | 0.56 | – | 1.9 | 1 | 11 | 0.11 | ok |
| VPOS: U3 to the 5.9 V regulator | `VPOS` | 0.18 | 66.22 | 11.9 | 2 | 21 | 0.18 | ok |
| AVDD: U4 to the screen connector | `AVDD` | 0.18 | – | 18.5 | 3 | 71 | 0.18 | ok |
| AVEE: U7 to the screen connector | `AVEE` | 0.18 | – | 5.7 | 1 | 30 | – | ok |
| +1V8: L1 to the screen connector | `+1V8` | 0.2 | – | 15.0 | 3 | 36 | 0.10 | ok |

No rail has moved since the record of 2027-01-01 05:56 UTC (the board file has changed since).

## +5V_IN: J1's three contacts to U10

![+5V_IN: J1's three contacts to U10: current density and voltage drop in the copper of +5V_IN](rail1_5V_IN__J1_s_three_contacts_to_U10.png)

*+5V_IN: J1's three contacts to U10: current density and voltage drop in the copper of +5V_IN*

|  |  |
|---|---|
| Net | `+5V_IN` |
| Current in at | `J1:3`, `J1:4`, `J1:5` |
| Current out at | `U10:5`, 0.56 A |
| Resistance | 5.936 mΩ |
| Drop | 3.32 mV |
| Heat in the copper | 1.9 mW |
| Peak current density | 83 A/mm² on F.Cu near (145.8, 114.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 302 nodes; on a 0.5 mm grid the drop is 3.28 mV (-1.3 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:3` | 0.428 |
| `J1:4` | 0.132 |
| `J1:5` | 0.000 |

## +5V: U10 to the three converters

![+5V: U10 to the three converters: current density and voltage drop in the copper of +5V](rail2_5V__U10_to_the_three_converters.png)

*+5V: U10 to the three converters: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `U10:6` |
| Loads | 3, 0.56 A together |
| Largest drop | 2.76 mV |
| Heat in the copper | 1.2 mW |
| Peak current density | 23 A/mm² on F.Cu near (146.8, 116.2) mm, averaged over 0.5 mm |
| Vias | 25 carry 1 % of the current or more; the largest carries 0.23 A at (145.73, 119.82) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 9294 nodes; on a 0.5 mm grid the drop is 2.85 mV (+3.2 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `L2:1` | 0.29 | 1.96 |
| `U7:1` | 0.18 | 2.76 |
| `U2:3` | 0.09 | 1.41 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (145.73, 119.82) | 0.2 | 0.23 |
| (153.76, 107.77) | 0.2 | 0.11 |
| (152.49, 106.20) | 0.2 | 0.09 |
| (152.93, 92.17) | 0.2 | 0.08 |
| (150.94, 116.05) | 0.2 | 0.07 |

## +5V: the store to the three converters, after a plug is pulled

![+5V: the store to the three converters, after a plug is pulled: current density and voltage drop in the copper of +5V](rail3_5V__the_store_to_the_three_converters__after_a_p.png)

*+5V: the store to the three converters, after a plug is pulled: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `C60:1`, `C61:1`, `C62:1`, `C63:1`, `C64:1` |
| Loads | 3, 0.56 A together |
| Largest drop | 1.90 mV |
| Heat in the copper | 0.7 mW |
| Peak current density | 11 A/mm² on In2.Cu near (153.8, 114.8) mm, averaged over 0.5 mm |
| Vias | 25 carry 1 % of the current or more; the largest carries 0.11 A at (153.76, 107.77) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 9294 nodes; on a 0.5 mm grid the drop is 1.89 mV (-0.5 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `L2:1` | 0.29 | 1.10 |
| `U7:1` | 0.18 | 1.90 |
| `U2:3` | 0.09 | 0.57 |

| How the current divides between the pads it enters at | A |
|---|---|
| `C60:1` | 0.229 |
| `C61:1` | 0.175 |
| `C62:1` | 0.145 |
| `C63:1` | 0.006 |
| `C64:1` | 0.005 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (153.76, 107.77) | 0.2 | 0.11 |
| (152.49, 106.20) | 0.2 | 0.09 |
| (152.93, 92.17) | 0.2 | 0.08 |
| (150.94, 116.05) | 0.2 | 0.08 |
| (149.26, 117.03) | 0.2 | 0.08 |

## VPOS: U3 to the 5.9 V regulator

![VPOS: U3 to the 5.9 V regulator: current density and voltage drop in the copper of VPOS](rail4_VPOS__U3_to_the_5_9_V_regulator.png)

*VPOS: U3 to the 5.9 V regulator: current density and voltage drop in the copper of VPOS*

|  |  |
|---|---|
| Net | `VPOS` |
| Current in at | `U3:5` |
| Current out at | `U4:6`, 0.18 A |
| Resistance | 66.221 mΩ |
| Drop | 11.92 mV |
| Heat in the copper | 2.1 mW |
| Peak current density | 21 A/mm² on B.Cu near (149.2, 102.8) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.18 A at (150.55, 107.70) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 479 nodes; on a 0.5 mm grid the drop is 12.00 mV (+0.7 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (150.55, 107.70) | 0.2 | 0.18 |
| (152.85, 108.65) | 0.2 | 0.18 |
| (150.05, 105.00) | 0.2 | 0.18 |
| (147.90, 95.15) | 0.2 | 0.18 |

## AVDD: U4 to the screen connector

![AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD](rail5_AVDD__U4_to_the_screen_connector.png)

*AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD*

|  |  |
|---|---|
| Net | `AVDD` |
| Current in at | `U4:1` |
| Loads | 5, 0.18 A together |
| Largest drop | 18.50 mV |
| Heat in the copper | 3.0 mW |
| Peak current density | 71 A/mm² on In2.Cu near (129.8, 101.2) mm, averaged over 0.5 mm |
| Vias | 8 carry 1 % of the current or more; the largest carries 0.18 A at (124.40, 97.15) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 593 nodes; on a 0.5 mm grid the drop is 19.23 mV (+4.0 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:76` | 0.036 | 18.34 |
| `J2:75` | 0.036 | 18.50 |
| `J2:74` | 0.036 | 18.32 |
| `J2:11` | 0.036 | 14.75 |
| `J2:10` | 0.036 | 14.57 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (124.40, 97.15) | 0.2 | 0.18 |
| (128.45, 101.45) | 0.2 | 0.18 |
| (124.00, 95.70) | 0.2 | 0.18 |
| (130.90, 100.30) | 0.2 | 0.18 |
| (131.30, 97.00) | 0.2 | 0.18 |

## AVEE: U7 to the screen connector

![AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE](rail6_AVEE__U7_to_the_screen_connector.png)

*AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE*

|  |  |
|---|---|
| Net | `AVEE` |
| Current in at | `U7:4` |
| Loads | 5, 0.18 A together |
| Largest drop | 5.67 mV |
| Heat in the copper | 0.6 mW |
| Peak current density | 30 A/mm² on F.Cu near (150.8, 96.2) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 580 nodes; on a 0.5 mm grid the drop is 5.53 mV (-2.6 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:80` | 0.036 | 1.98 |
| `J2:79` | 0.036 | 2.17 |
| `J2:78` | 0.036 | 2.04 |
| `J2:3` | 0.036 | 5.67 |
| `J2:2` | 0.036 | 5.30 |

## +1V8: L1 to the screen connector

![+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8](rail7_1V8__L1_to_the_screen_connector.png)

*+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `L1:2` |
| Loads | 4, 0.2 A together |
| Largest drop | 14.98 mV |
| Heat in the copper | 2.8 mW |
| Peak current density | 36 A/mm² on In2.Cu near (141.2, 91.8) mm, averaged over 0.5 mm |
| Vias | 15 carry 1 % of the current or more; the largest carries 0.10 A at (138.15, 94.90) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1712 nodes; on a 0.5 mm grid the drop is 15.26 mV (+1.8 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:56` | 0.05 | 14.73 |
| `J2:55` | 0.05 | 14.98 |
| `J2:18` | 0.05 | 13.39 |
| `J2:17` | 0.05 | 13.71 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (138.15, 94.90) | 0.2 | 0.10 |
| (153.45, 111.20) | 0.2 | 0.10 |
| (145.15, 92.45) | 0.2 | 0.10 |
| (142.60, 92.45) | 0.2 | 0.10 |
| (149.75, 94.85) | 0.2 | 0.10 |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `d33c1e6d303fd82162a85e74b04ba4a8af2ccdd6071844cd3a8dc5ec298b145d` |
| Board commit | `ac9c3ed235c5708f61451e8851fb130d0d5363cd`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `e8d988a631b4cb56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2027-01-01 06:02:36 UTC |

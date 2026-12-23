# DC rails: display-board

**✓ All 7 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +5V_IN: J1's three contacts to U10 | `+5V_IN` | 0.56 | 2.27 | 1.3 | 1 | 37 | – | ok |
| +5V: U10 to the three converters | `+5V` | 0.56 | – | 1.2 | 0 | 20 | 0.21 | ok |
| +5V: the store to the three converters, after a plug is pulled | `+5V` | 0.56 | – | 1.0 | 0 | 7 | 0.10 | ok |
| VPOS: U3 to the 5.9 V regulator | `VPOS` | 0.18 | 67.05 | 12.1 | 2 | 19 | 0.18 | ok |
| AVDD: U4 to the screen connector | `AVDD` | 0.18 | – | 12.3 | 2 | 33 | 0.18 | ok |
| AVEE: U7 to the screen connector | `AVEE` | 0.18 | – | 5.9 | 1 | 30 | 0.07 | ok |
| +1V8: L1 to the screen connector | `+1V8` | 0.2 | – | 13.5 | 3 | 20 | 0.13 | ok |

Since the record of 2026-12-22 14:27 UTC (the board file has changed since):

- +5V_IN: J1's three contacts to U10: new, not in that record
- +5V: U10 to the three converters: new, not in that record
- +5V: the store to the three converters, after a plug is pulled: new, not in that record
- VPOS: U3 to the 5.9 V regulator: drop 12.1 mV, was 11.7 (+3 %)
- AVDD: U4 to the screen connector: drop 12.3 mV, was 11.5 (+7 %)
- AVEE: U7 to the screen connector: drop 5.9 mV, was 5.8 (+1 %)
- +1V8: L1 to the screen connector: drop 13.5 mV, was 10.4 (+30 %)
- +5V: J1 to the three converters: in that record, not in the sidecar file now

## +5V_IN: J1's three contacts to U10

![+5V_IN: J1's three contacts to U10: current density and voltage drop in the copper of +5V_IN](rail1_5V_IN__J1_s_three_contacts_to_U10.png)

*+5V_IN: J1's three contacts to U10: current density and voltage drop in the copper of +5V_IN*

|  |  |
|---|---|
| Net | `+5V_IN` |
| Current in at | `J1:3`, `J1:4`, `J1:5` |
| Current out at | `U10:1`, 0.56 A |
| Resistance | 2.273 mΩ |
| Drop | 1.27 mV |
| Heat in the copper | 0.7 mW |
| Peak current density | 37 A/mm² on F.Cu near (145.2, 110.2) mm, averaged over 0.5 mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 164 nodes; on a 0.5 mm grid the drop is 1.15 mV (-9.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:3` | 0.428 |
| `J1:4` | 0.132 |
| `J1:5` | 0.000 |

- the drop moves 10 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## +5V: U10 to the three converters

![+5V: U10 to the three converters: current density and voltage drop in the copper of +5V](rail2_5V__U10_to_the_three_converters.png)

*+5V: U10 to the three converters: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `U10:6` |
| Loads | 3, 0.56 A together |
| Largest drop | 1.17 mV |
| Heat in the copper | 0.5 mW |
| Peak current density | 20 A/mm² on F.Cu near (146.2, 112.2) mm, averaged over 0.5 mm |
| Vias | 16 carry 1 % of the current or more; the largest carries 0.21 A at (145.69, 111.97) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 8599 nodes; on a 0.5 mm grid the drop is 1.16 mV (-0.4 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `L2:1` | 0.29 | 0.70 |
| `U7:1` | 0.18 | 1.17 |
| `U2:3` | 0.09 | 0.40 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (145.69, 111.97) | 0.2 | 0.21 |
| (146.60, 111.90) | 0.2 | 0.12 |
| (153.76, 107.77) | 0.2 | 0.09 |
| (152.93, 92.17) | 0.2 | 0.08 |
| (152.49, 106.20) | 0.2 | 0.08 |

## +5V: the store to the three converters, after a plug is pulled

![+5V: the store to the three converters, after a plug is pulled: current density and voltage drop in the copper of +5V](rail3_5V__the_store_to_the_three_converters__after_a_p.png)

*+5V: the store to the three converters, after a plug is pulled: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `C60:1`, `C61:1` |
| Loads | 3, 0.56 A together |
| Largest drop | 1.01 mV |
| Heat in the copper | 0.4 mW |
| Peak current density | 7 A/mm² on F.Cu near (152.8, 92.8) mm, averaged over 0.5 mm |
| Vias | 24 carry 1 % of the current or more; the largest carries 0.10 A at (153.76, 107.77) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 8599 nodes; on a 0.5 mm grid the drop is 1.01 mV (-0.4 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `L2:1` | 0.29 | 0.55 |
| `U7:1` | 0.18 | 1.01 |
| `U2:3` | 0.09 | 0.32 |

| How the current divides between the pads it enters at | A |
|---|---|
| `C60:1` | 0.341 |
| `C61:1` | 0.219 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (153.76, 107.77) | 0.2 | 0.10 |
| (152.93, 92.17) | 0.2 | 0.08 |
| (152.49, 106.20) | 0.2 | 0.07 |
| (152.00, 116.01) | 0.2 | 0.07 |
| (149.75, 117.05) | 0.2 | 0.06 |

## VPOS: U3 to the 5.9 V regulator

![VPOS: U3 to the 5.9 V regulator: current density and voltage drop in the copper of VPOS](rail4_VPOS__U3_to_the_5_9_V_regulator.png)

*VPOS: U3 to the 5.9 V regulator: current density and voltage drop in the copper of VPOS*

|  |  |
|---|---|
| Net | `VPOS` |
| Current in at | `U3:5` |
| Current out at | `U4:6`, 0.18 A |
| Resistance | 67.054 mΩ |
| Drop | 12.07 mV |
| Heat in the copper | 2.2 mW |
| Peak current density | 19 A/mm² on B.Cu near (148.8, 95.8) mm, averaged over 0.5 mm |
| Vias | 6 carry 1 % of the current or more; the largest carries 0.18 A at (150.55, 108.40) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 509 nodes; on a 0.5 mm grid the drop is 12.40 mV (+2.8 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (150.55, 108.40) | 0.2 | 0.18 |
| (150.05, 105.00) | 0.2 | 0.18 |
| (152.85, 108.65) | 0.2 | 0.18 |
| (148.85, 96.75) | 0.2 | 0.18 |
| (148.85, 97.95) | 0.2 | 0.18 |

## AVDD: U4 to the screen connector

![AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD](rail5_AVDD__U4_to_the_screen_connector.png)

*AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD*

|  |  |
|---|---|
| Net | `AVDD` |
| Current in at | `U4:1` |
| Loads | 5, 0.18 A together |
| Largest drop | 12.29 mV |
| Heat in the copper | 1.9 mW |
| Peak current density | 33 A/mm² on F.Cu near (124.8, 93.2) mm, averaged over 0.5 mm |
| Vias | 6 carry 1 % of the current or more; the largest carries 0.18 A at (124.80, 95.65) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 574 nodes; on a 0.5 mm grid the drop is 12.37 mV (+0.6 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:76` | 0.036 | 12.13 |
| `J2:75` | 0.036 | 12.29 |
| `J2:74` | 0.036 | 12.12 |
| `J2:11` | 0.036 | 8.50 |
| `J2:10` | 0.036 | 8.31 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (124.80, 95.65) | 0.2 | 0.18 |
| (126.20, 95.65) | 0.2 | 0.18 |
| (127.15, 98.35) | 0.2 | 0.18 |
| (133.80, 95.15) | 0.2 | 0.18 |
| (143.85, 93.95) | 0.2 | 0.11 |

## AVEE: U7 to the screen connector

![AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE](rail6_AVEE__U7_to_the_screen_connector.png)

*AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE*

|  |  |
|---|---|
| Net | `AVEE` |
| Current in at | `U7:4` |
| Loads | 5, 0.18 A together |
| Largest drop | 5.85 mV |
| Heat in the copper | 0.6 mW |
| Peak current density | 30 A/mm² on F.Cu near (150.8, 96.2) mm, averaged over 0.5 mm |
| Vias | 2 carry 1 % of the current or more; the largest carries 0.07 A at (136.55, 93.65) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 613 nodes; on a 0.5 mm grid the drop is 5.86 mV (+0.1 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:80` | 0.036 | 1.98 |
| `J2:79` | 0.036 | 2.17 |
| `J2:78` | 0.036 | 2.04 |
| `J2:3` | 0.036 | 5.85 |
| `J2:2` | 0.036 | 5.44 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (136.55, 93.65) | 0.2 | 0.07 |
| (139.40, 93.75) | 0.2 | 0.07 |

## +1V8: L1 to the screen connector

![+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8](rail7_1V8__L1_to_the_screen_connector.png)

*+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `L1:2` |
| Loads | 4, 0.2 A together |
| Largest drop | 13.51 mV |
| Heat in the copper | 2.7 mW |
| Peak current density | 20 A/mm² on In2.Cu near (147.2, 102.2) mm, averaged over 0.5 mm |
| Vias | 23 carry 1 % of the current or more; the largest carries 0.13 A at (150.85, 93.80) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1616 nodes; on a 0.5 mm grid the drop is 13.85 mV (+2.5 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:56` | 0.05 | 13.14 |
| `J2:55` | 0.05 | 13.40 |
| `J2:18` | 0.05 | 13.19 |
| `J2:17` | 0.05 | 13.51 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (150.85, 93.80) | 0.2 | 0.13 |
| (146.65, 91.55) | 0.2 | 0.13 |
| (146.75, 102.85) | 0.2 | 0.13 |
| (145.50, 105.15) | 0.2 | 0.13 |
| (141.45, 94.80) | 0.2 | 0.13 |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `4ff7aeca606ae4d4dce7c35c06a18e1bea9c2742a8ec15dd7a52d4fcc607c4d8` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all hw/display-board/display-board.kicad_pcb` |
| Run at | 2026-12-23 09:09:50 UTC |

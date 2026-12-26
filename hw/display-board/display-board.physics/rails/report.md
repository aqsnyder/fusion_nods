# DC rails: display-board

**✓ All 7 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +5V_IN: J1's three contacts to U10 | `+5V_IN` | 0.56 | 2.27 | 1.3 | 1 | 37 | – | ok |
| +5V: U10 to the three converters | `+5V` | 0.56 | – | 1.9 | 1 | 21 | 0.19 | ok |
| +5V: the store to the three converters, after a plug is pulled | `+5V` | 0.56 | – | 1.9 | 1 | 10 | 0.11 | ok |
| VPOS: U3 to the 5.9 V regulator | `VPOS` | 0.18 | 66.57 | 12.0 | 2 | 22 | 0.18 | ok |
| AVDD: U4 to the screen connector | `AVDD` | 0.18 | – | 11.5 | 2 | 33 | 0.18 | ok |
| AVEE: U7 to the screen connector | `AVEE` | 0.18 | – | 5.7 | 1 | 30 | – | ok |
| +1V8: L1 to the screen connector | `+1V8` | 0.2 | – | 13.4 | 3 | 49 | 0.12 | ok |

Since the record of 2026-12-26 09:29 UTC (the board file has changed since):

- +5V: U10 to the three converters: drop 1.9 mV, was 2.1 (-10 %)
- +5V: the store to the three converters, after a plug is pulled: drop 1.9 mV, was 2.1 (-11 %)
- AVDD: U4 to the screen connector: drop 11.5 mV, was 12.3 (-7 %)
- AVEE: U7 to the screen connector: drop 5.7 mV, was 5.9 (-3 %)
- +1V8: L1 to the screen connector: drop 13.4 mV, was 18.2 (-26 %)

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
| Grid | 0.25 mm, 182 nodes; on a 0.5 mm grid the drop is 1.15 mV (-9.8 %) |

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
| Largest drop | 1.94 mV |
| Heat in the copper | 0.7 mW |
| Peak current density | 21 A/mm² on F.Cu near (146.2, 112.2) mm, averaged over 0.5 mm |
| Vias | 19 carry 1 % of the current or more; the largest carries 0.19 A at (145.69, 111.97) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 9305 nodes; on a 0.5 mm grid the drop is 1.93 mV (-0.4 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `L2:1` | 0.29 | 1.13 |
| `U7:1` | 0.18 | 1.94 |
| `U2:3` | 0.09 | 0.45 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (145.69, 111.97) | 0.2 | 0.19 |
| (153.76, 107.77) | 0.2 | 0.11 |
| (146.60, 111.90) | 0.2 | 0.11 |
| (152.49, 106.20) | 0.2 | 0.09 |
| (152.93, 92.17) | 0.2 | 0.08 |

## +5V: the store to the three converters, after a plug is pulled

![+5V: the store to the three converters, after a plug is pulled: current density and voltage drop in the copper of +5V](rail3_5V__the_store_to_the_three_converters__after_a_p.png)

*+5V: the store to the three converters, after a plug is pulled: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `C60:1`, `C61:1` |
| Loads | 3, 0.56 A together |
| Largest drop | 1.86 mV |
| Heat in the copper | 0.7 mW |
| Peak current density | 10 A/mm² on In2.Cu near (154.2, 113.2) mm, averaged over 0.5 mm |
| Vias | 26 carry 1 % of the current or more; the largest carries 0.11 A at (153.76, 107.77) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 9305 nodes; on a 0.5 mm grid the drop is 1.85 mV (-0.3 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `L2:1` | 0.29 | 1.05 |
| `U7:1` | 0.18 | 1.86 |
| `U2:3` | 0.09 | 0.54 |

| How the current divides between the pads it enters at | A |
|---|---|
| `C60:1` | 0.327 |
| `C61:1` | 0.233 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (153.76, 107.77) | 0.2 | 0.11 |
| (153.49, 115.01) | 0.2 | 0.09 |
| (152.49, 106.20) | 0.2 | 0.09 |
| (152.93, 92.17) | 0.2 | 0.08 |
| (152.00, 116.01) | 0.2 | 0.07 |

## VPOS: U3 to the 5.9 V regulator

![VPOS: U3 to the 5.9 V regulator: current density and voltage drop in the copper of VPOS](rail4_VPOS__U3_to_the_5_9_V_regulator.png)

*VPOS: U3 to the 5.9 V regulator: current density and voltage drop in the copper of VPOS*

|  |  |
|---|---|
| Net | `VPOS` |
| Current in at | `U3:5` |
| Current out at | `U4:6`, 0.18 A |
| Resistance | 66.573 mΩ |
| Drop | 11.98 mV |
| Heat in the copper | 2.2 mW |
| Peak current density | 22 A/mm² on B.Cu near (149.2, 102.8) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.18 A at (150.55, 107.70) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 473 nodes; on a 0.5 mm grid the drop is 12.12 mV (+1.1 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (150.55, 107.70) | 0.2 | 0.18 |
| (150.05, 105.00) | 0.2 | 0.18 |
| (152.85, 108.65) | 0.2 | 0.18 |
| (148.40, 95.75) | 0.2 | 0.18 |

## AVDD: U4 to the screen connector

![AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD](rail5_AVDD__U4_to_the_screen_connector.png)

*AVDD: U4 to the screen connector: current density and voltage drop in the copper of AVDD*

|  |  |
|---|---|
| Net | `AVDD` |
| Current in at | `U4:1` |
| Loads | 5, 0.18 A together |
| Largest drop | 11.48 mV |
| Heat in the copper | 1.8 mW |
| Peak current density | 33 A/mm² on F.Cu near (124.8, 93.2) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.18 A at (127.80, 96.80) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 520 nodes; on a 0.5 mm grid the drop is 11.77 mV (+2.5 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:76` | 0.036 | 11.31 |
| `J2:75` | 0.036 | 11.48 |
| `J2:74` | 0.036 | 11.30 |
| `J2:11` | 0.036 | 7.67 |
| `J2:10` | 0.036 | 7.49 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (127.80, 96.80) | 0.2 | 0.18 |
| (124.00, 95.65) | 0.2 | 0.18 |
| (127.00, 96.00) | 0.2 | 0.18 |
| (133.80, 95.15) | 0.2 | 0.18 |

## AVEE: U7 to the screen connector

![AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE](rail6_AVEE__U7_to_the_screen_connector.png)

*AVEE: U7 to the screen connector: current density and voltage drop in the copper of AVEE*

|  |  |
|---|---|
| Net | `AVEE` |
| Current in at | `U7:4` |
| Loads | 5, 0.18 A together |
| Largest drop | 5.68 mV |
| Heat in the copper | 0.6 mW |
| Peak current density | 30 A/mm² on F.Cu near (150.8, 96.2) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 609 nodes; on a 0.5 mm grid the drop is 5.51 mV (-3.0 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:80` | 0.036 | 1.97 |
| `J2:79` | 0.036 | 2.16 |
| `J2:78` | 0.036 | 2.02 |
| `J2:3` | 0.036 | 5.68 |
| `J2:2` | 0.036 | 5.33 |

## +1V8: L1 to the screen connector

![+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8](rail7_1V8__L1_to_the_screen_connector.png)

*+1V8: L1 to the screen connector: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `L1:2` |
| Loads | 4, 0.2 A together |
| Largest drop | 13.44 mV |
| Heat in the copper | 2.7 mW |
| Peak current density | 49 A/mm² on In2.Cu near (142.2, 92.2) mm, averaged over 0.5 mm |
| Vias | 19 carry 1 % of the current or more; the largest carries 0.12 A at (154.95, 104.80) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1531 nodes; on a 0.5 mm grid the drop is 13.94 mV (+3.7 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:56` | 0.05 | 13.15 |
| `J2:55` | 0.05 | 13.40 |
| `J2:18` | 0.05 | 13.12 |
| `J2:17` | 0.05 | 13.44 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (154.95, 104.80) | 0.2 | 0.12 |
| (152.45, 105.45) | 0.2 | 0.12 |
| (153.45, 111.20) | 0.2 | 0.12 |
| (144.95, 92.05) | 0.2 | 0.12 |
| (141.90, 94.35) | 0.2 | 0.12 |

## Where this came from

|  |  |
|---|---|
| Board file | `display-board.kicad_pcb` |
| Board checksum (SHA-256) | `a6cd9faf6c06ca94d6563e1eadec3a38936bfe87ad5237723c3a098c02e8bb5f` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `display-board.physics.toml` (SHA-256 `58ecba73a4868d56…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all display-board.kicad_pcb` |
| Run at | 2026-12-26 10:37:29 UTC |

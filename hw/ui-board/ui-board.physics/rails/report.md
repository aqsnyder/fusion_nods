# DC rails: ui-board

**✓ All 4 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| VBAT_IN: J1 to the fuse | `VBAT_IN` | 1.08 | 2.46 | 2.7 | 3 | 43 | 0.60 | ok |
| +BATT: fuse to both drivers | `+BATT` | 1.08 | – | 6.2 | 6 | 48 | 0.33 | ok |
| Spot LED anode: L2 to J2 | `/Illuminator drivers/SPOT_LED_A` | 0.94 | 15.11 | 14.2 | 13 | 55 | 0.49 | ok |
| Flood LED anode: L1 to J2 | `/Illuminator drivers/FLOOD_LED_A` | 0.94 | 12.72 | 12.0 | 11 | 54 | – | ok |

Since the record of 2026-12-25 09:04 UTC (the board file has changed since):

- +BATT: fuse to both drivers: drop 6.2 mV, was 3.3 (+86 %)

## VBAT_IN: J1 to the fuse

![VBAT_IN: J1 to the fuse: current density and voltage drop in the copper of VBAT_IN](rail1_VBAT_IN__J1_to_the_fuse.png)

*VBAT_IN: J1 to the fuse: current density and voltage drop in the copper of VBAT_IN*

|  |  |
|---|---|
| Net | `VBAT_IN` |
| Current in at | `J1:17`, `J1:18`, `J1:3`, `J1:4` |
| Current out at | `F1:1`, 1.08 A |
| Resistance | 2.458 mΩ |
| Drop | 2.65 mV |
| Heat in the copper | 2.9 mW |
| Peak current density | 43 A/mm² on F.Cu near (134.8, 107.2) mm, averaged over 0.5 mm |
| Vias | 2 carry 1 % of the current or more; the largest carries 0.60 A at (135.30, 107.00) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 284 nodes; on a 0.5 mm grid the drop is 2.73 mV (+2.7 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:3` | 0.279 |
| `J1:4` | 0.282 |
| `J1:17` | 0.259 |
| `J1:18` | 0.260 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (135.30, 107.00) | 0.3 | 0.60 |
| (135.30, 106.30) | 0.3 | 0.47 |

## +BATT: fuse to both drivers

![+BATT: fuse to both drivers: current density and voltage drop in the copper of +BATT](rail2_BATT__fuse_to_both_drivers.png)

*+BATT: fuse to both drivers: current density and voltage drop in the copper of +BATT*

|  |  |
|---|---|
| Net | `+BATT` |
| Current in at | `F1:2` |
| Loads | 2, 1.08 A together |
| Largest drop | 6.17 mV |
| Heat in the copper | 6.3 mW |
| Peak current density | 48 A/mm² on In1.Cu near (143.2, 102.8) mm, averaged over 0.5 mm |
| Vias | 15 carry 1 % of the current or more; the largest carries 0.33 A at (144.55, 91.10) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 7398 nodes; on a 0.5 mm grid the drop is 6.15 mV (-0.4 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U1:4` | 0.7 | 6.17 |
| `U2:4` | 0.38 | 5.22 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (144.55, 91.10) | 0.2 | 0.33 |
| (133.70, 108.60) | 0.2 | 0.33 |
| (144.55, 90.45) | 0.2 | 0.20 |
| (131.82, 108.75) | 0.2 | 0.18 |
| (135.95, 91.10) | 0.2 | 0.18 |

## Spot LED anode: L2 to J2

![Spot LED anode: L2 to J2: current density and voltage drop in the copper of /Illuminator drivers/SPOT_LED_A](rail3_Spot_LED_anode__L2_to_J2.png)

*Spot LED anode: L2 to J2: current density and voltage drop in the copper of /Illuminator drivers/SPOT_LED_A*

|  |  |
|---|---|
| Net | `/Illuminator drivers/SPOT_LED_A` |
| Current in at | `L2:2` |
| Current out at | `J2:6`, 0.94 A |
| Resistance | 15.107 mΩ |
| Drop | 14.20 mV |
| Heat in the copper | 13.3 mW |
| Peak current density | 55 A/mm² on B.Cu near (140.2, 92.8) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.49 A at (144.10, 102.00) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 373 nodes; on a 0.5 mm grid the drop is 13.85 mV (-2.5 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (144.10, 102.00) | 0.3 | 0.49 |
| (139.95, 93.60) | 0.3 | 0.47 |
| (139.95, 92.90) | 0.3 | 0.47 |
| (144.80, 102.00) | 0.3 | 0.45 |

## Flood LED anode: L1 to J2

![Flood LED anode: L1 to J2: current density and voltage drop in the copper of /Illuminator drivers/FLOOD_LED_A](rail4_Flood_LED_anode__L1_to_J2.png)

*Flood LED anode: L1 to J2: current density and voltage drop in the copper of /Illuminator drivers/FLOOD_LED_A*

|  |  |
|---|---|
| Net | `/Illuminator drivers/FLOOD_LED_A` |
| Current in at | `L1:2` |
| Current out at | `J2:1`, 0.94 A |
| Resistance | 12.722 mΩ |
| Drop | 11.96 mV |
| Heat in the copper | 11.2 mW |
| Peak current density | 54 A/mm² on B.Cu near (148.8, 90.2) mm, averaged over 0.5 mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 290 nodes; on a 0.5 mm grid the drop is 12.18 mV (+1.8 %) |

## Where this came from

|  |  |
|---|---|
| Board file | `ui-board.kicad_pcb` |
| Board checksum (SHA-256) | `4c013ebf247c86ad27b519287f2b03afb2fefdbbe573f541a5d9c995100aa27c` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `0131e94514bb77ae…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics rails ui-board.kicad_pcb` |
| Run at | 2026-12-25 20:41:59 UTC |

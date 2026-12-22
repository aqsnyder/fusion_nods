# DC rails: ui-board

**✓ All 4 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| VBAT_IN: J1 to the fuse | `VBAT_IN` | 1.08 | 2.46 | 2.7 | 3 | 43 | 0.60 | ok |
| +BATT: fuse to both drivers | `+BATT` | 1.08 | – | 3.3 | 3 | 26 | 0.36 | ok |
| Spot LED anode: L2 to J2 | `/Illuminator drivers/SPOT_LED_A` | 0.94 | 15.11 | 14.2 | 13 | 55 | 0.49 | ok |
| Flood LED anode: L1 to J2 | `/Illuminator drivers/FLOOD_LED_A` | 0.94 | 12.72 | 12.0 | 11 | 54 | – | ok |

No rail has moved since the record of 2026-12-22 12:25 UTC (the board file has changed since).

## VBAT_IN: J1 to the fuse

![VBAT_IN: J1 to the fuse: current density and voltage drop in the copper of VBAT_IN](rail1_VBAT_IN__J1_to_the_fuse.png)

*VBAT_IN: J1 to the fuse: current density and voltage drop in the copper of VBAT_IN*

|  |  |
|---|---|
| Net | `VBAT_IN` |
| Current in at | `J1:17`, `J1:18`, `J1:3`, `J1:4` |
| Current out at | `F1:1`, 1.08 A |
| Resistance | 2.459 mΩ |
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
| Largest drop | 3.31 mV |
| Heat in the copper | 3.4 mW |
| Peak current density | 26 A/mm² on F.Cu near (133.2, 107.2) mm, averaged over 0.5 mm |
| Vias | 15 carry 1 % of the current or more; the largest carries 0.36 A at (133.70, 108.60) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 7392 nodes; on a 0.5 mm grid the drop is 3.30 mV (-0.2 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U1:4` | 0.7 | 3.31 |
| `U2:4` | 0.38 | 2.77 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (133.70, 108.60) | 0.2 | 0.36 |
| (144.55, 91.10) | 0.2 | 0.31 |
| (144.55, 90.45) | 0.2 | 0.19 |
| (131.82, 108.75) | 0.2 | 0.18 |
| (135.95, 91.10) | 0.2 | 0.17 |

## Spot LED anode: L2 to J2

![Spot LED anode: L2 to J2: current density and voltage drop in the copper of /Illuminator drivers/SPOT_LED_A](rail3_Spot_LED_anode__L2_to_J2.png)

*Spot LED anode: L2 to J2: current density and voltage drop in the copper of /Illuminator drivers/SPOT_LED_A*

|  |  |
|---|---|
| Net | `/Illuminator drivers/SPOT_LED_A` |
| Current in at | `L2:2` |
| Current out at | `J2:6`, 0.94 A |
| Resistance | 15.108 mΩ |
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
| Board checksum (SHA-256) | `8a3d803cdc8f4cc5174f75b39571f29d9ad7a87ee71c31920c4ef8e16264b60d` |
| Board commit | `ff63625330ccba458827a88e3e502c78d1be39b5`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `ui-board.physics.toml` (SHA-256 `9b6f2da4be491c9a…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all hw/ui-board/ui-board.kicad_pcb` |
| Run at | 2026-12-22 12:41:11 UTC |

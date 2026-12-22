# DC rails: led-boards

**✓ All 6 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| Flood left: wire to anode | `/Lights/FL_A` | 0.94 | 0.94 | 0.9 | 1 | 30 | – | ok |
| Flood left: cathode to wire | `/Lights/FL_K` | 0.94 | 0.94 | 0.9 | 1 | 23 | – | ok |
| Flood right: wire to anode | `/Lights/FR_A` | 0.94 | 0.94 | 0.9 | 1 | 30 | – | ok |
| Flood right: cathode to wire | `/Lights/FR_K` | 0.94 | 0.95 | 0.9 | 1 | 23 | – | ok |
| Spot: wire to anode | `/Lights/SP_A` | 0.94 | 0.32 | 0.3 | 0 | 17 | – | ok |
| Spot: cathode to wire | `/Lights/SP_K` | 0.94 | 0.32 | 0.3 | 0 | 22 | – | ok |

Since the record of 2026-12-22 13:26 UTC (the board file has changed since):

- Flood left: wire to anode: drop 0.9 mV, was 0.8 (+12 %)
- Flood left: cathode to wire: drop 0.9 mV, was 0.8 (+12 %)
- Flood right: wire to anode: drop 0.9 mV, was 0.8 (+12 %)
- Flood right: cathode to wire: drop 0.9 mV, was 0.8 (+12 %)
- Spot: wire to anode: drop 0.3 mV, was 0.2 (+32 %)
- Spot: cathode to wire: drop 0.3 mV, was 0.2 (+33 %)

## Flood left: wire to anode

![Flood left: wire to anode: current density and voltage drop in the copper of /Lights/FL_A](rail1_Flood_left__wire_to_anode.png)

*Flood left: wire to anode: current density and voltage drop in the copper of /Lights/FL_A*

|  |  |
|---|---|
| Net | `/Lights/FL_A` |
| Current in at | `J1:1` |
| Current out at | `D1:2`, 0.94 A |
| Resistance | 0.941 mΩ |
| Drop | 0.89 mV |
| Heat in the copper | 0.8 mW |
| Peak current density | 30 A/mm² on F.Cu near (138.2, 102.8) mm, averaged over 0.5 mm |
| Copper taken at | 80 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 357 nodes; on a 0.5 mm grid the drop is 0.90 mV (+1.7 %) |

## Flood left: cathode to wire

![Flood left: cathode to wire: current density and voltage drop in the copper of /Lights/FL_K](rail2_Flood_left__cathode_to_wire.png)

*Flood left: cathode to wire: current density and voltage drop in the copper of /Lights/FL_K*

|  |  |
|---|---|
| Net | `/Lights/FL_K` |
| Current in at | `D1:1` |
| Current out at | `J2:1`, 0.94 A |
| Resistance | 0.945 mΩ |
| Drop | 0.89 mV |
| Heat in the copper | 0.8 mW |
| Peak current density | 23 A/mm² on F.Cu near (142.8, 103.2) mm, averaged over 0.5 mm |
| Copper taken at | 80 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 271 nodes; on a 0.5 mm grid the drop is 0.91 mV (+2.1 %) |

## Flood right: wire to anode

![Flood right: wire to anode: current density and voltage drop in the copper of /Lights/FR_A](rail3_Flood_right__wire_to_anode.png)

*Flood right: wire to anode: current density and voltage drop in the copper of /Lights/FR_A*

|  |  |
|---|---|
| Net | `/Lights/FR_A` |
| Current in at | `J5:1` |
| Current out at | `D2:2`, 0.94 A |
| Resistance | 0.941 mΩ |
| Drop | 0.89 mV |
| Heat in the copper | 0.8 mW |
| Peak current density | 30 A/mm² on F.Cu near (149.2, 102.8) mm, averaged over 0.5 mm |
| Copper taken at | 80 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 357 nodes; on a 0.5 mm grid the drop is 0.90 mV (+1.7 %) |

## Flood right: cathode to wire

![Flood right: cathode to wire: current density and voltage drop in the copper of /Lights/FR_K](rail4_Flood_right__cathode_to_wire.png)

*Flood right: cathode to wire: current density and voltage drop in the copper of /Lights/FR_K*

|  |  |
|---|---|
| Net | `/Lights/FR_K` |
| Current in at | `D2:1` |
| Current out at | `J6:1`, 0.94 A |
| Resistance | 0.945 mΩ |
| Drop | 0.89 mV |
| Heat in the copper | 0.8 mW |
| Peak current density | 23 A/mm² on F.Cu near (153.8, 103.2) mm, averaged over 0.5 mm |
| Copper taken at | 80 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 271 nodes; on a 0.5 mm grid the drop is 0.91 mV (+2.1 %) |

## Spot: wire to anode

![Spot: wire to anode: current density and voltage drop in the copper of /Lights/SP_A](rail5_Spot__wire_to_anode.png)

*Spot: wire to anode: current density and voltage drop in the copper of /Lights/SP_A*

|  |  |
|---|---|
| Net | `/Lights/SP_A` |
| Current in at | `J9:1` |
| Current out at | `D3:2`, 0.94 A |
| Resistance | 0.323 mΩ |
| Drop | 0.30 mV |
| Heat in the copper | 0.3 mW |
| Peak current density | 17 A/mm² on F.Cu near (160.8, 102.8) mm, averaged over 0.5 mm |
| Copper taken at | 80 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 491 nodes; on a 0.5 mm grid the drop is 0.32 mV (+5.1 %) |

- the drop moves 5 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## Spot: cathode to wire

![Spot: cathode to wire: current density and voltage drop in the copper of /Lights/SP_K](rail6_Spot__cathode_to_wire.png)

*Spot: cathode to wire: current density and voltage drop in the copper of /Lights/SP_K*

|  |  |
|---|---|
| Net | `/Lights/SP_K` |
| Current in at | `D3:1` |
| Current out at | `J10:1`, 0.94 A |
| Resistance | 0.325 mΩ |
| Drop | 0.30 mV |
| Heat in the copper | 0.3 mW |
| Peak current density | 22 A/mm² on F.Cu near (163.2, 102.8) mm, averaged over 0.5 mm |
| Copper taken at | 80 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 364 nodes; on a 0.5 mm grid the drop is 0.32 mV (+5.7 %) |

- the drop moves 6 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## Where this came from

|  |  |
|---|---|
| Board file | `led-boards.kicad_pcb` |
| Board checksum (SHA-256) | `af82760c54534c669aa6015f2595b2ac35df1d9a599ca92a153e00368ec19743` |
| Board commit | `f8e07bdc6eec52fa72d931ff86b1bbf83bf552b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `led-boards.physics.toml` (SHA-256 `eee665d3d48deaf0…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all led-boards.kicad_pcb` |
| Run at | 2026-12-22 13:42:40 UTC |

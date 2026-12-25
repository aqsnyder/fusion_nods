# DC rails: screen-adapter

**✓ All 6 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| VEXT: header of the bench supply to the source jumper | `/Screen supply/VEXT` | 0.6 | 2.76 | 1.7 | 1 | 37 | – | ok |
| +5V_KIT: the kit's pin 3 to the source jumper | `+5V_KIT` | 0.6 | 20.85 | 12.5 | 8 | 42 | – | ok |
| VIN: source jumper to the electronic fuse | `VIN` | 0.6 | 4.14 | 2.5 | 1 | 28 | – | ok |
| VPOD: electronic fuse to the cable's three contacts | `VPOD` | 0.6 | – | 2.6 | 2 | 44 | – | ok |
| GND: the cable's shell back to the bench supply | `GND` | 0.6 | 0.36 | 0.2 | 0 | 4 | 0.05 | ok |
| +3V3: the kit's pin 1 to the 1.8 V regulator | `+3V3` | 0.02 | 30.92 | 0.6 | 0 | 2 | 0.02 | ok |

Since the record of 2026-12-25 06:16 UTC (the board file has changed since):

- GND: the cable's shell back to the bench supply: drop 0.2 mV, was 0.1 (+50 %)

## VEXT: header of the bench supply to the source jumper

![VEXT: header of the bench supply to the source jumper: current density and voltage drop in the copper of /Screen supply/VEXT](rail1_VEXT__header_of_the_bench_supply_to_the_source_j.png)

*VEXT: header of the bench supply to the source jumper: current density and voltage drop in the copper of /Screen supply/VEXT*

|  |  |
|---|---|
| Net | `/Screen supply/VEXT` |
| Current in at | `J3:2` |
| Current out at | `JP1:1`, 0.6 A |
| Resistance | 2.762 mΩ |
| Drop | 1.66 mV |
| Heat in the copper | 1.0 mW |
| Peak current density | 37 A/mm² on F.Cu near (123.2, 85.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 45 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 186 nodes; on a 0.5 mm grid the drop is 1.64 mV (-1.1 %) |

## +5V_KIT: the kit's pin 3 to the source jumper

![+5V_KIT: the kit's pin 3 to the source jumper: current density and voltage drop in the copper of +5V_KIT](rail2_5V_KIT__the_kit_s_pin_3_to_the_source_jumper.png)

*+5V_KIT: the kit's pin 3 to the source jumper: current density and voltage drop in the copper of +5V_KIT*

|  |  |
|---|---|
| Net | `+5V_KIT` |
| Current in at | `J1:3` |
| Current out at | `JP1:3`, 0.6 A |
| Resistance | 20.846 mΩ |
| Drop | 12.51 mV |
| Heat in the copper | 7.5 mW |
| Peak current density | 42 A/mm² on B.Cu near (130.2, 104.2) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 45 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 320 nodes; on a 0.5 mm grid the drop is 12.41 mV (-0.8 %) |

## VIN: source jumper to the electronic fuse

![VIN: source jumper to the electronic fuse: current density and voltage drop in the copper of VIN](rail3_VIN__source_jumper_to_the_electronic_fuse.png)

*VIN: source jumper to the electronic fuse: current density and voltage drop in the copper of VIN*

|  |  |
|---|---|
| Net | `VIN` |
| Current in at | `JP1:2` |
| Current out at | `U1:6`, 0.6 A |
| Resistance | 4.140 mΩ |
| Drop | 2.48 mV |
| Heat in the copper | 1.5 mW |
| Peak current density | 28 A/mm² on F.Cu near (128.8, 94.2) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 45 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 273 nodes; on a 0.5 mm grid the drop is 2.47 mV (-0.5 %) |

## VPOD: electronic fuse to the cable's three contacts

![VPOD: electronic fuse to the cable's three contacts: current density and voltage drop in the copper of VPOD](rail4_VPOD__electronic_fuse_to_the_cable_s_three_conta.png)

*VPOD: electronic fuse to the cable's three contacts: current density and voltage drop in the copper of VPOD*

|  |  |
|---|---|
| Net | `VPOD` |
| Current in at | `U1:1` |
| Loads | 3, 0.6 A together |
| Largest drop | 2.61 mV |
| Heat in the copper | 1.5 mW |
| Peak current density | 44 A/mm² on F.Cu near (135.2, 89.2) mm, averaged over 0.5 mm |
| Copper taken at | 45 °C; plated holes with a 20 µm wall |
| Grid | 0.1 mm, 1722 nodes; on a 0.2 mm grid the drop is 2.59 mV (-1.0 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J2:26` | 0.2 | 2.61 |
| `J2:27` | 0.2 | 2.54 |
| `J2:28` | 0.2 | 2.45 |

## GND: the cable's shell back to the bench supply

![GND: the cable's shell back to the bench supply: current density and voltage drop in the copper of GND](rail5_GND__the_cable_s_shell_back_to_the_bench_supply.png)

*GND: the cable's shell back to the bench supply: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J2:MP` |
| Current out at | `J3:1, J3:3`, 0.6 A |
| Resistance | 0.361 mΩ |
| Drop | 0.22 mV |
| Heat in the copper | 0.1 mW |
| Peak current density | 4 A/mm² on F.Cu near (121.2, 84.2) mm, averaged over 0.5 mm |
| Vias | 30 carry 1 % of the current or more; the largest carries 0.05 A at (130.85, 88.50) mm |
| Copper taken at | 45 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 52208 nodes; on a 0.5 mm grid the drop is 0.21 mV (-1.5 %) |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J3:1` | 0.224 |
| `J3:3` | 0.376 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (130.85, 88.50) | 0.2 | 0.05 |
| (130.85, 85.47) | 0.2 | 0.04 |
| (130.85, 87.80) | 0.2 | 0.04 |
| (130.85, 86.17) | 0.2 | 0.04 |
| (133.45, 89.69) | 0.2 | 0.04 |

## +3V3: the kit's pin 1 to the 1.8 V regulator

![+3V3: the kit's pin 1 to the 1.8 V regulator: current density and voltage drop in the copper of +3V3](rail6_3V3__the_kit_s_pin_1_to_the_1_8_V_regulator.png)

*+3V3: the kit's pin 1 to the 1.8 V regulator: current density and voltage drop in the copper of +3V3*

|  |  |
|---|---|
| Net | `+3V3` |
| Current in at | `J1:1` |
| Current out at | `U2:1`, 0.02 A |
| Resistance | 30.920 mΩ |
| Drop | 0.62 mV |
| Heat in the copper | 0.0 mW |
| Peak current density | 2 A/mm² on F.Cu near (132.2, 102.2) mm, averaged over 0.5 mm |
| Vias | 1 carries 1 % of the current or more; the largest carries 0.02 A at (131.85, 102.10) mm |
| Copper taken at | 45 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 371 nodes; on a 0.5 mm grid the drop is 0.61 mV (-0.7 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (131.85, 102.10) | 0.2 | 0.02 |

## Where this came from

|  |  |
|---|---|
| Board file | `screen-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `1602d2e9994047e3dc0585c7a9b1674a08c5d33f2b04af9a655504d6ad0be9e9` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `screen-adapter.physics.toml` (SHA-256 `ae78d138ea3c23b1…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics rails screen-adapter.kicad_pcb` |
| Run at | 2026-12-25 20:41:45 UTC |

## Reader notes

- not read: 1 copper shapes drawn inside footprints

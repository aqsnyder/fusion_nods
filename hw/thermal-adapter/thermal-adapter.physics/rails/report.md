# DC rails: thermal-adapter

**✓ All 10 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| VBUS: USB-C to the source jumper | `VBUS` | 0.55 | 4.67 | 2.6 | 1 | 34 | 0.04 | ok |
| +5V_HOST: Efinix's card to the source jumper | `+5V_HOST` | 0.55 | 79.72 | 43.8 | 24 | 53 | 0.42 | ok |
| 5 V in: source jumper to the eFuse | `/Power/VIN_5V` | 0.55 | 11.29 | 6.2 | 3 | 32 | – | ok |
| +5V: eFuse to the buck | `+5V` | 0.55 | 8.09 | 4.4 | 2 | 58 | 0.29 | ok |
| +3V3: inductor to the core switch | `+3V3` | 0.75 | 7.02 | 5.3 | 4 | 62 | 0.75 | ok |
| +3V3_CORE: core switch to the current jumper and the 1.8 V regulator | `+3V3_CORE` | 0.73 | – | 0.4 | 0 | 13 | – | ok |
| Current jumper to the ferrite bead | `Net-(JP3-B)` | 0.7 | 1.28 | 0.9 | 1 | 21 | – | ok |
| +3V3_BOSON: ferrite bead to the core's four supply pins | `+3V3_BOSON` | 0.7 | – | 5.6 | 4 | 29 | 0.28 | ok |
| GND: the core's return to the buck | `GND` | 0.7 | 2.84 | 2.0 | 1 | 64 | 0.54 | ok |
| +1V8: regulator to the buffers | `+1V8` | 0.03 | – | 0.1 | 0 | 2 | 0.03 | ok |

No rail has moved since the record of 2026-12-24 08:45 UTC (same board file).

## VBUS: USB-C to the source jumper

![VBUS: USB-C to the source jumper: current density and voltage drop in the copper of VBUS](rail1_VBUS__USB_C_to_the_source_jumper.png)

*VBUS: USB-C to the source jumper: current density and voltage drop in the copper of VBUS*

|  |  |
|---|---|
| Net | `VBUS` |
| Current in at | `J3:A4`, `J3:A9`, `J3:B4`, `J3:B9` |
| Current out at | `JP1:1`, 0.55 A |
| Resistance | 4.673 mΩ |
| Drop | 2.57 mV |
| Heat in the copper | 1.4 mW |
| Peak current density | 34 A/mm² on F.Cu near (161.8, 85.2) mm, averaged over 0.5 mm |
| Vias | 2 carry 1 % of the current or more; the largest carries 0.04 A at (163.30, 86.60) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1224 nodes; on a 0.5 mm grid the drop is 2.54 mV (-1.0 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J3:B9` | 0.038 |
| `J3:B4` | 0.512 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (163.30, 86.60) | 0.3 | 0.04 |
| (163.30, 91.40) | 0.3 | 0.04 |

## +5V_HOST: Efinix's card to the source jumper

![+5V_HOST: Efinix's card to the source jumper: current density and voltage drop in the copper of +5V_HOST](rail2_5V_HOST__Efinix_s_card_to_the_source_jumper.png)

*+5V_HOST: Efinix's card to the source jumper: current density and voltage drop in the copper of +5V_HOST*

|  |  |
|---|---|
| Net | `+5V_HOST` |
| Current in at | `J2:3` |
| Current out at | `JP1:3`, 0.55 A |
| Resistance | 79.722 mΩ |
| Drop | 43.85 mV |
| Heat in the copper | 24.1 mW |
| Peak current density | 53 A/mm² on B.Cu near (147.2, 114.2) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.42 A at (126.50, 116.50) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 936 nodes; on a 0.5 mm grid the drop is 43.66 mV (-0.4 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (126.50, 116.50) | 0.3 | 0.42 |
| (129.85, 122.10) | 0.3 | 0.36 |
| (129.85, 121.25) | 0.3 | 0.19 |
| (125.90, 115.90) | 0.3 | 0.13 |

## 5 V in: source jumper to the eFuse

![5 V in: source jumper to the eFuse: current density and voltage drop in the copper of /Power/VIN_5V](rail3_5_V_in__source_jumper_to_the_eFuse.png)

*5 V in: source jumper to the eFuse: current density and voltage drop in the copper of /Power/VIN_5V*

|  |  |
|---|---|
| Net | `/Power/VIN_5V` |
| Current in at | `JP1:2` |
| Current out at | `U4:6`, 0.55 A |
| Resistance | 11.286 mΩ |
| Drop | 6.21 mV |
| Heat in the copper | 3.4 mW |
| Peak current density | 32 A/mm² on F.Cu near (152.2, 95.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 345 nodes; on a 0.5 mm grid the drop is 6.06 mV (-2.4 %) |

## +5V: eFuse to the buck

![+5V: eFuse to the buck: current density and voltage drop in the copper of +5V](rail4_5V__eFuse_to_the_buck.png)

*+5V: eFuse to the buck: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `U4:1` |
| Current out at | `U1:6`, 0.55 A |
| Resistance | 8.089 mΩ |
| Drop | 4.45 mV |
| Heat in the copper | 2.5 mW |
| Peak current density | 58 A/mm² on F.Cu near (164.8, 99.2) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.29 A at (154.75, 97.80) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.125 mm, 4602 nodes; on a 0.25 mm grid the drop is 4.39 mV (-1.3 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (154.75, 97.80) | 0.3 | 0.29 |
| (163.60, 95.25) | 0.3 | 0.28 |
| (164.25, 95.25) | 0.3 | 0.27 |
| (155.72, 99.00) | 0.3 | 0.26 |

## +3V3: inductor to the core switch

![+3V3: inductor to the core switch: current density and voltage drop in the copper of +3V3](rail5_3V3__inductor_to_the_core_switch.png)

*+3V3: inductor to the core switch: current density and voltage drop in the copper of +3V3*

|  |  |
|---|---|
| Net | `+3V3` |
| Current in at | `L1:2` |
| Current out at | `U2:1`, 0.75 A |
| Resistance | 7.018 mΩ |
| Drop | 5.26 mV |
| Heat in the copper | 4.0 mW |
| Peak current density | 62 A/mm² on F.Cu near (170.8, 107.8) mm, averaged over 0.5 mm |
| Vias | 3 carry 1 % of the current or more; the largest carries 0.75 A at (171.00, 108.45) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1615 nodes; on a 0.5 mm grid the drop is 5.52 mV (+4.8 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (171.00, 108.45) | 0.3 | 0.75 |
| (168.50, 96.40) | 0.3 | 0.44 |
| (170.65, 96.40) | 0.3 | 0.31 |

## +3V3_CORE: core switch to the current jumper and the 1.8 V regulator

![+3V3_CORE: core switch to the current jumper and the 1.8 V regulator: current density and voltage drop in the copper of +3V3_CORE](rail6_3V3_CORE__core_switch_to_the_current_jumper_and_.png)

*+3V3_CORE: core switch to the current jumper and the 1.8 V regulator: current density and voltage drop in the copper of +3V3_CORE*

|  |  |
|---|---|
| Net | `+3V3_CORE` |
| Current in at | `U2:6` |
| Loads | 2, 0.73 A together |
| Largest drop | 0.38 mV |
| Heat in the copper | 0.2 mW |
| Peak current density | 13 A/mm² on F.Cu near (166.8, 107.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 687 nodes; on a 0.5 mm grid the drop is 0.38 mV (-0.2 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `JP4:1` | 0.7 | 0.25 |
| `U3:1` | 0.03 | 0.38 |

## Current jumper to the ferrite bead

![Current jumper to the ferrite bead: current density and voltage drop in the copper of Net-(JP3-B)](rail7_Current_jumper_to_the_ferrite_bead.png)

*Current jumper to the ferrite bead: current density and voltage drop in the copper of Net-(JP3-B)*

|  |  |
|---|---|
| Net | `Net-(JP3-B)` |
| Current in at | `JP4:2` |
| Current out at | `FB1:1`, 0.7 A |
| Resistance | 1.275 mΩ |
| Drop | 0.89 mV |
| Heat in the copper | 0.6 mW |
| Peak current density | 21 A/mm² on F.Cu near (165.2, 113.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 264 nodes; on a 0.5 mm grid the drop is 0.88 mV (-0.9 %) |

## +3V3_BOSON: ferrite bead to the core's four supply pins

![+3V3_BOSON: ferrite bead to the core's four supply pins: current density and voltage drop in the copper of +3V3_BOSON](rail8_3V3_BOSON__ferrite_bead_to_the_core_s_four_suppl.png)

*+3V3_BOSON: ferrite bead to the core's four supply pins: current density and voltage drop in the copper of +3V3_BOSON*

|  |  |
|---|---|
| Net | `+3V3_BOSON` |
| Current in at | `FB1:2` |
| Loads | 4, 0.7 A together |
| Largest drop | 5.55 mV |
| Heat in the copper | 3.9 mW |
| Peak current density | 29 A/mm² on F.Cu near (148.2, 97.8) mm, averaged over 0.5 mm |
| Vias | 7 carry 1 % of the current or more; the largest carries 0.28 A at (164.75, 115.95) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 3083 nodes; on a 0.5 mm grid the drop is 5.58 mV (+0.6 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J1:2` | 0.175 | 5.48 |
| `J1:4` | 0.175 | 5.55 |
| `J1:6` | 0.175 | 5.53 |
| `J1:8` | 0.175 | 5.54 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (164.75, 115.95) | 0.3 | 0.28 |
| (164.75, 116.85) | 0.3 | 0.23 |
| (147.00, 97.15) | 0.2 | 0.19 |
| (164.62, 118.40) | 0.3 | 0.19 |
| (147.70, 97.15) | 0.2 | 0.18 |

## GND: the core's return to the buck

![GND: the core's return to the buck: current density and voltage drop in the copper of GND](rail9_GND__the_core_s_return_to_the_buck.png)

*GND: the core's return to the buck: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J1:1`, `J1:3`, `J1:5`, `J1:7` |
| Current out at | `U1:4`, 0.7 A |
| Resistance | 2.835 mΩ |
| Drop | 1.99 mV |
| Heat in the copper | 1.4 mW |
| Peak current density | 64 A/mm² on F.Cu near (165.8, 99.8) mm, averaged over 0.5 mm |
| Vias | 26 carry 1 % of the current or more; the largest carries 0.54 A at (166.65, 100.40) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.125 mm, 418702 nodes; on a 0.25 mm grid the drop is 2.01 mV (+1.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 0.171 |
| `J1:3` | 0.168 |
| `J1:5` | 0.171 |
| `J1:7` | 0.190 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (166.65, 100.40) | 0.3 | 0.54 |
| (147.60, 100.00) | 0.2 | 0.33 |
| (146.40, 100.00) | 0.2 | 0.21 |
| (169.55, 100.85) | 0.3 | 0.10 |
| (145.40, 100.00) | 0.2 | 0.09 |

## +1V8: regulator to the buffers

![+1V8: regulator to the buffers: current density and voltage drop in the copper of +1V8](rail10_1V8__regulator_to_the_buffers.png)

*+1V8: regulator to the buffers: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `U3:5` |
| Loads | 6, 0.03 A together |
| Largest drop | 0.14 mV |
| Heat in the copper | 0.0 mW |
| Peak current density | 2 A/mm² on F.Cu near (155.8, 105.2) mm, averaged over 0.5 mm |
| Vias | 7 carry 1 % of the current or more; the largest carries 0.03 A at (155.45, 105.60) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 9047 nodes; on a 0.5 mm grid the drop is 0.13 mV (-2.3 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U6:1` | 0.008 | 0.14 |
| `U7:1` | 0.008 | 0.13 |
| `U8:1` | 0.008 | 0.12 |
| `U9:1` | 0.002 | 0.11 |
| `U10:1` | 0.002 | 0.09 |
| `U11:5` | 0.002 | 0.09 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (155.45, 105.60) | 0.3 | 0.03 |
| (135.20, 107.65) | 0.3 | 0.01 |
| (144.80, 107.65) | 0.3 | 0.01 |
| (154.40, 107.65) | 0.3 | 0.01 |
| (155.96, 108.83) | 0.3 | 0.00 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `3caad65e28541946527f38db7ec88b0cbd6156e67f5522eb8931dd3451374a9b` |
| Board commit | `b60011d9838ddaa9ac24fe09452dec0a3391048a`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `ac09dbbb631a53fc…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all thermal-adapter.kicad_pcb` |
| Run at | 2026-12-24 08:55:16 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

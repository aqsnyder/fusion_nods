# DC rails: thermal-adapter

**✓ All 10 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| VBUS: USB-C to the source jumper | `VBUS` | 0.8 | 4.67 | 3.7 | 3 | 49 | 0.06 | ok |
| +5V_HOST: Efinix's card to the source jumper | `+5V_HOST` | 0.8 | 85.02 | 68.0 | 54 | 108 | 0.61 | ok |
| 5 V in: source jumper to the eFuse | `/Power/VIN_5V` | 0.8 | 11.29 | 9.0 | 7 | 46 | – | ok |
| +5V: eFuse to the buck | `+5V` | 0.8 | 10.03 | 8.0 | 6 | 85 | 0.42 | ok |
| +3V3: inductor to the core switch | `+3V3` | 1.06 | 8.12 | 8.6 | 9 | 63 | 0.62 | ok |
| +3V3_CORE: core switch to the current jumper and the 1.8 V regulator | `+3V3_CORE` | 1.06 | – | 0.5 | 0 | 19 | – | ok |
| Current jumper to the ferrite bead | `Net-(JP3-B)` | 1.03 | 1.28 | 1.3 | 1 | 31 | – | ok |
| +3V3_BOSON: ferrite bead to the core's four supply pins | `+3V3_BOSON` | 1.03 | – | 12.4 | 13 | 49 | 0.44 | ok |
| GND: the core's return to the buck | `GND` | 1.03 | 3.36 | 3.5 | 4 | 94 | 0.76 | ok |
| +1V8: regulator to the buffers | `+1V8` | 0.03 | – | 0.2 | 0 | 2 | 0.03 | ok |

No rail has moved since the record of 2026-12-25 20:52 UTC (the board file has changed since).

## VBUS: USB-C to the source jumper

![VBUS: USB-C to the source jumper: current density and voltage drop in the copper of VBUS](rail1_VBUS__USB_C_to_the_source_jumper.png)

*VBUS: USB-C to the source jumper: current density and voltage drop in the copper of VBUS*

|  |  |
|---|---|
| Net | `VBUS` |
| Current in at | `J3:A4`, `J3:A9`, `J3:B4`, `J3:B9` |
| Current out at | `JP1:1`, 0.8 A |
| Resistance | 4.673 mΩ |
| Drop | 3.74 mV |
| Heat in the copper | 3.0 mW |
| Peak current density | 49 A/mm² on F.Cu near (161.8, 85.2) mm, averaged over 0.5 mm |
| Vias | 2 carry 1 % of the current or more; the largest carries 0.06 A at (163.30, 86.60) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1224 nodes; on a 0.5 mm grid the drop is 3.70 mV (-1.0 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J3:B9` | 0.055 |
| `J3:B4` | 0.745 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (163.30, 86.60) | 0.3 | 0.06 |
| (163.30, 91.40) | 0.3 | 0.06 |

## +5V_HOST: Efinix's card to the source jumper

![+5V_HOST: Efinix's card to the source jumper: current density and voltage drop in the copper of +5V_HOST](rail2_5V_HOST__Efinix_s_card_to_the_source_jumper.png)

*+5V_HOST: Efinix's card to the source jumper: current density and voltage drop in the copper of +5V_HOST*

|  |  |
|---|---|
| Net | `+5V_HOST` |
| Current in at | `J2:3` |
| Current out at | `JP1:3`, 0.8 A |
| Resistance | 85.017 mΩ |
| Drop | 68.01 mV |
| Heat in the copper | 54.4 mW |
| Peak current density | 108 A/mm² on In2.Cu near (127.2, 119.2) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.61 A at (126.50, 116.50) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 936 nodes; on a 0.5 mm grid the drop is 67.67 mV (-0.5 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (126.50, 116.50) | 0.3 | 0.61 |
| (129.85, 122.10) | 0.3 | 0.43 |
| (129.85, 121.25) | 0.3 | 0.37 |
| (125.90, 115.90) | 0.3 | 0.19 |

## 5 V in: source jumper to the eFuse

![5 V in: source jumper to the eFuse: current density and voltage drop in the copper of /Power/VIN_5V](rail3_5_V_in__source_jumper_to_the_eFuse.png)

*5 V in: source jumper to the eFuse: current density and voltage drop in the copper of /Power/VIN_5V*

|  |  |
|---|---|
| Net | `/Power/VIN_5V` |
| Current in at | `JP1:2` |
| Current out at | `U4:6`, 0.8 A |
| Resistance | 11.286 mΩ |
| Drop | 9.03 mV |
| Heat in the copper | 7.2 mW |
| Peak current density | 46 A/mm² on F.Cu near (152.2, 95.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 345 nodes; on a 0.5 mm grid the drop is 8.81 mV (-2.4 %) |

## +5V: eFuse to the buck

![+5V: eFuse to the buck: current density and voltage drop in the copper of +5V](rail4_5V__eFuse_to_the_buck.png)

*+5V: eFuse to the buck: current density and voltage drop in the copper of +5V*

|  |  |
|---|---|
| Net | `+5V` |
| Current in at | `U4:1` |
| Current out at | `U1:6`, 0.8 A |
| Resistance | 10.031 mΩ |
| Drop | 8.03 mV |
| Heat in the copper | 6.4 mW |
| Peak current density | 85 A/mm² on F.Cu near (164.8, 99.2) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.42 A at (163.60, 95.25) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.125 mm, 4602 nodes; on a 0.25 mm grid the drop is 7.92 mV (-1.3 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (163.60, 95.25) | 0.3 | 0.42 |
| (154.75, 97.80) | 0.3 | 0.41 |
| (155.72, 99.00) | 0.3 | 0.39 |
| (164.25, 95.25) | 0.3 | 0.38 |

## +3V3: inductor to the core switch

![+3V3: inductor to the core switch: current density and voltage drop in the copper of +3V3](rail5_3V3__inductor_to_the_core_switch.png)

*+3V3: inductor to the core switch: current density and voltage drop in the copper of +3V3*

|  |  |
|---|---|
| Net | `+3V3` |
| Current in at | `L1:2` |
| Current out at | `U2:1`, 1.06 A |
| Resistance | 8.119 mΩ |
| Drop | 8.61 mV |
| Heat in the copper | 9.1 mW |
| Peak current density | 63 A/mm² on F.Cu near (170.2, 107.8) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.62 A at (168.50, 96.40) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1632 nodes; on a 0.5 mm grid the drop is 8.54 mV (-0.8 %) |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (168.50, 96.40) | 0.3 | 0.62 |
| (171.00, 108.45) | 0.3 | 0.54 |
| (170.30, 108.45) | 0.3 | 0.52 |
| (170.65, 96.40) | 0.3 | 0.43 |

## +3V3_CORE: core switch to the current jumper and the 1.8 V regulator

![+3V3_CORE: core switch to the current jumper and the 1.8 V regulator: current density and voltage drop in the copper of +3V3_CORE](rail6_3V3_CORE__core_switch_to_the_current_jumper_and_.png)

*+3V3_CORE: core switch to the current jumper and the 1.8 V regulator: current density and voltage drop in the copper of +3V3_CORE*

|  |  |
|---|---|
| Net | `+3V3_CORE` |
| Current in at | `U2:6` |
| Loads | 2, 1.06 A together |
| Largest drop | 0.47 mV |
| Heat in the copper | 0.4 mW |
| Peak current density | 19 A/mm² on F.Cu near (166.8, 107.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 687 nodes; on a 0.5 mm grid the drop is 0.47 mV (-0.7 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `JP4:1` | 1.03 | 0.36 |
| `U3:1` | 0.03 | 0.47 |

## Current jumper to the ferrite bead

![Current jumper to the ferrite bead: current density and voltage drop in the copper of Net-(JP3-B)](rail7_Current_jumper_to_the_ferrite_bead.png)

*Current jumper to the ferrite bead: current density and voltage drop in the copper of Net-(JP3-B)*

|  |  |
|---|---|
| Net | `Net-(JP3-B)` |
| Current in at | `JP4:2` |
| Current out at | `FB1:1`, 1.03 A |
| Resistance | 1.275 mΩ |
| Drop | 1.31 mV |
| Heat in the copper | 1.4 mW |
| Peak current density | 31 A/mm² on F.Cu near (165.2, 113.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 264 nodes; on a 0.5 mm grid the drop is 1.30 mV (-0.9 %) |

## +3V3_BOSON: ferrite bead to the core's four supply pins

![+3V3_BOSON: ferrite bead to the core's four supply pins: current density and voltage drop in the copper of +3V3_BOSON](rail8_3V3_BOSON__ferrite_bead_to_the_core_s_four_suppl.png)

*+3V3_BOSON: ferrite bead to the core's four supply pins: current density and voltage drop in the copper of +3V3_BOSON*

|  |  |
|---|---|
| Net | `+3V3_BOSON` |
| Current in at | `FB1:2` |
| Loads | 4, 1.03 A together |
| Largest drop | 12.39 mV |
| Heat in the copper | 12.7 mW |
| Peak current density | 49 A/mm² on In2.Cu near (151.2, 100.2) mm, averaged over 0.5 mm |
| Vias | 7 carry 1 % of the current or more; the largest carries 0.44 A at (164.75, 115.95) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 3568 nodes; on a 0.5 mm grid the drop is 12.47 mV (+0.6 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J1:2` | 0.2575 | 12.28 |
| `J1:4` | 0.2575 | 12.39 |
| `J1:6` | 0.2575 | 12.36 |
| `J1:8` | 0.2575 | 12.38 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (164.75, 115.95) | 0.3 | 0.44 |
| (164.75, 116.85) | 0.3 | 0.33 |
| (147.00, 97.15) | 0.2 | 0.28 |
| (147.70, 97.15) | 0.2 | 0.27 |
| (164.62, 118.40) | 0.3 | 0.26 |

## GND: the core's return to the buck

![GND: the core's return to the buck: current density and voltage drop in the copper of GND](rail9_GND__the_core_s_return_to_the_buck.png)

*GND: the core's return to the buck: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J1:1`, `J1:3`, `J1:5`, `J1:7` |
| Current out at | `U1:4`, 1.03 A |
| Resistance | 3.359 mΩ |
| Drop | 3.46 mV |
| Heat in the copper | 3.6 mW |
| Peak current density | 94 A/mm² on F.Cu near (165.8, 99.8) mm, averaged over 0.5 mm |
| Vias | 40 carry 1 % of the current or more; the largest carries 0.76 A at (166.65, 100.40) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.125 mm, 418011 nodes; on a 0.25 mm grid the drop is 3.49 mV (+0.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 0.248 |
| `J1:3` | 0.246 |
| `J1:5` | 0.252 |
| `J1:7` | 0.283 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (166.65, 100.40) | 0.3 | 0.76 |
| (147.60, 100.00) | 0.2 | 0.46 |
| (146.40, 100.00) | 0.2 | 0.29 |
| (169.55, 100.85) | 0.3 | 0.16 |
| (145.40, 100.00) | 0.2 | 0.14 |

## +1V8: regulator to the buffers

![+1V8: regulator to the buffers: current density and voltage drop in the copper of +1V8](rail10_1V8__regulator_to_the_buffers.png)

*+1V8: regulator to the buffers: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `U3:5` |
| Loads | 6, 0.03 A together |
| Largest drop | 0.18 mV |
| Heat in the copper | 0.0 mW |
| Peak current density | 2 A/mm² on F.Cu near (155.8, 105.2) mm, averaged over 0.5 mm |
| Vias | 7 carry 1 % of the current or more; the largest carries 0.03 A at (155.45, 105.60) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 9047 nodes; on a 0.5 mm grid the drop is 0.17 mV (-1.6 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U6:1` | 0.008 | 0.18 |
| `U7:1` | 0.008 | 0.17 |
| `U8:1` | 0.008 | 0.14 |
| `U9:1` | 0.002 | 0.15 |
| `U10:1` | 0.002 | 0.11 |
| `U11:5` | 0.002 | 0.12 |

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
| Board checksum (SHA-256) | `19f4d0aa413e43b40f2b97db575b83d298ab5f815fcf92bfc387b8556faf4258` |
| Board commit | `9dec3443f7b126baea604df6a7cef9fbcd072ec6`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `2e0a97f0683c897a…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all thermal-adapter.kicad_pcb` |
| Run at | 2026-12-26 08:44:22 UTC |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

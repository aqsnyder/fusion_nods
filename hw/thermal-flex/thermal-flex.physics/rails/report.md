# DC rails: thermal-flex

**✓ All 2 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +3V3_CORE: the tail's five contacts to the core's four pins | `+3V3_CORE` | 0.7 | – | 23.2 | 16 | 58 | – | ok |
| GND: the core's return to the tail | `GND` | 0.7 | 9.86 | 6.9 | 5 | 69 | 0.15 | ok |

No rail has moved since the record of 2026-12-22 13:54 UTC (the board file has changed since).

## +3V3_CORE: the tail's five contacts to the core's four pins

![+3V3_CORE: the tail's five contacts to the core's four pins: current density and voltage drop in the copper of +3V3_CORE](rail1_3V3_CORE__the_tail_s_five_contacts_to_the_core_s.png)

*+3V3_CORE: the tail's five contacts to the core's four pins: current density and voltage drop in the copper of +3V3_CORE*

|  |  |
|---|---|
| Net | `+3V3_CORE` |
| Current in at | `J2:2`, `J2:3`, `J2:4`, `J2:5`, `J2:6` |
| Loads | 4, 0.7 A together |
| Largest drop | 23.23 mV |
| Heat in the copper | 16.1 mW |
| Peak current density | 58 A/mm² on F.Cu near (133.8, 101.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1067 nodes; on a 0.5 mm grid the drop is 23.05 mV (-0.8 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J1:2` | 0.175 | 23.23 |
| `J1:4` | 0.175 | 23.16 |
| `J1:6` | 0.175 | 22.99 |
| `J1:8` | 0.175 | 22.93 |

| How the current divides between the pads it enters at | A |
|---|---|
| `J2:2` | 0.075 |
| `J2:3` | 0.006 |
| `J2:4` | 0.345 |
| `J2:5` | 0.163 |
| `J2:6` | 0.111 |

## GND: the core's return to the tail

![GND: the core's return to the tail: current density and voltage drop in the copper of GND](rail2_GND__the_core_s_return_to_the_tail.png)

*GND: the core's return to the tail: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J1:1`, `J1:10`, `J1:13`, `J1:19`, `J1:20`, `J1:29`, `J1:3`, `J1:30`, `J1:39`, `J1:40`, `J1:49`, `J1:5`, `J1:50`, `J1:59`, `J1:60`, `J1:69`, `J1:7`, `J1:70`, `J1:79` |
| Current out at | `J2:1, J2:7, J2:10, J2:21, J2:31, J2:33, J2:39`, 0.7 A |
| Resistance | 9.865 mΩ |
| Drop | 6.91 mV |
| Heat in the copper | 4.8 mW |
| Peak current density | 69 A/mm² on F.Cu near (143.2, 129.2) mm, averaged over 0.5 mm |
| Vias | 26 carry 1 % of the current or more; the largest carries 0.15 A at (137.00, 129.60) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 10467 nodes; on a 0.5 mm grid the drop is 6.85 mV (-0.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 0.072 |
| `J1:3` | 0.036 |
| `J1:5` | 0.043 |
| `J1:7` | 0.028 |
| `J1:10` | 0.017 |
| `J1:13` | 0.029 |
| `J1:19` | 0.026 |
| `J1:20` | 0.010 |
| `J1:29` | 0.018 |
| `J1:30` | 0.004 |
| `J1:39` | 0.017 |
| `J1:40` | 0.072 |
| `J1:49` | 0.016 |
| `J1:50` | 0.003 |
| `J1:59` | 0.038 |
| `J1:60` | 0.085 |
| `J1:69` | 0.051 |
| `J1:70` | 0.056 |
| `J1:79` | 0.079 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J2:1` | 0.040 |
| `J2:7` | 0.097 |
| `J2:10` | 0.156 |
| `J2:21` | 0.140 |
| `J2:31` | 0.124 |
| `J2:33` | 0.104 |
| `J2:39` | 0.039 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (137.00, 129.60) | 0.2 | 0.15 |
| (140.30, 128.90) | 0.2 | 0.13 |
| (143.30, 128.90) | 0.2 | 0.11 |
| (143.90, 129.60) | 0.2 | 0.09 |
| (136.10, 128.90) | 0.2 | 0.09 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `e4db77fc22f91ad718cbe19b9f2f7fd46c9feb6182ad1c4daa56441dcf1ce2f2` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `96727b7c49a721c0…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all thermal-flex.kicad_pcb` |
| Run at | 2026-12-23 09:40:24 UTC |

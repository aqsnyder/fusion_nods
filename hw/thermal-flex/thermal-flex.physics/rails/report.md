# DC rails: thermal-flex

**✓ All 2 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +3V3_CORE: the tail's five contacts to the core's four pins | `+3V3_CORE` | 1.03 | – | 34.2 | 35 | 85 | – | ok |
| GND: the core's return to the tail | `GND` | 1.03 | 9.86 | 10.2 | 10 | 102 | 0.21 | ok |

Since the record of 2026-12-23 09:40 UTC (same board file):

- +3V3_CORE: the tail's five contacts to the core's four pins: drop 34.2 mV, was 23.2 (+47 %)
- GND: the core's return to the tail: drop 10.2 mV, was 6.9 (+47 %)

## +3V3_CORE: the tail's five contacts to the core's four pins

![+3V3_CORE: the tail's five contacts to the core's four pins: current density and voltage drop in the copper of +3V3_CORE](rail1_3V3_CORE__the_tail_s_five_contacts_to_the_core_s.png)

*+3V3_CORE: the tail's five contacts to the core's four pins: current density and voltage drop in the copper of +3V3_CORE*

|  |  |
|---|---|
| Net | `+3V3_CORE` |
| Current in at | `J2:2`, `J2:3`, `J2:4`, `J2:5`, `J2:6` |
| Loads | 4, 1.03 A together |
| Largest drop | 34.18 mV |
| Heat in the copper | 35.0 mW |
| Peak current density | 85 A/mm² on F.Cu near (133.8, 101.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1067 nodes; on a 0.5 mm grid the drop is 33.91 mV (-0.8 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `J1:2` | 0.2575 | 34.18 |
| `J1:4` | 0.2575 | 34.08 |
| `J1:6` | 0.2575 | 33.83 |
| `J1:8` | 0.2575 | 33.73 |

| How the current divides between the pads it enters at | A |
|---|---|
| `J2:2` | 0.110 |
| `J2:3` | 0.009 |
| `J2:4` | 0.507 |
| `J2:5` | 0.240 |
| `J2:6` | 0.164 |

## GND: the core's return to the tail

![GND: the core's return to the tail: current density and voltage drop in the copper of GND](rail2_GND__the_core_s_return_to_the_tail.png)

*GND: the core's return to the tail: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J1:1`, `J1:10`, `J1:13`, `J1:19`, `J1:20`, `J1:29`, `J1:3`, `J1:30`, `J1:39`, `J1:40`, `J1:49`, `J1:5`, `J1:50`, `J1:59`, `J1:60`, `J1:69`, `J1:7`, `J1:70`, `J1:79` |
| Current out at | `J2:1, J2:7, J2:10, J2:21, J2:31, J2:33, J2:39`, 1.03 A |
| Resistance | 9.865 mΩ |
| Drop | 10.16 mV |
| Heat in the copper | 10.5 mW |
| Peak current density | 102 A/mm² on F.Cu near (143.2, 129.2) mm, averaged over 0.5 mm |
| Vias | 26 carry 1 % of the current or more; the largest carries 0.21 A at (137.00, 129.60) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 10467 nodes; on a 0.5 mm grid the drop is 10.08 mV (-0.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 0.106 |
| `J1:3` | 0.053 |
| `J1:5` | 0.063 |
| `J1:7` | 0.041 |
| `J1:10` | 0.025 |
| `J1:13` | 0.042 |
| `J1:19` | 0.038 |
| `J1:20` | 0.015 |
| `J1:29` | 0.027 |
| `J1:30` | 0.006 |
| `J1:39` | 0.025 |
| `J1:40` | 0.106 |
| `J1:49` | 0.024 |
| `J1:50` | 0.005 |
| `J1:59` | 0.055 |
| `J1:60` | 0.125 |
| `J1:69` | 0.074 |
| `J1:70` | 0.082 |
| `J1:79` | 0.117 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J2:1` | 0.058 |
| `J2:7` | 0.142 |
| `J2:10` | 0.229 |
| `J2:21` | 0.206 |
| `J2:31` | 0.183 |
| `J2:33` | 0.153 |
| `J2:39` | 0.058 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (137.00, 129.60) | 0.2 | 0.21 |
| (140.30, 128.90) | 0.2 | 0.19 |
| (143.30, 128.90) | 0.2 | 0.17 |
| (143.90, 129.60) | 0.2 | 0.14 |
| (136.10, 128.90) | 0.2 | 0.13 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `e4db77fc22f91ad718cbe19b9f2f7fd46c9feb6182ad1c4daa56441dcf1ce2f2` |
| Board commit | `d576b3b66d1743f7a9d3354de950ac79ccbf0e2e` |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `3479b2cbd666ddc7…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics rails thermal-flex.kicad_pcb` |
| Run at | 2026-12-25 00:35:16 UTC |

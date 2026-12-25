# DC rails: sensor-board

**✓ All 3 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +3V8: flex to the buck and both LDOs | `+3V8` | 0.276 | – | 3.6 | 1 | 26 | 0.10 | ok |
| +1V1: buck to the sensor's far corner | `+1V1` | 0.276 | – | 0.6 | 0 | 5 | 0.10 | ok |
| +3.3VA: LDO to the sensor | `+3.3VA` | 0.176 | – | 0.7 | 0 | 17 | 0.13 | ok |

Since the record of 2026-12-25 20:40 UTC (the board file has changed since):

- +3V8: flex to the buck and both LDOs: drop 3.6 mV, was 6.8 (-48 %)
- +1V1: buck to the sensor's far corner: drop 0.6 mV, was 1.0 (-38 %)
- +3.3VA: LDO to the sensor: drop 0.7 mV, was 1.1 (-37 %)

## +3V8: flex to the buck and both LDOs

![+3V8: flex to the buck and both LDOs: current density and voltage drop in the copper of +3V8](rail1_3V8__flex_to_the_buck_and_both_LDOs.png)

*+3V8: flex to the buck and both LDOs: current density and voltage drop in the copper of +3V8*

|  |  |
|---|---|
| Net | `+3V8` |
| Current in at | `J1:28`, `J1:29`, `J1:30`, `J1:31` |
| Loads | 3, 0.276 A together |
| Largest drop | 3.56 mV |
| Heat in the copper | 0.8 mW |
| Peak current density | 26 A/mm² on In3.Cu near (130.2, 101.8) mm, averaged over 0.5 mm |
| Vias | 9 carry 1 % of the current or more; the largest carries 0.10 A at (128.85, 96.83) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1491 nodes; on a 0.5 mm grid the drop is 3.44 mV (-3.4 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U2:6` | 0.094 | 3.56 |
| `FB1:1` | 0.176 | 2.64 |
| `U3:4` | 0.006 | 2.88 |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:28` | 0.036 |
| `J1:29` | 0.088 |
| `J1:30` | 0.041 |
| `J1:31` | 0.111 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (128.85, 96.83) | 0.2 | 0.10 |
| (136.85, 109.30) | 0.2 | 0.09 |
| (128.85, 97.48) | 0.2 | 0.08 |
| (137.45, 109.30) | 0.2 | 0.07 |
| (136.85, 108.65) | 0.2 | 0.07 |

## +1V1: buck to the sensor's far corner

![+1V1: buck to the sensor's far corner: current density and voltage drop in the copper of +1V1](rail2_1V1__buck_to_the_sensor_s_far_corner.png)

*+1V1: buck to the sensor's far corner: current density and voltage drop in the copper of +1V1*

|  |  |
|---|---|
| Net | `+1V1` |
| Current in at | `L1:2` |
| Loads | 10, 0.276 A together |
| Largest drop | 0.60 mV |
| Heat in the copper | 0.1 mW |
| Peak current density | 5 A/mm² on F.Cu near (148.8, 100.8) mm, averaged over 0.5 mm |
| Vias | 13 carry 1 % of the current or more; the largest carries 0.10 A at (133.70, 91.60) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 5327 nodes; on a 0.5 mm grid the drop is 0.63 mV (+5.6 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U1:N6` | 0.06 | 0.59 |
| `U1:L5` | 0.04 | 0.54 |
| `U1:L6` | 0.04 | 0.54 |
| `U1:L7` | 0.04 | 0.52 |
| `U1:J1` | 0.03 | 0.60 |
| `U1:J11` | 0.02 | 0.40 |
| `U1:H11` | 0.02 | 0.37 |
| `U1:C11` | 0.01 | 0.12 |
| `U1:A4` | 0.01 | 0.27 |
| `U1:A8` | 0.006 | 0.24 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (133.70, 91.60) | 0.2 | 0.10 |
| (133.70, 92.20) | 0.2 | 0.10 |
| (133.38, 93.20) | 0.2 | 0.07 |
| (148.25, 100.75) | 0.2 | 0.06 |
| (145.25, 97.75) | 0.2 | 0.04 |

- the drop moves 6 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## +3.3VA: LDO to the sensor

![+3.3VA: LDO to the sensor: current density and voltage drop in the copper of +3.3VA](rail3_3_3VA__LDO_to_the_sensor.png)

*+3.3VA: LDO to the sensor: current density and voltage drop in the copper of +3.3VA*

|  |  |
|---|---|
| Net | `+3.3VA` |
| Current in at | `U4:1` |
| Loads | 9, 0.176 A together |
| Largest drop | 0.67 mV |
| Heat in the copper | 0.1 mW |
| Peak current density | 17 A/mm² on B.Cu near (130.2, 100.8) mm, averaged over 0.5 mm |
| Vias | 11 carry 1 % of the current or more; the largest carries 0.13 A at (130.56, 100.75) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 2038 nodes; on a 0.5 mm grid the drop is 0.70 mV (+4.7 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U1:D4` | 0.03 | 0.58 |
| `U1:E8` | 0.02 | 0.60 |
| `U1:J4` | 0.02 | 0.65 |
| `U1:J8` | 0.02 | 0.66 |
| `U1:D8` | 0.02 | 0.58 |
| `U1:K8` | 0.02 | 0.67 |
| `U1:D7` | 0.02 | 0.57 |
| `U1:D6` | 0.02 | 0.56 |
| `U1:B6` | 0.006 | 0.47 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (130.56, 100.75) | 0.2 | 0.13 |
| (130.56, 102.25) | 0.2 | 0.05 |
| (134.75, 102.25) | 0.2 | 0.03 |
| (134.75, 100.75) | 0.2 | 0.02 |
| (134.75, 99.25) | 0.2 | 0.02 |

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `faa1102ec506667716cc7cbb0a5a3c9c26cfe6d1f5a872dee5e3766d834ce8ff` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `7080a243868bef85…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics rails sensor-board.kicad_pcb` |
| Run at | 2026-12-25 21:03:28 UTC |

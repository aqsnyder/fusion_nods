# DC rails: sensor-board

**✓ All 3 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| +3V8: flex to the buck and both LDOs | `+3V8` | 0.276 | – | 3.1 | 1 | 22 | 0.10 | ok |
| +1V1: buck to the sensor's far corner | `+1V1` | 0.276 | – | 0.6 | 0 | 5 | 0.10 | ok |
| +3.3VA: LDO to the sensor | `+3.3VA` | 0.176 | – | 0.6 | 0 | 17 | 0.13 | ok |

No rail has moved since the record of 2026-12-23 09:50 UTC (the board file has changed since).

## +3V8: flex to the buck and both LDOs

![+3V8: flex to the buck and both LDOs: current density and voltage drop in the copper of +3V8](rail1_3V8__flex_to_the_buck_and_both_LDOs.png)

*+3V8: flex to the buck and both LDOs: current density and voltage drop in the copper of +3V8*

|  |  |
|---|---|
| Net | `+3V8` |
| Current in at | `J1:28`, `J1:29`, `J1:30`, `J1:31` |
| Loads | 3, 0.276 A together |
| Largest drop | 3.08 mV |
| Heat in the copper | 0.7 mW |
| Peak current density | 22 A/mm² on In3.Cu near (130.2, 101.8) mm, averaged over 0.5 mm |
| Vias | 9 carry 1 % of the current or more; the largest carries 0.10 A at (128.85, 96.83) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1492 nodes; on a 0.5 mm grid the drop is 3.01 mV (-2.4 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U2:6` | 0.094 | 3.08 |
| `FB1:1` | 0.176 | 2.29 |
| `U3:4` | 0.006 | 2.49 |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:28` | 0.047 |
| `J1:29` | 0.080 |
| `J1:30` | 0.052 |
| `J1:31` | 0.097 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (128.85, 96.83) | 0.2 | 0.10 |
| (136.85, 109.20) | 0.2 | 0.09 |
| (128.85, 97.48) | 0.2 | 0.07 |
| (137.45, 109.20) | 0.2 | 0.07 |
| (136.85, 108.40) | 0.2 | 0.06 |

## +1V1: buck to the sensor's far corner

![+1V1: buck to the sensor's far corner: current density and voltage drop in the copper of +1V1](rail2_1V1__buck_to_the_sensor_s_far_corner.png)

*+1V1: buck to the sensor's far corner: current density and voltage drop in the copper of +1V1*

|  |  |
|---|---|
| Net | `+1V1` |
| Current in at | `L1:2` |
| Loads | 10, 0.276 A together |
| Largest drop | 0.55 mV |
| Heat in the copper | 0.1 mW |
| Peak current density | 5 A/mm² on F.Cu near (148.8, 100.8) mm, averaged over 0.5 mm |
| Vias | 13 carry 1 % of the current or more; the largest carries 0.10 A at (133.70, 91.60) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 5220 nodes; on a 0.5 mm grid the drop is 0.59 mV (+7.0 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U1:N6` | 0.06 | 0.55 |
| `U1:L5` | 0.04 | 0.51 |
| `U1:L6` | 0.04 | 0.50 |
| `U1:L7` | 0.04 | 0.48 |
| `U1:J1` | 0.03 | 0.50 |
| `U1:J11` | 0.02 | 0.36 |
| `U1:H11` | 0.02 | 0.34 |
| `U1:C11` | 0.01 | 0.11 |
| `U1:A4` | 0.01 | 0.25 |
| `U1:A8` | 0.006 | 0.21 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (133.70, 91.60) | 0.2 | 0.10 |
| (133.70, 92.20) | 0.2 | 0.10 |
| (133.38, 93.20) | 0.2 | 0.07 |
| (148.25, 100.75) | 0.2 | 0.06 |
| (145.25, 97.75) | 0.2 | 0.04 |

- the drop moves 7 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## +3.3VA: LDO to the sensor

![+3.3VA: LDO to the sensor: current density and voltage drop in the copper of +3.3VA](rail3_3_3VA__LDO_to_the_sensor.png)

*+3.3VA: LDO to the sensor: current density and voltage drop in the copper of +3.3VA*

|  |  |
|---|---|
| Net | `+3.3VA` |
| Current in at | `U4:1` |
| Loads | 9, 0.176 A together |
| Largest drop | 0.61 mV |
| Heat in the copper | 0.1 mW |
| Peak current density | 17 A/mm² on B.Cu near (130.2, 100.8) mm, averaged over 0.5 mm |
| Vias | 11 carry 1 % of the current or more; the largest carries 0.13 A at (130.56, 100.75) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 2037 nodes; on a 0.5 mm grid the drop is 0.64 mV (+5.4 %) |

| Load | Current (A) | Drop (mV) |
|---|---|---|
| `U1:D4` | 0.03 | 0.53 |
| `U1:E8` | 0.02 | 0.55 |
| `U1:J4` | 0.02 | 0.60 |
| `U1:J8` | 0.02 | 0.60 |
| `U1:D8` | 0.02 | 0.54 |
| `U1:K8` | 0.02 | 0.61 |
| `U1:D7` | 0.02 | 0.52 |
| `U1:D6` | 0.02 | 0.51 |
| `U1:B6` | 0.006 | 0.44 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (130.56, 100.75) | 0.2 | 0.13 |
| (130.56, 102.25) | 0.2 | 0.05 |
| (134.75, 102.25) | 0.2 | 0.03 |
| (134.75, 100.75) | 0.2 | 0.02 |
| (134.75, 99.25) | 0.2 | 0.02 |

- the drop moves 5 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## Where this came from

|  |  |
|---|---|
| Board file | `sensor-board.kicad_pcb` |
| Board checksum (SHA-256) | `d4b46a5b0871ed06d7419e8d568d4bbf91a25ec5378271ad4dabe710b22675a5` |
| Board commit | `b8ff9b3860dace7e258145ea2514a4277fadf3b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `sensor-board.physics.toml` (SHA-256 `6104a41b1046ebd7…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics rails sensor-board.kicad_pcb` |
| Run at | 2026-12-25 05:37:29 UTC |

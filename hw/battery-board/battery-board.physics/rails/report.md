# DC rails: battery-board

**✓ 8 rails and 1 sense tap: all within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| CELL +: wire to fuse | `+CELL` | 4 | 0.18 | 0.7 | 3 | 44 | – | ok |
| Fuse to charge FET | `/Cells and protection/+FUSED` | 4 | 0.20 | 0.8 | 3 | 67 | – | ok |
| Charge FET to discharge FET | `/Cells and protection/FET_DRAIN` | 4 | 0.85 | 3.4 | 14 | 176 | – | ok |
| Discharge FET to charger BAT pins | `+PACK` | 2.24 | 2.61 | 5.9 | 13 | 84 | 0.94 | ok |
| SYS: charger to output eFuse | `+SYS` | 2.24 | 10.29 | 23.0 | 52 | 137 | 0.82 | ok |
| VOUT: eFuse to cable | `+VOUT` | 2.24 | 2.78 | 6.2 | 14 | 168 | – | ok |
| VBUS: USB-C to charger | `VBUS` | 2.5 | 5.53 | 13.8 | 35 | 258 | 0.30 | ok |
| Cable return to sense resistor | `GND` | 2.24 | 1.87 | 4.2 | 9 | 54 | 0.57 | ok |

| Sense | Resistor | I (A) | Its own drop (mV) | Copper adds (mV) | Error (%) | Reads as (mΩ) | Result |
|---|---|---|---|---|---|---|---|
| Pack current: R24 | R24, 3 mΩ | 2.24 | 6.72 | 0.000 | +0.0 | 3.000 | ok |

No rail has moved since the record of 2026-12-25 05:38 UTC (the board file has changed since).

## CELL +: wire to fuse

![CELL +: wire to fuse: current density and voltage drop in the copper of +CELL](rail1_CELL____wire_to_fuse.png)

*CELL +: wire to fuse: current density and voltage drop in the copper of +CELL*

|  |  |
|---|---|
| Net | `+CELL` |
| Current in at | `W1:1` |
| Current out at | `F1:1`, 4 A |
| Resistance | 0.181 mΩ |
| Drop | 0.72 mV |
| Heat in the copper | 2.9 mW |
| Peak current density | 44 A/mm² on B.Cu near (115.2, 95.2) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 451 nodes; on a 0.5 mm grid the drop is 0.72 mV (-0.2 %) |

## Fuse to charge FET

![Fuse to charge FET: current density and voltage drop in the copper of /Cells and protection/+FUSED](rail2_Fuse_to_charge_FET.png)

*Fuse to charge FET: current density and voltage drop in the copper of /Cells and protection/+FUSED*

|  |  |
|---|---|
| Net | `/Cells and protection/+FUSED` |
| Current in at | `F1:2` |
| Current out at | `Q1:1,2,3`, 4 A |
| Resistance | 0.196 mΩ |
| Drop | 0.78 mV |
| Heat in the copper | 3.1 mW |
| Peak current density | 67 A/mm² on B.Cu near (123.8, 94.2) mm, averaged over 0.5 mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 236 nodes; on a 0.5 mm grid the drop is 0.81 mV (+3.4 %) |

| How the current divides between the pads it leaves at | A |
|---|---|
| `Q1:1` | 1.357 |
| `Q1:2` | 1.237 |
| `Q1:3` | 1.407 |

## Charge FET to discharge FET

![Charge FET to discharge FET: current density and voltage drop in the copper of /Cells and protection/FET_DRAIN](rail3_Charge_FET_to_discharge_FET.png)

*Charge FET to discharge FET: current density and voltage drop in the copper of /Cells and protection/FET_DRAIN*

|  |  |
|---|---|
| Net | `/Cells and protection/FET_DRAIN` |
| Current in at | `Q1:5` |
| Current out at | `Q2:5`, 4 A |
| Resistance | 0.848 mΩ |
| Drop | 3.39 mV |
| Heat in the copper | 13.6 mW |
| Peak current density | 176 A/mm² on B.Cu near (128.2, 94.2) mm, averaged over 0.5 mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 262 nodes; on a 0.5 mm grid the drop is 3.36 mV (-0.9 %) |

## Discharge FET to charger BAT pins

![Discharge FET to charger BAT pins: current density and voltage drop in the copper of +PACK](rail4_Discharge_FET_to_charger_BAT_pins.png)

*Discharge FET to charger BAT pins: current density and voltage drop in the copper of +PACK*

|  |  |
|---|---|
| Net | `+PACK` |
| Current in at | `Q2:1`, `Q2:2`, `Q2:3` |
| Current out at | `U1:13,14`, 2.24 A |
| Resistance | 2.612 mΩ |
| Drop | 5.85 mV |
| Heat in the copper | 13.1 mW |
| Peak current density | 84 A/mm² on F.Cu near (126.2, 96.8) mm, averaged over 0.5 mm |
| Vias | 8 carry 1 % of the current or more; the largest carries 0.94 A at (125.80, 96.38) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.125 mm, 4775 nodes; on a 0.25 mm grid the drop is 5.72 mV (-2.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `Q2:1` | 0.751 |
| `Q2:2` | 0.728 |
| `Q2:3` | 0.761 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:13` | 1.439 |
| `U1:14` | 0.801 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (125.80, 96.38) | 0.2 | 0.94 |
| (133.00, 95.20) | 0.2 | 0.59 |
| (133.00, 94.60) | 0.2 | 0.57 |
| (125.20, 96.38) | 0.2 | 0.55 |
| (133.00, 94.00) | 0.2 | 0.55 |

## SYS: charger to output eFuse

![SYS: charger to output eFuse: current density and voltage drop in the copper of +SYS](rail5_SYS__charger_to_output_eFuse.png)

*SYS: charger to output eFuse: current density and voltage drop in the copper of +SYS*

|  |  |
|---|---|
| Net | `+SYS` |
| Current in at | `U1:15`, `U1:16` |
| Current out at | `U3:3,4`, 2.24 A |
| Resistance | 10.289 mΩ |
| Drop | 23.05 mV |
| Heat in the copper | 51.6 mW |
| Peak current density | 137 A/mm² on In2.Cu near (125.8, 100.2) mm, averaged over 0.5 mm |
| Vias | 12 carry 1 % of the current or more; the largest carries 0.82 A at (149.10, 96.45) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 2387 nodes; on a 0.5 mm grid the drop is 22.77 mV (-1.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U1:15` | 1.145 |
| `U1:16` | 1.095 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U3:3` | 0.384 |
| `U3:4` | 1.856 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (149.10, 96.45) | 0.2 | 0.82 |
| (150.20, 96.45) | 0.2 | 0.71 |
| (149.70, 96.45) | 0.2 | 0.71 |
| (124.25, 99.28) | 0.2 | 0.67 |
| (123.70, 99.28) | 0.2 | 0.49 |

## VOUT: eFuse to cable

![VOUT: eFuse to cable: current density and voltage drop in the copper of +VOUT](rail6_VOUT__eFuse_to_cable.png)

*VOUT: eFuse to cable: current density and voltage drop in the copper of +VOUT*

|  |  |
|---|---|
| Net | `+VOUT` |
| Current in at | `U3:5` |
| Current out at | `J2:1,2`, 2.24 A |
| Resistance | 2.780 mΩ |
| Drop | 6.23 mV |
| Heat in the copper | 13.9 mW |
| Peak current density | 168 A/mm² on F.Cu near (152.8, 95.8) mm, averaged over 0.5 mm |
| Vias | None carries 1 % of the current or more |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.125 mm, 2334 nodes; on a 0.25 mm grid the drop is 6.37 mV (+2.3 %) |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J2:1` | 0.848 |
| `J2:2` | 1.392 |

## VBUS: USB-C to charger

![VBUS: USB-C to charger: current density and voltage drop in the copper of VBUS](rail7_VBUS__USB_C_to_charger.png)

*VBUS: USB-C to charger: current density and voltage drop in the copper of VBUS*

|  |  |
|---|---|
| Net | `VBUS` |
| Current in at | `J1:A4`, `J1:A9`, `J1:B4`, `J1:B9` |
| Current out at | `U1:23`, 2.5 A |
| Resistance | 5.528 mΩ |
| Drop | 13.82 mV |
| Heat in the copper | 34.5 mW |
| Peak current density | 258 A/mm² on F.Cu near (130.2, 100.8) mm, averaged over 0.5 mm |
| Vias | 5 carry 1 % of the current or more; the largest carries 0.30 A at (136.95, 100.42) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 642 nodes; on a 0.5 mm grid the drop is 13.30 mV (-3.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:B9` | 2.240 |
| `J1:B4` | 0.260 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (136.95, 100.42) | 0.2 | 0.30 |
| (142.40, 100.42) | 0.2 | 0.12 |
| (143.05, 100.42) | 0.2 | 0.08 |
| (143.70, 100.42) | 0.2 | 0.05 |
| (137.60, 100.42) | 0.2 | 0.04 |

## Cable return to sense resistor

![Cable return to sense resistor: current density and voltage drop in the copper of GND](rail8_Cable_return_to_sense_resistor.png)

*Cable return to sense resistor: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J2:3`, `J2:4` |
| Current out at | `R24:1`, 2.24 A |
| Resistance | 1.874 mΩ |
| Drop | 4.20 mV |
| Heat in the copper | 9.4 mW |
| Peak current density | 54 A/mm² on F.Cu near (156.8, 103.2) mm, averaged over 0.5 mm |
| Vias | 39 carry 1 % of the current or more; the largest carries 0.57 A at (157.40, 101.90) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 37868 nodes; on a 0.5 mm grid the drop is 4.40 mV (+4.7 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J2:3` | 1.132 |
| `J2:4` | 1.108 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (157.40, 101.90) | 0.2 | 0.57 |
| (157.40, 103.10) | 0.2 | 0.53 |
| (121.85, 105.30) | 0.2 | 0.49 |
| (121.85, 105.90) | 0.2 | 0.47 |
| (121.85, 106.50) | 0.2 | 0.44 |

## Pack current: R24

The amplifier sees the drop of R24 plus the drop in whatever power copper lies between each tap and the pad of R24. A tap carries no current, so the pad it ends on is at the voltage of the place where it joins that copper.

|  |  |
|---|---|
| Resistor | `R24`, 3 mΩ |
| Current | 2.24 A |
| The resistor's own drop | 6.720 mV |
| Copper between the taps adds | 0.000 mV |
| The reading is off by | +0.00 % |
| The resistor reads as | 3.0000 mΩ |

| Side | Tap ends on | All the copper on this side (mΩ) | Of it, inside the tap (mΩ) | which adds (mV) |
|---|---|---|---|---|
| `GND` | `R22:1` | 1.874 | 0.000 | 0.000 |
| `CELL_NEG` | `R23:1` | 0.221 | 0.000 | 0.000 |

![Pack current: R24: the copper of GND, with the tap at R22:1](sense1a_Pack_current__R24.png)

*Pack current: R24: the copper of GND, with the tap at R22:1*

![Pack current: R24: the copper of CELL_NEG, with the tap at R23:1](sense1b_Pack_current__R24.png)

*Pack current: R24: the copper of CELL_NEG, with the tap at R23:1*

- the tap at R22:1 leaves from the pad of R24 itself, so no copper is counted on that side. Where on the pad it leaves is not modelled
- the tap at R23:1 leaves from the pad of R24 itself, so no copper is counted on that side. Where on the pad it leaves is not modelled

## Where this came from

|  |  |
|---|---|
| Board file | `battery-board.kicad_pcb` |
| Board checksum (SHA-256) | `ccfc748248f3fdcca89ec24011ed2c98e654cacb5ad649fa968b6aa186a15f69` |
| Board commit | `9bc8fa4a4ad00041738e79fbaf9682842fcdb75a`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `battery-board.physics.toml` (SHA-256 `a90c44ea29c391f0…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics rails battery-board.kicad_pcb` |
| Run at | 2026-12-25 06:01:52 UTC |

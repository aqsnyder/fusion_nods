# DC rails: main-board

**✓ All 14 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| 0.95 V core to the FPGA | `+0V95` | 2.5 | 5.45 | 13.6 | 34 | 147 | 0.45 | ok |
| 0.85 V to the FPGA | `+0V85` | 0.5 | 40.46 | 20.2 | 10 | 139 | 0.18 | ok |
| 1.1 V to the memory | `+1V1` | 0.8 | 36.61 | 29.3 | 23 | 112 | 0.80 | ok |
| 1.8 V to the FPGA | `+1V8` | 0.5 | 21.86 | 10.9 | 5 | 92 | 0.10 | ok |
| Battery to the multiplexer | `VBAT` | 2.2 | 5.09 | 11.2 | 25 | 327 | 0.68 | ok |
| Input to the core converter | `VIN_SYS` | 0.5 | 16.06 | 8.0 | 4 | 82 | 0.34 | ok |
| 3.3 V to the thermal core's switch | `+3V3` | 1.03 | 16.89 | 17.4 | 18 | 74 | 0.35 | ok |
| The switch to the bead | `3V3_CORE_SW` | 1.03 | 4.74 | 4.9 | 5 | 75 | – | ok |
| The bead to the thermal core's connector | `+3V3_CORE` | 1.03 | 5.03 | 5.2 | 5 | 132 | 0.53 | ok |
| Ground from the thermal core's connector | `GND` | 1.03 | 0.90 | 0.9 | 1 | 7 | 0.19 | ok |
| Battery to board F, both lights on | `VBAT` | 0.8 | 95.35 | 76.3 | 61 | 225 | 0.35 | ok |
| 5.3 V to the switch of the left screen | `+5V3` | 0.55 | 132.78 | 73.0 | 40 | 142 | 0.55 | ok |
| 5.3 V to the left screen | `VPOD_L` | 0.55 | 9.09 | 5.0 | 3 | 92 | 0.22 | ok |
| 5.3 V to the right screen | `VPOD_R` | 0.55 | 14.76 | 8.1 | 4 | 76 | 0.38 | ok |

Since the record of 2026-12-26 01:10 UTC (the board file has changed since):

- 1.1 V to the memory: drop 29.3 mV, was 28.8 (+2 %)
- 3.3 V to the thermal core's switch: drop 17.4 mV, was 16.7 (+4 %)
- Ground from the thermal core's connector: drop 0.9 mV, was 0.9 (-2 %)

## 0.95 V core to the FPGA

![0.95 V core to the FPGA: current density and voltage drop in the copper of +0V95](rail1_0_95_V_core_to_the_FPGA.png)

*0.95 V core to the FPGA: current density and voltage drop in the copper of +0V95*

|  |  |
|---|---|
| Net | `+0V95` |
| Current in at | `U7:10`, `U7:9` |
| Current out at | `U1:H11, U1:H13, U1:J8, U1:J10, U1:J12, U1:J14, U1:K9, U1:K11, U1:K13, U1:K15, U1:L8, U1:L10, U1:L12, U1:L14, U1:M9, U1:M11, U1:M13, U1:M15, U1:R8, U1:R15, U1:R16, U1:T8, U1:T16, U1:U7, U1:U8, U1:U16`, 2.5 A |
| Resistance | 5.446 mΩ |
| Drop | 13.61 mV |
| Heat in the copper | 34.0 mW |
| Peak current density | 147 A/mm² on In6.Cu near (153.8, 99.2) mm, averaged over 0.5 mm |
| Vias | 35 carry 1 % of the current or more; the largest carries 0.45 A at (152.40, 99.80) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 6340 nodes; on a 0.5 mm grid the drop is 13.19 mV (-3.1 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U7:9` | 0.473 |
| `U7:10` | 2.027 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:H11` | 0.092 |
| `U1:H13` | 0.442 |
| `U1:J8` | 0.014 |
| `U1:J10` | 0.061 |
| `U1:J12` | 0.161 |
| `U1:J14` | 0.332 |
| `U1:K9` | 0.031 |
| `U1:K11` | 0.071 |
| `U1:K13` | 0.165 |
| `U1:K15` | 0.337 |
| `U1:L8` | 0.024 |
| `U1:L10` | 0.040 |
| `U1:L12` | 0.095 |
| `U1:L14` | 0.152 |
| `U1:M9` | 0.026 |
| `U1:M11` | 0.052 |
| `U1:M13` | 0.088 |
| `U1:M15` | 0.165 |
| `U1:R8` | 0.001 |
| `U1:R15` | 0.049 |
| `U1:R16` | 0.051 |
| `U1:T8` | 0.001 |
| `U1:T16` | 0.028 |
| `U1:U7` | 0.001 |
| `U1:U8` | 0.001 |
| `U1:U16` | 0.022 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (152.40, 99.80) | 0.15 | 0.45 |
| (153.20, 99.00) | 0.15 | 0.44 |
| (161.10, 101.85) | 0.15 | 0.37 |
| (151.60, 100.60) | 0.15 | 0.34 |
| (161.10, 101.25) | 0.15 | 0.28 |

## 0.85 V to the FPGA

![0.85 V to the FPGA: current density and voltage drop in the copper of +0V85](rail2_0_85_V_to_the_FPGA.png)

*0.85 V to the FPGA: current density and voltage drop in the copper of +0V85*

|  |  |
|---|---|
| Net | `+0V85` |
| Current in at | `U8:10`, `U8:9` |
| Current out at | `U1:N9, U1:N10, U1:N12, U1:N14, U1:P9, U1:P10, U1:P11, U1:P12, U1:P13, U1:P14, U1:R10, U1:R11, U1:R13, U1:T10, U1:T13`, 0.5 A |
| Resistance | 40.459 mΩ |
| Drop | 20.23 mV |
| Heat in the copper | 10.1 mW |
| Peak current density | 139 A/mm² on In6.Cu near (156.2, 94.8) mm, averaged over 0.5 mm |
| Vias | 20 carry 1 % of the current or more; the largest carries 0.18 A at (148.40, 95.80) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 2990 nodes; on a 0.5 mm grid the drop is 19.14 mV (-5.4 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U8:9` | 0.093 |
| `U8:10` | 0.407 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:N9` | 0.052 |
| `U1:N10` | 0.035 |
| `U1:N12` | 0.013 |
| `U1:N14` | 0.003 |
| `U1:P9` | 0.142 |
| `U1:P10` | 0.065 |
| `U1:P11` | 0.030 |
| `U1:P12` | 0.016 |
| `U1:P13` | 0.010 |
| `U1:P14` | 0.004 |
| `U1:R10` | 0.051 |
| `U1:R11` | 0.030 |
| `U1:R13` | 0.005 |
| `U1:T10` | 0.040 |
| `U1:T13` | 0.003 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (148.40, 95.80) | 0.15 | 0.18 |
| (160.62, 93.13) | 0.15 | 0.17 |
| (160.32, 92.83) | 0.15 | 0.15 |
| (161.32, 92.86) | 0.15 | 0.12 |
| (148.40, 96.60) | 0.15 | 0.10 |

- the drop moves 5 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## 1.1 V to the memory

![1.1 V to the memory: current density and voltage drop in the copper of +1V1](rail3_1_1_V_to_the_memory.png)

*1.1 V to the memory: current density and voltage drop in the copper of +1V1*

|  |  |
|---|---|
| Net | `+1V1` |
| Current in at | `U10:10`, `U10:9` |
| Current out at | `U2:A4, U2:A9, U2:B3, U2:B5, U2:B8, U2:B10, U2:D1, U2:D5, U2:D8, U2:D12, U2:F3, U2:F5, U2:F8, U2:F10, U2:H1, U2:H5, U2:H8, U2:H12, U2:K1, U2:K3, U2:K10, U2:K12, U2:N1, U2:N3, U2:N10, U2:N12, U2:R1, U2:R5, U2:R8, U2:R12, U2:U3, U2:U5, U2:U8, U2:U10, U2:W1, U2:W5, U2:W8, U2:W12, U2:AA3, U2:AA5, U2:AA8, U2:AA10, U2:AB4, U2:AB9`, 0.8 A |
| Resistance | 36.610 mΩ |
| Drop | 29.29 mV |
| Heat in the copper | 23.4 mW |
| Peak current density | 112 A/mm² on In6.Cu near (144.8, 92.8) mm, averaged over 0.5 mm |
| Vias | 30 carry 1 % of the current or more; the largest carries 0.80 A at (145.20, 93.40) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 10602 nodes; on a 0.5 mm grid the drop is 28.15 mV (-3.9 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U10:9` | 0.195 |
| `U10:10` | 0.605 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U2:A4` | 0.000 |
| `U2:A9` | 0.000 |
| `U2:B3` | 0.001 |
| `U2:B5` | 0.001 |
| `U2:B8` | 0.000 |
| `U2:B10` | 0.000 |
| `U2:D1` | 0.001 |
| `U2:D5` | 0.001 |
| `U2:D8` | 0.001 |
| `U2:D12` | 0.000 |
| `U2:F3` | 0.007 |
| `U2:F5` | 0.003 |
| `U2:F8` | 0.002 |
| `U2:F10` | 0.001 |
| `U2:H1` | 0.016 |
| `U2:H5` | 0.008 |
| `U2:H8` | 0.003 |
| `U2:H12` | 0.000 |
| `U2:K1` | 0.082 |
| `U2:K3` | 0.020 |
| `U2:K10` | 0.002 |
| `U2:K12` | 0.001 |
| `U2:N1` | 0.097 |
| `U2:N3` | 0.030 |
| `U2:N10` | 0.002 |
| `U2:N12` | 0.001 |
| `U2:R1` | 0.115 |
| `U2:R5` | 0.018 |
| `U2:R8` | 0.004 |
| `U2:R12` | 0.000 |
| `U2:U3` | 0.062 |
| `U2:U5` | 0.004 |
| `U2:U8` | 0.003 |
| `U2:U10` | 0.001 |
| `U2:W1` | 0.229 |
| `U2:W5` | 0.004 |
| `U2:W8` | 0.002 |
| `U2:W12` | 0.000 |
| `U2:AA3` | 0.047 |
| `U2:AA5` | 0.004 |
| `U2:AA8` | 0.001 |
| `U2:AA10` | 0.000 |
| `U2:AB4` | 0.027 |
| `U2:AB9` | 0.000 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (145.20, 93.40) | 0.15 | 0.80 |
| (140.10, 95.10) | 0.15 | 0.23 |
| (174.60, 89.91) | 0.15 | 0.16 |
| (174.10, 91.25) | 0.15 | 0.16 |
| (140.10, 97.70) | 0.15 | 0.12 |

## 1.8 V to the FPGA

![1.8 V to the FPGA: current density and voltage drop in the copper of +1V8](rail4_1_8_V_to_the_FPGA.png)

*1.8 V to the FPGA: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `U9:10`, `U9:9` |
| Current out at | `U1:B4, U1:D1, U1:D7, U1:D9, U1:D11, U1:D13, U1:D15, U1:D17, U1:D19, U1:D21, U1:F4, U1:H1, U1:H9, U1:H14, U1:H21, U1:N8, U1:N15`, 0.5 A |
| Resistance | 21.864 mΩ |
| Drop | 10.93 mV |
| Heat in the copper | 5.5 mW |
| Peak current density | 92 A/mm² on In5.Cu near (164.2, 98.8) mm, averaged over 0.5 mm |
| Vias | 24 carry 1 % of the current or more; the largest carries 0.10 A at (156.40, 94.20) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 13178 nodes; on a 0.5 mm grid the drop is 10.26 mV (-6.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U9:9` | 0.095 |
| `U9:10` | 0.405 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:B4` | 0.095 |
| `U1:D1` | 0.057 |
| `U1:D7` | 0.103 |
| `U1:D9` | 0.099 |
| `U1:D11` | 0.057 |
| `U1:D13` | 0.013 |
| `U1:D15` | 0.003 |
| `U1:D17` | 0.001 |
| `U1:D19` | 0.000 |
| `U1:D21` | 0.000 |
| `U1:F4` | 0.047 |
| `U1:H1` | 0.014 |
| `U1:H9` | 0.009 |
| `U1:H14` | 0.001 |
| `U1:H21` | 0.000 |
| `U1:N8` | 0.001 |
| `U1:N15` | 0.000 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (156.40, 94.20) | 0.15 | 0.10 |
| (156.40, 95.80) | 0.15 | 0.10 |
| (158.00, 91.80) | 0.15 | 0.10 |
| (169.53, 99.30) | 0.15 | 0.09 |
| (169.22, 99.63) | 0.15 | 0.09 |

- the drop moves 6 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## Battery to the multiplexer

![Battery to the multiplexer: current density and voltage drop in the copper of VBAT](rail5_Battery_to_the_multiplexer.png)

*Battery to the multiplexer: current density and voltage drop in the copper of VBAT*

|  |  |
|---|---|
| Net | `VBAT` |
| Current in at | `J1:1`, `J1:2` |
| Current out at | `U13:7`, 2.2 A |
| Resistance | 5.092 mΩ |
| Drop | 11.20 mV |
| Heat in the copper | 24.6 mW |
| Peak current density | 327 A/mm² on In5.Cu near (179.8, 97.8) mm, averaged over 0.5 mm |
| Vias | 13 carry 1 % of the current or more; the largest carries 0.68 A at (177.95, 97.72) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 9659 nodes; on a 0.5 mm grid the drop is 10.57 mV (-5.7 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 1.419 |
| `J1:2` | 0.781 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (177.95, 97.72) | 0.15 | 0.68 |
| (177.75, 97.33) | 0.15 | 0.52 |
| (177.75, 98.12) | 0.15 | 0.51 |
| (177.95, 98.53) | 0.15 | 0.50 |
| (180.70, 98.42) | 0.15 | 0.45 |

- the drop moves 6 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## Input to the core converter

![Input to the core converter: current density and voltage drop in the copper of VIN_SYS](rail6_Input_to_the_core_converter.png)

*Input to the core converter: current density and voltage drop in the copper of VIN_SYS*

|  |  |
|---|---|
| Net | `VIN_SYS` |
| Current in at | `U13:1`, `U13:8` |
| Current out at | `U7:1, U7:2`, 0.5 A |
| Resistance | 16.061 mΩ |
| Drop | 8.03 mV |
| Heat in the copper | 4.0 mW |
| Peak current density | 82 A/mm² on In6.Cu near (171.2, 100.2) mm, averaged over 0.5 mm |
| Vias | 19 carry 1 % of the current or more; the largest carries 0.34 A at (171.68, 99.96) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 7067 nodes; on a 0.5 mm grid the drop is 8.02 mV (-0.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U13:1` | 0.446 |
| `U13:8` | 0.054 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U7:1` | 0.332 |
| `U7:2` | 0.168 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (171.68, 99.96) | 0.15 | 0.34 |
| (166.20, 99.95) | 0.15 | 0.25 |
| (166.20, 100.55) | 0.15 | 0.17 |
| (171.68, 99.30) | 0.15 | 0.17 |
| (175.85, 99.97) | 0.15 | 0.16 |

## 3.3 V to the thermal core's switch

![3.3 V to the thermal core's switch: current density and voltage drop in the copper of +3V3](rail7_3_3_V_to_the_thermal_core_s_switch.png)

*3.3 V to the thermal core's switch: current density and voltage drop in the copper of +3V3*

|  |  |
|---|---|
| Net | `+3V3` |
| Current in at | `U6:10`, `U6:9` |
| Current out at | `U17:1`, 1.03 A |
| Resistance | 16.887 mΩ |
| Drop | 17.39 mV |
| Heat in the copper | 17.9 mW |
| Peak current density | 74 A/mm² on In6.Cu near (169.2, 110.8) mm, averaged over 0.5 mm |
| Vias | 20 carry 1 % of the current or more; the largest carries 0.35 A at (162.26, 108.85) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 12720 nodes; on a 0.5 mm grid the drop is 16.96 mV (-2.5 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U6:9` | 0.246 |
| `U6:10` | 0.784 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (162.26, 108.85) | 0.15 | 0.35 |
| (161.96, 108.55) | 0.15 | 0.27 |
| (166.15, 109.01) | 0.15 | 0.25 |
| (167.20, 104.61) | 0.15 | 0.25 |
| (161.46, 108.60) | 0.15 | 0.22 |

## The switch to the bead

![The switch to the bead: current density and voltage drop in the copper of 3V3_CORE_SW](rail8_The_switch_to_the_bead.png)

*The switch to the bead: current density and voltage drop in the copper of 3V3_CORE_SW*

|  |  |
|---|---|
| Net | `3V3_CORE_SW` |
| Current in at | `U17:5`, `U17:6` |
| Current out at | `FB1:1`, 1.03 A |
| Resistance | 4.738 mΩ |
| Drop | 4.88 mV |
| Heat in the copper | 5.0 mW |
| Peak current density | 75 A/mm² on F.Cu near (162.2, 108.2) mm, averaged over 0.5 mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 126 nodes; on a 0.5 mm grid the drop is 4.90 mV (+0.4 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U17:5` | 0.002 |
| `U17:6` | 1.028 |

## The bead to the thermal core's connector

![The bead to the thermal core's connector: current density and voltage drop in the copper of +3V3_CORE](rail9_The_bead_to_the_thermal_core_s_connector.png)

*The bead to the thermal core's connector: current density and voltage drop in the copper of +3V3_CORE*

|  |  |
|---|---|
| Net | `+3V3_CORE` |
| Current in at | `FB1:2` |
| Current out at | `J8:2, J8:3, J8:4, J8:5, J8:6`, 1.03 A |
| Resistance | 5.029 mΩ |
| Drop | 5.18 mV |
| Heat in the copper | 5.3 mW |
| Peak current density | 132 A/mm² on In5.Cu near (156.2, 108.2) mm, averaged over 0.5 mm |
| Vias | 9 carry 1 % of the current or more; the largest carries 0.53 A at (157.91, 108.40) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1245 nodes; on a 0.5 mm grid the drop is 5.14 mV (-0.7 %) |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J8:2` | 0.310 |
| `J8:3` | 0.218 |
| `J8:4` | 0.186 |
| `J8:5` | 0.179 |
| `J8:6` | 0.137 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (157.91, 108.40) | 0.15 | 0.53 |
| (157.91, 107.80) | 0.15 | 0.50 |
| (155.40, 107.17) | 0.15 | 0.31 |
| (157.60, 110.50) | 0.15 | 0.30 |
| (155.10, 110.80) | 0.15 | 0.22 |

## Ground from the thermal core's connector

![Ground from the thermal core's connector: current density and voltage drop in the copper of GND](rail10_Ground_from_the_thermal_core_s_connector.png)

*Ground from the thermal core's connector: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J8:1`, `J8:10`, `J8:21`, `J8:31`, `J8:33`, `J8:39`, `J8:7` |
| Current out at | `U6:11`, 1.03 A |
| Resistance | 0.896 mΩ |
| Drop | 0.92 mV |
| Heat in the copper | 0.9 mW |
| Peak current density | 7 A/mm² on In1.Cu near (187.2, 106.2) mm, averaged over 0.5 mm |
| Vias | 100 carry 1 % of the current or more; the largest carries 0.19 A at (187.00, 106.50) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 179470 nodes; on a 0.5 mm grid the drop is 0.93 mV (+1.1 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J8:1` | 0.366 |
| `J8:7` | 0.114 |
| `J8:10` | 0.148 |
| `J8:21` | 0.096 |
| `J8:31` | 0.098 |
| `J8:33` | 0.051 |
| `J8:39` | 0.156 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (187.00, 106.50) | 0.15 | 0.19 |
| (187.00, 108.90) | 0.15 | 0.15 |
| (186.50, 107.42) | 0.15 | 0.14 |
| (153.00, 107.17) | 0.15 | 0.13 |
| (187.00, 107.10) | 0.15 | 0.13 |

## Battery to board F, both lights on

![Battery to board F, both lights on: current density and voltage drop in the copper of VBAT](rail11_Battery_to_board_F__both_lights_on.png)

*Battery to board F, both lights on: current density and voltage drop in the copper of VBAT*

|  |  |
|---|---|
| Net | `VBAT` |
| Current in at | `J1:1`, `J1:2` |
| Current out at | `J3:3, J3:4, J3:17, J3:18`, 0.8 A |
| Resistance | 95.354 mΩ |
| Drop | 76.28 mV |
| Heat in the copper | 61.0 mW |
| Peak current density | 225 A/mm² on In6.Cu near (166.2, 109.2) mm, averaged over 0.5 mm |
| Vias | 15 carry 1 % of the current or more; the largest carries 0.35 A at (177.80, 101.62) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 9659 nodes; on a 0.5 mm grid the drop is 74.44 mV (-2.4 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 0.498 |
| `J1:2` | 0.302 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J3:3` | 0.321 |
| `J3:4` | 0.331 |
| `J3:17` | 0.149 |
| `J3:18` | 0.000 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (177.80, 101.62) | 0.15 | 0.35 |
| (116.25, 100.55) | 0.15 | 0.35 |
| (116.25, 100.05) | 0.15 | 0.32 |
| (178.40, 101.62) | 0.15 | 0.24 |
| (177.80, 101.03) | 0.15 | 0.20 |

## 5.3 V to the switch of the left screen

![5.3 V to the switch of the left screen: current density and voltage drop in the copper of +5V3](rail12_5_3_V_to_the_switch_of_the_left_screen.png)

*5.3 V to the switch of the left screen: current density and voltage drop in the copper of +5V3*

|  |  |
|---|---|
| Net | `+5V3` |
| Current in at | `U11:10`, `U11:9` |
| Current out at | `U15:1`, 0.55 A |
| Resistance | 132.781 mΩ |
| Drop | 73.03 mV |
| Heat in the copper | 40.2 mW |
| Peak current density | 142 A/mm² on In5.Cu near (178.8, 101.8) mm, averaged over 0.5 mm |
| Vias | 9 carry 1 % of the current or more; the largest carries 0.55 A at (113.60, 93.06) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 5602 nodes; on a 0.5 mm grid the drop is 71.23 mV (-2.5 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U11:9` | 0.246 |
| `U11:10` | 0.304 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (113.60, 93.06) | 0.15 | 0.55 |
| (186.75, 94.70) | 0.15 | 0.12 |
| (186.15, 94.70) | 0.15 | 0.11 |
| (186.75, 94.30) | 0.15 | 0.07 |
| (186.15, 94.30) | 0.15 | 0.06 |

## 5.3 V to the left screen

![5.3 V to the left screen: current density and voltage drop in the copper of VPOD_L](rail13_5_3_V_to_the_left_screen.png)

*5.3 V to the left screen: current density and voltage drop in the copper of VPOD_L*

|  |  |
|---|---|
| Net | `VPOD_L` |
| Current in at | `U15:5`, `U15:6` |
| Current out at | `J4:26, J4:27, J4:28`, 0.55 A |
| Resistance | 9.088 mΩ |
| Drop | 5.00 mV |
| Heat in the copper | 2.8 mW |
| Peak current density | 92 A/mm² on In5.Cu near (116.2, 95.2) mm, averaged over 0.5 mm |
| Vias | 6 carry 1 % of the current or more; the largest carries 0.22 A at (113.55, 94.74) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1081 nodes; on a 0.5 mm grid the drop is 4.89 mV (-2.1 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U15:5` | 0.297 |
| `U15:6` | 0.253 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J4:26` | 0.155 |
| `J4:27` | 0.175 |
| `J4:28` | 0.220 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (113.55, 94.74) | 0.15 | 0.22 |
| (116.00, 97.05) | 0.15 | 0.22 |
| (112.90, 94.74) | 0.15 | 0.18 |
| (116.40, 97.05) | 0.15 | 0.17 |
| (116.80, 97.05) | 0.15 | 0.15 |

## 5.3 V to the right screen

![5.3 V to the right screen: current density and voltage drop in the copper of VPOD_R](rail14_5_3_V_to_the_right_screen.png)

*5.3 V to the right screen: current density and voltage drop in the copper of VPOD_R*

|  |  |
|---|---|
| Net | `VPOD_R` |
| Current in at | `U16:5`, `U16:6` |
| Current out at | `J5:26, J5:27, J5:28`, 0.55 A |
| Resistance | 14.757 mΩ |
| Drop | 8.12 mV |
| Heat in the copper | 4.5 mW |
| Peak current density | 76 A/mm² on In6.Cu near (165.2, 99.8) mm, averaged over 0.5 mm |
| Vias | 5 carry 1 % of the current or more; the largest carries 0.38 A at (167.96, 103.65) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 665 nodes; on a 0.5 mm grid the drop is 8.02 mV (-1.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U16:5` | 0.173 |
| `U16:6` | 0.377 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J5:26` | 0.243 |
| `J5:27` | 0.000 |
| `J5:28` | 0.307 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (167.96, 103.65) | 0.15 | 0.38 |
| (164.60, 98.05) | 0.15 | 0.24 |
| (163.70, 97.05) | 0.15 | 0.20 |
| (167.96, 104.30) | 0.15 | 0.17 |
| (163.35, 96.85) | 0.15 | 0.10 |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `689a39af781d344b9aa7d782700cb8f6f6d5fa51aed79119760f4286bf5955c4` |
| Board commit | `a67b08b26c3e2c4bb881518a96707a6b88e3a240`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `4a62d9acc4f73306…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics rails main-board.kicad_pcb` |
| Run at | 2026-12-26 01:41:24 UTC |

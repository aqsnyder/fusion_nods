# DC rails: main-board

**✓ All 14 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| 0.95 V core to the FPGA | `+0V95` | 2.5 | 4.45 | 11.1 | 28 | 129 | 0.44 | ok |
| 0.85 V to the FPGA | `+0V85` | 0.5 | 25.71 | 12.9 | 6 | 119 | 0.16 | ok |
| 1.1 V to the memory | `+1V1` | 0.8 | 26.59 | 21.3 | 17 | 68 | 0.24 | ok |
| 1.8 V to the FPGA | `+1V8` | 0.5 | 25.27 | 12.6 | 6 | 82 | 0.30 | ok |
| Battery to the multiplexer | `VBAT` | 2.2 | 4.57 | 10.1 | 22 | 302 | 0.66 | ok |
| Input to the core converter | `VIN_SYS` | 0.5 | 14.15 | 7.1 | 4 | 60 | 0.42 | ok |
| 3.3 V to the thermal core's switch | `+3V3` | 1.03 | 15.74 | 16.2 | 17 | 72 | 0.30 | ok |
| The switch to the bead | `3V3_CORE_SW` | 1.03 | 4.74 | 4.9 | 5 | 75 | – | ok |
| The bead to the thermal core's connector | `+3V3_CORE` | 1.03 | 5.15 | 5.3 | 5 | 99 | 0.67 | ok |
| Ground from the thermal core's connector | `GND` | 1.03 | 0.91 | 0.9 | 1 | 7 | 0.19 | ok |
| Battery to board F, both lights on | `VBAT` | 0.8 | 99.62 | 79.7 | 64 | 206 | 0.36 | ok |
| 5.3 V to the switch of the left screen | `+5V3` | 0.55 | 124.37 | 68.4 | 38 | 166 | 0.55 | ok |
| 5.3 V to the left screen | `VPOD_L` | 0.55 | 5.89 | 3.2 | 2 | 66 | 0.21 | ok |
| 5.3 V to the right screen | `VPOD_R` | 0.55 | 10.58 | 5.8 | 3 | 47 | 0.32 | ok |

Since the record of 2027-01-01 00:57 UTC (the board file has changed since):

- 3.3 V to the thermal core's switch: drop 16.2 mV, was 17.3 (-6 %)
- Battery to board F, both lights on: drop 79.7 mV, was 78.4 (+2 %)

## 0.95 V core to the FPGA

![0.95 V core to the FPGA: current density and voltage drop in the copper of +0V95](rail1_0_95_V_core_to_the_FPGA.png)

*0.95 V core to the FPGA: current density and voltage drop in the copper of +0V95*

|  |  |
|---|---|
| Net | `+0V95` |
| Current in at | `U7:10`, `U7:9` |
| Current out at | `U1:H11, U1:H13, U1:J8, U1:J10, U1:J12, U1:J14, U1:K9, U1:K11, U1:K13, U1:K15, U1:L8, U1:L10, U1:L12, U1:L14, U1:M9, U1:M11, U1:M13, U1:M15, U1:R8, U1:R15, U1:R16, U1:T8, U1:T16, U1:U7, U1:U8, U1:U16`, 2.5 A |
| Resistance | 4.450 mΩ |
| Drop | 11.12 mV |
| Heat in the copper | 27.8 mW |
| Peak current density | 129 A/mm² on In6.Cu near (154.8, 98.8) mm, averaged over 0.5 mm |
| Vias | 35 carry 1 % of the current or more; the largest carries 0.44 A at (153.20, 99.00) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 6215 nodes; on a 0.5 mm grid the drop is 10.82 mV (-2.7 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U7:9` | 0.482 |
| `U7:10` | 2.018 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:H11` | 0.234 |
| `U1:H13` | 0.441 |
| `U1:J8` | 0.026 |
| `U1:J10` | 0.095 |
| `U1:J12` | 0.178 |
| `U1:J14` | 0.358 |
| `U1:K9` | 0.032 |
| `U1:K11` | 0.099 |
| `U1:K13` | 0.141 |
| `U1:K15` | 0.278 |
| `U1:L8` | 0.013 |
| `U1:L10` | 0.048 |
| `U1:L12` | 0.090 |
| `U1:L14` | 0.132 |
| `U1:M9` | 0.023 |
| `U1:M11` | 0.056 |
| `U1:M13` | 0.093 |
| `U1:M15` | 0.138 |
| `U1:R8` | 0.002 |
| `U1:R15` | 0.011 |
| `U1:R16` | 0.005 |
| `U1:T8` | 0.001 |
| `U1:T16` | 0.003 |
| `U1:U7` | 0.000 |
| `U1:U8` | 0.000 |
| `U1:U16` | 0.002 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (153.20, 99.00) | 0.15 | 0.44 |
| (161.10, 101.85) | 0.15 | 0.36 |
| (152.40, 99.80) | 0.15 | 0.36 |
| (160.70, 97.26) | 0.15 | 0.28 |
| (151.60, 100.60) | 0.15 | 0.28 |

## 0.85 V to the FPGA

![0.85 V to the FPGA: current density and voltage drop in the copper of +0V85](rail2_0_85_V_to_the_FPGA.png)

*0.85 V to the FPGA: current density and voltage drop in the copper of +0V85*

|  |  |
|---|---|
| Net | `+0V85` |
| Current in at | `U8:10`, `U8:9` |
| Current out at | `U1:N9, U1:N10, U1:N12, U1:N14, U1:P9, U1:P10, U1:P11, U1:P12, U1:P13, U1:P14, U1:R10, U1:R11, U1:R13, U1:T10, U1:T13`, 0.5 A |
| Resistance | 25.712 mΩ |
| Drop | 12.86 mV |
| Heat in the copper | 6.4 mW |
| Peak current density | 119 A/mm² on In5.Cu near (150.8, 94.8) mm, averaged over 0.5 mm |
| Vias | 22 carry 1 % of the current or more; the largest carries 0.16 A at (149.20, 95.80) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 3905 nodes; on a 0.5 mm grid the drop is 12.89 mV (+0.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U8:9` | 0.085 |
| `U8:10` | 0.415 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:N9` | 0.161 |
| `U1:N10` | 0.073 |
| `U1:N12` | 0.020 |
| `U1:N14` | 0.007 |
| `U1:P9` | 0.062 |
| `U1:P10` | 0.045 |
| `U1:P11` | 0.025 |
| `U1:P12` | 0.016 |
| `U1:P13` | 0.011 |
| `U1:P14` | 0.008 |
| `U1:R10` | 0.023 |
| `U1:R11` | 0.019 |
| `U1:R13` | 0.009 |
| `U1:T10` | 0.017 |
| `U1:T13` | 0.004 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (149.20, 95.80) | 0.15 | 0.16 |
| (161.32, 92.86) | 0.15 | 0.11 |
| (160.62, 93.13) | 0.15 | 0.10 |
| (160.32, 92.83) | 0.15 | 0.10 |
| (160.82, 92.73) | 0.15 | 0.09 |

## 1.1 V to the memory

![1.1 V to the memory: current density and voltage drop in the copper of +1V1](rail3_1_1_V_to_the_memory.png)

*1.1 V to the memory: current density and voltage drop in the copper of +1V1*

|  |  |
|---|---|
| Net | `+1V1` |
| Current in at | `U10:10`, `U10:9` |
| Current out at | `U2:A4, U2:A9, U2:B3, U2:B5, U2:B8, U2:B10, U2:D1, U2:D5, U2:D8, U2:D12, U2:F3, U2:F5, U2:F8, U2:F10, U2:H1, U2:H5, U2:H8, U2:H12, U2:K1, U2:K3, U2:K10, U2:K12, U2:N1, U2:N3, U2:N10, U2:N12, U2:R1, U2:R5, U2:R8, U2:R12, U2:U3, U2:U5, U2:U8, U2:U10, U2:W1, U2:W5, U2:W8, U2:W12, U2:AA3, U2:AA5, U2:AA8, U2:AA10, U2:AB4, U2:AB9`, 0.8 A |
| Resistance | 26.592 mΩ |
| Drop | 21.27 mV |
| Heat in the copper | 17.0 mW |
| Peak current density | 68 A/mm² on In5.Cu near (172.8, 91.2) mm, averaged over 0.5 mm |
| Vias | 42 carry 1 % of the current or more; the largest carries 0.24 A at (140.10, 95.10) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 11457 nodes; on a 0.5 mm grid the drop is 20.75 mV (-2.5 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U10:9` | 0.199 |
| `U10:10` | 0.601 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U2:A4` | 0.000 |
| `U2:A9` | 0.000 |
| `U2:B3` | 0.000 |
| `U2:B5` | 0.000 |
| `U2:B8` | 0.000 |
| `U2:B10` | 0.000 |
| `U2:D1` | 0.000 |
| `U2:D5` | 0.000 |
| `U2:D8` | 0.001 |
| `U2:D12` | 0.000 |
| `U2:F3` | 0.000 |
| `U2:F5` | 0.002 |
| `U2:F8` | 0.001 |
| `U2:F10` | 0.001 |
| `U2:H1` | 0.013 |
| `U2:H5` | 0.005 |
| `U2:H8` | 0.002 |
| `U2:H12` | 0.000 |
| `U2:K1` | 0.032 |
| `U2:K3` | 0.011 |
| `U2:K10` | 0.002 |
| `U2:K12` | 0.001 |
| `U2:N1` | 0.053 |
| `U2:N3` | 0.016 |
| `U2:N10` | 0.002 |
| `U2:N12` | 0.001 |
| `U2:R1` | 0.062 |
| `U2:R5` | 0.012 |
| `U2:R8` | 0.005 |
| `U2:R12` | 0.001 |
| `U2:U3` | 0.051 |
| `U2:U5` | 0.008 |
| `U2:U8` | 0.007 |
| `U2:U10` | 0.001 |
| `U2:W1` | 0.239 |
| `U2:W5` | 0.011 |
| `U2:W8` | 0.010 |
| `U2:W12` | 0.001 |
| `U2:AA3` | 0.085 |
| `U2:AA5` | 0.033 |
| `U2:AA8` | 0.013 |
| `U2:AA10` | 0.002 |
| `U2:AB4` | 0.114 |
| `U2:AB9` | 0.003 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (140.10, 95.10) | 0.15 | 0.24 |
| (174.10, 91.25) | 0.15 | 0.14 |
| (145.20, 93.40) | 0.15 | 0.14 |
| (142.80, 94.20) | 0.15 | 0.13 |
| (174.60, 89.91) | 0.15 | 0.12 |

## 1.8 V to the FPGA

![1.8 V to the FPGA: current density and voltage drop in the copper of +1V8](rail4_1_8_V_to_the_FPGA.png)

*1.8 V to the FPGA: current density and voltage drop in the copper of +1V8*

|  |  |
|---|---|
| Net | `+1V8` |
| Current in at | `U9:10`, `U9:9` |
| Current out at | `U1:B4, U1:D1, U1:D7, U1:D9, U1:D11, U1:D13, U1:D15, U1:D17, U1:D19, U1:D21, U1:F4, U1:H1, U1:H9, U1:H14, U1:H21, U1:N8, U1:N15`, 0.5 A |
| Resistance | 25.273 mΩ |
| Drop | 12.64 mV |
| Heat in the copper | 6.3 mW |
| Peak current density | 82 A/mm² on In5.Cu near (162.2, 104.2) mm, averaged over 0.5 mm |
| Vias | 23 carry 1 % of the current or more; the largest carries 0.30 A at (167.40, 106.71) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 13080 nodes; on a 0.5 mm grid the drop is 12.51 mV (-1.0 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U9:9` | 0.022 |
| `U9:10` | 0.478 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:B4` | 0.000 |
| `U1:D1` | 0.000 |
| `U1:D7` | 0.003 |
| `U1:D9` | 0.007 |
| `U1:D11` | 0.013 |
| `U1:D13` | 0.033 |
| `U1:D15` | 0.075 |
| `U1:D17` | 0.112 |
| `U1:D19` | 0.131 |
| `U1:D21` | 0.093 |
| `U1:F4` | 0.000 |
| `U1:H1` | 0.000 |
| `U1:H9` | 0.001 |
| `U1:H14` | 0.000 |
| `U1:H21` | 0.032 |
| `U1:N8` | 0.000 |
| `U1:N15` | 0.000 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (167.40, 106.71) | 0.15 | 0.30 |
| (168.60, 106.71) | 0.15 | 0.30 |
| (156.40, 103.80) | 0.15 | 0.13 |
| (171.40, 104.00) | 0.15 | 0.12 |
| (156.40, 102.20) | 0.15 | 0.11 |

## Battery to the multiplexer

![Battery to the multiplexer: current density and voltage drop in the copper of VBAT](rail5_Battery_to_the_multiplexer.png)

*Battery to the multiplexer: current density and voltage drop in the copper of VBAT*

|  |  |
|---|---|
| Net | `VBAT` |
| Current in at | `J1:1`, `J1:2` |
| Current out at | `U13:7`, 2.2 A |
| Resistance | 4.569 mΩ |
| Drop | 10.05 mV |
| Heat in the copper | 22.1 mW |
| Peak current density | 302 A/mm² on In5.Cu near (179.8, 97.8) mm, averaged over 0.5 mm |
| Vias | 13 carry 1 % of the current or more; the largest carries 0.66 A at (177.95, 97.72) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 6595 nodes; on a 0.5 mm grid the drop is 9.26 mV (-7.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 1.393 |
| `J1:2` | 0.807 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (177.95, 97.72) | 0.15 | 0.66 |
| (177.75, 97.33) | 0.15 | 0.55 |
| (177.75, 98.12) | 0.15 | 0.51 |
| (177.95, 98.53) | 0.15 | 0.49 |
| (180.70, 98.42) | 0.15 | 0.44 |

- the drop moves 8 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## Input to the core converter

![Input to the core converter: current density and voltage drop in the copper of VIN_SYS](rail6_Input_to_the_core_converter.png)

*Input to the core converter: current density and voltage drop in the copper of VIN_SYS*

|  |  |
|---|---|
| Net | `VIN_SYS` |
| Current in at | `U13:1`, `U13:8` |
| Current out at | `U7:1, U7:2`, 0.5 A |
| Resistance | 14.150 mΩ |
| Drop | 7.08 mV |
| Heat in the copper | 3.5 mW |
| Peak current density | 60 A/mm² on In6.Cu near (169.2, 100.8) mm, averaged over 0.5 mm |
| Vias | 19 carry 1 % of the current or more; the largest carries 0.42 A at (171.68, 99.96) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 6246 nodes; on a 0.5 mm grid the drop is 7.12 mV (+0.7 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U13:1` | 0.444 |
| `U13:8` | 0.056 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U7:1` | 0.328 |
| `U7:2` | 0.172 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (171.68, 99.96) | 0.15 | 0.42 |
| (166.20, 100.55) | 0.15 | 0.15 |
| (166.20, 99.95) | 0.15 | 0.15 |
| (175.85, 99.97) | 0.15 | 0.15 |
| (176.35, 100.08) | 0.15 | 0.13 |

## 3.3 V to the thermal core's switch

![3.3 V to the thermal core's switch: current density and voltage drop in the copper of +3V3](rail7_3_3_V_to_the_thermal_core_s_switch.png)

*3.3 V to the thermal core's switch: current density and voltage drop in the copper of +3V3*

|  |  |
|---|---|
| Net | `+3V3` |
| Current in at | `U6:10`, `U6:9` |
| Current out at | `U17:1`, 1.03 A |
| Resistance | 15.741 mΩ |
| Drop | 16.21 mV |
| Heat in the copper | 16.7 mW |
| Peak current density | 72 A/mm² on In6.Cu near (169.2, 110.8) mm, averaged over 0.5 mm |
| Vias | 22 carry 1 % of the current or more; the largest carries 0.30 A at (161.76, 108.95) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 11935 nodes; on a 0.5 mm grid the drop is 15.70 mV (-3.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U6:9` | 0.246 |
| `U6:10` | 0.784 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (161.76, 108.95) | 0.15 | 0.30 |
| (161.46, 108.65) | 0.15 | 0.26 |
| (188.91, 98.80) | 0.15 | 0.25 |
| (161.16, 108.95) | 0.15 | 0.24 |
| (160.96, 108.55) | 0.15 | 0.23 |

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
| Resistance | 5.149 mΩ |
| Drop | 5.30 mV |
| Heat in the copper | 5.5 mW |
| Peak current density | 99 A/mm² on In6.Cu near (156.2, 107.8) mm, averaged over 0.5 mm |
| Vias | 8 carry 1 % of the current or more; the largest carries 0.67 A at (157.91, 107.80) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 934 nodes; on a 0.5 mm grid the drop is 5.48 mV (+3.4 %) |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J8:2` | 0.473 |
| `J8:3` | 0.046 |
| `J8:4` | 0.323 |
| `J8:5` | 0.033 |
| `J8:6` | 0.155 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (157.91, 107.80) | 0.15 | 0.67 |
| (155.40, 107.17) | 0.15 | 0.47 |
| (157.91, 108.40) | 0.15 | 0.46 |
| (154.80, 107.22) | 0.15 | 0.32 |
| (154.20, 107.17) | 0.15 | 0.15 |

## Ground from the thermal core's connector

![Ground from the thermal core's connector: current density and voltage drop in the copper of GND](rail10_Ground_from_the_thermal_core_s_connector.png)

*Ground from the thermal core's connector: current density and voltage drop in the copper of GND*

|  |  |
|---|---|
| Net | `GND` |
| Current in at | `J8:1`, `J8:10`, `J8:21`, `J8:31`, `J8:33`, `J8:39`, `J8:7` |
| Current out at | `U6:11`, 1.03 A |
| Resistance | 0.908 mΩ |
| Drop | 0.94 mV |
| Heat in the copper | 1.0 mW |
| Peak current density | 7 A/mm² on In1.Cu near (187.2, 106.2) mm, averaged over 0.5 mm |
| Vias | 117 carry 1 % of the current or more; the largest carries 0.19 A at (187.00, 106.50) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 180641 nodes; on a 0.5 mm grid the drop is 0.94 mV (+1.1 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J8:1` | 0.309 |
| `J8:7` | 0.114 |
| `J8:10` | 0.184 |
| `J8:21` | 0.102 |
| `J8:31` | 0.101 |
| `J8:33` | 0.051 |
| `J8:39` | 0.170 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (187.00, 106.50) | 0.15 | 0.19 |
| (187.00, 108.90) | 0.15 | 0.15 |
| (186.50, 107.42) | 0.15 | 0.14 |
| (187.00, 107.10) | 0.15 | 0.13 |
| (153.00, 107.17) | 0.15 | 0.13 |

## Battery to board F, both lights on

![Battery to board F, both lights on: current density and voltage drop in the copper of VBAT](rail11_Battery_to_board_F__both_lights_on.png)

*Battery to board F, both lights on: current density and voltage drop in the copper of VBAT*

|  |  |
|---|---|
| Net | `VBAT` |
| Current in at | `J1:1`, `J1:2` |
| Current out at | `J3:3, J3:4, J3:17, J3:18`, 0.8 A |
| Resistance | 99.617 mΩ |
| Drop | 79.69 mV |
| Heat in the copper | 63.8 mW |
| Peak current density | 206 A/mm² on In6.Cu near (133.8, 107.2) mm, averaged over 0.5 mm |
| Vias | 16 carry 1 % of the current or more; the largest carries 0.36 A at (177.80, 101.62) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 6595 nodes; on a 0.5 mm grid the drop is 76.64 mV (-3.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 0.488 |
| `J1:2` | 0.312 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J3:3` | 0.306 |
| `J3:4` | 0.320 |
| `J3:17` | 0.173 |
| `J3:18` | 0.000 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (177.80, 101.62) | 0.15 | 0.36 |
| (116.25, 100.55) | 0.15 | 0.34 |
| (116.25, 100.05) | 0.15 | 0.31 |
| (177.80, 101.03) | 0.15 | 0.23 |
| (178.40, 101.62) | 0.15 | 0.21 |

## 5.3 V to the switch of the left screen

![5.3 V to the switch of the left screen: current density and voltage drop in the copper of +5V3](rail12_5_3_V_to_the_switch_of_the_left_screen.png)

*5.3 V to the switch of the left screen: current density and voltage drop in the copper of +5V3*

|  |  |
|---|---|
| Net | `+5V3` |
| Current in at | `U11:10`, `U11:9` |
| Current out at | `U15:1`, 0.55 A |
| Resistance | 124.369 mΩ |
| Drop | 68.40 mV |
| Heat in the copper | 37.6 mW |
| Peak current density | 166 A/mm² on In5.Cu near (178.8, 101.8) mm, averaged over 0.5 mm |
| Vias | 14 carry 1 % of the current or more; the largest carries 0.55 A at (189.60, 100.30) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 7244 nodes; on a 0.5 mm grid the drop is 65.36 mV (-4.4 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U11:9` | 0.214 |
| `U11:10` | 0.336 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (189.60, 100.30) | 0.15 | 0.55 |
| (170.50, 103.32) | 0.15 | 0.38 |
| (113.55, 93.31) | 0.15 | 0.35 |
| (112.59, 92.30) | 0.15 | 0.22 |
| (170.24, 103.65) | 0.15 | 0.17 |

## 5.3 V to the left screen

![5.3 V to the left screen: current density and voltage drop in the copper of VPOD_L](rail13_5_3_V_to_the_left_screen.png)

*5.3 V to the left screen: current density and voltage drop in the copper of VPOD_L*

|  |  |
|---|---|
| Net | `VPOD_L` |
| Current in at | `U15:5`, `U15:6` |
| Current out at | `J4:26, J4:27, J4:28`, 0.55 A |
| Resistance | 5.891 mΩ |
| Drop | 3.24 mV |
| Heat in the copper | 1.8 mW |
| Peak current density | 66 A/mm² on In5.Cu near (115.2, 96.2) mm, averaged over 0.5 mm |
| Vias | 6 carry 1 % of the current or more; the largest carries 0.21 A at (116.00, 97.05) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1003 nodes; on a 0.5 mm grid the drop is 2.96 mV (-8.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U15:5` | 0.182 |
| `U15:6` | 0.368 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J4:26` | 0.168 |
| `J4:27` | 0.176 |
| `J4:28` | 0.206 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (116.00, 97.05) | 0.15 | 0.21 |
| (113.55, 94.79) | 0.15 | 0.20 |
| (112.90, 94.79) | 0.15 | 0.18 |
| (116.40, 97.05) | 0.15 | 0.18 |
| (114.18, 94.20) | 0.15 | 0.17 |

- the drop moves 9 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## 5.3 V to the right screen

![5.3 V to the right screen: current density and voltage drop in the copper of VPOD_R](rail14_5_3_V_to_the_right_screen.png)

*5.3 V to the right screen: current density and voltage drop in the copper of VPOD_R*

|  |  |
|---|---|
| Net | `VPOD_R` |
| Current in at | `U16:5`, `U16:6` |
| Current out at | `J5:26, J5:27, J5:28`, 0.55 A |
| Resistance | 10.581 mΩ |
| Drop | 5.82 mV |
| Heat in the copper | 3.2 mW |
| Peak current density | 47 A/mm² on B.Cu near (164.8, 97.8) mm, averaged over 0.5 mm |
| Vias | 5 carry 1 % of the current or more; the largest carries 0.32 A at (167.96, 103.65) mm |
| Copper taken at | 60 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 788 nodes; on a 0.5 mm grid the drop is 5.79 mV (-0.5 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U16:5` | 0.227 |
| `U16:6` | 0.323 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J5:26` | 0.244 |
| `J5:27` | 0.000 |
| `J5:28` | 0.306 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (167.96, 103.65) | 0.15 | 0.32 |
| (164.60, 98.05) | 0.15 | 0.24 |
| (167.96, 104.30) | 0.15 | 0.23 |
| (163.70, 97.05) | 0.15 | 0.20 |
| (163.35, 96.85) | 0.15 | 0.11 |

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `b43b932c499e6ad36c70a2535b677a7434f112b863601b85a3309d4d6809ee1e` |
| Board commit | `be943231b4faf62913240e1826bc97f659f95318`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `57468cdb215c95ef…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all main-board.kicad_pcb` |
| Run at | 2027-01-01 01:18:44 UTC |

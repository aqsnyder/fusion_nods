# DC rails: main-board

**✓ All 11 rails are within their limits**

DC drop in the copper: each rail's net is solved as it is drawn in the board file, with its tracks, pours and vias, for the current the sidecar file gives it. Connectors, wires and the parts themselves come on top.

| Rail | Net | I (A) | R (mΩ) | Drop (mV) | Loss (mW) | Peak (A/mm²) | Largest via (A) | Result |
|---|---|---|---|---|---|---|---|---|
| 0.95 V core to the FPGA | `+0V95` | 2.5 | 5.00 | 12.5 | 31 | 147 | 0.45 | ok |
| 0.85 V to the FPGA | `+0V85` | 0.5 | 35.65 | 17.8 | 9 | 139 | 0.18 | ok |
| 1.1 V to the memory | `+1V1` | 0.8 | 31.59 | 25.3 | 20 | 112 | 0.80 | ok |
| 1.8 V to the FPGA | `+1V8` | 0.5 | 22.59 | 11.3 | 6 | 81 | 0.50 | ok |
| Battery to the multiplexer | `VBAT` | 2.2 | 6.16 | 13.6 | 30 | 494 | 0.69 | ok |
| Input to the core converter | `VIN_SYS` | 0.5 | 14.45 | 7.2 | 4 | 101 | 0.33 | ok |
| 3.3 V to the thermal core | `3V3_CORE_SW` | 0.5 | 7.92 | 4.0 | 2 | 85 | – | ok |
| Battery to board F, both lights on | `VBAT` | 0.8 | 73.99 | 59.2 | 47 | 168 | 0.36 | ok |
| 5.3 V to the switch of the left screen | `+5V3` | 0.55 | 115.08 | 63.3 | 35 | 142 | 0.55 | ok |
| 5.3 V to the left screen | `VPOD_L` | 0.55 | 8.28 | 4.6 | 3 | 92 | 0.29 | ok |
| 5.3 V to the right screen | `VPOD_R` | 0.55 | 15.26 | 8.4 | 5 | 78 | 0.38 | ok |

Since the record of 2026-12-22 17:04 UTC (the board file has changed since):

- Input to the core converter: drop 7.2 mV, was 6.8 (+7 %)

## 0.95 V core to the FPGA

![0.95 V core to the FPGA: current density and voltage drop in the copper of +0V95](rail1_0_95_V_core_to_the_FPGA.png)

*0.95 V core to the FPGA: current density and voltage drop in the copper of +0V95*

|  |  |
|---|---|
| Net | `+0V95` |
| Current in at | `U7:10`, `U7:9` |
| Current out at | `U1:H11, U1:H13, U1:J8, U1:J10, U1:J12, U1:J14, U1:K9, U1:K11, U1:K13, U1:K15, U1:L8, U1:L10, U1:L12, U1:L14, U1:M9, U1:M11, U1:M13, U1:M15, U1:R8, U1:R15, U1:R16, U1:T8, U1:T16, U1:U7, U1:U8, U1:U16`, 2.5 A |
| Resistance | 4.997 mΩ |
| Drop | 12.49 mV |
| Heat in the copper | 31.2 mW |
| Peak current density | 147 A/mm² on In6.Cu near (153.8, 99.2) mm, averaged over 0.5 mm |
| Vias | 34 carry 1 % of the current or more; the largest carries 0.45 A at (152.40, 99.80) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 6257 nodes; on a 0.5 mm grid the drop is 12.32 mV (-1.4 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U7:9` | 0.468 |
| `U7:10` | 2.032 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:H11` | 0.100 |
| `U1:H13` | 0.450 |
| `U1:J8` | 0.005 |
| `U1:J10` | 0.038 |
| `U1:J12` | 0.168 |
| `U1:J14` | 0.339 |
| `U1:K9` | 0.019 |
| `U1:K11` | 0.065 |
| `U1:K13` | 0.166 |
| `U1:K15` | 0.350 |
| `U1:L8` | 0.014 |
| `U1:L10` | 0.037 |
| `U1:L12` | 0.083 |
| `U1:L14` | 0.191 |
| `U1:M9` | 0.023 |
| `U1:M11` | 0.047 |
| `U1:M13` | 0.054 |
| `U1:M15` | 0.189 |
| `U1:R8` | 0.001 |
| `U1:R15` | 0.052 |
| `U1:R16` | 0.055 |
| `U1:T8` | 0.001 |
| `U1:T16` | 0.030 |
| `U1:U7` | 0.001 |
| `U1:U8` | 0.000 |
| `U1:U16` | 0.023 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (152.40, 99.80) | 0.15 | 0.45 |
| (153.20, 99.00) | 0.15 | 0.45 |
| (161.10, 101.85) | 0.15 | 0.38 |
| (151.60, 100.60) | 0.15 | 0.35 |
| (161.10, 101.25) | 0.15 | 0.26 |

## 0.85 V to the FPGA

![0.85 V to the FPGA: current density and voltage drop in the copper of +0V85](rail2_0_85_V_to_the_FPGA.png)

*0.85 V to the FPGA: current density and voltage drop in the copper of +0V85*

|  |  |
|---|---|
| Net | `+0V85` |
| Current in at | `U8:10`, `U8:9` |
| Current out at | `U1:N9, U1:N10, U1:N12, U1:N14, U1:P9, U1:P10, U1:P11, U1:P12, U1:P13, U1:P14, U1:R10, U1:R11, U1:R13, U1:T10, U1:T13`, 0.5 A |
| Resistance | 35.647 mΩ |
| Drop | 17.82 mV |
| Heat in the copper | 8.9 mW |
| Peak current density | 139 A/mm² on In6.Cu near (156.2, 94.8) mm, averaged over 0.5 mm |
| Vias | 20 carry 1 % of the current or more; the largest carries 0.18 A at (148.40, 95.80) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 3160 nodes; on a 0.5 mm grid the drop is 16.86 mV (-5.4 %) |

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
| `U1:P9` | 0.143 |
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
| Resistance | 31.592 mΩ |
| Drop | 25.27 mV |
| Heat in the copper | 20.2 mW |
| Peak current density | 112 A/mm² on In6.Cu near (144.8, 92.8) mm, averaged over 0.5 mm |
| Vias | 29 carry 1 % of the current or more; the largest carries 0.80 A at (145.20, 93.40) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 10480 nodes; on a 0.5 mm grid the drop is 24.29 mV (-3.9 %) |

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
| `U2:H1` | 0.017 |
| `U2:H5` | 0.008 |
| `U2:H8` | 0.003 |
| `U2:H12` | 0.000 |
| `U2:K1` | 0.085 |
| `U2:K3` | 0.021 |
| `U2:K10` | 0.002 |
| `U2:K12` | 0.001 |
| `U2:N1` | 0.101 |
| `U2:N3` | 0.031 |
| `U2:N10` | 0.002 |
| `U2:N12` | 0.001 |
| `U2:R1` | 0.118 |
| `U2:R5` | 0.018 |
| `U2:R8` | 0.004 |
| `U2:R12` | 0.000 |
| `U2:U3` | 0.061 |
| `U2:U5` | 0.004 |
| `U2:U8` | 0.003 |
| `U2:U10` | 0.001 |
| `U2:W1` | 0.221 |
| `U2:W5` | 0.004 |
| `U2:W8` | 0.001 |
| `U2:W12` | 0.000 |
| `U2:AA3` | 0.045 |
| `U2:AA5` | 0.004 |
| `U2:AA8` | 0.001 |
| `U2:AA10` | 0.000 |
| `U2:AB4` | 0.026 |
| `U2:AB9` | 0.000 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (145.20, 93.40) | 0.15 | 0.80 |
| (140.10, 95.10) | 0.15 | 0.22 |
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
| Resistance | 22.595 mΩ |
| Drop | 11.30 mV |
| Heat in the copper | 5.7 mW |
| Peak current density | 81 A/mm² on In6.Cu near (162.2, 104.2) mm, averaged over 0.5 mm |
| Vias | 21 carry 1 % of the current or more; the largest carries 0.50 A at (168.60, 106.71) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 13415 nodes; on a 0.5 mm grid the drop is 11.08 mV (-2.0 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U9:9` | 0.023 |
| `U9:10` | 0.477 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U1:B4` | 0.000 |
| `U1:D1` | 0.000 |
| `U1:D7` | 0.000 |
| `U1:D9` | 0.001 |
| `U1:D11` | 0.004 |
| `U1:D13` | 0.020 |
| `U1:D15` | 0.074 |
| `U1:D17` | 0.126 |
| `U1:D19` | 0.133 |
| `U1:D21` | 0.111 |
| `U1:F4` | 0.000 |
| `U1:H1` | 0.000 |
| `U1:H9` | 0.000 |
| `U1:H14` | 0.000 |
| `U1:H21` | 0.030 |
| `U1:N8` | 0.000 |
| `U1:N15` | 0.000 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (168.60, 106.71) | 0.15 | 0.50 |
| (167.40, 106.71) | 0.15 | 0.50 |
| (160.40, 103.84) | 0.15 | 0.50 |
| (171.20, 104.05) | 0.15 | 0.17 |
| (171.20, 103.45) | 0.15 | 0.14 |

## Battery to the multiplexer

![Battery to the multiplexer: current density and voltage drop in the copper of VBAT](rail5_Battery_to_the_multiplexer.png)

*Battery to the multiplexer: current density and voltage drop in the copper of VBAT*

|  |  |
|---|---|
| Net | `VBAT` |
| Current in at | `J1:1`, `J1:2` |
| Current out at | `U13:7`, 2.2 A |
| Resistance | 6.161 mΩ |
| Drop | 13.55 mV |
| Heat in the copper | 29.8 mW |
| Peak current density | 494 A/mm² on In5.Cu near (179.8, 97.8) mm, averaged over 0.5 mm |
| Vias | 13 carry 1 % of the current or more; the largest carries 0.69 A at (177.95, 97.72) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 8998 nodes; on a 0.5 mm grid the drop is 12.36 mV (-8.8 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 1.385 |
| `J1:2` | 0.815 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (177.95, 97.72) | 0.15 | 0.69 |
| (177.75, 97.33) | 0.15 | 0.54 |
| (177.75, 98.12) | 0.15 | 0.50 |
| (180.70, 98.42) | 0.15 | 0.49 |
| (177.95, 98.53) | 0.15 | 0.48 |

- the drop moves 9 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## Input to the core converter

![Input to the core converter: current density and voltage drop in the copper of VIN_SYS](rail6_Input_to_the_core_converter.png)

*Input to the core converter: current density and voltage drop in the copper of VIN_SYS*

|  |  |
|---|---|
| Net | `VIN_SYS` |
| Current in at | `U13:1`, `U13:8` |
| Current out at | `U7:1, U7:2`, 0.5 A |
| Resistance | 14.450 mΩ |
| Drop | 7.22 mV |
| Heat in the copper | 3.6 mW |
| Peak current density | 101 A/mm² on In6.Cu near (171.2, 100.2) mm, averaged over 0.5 mm |
| Vias | 19 carry 1 % of the current or more; the largest carries 0.33 A at (171.68, 99.96) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 7154 nodes; on a 0.5 mm grid the drop is 7.24 mV (+0.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U13:1` | 0.427 |
| `U13:8` | 0.073 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `U7:1` | 0.335 |
| `U7:2` | 0.165 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (171.68, 99.96) | 0.15 | 0.33 |
| (175.85, 99.97) | 0.15 | 0.27 |
| (176.35, 100.08) | 0.15 | 0.23 |
| (166.20, 99.95) | 0.15 | 0.22 |
| (172.45, 101.50) | 0.15 | 0.21 |

## 3.3 V to the thermal core

![3.3 V to the thermal core: current density and voltage drop in the copper of 3V3_CORE_SW](rail7_3_3_V_to_the_thermal_core.png)

*3.3 V to the thermal core: current density and voltage drop in the copper of 3V3_CORE_SW*

|  |  |
|---|---|
| Net | `3V3_CORE_SW` |
| Current in at | `U17:5`, `U17:6` |
| Current out at | `FB1:1`, 0.5 A |
| Resistance | 7.920 mΩ |
| Drop | 3.96 mV |
| Heat in the copper | 2.0 mW |
| Peak current density | 85 A/mm² on F.Cu near (162.8, 108.2) mm, averaged over 0.5 mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 114 nodes; on a 0.5 mm grid the drop is 4.12 mV (+3.9 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U17:5` | 0.001 |
| `U17:6` | 0.499 |

## Battery to board F, both lights on

![Battery to board F, both lights on: current density and voltage drop in the copper of VBAT](rail8_Battery_to_board_F__both_lights_on.png)

*Battery to board F, both lights on: current density and voltage drop in the copper of VBAT*

|  |  |
|---|---|
| Net | `VBAT` |
| Current in at | `J1:1`, `J1:2` |
| Current out at | `J3:3, J3:4, J3:17, J3:18`, 0.8 A |
| Resistance | 73.994 mΩ |
| Drop | 59.20 mV |
| Heat in the copper | 47.4 mW |
| Peak current density | 168 A/mm² on In6.Cu near (149.2, 104.2) mm, averaged over 0.5 mm |
| Vias | 15 carry 1 % of the current or more; the largest carries 0.36 A at (177.80, 101.62) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 8998 nodes; on a 0.5 mm grid the drop is 57.74 mV (-2.5 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `J1:1` | 0.500 |
| `J1:2` | 0.300 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J3:3` | 0.319 |
| `J3:4` | 0.330 |
| `J3:17` | 0.151 |
| `J3:18` | 0.000 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (177.80, 101.62) | 0.15 | 0.36 |
| (116.25, 100.55) | 0.15 | 0.35 |
| (116.25, 100.05) | 0.15 | 0.32 |
| (178.40, 101.62) | 0.15 | 0.23 |
| (177.80, 101.03) | 0.15 | 0.21 |

## 5.3 V to the switch of the left screen

![5.3 V to the switch of the left screen: current density and voltage drop in the copper of +5V3](rail9_5_3_V_to_the_switch_of_the_left_screen.png)

*5.3 V to the switch of the left screen: current density and voltage drop in the copper of +5V3*

|  |  |
|---|---|
| Net | `+5V3` |
| Current in at | `U11:10`, `U11:9` |
| Current out at | `U15:1`, 0.55 A |
| Resistance | 115.081 mΩ |
| Drop | 63.29 mV |
| Heat in the copper | 34.8 mW |
| Peak current density | 142 A/mm² on In5.Cu near (178.8, 101.8) mm, averaged over 0.5 mm |
| Vias | 9 carry 1 % of the current or more; the largest carries 0.55 A at (113.60, 93.06) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 5292 nodes; on a 0.5 mm grid the drop is 61.74 mV (-2.4 %) |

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

![5.3 V to the left screen: current density and voltage drop in the copper of VPOD_L](rail10_5_3_V_to_the_left_screen.png)

*5.3 V to the left screen: current density and voltage drop in the copper of VPOD_L*

|  |  |
|---|---|
| Net | `VPOD_L` |
| Current in at | `U15:5`, `U15:6` |
| Current out at | `J4:27, J4:28`, 0.55 A |
| Resistance | 8.283 mΩ |
| Drop | 4.55 mV |
| Heat in the copper | 2.5 mW |
| Peak current density | 92 A/mm² on In5.Cu near (116.2, 95.2) mm, averaged over 0.5 mm |
| Vias | 5 carry 1 % of the current or more; the largest carries 0.29 A at (116.00, 97.05) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 1172 nodes; on a 0.5 mm grid the drop is 4.44 mV (-2.5 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U15:5` | 0.296 |
| `U15:6` | 0.254 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J4:27` | 0.263 |
| `J4:28` | 0.287 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (116.00, 97.05) | 0.15 | 0.29 |
| (116.40, 97.05) | 0.15 | 0.26 |
| (113.55, 94.74) | 0.15 | 0.22 |
| (112.90, 94.74) | 0.15 | 0.18 |
| (113.00, 93.88) | 0.15 | 0.15 |

## 5.3 V to the right screen

![5.3 V to the right screen: current density and voltage drop in the copper of VPOD_R](rail11_5_3_V_to_the_right_screen.png)

*5.3 V to the right screen: current density and voltage drop in the copper of VPOD_R*

|  |  |
|---|---|
| Net | `VPOD_R` |
| Current in at | `U16:5`, `U16:6` |
| Current out at | `J5:27, J5:28`, 0.55 A |
| Resistance | 15.263 mΩ |
| Drop | 8.39 mV |
| Heat in the copper | 4.6 mW |
| Peak current density | 78 A/mm² on In6.Cu near (166.8, 101.2) mm, averaged over 0.5 mm |
| Vias | 4 carry 1 % of the current or more; the largest carries 0.38 A at (167.96, 103.65) mm |
| Copper taken at | 25 °C; plated holes with a 20 µm wall |
| Grid | 0.25 mm, 760 nodes; on a 0.5 mm grid the drop is 7.96 mV (-5.2 %) |

| How the current divides between the pads it enters at | A |
|---|---|
| `U16:5` | 0.174 |
| `U16:6` | 0.376 |

| How the current divides between the pads it leaves at | A |
|---|---|
| `J5:27` | 0.000 |
| `J5:28` | 0.550 |

| Via or plated hole at (mm) | Hole (mm) | Current (A) |
|---|---|---|
| (167.96, 103.65) | 0.15 | 0.38 |
| (163.70, 97.05) | 0.15 | 0.37 |
| (163.35, 96.85) | 0.15 | 0.18 |
| (167.96, 104.30) | 0.15 | 0.17 |

- the drop moves 5 % between a 0.5 mm and a 0.25 mm grid: the copper has detail that grid does not settle. Set mesh = 0.125 for this rail

## Where this came from

|  |  |
|---|---|
| Board file | `main-board.kicad_pcb` |
| Board checksum (SHA-256) | `95d1ed9ee07bfe172824bc684968a561a7da7fa76cf6714c8f8ba220e2750409` |
| Board commit | `50c9d546f5b72863b637eddef29878f06f42a624`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `main-board.physics.toml` (SHA-256 `4d01d38feb216537…`) |
| Tool | kicad-physics 0.2.0 |
| Solver | built in: the copper as a resistor network, solved directly (SciPy) |
| Command | `kicad-physics all hw/main-board/main-board.kicad_pcb` |
| Run at | 2026-12-22 22:39:12 UTC |

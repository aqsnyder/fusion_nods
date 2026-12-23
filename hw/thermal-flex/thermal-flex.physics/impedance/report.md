# Impedance: thermal-flex

**✓ All 2 lines are solved, and the 1 with a target are on it**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| USB pair (pair) | 90 | 90.6 | +0.7 | 37.5 | 4.7 | 5.0 | ok |
| Pixel clock | – | 47.2 | – | 36.8 | – | – | no target |

No line has moved since the record of 2026-12-22 13:54 UTC (the board file has changed since).

## USB pair

![USB pair: where it runs, and the cross-section most of it has](line1_USB_pair.png)

*USB pair: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `USB_D_P`, `USB_D_N` |
| Target | 90 Ω differential, within 10 % |
| Off target | 4.7 mm of 37.5 mm; 5.0 mm are allowed |
| Delay | 168 ps along the tracks |
| Length of each track | `USB_D_P` 37.52 mm, `USB_D_N` 37.57 mm: 0.04 mm apart, 0.2 ps |
| Vias | 4, not in the numbers; nor are 2.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.2 | – | 25.8 | 90.6 | +0.7 |
| 2 | B.Cu | none | 0.1 | 0.18 | 0.125 | 3.5 | no plane | – |
| 3 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.1 | – | 1.8 | 83.9 | -6.8 |
| 4 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.3 | – | 0.9 | 92.5 | +2.8 |
| 5 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | 0.15 | – | 0.6 | 88.5 | -1.7 |
|  | 10 shorter |  |  |  |  | 2.2 | 85 to 93 | 1.2 mm of them ✗ |

4.7 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## Pixel clock

![Pixel clock: where it runs, and the cross-section most of it has](line2_Pixel_clock.png)

*Pixel clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CMOS_PCLK` |
| Length | 36.8 mm |
| Delay | 172 ps along the tracks |
| Vias | 2, not in the numbers; nor are 2.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Pour beside it (mm) | Length (mm) | Ω |
|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.05 mm below | 0.1 | – | 30.2 | 47.2 |
| 2 | B.Cu | none | 0.1 | 0.125 | 3.3 | no plane |
| 3 | B.Cu | none | 0.1 | 0.125 and 0.925 | 0.7 | no plane |
|  | 1 shorter |  |  |  | 0.5 | no plane |

4.5 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `e4db77fc22f91ad718cbe19b9f2f7fd46c9feb6182ad1c4daa56441dcf1ce2f2` |
| Board commit | `bcab241ebb16deeb955ce63b41c47a6f5fa021a4`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `96727b7c49a721c0…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics all thermal-flex.kicad_pcb` |
| Run at | 2026-12-23 09:40:24 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

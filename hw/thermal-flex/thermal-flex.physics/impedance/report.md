# Impedance: thermal-flex

**✓ All 2 lines are solved, and the 1 with a target are on it**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| USB pair (pair) | 90 | 91.5 | +1.6 | 37.5 | 5.1 | 5.5 | ok |
| Pixel clock | – | 53.4 | – | 36.8 | – | – | no target |

Since the record of 2026-12-25 20:51 UTC (same board file):

- USB pair: now ok, was over

## USB pair

![USB pair: where it runs, and the cross-section most of it has](line1_USB_pair.png)

*USB pair: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `USB_D_P`, `USB_D_N` |
| Target | 90 Ω differential, within 10 % |
| Off target | 5.1 mm of 37.5 mm; 5.5 mm are allowed |
| Delay | 171 ps along the tracks |
| Length of each track | `USB_D_P` 37.52 mm, `USB_D_N` 37.57 mm: 0.04 mm apart, 0.2 ps |
| Vias | 4, not in the numbers; nor are 2.8 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.12 | 0.18 | – | 25.7 | 91.5 | +1.6 |
| 2 | B.Cu | none | 0.12 | 0.16 | 0.125 | 3.5 | no plane | – |
| 3 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.1 | – | 2.0 | 91.0 | +1.1 |
| 4 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.12 | 0.28 | – | 0.8 | 94.6 | +5.2 |
| 5 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | 0.15 | – | 0.6 | 97.5 | +8.3 |
|  | 13 shorter |  |  |  |  | 2.1 | 92 to 104 | 1.6 mm of them ✗ |

4.7 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## Pixel clock

![Pixel clock: where it runs, and the cross-section most of it has](line2_Pixel_clock.png)

*Pixel clock: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CMOS_PCLK` |
| Length | 36.8 mm |
| Delay | 175 ps along the tracks |
| Vias | 2, not in the numbers; nor are 2.1 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Pour beside it (mm) | Length (mm) | Ω |
|---|---|---|---|---|---|---|
| 1 | F.Cu | B.Cu (`GND`) 0.065 mm below | 0.1 | – | 30.2 | 53.4 |
| 2 | B.Cu | none | 0.1 | 0.125 | 3.3 | no plane |
| 3 | B.Cu | none | 0.1 | 0.125 and 0.925 | 0.7 | no plane |
|  | 1 shorter |  |  |  | 0.5 | no plane |

4.5 mm of it has no plane under or over it on any layer, away from its own vias and pads. A track like that has no impedance to speak of; the return-path screen shows where its return current goes.

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-flex.kicad_pcb` |
| Board checksum (SHA-256) | `bf08ac805e6e00170f99fba1dcd7a0750d1bce4bc9e4326fe95f80aca67e0c27` |
| Board commit | `3b6f728d47ad90d2532965163f68b00707572866`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-flex.physics.toml` (SHA-256 `dcde88d508273e72…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance thermal-flex.kicad_pcb` |
| Run at | 2026-12-25 20:52:41 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

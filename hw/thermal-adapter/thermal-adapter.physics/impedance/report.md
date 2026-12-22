# Impedance: thermal-adapter

**✓ All 4 lines are solved, and the 2 with a target are on it**

Each line's tracks were walked as routed, a quarter of a millimetre at a time, and every cross-section found on the way was solved as a field problem: the track's width and thickness, the nearest plane under and over it through the board's own stack-up, a pour beside it on its own layer, the solder mask, and for a pair the gap to its other track. Vias, pads and bends are not in it, and the permittivities are the ones the stack-up gives.

| Line | Target (Ω) | Routed at (Ω) | Off by (%) | Length (mm) | Off target (mm) | Allowed (mm) | Result |
|---|---|---|---|---|---|---|---|
| USB: connector to the protection (pair) | 90 | 127.1 | +41.2 | 4.6 | 4.6 | 5.0 | ok |
| USB: protection to the core (pair) | 90 | 90.1 | +0.1 | 29.7 | 3.7 | 4.0 | ok |
| Pixel clock, core side | – | 71.3 | – | 8.0 | – | – | no target |
| Pixel clock, host side | – | 71.3 | – | 13.3 | – | – | no target |

- the stack-up gives the solder mask's thickness and not its permittivity: 3.3 was taken

No line has moved since the record of 2026-12-22 13:27 UTC (the board file has changed since).

## USB: connector to the protection

![USB: connector to the protection: where it runs, and the cross-section most of it has](line1_USB__connector_to_the_protection.png)

*USB: connector to the protection: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `/Power/USBC_D_P`, `/Power/USBC_D_N` |
| Target | 90 Ω differential, within 10 % |
| Off target | 4.6 mm of 4.6 mm; 5.0 mm are allowed |
| Delay | 27 ps along the tracks |
| Length of each track | `/Power/USBC_D_P` 4.79 mm, `/Power/USBC_D_N` 4.40 mm: 0.39 mm apart, 2.3 ps |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.2 | apart | – | 1.1 | 127.1 | +41.2 ✗ |
| 2 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.2 | 0.3 | – | 0.7 | 112.0 | +24.5 ✗ |
| 3 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.2 | 0.55 | – | 0.3 | 120.6 | +34.0 ✗ |
|  | 16 shorter |  |  |  |  | 2.5 | 113 to 125 | 2.5 mm of them ✗ |

## USB: protection to the core

![USB: protection to the core: where it runs, and the cross-section most of it has](line2_USB__protection_to_the_core.png)

*USB: protection to the core: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `USB_D_P`, `USB_D_N` |
| Target | 90 Ω differential, within 10 % |
| Off target | 3.7 mm of 29.7 mm; 4.0 mm are allowed |
| Delay | 166 ps along the tracks |
| Length of each track | `USB_D_P` 30.61 mm, `USB_D_N` 28.74 mm: 1.87 mm apart, 10.8 ps |
| Vias | 2, not in the numbers; nor are 0.9 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Gap (mm) | Pour beside it (mm) | Length (mm) | Ω differential | Off target (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.28 | 0.2 | – | 22.0 | 90.1 | +0.1 |
| 2 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.28 | 0.21 | – | 1.3 | 91.0 | +1.1 |
| 3 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.28 | 0.2 | 0.5 | 1.3 | 89.9 | -0.1 |
| 4 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.15 | 0.25 | – | 1.0 | 120.9 | +34.4 ✗ |
| 5 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.28 | apart | – | 0.9 | 108.8 | +20.9 ✗ |
|  | 18 shorter |  |  |  |  | 2.2 | 90 to 124 | 1.8 mm of them ✗ |

## Pixel clock, core side

![Pixel clock, core side: where it runs, and the cross-section most of it has](line3_Pixel_clock__core_side.png)

*Pixel clock, core side: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `CMOS_PCLK` |
| Length | 8.0 mm |
| Delay | 48 ps along the tracks |

| # | Layer | Its plane | Width (mm) | Pour beside it (mm) | Length (mm) | Ω |
|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.15 | – | 5.1 | 71.3 |
| 2 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.15 | 0.5 on one side | 2.1 | 71.0 |
| 3 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.15 | 0.625 on one side | 0.5 | 71.1 |
|  | 1 shorter |  |  |  | 0.2 | 71 to 71 |

## Pixel clock, host side

![Pixel clock, host side: where it runs, and the cross-section most of it has](line4_Pixel_clock__host_side.png)

*Pixel clock, host side: where it runs, and the cross-section most of it has*

|  |  |
|---|---|
| Nets | `HOST_PCLK` |
| Length | 13.3 mm |
| Delay | 72 ps along the tracks |
| Vias | 1, not in the numbers; nor are 1.3 mm of track that end in the clearance the planes leave round the line's own vias and drilled pads |

| # | Layer | Its plane | Width (mm) | Pour beside it (mm) | Length (mm) | Ω |
|---|---|---|---|---|---|---|
| 1 | F.Cu | In1.Cu (`GND`) 0.2 mm below | 0.15 | – | 10.6 | 71.3 |
| 2 | B.Cu | In2.Cu (`GND`) 0.2 mm above | 0.15 | – | 1.4 | 71.3 |

## Where this came from

|  |  |
|---|---|
| Board file | `thermal-adapter.kicad_pcb` |
| Board checksum (SHA-256) | `25aa960e99c1de9457b13944d3d1c47c011392e40c13323d1cb3e97435642b1b` |
| Board commit | `f8e07bdc6eec52fa72d931ff86b1bbf83bf552b7`, plus uncommitted changes to the board file |
| Board format | 20260206 (KiCad 10.0) |
| Sidecar file | `thermal-adapter.physics.toml` (SHA-256 `5ad07e2a00ff4ae4…`) |
| Tool | kicad-physics 0.2.0 |
| Command | `kicad-physics impedance thermal-adapter.kicad_pcb` |
| Run at | 2026-12-22 13:54:17 UTC |
| Solver | kicad-physics 2D field solver (finite differences on three grids, carried to the limit) |

## Reader notes

- not read: 2 copper shapes drawn inside footprints

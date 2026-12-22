---
title: Electronics and boards
nav_order: 8
---

# Electronics and boards

Six boards, from section 11 of the [study](01-architecture-study.md). Each is a KiCad 10 project under
[`hw/`](https://github.com/aqsnyder/fusion_nods/tree/main/hw), started from kicad-project-template.

## The boards

| Board | Folder | Qty | Contents | Stack and notes | State |
|---|---|---|---|---|---|
| A. Main | `hw/main-board/` | 1 | Ti180, LPDDR4, configuration flash, MCU, IMU, point-of-load regulators, connectors | 8 layer, 0.65-0.8 mm BGA, controlled impedance, 64 x 42 mm with two ears to 80 mm wide | Phase 3. The development kit stands in |
| B. Low-light sensor | `hw/sensor-board/` | 2 | Custom IMX585 carrier with LDOs and oscillator | 6 layer, 100 ohm pairs, 27 x 27 mm, stacks on D at 4.0 mm (D-25) | Later. A purchased module stands in |
| C. Thermal adapter | `hw/thermal-adapter/` | 1 | Boson 80-pin mating connector, 1.8 V levels and series termination, clean 3.3 V, sync, UART | 4 layer, 51.5 x 46 mm for the bench. The head unit needs a smaller final form, 21 x 20 mm behind the upper half of the core. The only board that changes if the core changes | **Revision 0.1 drawn and laid out, in review.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md) |
| D. Display | `hw/display-board/` | 2 | OLED FPC connector, 10 V boost and sequencing, LVDS input | 4 layer rigid-flex, or rigid with FFC, 27 x 27 mm | Phase 1 or 3 |
| E. Battery pack | `hw/battery-board/` | 1 | 2S protection, fuel gauge, USB-C charge, output connector | 4 layer, 56 x 15 mm | Phase 3 |
| F. UI | `hw/ui-board/` | 1 | Three buttons, two 0.9 A constant-current LED drivers (flood and spot) | 4 layer, 0.8 mm, 52 x 7.8 mm for now | **Schematic drawn, trial placement, not routed:** waits for the final outline. [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/ui-board/README.md) |

The sizes are those of the boards in the [mechanical model](mechanical.md). Outline, screw and dowel holes, height limits and connector positions per
board are in [`mechanical/ecad/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/ecad), ready for a
first placement in KiCad.

## What joins them

| Link | Signals | Medium |
|---|---|---|
| B to D (x2) | MIPI CSI-2, 4 lanes plus clock; I2C; sync; sensor rails or raw supply | Board stack, 60-way Hirose DF40 at 4.0 mm (D-25) |
| C to A | 16-bit parallel video with clock and valids at 1.8 V; UART; sync; supply | Prototype: board-to-board, Samtec QTE-020 on board C onto QSE1 of the kit's FMC-to-QSE card (D-22). Final unit: chosen with board A |
| A to D (x2) | LVDS, dual port: 8 data and 2 clock pairs; SPI; enables for sequencing; supply; and board B's signals passed through | One cable per eye, about 60 ways, that takes the 7 mm the pod moves. A flat flex across the slide does not (Q-31) |
| E to A | 2S Li-ion, 6.0-8.4 V; gauge bus | Cable from the rear of the helmet |
| F to A | Three buttons; arm, two strobes, two levels; LED temperature; 2S battery and 3.3 V | 20-way 0.5 mm flat cable, Hirose FH12 (D-40, proposed) |

{: .guess }
The connector types and exact signal lists are settled board by board. In the prototype the far end of the B, C
and D links is the development kit, so the kit's expansion connectors set the first pinouts.

## Tool flow

| Step | Tool |
|---|---|
| Repository and board skeleton, title block, front pages, fab rules, CI | [kicad-project-template](https://github.com/aqsnyder/kicad-project-template) |
| Vendor symbols, footprints and 3D models into `hw/lib` | [kicad-part-importer](https://github.com/aqsnyder/kicad-part-importer) |
| Hot-loop inductance of every buck and boost | [kicad-loop-inductance](https://github.com/aqsnyder/kicad-loop-inductance). The 10 V OLED boost and the FPGA core rail matter most |
| Assembly drawings, pick list, order sheet for hand builds | [kicad-assembly-kit](https://github.com/aqsnyder/kicad-assembly-kit) |
| Fab package at a git tag | [kicad-fab-package](https://github.com/aqsnyder/kicad-fab-package) |

Fab choice per board is open (Q-10). kicad-fab-package is being extended beyond MacroFab output for the fabs
Aaron has used before.

## Rules that hold for every board

- A release is a git tag `hw-v*` and the package built from it, kept under `hw/<board>/mfg/v<revision>/`.
- Every part has a 3D model, because each board's STEP goes back into Onshape for the fit check.
- Outline, mounting holes and connector positions come from the Onshape model through `mechanical/ecad/`.
- Parts that touch the Boson+ or an ECX335S get their rails and sequence measured with the load absent first.

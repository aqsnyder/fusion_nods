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
| A. Main | `hw/main-board/` | 1 | Ti180, LPDDR4, configuration flash, MCU, IMU, point-of-load regulators, connectors | 8 layer, 0.65-0.8 mm BGA, controlled impedance, about 45 x 45 mm | Phase 3. The development kit stands in |
| B. Low-light sensor | `hw/sensor-board/` | 2 | Custom IMX585 carrier with LDOs and oscillator | 6 layer, 100 ohm pairs, micro-coax or FFC to A | Later. A purchased module stands in |
| C. Thermal adapter | `hw/thermal-adapter/` | 1 | Boson 80-pin mating connector, 1.8 V levels and series termination, clean 3.3 V, sync, UART | 4 layer, 51.5 x 46 mm. The only board that changes if the core changes | **Revision 0.1 drawn and laid out, in review.** [Board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md) |
| D. Display | `hw/display-board/` | 2 | OLED FPC connector, 10 V boost and sequencing, LVDS input | 4 layer rigid-flex, or rigid with FFC | Phase 1 or 3 |
| E. Battery pack | `hw/battery-board/` | 1 | 2S protection, fuel gauge, USB-C charge, output connector | 4 layer | Phase 3 |
| F. UI | `hw/ui-board/` | 1 | Buttons or encoder, illuminator LED driver | 2 layer or flex | Phase 3 |

## What joins them

| Link | Signals | Medium |
|---|---|---|
| B to A (x2) | MIPI CSI-2, 4 lanes plus clock; I2C; sync; sensor rails or raw supply | Micro-coax or FFC |
| C to A | 16-bit parallel video with clock and valids at 1.8 V; UART; sync; supply | Prototype: board-to-board, Samtec QTE-020 on board C onto QSE1 of the kit's FMC-to-QSE card (D-21). Final unit: chosen with board A |
| A to D (x2) | LVDS, 4 pairs plus clock; SPI; enables for sequencing; supply | FFC or flex tail |
| E to A | 2S Li-ion, 6.0-8.4 V; gauge bus | Cable from the rear of the helmet |
| F to A | Buttons or encoder; illuminator drive | Flex or wires |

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

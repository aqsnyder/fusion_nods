---
title: Export control
nav_order: 11
---

# Export control and legality

{: .important }
This is engineering guidance, not legal advice. The thermal core and the finished goggle must not leave the
United States, by shipment, sale or in luggage, without a licence from the Bureau of Industry and Security.

From section 12 of the [study](01-architecture-study.md), checked 2026-12-13/14.

| Item | Classification | What it means for a US individual |
|---|---|---|
| Boson / Boson+ 640 at 30/60 Hz | ECCN 6A003.b.4.b per GroupGets; OEMCameras lists 6A003.b.4.a for the Boson+ | Legal to buy and own. Sellers ship 60 Hz to US addresses by default and may ask for an end-use statement. Needs a BIS licence to export, including carrying it abroad |
| The same cores at under 9 Hz | ECCN 6A993.a | Exportable to most countries; useless for a goggle |
| Imported 640x512 60 Hz cores (fallback only) | Subject to the EAR once in the US; the same logic applies to re-export (estimate) | Legal to import and own. Expect Section 301 duty. Check the seller against the BIS Entity List and OFAC SDN list at time of purchase |
| IMX585, micro-OLED, FPGA, lenses | EAR99 or low-control classes (estimate) | No practical restriction |
| SiOnyx XRB-1350 / XRB-1350S core | EAR99, stated by SiOnyx 2026-12-15 | No practical restriction. Its interface documents come under an NDA and stay out of this repository (rule 3) |
| IR illuminator | LED: none. Laser: FDA class limits | LEDs only (D-17) |
| **The finished goggle** | Controlled at least as tightly as its thermal core | Fine to build and use in the US. Do not export it, travel abroad with it or sell it without a classification first |

## Working rules for this project

1. Record the ECCN the seller states for every controlled part in [`bom/parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/parts.csv).
2. Keep purchase paperwork and any end-use statement.
3. This repository is public. It holds design documents for a personal project built from commercial parts.
   Do not add vendor documents received under a non-disclosure or export restriction (for example a controlled
   datasheet or interface document); link to the vendor instead.
4. Check state law on night-vision and thermal devices before using one for hunting.

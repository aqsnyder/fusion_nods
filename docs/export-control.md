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
| SiOnyx XRB-1350 / XRB-1350S core | EAR99, stated by SiOnyx 2026-12-15 for the bare core. For the one with a lens (D-81) to be confirmed before it is bought | No practical restriction. Its interface documents come under an NDA and stay out of this repository (rule 3) |
| IR illuminator | LED: none. Laser: FDA class limits | LEDs only (D-17) |
| **The finished goggle** | Controlled at least as tightly as its thermal core | Fine to build and use in the US. Do not export it, travel abroad with it or sell it without a classification first |

## Hunting and the ITAR

The goggle is also for hunting, aiming through the gun's own sight ([Aiming with a gun](aiming.md)). That changes nothing about its class,
as long as it stays a goggle. The State Department's munitions list, Category XII in the
[rule of 12 October 2016](https://www.govinfo.gov/content/pkg/FR-2016-10-12/html/2016-24225.htm), draws two lines here:

| What | It is a munition when | Ours |
|---|---|---|
| Goggles and imaging systems worn on the head or helmet, (c)(1) | it has an autogated third-generation tube, or fuses an intensifier tube's picture with that of an infrared array, or has an infrared array and is specially designed for a military end user | There is no intensifier tube in it: the low-light picture comes from a commercial camera sensor. It is built for one private person |
| Weapon sights and aiming systems, (c)(2) | it is built to mount on a weapon or to stand its recoil, and has an infrared array, a good tube, electronics that move the aiming point, or an infrared laser above 710 nm | Nothing of ours mounts on a gun, draws an aiming point, measures a range or holds a laser (AIM-6, [D-64](decisions.md)) |

What follows from it:

- **No clip-on thermal sight and no aiming laser of our own.** Aaron agreed on 2026-12-22. Either one is bought whole from a dealer and stays as sold.
- **No requirement, drawing or test for a gun's recoil.** The knocks in ENV-8 are those of a helmet, a vehicle and a fall.
- **The levels are borrowed, not the customer.** The goggle is measured against what the goggles of US special operations forces survive, because
  that is the best public yardstick. It is made for private use. Building it for or with a military or government body would change its class: ask
  a lawyer first.
- **An intensifier tube in place of the digital sensor** would make the finished goggle a munition by the second case of (c)(1).

The rule was read on 2026-12-23 as it was published in 2016. Look up the current text before relying on it.

## Working rules for this project

1. Record the ECCN the seller states for every controlled part in [`bom/parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/parts.csv).
2. Keep purchase paperwork and any end-use statement.
3. This repository is public. It holds design documents for a personal project built from commercial parts.
   Do not add vendor documents received under a non-disclosure or export restriction (for example a controlled
   datasheet or interface document); link to the vendor instead.
4. Check state law on night-vision and thermal devices before using one for hunting. It differs [by state and by animal](https://www.americanhunter.org/content/hunting-feral-hogs-with-night-vision).
5. Buy the thermal core and the finished parts for private use, and keep the papers that say so.

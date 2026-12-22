---
title: Cost
nav_order: 15
---

# Cost

Parts cost for the whole programme, by stage. The rows live in
[`bom/parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/parts.csv) and the table below is the
output of `python3 bom/bom_cost.py`. Paste it again after any change to the CSV. It matches section 13 of the
[study](01-architecture-study.md) as of 2026-12-14.

**[V]** = price checked on a vendor or distributor page. **[E]** = estimate. **paid** = bought, with the price
paid. Low and High are for the whole line.

| Item | Qty | Low | High | Stage | Basis |
|---|---|---|---|---|---|
| Used FLIR Boson 320, 60 Hz, with lens | 1 | 340 | 400 | Prototype | [V] |
| Sony IMX585 mono MIPI module | 1 | 100 | 280 | Prototype | [V] |
| Low-light lens 12 mm f/1.4 | 1 | 120 | 350 | Prototype | [E] |
| Sony ECX335S panel | 2 | 480 | 800 | Prototype | [V] |
| Vendor HDMI driver board and bench eyepiece | 1 | 100 | 250 | Prototype | [E] |
| Efinix TI180J484C-DK development kit | 1 | 825 | 825 | Prototype | [V] |
| Adapter and display boards, first spin | 1 | 300 | 500 | Prototype | [E] |
| MCU, IMU, illuminator, connectors, cables | 1 | 120 | 200 | Prototype | [E] |
| Battery pack, cells, charger | 1 | 60 | 120 | Prototype | [E] |
| Printed housing, latency rig, calibration target | 1 | 250 | 450 | Prototype | [E] |
| **Prototype subtotal** | | **2,695** | **4,175** | | |
| Teledyne FLIR Boson+ 640, 50 degree lens | 1 | 5,580 | 6,700 | Final | [V] |
| Second IMX585 module | 1 | 100 | 280 | Final | [V] |
| Second lens or a pair of faster lenses | 1 | 120 | 800 | Final | [E] |
| Third ECX335S | 1 | 240 | 400 | Final | [V] |
| Custom eyepieces | 2 | 300 | 800 | Final | [E] |
| Custom boards A-F, prototype quantity, assembled | 1 | 700 | 1,200 | Final | [E] |
| Binocular housing, 2-3 iterations | 1 | 300 | 600 | Final | [E] |
| Helmet mount interface | 1 | 80 | 400 | Final | [E] |
| **Final subtotal** | | **7,420** | **11,180** | | |
| Contingency, 15% of everything except the Boson+ | | 680 | 1,298 | | |
| **Programme total** | | **10,795** | **16,653** | | |

The high column stacks every worst case, including the industrial-grade core and fast lenses. A realistic
outcome with the professional-grade core is **$10.5-13k**, of which about **$3.1-4.8k** (with contingency) is
spent before the Boson+ has to be ordered.

## What moves the total

| Item | Swing | Settled by |
|---|---|---|
| Boson+ grade | About $1,100 | Q-1, Q-2 |
| Lenses: f/1.4 or a pair of f/0.95 | Up to about $700 | Q-12 |
| Custom eyepieces | $300-800 | Q-21 |
| Helmet mount: clone or genuine | $80-400 | Q-20 |
| SiOnyx XRB-1350S (D-21) | One core, lens and adapter to test it in the prototype; two cores and lenses if the final unit switches. Quoted, not published here | Q-25 to Q-27 |
| Sales tax and shipping | Not included | |

## Options not in the total

| Option | Price | Basis | Notes |
|---|---|---|---|
| SiOnyx XRB-1350S core | Not published here | Quoted by SiOnyx 2026-12-15 | Sold direct, EAR99. -20 to +55 C |
| SiOnyx XRB-1350 core (aerospace grade) | Not published here | Quoted by SiOnyx 2026-12-15 | -40 to +65 C. Not proposed |
| SiOnyx XRB-PDK development kit | Not published here | Quoted by SiOnyx 2026-12-15 | USB-C to a PC at 60 fps; MIPI breakout |
| 16 mm f/1.4 1" C-mount lens (Kowa LM16HC class) | EUR 419 list | [V] Basler shop | One per XRB core |

These go into `bom/parts.csv` only if Aaron decides to buy (D-21), so the totals above stay the IMX585 plan.

## Spent so far

Nothing has been ordered.

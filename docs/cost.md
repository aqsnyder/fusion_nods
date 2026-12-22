---
title: Cost
nav_order: 15
---

# Cost

Parts cost for the whole programme, by stage. The rows live in
[`bom/parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/parts.csv) and the table below is the
output of `python3 bom/bom_cost.py`. Paste it again after any change to the CSV. The rows follow the wide goggle
(D-29) as of 2026-12-22; section 13 of the [study](01-architecture-study.md) priced the earlier two-tube layout. Prices of
the goggle's single parts are in [`bom/goggle-parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/goggle-parts.csv).

**[V]** = price checked on a vendor or distributor page. **[E]** = estimate. **paid** = bought, with the price
paid. Low and High are for the whole line.

| Item | Qty | Low | High | Stage | Basis |
|---|---|---|---|---|---|
| Used FLIR Boson 320, 60 Hz, with lens | 1 | 340 | 400 | Prototype | [V] |
| Sony IMX585 mono MIPI module | 1 | 100 | 280 | Prototype | [V] |
| Low-light lens 6 mm f/1.0, M16 x 0.5 | 1 | 25 | 300 | Prototype | [E] |
| 1.03" micro-OLED 2560 x 2560 with a pancake lens on it | 1 | 569 | 595 | Prototype | [V] |
| The same screen with its HDMI driver board | 1 | 342 | 475 | Prototype | [V] |
| Efinix TI180J484C-DK development kit | 1 | 825 | 825 | Prototype | [V] |
| Adapter and display boards, first spin | 1 | 300 | 500 | Prototype | [E] |
| MCU, IMU, illuminator, connectors, cables | 1 | 120 | 200 | Prototype | [E] |
| Battery pack, cells, charger | 1 | 60 | 120 | Prototype | [E] |
| Printed housing, latency rig, calibration target | 1 | 250 | 450 | Prototype | [E] |
| **Prototype subtotal** | | **2,931** | **4,145** | | |
| Teledyne FLIR Boson+ 640, 50 degree lens | 1 | 5,580 | 6,700 | Final | [V] |
| Second IMX585 module | 1 | 100 | 280 | Final | [V] |
| Second low-light lens | 1 | 25 | 300 | Final | [E] |
| Second screen with a pancake lens on it | 1 | 569 | 595 | Final | [V] |
| Custom boards A-F, flexes and light boards, prototype quantity, assembled | 1 | 900 | 1,800 | Final | [E] |
| Machined aluminium parts, one set, after a printed set to check the fit | 1 | 1,300 | 3,000 | Final | [E] |
| Wilcox G24 mount and dovetail shoe | 1 | 546 | 608 | Final | [V] |
| **Final subtotal** | | **9,020** | **13,283** | | |
| Contingency, 15% of everything except the Boson+ | | 956 | 1,609 | | |
| **Programme total** | | **12,907** | **19,037** | | |

The high column stacks every worst case, including the industrial-grade core. A realistic outcome with the
professional-grade core is **$13-16k**, of which about **$3.4-4.8k** (with contingency) is spent before the Boson+ has to
be ordered.

{: .important }
**The custom lens pair is not in the total.** It would add *$10,000 to $18,000* for a first pair, by
[one lens house's rule of thumb](https://www.eckop.com/how-much-does-a-custom-lens-cost/); no quote has been asked for. The table
assumes ready-made screens with a pancake lens on them for both eyes. They need the eye at 12 mm, which leaves no room for
glasses, and are sharp over a smaller middle ([Display and optics](display-optics.md#what-the-custom-lens-costs)).

What changed against the two-tube estimate of $10.5-13k: the helmet mount is now the genuine one (D-27), the housing is
machined aluminium instead of printed (D-41), and flexes and light boards were added to the boards.

## What moves the total

| Item | Swing | Settled by |
|---|---|---|
| Custom lens pair or ready-made lenses | *$10,000-18,000* | Q-21, after looking through a ready-made one |
| Machined parts | *$1,300-3,000* for one set | A shop's quote on the drawings |
| Boson+ grade | About $1,100 | Q-1, Q-2 |
| Low-light lenses: 6 mm f/1.0 board lens or 8 mm C-mount | Up to about $550 for the pair | Q-34 |
| SiOnyx XRB-1350S (D-21) | One core, lens and adapter to test it on the bench. Quoted, not published here | Q-25 to Q-27 |
| Sales tax and shipping | Not included | |

## Options not in the total

| Option | Price | Basis | Notes |
|---|---|---|---|
| Custom pancake lens, first pair | *$10,000-18,000* | [E], rule of thumb | 72 degrees, 20 mm eye relief. The pods in the model are drawn for it |
| Two bare screens for the custom lenses | $399 each | [V] [DisplayModule](https://www.displaymodule.com/products/1-03-inch-micro-oled-display-2560x2560-with-mipi) | Not needed if the ready-made modules' lenses come off their screens |
| SiOnyx XRB-1350S core | Not published here | Quoted by SiOnyx 2026-12-15 | Sold direct, EAR99. -20 to +55 C |
| SiOnyx XRB-1350 core (aerospace grade) | Not published here | Quoted by SiOnyx 2026-12-15 | -40 to +65 C. Not proposed |
| SiOnyx XRB-PDK development kit | Not published here | Quoted by SiOnyx 2026-12-15 | USB-C to a PC at 60 fps; MIPI breakout |
| 16 mm f/1.4 1" C-mount lens (Kowa LM16HC class) | EUR 419 list | [V] Basler shop | One per XRB core |

An option moves into `bom/parts.csv` when Aaron decides to buy it. The SiOnyx core is D-21.

## Spent so far

Nothing has been ordered.

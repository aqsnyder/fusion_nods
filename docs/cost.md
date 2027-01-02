---
title: Cost
nav_order: 15
---

# Cost

Parts cost for the whole programme, by stage. The rows live in
[`bom/parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/parts.csv) and the table below is the
output of `python3 bom/bom_cost.py`. Paste it again after any change to the CSV. The rows follow the wide goggle
(D-29) as of model v0.15, 2026-12-31; section 13 of the [study](01-architecture-study.md) priced the earlier two-tube layout. Prices of
the goggle's single parts are in [`bom/goggle-parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/bom/goggle-parts.csv).

**[V]** = price checked on a vendor or distributor page. **[E]** = estimate. **paid** = bought, with the price
paid. Low and High are for the whole line.

| Item | Qty | Low | High | Stage | Basis |
|---|---|---|---|---|---|
| Used FLIR Boson 320, 60 Hz, with lens | 1 | 340 | 400 | Prototype | [V] |
| Camera module, mono Sony IMX585, MIPI, with sync pads | 1 | 150 | 350 | Prototype | [E] |
| Low-light lenses f/1.0: three of 8.45 mm, three of 5.1 mm | 6 | 49 | 349 | Prototype | [V] |
| 1.03" micro-OLED 2560 x 2560 with a pancake lens on it | 1 | 569 | 595 | Prototype | [V] |
| The same screen with its HDMI driver board | 1 | 342 | 475 | Prototype | [V] |
| Efinix TI180J484C-DK development kit | 1 | 825 | 825 | Prototype | [V] |
| Boards C and D, screen adapter, screen cable, first spin | 1 | 380 | 620 | Prototype | [E] |
| Microcontroller, motion sensor, small parts, infrared lamp | 1 | 120 | 200 | Prototype | [E] |
| Battery pack, cells, charger | 1 | 60 | 120 | Prototype | [E] |
| Printed housing, latency rig, things for the trials | 1 | 200 | 400 | Prototype | [E] |
| Calibration kit: two small cameras, Raspberry Pi 5, board, stand | 1 | 240 | 330 | Prototype | [E] |
| **Prototype subtotal** | | **3,275** | **4,664** | | |
| Teledyne FLIR Boson+ 640, 50 degree lens | 1 | 5,847 | 6,961 | Final | [V] |
| Second IMX585 module | 1 | 150 | 350 | Final | [E] |
| Second low-light lens | 1 | 0 | 300 | Final | [E] |
| Second screen with a pancake lens on it | 1 | 569 | 595 | Final | [V] |
| Our boards A-F, flexes and light boards, a few of each, assembled | 1 | 900 | 1,800 | Final | [E] |
| Machined metal parts, printed set, cast silicone, one set | 1 | 2,700 | 6,300 | Final | [E] |
| Windows: thermal lens, two cameras (sapphire), two lights | 1 | 564 | 2,075 | Final | [V] |
| Battery plugs, sockets and cable, O-rings, sealing screws, valve | 1 | 400 | 900 | Final | [E] |
| Silicone, heat paste, glues and grease, a small pack of each | 1 | 295 | 355 | Final | [V] |
| Drying agent for the goggle's bags, varnish for the button board | 1 | 80 | 86 | Final | [V] |
| Update adapter: Raspberry Pi Pico 2, a diode, one more battery socket | 1 | 60 | 110 | Final | [E] |
| Wilcox G24 mount and dovetail shoe | 1 | 546 | 608 | Final | [V] |
| Hard case, foam cut for it, a canister of silica gel | 1 | 115 | 145 | Final | [V] |
| **Final subtotal** | | **12,226** | **20,585** | | |
| Contingency, 15% of everything except the Boson+ | | 1,448 | 2,743 | | |
| **Programme total** | | **16,949** | **27,992** | | |

The high column stacks every worst case, including the industrial-grade core. A realistic outcome with the
professional-grade core is **$17-21k**, of which about **$3.8-5.3k** (with contingency) is spent before the Boson+ has to
be ordered. It doesn't have to be spent at once: [the first step](bench.md#what-to-buy-first), the camera with two kinds of lenses on a Raspberry Pi, is *$370 to $570* and shows whether the night picture is good enough.

**About $4,000 of that is what any climate and 20 m of water cost** ([toughness](toughness.md)). Until 2026-12-23 it was $13-16k. The windows come to $564 with zinc selenide before the thermal
lens or $2,075 with germanium (Q-76), the battery case is metal, there are 25 metal parts instead of 15, and every joint has its O-ring.

{: .important }
**The custom lens pair is not in the total.** It would add *$10,000 to $18,000* for a first pair, by
[one lens house's rule of thumb](https://www.eckop.com/how-much-does-a-custom-lens-cost/); two makers were asked on 2027-01-01 (Q-21). The table
assumes ready-made screens with a pancake lens on them for both eyes. They leave no room for glasses, and by their maker's data sheet
they are softer than an image tube ([what you gain and lose](display-optics.md#the-eyepiece-that-can-be-bought)).

What changed against the two-tube estimate of $10.5-13k before that: the helmet mount is now the genuine one (D-27), the housing is
machined aluminium instead of printed (D-41), and flexes and light boards were added to the boards.

## What moves the total

| Item | Swing | Settled by |
|---|---|---|
| Custom lens pair or ready-made lenses | *$10,000-18,000* | Q-21, after looking through a ready-made one |
| Machined parts, with cast and printed ones | *$2,700-6,300* for one set | A shop's quote on the drawings |
| Window before the thermal lens: zinc selenide or germanium | About $1,500 | Q-76 |
| Boson+ grade | About $1,100 | Q-1, Q-2 |
| Low-light lenses: one of the two f/1.0 board lenses, or 8 mm C-mount ones | Up to about $600 for the pair | Q-34 |
| SiOnyx's camera (D-21, D-81) | One with its lens, to test it on the bench. Price asked for on 2026-12-23 | Q-25 to Q-27, Q-89 |
| Sales tax and shipping | Not included | |

## Options not in the total

| Option | Price | Basis | Notes |
|---|---|---|---|
| Custom pancake lens, first pair | *$10,000-18,000* | [E], rule of thumb | 72 degrees, 20 mm eye relief. The pods in the model are drawn for it, and [another body](mechanical.md#the-pod-for-the-ready-made-eyepiece) for the ready-made ones |
| Two bare screens for the custom lenses | $399 each | [V] [DisplayModule](https://www.displaymodule.com/products/1-03-inch-micro-oled-display-2560x2560-with-mipi) | Not needed if the ready-made modules' lenses come off their screens |
| SiOnyx XRB-1350-S65, the core with a 65° lens | To be quoted | Asked 2026-12-23 (Q-89) | The one to test (D-81). -40 to +65 °C |
| SiOnyx XRB-1350 and XRB-1350S, the bare cores | Not published here | Quoted by SiOnyx 2026-12-15 | Sold direct, EAR99. -40 to +65 and -20 to +55 °C. Each would need a C-mount lens, EUR 419 list, that is too heavy for the goggle |
| Torque screwdriver, 0.04 to 0.46 N·m | £157 | [V] [RS](https://uk.rs-online.com/web/p/torque-screwdrivers/2805868) | A tool, needed before the first goggle is put together ([why](mechanical.md#how-tight-is-each-screw-turned)). Three settings: any other that reaches 0.06, 0.12 and 0.45 does as well |
| A second battery pack, to make it fail | *$350-850* | [E]: tray and lid cut together with the first ones, four cells at $9.99, a heating wire, thermocouples | Before anyone wears a pack ([why](power.md#if-a-cell-fails), Q-104). What a test house asks for doing it is not known |
| Two sensors for shocks of up to 200 g | $24.95 each | [V] [Adafruit](https://www.adafruit.com/product/5374) | For the [printed goggle](try-on.md) and its pack, when they fall 26 times in their case (Q-107). The Raspberry Pi Pico 2 of the update adapter reads them |
| SiOnyx XRB-PDK development kit | Not published here | Quoted by SiOnyx 2026-12-15 | USB-C to a PC at 60 fps; MIPI breakout |

An option moves into `bom/parts.csv` when Aaron decides to buy it. SiOnyx's camera is D-21 and D-81.

## Spent so far

Nothing has been ordered.

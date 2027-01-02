# How warm the goggle gets

The whole head unit in 2.3 million cells of 0.5 mm: heat where the parts make it, conduction through what is there, air and radiation outside. Results and what they mean:
[docs/toughness.md](../../docs/toughness.md#cold-and-heat).

## Run it

```bash
python3 -m venv ~/heat && ~/heat/bin/pip install manifold3d numpy scipy pyamg matplotlib pillow requests
~/heat/bin/python mechanical/heat/heat.py         # about a quarter of an hour on four cores: results.json and docs/assets/img/heat.png
~/heat/bin/python mechanical/heat/heat.py --sun   # only the cases in the sun, four minutes
```

It takes the shapes from Onshape, with the same access as `mechanical/onshape/`. Four calculations run side by side and take up to 3 GB of memory each.

## What goes in

| Heat | W | From |
|---|---|---|
| Thermal core | 1.3 | Figure 72 of FLIR's [data sheet](https://www.acalbfi.com/nl/file/16133/Boson-Plus-Product-Datasheet-Rev-114.pdf), for a core that is itself at 60 °C or more |
| Both image sensors, their regulators | 1.8, 0.3 | Their highest currents, page 15 of Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf) |
| FPGA, memory, microcontroller | 1.9, 0.4, 0.15 | [Power budget](../../docs/power.md), upper end, *estimate* |
| Seven converters | 1.05 | The same |
| Both screens, a night picture; all white | 2.0; 3.2 | The same |
| Their supplies, a night picture; all white | 0.4; 1.0 | Simulated in `hw/display-board` |
| Three infrared LEDs, their drivers | 2.7, 0.5 | 4.2 W go in, a third leaves as light |

| Conductivity, W/mK | | From |
|---|---|---|
| 6061-T6, 7075-T6, stainless, brass | 167, 130, 16, 110 | Handbook |
| Germanium, sapphire | 58, 35 | Handbook |
| Thermal pads | 6.2, and 3.5 for the thick ones on FPGA, memory and light drivers | Maker |
| Boards, along and through | 50 and 1 for board A, 30 and 1 for the small ones | *Estimate* from their copper |
| Chips and connectors on their solder | 15 | *Estimate* |
| Rubber and plastic | 0.2 | Handbook |
| Cables | 5 | *Estimate* |
| Air in narrow gaps, with the radiation across | 0.05 | *Estimate* |
| Gaps narrower than a cell: image sensor to its cell 0.3 mm, board B to the housing 0.2, board D to the pod 0.5, thermal core to the housing 0.1 | 0.026, and radiation | As drawn |
| Polyimide film before board B, clamped dry | 0.6, and 0.5 cm²K/W on each face | Maker, *estimate* |

| Outside | | From |
|---|---|---|
| Still air | 5 W/m²K, more as it gets warmer | Handbook, for bodies of this size |
| A breeze of 1 m/s | 12 W/m²K | The same |
| Radiation | 0.9 of a black body | Handbook: hard anodised metal, rubber |
| Behind the eyecups | Nothing | The wearer's face is there, and it is warm |
| The sun, in six more cases | 1,120 W/m², of which black takes up 0.9 | Method 505.7 of MIL-STD-810H, noon of the hot dry day, as [the US Army's TOP 01-2-826](https://apps.dtic.mil/sti/trecms/pdf/AD1178528.pdf) gives it; handbook |

Air reaches 390 cm²: every face that a ball of 2.5 mm radius touches from outside. Narrower gaps, such as the one between pods and housing, hold still air.

## What to know about it

- **0.5 mm is needed.** With cells of 0.8 mm some gaps close, and one pod came out 1 °C warmer than the other.
- **Even so the cells close gaps that are narrower.** Until 2026-12-24 the image sensors touched the metal round them in this calculation and came out *4 °C* too cool. `JOINTS` in `heat.py` holds such gaps back; a new part
  that stands less than 0.5 mm from another needs a line there, if heat goes that way.
- **The cold start** runs in steps of 30 s from -40 °C. The screens gain only *0.5 °C* in three minutes from the electronics around them. Each watt of a heater on each screen's carrier would add *2.7 °C* in the
  same time, so a heater of a few watts doesn't bring them from -40 to -20 °C either (Q-77).
- **It adds up.** Every result is so many degrees above the air. Air of 49 °C and 24.9 °C of warming make a screen of 74 °C.
- **The sun** stands above and behind the wearer, where it lights the largest face, *85 cm²*, and puts *8.6 W* into the goggle: that adds *11 to 14 °C* in a light wind and *14 to 23* in still air. Flipped up under a sun overhead it is as much. The
  sky's own light and what the ground throws back are in those 1,120 W/m². [What it means](../../docs/toughness.md#in-the-sun).
- **It leaves out** the helmet mount, which takes a little heat away.
- **The boards go by it.** Their own calculations, `hw/<board>/<board>.pads.toml` with [`padheat.py`](../../hw/tools/padheat.py), start from the warmth of housing, pods and camera cells found here and look
  at every part: the image sensor's warmest solder joints come to *84 °C* there, where this one has *79 °C* for the sensor as a whole. After a change here, change those files and run them again.
- **A heater in the machined housing replaces it:** 9.3 W and a few thermocouples ([test plan](../../docs/toughness.md#how-it-will-be-tested)).

## Fog before the eyes

[`fog.py`](fog.py) asks when the glass before the eyes fogs from outside, when the windows do, and when freezing rain settles on the goggle (ENV-15, ENV-16). What came out, and what it means for the wearer:
[docs/toughness.md](../../docs/toughness.md#does-it-fog-outside), decision D-141.

```bash
~/heat/bin/python mechanical/heat/fog.py          # fog.json and docs/assets/img/fog.svg, 13 minutes on four cores; takes the shapes as heat.py does
~/heat/bin/python mechanical/heat/fog.py --air    # the same with the warmth of the glass as fog.json has it, half a minute
~/heat/bin/python mechanical/heat/fog.py --test   # against formulas, and what others have measured behind spectacles
```

**How warm the glass is.** The cells of `heat.py`, once with the goggle's own 9.3 W, once with a degree more before the face, once with a degree more outside. Any other case is a sum of the three. For good in still air, at 1 m/s and at 3, and in still air for the first 40 minutes too.

**The air before it** is one small room, with skin, eye, glass and rubber in it. Skin and eye warm it and give water to it. It leaves through the gap between the cup's rim and the face, which is measured on the two 3D files: 17.0 mm outwards, 1.2 above, 5.1 towards the nose, 5.6 below, 7.3 cm² in all. What is warmer than the air outside goes out
above, and fresh air follows from below. At 0 °C and before a dripping face that is *0.8 l* a minute, and the air in the cup has *9 °C* and as many grams of water in a cubic metre.

| What goes in | | From |
|---|---|---|
| A dry face lets through | 1/5000 m/s. In a room 5 to 27 g/m² an hour come out, by whom one asks | [One](https://mdpi.com/2076-3417/10/17/6139) study and [another](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502086/table/table-2) |
| A dripping one | As much as open water of its warmth. A forehead at work sweats 700 to 1,700 g/m² an hour, more than the air takes up | [Measured](https://core.ac.uk/download/288385201.pdf) |
| An open eye | 22 to 39 g/m² an hour in a room | [Measured](https://pmc.ncbi.nlm.nih.gov/articles/PMC1809907) |
| Warmth of brow and lids | 18 °C in air of -40, 25.5 in air of -10, 33.5 in a room | The second [measured](https://core.ac.uk/download/16312384.pdf), the others an *estimate* |
| Breath | 33 °C, 95 % full of water | *Estimate* |
| Air outside | 80 % full of water, unless it says otherwise | *Estimate* |
| From the goggle to the air | 10.6, 17.5 and 28.0 W/m²K in still air, at 1 m/s and at 3, radiation with it | As in `heat.py`, the third by the same law |
| A haze can be seen | From 0.05 g/m² on | *Estimate* |
| Freezing rain | 2.5 mm an hour. Ice grows from water of 0 °C | [84 %](https://repository.library.noaa.gov/view/noaa/15309/noaa_15309_DS1.pdf) of 1,255 hours brought less; [method 521.4](https://cvgstrategy.com/wp-content/uploads/2019/08/MIL-STD-810H-Method-521.4-Icing-Freezing-Rain.pdf) |

**How well it does.** `--test`: the air that changes through a ring agrees with the formula for an opening to 1 %, with that for a narrow slit to 1 % too. Behind spectacles others [measured](https://pmc.ncbi.nlm.nih.gov/articles/PMC5098099) 38 % of humidity, and 73 % when they were pressed on. With as much fresh
air as explains that, the program finds *29.0 and 29.6 °C* there, where 28.6 and 31.0 were measured.

**How sure is it?** With every guess moved to its worst end, or its best, the glass before a dripping face stays clear down to about *10 °C* more, or less. How much water there really is, and how well a cup lets it out, only a real face tells (Q-110).

**By hand.** Six millimetres of ice over a key 7.6 mm wide, which shears at *0.7 MPa*, hold it with *100 N*. A heater on the glass would have to warm its 1.9 g and a first millimetre of plastic behind it by *20 °C* in a minute, against what they lose meanwhile: *2 W* for each eye, which D-141 turns down.

**What it leaves out:** hair and brows in the gap, gusts that change their mind, rain on the glass itself, and that a wearer's breath comes in puffs.

## When a cell of the battery fails

[`cell.py`](cell.py) asks two things about the battery pack. Does its case burst? And do the other three cells go as well? What came out, and what it means for the wearer:
[docs/power.md](../../docs/power.md#if-a-cell-fails).

```bash
~/strength/bin/pip install pypardiso                            # beside what ../strength/README.md asks for
~/strength/bin/python mechanical/heat/cell.py                     # cell.json and docs/assets/img/cell-fails.svg, a minute and a half on four cores
~/strength/bin/python mechanical/heat/cell.py --before OLDER.glb  # the same for the 3D file of the version before
~/strength/bin/python mechanical/heat/cell.py --test              # what it makes of cells and packs that others have measured
```

**The gas** flows between two rooms, above and below the cells, whose sizes it takes from the 3D file. The failed cell blows into one of them. The gas passes the gaps beside the cells and leaves through the small valve, past the
blow-out plates, or under a lid whose screws have torn. Plates and lid have their weight, so they need a moment.

| What goes in | | From |
|---|---|---|
| How strongly a cell of 18 Wh lets its gas out | 15, 29, 45 kW; 4.0 kJ in all | Fifteen [tests](https://stacks.cdc.gov/view/cdc/215523/cdc_215523_DS1.pdf) of the US mine safety institute with a cell of 11.7 Wh in closed cans of 92 to 1,278 ml: how high the pressure went, and how fast. The weakest, the middle and the strongest of them, taken up with the energy |
| The gas | 0.036 mol for each Wh; 30 g/mol, 900 K | The same tests; [its make-up](https://wrap.warwick.ac.uk/id/eprint/163033/1/WRAP-numerical-experimental-characterization-high-energy-density-21700-lithium-ion-battery-fires-Wen-2022.pdf), *estimate* |
| Through an opening flows | 0.6 of what would without edges and friction | *Estimate* |
| A blow-out plate lets go at | 2 bar, or 6 when it sticks | *Estimate:* friction of its O-ring after a long rest, two drops of silicone; and three times that |
| v0.14's lid would have flown off at | 10 bar | Its eight ordinary M2 screws tore, [D-126](../strength/README.md#the-screws-under-load) |

**The heat** flows through a cut across the four cells, in squares of 0.2 mm. What is left in the failed cell heats it at once, dust and gas that settle heat every face inside. Then it goes on by conduction, across narrow gaps by
radiation from face to face, and from the case into still air.

| What goes in | | From |
|---|---|---|
| Heat left in the failed cell | 22 kJ as a rule, 32 at the worst | The most that cells of this size [gave off](https://discovery.ucl.ac.uk/10144748/1/Manuscript%20Draftl.pdf) is 98 kJ, and 17 to 33 % of it stays in their body |
| Heat that settles inside | 3 kJ, 7 at the worst, 66 if nothing got out | *Estimate* |
| Gas between the cells | 0.045 W/mK when cold | *Estimate:* a quarter of it is hydrogen, which conducts well |
| Fibre paper | Like the gas in its pores, and what shines through | Fits [its maker's](https://blog.jbc-tech.com/media/1299/sw-paper-data-sheet-english_wme_032018_jbc.pdf) 0.05 W/mK at 200 °C to 0.16 at 800, which were measured with air |
| A cell goes too | From 172 °C on, 1 mm under its can | The lower of [two kinds](https://www.wichita.edu/industry_and_defense/NIAR/Documents/KART-Battery-Thermal-Runaway-and-Safety-Dataset.pdf) that were heated from outside; the 1 mm is an *estimate* |
| Good cells have borne | 133 °C | The hottest neighbour in [NASA's trials](https://ntrs.nasa.gov/api/citations/20180004170/downloads/20180004170.pdf) |

**How well it does.** NASA let one of 65 smaller cells fail in a block of aluminium, each in a sleeve of mica paper. Those beside it got 77 to 94 °C warmer. `--test` says *96* with the usual share of heat in the failed cell and
*142* with the highest, so it errs on the side of caution. The gas: *93 g a second* here, and [two other cells](https://www.researchgate.net/publication/382800373_Quantification_of_venting_behavior_of_cylindrical_lithium-ion_and_sodium-ion_batteries_during_thermal_runaway)
threw out 30 to 300 g of gas and dust.

**The lid** bears the 3.5 bar on [seven titanium screws](../strength/README.md#the-screws-under-load). Tried once with the 8 bar of two plates that stick: it bends for good and opens by *1.5 mm*, and each of its screws
stretches and pulls with *1,730 N*, where it would tear at 1,850. So it stays on, with nothing to spare.

**What it leaves out:** a cell that tears at its side and blows straight at the next one, what the ends of the cells and their strips conduct, flames that burn on outside, and dust that chokes a way out. For the last reason no screen
stands before the plates.

## The battery in the cold

[`cold.py`](cold.py) asks how many hours the pack gives when it is as cold as the air. What came out, and what it means for the wearer: [docs/power.md](../../docs/power.md#in-the-cold).

```bash
python3 -m venv ~/cold && ~/cold/bin/pip install numpy scipy numba
~/cold/bin/python mechanical/heat/cold.py           # cold.json and docs/assets/img/cold.svg, a minute on four cores
~/cold/bin/python mechanical/heat/cold.py --test    # against sums by hand, and curves foretold from the others; half a minute
```

**The law.** At rest a cell brings the voltage of its slowest curve, and what the current cost there. Under a load it loses something at each step of the ions' way, and each step has its own way to get worse in the cold:

| Step | How it grows with the current | At -20 and -40 °C, against 23 °C |
|---|---|---|
| Metal: strips, foils, can | In step | The same |
| The liquid between the plates | In step | *2.4 and 4.3 times*. It stiffens like a glass |
| The film on the grains | In step | *30 and 220 times* |
| The swap of the ions from the liquid into the grains | In step as long as it is small, then only with its logarithm. So a small current saves little here, and that is what stops an endurance cell at -40 °C | It comes to that at a current *50 and 500 times* smaller |
| Their way into the grains | In step, but it builds up over hours | *9 and 30 times* |

What gets lost there warms the cell, and the wind takes that away again. Towards the end of the charge film and swap get worse.

**400 laws.** 32 numbers stand in it, and the readings alone don't settle them. So each number begins with a likely value and how far off that may be. Then all readings are shaken by what they may be wrong, *20 mV* and 7 % of what the cell has lost there, the likely values
too, and the law is fitted anew, 400 times. How far these lie apart in the cold is how much the makers' curves leave open. Another 400 gave the same hours, within 0.01.

| What goes in | | From |
|---|---|---|
| Voltage of three cells while they are discharged, -40 to 60 °C, 0.7 to 10 A | 18 curves, a few points of each, read off their lines | Molicel's sheets of the [P50B](https://cdn.shopify.com/s/files/1/0481/9678/0183/files/Product-Data-Sheet-of-INR-21700-P50B-80122.pdf?v=1792395711), [P42B](https://cdn.shopify.com/s/files/1/0908/0796/files/INR21700P42B-V1-80101.pdf) and [M35A](https://cdn.shopify.com/s/files/1/1820/0269/files/INR18650M35A-V3-80096.pdf). The currents of the cold curves of the first two are an *estimate:* one charge an hour |
| What a P50B and a P42B give in three hours, against 25 °C | 95 % at -5 °C, 97 % at 5 °C | Trials with [a P50B](https://www.nanoge.org/proceedings/MATSUSSpring26/69246dd747b50a1644fbfe36) and with [a P42A](https://iris.polito.it/retrieve/handle/11583/3002812/930413), taken for the P42B |
| Resistance of a cell between the two for a tenth of a second | 11.5 milliohm at 15 °C, 8.8 at 25, 6.7 at 55, and hardly less for more current | [Measured](https://reference-global.com/article/10.2478/msr-2026-0040?tab=article) |
| How steps and heat go in the cold | Likely values of 32 numbers | [Ji, Zhang and Wang](https://www.mikrocontroller.net/attachment/385413/047304JES_2013.pdf) on a cell of 2.2 Ah, down to -20 °C |
| The goggle | 6.2, 7.5 or 8.7 W, whatever the voltage. Dark at 5.4 V (D-150) | [Budget](../../docs/power.md#budget), *estimate* |
| From the cells to it | 0.23 ohm | Fuse, switches, cable and plugs: 0.3 V at 1.3 A, as in the [gauge's settings](../../hw/battery-board/gauge/settings.csv) |
| The pack | 415 J/K. 0.27 W/K into the wind, 0.12 under 10 mm of foam | *Estimate:* 0.027 m² of its case in a wind of 5 m/s, and behind that the gaps round the cells |

**How well it does.** `--test` holds hours, warmth and the light's effect against sums by hand: within 1 %. Then it leaves one of the cold curves out of the fit and lets the laws foretell it. They miss the P50B at -40 °C by *0.08 V* at most once the first two minutes are over, the
P42B by *0.12*, the M35A at -30 °C by *0.15*. Without the P50B's own cold curve the goggle runs *6.4 h* at -40 °C in place of 6.3, and nine in ten laws lie between 5.5 and 6.9.

What others have found, and what isn't in the fit: TIAX's cells at -20 °C and a fifth of their charge an hour gave [78 %](https://apps.dtic.mil/sti/pdfs/ADA608705.pdf) of what they give at 25 °C, and an M35A gives *77 %* by the law. At -40 °C ordinary 18650 cells give
[next to nothing](https://www.jpl.nasa.gov/site/research/media/posters/2021/R20129p.pdf) at low currents, and so says the law for the M35A. A P50B's resistance in pulses was [twice as high](https://www.nanoge.org/proceedings/MATSUSSpring26/69246dd747b50a1644fbfe36) at -5 °C as at 25.
The laws make it *three to five times*, so they err on the side of caution.

**What it leaves out:** age, which takes from the charge and adds to the resistance, and that four cells are never quite alike. A pack that is some years old gives less, and in the cold it falls behind most.

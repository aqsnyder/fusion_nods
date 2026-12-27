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
| Thermal pads | 6.2 | Maker |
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

Air reaches 395 cm²: every face that a ball of 2.5 mm radius touches from outside. Narrower gaps, such as the one between pods and housing, hold still air.

## What to know about it

- **0.5 mm is needed.** With cells of 0.8 mm some gaps close, and one pod came out 1 °C warmer than the other.
- **Even so the cells close gaps that are narrower.** Until 2026-12-24 the image sensors touched the metal round them in this calculation and came out *4 °C* too cool. `JOINTS` in `heat.py` holds such gaps back; a new part
  that stands less than 0.5 mm from another needs a line there, if heat goes that way.
- **The cold start** runs in steps of 30 s from -40 °C. The screens gain only *0.5 °C* in three minutes from the electronics around them. Each watt of a heater on each screen's carrier would add *2.7 °C* in the
  same time, so a heater of a few watts doesn't bring them from -40 to -20 °C either (Q-77).
- **It adds up.** Every result is so many degrees above the air. Air of 49 °C and 24.6 °C of warming make a screen of 74 °C.
- **The sun** stands above and behind the wearer, where it lights the largest face, *85 cm²*, and puts *8.6 W* into the goggle: that adds *11 to 14 °C* in a light wind and *14 to 23* in still air. Flipped up under a sun overhead it is as much. The
  sky's own light and what the ground throws back are in those 1,120 W/m². [What it means](../../docs/toughness.md#in-the-sun).
- **It leaves out** the helmet mount, which takes a little heat away.
- **The boards go by it.** Their own calculations, `hw/<board>/<board>.pads.toml` with [`padheat.py`](../../hw/tools/padheat.py), start from the warmth of housing, pods and camera cells found here and look
  at every part: the image sensor's warmest solder joints come to *84 °C* there, where this one has *79 °C* for the sensor as a whole. After a change here, change those files and run them again.
- **A heater in the machined housing replaces it:** 9.3 W and a few thermocouples ([test plan](../../docs/toughness.md#how-it-will-be-tested)).

## When a cell of the battery fails

[`cell.py`](cell.py) asks two things about the battery pack. Does its case burst? And do the other three cells go as well? What came out, and what it means for the wearer:
[docs/power.md](../../docs/power.md#if-a-cell-fails).

```bash
~/strength/bin/pip install pypardiso                            # beside what ../strength/README.md asks for
~/strength/bin/python mechanical/heat/cell.py                   # cell.json, a minute and a half on four cores
~/strength/bin/python mechanical/heat/cell.py --next OTHER.glb  # the same for the model's next version, and docs/assets/img/cell-fails.svg
~/strength/bin/python mechanical/heat/cell.py --test            # what it makes of cells and packs that others have measured
```

**The gas** flows between two rooms, above and below the cells, whose sizes it takes from the 3D file. The failed cell blows into one of them. The gas passes the gaps beside the cells and leaves through the small valve, past the
blow-out plates, or under a lid whose screws have torn. Plates and lid have their weight, so they need a moment.

| What goes in | | From |
|---|---|---|
| How strongly a cell of 18 Wh lets its gas out | 15, 29, 45 kW; 4.0 kJ in all | Fifteen [tests](https://stacks.cdc.gov/view/cdc/215523/cdc_215523_DS1.pdf) of the US mine safety institute with a cell of 11.7 Wh in closed cans of 92 to 1,278 ml: how high the pressure went, and how fast. The weakest, the middle and the strongest of them, taken up with the energy |
| The gas | 0.036 mol for each Wh; 30 g/mol, 900 K | The same tests; [its make-up](https://wrap.warwick.ac.uk/id/eprint/163033/1/WRAP-numerical-experimental-characterization-high-energy-density-21700-lithium-ion-battery-fires-Wen-2022.pdf), *estimate* |
| Through an opening flows | 0.6 of what would without edges and friction | *Estimate* |
| A blow-out plate lets go at | 2 bar, or 6 when it sticks | *Estimate:* friction of its O-ring after a long rest, two drops of silicone; and three times that |
| Today's lid flies off at | 10 bar | Its eight ordinary M2 screws tear, [D-126](../strength/README.md#the-screws-under-load) |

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

**The lid of the next version** bears the 3.5 bar on [seven titanium screws](../strength/README.md#the-screws-under-load). Tried once with the 8 bar of two plates that stick: it bends for good and opens by *1.5 mm*, and each of its screws
stretches and pulls with *1,730 N*, where it would tear at 1,850. So it stays on, with nothing to spare.

**What it leaves out:** a cell that tears at its side and blows straight at the next one, what the ends of the cells and their strips conduct, flames that burn on outside, and dust that chokes a way out. For the last reason no screen
stands before the plates.

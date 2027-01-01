# A radio beside the goggle

Does a 5 W hand-held radio 0.3 m away disturb the picture, and does the goggle disturb the radio (ENV-12)? Two programs let radio waves run against the
goggle on its helmet, with battery cable, pack and head, from 30 to 960 MHz. The results in words: [docs/toughness.md](../../docs/toughness.md#in-a-radios-waves), decision D-139. Nothing
here has been measured.

```bash
python3 radio.py [--before OLDER.glb]           # the goggle's 3D file, or that of the version before: four and a half minutes. Writes radio.json and docs/assets/img/radio.svg
python3 radio.py --face [--before OLDER.glb]    # the same with the goggle further from the face, and with nobody wearing it: three minutes
python3 radio.py --inside [--before OLDER.glb]  # how much of the field is left inside: five and a half minutes
python3 radio.py --test                         # against textbooks and sums by hand: one minute
```

They need `numpy`, `scipy`, `numba` and `manifold3d`. Run all three again after a change to the pins that the eyepieces slide on, to their holes, to the pod carrier, to the
pods, to the screens' cables or to the way of the battery cable, and then [`spark.py`](#a-spark). That one also after a change to what stands behind a cover.

| File | What it holds |
|---|---|
| `waves.py` | Maxwell's equations in a box of cells: metal, stuff that swallows waves, thin wires, places where something is joined, plain waves |
| `radio.py` | The goggle in cells of 2 mm that grow to 8 mm further out, the ring of pins and cable, the foil, what the goggle sends, the clocks beside the channels |
| `radio.json` | The numbers of both versions |
| `spark.py`, `spark.json` | [A spark](#a-spark) into an eyepiece or onto a cover, and its numbers |

## The ring

Each pod slides on two steel pins. Since v0.15 their holes are hard coated (D-137), and in both versions the carrier that holds the pins stands on the housing with a coat on
both faces. To radio waves a coat is a capacitor. The only other metal from pod to housing is the cable of the screen, whose thirty shields end at the plugs on boards D and A. So pins
and cable close a ring of an inductor and a capacitor. In waves of 50 V/m, the worst of 26 directions:

| | v0.14 | v0.15, without foil | Foil on the screens' cables | Round the battery cable too, as v0.15 has it (D-139) |
|---|---|---|---|---|
| Capacity of the coats | 106 pF and more, or metal on metal | 57 to 210 pF | | |
| The ring resonates at | 50 to 113 MHz | 70 to 148 MHz | | |
| Current on a screen's cable's shields | 58 to 1,615 mA | 118 to 1,478 mA | 15 to 72 mA | 12 to 45 mA |
| Volts in common at the screens' inputs, of what they bear | 0.2 to 4.4 | 0.2 to 4.3 | 0.11 to 0.18 | 0.10 to 0.16 |
| The same with the goggle 5 mm further from the face | 0.2 to 5.6 | 0.2 to 5.4 | 0.16 to 0.38 | 0.14 to 0.20 |
| The same with nobody wearing it | 0.2 to 2.6 | 0.2 to 15.2 | 0.19 to 0.59 | 0.17 to 0.25 |
| Current on the battery cable, at most | 479 mA | 255 mA | 171 mA | 99 mA |
| The same with nobody wearing it | 1,238 mA | 1,254 mA | 1,251 mA | 320 mA |

If the pins touched bare metal everywhere, 8 mA would be left on a screen's cable. v0.14's holes were bare, but the feet of its carrier were not.

![Current on the shields of a screen's cable in a radio's waves, with and without the foil](../../docs/assets/img/radio.svg)

**The antenna.** The goggle alone is 11 cm long. The braid of the battery cable makes it a wire of 0.6 m with a piece of metal at each end, the goggle and the pack, and that is tuned to
about 100 MHz. There it drives up to five times as much through a screen's cable as the goggle without its battery cable. The head swallows a part of it, the more, the nearer it is: in the model only
2.3 mm are between the lens cells and the nose. On a table the antenna rings freely, near 130 MHz.

**The foil.** TDK Flexield IFF08, 0.1 mm thick, wound three times round a cable acts like a ferrite. Two strips of 7 x 25 mm on each screen's cable, where it lies on the bottom cover, put about
12 ohm of loss into a ring that otherwise has *0.1 to 1.5*. A strip of 60 x 49 mm round the battery cable, between its first two clips on the helmet, puts 26 ohm into the antenna. Without that one
the foil would be enough on the model's head, but with little to spare on a table.

Weighed against it: bare metal at the pins (wears, and salt water gets there), a braid round the cable that ends on both walls (goes
through the boots' seals), boots of conductive rubber (soft contacts that nobody can check), ferrite cores (the plugs don't pass through one, and round the battery cable it would be a lump on the helmet), plastic round the pins (moves the
ring to 460 MHz, where hand-held radios send too).

## What is left inside

| Of 50 V/m outside, the most from ahead, from the side or from above | 88 MHz | 155 | 300 | 465 | 850 |
|---|---|---|---|---|---|
| At the faces of the screens, behind the eyepieces' openings | 46 | 30 | 27 | 14 | 14 |
| At the screens' boards | 0.5 | 1.1 | 4.4 | 2.1 | 2.9 |
| At the main board | 0.4 | 0.5 | 1.6 | 1.6 | 3.4 |
| Behind the cameras' boards | 2.8 | 1.2 | 1.4 | 1.4 | 1 |

The cells know no joints: a cover is one piece with the housing. By hand, the longest stretch of the rear cover without a screw, 90 mm, taken as an open slot, lets in 5 V/m at 155 MHz and 15 at
465. The coats on both sides of the joint are a capacitor there too, and make it less.

## What the goggle sends

An antenna works the same in both directions. If a radio's 5 W bring a current I into the ring, then a voltage V in the ring brings V² I² / (4 · 5 W) to the radio.

| In the ring stand | Without foil | On nobody | With all the foil |
|---|---|---|---|
| The edges with which each row begins: sixteen lines go up to 1.2 V and down again, 135,000 times a second | -85 dBm, 4 dB below RE102 | -75 dBm, 6 dB above | -115 dBm, 35 dB below |
| The clocks of the screen's links, near 445 MHz, if they wobble in common as far as MIPI allows | -88 dBm, 7 dB below | -86 dBm, 5 dB below | -90 dBm, 9 dB below |

A good hand-held radio still understands -119 dBm. RE102 is what the Army allows its equipment on the ground at a distance of 1 m.

`radio.py` also lists every multiple of the goggle's clocks that falls into a channel of FRS, GMRS, MURS, ships, aircraft in distress, weather radio or satellites. There is one that matters: the ninth
of 27 MHz, on which the thermal core sends its picture, is 243.0 MHz, the distress channel of military aircraft. Those lines run inside the closed housing. By hand, through the rear cover's joint
taken as an open slot, *-114 dBm* get to a radio 0.3 m away.

## A spark

[`spark.py`](spark.py) asks where a spark from a charged person goes (ENV-17): 8 kV by touch, 15 kV through the air. In words: [docs/toughness.md](../../docs/toughness.md#when-a-spark-jumps-over), decisions D-143 and D-144.

```bash
python3 spark.py           # spark.json and docs/assets/img/spark.svg, five seconds
python3 spark.py --test    # the spark against its standard, the ring against a sum by hand, the jump against TI's number
```

**Into an eyepiece.** The ground of every board is joined to the housing at its screws, but the pods stand on coats. To a spark a coat is a capacitor, as it is to a radio's waves. So the current of the standard's spark, 150 pF through 330 ohm, is taken apart into its frequencies and driven through the ring of pins and cable that `radio.py` has found:

| 8 kV by touch | With the foil of D-139 | Without it |
|---|---|---|
| Across the coat in the pins' holes, which gives way at 750 to 1,000 V | 190 to 430 V | 210 to 460 V |
| Across the two coats under the carrier's feet, 1,500 to 2,000 V | 18 to 310 V | 17 to 350 V |
| Along the shields of the screen's cable | 26 to 31 A | 45 to 51 A |
| In common in its plugs | 1.1 to 3.0 V | 2.5 to 6.7 V |
| For so long it is more than the screens understand | 15 to 30 ns | 1,090 to 1,670 ns |
| Into one of its lines | 22 to 60 mA | 50 to 134 mA |

15 kV through the air bring about twice as much, and may pierce the coat in a hole. Then the pin itself takes the current, and 0.24 to 1.6 V are left in the plugs.

**Onto a lid.** Every cover, cap and ring lies on a coat, and so do the heads of its screws. So a lid is charged until the coat under one of the heads breaks, at 750 to 1,000 V. The program looks in the 3D file for what stands nearest behind each, and at how many volts the spark would rather jump there:

| | Nearest behind it | | A spark jumps at |
|---|---|---|---|
| Cap behind the battery socket | The socket's wires | 0.37 mm | 2,060 V |
| Pod cover | C60 of board D | 0.47 mm | 2,470 V. Until board D was laid out again (D-144) 0.20 mm and 1,340 V |
| Button lid | C2 of board F | 0.59 mm | 2,910 V |
| Rear cover | C64 of board B | 0.64 mm | 3,080 V |
| Key plate | C1 of board F | 0.80 mm | 3,660 V |
| Lens cell | The screen | 0.81 mm | 3,680 V |
| Thermal window | The thermal core | 0.82 mm | 3,730 V |
| The other rings, caps and nuts | | 1.3 mm and more | 5,340 V and more |

**Into the battery socket.** That is a study of kicad-spice, [with the board's own copper](../../hw/main-board/main-board.spice/a-spark-on-the-battery-socket/report.md).

**By hand.** The keys are 6 mm of silicone, which holds off over 100 kV. What the field of a spark brings in through the largest opening, an eyepiece's, makes at most *0.1 V* in a line over its ground.

**Guesses that count:** the 0.1 nH that signals and shields share in each plug, as above, and the volts at which a coat gives way. A coat of 0.05 mm fails [at 1,500 to 2,000 V](https://www.finishing.com/69/05.shtml), and the one in the pins' holes, half as thick, is taken at half of that.

## How sure is it

- **The waves:** `--test` compares with textbooks: a plain wave to 0.1 %, an antenna's resistance and field to 3 %, the inductance of a square of wire to 1 %. The ring's sums agree to
  0.1 % with a run in which the capacitor stands among the cells, and what a wave from any direction brings to it, taken from a run in which the ring sends, to 0.1 % with a run of the wave itself.
  With goggle, helmet, head and pack among the cells more than nine in ten of 660 such comparisons agree to 1 %, and the worst is 14 % off.
- **The cells:** one of them always stays free between a pod and the housing. A pod's cover is thinner than a cell and would fall into it, so it moves one cell towards the eye. Cells of 4 mm instead of 8 further out change the ring's currents by at most 10 %, and 80 mm more room round everything by 14 %. At the goggle it matters more, because larger cells
  shrink the gap between lens cell and nose. With 3 mm instead of 2 the highest current without foil falls by *two fifths*, but with the foil by 7 % only. `--face` counts in cells of 3 mm.
  The strip round the battery cable stands at the first clip in these sums. In the middle between the two clips, where it goes, the currents are the same to 3 %.
- **Guesses that count:** what the signals share with the shields in each plug, *0.1 nH*. I-PEX says that [all its shells have many contacts to the board](https://www.i-pex.com/sites/default/files/downloads/pdf/CATALOG_CABLINE-CA_II_E.pdf), but no
  number. The volts at the inputs go with it. Then the losses of the coats, *1 to 5 %*, on which the height of the peak depends, and the *0.01 mm* of air between the carrier's feet and the housing.
- **Left out:** the radio is far away here, its wave plain. The wearer ends at the neck. A whole person is an antenna too, tuned to 70 to 80 MHz, and may bring more to the goggle. The joints between the metal
  parts are closed.
- **To be measured** (Q-85): the ring shows as a dip on a small [network analyser](https://www.nooelec.com/store/test-equipment/analyzers.html?mode=list), $100, with a loop of wire beside the cable, as soon as a pod hangs on
  its pins. With the foil the dip has to go.

## Sources

| What | Where |
|---|---|
| 50 V/m, 2 MHz to 18 GHz, for the Army's equipment on the ground (RS103) | [Naval Postgraduate School](https://apps.dtic.mil/sti/pdfs/AD1065509.pdf), tables 4 and 5 |
| What such equipment may send (RE102): 24 dBµV/m up to 100 MHz, 69 at 18 GHz, 1 m away | [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir5005.pdf) |
| What a MIPI input bears in common: 50 mV up to 450 MHz, 100 above | [TI SN65DPHY440SS](https://www.ti.com/lit/pdf/sllseo9) |
| What the FPGA's MIPI outputs may add in common: 25 mV peak below 450 MHz, 15 mV rms above | [Efinix Ti180](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf) |
| A radio understands 0.16 to 0.35 µV, -116 to -123 dBm | [Motorola R5](https://www.motorolasolutions.com/content/dam/msi/docs/mototrbo/r5/R5-datasheet-na.pdf), [AN/PRC-152A](https://www.l3harris.com/sites/default/files/2020-07/cs_tc_datasheet_falcon-iii-an-prc-152a-wideband-networking-handheld-radio.pdf) |
| Permittivity of a hard coat, 7 to 10 | [finishing.com](https://finishing.com/523/05.shtml) |
| The foil: permeability 102 - 5j at 1 MHz, 80 - 30j at 13.56 MHz, -40 to 125 °C | [TDK](https://www.farnell.com/datasheets/3680536.pdf) |
| The spark: 8 kV by touch, 15 kV through the air, 150 pF, 330 ohm (CS118 of MIL-STD-461G) | [ATEC](https://www.atecorp.com/compliance-standards/mil/cs118), its current over time [by formula](https://core.ac.uk/download/228551475.pdf) |
| How many volts jump over a gap | [Paschen's law](https://pe2bz.philpem.me.uk/Power/-%20HV/Site-101-Information-HV/paschen.htm); TI reckons with [1,500 V over 0.25 mm](https://www.ti.com/lit/pdf/slua368) |
| The inside of a head | [IEEE 1528's values](https://avestia.com/EECSS2016_Proceedings/files/paper/ICBES/109.pdf) |
| The box's walls that swallow waves | Roden and Gedney, Microwave and Optical Technology Letters 27 (2000) |

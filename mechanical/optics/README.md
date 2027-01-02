# Eyepiece ray trace

Designs the lens between each screen and each eye, checks it in two independent programs, and tests how much making error it
survives. Results and what they mean for the goggle: [docs/display-optics.md](../../docs/display-optics.md). The goggle uses
`pancake-21` (D-148). `illuminator.py` does the same job for the infrared lights, `night.py` for the light that the night itself gives:
[docs/low-light.md](../../docs/low-light.md#what-to-expect-at-night). `near.py` puts a weak lens before a camera for hands and maps:
[docs/low-light.md](../../docs/low-light.md#close-work). `sensors.py` holds other cameras against an image tube: [docs/pvs-31a.md](../../docs/pvs-31a.md#in-the-dark).

## Run it

```bash
python3 -m venv ~/optics && ~/optics/bin/pip install -r requirements.txt
cd mechanical/optics
~/optics/bin/python search.py pancake-21 40         # look for a better design for 40 s on four cores
~/optics/bin/python check.py pancake-21             # trace a stored design in Optiland and RayOptics, write results/
~/optics/bin/python check.py pancake-12@20          # the same lens held 20 mm from the eye
~/optics/bin/python tolerance.py pancake-21         # 400 builds with random making errors
~/optics/bin/python tolerance.py --each pancake-21  # one kind of error at a time
~/optics/bin/python ring.py                         # the focus ring's way, and the blur where a turning eye looks
~/optics/bin/python ghosts.py                       # every wrong way of the light through the folded lens, 70 s
~/optics/bin/python drawings.py                     # the four sheets and three STEP files for a lens maker; wants cadquery-ocp too
~/optics/bin/python figures.py layout spots sharpness coverage
~/optics/bin/python lens.py                         # how large, how wide and how fine the two camera lenses draw
~/optics/bin/python illuminator.py --check          # beam, range and eye safety of the three infrared LEDs
~/optics/bin/python night.py --check                # electrons and noise from full moon to clouds, against an image tube
~/optics/bin/python sensors.py                      # how much more light an AN/PVS-31A makes use of than each camera
~/optics/bin/python near.py                         # what is sharp through the open flap, the small hole and the near lens
~/optics/bin/python turn.py                         # how far the picture wanders when an eyepiece is turned
~/optics/bin/python sun.py                          # what the sun does to a screen, and to an image sensor
~/optics/bin/python readymade.py                    # the eyepiece that can be bought, by its data sheet, beside ours and an image tube
```

| File | What it does |
|---|---|
| `trace.py` | Small ray tracer that runs many slightly different lenses at once, for the search, the tolerances, the focus ring and the turned eyepiece |
| `search.py` | Damped least squares from many random starts. `CASES` holds the wanted view, eye relief, length and materials |
| `designs.py`, `designs/*.json` | The prescriptions: radius, aspheric terms, thickness, material and clear radius of every face |
| `check.py`, `results/*.json` | [Optiland](https://github.com/HarrisonKramer/optiland) scores the design; [RayOptics](https://github.com/mjhoptics/ray-optics) traces 45 of the same rays again |
| `tolerance.py` | Off-centre, tilted, wedged, too thick, wrong radius, wrong glass: 400 builds, refocused each time |
| `ring.py` | How far the focus ring moves the lenses for each dioptre, how sharp it is where the eye looks once the ring is set for the middle, how far red and blue stand apart, and at which slant the light leaves the screen |
| `ghosts.py` | The films of a folded lens turn and sort the light by its polarisation, and none of them is perfect. This follows all the ways that get to the eye, and how far out of focus each is. Draws `optics-ghosts.png` |
| `drawings.py` | [`FN-104.pdf`](../parts/FN-104.pdf) and a STEP file of each lens, out of the stored design |
| `lens.py` | The two lenses on sale that are tried in the low-light cameras, by their maker's data sheets. `night.py`, `sensors.py`, `near.py` and `figures.py` take them from here |
| `illuminator.py` | The three infrared LEDs: light on the scene against the camera's picture, range, IEC 62471 eye safety |
| `night.py` | How clean the low-light picture is under a moon, stars and clouds: the sky's measured colours and brightness, the sensor's data, and the gain of the noise reduction from `gateware/docs/simulation.json`. The same for an image tube. And what a warm sensor adds, by the temperatures in `../heat/results.json` |
| `sensors.py` | Our camera, SiOnyx's with its own lens, and Fairchild's sensor, against the same tube. The sum is tried on sharpness that the US Air Force measured through real goggles |
| `near.py` | Blur at every distance through each flap, over the picture and by colour, for three strengths of the near lens. Draws `optics-near.png` |
| `turn.py` | How far the picture wanders when an eyepiece is turned, by the sizes on the drawings of its parts, and what a small camera sees that stands beside its middle |
| `sun.py` | The sun's rays through an eyepiece onto the screen, and through a camera's lens onto the sensor: how hot the spot gets, and how much light one place gets. Draws `optics-sun.png` |
| `readymade.py` | How much contrast fine stripes keep in the eyepiece that can be bought, by its [maker's data sheet](https://cdn.shopify.com/s/files/1/0264/7629/files/DMGXX0103QDNA_Datasheet.pdf?v=1755673169), in ours and in an image tube, and a letter chart through each. Draws `optics-readymade.png` |
| `figures.py` | The other pictures in `docs/assets/img/optics-*.png`. Every ray is traced in Optiland |

## How it works

Rays start at the eye's pupil and run backwards to the screen. That way each view angle is one bundle, and a sharp
eyepiece brings the bundle to one pixel. The score is for a 5 mm pupil (a dim screen at night), once with the eye looking
straight ahead and once with the eye turned to look at the point, which moves the pupil sideways. `pancake-21` is made for what an
eye sees: sharp where it looks, up to 20° aside, and less so the further beside that, at every setting of the focus ring.

**All that stands in the light is in the path of `pancake-21`:** the glass, gel and films before the first lens, the films behind the second, and the
screen's own cover glass, taken to be 0.7 mm thick. That one was missing until 2027-01-01. `pancake-20` had been searched without it, and with it blurs over 2.4 pixels at
20° where 0.8 had been calculated.

Two things are left to the FPGA and not charged to the lens: distortion, and the shift between red, green and blue. Both are
fixed by warping each colour on its own. The spread of wavelengths inside one colour can't be fixed that way, so it counts as blur.

An earlier pancake design scored better than the one kept here and was thrown out: two of its lenses overlapped by 1.9 mm
half way to the rim. The search now measures every gap at four radii, not only at the centre and the rim.

## Designs

| Design | View | Eye relief | Lens to screen | Lens diameter | Glass and plastic |
|---|---|---|---|---|---|
| `eyepiece-40` | 38 x 30° (the two-tube layout's picture) | 22 mm | 28 mm | 30 mm | 28 g |
| `eyepiece-50` | 50° across | 22 mm | 29 mm | 31 mm | 30 g |
| `pancake-12` | 90° across | 12 mm | 10 mm | 34 mm | 6 g |
| `pancake-20`, up to model v0.15.4 | 72° across | 20 mm | 19 mm | 38 mm | 15 g |
| `pancake-21`, the goggle's | 72° across | 20 mm, 19 to the glass before it | 19 mm | 38 mm | 13 g |

`pancake-12` stands in for the modules on sale. It is my own design to their published figures (90°, 12 mm eye relief, 20x,
25 % distortion), because the makers don't publish the prescription. Use it for geometry, not for judging their sharpness: of the contrast of 30 line pairs per millimetre on the screen
(6.7 per degree) this design keeps *91 %* in the middle and the real one [29 %](../../docs/display-optics.md#the-eyepiece-that-can-be-bought). `readymade.py` sets them side by side.

## Blur, in screen pixels (root mean square radius, 5 mm pupil, Optiland)

The eye looks straight ahead, and each lens is focused where 0, 10 and 20° together are sharpest.

| Design | Centre | 10° | 20° | Edge | Fine build, 9 in 10 at 20° | Ordinary build, 9 in 10 at 20° |
|---|---|---|---|---|---|---|
| `eyepiece-50` | 0.9 | 1.4 | 2.4 | 2.7 at 25° | 2.2 | 2.3 |
| `pancake-12` | 0.2 | 0.5 | 0.9 | 2.1 at 45° | 0.9 | 1.3 |
| `pancake-20`, without the screen's glass | 0.2 | 0.8 | 0.8 | 3.4 at 36° | 0.9 | 1.0 |
| `pancake-21` | 0.1 | 0.8 | 1.0 | 6.7 at 36° | 1.1 | 1.2 |

The build columns leave blue out and refocus every build, so they can come out a little below the plain trace.
Fine: lenses within 0.02 mm and 0.05°. Ordinary: 0.05 mm and 0.10°. The full limits are at the top of `tolerance.py`.

**What a wearer does is something else:** the ring is set until the middle is sharp, and then the eye turns. So both folded lenses once more with the screen's glass, the way `ring.py` counts, for the screen's green and red light:

| Blur in pixels | Straight ahead | 10° | 15° | 20° | 30° | 36° |
|---|---|---|---|---|---|---|
| `pancake-21`, the eye turns to look there | 0.1 | 0.7 | 0.7 | 1.8, and 1.0 once it refocuses by 0.3 dioptres | | |
| `pancake-21`, seen from the corner of the eye | | 0.6 | 0.7 | 1.5 | 3.2 | 4.7 |
| `pancake-20`, the eye turns to look there | 0.2 | 0.4 | 1.6 | 3.4, and 1.0 once it refocuses by 0.5 dioptres | | |
| `pancake-20`, seen from the corner of the eye | | 0.5 | 1.0 | 2.4 | 5.8 | 11 |

The ring moves the lenses by 0.23 mm for a dioptre: from -1, where it stands in the middle, 0.71 mm towards the screen for -4 and 0.66 mm away from it for +2.

## The films, and the light that goes astray

A folded lens works by polarisation. On the right way the light from the screen passes the half mirror, comes back from the reflecting film, comes back from the half mirror, and then the film lets it through.
The screen's light is not polarised. So half of it would pass the film the first time it gets there, and go straight to the eye, blurred. A second polariser between the screen and the half mirror stops
that. Up to model v0.15.4 we had forgotten it: for each part of light on the right way 2.6 parts would have come on wrong ones.

| From the eye to the screen | What it does |
|---|---|
| Glass, 0.7 mm, and gel | Closes the eyepiece |
| Linear polariser | Takes up what the next film lets through by mistake, and the light of one's own face, which that film would mirror |
| Reflecting polariser | Mirror for one direction of the light, window for the other |
| Quarter-wave film | Makes straight polarisation round, and round polarisation straight |
| Lens 1, half mirror, lens 2 | Cemented, all of COP, so that nothing between the two stacks turns the light |
| Quarter-wave film, linear polariser, quarter-wave film | The second polariser. Its last film takes out what the screen's face throws back |
| Lens 3, the screen | |

`ghosts.py` walks backwards from the eye, lets every face and film send a part of the light the wrong way, and adds up each way that brings more than 20 millionths of the right light. White beside black in a
checkerboard of 4 x 4 fields over the whole picture:

| *Calculated* | White to black |
|---|---|
| With films that are on sale, and a half mirror as smooth as glass | *49 to 1* |
| The same on a turned face with a roughness of 3 nm, as the drawing asks, of 5 or of 7 | *38, 27 or 19 to 1* |
| Quarter-wave films made for 137 nm instead of 147 | *66 to 1* |
| Without the third quarter-wave film | *33 to 1* |
| Without the linear film on the eye's side | *21 to 1* |
| Each film 2° askew instead of 0.5 | *44 to 1* |
| Lenses that turn the light by 10 or by 20 nm instead of 5 | *38 or 22 to 1* |
| A lens of polycarbonate behind the half mirror, 40 nm | *27 to 1* |
| Without the second polariser, as up to v0.15.4 | *3 to 1* |

- **The face under the half mirror decides most.** The light comes back from it inside the plastic. So its turning marks scatter 33 times as much as they would on a face to the air: *6 %* of the light for a roughness of 7 nm,
  1.2 % for 3. For turned COP one maker names [6 to 8 nm](https://www.apollooptical.com/feeds/service/zeonex), another [5 at best](https://syntecoptics.com/wp-content/uploads/2019/11/hrdt-wp.pdf). The drawing asks for 3, and leaves it to the maker to polish the face, or to level the marks with a clear coat before the mirror goes on (Q-117).
- **A bright lamp leaves no second picture.** The strongest wrong ways spread a point over 6° and more to every side. One is sharper, 0.4° to every side: between the screen and its own glass, *0.4 %* of the light. Beside a lamp of half a degree
  the veil has at most *45 millionths* of the lamp's brightness.
- **8.5 % of the screen's light gets to the eye.** [An eighth](https://www.eurekalert.org/news-releases/1033555) is the most that such a lens can do.
- **Held against a bench** (`--test`): in a [folded path measured at UCF](https://api.creol.ucf.edu/Publications/17161.pdf) 6.3 and 7.1 % of the light went straight through. With the films named there the program finds 6.4.

| What goes in | | From |
|---|---|---|
| Linear film | 92.6 % of the right direction, 25 millionths of the wrong one | [XP42HE](https://www.edmundoptics.fr/document/download/539309) |
| Reflecting film | 0.05 % of the wrong direction gets through | [3M IQP-E](https://multimedia.3m.com/mws/media/1934763O/3m-image-quality-polarizer-enhanced-3m-iqp-e-data-sheet.pdf?fn=3M-IQP-E-Technical-DS.pdf) |
| Quarter-wave film | 147 nm at 560 nm, two films 4 nm apart | [WP140HE](https://www.edmundoptics.com.tw/document/download/510888) |
| Coated lens face, bare film, bare glass | 0.5, 5 and 4 % thrown back | Handbook |
| The screen | *10 %* thrown back, half of it no longer polarised | *Guess*. With 30 % it is 33 to 1 |

## When an eyepiece is turned

To focus, the lens cell FN-103 turns in its pod, and the lenses turn with it. `turn.py` traces `pancake-21` with one piece of it after the other a little aside, and puts together 100,000 goggles from the
sizes on the drawings: the bore in the cell to its thread, the lens in its bore, the thread to the lands beside the O-ring that the cell turns about, and each lens's own middle to its rim. *0.05 mm* are left
to whoever makes the lenses' rims.

| *Calculated* | Half of all | Nine in ten | At most | Front pair pushed to its place: half | Nine in ten | At most |
|---|---|---|---|---|---|---|
| One eye's picture runs on a circle with a radius of | 0.19° | 0.31° | 0.68° | 0.03° | 0.03° | 0.04° |
| Up and down between the eyes, once both were turned by 1 dioptre | 0.24° | 0.58° | 2.23° | 0.03° | 0.07° | 0.12° |
| The same after 2 dioptres | 0.28° | 0.65° | 2.55° | 0.03° | 0.08° | 0.13° |
| The same after 3 dioptres, nearly a whole turn | 0.07° | 0.17° | 0.68° | 0.01° | 0.02° | 0.04° |

- **Only the front pair counts.** 35 thousandths of a degree for each 0.01 mm that it sits aside, more than ten times as much as for the field lens. The picture goes the other way than the lens.
- **Leaning hardly matters:** 0.1° makes 0.02° at most.
- **At most** means that every size stands at its limit, all towards the same side in one eye and to the other in the other. Nobody will ever build that one.

The pair is pushed to its place within 0.01 mm by photographs: [`calibration/centre.py`](../../calibration/README.md) (D-127).

**The small camera that takes them doesn't stand quite behind the middle** either, and neither does an eye. `turn.py` traces what it sees from 1 mm beside it:

| The ring stands at | The whole picture shifts by | Places 20° from the middle besides | At 28° | At 36° |
|---|---|---|---|---|
| 0 dioptres | 0.003° | 0 to 0.01° | 0 to 0.04° | 0.01 to 0.06° |
| -1 dioptre | 0.06° | 0.02° | 0.04 to 0.05° | 0.03 to 0.12° |
| -4 dioptres | 0.23° | 0.03 to 0.05° | 0.07 to 0.13° | 0.1 to 0.41° |

The shift is 0.057° for every dioptre, because the picture then stands as near as the dioptres say. So a goggle is measured with both rings at infinity, and `centre.py` reckons with a cross that drifts while the ring is turned.

## When the sun looks in

`sun.py` sends the rays of the sun's disc through `pancake-21` from the eye's side, the way they are traced here anyway, and counts what lands in each square of 0.01 mm of the screen: for seven places of the focus and for the sun up to 40° off the
axis. The light goes into the screen's layers, and they hand the heat down to the silicon. What comes of it:
[docs/display-optics.md](../../docs/display-optics.md#the-sun-in-an-eyepiece).

| What goes in | | From |
|---|---|---|
| The sun on a face that looks at it, a clear day | 1,000 W/m², *43 %* of it visible, *45 %* infrared; a disc of 0.53° that wanders 15° in an hour | Handbook |
| What a folded lens lets through | An eighth, less *a fifth* for its films | [Measured against the limit](https://www.eurekalert.org/news-releases/1033555), *estimate* |
| Colour filters over the light-giving layers of a screen on silicon | About 2 µm, on 1 µm of [sealing layers](https://patents.google.com/patent/US11950486); [the light-giving layers](https://ksp.etri.re.kr/ksp/article/file/63875.pdf) themselves 0.3 µm | Papers and patents on such screens. *Conductivities estimated*, 0.15 to 0.2 W/mK |
| Below them | 6 µm of wiring, 0.5 mm of silicon | *Estimate* |

- **All visible light is taken up in the colour filters.** That is the worst place for it: the light-giving layers below them get only *4 °C* warmer.
- **Held against what is known to burn** (`--test`). A camera's viewfinder, a screen on silicon behind a lens of 18.8 mm, comes out four times as warm as ours, and one with a plain lens and a screen on glass, as in older headsets,
  *500 °C*. Users of the first kind write of a [dark patch or line](https://www.xdcam-user.com/tag/viewfinder/page/2) after seconds.
- **A pancake like those on sale** (`pancake-12`) has a narrower front: *1,100 times* sunlight in place of 1,900, and *7 °C* in place of 13.
- **The cameras.** At f/1.0 the sun's picture is as bright with either lens, and the smaller it is, the better silicon spreads its heat.

## What it does not cover yet

- **The screen's light at a slant.** At the picture's edge it has to leave the screen at 41° from straight ahead, and a lens of this size can't do without it. How dark and how blue the screen
  is there no maker says. The first one on the bench will show it (Q-116).
- **Film flatness.** The polariser film works as a mirror here: 1 arcminute of ripple in it moves a ray by 2.5. To stay under
  half a pixel the film has to be flat to about 0.3 arcminutes (0.1 mrad).
- **Stress in the three lenses**, which turns the light's polarisation. The drawing allows 10 nm for each piece. Whether a maker of diamond turned COP gets there, he has to say.
- **Light that the lenses' rims and the cell throw about**, and heat. Both are small: the rims are black, and the focus ring makes up for what the heat moves.

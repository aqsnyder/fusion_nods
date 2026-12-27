# Eyepiece ray trace

Designs the lens between each screen and each eye, checks it in two independent programs, and tests how much making error it
survives. Results and what they mean for the goggle: [docs/display-optics.md](../../docs/display-optics.md). The goggle uses
`pancake-20` (D-29). `illuminator.py` does the same job for the infrared lights, `night.py` for the light that the night itself gives:
[docs/low-light.md](../../docs/low-light.md#what-to-expect-at-night). `near.py` puts a weak lens before a camera for hands and maps:
[docs/low-light.md](../../docs/low-light.md#close-work). `sensors.py` holds other cameras against an image tube: [docs/pvs-31a.md](../../docs/pvs-31a.md#in-the-dark).

## Run it

```bash
python3 -m venv ~/optics && ~/optics/bin/pip install -r requirements.txt
cd mechanical/optics
~/optics/bin/python search.py pancake-20 40         # look for a better design for 40 s on four cores
~/optics/bin/python check.py pancake-20             # trace a stored design in Optiland and RayOptics, write results/
~/optics/bin/python check.py pancake-12@20          # the same lens held 20 mm from the eye
~/optics/bin/python tolerance.py pancake-20         # 400 builds with random making errors
~/optics/bin/python figures.py layout spots sharpness coverage
~/optics/bin/python lens.py                         # how large, how wide and how fine the two camera lenses draw
~/optics/bin/python illuminator.py --check          # beam, range and eye safety of the three infrared LEDs
~/optics/bin/python night.py --check                # electrons and noise from full moon to clouds, against an image tube
~/optics/bin/python sensors.py                      # how much more light an AN/PVS-31A makes use of than each camera
~/optics/bin/python near.py                         # what is sharp through the open flap, the small hole and the near lens
~/optics/bin/python turn.py                         # how far the picture wanders when an eyepiece is turned
~/optics/bin/python sun.py                          # what the sun does to a screen, and to an image sensor
```

| File | What it does |
|---|---|
| `trace.py` | Small ray tracer that runs many slightly different lenses at once. Only the search and the tolerance test use it |
| `search.py` | Damped least squares from many random starts. `CASES` holds the wanted view, eye relief, length and materials |
| `designs.py`, `designs/*.json` | The prescriptions: radius, aspheric terms, thickness, material and clear radius of every face |
| `check.py`, `results/*.json` | [Optiland](https://github.com/HarrisonKramer/optiland) scores the design; [RayOptics](https://github.com/mjhoptics/ray-optics) traces 45 of the same rays again |
| `tolerance.py` | Off-centre, tilted, wedged, too thick, wrong radius, wrong glass: 400 builds, refocused each time |
| `lens.py` | The two lenses on sale that are tried in the low-light cameras, by their maker's data sheets. `night.py`, `sensors.py`, `near.py` and `figures.py` take them from here |
| `illuminator.py` | The three infrared LEDs: light on the scene against the camera's picture, range, IEC 62471 eye safety |
| `night.py` | How clean the low-light picture is under a moon, stars and clouds: the sky's measured colours and brightness, the sensor's data, and the gain of the noise reduction from `gateware/docs/simulation.json`. The same for an image tube. And what a warm sensor adds, by the temperatures in `../heat/results.json` |
| `sensors.py` | Our camera, SiOnyx's with its own lens, and Fairchild's sensor, against the same tube. The sum is tried on sharpness that the US Air Force measured through real goggles |
| `near.py` | Blur at every distance through each flap, over the picture and by colour, for three strengths of the near lens. Draws `optics-near.png` |
| `turn.py` | How far the picture wanders when an eyepiece is turned, by the sizes on the drawings of its parts |
| `sun.py` | The sun's rays through an eyepiece onto the screen, and through a camera's lens onto the sensor: how hot the spot gets, and how much light one place gets. Draws `optics-sun.png` |
| `figures.py` | The other pictures in `docs/assets/img/optics-*.png`. Every ray is traced in Optiland |

## How it works

Rays start at the eye's pupil and run backwards to the screen. That way each view angle is one bundle, and a sharp
eyepiece brings the bundle to one pixel. The score is for a 5 mm pupil (a dim screen at night), once with the eye looking
straight ahead and once with the eye turned to look at the point, which moves the pupil sideways.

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
| `pancake-20` | 72° across | 20 mm | 19 mm | 38 mm | 15 g |

`pancake-12` stands in for the modules on sale. It is my own design to their published figures (90°, 12 mm eye relief, 20x,
25 % distortion), because the makers don't publish the prescription. Use it for geometry, not for judging their sharpness.

## Blur, in screen pixels (root mean square radius, 5 mm pupil, Optiland)

| Design | Centre | 10° | 20° | Edge | Fine build, 9 in 10 at 20° | Ordinary build, 9 in 10 at 20° |
|---|---|---|---|---|---|---|
| `eyepiece-50` | 1.5 | 1.6 | 2.3 | 2.3 at 25° | 2.2 | 2.3 |
| `pancake-12` | 0.6 | 0.7 | 1.0 | 2.1 at 45° | 0.9 | 1.3 |
| `pancake-20` | 0.2 | 0.8 | 0.8 | 3.3 at 36° | 0.9 | 1.0 |

The build columns leave blue out and refocus every build, so they can come out a little below the plain trace.
Fine: lenses within 0.02 mm and 0.05°. Ordinary: 0.05 mm and 0.10°. The full limits are at the top of `tolerance.py`.

## When an eyepiece is turned

To focus, the lens cell FN-103 turns in its pod, and the lenses turn with it. `turn.py` traces `pancake-20` with one piece of it after the other a little aside, and puts together 100,000 goggles from the
sizes on the drawings: the bore in the cell to its thread, the lens in its bore, the thread to the lands beside the O-ring that the cell turns about, and each lens's own middle to its rim. *0.05 mm* are left
to whoever makes the lenses' rims.

| *Calculated* | Half of all | Nine in ten | At most | Front pair pushed to its place: half | Nine in ten | At most |
|---|---|---|---|---|---|---|
| One eye's picture runs on a circle with a radius of | 0.17° | 0.29° | 0.67° | 0.02° | 0.03° | 0.03° |
| Up and down between the eyes, once both were turned by 1 dioptre | 0.22° | 0.53° | 2.20° | 0.03° | 0.06° | 0.10° |
| The same after 2 dioptres | 0.25° | 0.60° | 2.51° | 0.03° | 0.07° | 0.12° |
| The same after 3 dioptres, nearly a whole turn | 0.07° | 0.16° | 0.67° | 0.01° | 0.02° | 0.03° |

- **Only the front pair counts.** 31 thousandths of a degree for each 0.01 mm that it sits aside, five times as much as for the field lens. The picture goes the other way than the lens.
- **Leaning hardly matters:** 0.1° makes 0.02° at most.
- **At most** means that every size stands at its limit, all towards the same side in one eye and to the other in the other. Nobody will ever build that one.

The pair is pushed to its place within 0.01 mm by photographs: [`calibration/centre.py`](../../calibration/README.md) (D-127).

## When the sun looks in

`sun.py` sends the rays of the sun's disc through `pancake-20` from the eye's side, the way they are traced here anyway, and counts what lands in each square of 0.01 mm of the screen: for seven places of the focus and for the sun up to 40° off the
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

- **Ghosts.** A pancake lens leaks a little light straight through, which shows as a faint second image of bright lamps.
  That depends on the polariser films, not on the rays.
- **Film flatness.** The polariser film works as a mirror here: 1 arcminute of ripple in it moves a ray by 2.5. To stay under
  half a pixel the film has to be flat to about 0.3 arcminutes (0.1 mrad).
- **Stress in the polycarbonate lens**, which can turn the polarisation and add to the ghost. A low-stress optical polymer or
  glass would replace it in a production design.
- The screen's cover glass (it moves the focus by about 0.2 mm) and heat.

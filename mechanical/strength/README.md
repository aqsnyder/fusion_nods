# Strength under water, in an aircraft's hold, in a fall and in a truck

Finite elements on every machined part that keeps water out or carries a load, and a formula for the windows. Results and what they mean for the
goggle: [docs/toughness.md](../../docs/toughness.md#strength). The levels are ENV-2, ENV-4, ENV-8 and ENV-10 in [the requirements](../../docs/requirements.md#toughness).

## Run it

```bash
python3 -m venv ~/fem && ~/fem/bin/pip install gmsh scikit-fem pypardiso manifold3d numpy scipy matplotlib pillow requests
~/fem/bin/python mechanical/strength/strength.py                     # everything, about seven minutes: results.json and docs/assets/img/strength.png
~/fem/bin/python mechanical/strength/strength.py housing "pod body"  # some of them, printed only
~/fem/bin/python mechanical/strength/vibration.py                    # what rings, and how hard it is shaken: "Vibration" below
```

It reads the shapes from `mechanical/parts/*.step` and the units around them from Onshape, with the same access as `mechanical/onshape/`. gmsh needs `libGLU.so.1` (`libglu1-mesa`).
It works on two parts at a time; four need more than 16 GB of memory.

## The loads

| Load | Value | From |
|---|---|---|
| 20 m of water | 0.2 MPa from outside on everything it reaches | ENV-2 |
| Aircraft's hold | 0.0825 MPa from inside: 18.8 kPa outside at 12,192 m, and the 101.3 kPa the goggle was closed with inside | ENV-4 |
| A fall | 500 g on the mass of both pods, 117 g, from twelve directions, with the pod carrier's screws held | *Estimate* for a stop within a millimetre or two |
| Mount stopped dead | 75 g on the whole goggle, 445 g, with the mount shoe held | ENV-8 |

## How it works

- **Where the water gets to is not marked by hand.** The whole unit is drawn into cells of 0.3 mm, a ball of 0.45 mm radius rolls round it from outside, and every face it reaches gets the pressure. A forgotten
  hole would show up as a wet inside. A cell belongs to the part its middle is in, so it makes no difference in which order Onshape lists the parts.
- **Neighbours hand on what they catch.** The water on a window, a plug or a cover pushes the part it leans on, where the two touch.
- **Only what touches carries.** How far each face stands from its neighbour is measured in the model. A cover's rim stands 0.05 mm from the wall and leans on it only once it has moved that far.
- **Faces may lift off.** A cover rests on the housing's edge without being glued to it: where it would be pulled, it lets go. In an aircraft's hold it hangs on its screws, and its edges press on the housing.
- **Quadratic tetrahedra** from gmsh, 1 to 1.8 mm, finer at fillets, solved by scikit-fem.
- **The stress in the tables** leaves out the highest thousandth of the metal. A sharp inner edge has no highest stress in this kind of sum: the finer the mesh, the higher it gets.
- **"Times"** is the yield stress divided by that stress: 276 MPa for 6061-T6, 503 MPa for 7075-T6. For the windows it is the stress glass may carry for good: 25 MPa for germanium, 100 MPa for sapphire, *a third to
  a fifth* of what breaks it.

## Results, model v0.14

`results.json` holds all of them, with the place of the highest stress printed on the way. The weakest is the battery tray, 2.4 times, calculated without the help of its lid. Next are the bottom cover, 3.2 times, and
the battery lid, 4.8 times, both in an aircraft's hold. The mount bridge starts to bend at 360 g downwards.

## Vibration

`vibration.py`, about four minutes, asks at which frequencies the goggle rings and how hard its thermal core and its metal are then shaken (ENV-10). It writes `vibration.json` and `docs/assets/img/vibration.png`.

| | |
|---|---|
| Bodies | The sensor head with both cameras, 328 g, and two pods, 58.5 g each. Mass, centre and inertia from Onshape. Bridge and mount shoe count as if they moved along, which makes the frequencies a little too low |
| Springs | The mount bridge, held at its shoe. The pod carrier, held at its screws and pressed on the housing. The housing where the bridge stands on it. Each loaded with 1 N and 1 N mm in every direction |
| Boards | Plates of *22 GPa* with *2.5 mg/mm²* of components, held flat for 2 mm round each screw. Outline and screws from `mechanical/ecad`. Soft pads would only help and are left out |
| Truck | 0.015 g²/Hz from 10 to 40 Hz, falling to 0.00015 at 500 Hz, 1.04 g rms: method 514.8, category 4, US highway truck, up and down. Used for all three directions. The bends of the curve are from memory; the total agrees with [a test report](https://www.EAC.gov/sites/default/files/voting_system/files/TR-PR075783-02_Environmental_Testing_Report.pdf) |
| Shaker | 0.04 g²/Hz from 20 to 1000 Hz, then 6 dB less per octave up to 2000 Hz, 7.7 g rms: category 24, [general minimum integrity](https://www.desolutions.com/?p=2651), the bends from memory too |
| Night sights | 5 to 55 Hz with 0.381 mm to each side: [MIL-PRF-49064](https://NightVisionEquipmentEmittedReflec.emilspec.com/MIL-PRF-49064/page5.html), for the AN/TVS-5 |
| Damping | *Each resonance rises to 25 times*, the worse end of what bolted metal does. At 10 times the core gets *15 to 18 g* on the shaker in place of 24 to 28, and hardly less in a truck |

The helmet mount and the helmet are left out, both far softer than the goggle; so are the play of the pods on their pins, and that the bodies bend a little themselves, above some 1000 Hz.

## What it leaves out

- **O-rings, screws and glue.** That the rings stay squeezed is judged from how far the covers bow: at most 0.2 mm, along the wall that the ring presses on, not away from it.
- **Fatigue, corrosion and faults in the metal.** Each load comes once.
- **A real fall.** 500 g is a steady push, not a blow. How far the goggle may fall is worked out from it by hand: until its metal yields the carrier takes up *0.34 to 0.87 J*, depending on the direction, and that much both pods bring along after
  0.3 to 0.75 m. Straight onto an eyepiece it is everything but that pod that has to be stopped, 386 g, and by one side of the carrier: *0.4 J* or 0.1 m. From 0.3 m on the pod then closes its gap of 2 mm and strikes the rear cover.
  That blow is not calculated.
- **The cells in the pack** only as a stop for the lid, 0.18 mm away from it.
- **Any test.** Nothing has been built.

# Strength under water, in an aircraft's hold and in a fall

Finite elements on every machined part that keeps water out or carries a load, and a formula for the windows. Results and what they mean for the
goggle: [docs/toughness.md](../../docs/toughness.md#strength). The levels are ENV-2, ENV-4 and ENV-8 in [the requirements](../../docs/requirements.md#toughness).

## Run it

```bash
python3 -m venv ~/fem && ~/fem/bin/pip install gmsh scikit-fem pypardiso manifold3d numpy scipy matplotlib pillow requests
~/fem/bin/python mechanical/strength/strength.py                     # everything, about seven minutes: results.json and docs/assets/img/strength.png
~/fem/bin/python mechanical/strength/strength.py housing "pod body"  # some of them, printed only
```

It reads the shapes from `mechanical/parts/*.step` and the units around them from Onshape, with the same access as `mechanical/onshape/`. gmsh needs `libGLU.so.1` (`libglu1-mesa`).
It works on two parts at a time; four need more than 16 GB of memory.

## The loads

| Load | Value | From |
|---|---|---|
| 20 m of water | 0.2 MPa from outside on everything it reaches | ENV-2 |
| Aircraft's hold | 0.0825 MPa from inside: 18.8 kPa outside at 12,192 m, and the 101.3 kPa the goggle was closed with inside | ENV-4 |
| A fall | 500 g on the mass of both pods, 116 g, with the pod carrier's screws held | *Estimate* for a stop within a millimetre or two |
| Mount stopped dead | 75 g on the whole goggle, 443 g, with the mount shoe held | ENV-8 |

## How it works

- **Where the water gets to is not marked by hand.** The whole unit is drawn into cells of 0.3 mm, a ball of 0.45 mm radius rolls round it from outside, and every face it reaches gets the pressure. A forgotten
  hole would show up as a wet inside.
- **Neighbours hand on what they catch.** The water on a window, a plug or a cover pushes the part it leans on, where the two touch.
- **Faces may lift off.** A cover rests on the housing's edge without being glued to it: where it would be pulled, it lets go. In an aircraft's hold it hangs on its screws.
- **Quadratic tetrahedra** from gmsh, 1 to 1.8 mm, finer at fillets, solved by scikit-fem.
- **The stress in the tables** leaves out the highest thousandth of the metal. A sharp inner edge has no highest stress in this kind of sum: the finer the mesh, the higher it gets.
- **"Times"** is the yield stress divided by that stress: 276 MPa for 6061-T6, 503 MPa for 7075-T6. For the windows it is the stress glass may carry for good: 25 MPa for germanium, 100 MPa for sapphire, *a third to
  a fifth* of what breaks it.

## Results, model v0.11

`results.json` holds all of them, with the place of the highest stress printed on the way. The weakest is the battery tray, 2.4 times, calculated without the help of its lid. Next are the bottom cover in an
aircraft's hold, 3.2 times, and the battery lid under water, 4.3 times. The mount bridge starts to bend at 352 g downwards.

## What it leaves out

- **O-rings, screws and glue.** That the rings stay squeezed is judged from how far the covers bow: at most 0.19 mm, along the wall that the ring presses on, not away from it.
- **Fatigue, corrosion and faults in the metal.** Each load comes once.
- **A real fall.** 500 g is a steady push, not a blow, and the carrier's reserve in a fall is worked out from it by hand.
- **Vibration.** No natural frequencies yet (ENV-10).
- **The cells in the pack** only as a stop for the lid, 0.175 mm away from it.
- **Any test.** Nothing has been built.

# A rifle in front of the goggle

Can the goggle's camera look through a red dot sight, and what does that ask of rifle and shooter? Results and how to set up a rifle: [docs/aiming.md](../../docs/aiming.md). Requirements:
[AIM-1 to AIM-7](../../docs/requirements.md#aiming).

## Run it

```bash
pip install numpy manifold3d
python3 mechanical/aiming/aim.py             # writes docs/viewer/rifle.glb
python3 mechanical/aiming/aim.py --check     # for each height of the sight: how the head is held, the room, what comes through
```

It needs `docs/viewer/goggle.glb` and `helmet.glb`, so after a change to the model run `mechanical/onshape/export.py` and `mechanical/helmet/helmet.py` first.

## How it works

The camera takes the eye's place behind the sight: level with the eye, 84 mm ahead of it. For each height of the sight, and for each of two sights, the check turns the head in steps of 5° forward, towards the rifle and to the side, and
puts the camera on the sight's axis every time. It keeps the postures in which the cheek is on the stock and nothing touches, and takes the one nearest to upright. The same is done for a bare eye, to compare.

| Printed | Means |
|---|---|
| Head tipped, leaned, turned | The posture found |
| Where the dot stands | In degrees from the middle of the camera's picture, and where the picture's edges are |
| Room | From sight and rifle to the goggle, the nearest pair named |
| What comes through the sight | In full light, and down to half of it; how blurred the sight's rim is |
| Heat | How much of the thermal lens's light the sight takes away, and how far heat and low light are apart at 10 to 100 m |

It ends with the number of things that don't fit, and with an error if there are any.

## Where the numbers come from

At the top of `aim.py`, each marked: **[V]** from a maker or a manual, **[E]** my estimate. Heights of sights, the rail, and the sizes and windows of the EOTech EXPS3 and the Aimpoint Micro T-2 are published. The stock's shape, how deep it
presses into the cheek and how far the eye stays behind the receiver are estimates.

Rifle and sights are simple shapes in their outer sizes, not any maker's drawing. The head is the NIOSH medium headform by tprestero ([NIH 3D 3DPX-015142](https://3d.nih.gov/entries/3DPX-015142), CC BY 4.0), as in
[`mechanical/helmet/`](../helmet/README.md).

## What it leaves out

- **One head, one rifle.** A longer neck or a stock with a riser changes the posture, not the principle.
- **Recoil.** The goggle keeps at least 47 mm from the sights checked here. A rifle scope needs the eye 25 to 100 mm behind it, so it can't be used through the goggle ([why](../../docs/aiming.md)).
- **The dot itself.** How bright it may be before it blooms is a matter of the sensor and the exposure (AIM-4), to be tried on the bench.

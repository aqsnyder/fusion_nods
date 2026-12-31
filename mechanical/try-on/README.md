# The printed goggle

STL files of a goggle to try on before any metal is cut (Q-32). What to print, how it goes together and what to find out with it:
[docs/try-on.md](../../docs/try-on.md).

```bash
python3 mechanical/try-on/tryon.py            # write stl/, pieces.json and docs/viewer/try-on.glb: a quarter of a minute
python3 mechanical/try-on/tryon.py --check    # is all of that as old as the model, printable, the goggle's outside, and can it be put together?
python3 mechanical/try-on/bambu.py try-on     # slice it, write try-on.3mf and plates.json: half a minute
python3 mechanical/try-on/bambu.py --check    # is the project made of these files?
cd mechanical/views && node draw.mjs --sets   # the three pictures
```

It needs `numpy` and `manifold3d`, like the [helmet](../helmet/README.md), and `bambu.py` needs Docker: it runs Bambu Studio itself, from
[LinuxServer's image](https://hub.docker.com/r/linuxserver/bambustudio). The order after a change to the goggle: `export.py`, `helmet.py`, `tryon.py`, `bambu.py`, the pictures.
If a number in one of the page's two tables has changed, copy the table that the script prints into the page: the checks compare them.

| File | What it holds |
|---|---|
| `tryon.py` | The pieces, their weight, the check |
| `stl/` | The files to print, in mm, as they lie on the bed |
| `pieces.json` | Size, weight and nickels of each piece, weight and balance of the whole, what one sees through the hole, and with which sight the dot comes into it |
| `bambu.py` | Which piece goes on which plate and with which settings, here and for the [first camera's stand](../camera-stand/README.md). Without a name it makes and checks both |
| `try-on.3mf` | The project for Bambu Studio and a Bambu Lab X1 Carbon. Its settings are the printer's own standard ones but for walls, infill and supports, which each piece has for itself |
| `plates.json` | Time and plastic of each plate, Bambu Studio's warnings, and which files the project is made of |

## How the pieces are made

- **From the goggle's 3D file.** Each piece is a few of the goggle's own parts in one, with every hollow filled that the outside reaches only through openings under 5 mm. So the outside is the real one, and nothing has to be drawn twice.
- **Filled in steps of half a millimetre.** In deep corners, round the camera barrels for example, small steps show. They stand inside the real outline.
- **Carrier and eyecups** are the goggle's own parts as they are. The flaps have a longer barrel, which fills the place of their spring, and a bore for an M3 screw. The shoe's four holes are countersunk.
- **The caps for the day** are no part of the goggle's model. They are drawn round the eyecup that the 3D file has, so a new eyecup gets new caps, and the real goggle takes the same ones (D-133). `HOOKS` in `tryon.py` is how far their bead reaches behind the eyecup's widest ring.
- **The lens snout is cut flat below,** 1.75 mm, so that the head stands on its underside while it prints.
- **A small rib under the spot light** is not in the goggle either. Without it the light's barrel would begin in mid-air.
- **The nickels' slots** are 0.6 mm wider than a coin. Screw holes are 2.2 mm for M2.5 and 2.6 mm for M3, which cut their own thread, and end at least 0.5 mm beyond the screw's tip.
- **The hole to look through** runs from the eye to the camera's window. It leans by half a degree, because the cameras stand 62 mm apart and the eyes are drawn at 64.
- **Weights** are counted with PLA at 1.24 g/cm³ and TPU at 1.21, printed solid. *The screws are taken as 10 g.*

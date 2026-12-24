# The first camera's stand

Printed parts that hold the first camera, its lens and a Raspberry Pi for the trial at night (Q-12, Q-34). What to print, how it goes together and how to focus:
[docs/bench.md](../../docs/bench.md#the-lens-on-the-camera).

```bash
python3 mechanical/camera-stand/stand.py             # write stl/, pieces.json and docs/viewer/camera-stand.glb: a few seconds
python3 mechanical/camera-stand/stand.py --check     # closed, printable, and does everything fit that goes in, on or round them?
python3 mechanical/try-on/bambu.py camera-stand      # slice it, write camera-stand.3mf and plates.json: half a minute, needs Docker
python3 mechanical/try-on/bambu.py --check           # is the project made of these files?
cd mechanical/views && node draw.mjs --stands        # the two pictures
```

It needs `numpy` and `manifold3d`, like the [printed goggle](../try-on/README.md). If a number in one of the page's two tables has changed, copy the table that the script prints into the page: the checks compare them.

| File | What it holds |
|---|---|
| `stand.py` | The shapes, their numbers with where each comes from, and the check |
| `stl/` | The files to print, in mm, as they lie on the bed |
| `pieces.json` | Size and weight of each, and how much further in the lens can go than it has to |
| `camera-stand.3mf` | The project for Bambu Studio and a Bambu Lab X1 Carbon: rings and cap in layers of 0.12 mm, the stand in 0.2 |
| `plates.json` | Time and plastic of each plate, Bambu Studio's warnings, and which files the project is made of |

## What it goes by

- **Any camera with a CS mount fits:** a 1"-32 thread, and the sensor 12.526 mm behind the mount's face. The ring reaches 3.6 mm into it.
- **The lens** is drawn from its maker's data sheet, which is among the pictures of [the offer](https://www.aliexpress.us/item/3256808493002556.html): M16 x 0.5, 3.84 mm from the sensor to its rear end, 29.95 mm to its front, a head of 20 mm. The places
  of its thread and its cone are measured on that drawing. Both kinds, 8.45 and 5.1 mm, are taken as alike.
- **Threads.** The outer one is printed 0.15 mm smaller all round than its nominal size, the tripod's 1/4"-20 as much larger. The lens's M16 x 0.5 is too fine to print, so it cuts its own.
- **The Raspberry Pi** is drawn in the [case of the starter kit](https://thepihut.com/products/highpi-pro-5s-case-for-raspberry-pi-5), 101 x 67 x 42 mm. The slot for the camera's cable is above its network socket, so that end faces the camera. Without a case the board goes on
  four 2.8 mm holes, 49 x 58 mm apart.
- **Printing.** Nothing needs supports: the hole in the stand has a pointed roof, and what gets wider in the ring does so by 45 degrees.

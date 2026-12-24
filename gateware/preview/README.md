# What the goggle would show

`preview.py` gives the raw pictures of a real IMX585 to the [model of the FPGA](../model) and writes what the eye would see through the eyepiece: with the goggle's noise reduction, tone curve and
lens map. A camera module, a lens and a Raspberry Pi 5 are enough for that, so the night picture can be judged before the FPGA's kit is bought
([what to buy first](https://aqsnyder.github.io/fusion_nods/bench.html#what-to-buy-first)). It is there to answer Q-12, Q-34, Q-78 and Q-87.

**State, 2026-12-24: tried on made-up pictures only.** No camera has been bought.

## Taking the pictures

The camera stands still in the dark, on [a printed stand](https://aqsnyder.github.io/fusion_nods/bench.html#the-lens-on-the-camera) that also holds its lens, and nothing much moves before it. The IMX585 needs its [public driver](https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/); how it gets onto a Raspberry Pi, its
author shows for [a camera of his own](https://github.com/will127534/StarlightEye/wiki/StarlightEye-Quick-Start-Guide). The driver's own version has a
[switch for the high conversion gain](https://patchew.org/linux/20250810220921.14307-1-will@willwhang.com/20250810220921.14307-5-will@willwhang.com), which is off at first and has to be on:
without it the camera's own noise is much higher than the 0.7 electrons that the goggle is laid out for.

```bash
# On the Raspberry Pi: once with the cap on the lens, once open. A second is 250 MB, so it goes into the memory, not onto the card
rpicam-raw -t 1000 --mode 1928:1090:12:U --framerate 60 --shutter 16000 --gain 32 -o /dev/shm/dark.raw
rpicam-raw -t 1000 --mode 1928:1090:12:U --framerate 60 --shutter 16000 --gain 32 -o /dev/shm/night.raw
```

That is the sensor's mode with 2 x 2 pixels added, as in the goggle at night, 12 bits unpacked, and a gain at which an electron should give *about 16* steps. `preview.py` measures how many it gives.

InnoMaker's [manual](https://github.com/INNO-MAKER/CAM-IMX585/blob/main/CAM-IMX585-Mono-Color-User-Manual.pdf) calls this mode of its camera "cropped". So look first whether the picture shows as much of the room as one of
3856 x 2180 pixels. If it shows only the middle, it is the wrong mode, and the public driver has to go in instead of the maker's own.

## Looking at them

```bash
pip install numpy pillow                                                    # and ffmpeg for the film
python3 preview.py dark.raw --covered                                       # black level, the camera's own noise, and its pattern (Q-87)
python3 preview.py night.raw --black 200 --card 900,500,60,60 --film        # the black level it found, and where a grey card is in camera.png
```

The pictures go into a folder beside the file, `night-goggle`.

| | |
|---|---|
| `goggle.png` | What the eye sees: 72 x 45 degrees with the long lens, 72 x 50 with the short one |
| `middle.png` | The middle of it, with every pixel of the screen |
| `goggle.mp4` | The same at 60 pictures a second. Moving grain looks finer than the grain of a single picture. Look at it in a dark room on a dim monitor |
| `one.png` | A single picture without noise reduction |
| `camera.png` | The mean of all pictures as the camera sends them, to find the card in it |

It says besides how many electrons a pixel gets in each picture, and for every brightness how far the signal stands above the noise: in one picture, averaged, and as shown. The middle one is to be held against
[what to expect at night](https://aqsnyder.github.io/fusion_nods/low-light.html#what-to-expect-at-night). The card's electrons say whether lens and sensor let through as much light as we calculated: at 10 mlux from a
small bulb *6 to 8*.

`--lens short` for the lens that is sold as "4 mm"; without it `preview.py` takes the picture for that of the one sold as "6 mm" ([the two lenses](https://aqsnyder.github.io/fusion_nods/low-light.html#the-lens)). Any
other: `--lens 7 --shorter 0.13` for one of 7 mm that draws 13 % smaller at 36 degrees than one that keeps lines straight. Pictures that were exposed for two or four pictures' time, as the goggle does while the head
is still: `--exposed-for 4`.

**What it can't show** is a head that moves: there is no motion sensor beside this camera. That is [simulated](https://aqsnyder.github.io/fusion_nods/picture-path.html#by-starlight).

## Its trial

`python3 preview.py --trial` makes such files itself, in a minute and a half: a quarter moon and starlight over the simulation's night scene, from a camera whose gain, noise and black level aren't what the goggle is laid out for, with
pixels that differ and some that flicker. `preview.py` has to find gain and noise within 3 and 5 %, and it does within 1. The workflow `gateware` runs it.

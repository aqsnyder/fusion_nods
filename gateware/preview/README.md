# What the goggle would show

`preview.py` gives the raw pictures of a real IMX585 to the [model of the FPGA](../model) and writes what the eye would see through the eyepiece: with the goggle's noise reduction, tone curve and
lens map. A camera module, a lens and a Raspberry Pi 5 are enough for that, so the night picture can be judged before the FPGA's kit is bought
([what to buy first](https://aqsnyder.github.io/fusion_nods/bench.html#what-to-buy-first)). It is there to answer Q-12, Q-34, Q-78 and Q-87.

`outside.py` runs on the Raspberry Pi and takes those pictures. It is worked from a phone and shows the result there. **[How an evening with it goes](https://aqsnyder.github.io/fusion_nods/evening.html).**
It also finds out, by day, which two of several lenses draw alike enough for one goggle: that is `alike.py`.

**State, 2026-12-24: both tried with a made-up camera only.** None has been bought.

## `outside.py`, on the Raspberry Pi

```bash
python3 outside.py                                      # then http://<address of the Raspberry Pi>:8000 on a phone in the same network
python3 outside.py --look evenings/2027-01-07           # at home, on any computer: only what was taken that evening
python3 outside_trial.py                                # its trial, four minutes
```

It needs `numpy` and `Pillow`, and works the camera by `rpicam-raw`, so any driver will do that this program can use and that adds 2 x 2 pixels. InnoMaker's sends 1928 x 1090 of them,
[Kurokesu's](https://github.com/Kurokesu/imx585-rpi-driver) and [StarlightEye's](https://github.com/will127534/imx585-v4l2-driver) 1920 x 1080, and it takes either. The one in Raspberry Pi's kernel 6.18 adds none:
[which system to take](https://aqsnyder.github.io/fusion_nods/evening.html#at-home-before). By itself it looks

- for the driver's [switch for the high conversion gain](https://patchew.org/linux/20250810220921.14307-1-will@willwhang.com/20250810220921.14307-5-will@willwhang.com), which is off at first, and turns it on. Without it the camera's own noise is much
  higher than the 0.7 electrons in each of the four pixels that the goggle is laid out for. If the driver has no such switch, the noise that it measures from the first pictures says which it is
- whether the mode with 2 x 2 pixels added shows as much as the one with every pixel. InnoMaker's [manual](https://github.com/INNO-MAKER/CAM-IMX585) calls it "cropped", the driver that it comes from adds pixels
- which gain the goggle's program would set in that light, by the same rule as [`light.c`](../../firmware/app/light.c). Where that would be less than 4 it exposes for so much shorter instead:
  in its quiet mode the sensor has no gain below 3.2, and the driver would give that without a word
- whether it is dark under the cap: more gain must not make those pictures brighter

| In `evenings/2027-01-07/` | |
|---|---|
| `dark/` | Without light: a good second at the highest gain (`1.raw`), three and a half of longer exposures (`4.raw`), and `dark.json` with black level, noise and pattern for every gain. If it was taken twice, that of 21:05 lies in `dark-210512/` |
| `02-meadow-long-1/` | The second place of the evening, called "meadow", with the long lens no. 1 |
| `1.raw`, `4.raw` in it | 50 pictures of 1/60 s, as the goggle takes them while the head moves, and 40 of four times that, as while it is still. 400 MB together |
| `about.json` | Lens, gain, black level, time, the sensor's temperature, and what wasn't as it was asked for |
| `halves.npy`, also in `dark/` | The mean of every other picture, and that of those between, for `alike.py` |
| `1-all.jpg`, `1-middle.jpg`, `4-all.jpg`, `4-middle.jpg`, `seen.json` | What the goggle would show: 20 points to a degree, and the middle with 40. They are made by the goggle's own noise reduction, tone curve and lens map, but without its screen's pixels in between, which makes a difference of about 1 in 255 |

**Sharpness** is the edges of one picture multiplied with those of the next. Noise is never twice the same and falls out, so the number can be trusted also where the single picture is all grain. The camera's own pattern and its stuck
pixels are always the same: they are known from the pictures without light and taken off. Edges count in proportion to the light around them, so that a lamp's flicker doesn't matter. Where nothing stands out of the noise there is no
number. The best so far, which the page's percent are of, is forgotten with another lens, after new pictures without light, and by "Sharpness anew".

**Which lenses are alike:** `alike.py` compares each further lens of a kind with the first one at the same place. It lays one picture on the other in some hundred patches and finds by how much it is larger, turned and shifted, and then
holds the edges at the five places of sharpness against each other. Where only one of the two has edges that stand out of the noise it says "under 40" or "over 250". By hand: `python3 alike.py evenings/2027-01-07/01-window-long-1
evenings/2027-01-07/02-window-long-2`. On the simulation's night scene the size was right to 0.1 % between 4 % smaller and 9 % larger, with either kind of lens, from a quarter moon up, with the camera turned by 2 degrees in between,
and while lamps flickered with the mains. The sharpness was right to 10 % by day and under flickering lamps, and to 20 % at a quarter moon. Where the size isn't sure to 0.15 % it says nothing.

`outside_trial.py` puts a made-up `rpicam-raw` in place of the real one. It behaves as [its source](https://github.com/raspberrypi/rpicam-apps/blob/main/apps/rpicam_raw.cpp) says and as cameras do: too dark at the start and black not yet where it belongs, now and then a
picture lost, pixels that flicker, once unplugged. For the lit room its lamps flicker 120 times a second. The trial then does what a thumb would, also in the wrong order and with the cap forgotten, and compares every number on the page
with what is known. After that it does the same once more in short, with a camera that sends 1920 x 1080 pixels. The workflow `gateware` runs it.

## Taking pictures by hand

The camera stands still in the dark, and nothing much moves before it.

```bash
# On the Raspberry Pi: once with the cap on the lens, once open. A second is 250 MB, so it goes into the memory, not onto the card
rpicam-raw -t 1000 --mode 1928:1090:12:U --framerate 60 --shutter 16500 --gain 32 -o /dev/shm/dark.raw
rpicam-raw -t 1000 --mode 1928:1090:12:U --framerate 60 --shutter 16500 --gain 32 -o /dev/shm/night.raw
```

That is the sensor's mode with 2 x 2 pixels added, as in the goggle at night, 12 bits unpacked, and a gain at which an electron should give *about 16* steps. `preview.py` measures how many it gives.
Where the driver has 1920 x 1080 instead, `rpicam-raw` takes that by itself, being the nearest, and `preview.py` tells by the file's length which it is. The goggle reads 1082 rows, one more at the top and at the bottom than the eye sees.
In place of the two that are missing then, those beside them count twice.
It leaves out the first 8 pictures of each file, because by Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf) (page 44) the sensor isn't steady before.

## `preview.py`, on any computer

```bash
pip install numpy pillow                                                    # and ffmpeg for the film
python3 preview.py dark.raw --covered                                       # black level, the camera's own noise, and its pattern (Q-87)
python3 preview.py night.raw --black 200 --card 900,500,60,60 --film        # the black level it found, and where a grey card is in camera.png
python3 preview.py evenings/2027-01-07/02-meadow-long-1 --film              # a place from outside.py: lens and black level are known
python3 preview.py evenings/2027-01-07/02-meadow-long-1 --exposed-for 4     # the same as while the head is still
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
pixels that differ and some that flicker. The quarter moon comes with 1928 x 1090 pixels, the starlight with 1920 x 1080. `preview.py` has to find gain and noise within 3 and 5 %, and it does within 1. The workflow `gateware` runs it.

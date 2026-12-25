---
title: An evening outside
nav_order: 8.6
---

# An evening outside
{: .no_toc }

**Is the night picture good enough, and through which lens?** The first camera answers that on one dark evening, before anything dearer is bought ([what to buy first](bench.md#what-to-buy-first)). It stands on
[its printed stand](bench.md#the-lens-on-the-camera) with a Raspberry Pi behind it, and a phone works both. Soon after each picture the phone shows what the goggle would make of it, so it can be held against what your own
eyes see there.

{: .guess }
Written on 2026-12-24 and tried with a made-up camera only. No camera has been bought. System and driver as they were on 2026-12-25.

1. TOC
{:toc}

## What the phone shows

![Two pictures of the phone. On the left what the camera sees now, with five numbers in it, and below it the buttons for lens, place and pictures. On the right the picture that the goggle would show, with buttons for the two lenses](assets/img/bench/evening.png)

**On the left, what the camera sees now.** The numbers say how sharp it is at five places, in percent of the best so far. A tap on the picture shows only its middle, enlarged. Under it stands how much light the very middle
gets, in the same electrons as [our table for the night](low-light.md#what-to-expect-at-night): *5* at a quarter moon, *1* in clear starlight, *0.2* under clouds.

**On the right, what the goggle would show.** A tap on the picture changes to the same place through the other lens. One button changes between a head that moves and one that is still, for which the camera exposes four times as
long. The other shows only the middle, with every pixel. Both pictures here are of the simulation's night scene.

Outside, the page and its pictures are dim red, so that your eyes stay used to the dark. Turn the phone's own brightness down as well. At home the pictures are grey, as the goggle shows them.

## At home, before

1. **Print and put together** [ring, stand and cap](bench.md#the-lens-on-the-camera). Print the ring that fits once for each lens, so that every one stays in a ring of its own. Then changing the lens takes a minute, also with cold fingers.
2. **Put an older system on the memory card:** [Raspberry Pi OS of December 4, 2025](https://downloads.raspberrypi.com/raspios_arm64/images/raspios_arm64-2025-12-04/), the file that ends in `.img.xz`, as a custom image in Raspberry Pi
   Imager. InnoMaker's driver [comes ready-made for one kernel only](https://github.com/INNO-MAKER/CAM-IMX585), 6.12.47, and this is [the last system that has it](https://downloads.raspberrypi.com/raspios_arm64/release_notes.txt). The newest
   one has kernel 6.18, with [a driver of its own](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/drivers/media/i2c/sony-starvis2.c) that reaches for this camera too, but can't add 2 x 2 pixels as the goggle does.
   [The Imager sets no name and no Wi-Fi](https://github.com/raspberrypi/rpi-imager/issues/1389) in such an image, so the first start wants a monitor and a keyboard. **It also offers to update the software: skip that,** and tell the system to
   stay with its kernel:

   ```bash
   sudo apt-mark hold linux-image-rpi-2712 linux-image-rpi-v8
   uname -r                                                # has to say 6.12.47+rpt-rpi-2712
   ```

3. **Install the camera's driver** by [its manual](https://github.com/INNO-MAKER/CAM-IMX585/blob/main/raspberry_pi_driver/UserManual.md): the ready-made one, then the runtime package, because the system's own camera programs don't know this
   sensor. For the mono camera the line in `config.txt` is `dtoverlay=imx585,mono`. After a new start `rpicam-hello --list-cameras` has to name it, with 1928 x 1090 among its modes.
   For a camera from Kurokesu it is [their driver](https://github.com/Kurokesu/imx585-rpi-driver) instead, which comes as a package together with the camera programs. That one has 1920 x 1080, and our program takes either.
4. **Get our program.** It is about 1 MB, without the rest of this project. Everything that it needs is in that system already:

   ```bash
   git clone --depth 1 --filter=blob:none --sparse https://github.com/aqsnyder/fusion_nods
   cd fusion_nods && git sparse-checkout set gateware && cd gateware/preview
   python3 outside.py
   ```

5. **Try all of it in a room.** A phone in the same Wi-Fi opens `http://raspberrypi.local:8000`, or whatever name the Raspberry Pi has. Then as outside, from step 2 on. Where it is light the program exposes for a shorter time, down to 1/60,000 of a
   second. Dim the lamps until you hardly see anything, and it shows what it is for.
   The program looks after three things by itself and says so on the page if they aren't right: that the camera's quiet mode is on, that its small pictures show as much as the large ones, and that it is dark under the cap.
6. **Give it a network of its own,** because there is none in the field, and let the program start by itself:

   ```bash
   cd ~/fusion_nods/gateware/preview
   (crontab -l 2>/dev/null; echo "@reboot cd $PWD && python3 outside.py >> outside.log 2>&1") | crontab -
   sudo nmcli connection add type wifi ifname wlan0 con-name goggle ssid goggle mode ap wifi.band bg connection.autoconnect-priority 10 ipv4.method shared \
        wifi-sec.key-mgmt wpa-psk wifi-sec.pmf 1 wifi-sec.psk 'at least eight characters'
   sudo reboot
   ```

   From then on the Raspberry Pi leaves the Wi-Fi at home alone. The phone joins the network `goggle`, stays in it although it has no internet, and opens <http://10.42.0.1:8000>,
   [the address that it always has there](https://fedoramagazine.org/internet-connection-sharing-networkmanager/). Don't leave out `pmf 1`: without it [the network doesn't come up](https://github.com/raspberrypi/trixie-feedback/issues/29) on Raspberry Pi
   OS Trixie, which this system is.
   `sudo nmcli connection modify goggle connection.autoconnect no` and a new start bring the Wi-Fi at home back.
7. **Once from the power bank,** for half an hour. If the Raspberry Pi starts anew by itself, the bank is too weak.

## Which two belong together

A goggle needs two lenses that [draw alike](picture-path.md#which-lens-fits): to 3 % the longer ones, to 8 % the shorter ones, and their maker allows 5 % either way. That is why there are
[three of each kind](bench.md#what-to-buy-first). To choose the two takes no dark evening, only a window:

1. **The camera on its tripod looks out,** at dusk or on a dull day, at houses or bare trees 30 m away or more, rather through the open window than through the pane. In sunshine even the shortest exposure is too long, and the page says
   "still too bright".
2. **Cap on, "Pictures without light"**, once.
3. **Call the place "window", and take it through each lens in turn,** each focused anew and with its own number on the page. The camera stays where it is. If it gets a nudge of a degree or two, that does no harm.
4. **Read what it says below the picture.** From the second lens on: by how much it draws larger or smaller than the first one, and how sharp it is beside it at the five places. Above that the verdict, such as
   *"No. 1 and no. 3 draw alike to 0.5 %, good enough for one goggle, which takes 3 %."* "Under 40" at a place means that this lens shows nothing sharp there where the first one does, "over 250" the other way round, and "?" that there is
   nothing to see.

In [the trial](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/preview/README.md) it found a made-up lens of 2.3 % more size right to 0.1 %. A lens that is softer than the others on one side is worse than one that draws a
little larger, so look at the sharpness first.

## What to take along

- Camera, stand and Raspberry Pi, put together, and the other lens in its ring
- A tripod, or a table
- A power bank with USB-C that gives 3 A at 5 V. *10,000 mAh last about four hours*
- The cap, and kitchen foil in case it isn't dense
- A page of newspaper and a torch, to focus
- A cloth, in case dew settles on the lens
- A red light for your hands, and a second person to photograph

## Which evening

| Evening | Light | |
|---|---|---|
| **January 5 to 9, and January 25 to February 9** | No moon. A clear sky gives starlight, clouds give next to nothing | The one that decides. Away from street lamps |
| January 14 to 16, and February 13 to 15 | Half a moon | Shows whether our figures are right: the picture should be clean |

New moon is on 2027-01-07 and 2027-02-06, half a moon on 2027-01-15 and 2027-02-14.

## Outside

1. **Set up and switch on.** After a minute the network `goggle` is there. Choose the lens on the page and its number, if you have several of a kind.
2. **Cap on, "Pictures without light".** Half a minute, and before focusing, because the cap could turn the lens. Once an evening is enough, and once more at the end, when the camera has been on for hours (Q-87).
3. **Cap off, focus** on the newspaper, 12 m away and lit by the torch. Tap the picture for its middle, then turn the lens slowly until the number has gone through 100 and falls again, and back to where it was 100. "Sharpness anew"
   forgets an older best. Now look at the whole picture: if one side comes to its 100 at another turn of the lens than the other, the camera sits tilted, and
   [a strip of paper](bench.md#the-lens-on-the-camera) evens it out.
4. **Torch off.** Give the place a name that says what the sky is like, such as "meadow clouds". **"Take this place"**: ten seconds, in which nothing may move and
   the phone faces you. On a dark night the camera sees its light on the ground.
5. **The other lens.** Leave the tripod where it is, change the ring, choose the lens on the page, focus again, take the same place again.
6. **Look at both** on the phone, and up at the same view with your own eyes. It takes about a minute until a picture is ready. The next one can be taken meanwhile.
7. **"Switch the Raspberry Pi off"**. When its light has turned from green to red, unplug it.

## What to photograph

| Place | What it shows |
|---|---|
| A meadow with the edge of a wood, half of it sky | The picture that all our figures are for |
| A person 50 and 100 m away, standing still | At what distance somebody can be told from a bush |
| Branches, wires or a fence against the sky | How sharp each lens is, in the middle and at the sides |
| Under trees | The darkest there is |
| A lit window or a street lamp in the picture | Halos and ghosts in the lens |
| At home: an evenly lit white wall | How much darker the lens is towards the edge (Q-100) |

## At home, after

The Raspberry Pi, back in the Wi-Fi at home, shows the evening on any computer with a large monitor, at `http://raspberrypi.local:8001`:

```bash
cd ~/fusion_nods/gateware/preview
python3 outside.py --look evenings/2027-01-07 --port 8001
```

For a closer look one place goes onto that computer with its raw pictures, 400 MB. It needs Python with `numpy` and `pillow`, `ffmpeg` and a copy of this repository. Windows, macOS and Linux all have `scp`:

```bash
scp -r <name>@raspberrypi.local:fusion_nods/gateware/preview/evenings/2027-01-07/02-meadow-long-1 .
python3 gateware/preview/preview.py 02-meadow-long-1 --film
```

On a dim monitor in a dark room the film comes closest to the look through the goggle, because grain that moves looks finer than in a single picture.
What [`preview.py`](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/preview/README.md) says about light and noise belongs beside the [table of what we expect](low-light.md#what-to-expect-at-night).

## What it decides

| Question | How this evening answers it |
|---|---|
| Is the night picture good enough (Q-12)? | The meadow in starlight, beside what your own eyes see |
| Which two of a kind belong into one goggle (Q-34)? | [A window at home](#which-two-belong-together), before the evening |
| 8.45 or 5.1 mm (Q-34, D-97)? | The same place through both. The longer one shows more detail and gathers 2.7 times the light from each thing, the shorter one shows 4 to 5 degrees more of the height |
| Would a narrower and brighter picture be worth more (Q-78)? | The step from the shorter to the longer lens shows what a narrower picture brings. One of 12.5 mm would bring *2.2 times* the light once more, and a picture of 47 x 30 degrees |
| Does the camera have a pattern of its own when it is warm (Q-87)? | The pictures without light at the start and at the end |
| Does the darker edge disturb (Q-100)? | The white wall, and any picture with sky in its corners |

If starlight looks too poor even through the longer lens, that is worth knowing before the kit, the screens and the Boson are paid for. Then [SiOnyx's camera](low-light.md) is the next thing to try, or a narrower view.

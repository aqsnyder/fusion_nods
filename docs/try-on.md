---
title: Printed goggle to try on
nav_order: 10.75
---

# A printed goggle to try on

Thirteen files for a 3D printer make a goggle with the real one's outside, weight and balance, and nothing inside. It answers what no
calculation can, before any metal is cut (Q-32): does it fit your face, your helmet and your mount, and do you get behind a red dot
sight with it?

![The printed goggle on a head with helmet and mount, with the eight things to find out](assets/img/try-on/worn.png)

{: .guess }
A script makes the files from the 3D model and checks them. Nobody has printed them yet.

Two things differ from the real goggle. **A hole runs along each low-light camera's line,** so you see through it straight ahead. And
**slots take US nickels,** [5.00 g each](https://www.usmint.gov/learn/coin-and-medal-programs/coin-specifications), until it weighs 438 g and hangs on the helmet as the real one will.

## What to print

[`try-on.3mf`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/try-on/try-on.3mf) is a project for Bambu Studio, laid out for a Bambu Lab X1 Carbon with a 0.4 mm nozzle: four plates, ten and a half hours and 310 g of plastic in all.
Every piece has its settings in it. Choose your build plate and your filaments, slice, and print.

| Plate | What is on it | Time | Plastic |
|---|---|---|---|
| 1. Head, chin and pods | `head.stl`, `chin.stl`, `pod.stl` twice | 5 h 01 min | 186 g of PLA |
| 2. Small pieces | `carrier.stl`, `bridge.stl`, `shoe.stl`, `plug.stl`, `flap-hole.stl`, `flap-near.stl`, `camera-ring.stl` | 1 h 50 min | 42 g of PLA |
| 3. Battery pack | `pack.stl` | 2 h 47 min | 63 g of PLA |
| 4. Eyecups and their caps, soft | `eyecup.stl` twice, `day-cap.stl` twice | 1 h 00 min | 21 g of TPU |

- **Begin with plate 2.** It shows whether shoe, screws and rods fit, before the long one runs.
- **PLA does for all but the eyecups and their caps.** It goes soft in a hot car.
- **Plate 4 needs TPU of hardness 95A or 85A,** from the [spool holder behind the printer](https://wiki.bambulab.com/en/x1/manual/switch-from-ams-to-spool-holder): the AMS [takes only harder kinds](https://wiki.bambulab.com/en/knowledge-sharing/tpu-printing-guide). Without soft eyecups
  the pods' hard rims stand 18 mm before your eyes.
- **The goggle's pieces are solid,** at 100% infill. Then 37 nickels are enough. With less infill it takes more of them: there is room for 53. The battery pack may be as hollow as you like, it has room for 150.

For any other printer with a 0.4 mm nozzle and 180 mm of bed, the same pieces are in [`stl/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/try-on/stl), in millimetres, and lie the right way up. Print them in 0.2 mm layers.

| File | What it is | Copies | On the bed, mm | Solid, g | Supports |
|---|---|---|---|---|---|
| `head.stl` | Sensor head | 1 | 104 x 51 x 29 | 87 | no |
| `chin.stl` | Chin, below the head | 1 | 96 x 32 x 12 | 23 | no |
| `carrier.stl` | Pod carrier | 1 | 100 x 36 x 12 | 7 | yes |
| `bridge.stl` | Mount bridge | 1 | 37 x 56 x 38 | 16 | yes |
| `shoe.stl` | Mount shoe | 1 | 31 x 40 x 9 | 6 | yes |
| `plug.stl` | Battery plug | 1 | 26 x 18 x 31 | 4 | yes |
| `pod.stl` | Pod | 2 | 44 x 49 x 33 | 38 each | no |
| `eyecup.stl` | Eyecup, of TPU | 2 | 44 x 44 x 21 | 5 each | no |
| `day-cap.stl` | Cap for an eyepiece by day, of TPU | 2 | 47 x 60 x 12 | 6 each | no |
| `flap-hole.stl` | Flap with the 1.5 mm hole | 1 | 27 x 33 x 8 | 1 | yes |
| `flap-near.stl` | Flap of the near lens | 1 | 27 x 33 x 9 | 2 | yes |
| `pack.stl` | Battery pack | 1 | 108 x 37 x 99 | 119 | yes |
| `camera-ring.stl` | Ring for an endoscope | 1 | 19 x 19 x 10 | 2 | no |

![All thirteen files as they lie on the printer's bed, beside a nickel](assets/img/try-on/bed.png)

What else it takes:

| Part | Number | Where |
|---|---|---|
| Screw M2.5 x 6, pan head | 6 | Bridge on the head, and one behind each pod |
| Screw M2.5 x 8, countersunk | 6 | The carrier's front on the head, shoe on the bridge |
| Screw M3 x 8, pan head | 2 | The carrier's rear on the head |
| Screw M2.5 x 16, countersunk | 4 | Chin under the head |
| Screw M3 x 25, pan head | 2 | Hinges of the flaps |
| Steel rod, 3 mm thick, 100 mm long | 2 | The pods slide on them |
| US nickels | 112 | 37 in the goggle, 75 in the pack: three rolls |
| Cord, 4.8 mm thick, 400 mm long | 1 | Stands in for the battery cable |
| Hook and loop, a lanyard, tape | | Pack on the helmet, goggle on the helmet, nickels in their slots |

### The helmet and the mount

You can put the goggle together, weigh it and hold it to your face without them. The rest needs both, and so does the finished goggle. So buy the helmet that you mean to wear, once: the print then answers for exactly that one.

| | Which | Price, 2026-12-24 |
|---|---|---|
| Helmet of the model | Ops-Core FAST SF, size L, for 56 to 59 cm round the head. Ballistic | [$2,081](https://shop.gentexcorp.com/ops-core-fast-sf-high-cut-helmet-system/), about four weeks |
| Its sister without ballistic protection | [FAST Bump (SF) Super High Cut](https://tnvc.com/shop/ops-core-helmet-fast-bump-sf-super-high-cut-helmet-non-ballistic/). It takes the same mount. *That its shell has the same shape nobody says in so many words* | $517 to $621, in stock |
| Mount | Wilcox L4 G24 with its low breakaway base | [$489](https://shop.gentexcorp.com/wilcox-g24-nvg-breakaway-helmet-mount/) in tan, [$516 to $551](https://tnvc.com/shop/wilcox-l4-g24-mount-w-low-profile-breakaway-base/) in other colours |
| Shoe | Wilcox 51700G01 | [$57](https://www.hcctac.com/products/bnvd-dovetail-shoe), in stock |

## How it goes together

The screws cut their own thread into the plastic. Turn them in slowly, and stop when the head sits.

![The printed goggle taken apart, with its screws, rods and nickels](assets/img/try-on/apart.png)

1. **Nickels:** 21 on edge into the trough under the head, 16 flat into the four pockets of the chin. A strip of tape keeps them from rattling.
2. **Chin** under the head: four M2.5 x 16 from below.
3. **Carrier** on the head: two M2.5 x 8 in front, two M3 x 8 behind. If a rod doesn't pass its holes, clear them with a 3.2 mm drill.
4. **Pods** between the carrier's lugs, the side with the slots ahead, both rods through everything. A drop of glue holds the rods in the outer lugs, not in the pods. An M2.5 x 6 in the small boss behind each pod presses on the upper rod
   and holds the eye spacing. Then the eyecups. Their soft rim gives way when a screwdriver has to get to that screw again.
5. **Bridge** on the head: four M2.5 x 6.
6. **Flaps** on the bridge's two ears, one M3 x 25 each: the one with the small hole on the right, the ring for the near lens on the left. Tighten the screw until the flap stays where you put it.
7. **Shoe** on the bridge: four M2.5 x 8. If you have the real shoe already, use that one: whether its four holes fit is the first answer.
8. **Plug** into the socket under the shoe, from behind. The cord goes into its elbow and, at its other end, into the pack. If the plug is loose, a strip of tape holds it.
9. **Weigh it.** 438 g with the plug. A nickel more or less is 5 g; the pods have slots for twelve more. Laid across a ruler's edge it should balance 14 mm ahead of the head's flat rear side, which is 67 mm ahead of your eyes. The real one: 66.
10. **Pack:** 19 nickels into each of its four tubes, 18 into the last, with crumpled paper below and above, so that they sit in the middle, and tape over the top. It should weigh 438 g, the real one 437. Hook and loop go on its hollow side.
11. **Lanyard** through the eye beside the shoe and to the helmet. The printed dovetail carries the weight; it is not made for a fall.
12. **Caps** on the eyecups, tied to each other by a cord through their tabs. The real goggle needs the same ones by day, because its eyepieces would draw [the sun on the screens](display-optics.md#the-sun-in-an-eyepiece). If an eyecup sits loose, a drop of superglue holds it.

## What to find out

Numbers 1 to 8 are those of the first picture. Helmet and mount in the model are known to *2 or 3 mm*, and the head is one medium head ([how](mechanical.md#on-the-helmet)).

| | What | How | The model says |
|---|---|---|---|
| 1 | Room to the brim | Measure from the highest point of a pod to the helmet's edge, with the brim where you wear it | *13 mm* |
| 2 | Eyecups and nose | Set the pods so that you see a round picture through both holes, and read the distance between their middles. Both eyecups should touch all round and no hard rim the nose | *2.3 mm* to the nose at 64 mm, *1.5* at 62, nothing left at 58 |
| 3 | Height of the mount | Where its slide stands when you look through the middle of both holes, and how much is left in both directions, up and down and fore and aft | Within its travel with the brim 13 to 25 mm above the eyebrow |
| 4 | The shoe | Do its four holes meet the bridge's, does it lock in the mount, how much does it rock | Holes *25.4 x 19.5 mm* apart |
| 5 | The plug | Pull it with two fingers from the side, bare and with gloves | *3 mm* between bridge and mount, 6.5 mm to pull |
| 6 | Flipping it up | Slowly, all the way: does anything touch, does the cord follow | *5 mm* at the start, *16 mm* at the top |
| 7 | Weight | Half an hour with the pack, half an hour without it | Nearly a quarter less pull than an AN/PVS-31A |
| 8 | Buttons | Find all three blind and with gloves, press each for a second. Does the goggle move? Do you ever touch two at once? | 12 mm apart, their caps 6.2 mm wide (Q-95) |
| 9 | Caps by day | Press both on and pull them off by their tabs, with gloves and without looking. Do they stay on when you run? | *6 to 16 N* pull one off here, *3 to 7 N* from the real eyecups, which are softer |

Try it with your glasses on too: there are *20 mm* between eye and lens.

**On a cold evening** it can tell one thing more: whether the glass before the eyes stays clear when its wearer sweats. That takes a round piece of window glass, 37 mm, in an eyepiece, a resistor and a 9 V battery (Q-110 in the [open questions](open-questions.md)). Its keys can go into the freezer under a spray bottle, to see whether gloved hands free them from ice (Q-111).

## Behind a rifle

**Unloaded, magazine out, chamber checked twice.** This is what the model knows least about: your cheek, your stock, your sight. It says how far the rifle stays from the goggle and how the head is held
([which height](aiming.md#which-height)).

![The goggle behind a rifle with a red dot sight](assets/img/exploded/aiming.png)

1. **Look for the dot through the right hole.** The camera's lens will stand in that hole. So a dot that you see there, in the middle of the sight's window, the camera will see too.
2. **The hole is the harder test.** It shows 6° round its middle; the camera sees 36° to the side and 24° up. With the hole your head has to point straight at the target. The model finds a way to hold it with a sight at *2.91 inches*
   (leaned 20° to the stock) and at *2.26 inches* (tipped forward 5° as well), none with a lower one. The camera finds the dot at every height.
3. **For the camera's own view** `camera-ring.stl` takes a [USB endoscope of 8 mm](https://www.mouser.in/new/dfrobot/dfrobot-endoscope-inspection-camera/) into the right window, with its lens where the goggle's will be, 83 mm ahead of the eye. It sees about 70°, nearly as much as the goggle. Leave the right
   pod off for its cable, and let the telephone film while you shoulder the rifle.
4. **Write down for each sight and height:** does the dot come, how is the neck, where does the stock meet the cheek, how much room is left between rifle and chin? The model says *47 mm* at 2.91 inches, *29* at 2.26, *21* at 1.93 and *13* at 1.57.
5. **Do it from the left shoulder as well.** The buttons stand on that side.

## What it can't tell

- **Anything about the picture, heat, water or strength.** The pieces are plastic and solid. Don't run with it on.
- **Whether the folded flexes fit** (Q-71). For that the real, hollow housing has to be printed: its STEP file is in [`mechanical/parts/`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/parts).
- **Another face.** One head answers for one wearer.

## Where the answers go

| Answer | Place |
|---|---|
| The shoe's holes and height | `shoe_pitch`, `shoe_depth` and `shoe_screws` in [`layout.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/onshape/layout.py) (Q-32) |
| Brim, mount and the room between | [`helmet.py` and `mount.py`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/helmet), then their check again. A few millimetres are taken up by the bridge, a small part |
| Buttons and flip | Q-95 and D-84 |
| Caps too tight or too loose | `HOOKS` in [`tryon.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/try-on/tryon.py): how far their bead reaches behind the eyecup's widest ring, now 0.4 mm |
| Sight, height, cheek | [What is still a guess](aiming.md#what-is-still-a-guess) about aiming |

After a change to the model, [`tryon.py` and `bambu.py`](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/try-on) make the files again. Their checks compare them with the model on every pull request: closed, printable, no layer in the
air, the goggle's outline from the side, from ahead and from above to 0.5 mm, no two pieces in one place at 58, 64 and 72 mm eye spacing, a free way for every piece, screw and screwdriver, room for the nickels, weight and balance.

---
title: Aiming with a gun
nav_order: 10.7
---

# Aiming with a gun

For hunting, with the goggle down and through the gun's own sight. Aaron, 2026-12-22, about a red dot on a rifle: "this is the one I
care about the most". Requirements: AIM-1 to AIM-7. Decisions: [D-59, D-64 and D-69](decisions.md).

| Sight | With the goggle down |
|---|---|
| **Red dot on a rifle** | **Works.** The camera looks through the sight instead of your eye. Every usual mount height lines up, from 1.57 to 2.91 inches above the rail |
| Red dot on a pistol | Should work the same way: the camera sees a window held at arm's length as your eye does. Not modelled yet |
| Iron sights | Through the flap with its small hole, when there is light enough: [below](#iron-sights-and-the-flaps) |
| Scope with magnification | No. Flip the goggle up, or put a small red dot beside the scope: [below](#scopes) |
| Infrared aiming laser | A bought one shows in the picture as a point. We build none, and no thermal sight either: [the law](export-control.md#hunting-and-the-itar) |

![Cut through the right camera behind a red dot sight, 2.91 inches above the rail](assets/img/exploded/aim.png)

## Why it works

A red dot sight throws its dot far away, along the sight's axis. Whatever looks through its window sees the dot on the target, from
anywhere behind the window. An eye does, and so does a camera. So the goggle needs no calibration for it: **dot and target come through the same
lens onto the same sensor. An alignment error of the goggle can't move the shot.**

What it needs is a camera where the sight's axis runs. That is why the cameras came down from the brow to eye height (D-59): on the brow they were
34 mm too high, and only the tallest mount lined up.

![The view through the right eye: the sight's housing blurred, the dot and ring sharp on a boar with an orange outline](assets/img/views/red-dot.jpg)

*Calculated from the model, not photographed.* A holographic sight, a boar at 60 m on a dark night, at the sharpness and noise of the binned
sensor. The sight itself is blurred, because the lens is focused far away. That does no harm: its rim is only half to three quarters dark, and the scene shows through.

## Which height

Calculated by [`aim.py`](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/aiming/aim.py) with the whole goggle, helmet, mount and head behind an AR-15 with a
fixed stock, the cheek pressed 8 mm into it at most. It looks for the way to hold the head that is nearest to upright, in steps of 5°.

| Sight's axis above the rail | Head tipped forward, leaned, turned | Rifle to goggle | Dot in the picture |
|---|---|---|---|
| **2.91 inches** | *10°, 0°, 5°* | *47 mm* | 10° above the middle, 5° to the side |
| **2.26 inches** | *5°, 10°, 10°* | *29 mm* | 3° above, 10° to the side |
| 1.93 inches | *10°, 5°, 10°* | *21 mm* | 9° above, 10° to the side |
| 1.57 inches | *10°, 0°, 15°* | *13 mm* | 10° above, 15° to the side |
| 1.57 inches, bare eye, to compare | *20°, 20°, 20°* | | |

The picture reaches 24° up and 36° to the side, so the dot is well inside it at every height. **2.91 or 2.26 inches is the one to buy:** the head stays most upright
and the rifle stays clear of the goggle's chin. Both are sold for use with goggles and helmets ([2.26](https://tnvc.com/shop/unity-fast-riser-optic-mount/), [2.91](https://gunmagwarehouse.com/blog/the-gbrs-hydra-high-rise-aimpoint-mount/)). With the
goggle the head is held straighter than with the bare eye behind a normal mount, because the camera stands 84 mm ahead of the eye.

![The goggle on a helmet behind a rifle with a red dot sight](assets/img/exploded/aiming.png)

## Which sight

| | Holographic, like an EOTech EXPS3 | Tube, like an Aimpoint Micro T-2 |
|---|---|---|
| Seen through it in full light | *7.8 x 5.0°* | *4.2°* |
| Seen through it to half light | *9.6 x 6.8°, 17 m across at 100 m* | *6.0°, 11 m at 100 m* |
| Its rim in the picture | *At most 77% dark* | *At most 50% dark* |
| From the sight to the goggle, for the recoil | *70 to 80 mm* | *47 to 57 mm* |
| Thermal lens | Looks past the body: nothing lost behind the dot | The same |
| Night settings | [10](https://www.bhphotovideo.com/c/product/1179435-REG/eotech_transvers_exps3_0_red_dot.html/specs) | [4](https://www.optics-trade.eu/download/Aimpoint/Product_Sheet_Aimpoint_Micro_T-2_Optics_Trade.pdf) |

Both have been [bought for US special operations forces](https://soldiersystems.net/2019/01/07/l3-technologies-awarded-special-operations-command-contract-for-eotech-optics/) or are common there. Aiming
[through a red dot with the goggle](https://soldiersystems.net/2024/09/21/passive-aiming-with-night-vision-optic-selection-and-compatibility/), without a laser that others could see, is what a high mount
is for. The sight must have night settings: at the day settings the dot blooms over the target.

## Aim mode

One press puts the goggle into aim mode, another takes it back (AIM-3).

- **Heat becomes an outline** round what is warm. A filled overlay would hide the dot, and the dot the animal.
- **The outline sits on the animal.** Heat and low light are seen from 31 mm apart. That is 3.1 mrad at 10 m, 1.2 at 25 m, 0.6 at 50 m and 0.3 at 100 m; one thermal
  pixel is 1.3 mrad.
- **The scene sets the exposure, not the dot** (AIM-4). Otherwise a bright dot turns the picture dark round it.
- **The goggle draws no aiming mark of its own** (AIM-6). Aim with the dot on the low-light picture. The outline says where the animal is, not where the shot goes.

## Setting up a rifle

1. Mount the sight at 2.26 or 2.91 inches, as far forward on the receiver's rail as it goes. That leaves room for the recoil and for the goggle.
2. Zero it by day with the bare eye. The goggle doesn't change the zero.
3. A sight at 2.91 inches stands *4.1 inches above the bore* ([the rail alone is 1.2](https://www.ar15.build/guides/optic-mounting-height-over-bore)). At a few metres the shot lands that much below the dot.
4. At night, turn the dot down until it is a point without a halo.
5. Unloaded: shoulder the rifle and check that nothing touches the goggle, on the side you shoot from. The calculation is for the right shoulder. On the left side the goggle's buttons stand 5 mm further out.
6. Shoot from a rest at a known distance and compare with the zero of the day, before the first hunt.

## Iron sights and the flaps

An iron sight and the target can't both be sharp for a wide open lens. So the window on the side one aims with has a flap with a 1.5 mm hole, moved by hand and held by a spring. Behind it the
rifle's front sight at 0.65 m is blurred over *2.2 mrad* instead of 8.7, and the target stays sharp. Other goggles use a [cover of the same kind](https://tnvc.com/shop/phokus-hoplite-nvg-focusing-cover/).
The flap before the other window holds a [near lens for hands and maps](low-light.md#close-work) (D-83). As built, the hole is on the right. For the left shoulder the two are swapped, one screw each.

![The front of the goggle with both flaps closed: the near lens on the wearer's left, the small hole on the right](assets/img/exploded/flaps.png)

The price is light: the hole lets through *a sixteenth*. That does for dusk, a full moon or the goggle's own infrared light, not for starlight. It also narrows
the picture: full light within *14°* of its middle, half of it at *18°*, nothing beyond *22°*. Closed, both flaps cover the windows on the way. For a red dot sight both stay open.

## Scopes

A scope wants the pupil at one place behind it, [25 to 100 mm away](https://en.wikipedia.org/wiki/Eye_relief), and that place is only as wide as the scope's front lens divided by its magnification: 8 mm for a 4 x 32.
The goggle's pupil stands 84 mm ahead of yours, so a scope that is mounted for your eye stands that much too far back for the goggle, and a helmet is hard to hold that still. What works instead:

- **Flip the goggle up** and use the scope with a thermal or low-light sight bought for it.
- **A small red dot beside or on top of the scope,** turned 45° or high, for shots with the goggle down.

## What is still a guess

{: .guess }
All of this is geometry and light on paper. Nobody has looked through a sight with this goggle yet.

| Guess | What replaces it |
|---|---|
| Rifle, sights and stock are simple shapes in their outer sizes, the head is one medium head | The [printed goggle](try-on.md#behind-a-rifle), behind an unloaded rifle (Q-32) |
| How large a dot's halo gets on the sensor (AIM-4) | A bought camera module behind the sight, at each night setting |
| How much near-infrared light the sight's coated window lets through | The same test, with and without the sight |
| That a boar's outline is quick to read | Aim mode on the bench prototype |

Night hunting is legal in some states, for some animals, with some devices: [export control and legality](export-control.md#working-rules-for-this-project).

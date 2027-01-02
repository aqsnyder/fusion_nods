---
title: Display and optics
nav_order: 6
---

# Display, eyepiece and registration

The working page for what the eye sees. Reasoning is in sections 2.1, 5 and 8 of the
[study](01-architecture-study.md). Requirements: SYS-2, DSP-1 to DSP-7, REG-1 to REG-4.

## The optical chain per eye

| Item | Value |
|---|---|
| Camera | IMX585 behind an 8.45 mm f/1.0 lens, level with the eye and 83 mm ahead of it ([Low light](low-light.md)) |
| Screen | SeeYA 1.03" micro-OLED, 2560 x 2560, 7.2 um pixels, 18.4 mm square, 60 to 90 Hz, 1800 cd/m2, 2 g (D-31) |
| Part of the screen used | About 2460 x 1600 pixels for the picture, out of the 2560 x 1632 that the FPGA draws. With the [shorter lens](low-light.md#the-lens) it is 2460 x 1750 out of 2560 x 1760. There is no time to draw the rest ([why](picture-path.md#what-it-means-for-the-design)), so battery and mode are shown at the edge of the picture itself |
| Lens | Custom pancake lens `pancake-21`, 15.1 mm focal length, three pieces of one plastic (COP) with two stacks of polariser films, 13 g ([drawing](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/parts/FN-104.pdf)). 20 mm from the eye to the lens, 19 to the glass before it |
| Field of view | 72 x 45 degrees of low light, or 72 x 50 with the shorter lens, and 50 x 40 degrees of thermal in the middle |
| Angular resolution | 37 pixels per degree at the centre, 1.6 arcminutes per pixel, about 20/32. The camera gives *42 to 51* ([which lens](low-light.md#the-lens)), and half of that when binned at night |
| Magnification | 1.00x, made by the FPGA: it stretches the camera picture so that each degree of the scene is a degree at the eye |
| Focus | -4 to +2 dioptres, by turning the lens cell in its M37 x 0.75 thread: 0.23 mm per dioptre. [What stops it](mechanical.md#do-the-rings-reach-their-stops) at both ends. The lenses turn with it, and the picture moves [by *0.07°* at most](calibration.md#first-the-lenses-in-the-middle-of-their-eyepiece), once they are pushed to the middle by photographs |
| Link | MIPI DSI, two ports of four lanes. 2560 x 1760 pixels at 60 Hz and 24 bits is 6.5 Gbit/s |
| Supplies | 1.8 V, 5.8 to 6.0 V and -4 to -5.5 V. 1.6 W at 1800 cd/m2, much less at night |

Screen figures are from three sellers' pages, read 2026-12-22: [DisplayModule](https://www.displaymodule.com/products/1-03-inch-micro-oled-display-2560x2560-with-mipi),
[Panox](https://www.panoxdisplay.com/micro-display/1inch-microoled2560x2560.html) and
[OLED-Info](https://marketplace.oled-info.com/view/196/SEY103-25602560). The screen can also stretch a 1280 x 1280 or 1920 x 1920
picture to its full size by itself, which would need only one port.

The wearer sets the brightness in eight steps, each half as bright as the one before ([buttons](firmware.md#the-three-buttons)). 1800 cd/m2 at the brightest leave *14 cd/m2* at the darkest, and the lens [lets 8.5 % through](#light-that-goes-astray): at the
eye *150* down to *1.2 cd/m2* (DSP-2). False colour, contrast and overlay colour are lookup tables in the FPGA.

## Board D

One per eye, 33.4 x 34.1 mm, behind the screen. It holds the screen's connector, its two supplies and their sequencing, a sensor for
warmth and damp (D-144), and the pod cable's connector ([pin list](boards.md#a-to-d-one-cable-per-eye)). The screen sits on a machined carrier, in [heat paste](mechanical.md#glue-sealant-and-grease), upside down, so its tail
leaves at the top, folds back behind the carrier and enters board D's connector from the top edge. The screen turns the picture back by
its scan direction setting. Revision 0.1 is drawn and laid out, and it [fits the model](mechanical.md#mcad-and-ecad-stay-in-step).
What it does, its settings and its first power-up are in the [board notes](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md). The screen's pin list is in its schematic
(D-55); the seller's datasheet itself is not copied here.

## Eyepiece: ray-trace results

Five lenses were designed, traced in Optiland, and traced again in RayOptics; the two agree to 0.0004 um. The scripts,
prescriptions and full numbers are in
[mechanical/optics](https://github.com/aqsnyder/fusion_nods/tree/main/mechanical/optics).

![Cross-sections of three eyepieces at one scale, with rays from the eye to the screen](assets/img/optics-layout.png)

**Chosen: the custom pancake** (D-29, D-148). [The eyepiece that can be bought](#the-eyepiece-that-can-be-bought) is the way to start, because the custom lens is expensive.

A **pancake lens** folds the light: it crosses the lens, bounces off a half mirror, bounces off a polariser film and crosses
again. The mirror does most of the bending, which adds no colour error, and the path fits in a third to two thirds of the depth.

**On 2027-01-01 the custom lens got a new shape**, because three faults came to light while it was made ready for a maker. It had no second polariser, so [most of the light would have gone astray](#light-that-goes-astray).
The screen's own cover glass was missing in the ray trace, and with it the old shape blurs over *2.4 pixels* at 20 degrees. And its focus ring would have stopped at *-3.2 dioptres* instead of -4. The goggle's size, its weight and where the eye
stands stay as they were.

| | Tube eyepiece | Pancake like those on sale | Custom pancake |
|---|---|---|---|
| Screen | ECX335S, 15.8 mm wide | 1.03", 18.4 mm square | 1.03", 18.4 mm square |
| View the lens can show | 50 degrees | 90 degrees | 72 degrees |
| Eye relief | 22 mm | 12 mm | 20 mm, 19 to the glass before the lens |
| Lens to screen | 29 mm | 10 mm | 19 mm |
| Lens mass per eye | 30 g | 6 g | 13 g |
| Blur at the centre, 10 and 20 degrees out | 0.9, 1.4, 2.4 pixels | 0.2, 0.5, 0.9 pixels | 0.1, 0.8, 1.0 pixels |
| Pixels per degree at the centre | 37 | 31 | 37 |
| Half the light still arrives with the eye straight ahead out to | 59 degrees | 93 degrees | 78 degrees |

The middle column is a stand-in: my own design to the sellers' published figures, because they do not publish the prescription. Its size is right, its sharpness isn't: the real one [keeps a third of the contrast](#the-eyepiece-that-can-be-bought).

![Where the rays from one point land, for each lens and view angle](assets/img/optics-spots.png)

![Blur against view angle, with the eye still and with the eye turned](assets/img/optics-sharpness.png)

What it shows:

- **The tube eyepiece is limited by colour.** At 20 degrees the green light alone spreads over more than four pixels. More glass
  would fix part of it, at more than 30 g per eye.
- **The custom pancake is sharp to the pixel out to 20 degrees either side** (DSP-3). Beside that it gets softer: *3 pixels* at 30 degrees and *5* at 36, which only the corner of the eye sees. An eye looking straight ahead sees
  far less sharply there by itself.
- **Looking around works to about 20 degrees.** With the ring set for the middle an eye that turns to look there sees *0.7 pixels* of blur at 10 and 15 degrees and *1.8* at 20, and *1.0* once it refocuses by 0.3 dioptres. Beyond that you turn
  your head, as with any night vision goggle. Up to there a pupil 5 mm wide wanders over *12 mm* of light (DSP-4 asks for 8).
- **The custom pancake can be made.** Out of 400 paper builds with ordinary machining (0.05 mm off centre, 0.1 degree tilt) half stay at or under *1.1 pixels* at 20 degrees, and nine in ten under *1.2*.
- **A ready-made eyepiece may sit further away than its maker says.** At 20 mm instead of 12 the stand-in still shows about 75 degrees.

{: .guess }
Not known: how bright and how blue the screen is at a slant. At the edge of the picture the light has to leave it at 41 degrees from straight ahead, 17 at the edge of the sharp middle. No maker says what is left
there. It is among the first things to measure on a screen (Q-116). The screen's cover glass is taken to be 0.7 mm thick.

### Light that goes astray

The films of a pancake lens sort the light by its polarisation, and none of them does it perfectly. What takes a wrong way comes to the eye blurred, and lies over the picture as a veil.

![The way of the light through the folded lens, and a night scene seen with and without the second polariser](assets/img/optics-ghosts.png)

- **White beside black is *38 to 1*** in a checkerboard over the whole picture, with [films that are on sale](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/README.md#the-films-and-the-light-that-goes-astray). Without the second polariser,
  as the lens stood in the model up to v0.15.4, it would have been *3 to 1*: a grey fog.
- **The face under the half mirror has to be smoother than lens makers promise.** Light comes back from it inside the plastic, and each turning mark scatters some. With a roughness of 3 nm, as our drawing asks, that is counted in above.
  With the [6 to 8 nm](https://www.apollooptical.com/feeds/service/zeonex) that one maker names, the 38 fall to *19* (Q-117).
- **A lamp leaves no second picture of itself**, only a veil with *45 millionths* of its brightness at most.
- **8.5 % of the screen's light gets to the eye.** [An eighth](https://www.eurekalert.org/news-releases/1033555) is the most that a pancake lens can do.
- **All pieces between the films are of one plastic, COP.** Stress in a lens turns the light too. [Polycarbonate](https://solutions.covestro.com/-/media/covestro/solution-center/whitepapers/photoelastic-stress-analysis-of-polycarbonate-medical-parts.pdf) does that
  *about thirteen times* as much, and a lens of it, as we had planned one, would cost nearly half of that contrast.
- **Both stacks of films lie on flat faces of the same cemented pair.** So the maker lines them up once, on one solid piece (D-148).

### What the custom lens costs

Two makers were asked for a quote on 2027-01-01 (Q-21). [One lens house's rule of thumb](https://www.eckop.com/how-much-does-a-custom-lens-cost/) is $2,000 for a
single prototype element and $2,000 for a coating run. Three elements, two of each, a half mirror, an anti-reflection coating and
the polariser films come to *$10,000 to $18,000 for a first pair*, more than the thermal core. A second pair costs far less. They have the
[drawing](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/parts/FN-104.pdf), four sheets, and a STEP file of each piece.

### The eyepiece that can be bought

SeeYA, the maker of our screen, also sells it with a 90° pancake lens on it. That costs [$569](https://www.tindie.com/products/oled-module/3d-pancake-vr-lenses-with-103-25k-micro-display/) to
[$595](https://www.tindie.com/products/oled-modules/103micro-oled-pancake-lenses-ar-optical-module/) for each eye. Both shops offer a driver board for HDMI or USB-C with it, so you can look through it on a desk the day it comes.
[A third shop](https://www.displaymodule.com/products/ar-near-eye-display-module-dmgxx0103qdna) asks $900, and shows its [data sheet](https://cdn.shopify.com/s/files/1/0264/7629/files/DMGXX0103QDNA_Datasheet.pdf?v=1755673169) and its
[drawing](https://cdn.shopify.com/s/files/1/0264/7629/files/DMGXX0103QDNA_CAD_1024x1024.png?v=1755072291). A second pod is drawn after those (D-152).

![Both pods cut open at the height of the eye, seen from above: on the left the custom lens, on the right the ready-made eyepiece](assets/img/section-pods.svg)

**One metal part for each eye is another one,** the pod's body ([FN-145](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/parts/FN-145.pdf)). All behind its front wall stays as it is: the screen's carrier, board D, the cover, the cable and the
pins it slides on. So does the eyecup. And one word in the calibration file tells the FPGA's tables which eyepiece a goggle has. Both camera lenses [fit](picture-path.md#which-lens-fits) either way.

| | Our custom lens | The ready-made eyepiece |
|---|---|---|
| For both eyes, with their screens | *$11,000 to $19,000* for the first pair | $1,140 to $1,800 |
| To be had | Once a maker has said yes and made it (Q-21) | In stock on 2027-01-01 |
| **Contrast left in fine stripes**, 6.7 line pairs per degree | *93 %* in the middle, *47 to 57 %* at 22° | 29 % and 20 % |
| Pixels for a degree, in the middle | 37 | *31* |
| From the eye to the lens | 20 mm, enough for glasses | *13.7 mm* in our pod, 12 at its maker's. Not with glasses |
| Left beside the nose, at 64 mm eye spacing | *2.3 mm* | *1.8 mm* |
| Picture | 72 x 45° | The same, out of the 90° that it can show |
| Of the screen's light comes to the eye | *8.5 %* | 5.6 to 8.4 % |
| Focus | -4 to +2 dioptres | -5 to +1 |
| Water | *20 m deep* | The pod behind it stays closed. Nobody says whether the eyepiece itself keeps rain out |
| Air it works in | *-40 to +49 °C* | -20 to +55 °C |
| The goggle with it weighs | *438 g* | *447 g* if one weighs 30 g. No shop says |

![Contrast of fine stripes through both eyepieces and an image tube, and a letter chart through each of them](assets/img/optics-readymade.png)

**It is soft, softer than an image tube.** Of the step between white and black 29 % are left in such stripes. A tube like those in an AN/PVS-31A
[keeps at least 61 %](https://www.agmglobalvision.com/image/catalog/product-pdf-doc/1770124973_AGM-Gen3-Inverted-11769-IIT-L1-FOM1800_Datasheet_250925.pdf) at the same fineness. If all of the loss is a plain blur, you read *about 20/60* through it, and *20/32* through
the custom lens, where the screen's pixels are the limit. The thermal picture suffers least, because it is no finer than those stripes itself. Of the low light at night the finer half loses *most of its contrast*. The FPGA could win a part of that back, by sharpening the picture on its way to the screen. Nothing does so yet.

**So it is the way to begin, and not where to end.** For a tenth of the price it shows whether the boards, the tables, the calibration and the heat laid over the low light work, on a head and not only on paper. A goggle that is
[no worse than an AN/PVS-31A](pvs-31a.md) and bears [any climate](toughness.md) needs the custom lens.

{: .guess }
None of us has held one. Its drawing names neither its weight nor what its feet are made of, and turning its ring may turn the whole tube, so the pod holds it by its flange alone. What to measure on the first one, before any metal is cut, stands in Q-119.

### Fog on the eyepiece

The glass in front of the custom lens, 0.7 mm thick, lies on a gel without a gap of air. So the goggle's own warmth gets through to it, and it stays clear where the eyepiece of an image tube fogs: [does it fog outside?](toughness.md#does-it-fog-outside)

### The sun in an eyepiece

An eyepiece also works backwards. When the sun stands within *36 to 40°* of its axis, the lenses draw a small, bright picture of it on the screen. That is how cameras lose their
[viewfinders](https://www.xdcam-user.com/tag/viewfinder/page/2) and VR headsets [their screens](https://meta.com/help/quest/articles/headsets-and-accessories/product-care-and-best-practices/avoiding-sunlight-damage), in less than a minute.

![The sun's rays go through the folded lens onto the screen, and what lands there](assets/img/optics-sun.png)

**Ours doesn't burn, but it ages.** Each at its worst, [calculated](https://github.com/aqsnyder/fusion_nods/blob/main/mechanical/optics/README.md#when-the-sun-looks-in):

| | The custom pancake | A pancake like those on sale | A camera's viewfinder | A headset with a plain lens |
|---|---|---|---|---|
| The brightest spot, times plain sunlight | *1,900* | *1,100* | *7,100* | *2,000* |
| What takes up the light gets warmer by | *13 °C* | *7 °C* | *54 °C* | *500 °C* |
| While the sun wanders over it, one place gets as much light as in | *70 hours* of sunshine | *50 hours* | *250 hours* | *70 hours* |

- **A folded lens lets only about a tenth through.** [An eighth](https://www.eurekalert.org/news-releases/1033555) of the sun's light can pass at most, and the films take a part of that. Behind it lies silicon, which spreads the heat. A headset's
  screen lies on glass under plastic films, and those melt.
- **What is left is the light itself.** Behind window glass and under a lamp like the sun, [OLEDs](https://pubs.rsc.org/en/content/articlehtml/2019/ra/c9ra09730a) showed almost no change after 150 hours and clear damage after 300. So a minute does no
  harm. But a goggle that lies on the same windowsill for some days gets a line across its screens, and it stays.
- **On the helmet little gets in.** Flipped up, the eyepieces look ahead and 50° down. Only a low sun finds them, when the head is raised.
- **By day two caps close them** (D-133), as [others](https://skdtac.com/rtk-nv-cover-ocular) are pressed onto an AN/PVS-31A. They are [printed](try-on.md#what-to-print) of black TPU, drawn round the eyecups by the same program as the printed goggle. A bead of 0.4 mm snaps in behind
  the eyecup's widest ring, *3 to 7 N* on the tab pull it off, and a cord keeps the pair together. Four grooves let the air out and in: without them pulling a cap off would suck at the eyepiece.

{: .guess }
How much infrared light, nearly half of what the sun sends, gets to the screen isn't known, because the films aren't made for it. If it is as large a share as of the visible light, the spot gets *17 °C* warmer instead of 13 (Q-105).

## Which layout

Aaron chose the wide goggle on 2026-12-22 (D-29). This is the comparison behind it, with the wide goggle as modelled since (v0.15).

![What each layout shows, in degrees](assets/img/optics-coverage.png)

| | First tubes | Same tubes, whole sensor | Wide goggle, as modelled |
|---|---|---|---|
| Low-light picture | 38 x 30 degrees | 49 x 29 degrees | 72 x 45 degrees, or 72 x 50 |
| Camera lens, each | 12 mm f/1.4, 75 g | 12 mm f/1.4, 75 g | 8.45 mm f/1.0, or 5.1 mm, *13 g* |
| Noise against the signal, quarter moon and starlight | 1 | 1 | *1.1 and 1.0*, or *1.7 and 1.6* |
| Camera detail, sensor binned 2x2 | 36 pixels per degree | 36 | *21 to 25* (42 to 51 unbinned, in better light), or *14 to 15* |
| Furthest point ahead of the eyes | 119 mm | 119 mm | 104 mm, the mount shoe 125 mm |
| Head unit, all modelled parts | 535 g | *about 550 g* | 438 g, sealed for 20 m of water |
| Balance point ahead of the eyes | 71 mm | *71 mm* | 66 mm |
| Pull on the neck (mass times distance) | 1 | *1* | 0.8 |
| Camera above the eye | 0 | 0 | 0 (34 mm until v0.10) |
| Screen drive | LVDS, 1920x1080 | LVDS, 1920x1080 | MIPI DSI, two ports |
| Eyepieces | 30 g of glass each | 30 g of glass each | Custom pancake, *$10,000 to $18,000 for a first pair*, or bought modules |

The tubes were never tried on a helmet, nor sealed. The wide goggle was, in 3D, and moved forward for it (D-56).

### Why the cameras came down from the brow

The wide goggle first carried its cameras on the brow, 34 mm above the eyes, because that made it short. Then the helmet's brim pushed the
housing 20 mm forward, clear of the brim, and the brow had nothing left to give. Since v0.11 the cameras stand in front of the screens, level
with the eyes (D-59, decided by Aaron on 2026-12-23).

| | On the brow, v0.10 | In line with the eyes, v0.11 |
|---|---|---|
| Low-light lens above the eye, and ahead of it | 34 mm, 95 mm | 0, 84 mm |
| Furthest point ahead of the eyes, but for the mount shoe | 104 mm | 104 mm |
| Red dot on a rifle: heights above the rail that line up | 2.91 inches only | 2.91, 2.26, 1.93 and 1.57 inches ([aiming](aiming.md)) |
| Your own hand, seen through the goggle | Lower than it feels: 1.9 degrees at 1 m | Where it is, 8% larger at 1 m |
| Housing to the helmet's brim | 12 mm | 13 mm, and well below it |

What it costs: the pods now sit right behind the warm housing, and each pod's cable climbs in front of its screen board, one bend more. No
board changed for it.

## Layout and parallax

The two low-light cameras stand level with the eyes, 62 mm apart, their pupils 83 mm ahead of the eyes. The thermal lens is between them,
1.5 mm lower. None of them moves when the pods slide. Distances below count from the cameras.

| Object distance | Thermal against low light, set at 10 m | Low light against the bare eye |
|---|---|---|
| 0.5 m | 3.4 degrees | 17% larger |
| 1 m | 1.6 degrees | 8% larger |
| 3 m | 0.41 degrees | 3% larger |
| 10 m | 0 | 0.8% larger |
| 50 m and beyond | 0.14-0.18 degrees | 0.2% or less |

- **Thermal against low light** is a sideways shift, equal and opposite in the two eyes, which the brain reads as depth and not as
  smear. One thermal pixel is 0.08 degrees, so inside 3 m it shows. There is a "near" preset (REG-3), and outline mode tolerates
  it better than a blend (Q-16).
- **Low light against the bare eye:** the picture shows the world from 83 mm ahead of your eyes, at their own height. Near things look a
  little larger, as if you leaned forward, and nothing is shifted up, down or sideways. Tube goggles do the same.
- **Depth** looks nearly natural, because 62 mm is a normal eye spacing.

## Calibration

Each goggle is photographed through its own eyepieces, and a program works out from the photographs what its tables need: [Calibration](calibration.md) (D-94). On the way the wearer
trims the heat with the buttons (REG-2).

## Bring-up checklist

- [ ] Bought screen module lit from its seller's driver board; ghosts, sharpness and view judged by eye (Q-21).
- [ ] Screen supplies and their sequence on board D captured on a scope with no screen fitted.
- [ ] Screen driven over MIPI DSI from the development kit, through the [screen adapter](bench.md#what-plugs-in-where), with a test pattern.
- [ ] Night brightness range and any internal panel delay measured (Q-14).
- [ ] Magnification checked against the unaided eye.

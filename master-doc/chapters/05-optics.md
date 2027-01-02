+++
title = "Lenses and light"
lead = "Three optical parts decide how good the picture is: the lens in front of the eye, the lens of the low-light camera, and the goggle's own infrared light. The first and the last were traced ray by ray."
reads = ["docs/display-optics.md", "docs/low-light.md", "mechanical/optics/README.md", "docs/requirements.md#Display and eyepiece", "docs/cost.md", "docs/picture-path.md#Which lens fits"]
own_numbers = ["400"]
+++
<div class="split w57">
<div>

## The lens in front of the eye

A screen an inch across has to fill 72 degrees of view from 20 mm away. A plain magnifier that does this is thick and heavy. A **pancake lens** folds the light: it crosses the lens, bounces off a half mirror, bounces off a polariser film, and crosses again. The mirror does most of the bending and adds no colour error, and the path fits into about two thirds of the depth.

Five lenses were designed and traced in two independent programs, which agree to 0.0004 µm. The goggle uses the custom one, `pancake-21`, and its drawing for a lens maker is ready ([appendix F](#c-F)).

- It is sharp to the pixel out to 20 degrees either side. Beside that it gets softer, where only the corner of the eye looks.
- It leaves 20 mm of room, enough for eye protection.
- It lets 8.5 % of the screen's light through: at the eye 150 cd/m2 at the brightest of eight steps, 1.2 at the darkest.
- It can be made: out of 400 paper builds with ordinary machining, nine in ten stay under 1.2 pixels of blur at 20 degrees.

**It is expensive to start with.** By one lens house's rule of thumb a first pair costs $10,000 to $18,000. So the goggle starts with an eyepiece that can be bought, at $569 to $595 for each eye. It is softer than an image tube, and it leaves no room for glasses: what one gains and loses stands three pages on.

</div>
<div>

{{ fig("docs/assets/img/optics-layout.png", "Three eyepieces at one scale, with rays from the eye to the screen. Right: the one chosen.", 5.6) }}
{{ page_table("docs/display-optics.md", "Eyepiece: ray-trace results", cls="tight") }}

The middle one is a stand-in, drawn after what the shops tell of theirs. Its size is right, its sharpness isn't: the real one is far softer, and three pages on you see by how much.

</div>
</div>

<div class="new"></div>

## How sharp it is

<div class="split">
<div>

{{ fig("docs/assets/img/optics-spots.png", "Where the rays from one point of the scene land. The grey square is one screen pixel; the number is the blur in pixels. The middle row is a stand-in: the lens on sale is far softer.", 4.7) }}

</div>
<div>

{{ fig("docs/assets/img/optics-sharpness.png", "Blur against view angle. Left with the eye straight ahead, right with the eye turned to look at the point.", 4.7) }}

The right-hand curves show a limit of every design here: when the eye turns more than about 20 degrees, its pupil leaves the sharp zone. Beyond that the wearer turns the head, as with any night vision goggle.

Not known is how bright and how blue the screen looks from the side. For the edge of the picture its light has to leave it at 41 degrees from straight ahead, and no maker says what is left there. The first screen on the bench will show it (Q-116).

An eyepiece works backwards too. What the sun does to the screen behind it stands in [chapter 8](#c-08).

</div>
</div>

<div class="new"></div>

## Light that goes astray

{{ fig("docs/assets/img/optics-ghosts.png", "Left: the right way of the light, and the wrong one that matters most. Middle and right: a night scene as the eye would see it, with the films as planned and without the second polariser. Calculated, not photographed.", height=2.9) }}

<div class="split w57">
<div>

**A pancake lens sorts the light by its polarisation,** the direction in which it swings. On the right way the light passes the half mirror, comes back from the polariser film, comes back from the mirror, and then the film lets it through. The screen's own light swings in all directions. So half of it would pass the film at once and lie over the picture, blurred.

**A second polariser between the screen and the mirror stops that.** The lens that stood in the model up to version 0.15.4 had none: a fault that came to light when its drawing for a maker was begun (D-148). Two more came with it. The screen's own cover glass had been forgotten in the ray trace, and the focus ring stopped too early for very short-sighted eyes. The new lens has the same size and puts all three right.

**All three lenses are of one plastic.** Stress in a lens turns the light too, and polycarbonate does so far more than this one.

</div>
<div>

{{ page_table("mechanical/optics/README.md", "The films, and the light that goes astray", nth=1, head=["White beside black, calculated", ""], cls="tight") }}

**What is left is a faint veil.** No film is perfect, and every face throws a little light back. A program follows each way that the light can take to the eye. A bright lamp leaves no second picture of itself. The face under the mirror has to be smoother than makers usually promise, and that is the first thing that two of them were asked, on 1 January 2027 (Q-117).

</div>
</div>

<div class="new"></div>

## An eyepiece that can be bought

{{ fig("docs/assets/img/optics-readymade.png", "Left: how much of the step between white and black is left in fine stripes. Right: a letter chart as the eye would see it through each. Calculated, for the ready-made eyepiece from its maker's data sheet. Its letters are an estimate.", height=3.05) }}

<div class="two">
<div>

**The maker of our screen also sells it with a lens on it,** for a tenth of what the first pair of the custom lens would cost. So the goggle can begin with that one, and everything else be tried on a head: the boards, the calibration, the heat laid over the low light. The FPGA's tables and the calibration know both eyepieces, and both camera lenses fit either.

**Its maker promises little contrast.** In the middle of the picture 29 % of the step between white and black are left in fine stripes. An image tube keeps at least 61 %, the custom lens 93 % by calculation.

</div>
<div>

**If all of that loss is plain blur, you read about 20/60 through it,** and 20/32 through the custom lens, where the screen's pixels are the limit. The thermal picture suffers least, because it is no finer than those stripes itself. Of the low light at night the finer half loses most of its contrast.

**So it is the way to begin, and not where to end.** It wants the eye nearer, which leaves no room for glasses, and nobody promises that it bears rain or frost. A goggle that is no worse than an AN/PVS-31A needs the custom lens (D-152).

</div>
</div>

<div class="new"></div>

## Two pods, one metal part apart

<div class="split w75">
<div>

{{ fig("docs/assets/img/section-pods.svg", "Both pods cut open at the height of the eye, seen from above. The one metal part that differs is orange.", height=3.1) }}

</div>
<div>

**Only the pod's body is another one,** FN-145 in place of FN-101. Cover, carrier, board D, cable, seals and eyecup are the same, so little is lost when the custom lens comes.

**The pod holds this eyepiece by its flange alone.** By its drawing the tube in front of that may turn with the ring that focuses it. Silicone round the flange keeps rain out of the pod, but not the sea.

**Nothing is cut yet.** The drawing leaves its sizes open by 0.3 mm and names no weight. So the first one is measured and looked through on a desk, with the driver board that its shops offer (Q-119).

</div>
</div>

{{ page_table("docs/display-optics.md", "The eyepiece that can be bought", cls="tight") }}

<div class="new"></div>

## How much of the world it shows

{{ fig("docs/assets/img/optics-coverage.png", "The picture of the first layout with two tubes, of the same tubes with the whole sensor, and of the wide goggle that was chosen. Dashed: the 40 degree circle of a normal night vision tube.", height=2.75) }}

<div class="two">

The low-light camera uses a lens with a very wide opening, f/1.0, on Sony's IMX585 sensor. Two such lenses fit, and both are bought. The longer one, of 8.45 mm, is planned for: it shows 72 x 45 degrees and gathers 2.7 times as much light from the same thing as the shorter one, of 5.1 mm. That one shows 72 x 50 degrees, all that the eyepiece can. With either the world appears at life size. A night outside will decide (Q-34).

Shops sell them as lenses of 6 and 4 mm, for less than $9 each. The real lengths stand in their maker's data sheets. Whether they are sharp enough wide open, and whether visible and infrared light focus in the same place, has to be tried. The lens is focused once, at 12 m: from 6 m on everything is sharp, and what is nearer through a flap, as the next page shows. Great heat or cold may blur that by one to two and a half pixels of the night picture, unless the lens cancels it by itself; the samples will show (Q-84). In front of the lens, a window of sapphire, 1 mm thick, takes the water, the salt and the scratches.

The thermal picture covers the middle 50 x 40 degrees. Outside that box the picture is low light only.

The screen shows 37 pixels per degree at the centre, about 20/32 vision. The camera delivers 42 to 51 behind the longer lens and 27 to 31 behind the shorter one, and half of that at night, when it adds pixels together.

</div>

<div class="new"></div>

## Near things

<div class="split w57">
<div>

{{ fig("docs/assets/img/optics-near.png", "Where things are sharp. Dark: to one pixel of the night picture, light: to two. AN/PVS-31A: the goggle that chapter 10 compares with.", 3.9) }}

</div>
<div>

The cameras are focused once and sit behind sealed windows, so there is no ring to turn for a map or a knot. Two small flaps in front of the windows do that instead.

**The near lens,** in the left flap, is a weak spectacle lens, as in reading glasses. Hands and maps about half a metre from the eyes are sharp through it, and hardly any light is lost. The left eye then sees what is near and the right eye what is far.

**The small hole,** in the right flap, makes everything sharp from 1.8 m on, for a thirtieth of the light. It is there for iron sights ([chapter 9](#c-09)).

Both flaps fit either side. Heat doesn't fit what is so near, a warm hand would glow 4 degrees beside itself, so for close work the goggle shows low light only.

An optician can make the lens from an ordinary one of Trivex, a plastic that bears blows and fuel (D-142). Ready-made reading glasses, held before the first camera, will show which strength suits (Q-92).

</div>
</div>

<div class="new"></div>

## How much light there is at night

<div class="split w57">
<div>

{{ fig("docs/assets/img/optics-night.png", "How far the picture stands above its own graininess, against the light on the ground. Both scales go up in steps of ten.", 3.9) }}

</div>
<div>

Light comes in grains. On a clear night without a moon one pixel of the night picture gets about one electron in a sixtieth of a second, and the camera's own noise is 1.4. A quarter moon gives about 5.

That was worked out from the measured brightness of a dark sky and from an astronomy camera with the same sensor. Earlier versions of this document hoped for much more.

So the chip averages several pictures ([chapter 7](#c-07)). In clear starlight that is worth 8 times the light, and 20 times while the head is still, because then the cameras can expose for longer. Averaging needs things that hold still: what moves by itself stays grainier.

Under thick cloud without a moon next to nothing is left, or, while the head is still, the outlines of trees and fences. There the goggle has its heat picture and its own infrared light.

A warm camera adds electrons of its own: few on a night of 20 °C, twice as many as starlight brings on one of 35 °C.

</div>
</div>

{{ page_table("docs/low-light.md", "What to expect at night", cls="tight") }}

<div class="new"></div>

## Its own light

<div class="split w75">
<div>

{{ fig("docs/assets/img/optics-illuminator.png", "Left: the light of one LED behind a lens, the first plan, over the camera's picture. Middle: two bare LEDs, as chosen. Right: signal to noise against distance, with no other light.", 5.6) }}
{{ page_table("docs/low-light.md", "Illuminator", cls="tight") }}

</div>
<div>

In a cellar or under thick cloud there is nothing left to amplify. For that the goggle carries three infrared LEDs at 858 nm: two as a flood that fills the picture, one behind a small lens as a spot.

At full power the flood shows a grey target clearly to 44 m and the spot to 124 m, in one picture. At a tenth of the power the flood still reaches 14 m. With noise reduction, things that hold still are clear about three times as far away.

**The light can be seen.** At 858 nm an LED glows dull red from close by, and any other night vision device sees it from far away.

### Safe for the eyes

LEDs only, never lasers. Against the limits of the lamp safety standard IEC 62471, measured at 0.2 m:

{{ page_table("docs/low-light.md", "Eye safety", cols=[0, 1, 2, 4], cls="tight") }}

This is a calculation, not a measurement. Don't look into the spot from less than an arm's length.

</div>
</div>

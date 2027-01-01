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

Four lenses were designed and traced in two independent programs, which agree to 0.0004 µm. The goggle uses the custom one, `pancake-20`.

- It is sharp to the pixel out to about 22 degrees either side and still usable at 36.
- It leaves 20 mm of room, enough for eye protection.
- It lets a tenth of the screen's light through: at the eye 180 cd/m2 at the brightest of eight steps, 1.4 at the darkest.
- It can be made: out of 400 paper builds with ordinary machining, nine in ten stay at or under 1.0 pixel of blur at 20 degrees.

**It is expensive to start with.** By one lens house's rule of thumb a first pair costs $10,000 to $18,000. So the goggle starts with ready-made screens that have a pancake lens on them, at $569 to $595 each. They show 90 degrees but want the eye at 12 mm, which leaves no room for glasses.

</div>
<div>

{{ fig("docs/assets/img/optics-layout.png", "Three eyepieces at one scale, with rays from the eye to the screen. Right: the one chosen.", 5.6) }}
{{ page_table("docs/display-optics.md", "Eyepiece: ray-trace results (2026-12-22)", cls="tight") }}

</div>
</div>

<div class="new"></div>

## How sharp it is

<div class="split">
<div>

{{ fig("docs/assets/img/optics-spots.png", "Where the rays from one point of the scene land. The grey square is one screen pixel; the number is the blur in pixels.", 4.7) }}

</div>
<div>

{{ fig("docs/assets/img/optics-sharpness.png", "Blur against view angle. Left with the eye straight ahead, right with the eye turned to look at the point.", 4.7) }}

The right-hand curves show a limit of every design here: when the eye turns more than about 18 degrees, its pupil leaves the sharp zone. Beyond that the wearer turns the head, as with any night vision goggle.

Two things are not in the ray trace: ghost images of bright lamps, which every pancake lens has to some degree, and the flatness of its polariser film, which must be about 0.3 arcminutes.

An eyepiece works backwards too. What the sun does to the screen behind it stands in [chapter 8](#c-08).

</div>
</div>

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

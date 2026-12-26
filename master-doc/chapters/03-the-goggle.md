+++
title = "The goggle"
lead = "One machined housing in front of the eyes holds all three cameras. Two pods with the screens sit behind it and slide to fit the wearer's eyes. The battery rides on the back of the helmet and balances the front."
reads = ["docs/mechanical.md", "docs/display-optics.md#Which layout", "docs/requirements.md#Mechanical"]
+++
<div class="split w32">

{{ fig("docs/assets/img/section.svg", "Cut through one eye, seen from the side. The screen stands in front of the eye and the low-light camera in front of the screen, all on one line. The numbers are distances ahead of the eye.", crop="eye") }}
{{ fig("docs/assets/img/section.svg", "Cut through the middle of the goggle, on the same scale: the thermal core behind its window, and the main board in its bay below.", crop="core") }}

</div>

<div class="new"></div>

<div class="split w48">
<div>

## The layout

**One housing holds the three cameras**, so they can't move against each other. They are lined up once and stay lined up, at every eye spacing. The housing is also what cools the electronics.

**Only the pods move.** Each carries a screen, its small circuit board and the eyepiece, and slides on two ground steel pins from 58 to 72 mm eye spacing. The pins sit in a carrier that is screwed onto the housing's top. The same pod fits left and right.

**The main board lies in a bay under the cameras**, and presses its hot chips against the metal through soft pads.

**A bridge on top** carries the shoe that slides into the helmet mount, forward to where the mount can reach it. The battery's cable plugs into its hollow end, under the mount's arm.

This layout replaced a first one with two long tubes. It shows more than twice the picture area, is lighter, and pulls about a fifth less on the neck.

</div>
<div>

{{ fig("docs/assets/img/goggle-render.png", "The goggle from the front, from behind and from below, and the battery pack.", 6.3, height=4.6) }}

</div>
</div>

<div class="new"></div>

## Why it isn't rounder

An edge was only rounded where that does something as well: takes away what catches on a branch, saves the shop a set-up, or makes a part stronger. That was the owner's rule: "Never sacrifice function for form".

<div class="split">
<div>

{{ page_table("docs/mechanical.md", "The shape", head=["", "First drawn", "Now"], cls="tight") }}

The largest gain was the battery's plug. It stood out 36 mm on the wearer's right, where a branch or a sling could catch it. Now it sits under the helmet mount and nothing stands out.

</div>
<div>

What is still a box is one for a reason.

- **The parts inside are boxes**: the main board, 92 x 24 mm, the thermal core, 21 mm square, the camera boards, 23 mm square. A round housing would be larger.
- **Seals and windows need flat faces**, and the screws of the covers stand outside the seals, in the corners.
- **A vise needs two flat sides.** A round part needs a fixture of its own for every set-up.
- **There is little left to take away.** The walls are about 1.2 mm thick. Rounding every outer edge saved 4 g.

</div>
</div>

<div class="new"></div>

## On the helmet

The goggle is made for the gear that US special operations forces wear: an Ops-Core FAST SF helmet with a Wilcox G24 mount. The mount holds the goggle in front of the eyes, slides to fit the wearer, and flips it up out of sight.

{{ fig("docs/assets/img/exploded/worn.png", "The goggle as it is worn, on the medium test head of the US institute for safety at work, NIOSH. The head in all pictures: tprestero, [NIH 3D](https://3d.nih.gov/entries/3DPX-015142), CC BY 4.0.", height=5.1) }}

<div class="new"></div>

## Where the eye sits

The first lens ends 20 mm in front of the eye. Screen and camera follow on the same line, below the helmet's brim: 13 mm stay free between it and the goggle.

{{ fig("docs/assets/img/exploded/cut-worn.png", "Cut through the left eye, seen from the wearer's left. The dashed line is the way of the light: into the camera, and from the screen into the eye.", height=5.3) }}

<div class="new"></div>

{{ fig("docs/assets/img/exploded/worn-up.png", "Flipped up. The battery cable bends along with the mount's hinge.", height=3.55) }}

<div class="split w75">
<div>

## How much room there is

{{ page_table("docs/mechanical.md", "On the helmet", nth=0, head=["", "Result"], cls="tight") }}

</div>
<div>

## What is still a guess

No maker publishes a drawing of the helmet or the mount. Both were rebuilt from manuals, data sheets and photographs, and are right to 2 or 3 mm. And every head is different.

A [goggle of plastic](#c-13) on a real helmet will settle it before any metal is cut: the files for it are ready. The shoe for the mount has to be bought first: four threads in the bridge follow its holes, and those were measured on photographs (Q-32).

</div>
</div>

<div class="new"></div>

<div class="split w57">
<div>

## The balance

What tires the neck is not only the weight but how far forward it hangs. For comparison: the AN/PVS-31A, a night vision goggle that US special operations forces use, weighs less than 450 g, with its middle about 84 mm ahead of the eyes.

This goggle's 445 g at 66 mm pull about a fifth less.

The battery pack hangs about 224 mm behind the eyes and pulls the other way. Its 419 g take the place of dead weight: a counterweight kit for this helmet holds up to 385 g.

</div>
<div>

## Sizes and weights

{{ page_table("docs/mechanical.md", "The model", nth=1, head=["", ""], cls="facts") }}

{{ draw("mass", "The head unit part by part, as modelled. Coating, adhesive, solder and grease bring it to 446-456 g.") }}

</div>
</div>

<div class="new"></div>

## How each unit is made

{{ page_table("docs/mechanical.md", "The model", nth=0) }}

## What was checked on the model

{{ page_table("docs/mechanical.md", "The model", nth=2, head=["Check", "Result"]) }}

**Two parts are larger than drawn:** the low-light lenses' heads are 20 mm, not 18, and the image sensor is 2.62 mm high, not 2.0. The next version of the model makes room for both. It also cools three more chips of the main board, squeezes every soft pad and every seal as it should be, lets every screw and every threaded ring clamp, and holds the circuit boards and the battery's cells better for a hard fall. Water, cold, heat and knocks have a chapter of their own: [chapter 8](#c-08).

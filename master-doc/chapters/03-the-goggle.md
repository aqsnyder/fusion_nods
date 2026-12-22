+++
title = "The goggle"
lead = "One machined housing on the brow holds all three cameras. Two pods with the screens hang below it and slide to fit the wearer's eyes. The battery sits at the back of the helmet and balances the front."
reads = ["docs/mechanical.md", "docs/display-optics.md#Which layout", "docs/requirements.md#Mechanical"]
+++
<div class="split w32">

{{ fig("docs/assets/img/section.svg", "Cut through one eye, seen from the side. The low-light camera looks out over the wearer's eye; the screen hangs below it in its pod. The numbers are distances ahead of the eye.", crop="eye") }}
{{ fig("docs/assets/img/section.svg", "Cut through the middle of the goggle, on the same scale: the thermal core with its lens, and the main board in its bay below.", crop="core") }}

</div>

<div class="new"></div>

<div class="split w48">
<div>

## The layout

**One housing holds the three cameras**, so they can't move against each other. They are lined up once and stay lined up, at every eye spacing. The housing is also what cools the electronics.

**Only the pods move.** Each carries a screen, its small circuit board and the eyepiece, and slides on two ground steel pins from 58 to 72 mm eye spacing. The pins sit in a carrier that is screwed under the housing. The same pod fits left and right.

**The main board lies in a bay under the cameras**, and presses its hot chips against the metal through soft pads.

**A bridge on top** carries the shoe that slides into the helmet mount, forward to where the mount can reach it.

This layout replaced a first one with two long tubes. It shows more than twice the picture area and pulls about 30% less on the neck, because nothing has to line up in front of the eye any more.

</div>
<div>

{{ fig("docs/assets/img/goggle-render.png", "The goggle from the front, from behind and from below, and the battery pack.", 6.3, height=4.6) }}

</div>
</div>

<div class="new"></div>

## On the helmet

The goggle is made for the gear that US special operations forces wear: an Ops-Core FAST SF helmet with a Wilcox G24 mount. The mount holds the goggle in front of the eyes, slides to fit the wearer, and flips it up out of sight.

{{ fig("docs/assets/img/exploded/worn.png", "The goggle as it is worn, on the medium test head of the US institute for safety at work, NIOSH. The head in all pictures: tprestero, [NIH 3D](https://3d.nih.gov/entries/3DPX-015142), CC BY 4.0.", height=5.1) }}

<div class="new"></div>

## Where the eye sits

The first lens ends 20 mm in front of the eye. The camera looks out 34 mm above it, under the brim. The housing begins 60 mm ahead of the eyes, so that 12 mm stay free between it and the brim.

{{ fig("docs/assets/img/exploded/cut-worn.png", "Cut through the left eye, seen from the wearer's left. The dashed lines are the ways of the light, into the camera above and from the screen into the eye below.", height=5.3) }}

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

A printed goggle on a real helmet will settle it before any metal is cut. The shoe for the mount has to be bought first: four threads in the bridge follow its holes, and those were measured on a photograph (Q-32).

</div>
</div>

<div class="new"></div>

<div class="split w57">
<div>

## The balance

What tires the neck is not only the weight but how far forward it hangs. For comparison: the AN/PVS-31A, a night vision goggle that US special operations forces use, weighs less than 450 g, with its middle about 84 mm ahead of the eyes.

This goggle's 400 g at 66 mm pull about 30% less. With wiring and coatings it is still a quarter less.

The battery pack hangs 213 mm behind the eyes and pulls the other way.

</div>
<div>

## Sizes and weights

{{ page_table("docs/mechanical.md", "The model, v0.9, 2026-12-22", nth=1, head=["", ""], cls="facts") }}

{{ draw("mass", "The head unit part by part, as modelled. Wiring, coatings and small parts bring it to 415-440 g.") }}

</div>
</div>

<div class="new"></div>

## How each unit is made

{{ page_table("docs/mechanical.md", "The model, v0.9, 2026-12-22", nth=0) }}

<div class="split">
<div>

## What was checked on the model

{{ page_table("docs/mechanical.md", "The model, v0.9, 2026-12-22", nth=2, head=["Check", "Result"]) }}

</div>
<div>

## How warm it gets

{{ page_table("docs/mechanical.md", "How warm it gets", cls="tight") }}

Worked out, not measured. On a still night at 20 °C the housing sits near 45 °C, which every part inside can take. With both infrared lights at full power it comes close to 60 °C, so the firmware dims them by a temperature sensor beside the left flood light. Before the boards go in, 6 W of resistors in the real housing and a thermometer will test this.

</div>
</div>

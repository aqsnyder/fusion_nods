+++
title = "The goggle"
lead = "One machined housing on the brow holds all three cameras. Two pods with the screens hang below it and slide to fit the wearer's eyes. The battery sits at the back of the helmet and balances the front."
reads = ["docs/mechanical.md", "docs/display-optics.md#Which layout", "docs/requirements.md#Mechanical"]
+++
<div class="split">

{{ fig("docs/assets/img/section.svg", "Cut through one eye, seen from the side. The low-light camera looks out over the wearer's eye; the screen hangs below it in its pod. The numbers are distances ahead of the eye.", crop=[0, 0, 1, 0.5646]) }}
{{ fig("docs/assets/img/section.svg", "Cut through the middle of the goggle, on the same scale: the thermal core with its lens, and the main board in its bay below.", crop=[0, 0.5646, 1, 1]) }}

</div>

<div class="new"></div>

<div class="split w57">
<div>

## The layout

**One housing holds the three cameras**, so they can't move against each other. They are lined up once and stay lined up, at every eye spacing. The housing is also what cools the electronics.

**Only the pods move.** Each carries a screen, its small circuit board and the eyepiece, and slides on two ground steel pins from 58 to 72 mm eye spacing. The same pod fits left and right.

**The main board lies in a bay under the cameras**, and presses its hot chips against the metal through soft pads.

**The mount** is a standard dovetail for the Wilcox G24, the helmet mount that US special operations forces use on Ops-Core helmets.

This layout replaced a first one with two long tubes. It shows more than twice the picture area and pulls half as hard on the neck, because nothing has to line up in front of the eye any more.

## What is still a guess

The clearance to the helmet matters most: in this model the housing starts 40 mm ahead of the eye and 20 mm above it. A first 3D model of a head and helmet says that this is about 10 mm too far back, so the next version moves the housing forward (Q-32). A printed housing on a real helmet will settle it before any metal is cut.

</div>
<div>

## Sizes and weights

{{ page_table("docs/mechanical.md", "The model, v0.8, 2026-12-22", nth=1, head=["", ""], cls="facts") }}

{{ draw("mass", "The head unit part by part, as modelled. Wiring, coatings and small parts bring it to 385-410 g.") }}

</div>
</div>

<div class="new"></div>

## How each unit is made

{{ page_table("docs/mechanical.md", "The model, v0.8, 2026-12-22", nth=0) }}

<div class="split">
<div>

## What was checked on the model

{{ page_table("docs/mechanical.md", "The model, v0.8, 2026-12-22", nth=2, head=["Check", "Result"]) }}

</div>
<div>

## How warm it gets

{{ page_table("docs/mechanical.md", "How warm it gets", cls="tight") }}

Worked out, not measured. On a still night at 20 °C the housing sits near 45 °C, which every part inside can take. With both infrared lights at full power it comes close to 60 °C, so the firmware dims them by a temperature sensor beside the left flood light. Before the boards go in, 6 W of resistors in the real housing and a thermometer will test this.

</div>
</div>

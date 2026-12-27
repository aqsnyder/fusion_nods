+++
title = "Status and plan"
lead = "The front end is nearly done: layout, model, boards, and the programs of both chips, run in simulation. The next stage is a bench prototype with one camera, one screen and a used thermal core."
reads = ["docs/roadmap.md", "docs/bench.md", "docs/evening.md", "docs/open-questions.md", "docs/decisions.md"]
own_numbers = []
+++
<div class="two small">

## Before any part is bought

{{ todo("Phase 0: front end") }}

</div>

<div class="new"></div>

<div class="two small">

## Stage 1: the bench prototype

**It ends with** a fused picture on the screen, the delay measured, and the picture quality measured at a known brightness at night.

### Parts and board C

{{ todo("1A: buy the prototype parts", "1B: board C, thermal adapter", done=False) }}

### Firmware

{{ todo("1D: firmware", done=False) }}


### Gateware, the design inside the FPGA

{{ todo("1C: gateware on the development kit", done=False) }}

### Bench and measurements

{{ todo("1E: bench rig, optics and measurement", done=False) }}

</div>

<div class="new"></div>

## What the bench prototype has to prove

Thirty of the requirements hold for the prototype too. This is how each of them is tried, and what counts as good. The other six are rules for what is bought and built. What speaks for every one of them today, before anything is built, stands in [appendix A](#c-A).

{{ page_table("docs/bench.md", "What it has to prove", cls="tight") }}

<div class="keep">

### What to buy first

Not everything at once: each step answers questions that decide on the next, and the cheapest comes first. The first one is decided since 2026-12-24 (D-96).

{{ page_table("docs/bench.md", "What to buy first", cls="tight") }}

</div>

<div class="keep">

### The first camera, before there is an FPGA

<div class="split w84">
<div>

{{ fig("docs/assets/img/bench/camera-stand.png", "What holds the first camera and its lens, to print.", 6.2, height=1.75) }}

</div>
<div>

**Printed parts hold it,** made in 2 hours and 39 minutes. The lens cuts its own thread into the ring, and the ring clamps camera and stand together. The stand goes on a tripod and carries the small computer behind the camera.

</div>
</div>

</div>

<div class="keep">

### An evening outside

<div class="split w48">
<div>

{{ fig("docs/assets/img/bench/evening.png", "The phone: the camera now, and what the goggle would show.", 2.6, height=1.9) }}

</div>
<div>

**One dark evening tells whether the night picture is good enough, and through which lens.** The camera stands on a tripod and is worked from a phone. The phone shows what the camera sees, helps to focus, and takes the
pictures of a place with one tap.

**Soon after it shows what the goggle would make of them,** by the goggle's own noise reduction, tone curve and lens map. So the picture can be held against what the eyes see there. It is dim red, so that they stay used to the dark.
By day, from a window, the same program finds out which two of three lenses draw alike enough for one goggle.

**The evening has to be without a moon:** January 5 to 9, 2027, or January 25 to February 9. Until now all of it was tried with a made-up camera only.

</div>
</div>

</div>

{{ page_table("docs/evening.md", "What it decides", cls="tight") }}

<div class="split">
<div>

## Then the goggle

### Order the expensive parts

{{ todo("Phase 2: order the long-lead and expensive parts", done=False) }}

### Our own electronics

{{ todo("Phase 3: custom electronics", done=False) }}

</div>
<div>

### Optics and housing

{{ todo("Phase 4: optics and housing", done=False) }}

### Later

{{ todo("Phase 5: refinement", done=False) }}

</div>
</div>

<div class="keep">

## Risks, in order

{{ page_table("docs/roadmap.md", "Risks, in order") }}

</div>

## Open and settled

{{ count("open questions") }} questions are open and {{ count("answered questions") }} are answered: [appendix C](#c-C). Of {{ count("decisions") }} recorded decisions Aaron has confirmed {{ count("confirmed decisions") }}; the others are proposals that nobody has objected to: [appendix B](#c-B).

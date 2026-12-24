+++
title = "Status and plan"
lead = "The front end is nearly done: layout, model, boards, and the programs of both chips, run in simulation. The next stage is a bench prototype with one camera, one screen and a used thermal core. It is worked out down to every wire."
reads = ["docs/roadmap.md", "docs/open-questions.md", "docs/decisions.md"]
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

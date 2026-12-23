+++
title = "The cameras: low light and heat"
lead = "The low-light sensor is the best one a private buyer can get off the shelf. The thermal core costs $5,580 and has no spare, so nothing touches it until the electronics have been proven on a cheaper one."
reads = ["docs/low-light.md", "docs/thermal.md", "docs/01-architecture-study.md#3.1 Candidates", "docs/01-architecture-study.md#4.1 Candidates", "docs/01-architecture-study.md#7. Processing platform", "hw/thermal-adapter/README.md", "docs/export-control.md"]
own_numbers = []
+++
<div class="split">
<div>

## Low light: Sony IMX585

A black and white sensor from security cameras, 3840 x 2160 pixels of 2.9 µm. It has no colour filter and no infrared filter, so it uses all the light there is, including the infrared glow of the night sky that the eye can't see. At night it joins 2 x 2 pixels into one.

{{ page_table("docs/low-light.md", "Chosen parts", cols=[0, 1], cls="tight") }}

### The other candidate

SiOnyx makes a core for exactly this purpose, the XRB-1350S. On paper it has 2.5 to 3.4 times the signal to noise at 1 mlux, and 1.5 to 2 times behind a lens as wide as this goggle's. The usual lens for it weighs 140-150 g per eye, too much here, so it is a bench test for now: both sensors side by side on a dark night (Q-27). SiOnyx sells it to private buyers, but its interface papers come only under a confidentiality agreement (Q-25).

</div>
<div>

## Heat: Teledyne FLIR Boson+ 640

A thermal camera of 36 g, lens included, that needs no cooling. It looks out through a window of germanium, which heat passes and water doesn't. It sends 640 x 512 pixels of heat 60 times a second, each about 8 ms old when it leaves the core. The older Boson needs 24-25 ms.

{{ page_table("docs/thermal.md", "Chosen parts", cls="tight") }}

### Prove it on a cheap one first

The Boson+ has no spare. Every core of the family has the same connector and signals, so the electronics are first tried on a used Boson 320 for $340-380. Only when its supply, its signal levels and its timing have been measured does the $5,580 core go near the boards.

What the stand-in can't show is the short delay, and how well the two pictures line up at the edges, because its lens is narrow.

</div>
</div>

<div class="new"></div>

## What else was considered

<div class="split">
<div>

{{ page_table("docs/01-architecture-study.md", "3.1 Candidates", cols=[0, 1, 2, 6, 7], cls="tight") }}

</div>
<div>

{{ page_table("docs/01-architecture-study.md", "4.1 Candidates", cols=[0, 1, 5, 6], cls="tight") }}

</div>
</div>

Tables from the architecture study. [V] is a figure checked on a seller's page, [E] an engineering estimate, [Q] the maker's written answer.

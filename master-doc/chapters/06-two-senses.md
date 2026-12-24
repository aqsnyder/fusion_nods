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

SiOnyx makes a camera for exactly this purpose. With a small 65° lens of its own, the XRB-1350-S65 is as large and as heavy as our camera, so it could take its place. In clear starlight an image tube makes use of 2 to 3 times as much light as this camera does, and of 4 times as much as ours.

The price is sharpness by day: 20 pixels per degree instead of 37, and 3.5° at each side of the screens stay dark. So the proposal is to buy one for a test, and to look through both side by side on a dark night (D-81, Q-27). SiOnyx sells it to private buyers, but its interface papers come only under a confidentiality agreement (Q-25).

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

+++
title = "The project at a glance"
lead = "A helmet-worn goggle that shows heat and starlight in one picture, designed so that one person can build it at home from parts a private buyer in the US can get."
reads = ["docs/index.md", "docs/processing.md", "docs/mechanical.md#The model, v0.8, 2026-12-22", "docs/mechanical.md#Making the parts", "docs/cost.md", "docs/power.md", "docs/roadmap.md#0B: layout before buying (D-26)"]
own_numbers = ["100 %"]
+++
<div class="tiles">

<p><b>72 x 49°</b>low-light view for both eyes, at life size</p>
<p><b>640 x 512</b>pixels of heat picture, 60 times a second, laid over the middle 50 x 40°</p>
<p><b>under 5 ms</b>delay for low light, 7-8 ms for heat</p>
<p><b>385-410 g</b>on the front of the helmet</p>
<p><b>4.3-5.7 h</b>on one charge, infrared light off</p>
<p><b>$13-16k</b>for the whole programme, prototype included</p>

</div>
<div class="split w57">
<div>

## What it is

Soldiers' fused goggles lay a heat picture over a night vision tube. This project does the same with digital cameras in place of the tube.

Two very sensitive cameras on the brow see by moonlight and starlight. Between them a thermal camera sees heat: people, animals and engines, in complete darkness and through light smoke or leaves. One chip blends the pictures and shows them on two small screens, one in front of each eye, at exactly life size. It does this so fast that the wearer notices no delay.

It is Aaron Snyder's own project, for personal use. All of it is designed from scratch: the housing, nine circuit boards, the lens in front of the eye, and the way it goes together.

</div>
<div>

{{ fig("docs/assets/img/goggle-render.png", "The goggle from the front, from behind and from below, and the battery pack that rides on the back of the helmet. The orange lens is the thermal camera, the two dark ones beside it are the low-light cameras.", 5.6, height=3.9) }}

</div>
</div>

**Everything is designed, nothing is built.** Until a measurement replaces it, every figure in this document is a design figure, worked out or simulated.

<div class="new"></div>

<div class="split">
<div>

## Where it stands

- The goggle is a full CAD model with {{ count("part numbers") }} part numbers. Its circuit boards are the real layouts, with every component.
- All nine boards are drawn and routed. {{ study_count(True) }} of {{ study_count() }} study results on them are inside their limits.
- The eyepiece lens is ray traced in two independent programs.
- The 23 parts to make have files for a machine shop, the 12 metal ones also drawings.
- Nothing has been ordered. A bench prototype comes first, before the $5,580 thermal core is bought.

</div>
<div>

## Next steps

{{ todo("0B: layout before buying (D-26)", done=False) }}

</div>
</div>

## Targets and where they stand

{{ page_table("docs/index.md", "Targets and where they stand") }}

## Two stages

{{ page_table("docs/index.md", "Two stages") }}

+++
title = "The project at a glance"
lead = "A helmet-worn goggle that shows heat and starlight in one picture, designed so that one person can build it at home from parts a private buyer in the US can get."
reads = ["docs/index.md", "docs/processing.md", "docs/picture-path.md", "docs/calibration.md", "docs/firmware.md", "docs/mechanical.md#The model", "docs/mechanical.md#On the helmet", "docs/mechanical.md#Making the parts", "docs/toughness.md", "docs/part-forecast.md", "docs/aiming.md#Which height", "docs/cost.md", "docs/power.md", "docs/roadmap.md#0B: layout before buying (D-26)"]
own_numbers = ["100 %"]
+++
<div class="tiles">

<p><b>72 x 45°</b>low-light view for both eyes, at life size</p>
<p><b>640 x 512</b>pixels of heat picture, 60 times a second, laid over the middle 50 x 40°</p>
<p><b>under 5 ms</b>delay for low light, 8-10 ms for heat</p>
<p><b>446-456 g</b>on the front of the helmet</p>
<p><b>7.4-10.5 h</b>on one charge, infrared light off</p>
<p><b>$17-21k</b>for the whole programme, prototype included</p>

</div>
<div class="split">
<div>

## What it is

Soldiers' fused goggles lay a heat picture over a night vision tube. This project does the same with digital cameras in place of the tube.

Two very sensitive cameras, one ahead of each eye, see by moonlight and starlight. Between them a thermal camera sees heat: people, animals and engines, in complete darkness and through light smoke or leaves. One chip blends the pictures and shows them on two small screens, one in front of each eye, at exactly life size. It does this so fast that the wearer notices no delay.

The goggle hangs in front of the eyes on a standard helmet mount and flips up when it isn't needed. The battery rides on the back of the helmet, and its cable unplugs at the goggle.

It is drawn for any climate and for 20 m of water, and a hunter can aim with it through a rifle's red dot sight. The yardstick is the AN/PVS-31A, the goggle of US special operations forces: [chapter 10](#c-10) compares the two line by line.

It is Aaron Snyder's own project, for personal use. All of it is designed from scratch: the housing, ten circuit boards, the lens in front of the eye, and the way it goes together.

</div>
<div>

{{ fig("docs/assets/img/exploded/wearing.png", "The goggle on a helmet. The orange lens is the thermal camera, the two blue ones beside it are the low-light cameras. Behind them hangs a small screen for each eye.", 4.6, height=3.95) }}

</div>
</div>

**Everything is designed, nothing is built.** Until a measurement replaces it, every figure in this document is a design figure, worked out or simulated.

<div class="new"></div>

<div class="split w84">
<div>

## Where it stands

- The goggle is a full CAD model of {{ count("part numbers") }} part numbers, with the real layouts of its circuit boards.
- All ten boards are drawn and routed. {{ study_count(True) }} of {{ study_count() }} study results on them are inside their limits.
- The FPGA's picture path is written for both eyes and simulated at full size: it fits the chip and delays low light by less than a millisecond. Its noise reduction is worth 8 times the light in clear starlight, and 20 times while the head is still.
- The microcontroller's program is written too, and runs on a simulated chip in a simulated goggle. New software for both chips goes in through the battery's socket, without opening the goggle.
- A finished goggle is measured by photographs through its eyepieces, so that all pictures line up.
- The eyepiece lens is ray traced in two independent programs.
- It was tried on a helmet, in 3D: 13 mm of room to the brim, and the mount reaches it. Behind a rifle, a red dot lines up at every usual height. A [plastic goggle](#c-13) to try that on a real head is ready to print.
- Under 20 m of water every part is loaded to less than half of what it can take, by calculation.
- The battery's case would burst if a cell failed. The next version lets the gas out ([chapter 8](#c-08)).
- The 28 parts to make have files for a shop, 23 also have drawings.
- All 149 parts on the boards are still made, and each chip's data sheet was held against the design.
- Nothing has been ordered. A bench prototype with a used thermal core comes first. The $5,847 core is bought when that works.

</div>
<div>

## Next steps

{{ todo("0B: layout before buying (D-26)", done=False) }}

</div>
</div>

## Targets and where they stand

{{ page_table("docs/index.md", "Targets and where they stand") }}

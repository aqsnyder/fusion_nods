+++
title = "Making and building it"
lead = "Twenty-eight parts are made for it, the rest is bought. The order of assembly was found by taking the model apart."
reads = ["docs/mechanical.md", "mechanical/parts/README.md", "docs/viewer/build-order.json", "order/README.md", "hw/main-board/README.md#Bring-up order", "docs/roadmap.md", "docs/thermal.md#Bring-up checklist (Boson 320 first)"]
own_numbers = []
+++
## The metal parts

{{ page_table("mechanical/parts/README.md", "Metal", nth=0, cols=[0, 1, 4, 5], cls="tight metal") }}

Three more are cut from 7075, a harder aluminium, because they carry the load:

{{ page_table("mechanical/parts/README.md", "Metal", nth=1, cols=[0, 1, 4, 5], cls="tight metal") }}

<div class="new"></div>

<div class="split w75">
<div>

## The fits that decide whether it works

{{ page_table("docs/mechanical.md", "Making the parts", cls="tight") }}

</div>
<div>

## Who can make them

A mill and a lathe can cut all 23 metal parts. They are hard anodised black, 0.025 mm thick. The eyecups, the keys and the boots of the pod cables are cast in black silicone, the lens flaps are printed in nylon. An optician cuts the near lens for one of them.

The drawings of all metal parts are in [appendix F](#c-F).

## Before any metal is cut

A printed set is tried on the helmet, and the bought parts that others are built around are measured: the thermal core, the shoe of the helmet mount, the low-light lens and the battery plug.

{{ page_table("mechanical/parts/README.md", nth=0, cls="tight") }}

</div>
</div>

<div class="new"></div>

## Step by step: the camera module, twice

Every screw but the drag screw of the eyepiece gets a drop of low-strength threadlocker, a weak glue that keeps shaking from turning it out. A screwdriver still can.

{{ steps("camera", across=5) }}

## Step by step: the display pod, twice

{{ steps("pod", across=5) }}

<div class="new"></div>

## Step by step: the pods on their carrier

{{ steps("carrier", across=5) }}

## Step by step: the sensor head

{{ steps("head", across=5) }}

## Step by step: the battery pack

{{ steps("pack", across=5) }}

<div class="split keep">
<div>

## Switching it on for the first time

Each board is powered alone first, with a limited current and without what it feeds. The main board's order:

{{ page_text("hw/main-board/README.md", "Bring-up order") }}

</div>
<div>

## Ordering the electronics

The parts of all boards are added up in one order sheet: {{ repo.rows("order/parts.csv") | length }} different parts for one goggle and the bench adapter, with spares, and one list of the bare boards. It is computed from the schematics, so it changes with them. Price, stock and state of every part were read on 23 December 2026. [Chapter 14](#c-14) says which parts are hard to get and which were swapped.

Every board has an assembly drawing for each side and a pick list. A fab package was built from each as a trial, and every check of it passed.

</div>
</div>

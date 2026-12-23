+++
title = "Making and building it"
lead = "Twenty-five parts are made for it, the rest is bought. The order of assembly was worked out by taking the model apart, one part and one screwdriver at a time."
reads = ["docs/mechanical.md", "mechanical/parts/README.md", "docs/viewer/build-order.json", "order/README.md", "hw/main-board/README.md#Bring-up order", "docs/roadmap.md", "docs/thermal.md#Bring-up checklist (Boson 320 first)"]
own_numbers = []
+++
<div class="split w75">
<div>

## The metal parts

{{ page_table("mechanical/parts/README.md", "Metal, 6061-T6, black anodised", cols=[0, 1, 4], cls="tight") }}

</div>
<div>

## The fits that decide whether it works

{{ page_table("docs/mechanical.md", "Making the parts", cls="tight") }}

All metal parts can be cut on a mill and a lathe, from 6061 aluminium, anodised black. The seals and caps are cast in black silicone, the battery case is printed in nylon. The drawings of all metal parts are in [appendix F](#c-F).

Before any metal is cut, a printed set is tried on the helmet.

</div>
</div>

<div class="new"></div>

## Step by step: the camera module, twice

{{ steps("camera") }}

## Step by step: the display pod, twice

{{ steps("pod") }}

<div class="new"></div>

## Step by step: the pods on their carrier

{{ steps("carrier", across=5) }}

## Step by step: the sensor head

{{ steps("head") }}

## Step by step: the battery pack

{{ steps("pack") }}

<div class="split keep">
<div>

## Switching it on for the first time

Each board is powered alone first, with a limited current and without what it feeds. The main board's order:

{{ page_text("hw/main-board/README.md", "Bring-up order") }}

</div>
<div>

## Ordering the electronics

The parts of all boards are added up in one order sheet: {{ repo.rows("order/parts.csv") | length }} different parts for one goggle and the bench adapter, with spares, and one list of the bare boards. It is computed from the schematics, so it changes with them. Prices and stock are filled in when the order is near.

Every board has an assembly drawing for each side and a pick list. A fab package was built from each as a trial, and every check of it passed.

</div>
</div>

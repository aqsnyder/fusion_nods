+++
title = "What it costs"
lead = "About $17-21k for the whole programme, the bench prototype included. Nothing has been spent yet."
reads = ["docs/cost.md", "docs/bench.md#What it takes", "docs/part-forecast.md", "docs/roadmap.md", "docs/display-optics.md#What the custom lens costs", "docs/open-questions.md#Mechanical and optical", "hw/main-board/README.md#Before it is ordered"]
own_numbers = []
+++
<div class="split w75">
<div>

{{ page_table("docs/cost.md", nth=0, cls="tight cost") }}

[V] is a price seen on a seller's page, [E] an estimate. Low and High are for the whole line, in US dollars.

</div>
<div>

## How to read it

The high column stacks every worst case, including the industrial grade of the thermal core. About $3.8-5.4k is spent before that core has to be ordered. If the prototype disappoints, the project can stop there. The very first step, a camera and three lenses on a Raspberry Pi, is $330 to $830 and already shows whether the night picture is good enough ([in what order](#c-16)).

**About $4,000 of it is what any climate and 20 m of water cost:** windows before the cameras, a metal battery case, more machined parts, a seal in every joint.

**The custom lens pair is not in the total.** It would add $10,000 to $18,000 for a first pair. The table assumes ready-made screens with a lens on them.

## What moves the total

{{ page_table("docs/cost.md", "What moves the total", cols=[0, 1], cls="tight") }}

</div>
</div>

<div class="new"></div>

## Can the parts still be bought?

Nothing that its maker has ended goes into the goggle. All 148 part numbers on the boards were looked up on 23 December 2026, the scarce ones again a day later.

<div class="split w57">
<div>

{{ page_table("docs/part-forecast.md", nth=0, cls="tight") }}

### Only one maker

If one of these ends, the goggle has to change. None has ended, as far as could be read.

{{ page_table("docs/part-forecast.md", "Only one maker", cls="tight") }}

</div>
<div>

### What will hold up the boards

{{ page_table("docs/part-forecast.md", "What will hold up the boards", cls="tight") }}

### The FPGA and its twin

{{ page_table("docs/part-forecast.md", "A second FPGA for the same pads", cls="tight") }}

</div>
</div>

<div class="new"></div>

## Parts that were swapped

The first look found four discontinued parts, two that were ending and some made only for mild weather. The clock was changed for the cameras' timing. The boards now carry the parts in the third column, and every study was run again. Most of the new capacitors also stand more heat.

{{ page_table("docs/part-forecast.md", "Swapped on 2026-12-23", cls="tight") }}

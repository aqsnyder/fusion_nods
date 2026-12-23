+++
title = "What it costs"
lead = "About $13-16k for the whole programme, the bench prototype included. Nothing has been spent yet."
reads = ["docs/cost.md", "docs/roadmap.md", "docs/display-optics.md#What the custom lens costs", "docs/open-questions.md#Mechanical and optical", "hw/main-board/README.md#Before it is ordered"]
own_numbers = []
+++
<div class="split w75">
<div>

{{ page_table("docs/cost.md", nth=0, cls="tight cost") }}

[V] is a price seen on a seller's page, [E] an estimate. Low and High are for the whole line, in US dollars.

</div>
<div>

## How to read it

The high column stacks every worst case, including the industrial grade of the thermal core. About $3.4-4.8k is spent before that core has to be ordered. If the prototype disappoints, the project can stop there.

**The custom lens pair is not in the total.** It would add $10,000 to $18,000 for a first pair. The table assumes ready-made screens with a lens on them.

## What moves the total

{{ page_table("docs/cost.md", "What moves the total", cols=[0, 1], cls="tight") }}

## Hard to get

- **The FPGA's development kit**: 75 weeks at the factory once the distributor's stock is gone.
- **The main board's converters**: out of stock until May 2027.
- **The thermal core**: thin stock, and its two sellers want to know the end use.

</div>
</div>

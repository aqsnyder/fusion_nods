+++
title = "Power, delay and weight"
lead = "A goggle lives within three budgets. Each has a limit from the requirements and a design figure that a measurement will replace."
reads = ["docs/power.md", "docs/processing.md", "docs/mechanical.md", "docs/requirements.md", "hw/battery-board/README.md"]
own_numbers = []
+++
<div class="split">
<div>

## Power and running time

{{ draw("power", "Where the battery's power goes, finished goggle. Dark: at least; pale: at most.") }}

The goggle takes 5.7-7.5 W with the infrared lights off. Two 21700 cells hold about 36 Wh. That is 4.3 to 5.7 h, with 4 h required. With the flood light at full power it is 3.1 to 3.7 h.

{{ page_table("docs/power.md", "Battery", cls="tight") }}

Whether the pack gets two cells or four is still open (Q-23): twice the time against 140 g more at the back of the helmet.

</div>
<div>

## Delay

{{ page_table("docs/processing.md", "Latency budget", nth=0, cls="tight") }}
{{ page_table("docs/processing.md", "Latency budget", nth=1, cls="tight") }}

One row takes 7.4 µs. The low-light picture is never more than about 65 rows behind the world, plus whatever the screen adds of its own (Q-14).

**How it will be measured:** a light and a hot resistor in front of the cameras, a light sensor at the eyepiece, an oscilloscope on both. This rig is one of the first things to be built.

</div>
</div>

<div class="split w75">
<div class="keep">

## Supplies

{{ page_table("docs/power.md", "Rails", cls="tight") }}

</div>
<div class="keep">

## Weight

The head unit is 414 g as modelled, with the battery's plug in it, and 430-455 g with wiring and coatings, against a limit of 700 g. It balances 67 mm ahead of the eyes, 4 mm ahead of the mount's hinge. That pulls about 27% less on the neck than an AN/PVS-31A. The battery pack, 181 g, hangs on the other side of the head and pulls the helmet back into balance.

</div>
</div>

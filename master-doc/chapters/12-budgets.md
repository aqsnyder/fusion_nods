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

The goggle takes 6.2-8.7 W with the infrared lights off. Four 21700 cells hold 72 Wh. That is 7.4 to 10.5 h, with 8 h required, so it falls a little short if every load comes out at its highest. With the flood light at full power it is 5.5 to 7.0 h. In the cold less comes out of the cells; how much less has to be measured. A full charge from a USB-C charger takes about 8 h. Switched off, goggle and pack take about 1 mA together, so a full battery lasts about a year.

{{ page_table("docs/power.md", "Battery", cls="tight") }}

Four cells and not two, because an AN/PVS-31A runs at least 8 hours on its battery (D-60). Their weight hangs at the back of the helmet, where the goggle needs a counterweight anyway.

</div>
<div>

## Delay

{{ page_table("docs/processing.md", "Latency budget", nth=0, cls="tight") }}
{{ page_table("docs/processing.md", "Latency budget", nth=1, cls="tight") }}

One row takes 7.4 µs. The low-light picture is at most 0.5 ms behind the world, 0.6 ms at night, plus whatever the screen adds of its own (Q-14). Heat is older, because the thermal core itself takes about 8 ms.

**How it will be measured:** a light that blinks before the camera, hot water behind a turning disc with a slot before the thermal core, a light sensor where the eye would be, and an oscilloscope on all of them. This rig is one of the first things to be built.

</div>
</div>

<div class="split w75">
<div class="keep">

## Supplies

{{ page_table("docs/power.md", "Rails", cls="tight") }}

</div>
<div class="keep">

## Weight

The head unit is 445 g as modelled, with the battery's plug in it, and 446-456 g with coating, adhesive, solder and grease. The model's next version adds 4 g. The aim is to stay under 450 g, like an AN/PVS-31A: it will be close. It balances 66 mm ahead of the eyes, 2 mm ahead of the mount's hinge. That pulls about a fifth less on the neck. The battery pack, 419 g, hangs on the other side of the head and pulls the helmet back into balance.

</div>
</div>

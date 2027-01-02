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

The goggle takes 6.2-8.7 W with the infrared lights off. Four 21700 cells hold 72 Wh. In a warm room that is 7.3 to 10.5 h, with 8 h required, so it falls short if the goggle takes more than 8.0 W. With the flood light at full power it is 5.4 to 7.0 h. At -20 °C it runs about 7.9 h, at -40 °C 6.3 ([chapter 8](#c-08)). What isn't shown sleeps (D-151): with the low light alone, or the heat alone, a charge lasts two to three hours longer. A full charge from a USB-C charger takes about 8 h. Switched off, both take about 1 mA, so a full battery lasts about a year.

{{ page_table("docs/power.md", "Battery", cls="tight") }}

Four cells and not two, because an AN/PVS-31A runs at least 8 hours on its battery (D-60). Their weight hangs at the back of the helmet, where the goggle needs a counterweight anyway.

</div>
<div>

## Delay

{{ page_table("docs/processing.md", "Latency budget", nth=0, cls="tight") }}
{{ page_table("docs/processing.md", "Latency budget", nth=1, cls="tight") }}

One row takes 7.4 µs. The low-light picture is at most 0.6 ms behind the world, 0.7 ms at night, plus whatever the screen adds of its own (Q-14). Heat is older, because the thermal core itself takes about 8 ms.

**How it will be measured:** a light that blinks before the camera, hot water behind a turning disc with a slot before the thermal core, a light sensor where the eye would be, and an oscilloscope on all of them. This rig is one of the first things to be built.

</div>
</div>

<div class="split w75">
<div>

## Supplies

{{ page_table("docs/power.md", "Rails", cls="tight") }}

</div>
<div>

## Weight

The head unit weighs 438 g as modelled, with the battery's plug in it. Glue, solder and grease bring it to about 441 g. The aim is to stay under 450 g, like an AN/PVS-31A.

{{ page_table("docs/mechanical.md", "Mass budget (head unit)", cls="tight") }}

It balances 66 mm ahead of the eyes, 2 mm ahead of the mount's hinge. That pulls nearly a quarter less on the neck than an AN/PVS-31A. The battery pack, 437 g, pulls from behind.

</div>
</div>

<div class="new"></div>

## Where the last 10 g came off

Until 1 January 2027 the goggle weighed 449 g, so with glue and solder it would have missed its goal. Seven parts were drawn anew (D-146). Under 20 m of water the goggle's metal still bears 5 times the load at its weakest. The goggle gets 0.2 °C warmer at most, and a shop can still cut every part.

{{ fig("docs/assets/img/lighter.svg", "Cuts through the model as it was and as it is now. Orange is what came off, blue the thicker corners.", height=3.6) }}

{{ page_table("docs/mechanical.md", "Where the last 10 g came off", cls="tight metal") }}

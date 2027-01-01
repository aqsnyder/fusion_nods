+++
title = "Law and safety"
lead = "The goggle is legal to build, own and use in the US. It may not leave the country without a licence, not even in luggage."
reads = ["docs/export-control.md", "docs/low-light.md#Eye safety", "docs/power.md", "docs/toughness.md", "hw/battery-board/README.md", "docs/requirements.md#Compliance", "docs/display-optics.md#Layout and parallax", "docs/firmware.md#The three buttons", "docs/firmware.md#What it does by itself", "README.md"]
own_numbers = []
+++
<div class="law">

**This is engineering guidance, not legal advice.** The thermal core and the finished goggle must not leave the United States, by shipment, sale or in luggage, without a licence from the Bureau of Industry and Security. This document describes a personal project built from commercial parts. It holds no controlled or confidential maker's documents.

</div>

{{ page_table("docs/export-control.md", nth=0) }}

<div class="new"></div>

## Hunting, and where a goggle becomes a munition

Aiming through the gun's own sight changes nothing about the goggle's class, as long as it stays a goggle. The State Department's munitions list draws two lines:

{{ page_table("docs/export-control.md", "Hunting and the ITAR", cls="tight") }}

So there will be no clip-on thermal sight and no aiming laser of our own: either one is bought whole from a dealer. No part is drawn or tested for a gun's recoil. And although the goggle is measured against what the military wears, it is made for private use. Building it for a military or government body would change its class.

<div class="split">
<div class="keep">

## Rules of the project

{{ page_text("docs/export-control.md", "Working rules for this project") }}

</div>
<div class="keep">

## Safety in use

- **Infrared light:** LEDs only, no lasers. The flood is in the exempt group of IEC 62471. The spot is in risk group 1 and exempt beyond 0.27 m. Don't look into it from less than an arm's length. It goes on only by a long press, and off by itself when the goggle is flipped up.
- **Battery:** each cell is protected against too much and too little voltage, and the cable to the head is limited to 2.24 A. While the pack is built, the cells can deliver over 100 A into a slip. None is worn before one like it has been made to fail in a trial. **If it hisses, smells or smokes: helmet off at once,** away from its gas, then a lot of water ([chapter 8](#c-08)).
- **Battery plug:** better switch the goggle off before pulling it: front and rear button together for a second, and never where it smells of fuel. If it is torn out before, each screen board still takes its screen down in the right order (D-71). The open end stays live, 8.4 V: cap it before it gets wet ([chapter 8](#c-08)).
- **Flying:** a home-made battery pack may not go on an airliner. A camera battery may, and it runs the goggle too (D-132).
- **Charging:** only above 0 °C, and in a dry place. Take the battery pack out of a car that stands in the sun: its cells are made for 60 °C at most. On the hottest days keep it out of the sun altogether: black as it is, it gets up to 40 °C warmer than the air, and at 75 °C it switches itself off.
- **Walking:** the goggle hides the ground at your feet. Try it on level ground first.
- **Hunting:** state laws on night vision and thermal devices differ. Check them first.

</div>
</div>

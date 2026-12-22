+++
title = "Law and safety"
lead = "The goggle is legal to build, own and use in the US. It may not leave the country without a licence, not even in luggage."
reads = ["docs/export-control.md", "docs/low-light.md#Eye safety", "hw/battery-board/README.md", "docs/requirements.md#Compliance", "docs/display-optics.md#Layout and parallax", "README.md"]
own_numbers = []
+++
<div class="law">

**This is engineering guidance, not legal advice.** The thermal core and the finished goggle must not leave the United States, by shipment, sale or in luggage, without a licence from the Bureau of Industry and Security. This document describes a personal project built from commercial parts. It holds no controlled or confidential maker's documents.

</div>

{{ page_table("docs/export-control.md", nth=0) }}

<div class="split">
<div class="keep">

## Rules of the project

{{ page_text("docs/export-control.md", "Working rules for this project") }}

</div>
<div class="keep">

## Safety in use

- **Infrared light:** LEDs only, no lasers. The flood is in the exempt group of IEC 62471. The spot is in risk group 1 and exempt beyond 0.27 m. Don't look into it from less than an arm's length.
- **Battery:** each cell is protected against too much and too little voltage, and the cable to the head is limited to 2.24 A. While the pack is built, the cells can deliver over 100 A into a slip.
- **Battery plug:** switch the goggle off before pulling it. The screens lose their supplies in the wrong order otherwise, until their boards carry a small circuit against it (Q-75).
- **Walking:** the picture is at life size and comes from 34 mm above the eyes. It still hides the ground at your feet. Try it on level ground first.
- **Hunting:** state laws on night vision and thermal devices differ. Check them first.

</div>
</div>

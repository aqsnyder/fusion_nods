+++
title = "How it works"
lead = "Light goes in at the brow, through one chip, and out to the eyes. There is no computer in the path of the picture, and that is why it has almost no delay."
reads = ["docs/processing.md", "docs/display-optics.md", "docs/low-light.md", "docs/thermal.md", "docs/boards.md", "docs/requirements.md#System", "docs/requirements.md#Registration", "docs/index.md"]
own_numbers = ["2 °"]
+++
{{ draw("system_map", "Every unit of the goggle and what joins them. Blue is the way of the low-light picture, orange the way of the heat picture, olive is power.") }}

<div class="two">

## The way of a picture

**1. Seeing.** Each low-light camera reads its whole sensor 60 times a second, row by row. At night it adds four neighbouring pixels into one, which makes the picture calmer. The thermal core sends its picture at the same rhythm, because the chip gives all three the same starting signal.

**2. Correcting and scaling.** As each row arrives, the chip takes out the sensor's flaws and looks up where every pixel has to go on the screen. The lens in front of the eye stretches the picture a little, and this step undoes it. Only about 35 rows are ever held back, never a whole picture.

**3. Blending.** The heat picture is enlarged 2.9 times, bent to match the camera's view and mixed in. The wearer picks the mix: a blend, warm things highlighted, outlines only, heat only or low light only. Battery state and a sighting mark are added here too.

**4. Showing.** The rows go straight to the two screens, which run in step with the cameras.

If the thermal core is off, still starting or taking its reference picture, the low-light picture carries on without it.

## Why no computer

A small computer would collect a whole picture, work on it, and then wait for the screen's next refresh: 35-70 ms, or 25-30 ms with much care, at 5-10 W. Here the pixels never stop. That takes a programmable chip, an FPGA, and more work to design, but the delay drops to a fraction of a millisecond plus the screen's own.

{{ draw("latency", "Delay from light in to light out. Design figures; a test rig with a flashing light and a light sensor will replace them with measurements.") }}

## Cameras above the eyes

The cameras sit on the brow, not in front of the pupils. So the wearer sees the world from 34 mm higher up. Far away this makes no difference. Close up, things appear lower than the hand expects.

{{ draw("offset", "The camera sees a near object at another angle than the bare eye would.") }}

{{ page_table("docs/display-optics.md", "Layout and parallax", cols=[0, 2, 1], head=["Distance to the object", "Low light against the bare eye", "Heat against low light"], cls="tight") }}

Three things keep this harmless. It is the same in both eyes, so there is never a double picture. The cameras are 62 mm apart, a normal eye spacing, so depth looks natural. And the chip can shift the pictures to be exactly right at one distance, for example at 1 m for work with the hands. The prototype will show how much it bothers a person walking around (Q-16).

## What it shows in which light

{{ page_table("docs/low-light.md", "What to expect at night", cls="tight") }}

It is not as good as the best night vision tubes below starlight. There the heat picture and the goggle's own infrared light take over.

</div>

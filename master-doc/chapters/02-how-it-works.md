+++
title = "How it works"
lead = "Light goes in ahead of the eyes, through one chip, and out to them. There is no computer in the path of the picture, and that is why it has almost no delay."
reads = ["docs/processing.md", "docs/picture-path.md", "docs/firmware.md", "docs/display-optics.md", "docs/low-light.md", "docs/thermal.md", "docs/boards.md", "docs/requirements.md#System", "docs/requirements.md#Registration", "docs/calibration.md", "docs/index.md"]
own_numbers = ["2 °"]
+++
{{ draw("system_map", "Every unit of the goggle and what joins them. Blue is the way of the low-light picture, orange the way of the heat picture, olive is power.") }}

<div class="two">

## The way of a picture

**1. Seeing.** Each low-light camera reads its sensor 60 times a second, row by row, as far as the screens show it. At night it adds four neighbouring pixels into one, which makes the picture calmer. On a dark night, while the head is still, it can also gather light for two or four times as long. The thermal core sends its picture at the same rhythm, because the chip gives all three the same starting signal.

**2. Correcting and scaling.** As each row arrives, the chip takes out the sensor's flaws. At night it also averages the last pictures, each moved to where the head has turned since. Then it looks up where every pixel has to go on the screen. The lens in front of the eye stretches the picture a little, and this step undoes it. It also takes out what sits crooked in this one goggle, so that both eyes and the heat line up ([chapter 7](#c-07)). In the simulation no more than 63 rows are held back at any place, never a whole picture.

**3. Blending.** The heat picture is enlarged 2.9 times, bent to match the camera's view and mixed in. The wearer picks the mix: a blend, warm things highlighted, outlines only, heat only or low light only. A line below the middle shows battery, mode and warnings.

**4. Showing.** The rows go straight to the two screens, which run in step with the cameras. [Chapter 7](#c-07) shows what comes out.

If the thermal core is off, still starting or taking its reference picture, the low-light picture carries on without it. And if a low-light camera fails, both eyes still get the heat.

A second, much smaller chip minds everything that is not a pixel: the buttons, the exposure, the battery, and switching off when the goggle is flipped up.

## Why no computer

A small computer would collect a whole picture, work on it, and then wait for the screen's next refresh: 35-70 ms, or 25-30 ms with much care, at 5-10 W. Here the pixels never stop. That takes a programmable chip, an FPGA, and more work to design, but the delay drops to a fraction of a millisecond plus the screen's own.

{{ draw("latency", "Delay from light in to light out. Design figures; a test rig with a flashing light and a light sensor will replace them with measurements.") }}

## Cameras level with the eyes

The two low-light cameras stand at the height of the eyes and 84 mm ahead of them. So everything appears where it is. Only near things look a little larger, as if the wearer leaned forward.

{{ draw("offset", "The camera stands on the eye's own line of sight, but closer to the object, so the object fills a wider angle.") }}

{{ page_table("docs/display-optics.md", "Layout and parallax", cols=[0, 2, 1], head=["Distance to the object", "Low light against the bare eye", "Heat against low light"], cls="tight") }}

The cameras are 62 mm apart, a normal eye spacing, so depth looks natural. The thermal camera sits between them. Far away its picture lies exactly on the other one. Inside 3 m the two come apart sideways, by the same amount in both eyes. For near work the chip has a second setting, and heat drawn as an outline forgives more than a blend (Q-16).

What the goggle shows in which light: [chapter 10](#c-10).

</div>

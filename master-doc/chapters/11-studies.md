+++
title = "Simulated before it is built"
lead = "Nothing on this goggle has been measured yet, because nothing has been built. What can be known beforehand has been worked out: on the real copper, on the real circuit, with real lens shapes and in the CAD model."
reads = ["docs/boards.md#Tool flow", "docs/boards.md#Do the lanes arrive together?", "docs/mechanical.md", "docs/toughness.md", "docs/aiming.md", "docs/display-optics.md", "docs/picture-path.md", "docs/calibration.md", "docs/firmware.md", "mechanical/optics/README.md", "mechanical/strength/README.md", "mechanical/heat/README.md", "mechanical/radio/README.md", "mechanical/aiming/README.md", "docs/requirements.md#Power", "hw/main-board/README.md", "hw/battery-board/README.md", "hw/ui-board/README.md"]
own_numbers = []
+++
<div class="split w57">
<div>

## What was asked, and of what

**Supply loops.** A converter switches current millions of times a second, and the FPGA draws its own in bursts. The smaller the loop that such a current runs in, the less it disturbs the sensors. Every loop is computed from the copper as drawn.

**Voltage lost in the copper.** The FPGA's core takes 2.5 A at under one volt. A few hundredths of a volt lost on the way would stop it.

**Heat.** Each board, layer by layer, with the heat of its chips, the pads and the housing around it.

**Impedance.** The lines that carry pictures work only if their width and distance to the ground plane fit each other.

**Return paths.** Every fast signal needs an unbroken plane beside it. Gaps are found and listed.

**Lanes.** The picture of a camera crosses two boards, the flex between them and two plugs. Do its four lanes arrive together with their clock?

**Memory lines.** The bus to the memory as a whole, with the worst bits on every line: does each bit still arrive?

**Circuit.** Supplies, switches and their order, simulated from the schematic, with the makers' models where they exist and our own simple ones where not.

</div>
<div>

## {{ study_count(True) }} of {{ study_count() }} results are inside their limits

{{ totals() }}

{{ compared() }} more have no limit. They are there to compare, such as a board without the soft pads that it gets.

A study belongs to one version of a board. When the board changes, the project's checks report the study as out of date until it has been run again.

These are estimates. They catch mistakes; they don't replace the measurements in each board's bring-up list. Where a chip's maker publishes no model, such as the charger's or the battery gauge's, its own behaviour is not simulated.

</div>
</div>

<div class="new"></div>

<div class="split">
<div class="keep">

## On the mechanical side

- **Overlaps:** none between solids, at 58, 64 and 72 mm eye spacing.
- **Boards against metal:** 527 components, each checked against every part around it. The closest is 0.28 mm from the metal.
- **Walls:** 0.40 mm in one small place, 0.5 mm nearly everywhere.
- **Water:** no way in over 0.6 mm, a wall behind every ring ([chapter 8](#c-08)).
- **Assembly:** every part gets in, every screw can be reached.
- **Cutters, slides:** whether tools of real length get to every face of the 25 metal parts, and the eyepieces slide without jamming ([chapter 13](#c-13)).
- **On the helmet:** 13 mm free to the brim, every camera sees past the mount.
- **Behind a rifle:** a red dot lines up at four heights, with two kinds of sight.
- **Strength:** nine metal parts and the windows under 20 m of water, the metal also in an aircraft's hold and under knocks. Under water the least to spare is 2.6 times ([chapter 8](#c-08)).
- **Vibration:** the goggle first rings at 139 Hz, its boards from 1,580 Hz up. In a truck the thermal core gets less than a third of what it allows.
- **Falls:** how far the circuit boards bend on bare concrete, and how hard a goggle is stopped in its case ([chapter 8](#c-08)).
- **Seals:** the squeeze on each, what damp and sand do there ([chapter 8](#c-08)).
- **Screws, rings, buttons:** whether each of 75 screws clamps and holds, each ring reaches its stop ([chapter 8](#c-08)), each button clicks ([chapter 7](#c-07)).
- **Heat:** screens 24.8 °C above still air, in full sun 43.
- **The battery in the frost, a failing cell, a radio nearby, fog, ice and sparks** ([chapter 8](#c-08)).

## Both eyes and the heat in line

- **Calibration:** six made-up goggles, measured by photographs through their eyepieces. Between the eyes they were 0.25 to 1.65° off, up and down, and 0.02 to 0.05° afterwards ([chapter 7](#c-07)).

The files of all studies are in the project's repository, next to the boards and lenses they belong to.

</div>
<div class="keep">

## On the optical side

- **Eyepiece:** four designs, traced in two programs that agree to 0.0004 µm.
- **Making it:** 400 builds of each lens on paper with random errors in place, tilt, thickness and glass.
- **Turned to focus,** it moves its picture: between the eyes one goggle in ten is 0.53° off after a dioptre, 0.06° with its lenses in the middle ([chapter 7](#c-07)).
- **The sun in an eyepiece:** how warm its screen gets ([chapter 8](#c-08)).
- **Infrared light:** beam, range and eye safety, from the makers' figures.
- **Near things:** what is sharp at which distance, by which lens ([chapter 5](#c-05)).
- **Light at night:** electrons in a pixel, of our camera, others and an image tube, tried on what people could read through real goggles ([chapter 10](#c-10)).

## Inside the FPGA

- **Picture path:** both eyes, each kind of lens and core, by day and by starlight, against an exact calculation: no pixel missing, half a brightness step off.
- **Noise reduction and longer exposures:** bit for bit as calculated, also when the memory chip stops.
- **What a camera sends,** row for row by Sony's data sheet, also when it stops, loses a row or is missing. And a thermal core that answers early or late.
- **Slow lines:** cameras, screens and lights switched on and set up, with parts that don't answer.
- **Size:** 66 % of the chip's logic, 80 % of its memory blocks ([chapter 7](#c-07)).

## Inside the microcontroller

- **The finished program,** instruction by instruction on a simulated chip in a simulated goggle: always in time, and at work for two fifths of it at most.
- **160 storms** of random buttons, flips, light and broken parts: the picture came back after each, and no part was treated wrongly.
- **New software:** the plug pulled at 235 moments, 16 kinds of wrong file, a new version that hangs or shows no picture. A version that works always came back.

</div>
</div>

<div class="new"></div>

## How it could go wrong without them

Twelve examples of what the studies and checks changed.

<div class="split">
<div>

**The main board would have reached 117 °C** on the hottest day. The first housing touched only the FPGA, and the converters beside it stayed far too hot. Then it reached down to five chips, and the warmest place was at 103 °C. A second look, at every part where it sits, found four small ones that are made for 85 °C and would have got up to 92. Now it touches three more converters: 87 °C.

{{ plot("main-board", "Hottest day, a pad on the FPGA only", "Before: a pad on the FPGA only. The converters at the right stay hot.", inches=4.7, crop=[0, 0, 1, 0.27]) }}

**The battery lid could not be unhooked** with the cells in place, the thermal lens's O-ring sat where the lens is too thin to touch it, and one flat cable had no slack to be plugged in. A check for overlaps can't see any of this. Taking the model apart step by step did.

**The main board had the wrong clock.** Writing out the FPGA's picture path showed that its 25 MHz can't become the 148.5 MHz that the cameras need, not in one step. A 27 MHz clock of the same size took its place.

**An early lens design was too good to be true.** Two of its elements overlapped by 1.9 mm half way to the rim. Every gap is now measured at four distances from the middle.

**The goggle could not have been worn.** A head, a helmet and its mount in 3D showed the housing inside the helmet's brim, and further back than the mount can reach. It moved 20 mm forward. When that left the brow nothing to give, the cameras came down to the eyes, below the brim, where a rifle's sight works too.

</div>
<div>

**The lens could have touched the screen.** Turned all the way in, the first lens would have met the screen 0.2 mm before its stop. Now the stop comes first, with 0.19 mm of air left.

**The thermal core would not have got its voltage.** While its shutter moves it takes 1.03 A. The main board was laid out for 0.7 A, and 3.08 V would have arrived where the core needs 3.14. Now 3.24 V do.

**The FPGA would have switched the cameras on by itself.** Until it is loaded, 0.4 s at every start, it pulls all of its lines up a little. That stands in its data sheet and in no simulation of ours. Now resistors on the camera boards hold against it, and the thermal core gets its supply first.

**The screens would have stayed dark.** Each screen's board holds it in reset until its supplies stand, as a rule for 130 ms. The program spoke to it after 125. Now the board is quicker, and the program waits longer.

**The cameras' lanes did not arrive together.** Each board was right by itself. Added up from chip to chip, one lane came 86 ps after its clock, where the standard leaves 56. In other places on the flex it is 28 at most.

**The FPGA's quiet supplies were far from their capacitors.** They feed its clocks and the lines to cameras and screens. The way from ball to capacitor had up to 10.4 nH, with 2 allowed. Now each group has its own below: 1.8 at most.

**The button board would overheat without a pad.** With both lights on it gives off about 1.0 W, which in still air is far too hot. A 2.4 mm soft pad to the housing brings its copper to about 70 °C against a 45 °C housing.

{{ plot("ui-board", "start-and-stop-7-4-v-typical-leds.png", "The flood driver switched on and off within 2 ms, seen as the voltage at the resistor that measures its current: it settles at 0.90 A and does not overshoot.", inches=4.7, crop=[0, 0.15, 1, 0.5]) }}

</div>
</div>

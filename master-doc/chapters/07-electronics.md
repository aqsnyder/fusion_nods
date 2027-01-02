+++
title = "The electronics"
lead = "Ten circuit board designs, all drawn in KiCad for this project. Those of the goggle are fitted to its CAD model. Each has been through the same set of studies on its real copper."
reads = ["docs/boards.md", "hw/main-board/README.md", "hw/sensor-board/README.md", "hw/thermal-flex/README.md", "hw/display-board/README.md", "hw/battery-board/README.md", "hw/ui-board/README.md", "hw/camera-flex/README.md", "hw/led-boards/README.md", "hw/thermal-adapter/README.md", "hw/screen-adapter/README.md", "docs/bench.md", "docs/power.md", "docs/low-light.md#Board B", "docs/decisions.md", "hw/lib/CHECKED.md", "docs/picture-path.md", "gateware/README.md", "docs/calibration.md", "docs/firmware.md", "firmware/README.md", "docs/mechanical.md#Do the buttons click?"]
own_numbers = []
+++
<div class="split w75">
<div>

{{ fig("docs/assets/img/boards/all.png", "Every board of the goggle and the two adapters for the bench, drawn by KiCad at one scale. All are revision 0.1; none has been ordered.", 6.3, height=5.2) }}

</div>
<div>

## The set

One main board does the thinking. Around it sit small boards at the places they serve, joined by flexes and thin cables. Splitting it up has a second use: if the thermal core or the sensor changes, only its own small board changes.

{% for folder, letter, name, n in repo.BOARDS %}
{% if letter %}**{{ letter }}. {% else %}**{% endif %}{{ name }}{% if n > 1 %}, {{ n }} per goggle{% endif %}.** {{ {"main-board": "Computer, memory and all supplies of the head unit.", "sensor-board": "The image sensor and its three supplies.", "thermal-flex": "Joins the thermal core to the main board.", "display-board": "Supplies and starts one screen.", "battery-board": "Protects, measures and charges the battery cells.", "ui-board": "Three buttons, two drivers for the infrared LEDs.", "camera-flex": "39 conductors from a sensor board to the main board.", "led-boards": "One infrared LED each, on aluminium. A set is three.", "thermal-adapter": "Joins the thermal core to the development kit.", "screen-adapter": "Joins a screen board to the development kit."}[folder] }}

{% endfor %}

</div>
</div>

<div class="new"></div>

## How they are joined

{{ page_table("docs/boards.md", "What joins them in the goggle") }}

Every logic signal between the main board and the cameras, the core and the screens is 1.8 V. The complete pin lists are on the project's [electronics page](boards.md).

<div class="split w75">
<div>

{{ fig("docs/assets/img/boards/lanes.svg", "When the four lanes of each camera and of each port of a screen arrive, against their clock. Calculated from the copper of all boards on the way, their vias, plugs and cables.", 5.6) }}

</div>
<div>

### Do the lanes arrive together?

A camera sends its picture over four lanes beside a clock. At 1,782 Mbit/s a bit lasts 561 ps, and the standard leaves the wiring a tenth: 56 ps, as long as a signal takes for 8 to 10 mm of track.

No board can tell alone whether that is kept. So a program follows every line from chip to chip. It found the cameras' lanes up to 86 ps off. The five pairs then took other places on the flex, where a long way on one board meets a short one on the next, and at most 28 ps are left (D-114).

### Where does their ground meet the housing?

At every screw of the main, camera, screen and button boards: its head presses on bare ground. A spark, or a radio's waves, runs off into the metal there and not along the cameras' lines. The battery board is kept apart on purpose (D-118).

</div>
</div>

<div class="new"></div>

## A. Main board

<div class="split w75">
<div>

{{ fig("docs/assets/img/boards/main-board.png", "Main board, 92.4 x 24.0 mm, both sides. The two large chips are the memory and the FPGA.", 5.6) }}

</div>
<div>

The goggle's computer. It takes in two cameras and the thermal core, drives both screens, and makes every supply of the head unit from the battery.

- **FPGA**, an Efinix Ti180: every pixel goes through it.
- **Memory**, 8 Gbit of LPDDR4, for noise reduction. No picture has to wait in it.
- **Microcontroller**, an STM32G474: buttons, exposure, motion sensor, battery, start and stop.
- **Seven converters** of one type with the inductor inside.

They fit because the board has 12 layers, with six for signals, each beside a ground plane. Its long, notched shape follows the housing.

The FPGA and the microcontroller each have a twin that fits the same pads, in case one can't be bought.

{{ facts("main-board", ["Size", "Layers", "Lines", "Fab"]) }}

</div>
</div>

<div class="new"></div>

## The main board's supplies

<div class="split">
<div>

{{ plot("main-board", "Typical delays", "Simulated start and stop. The supplies come up in the order the FPGA and the memory ask for: first the FPGA's core, then 1.8 V, then the memory's 1.1 V, last screens and cameras.", inches=4.7, height=5.4) }}

</div>
<div>

The FPGA and the memory can be damaged if their supplies come in the wrong order. So each step waits for the one before in hardware, and the firmware only gives the start.

Battery and USB-C can both feed the board; a small switch takes the one that is there. The battery's plug can be pulled and its contacts touched, so the two data lines beside the power are guarded against static: in simulation a spark leaves the chip behind them 0.25 A of the 1.3 that it bears. The thermal core gets its 3.3 V before the FPGA has any supply. Until that is loaded, 0.4 s at every start, it pulls all of its lines up a little, and nothing should push into a core that is off (D-104). While its shutter moves the core takes 1.03 A, and 3.14 V have to arrive even then. So this supply is set to 3.40 V (D-100).

{{ plot("main-board", "Hottest day, the eight pads of the model", "Heat, layer by layer, on the hottest day: the housing at 74 °C, soft pads on eight hot parts. The warmest place: {result}. With pads on five parts only, as in the last version, a camera's connector would have come to 92 °C, where 85 are allowed (Q-60).", inches=4.7) }}

</div>
</div>

<div class="new"></div>

## The main board's studies

<div class="two">

{{ results("main-board") }}

</div>

<div class="new"></div>

<div class="split">
<div>

{{ plot("main-board", "0.95 V core to the FPGA", "The FPGA's core supply: where its current flows and how much voltage is lost on the way. {result}, {limit} allowed.", inches=4.7) }}
{{ plot("main-board", "0V95: U7 VIN-GND, input cap C30 (10u 0805)", "The hot loop of the converter for the FPGA's core. The smaller this loop, the less it disturbs everything else: {result}, {limit} allowed.", inches=4.7, crop=[0, 0, 1, 0.37]) }}

</div>
<div>

{{ plot("main-board", "Camera L, clock", "The clock of the left camera, from connector to FPGA, and a cut through the pair of lines at the scale of a hair. {result}, {limit} wanted.", inches=4.7) }}
{{ plot("main-board", "Fast signals over an unbroken plane", "Return paths: every fast track and every change of layer, checked for the ground plane it needs beside it. {result}.", inches=4.7) }}

### Open before it can be ordered

The converters are out of stock until spring 2027 ([chapter 14](#c-14)). Every board stands on layers that a fab lists (D-116). Its engineers still have to look at the deep, fine holes of this one (Q-56). The lines to the memory work by our own calculation, shown on the next page; it should be repeated with the chip makers' own models (Q-58).

</div>
</div>

<div class="new"></div>

## The lines to the memory

To take out noise, the FPGA keeps the last pictures in a memory chip next to it. 32 lines carry the data, 2.5 billion bits a second each. The board has room only for lines narrower than the FPGA's maker asks for. So all of them were worked out together on the real copper, with every neighbour switching at the same moment.

{{ fig("hw/main-board/main-board.membus/eyes.png", "The voltage at the receiving chip on the line with the least to spare, one bit after another laid over each other. Blue: random bits on all lines. Orange: the worst that any bits can do. Grey: what the memory needs, or takes for itself. The picture is good while orange stays clear of grey.", height=3.3) }}

<div class="split w32">
<div>

{{ fig("hw/main-board/main-board.membus/windows.png", "When each line can be read, writing at full speed in the worst case. The grey band is the time in which all lines of a byte can be read at once.", height=2.6) }}

</div>
<div>

**It works by this calculation.** A bit lasts 400 ps. After everything the memory takes, 102 ps are left when writing and 84 ps when reading, where at least 60 ps were asked. Lines as wide as the maker asks for would leave 130 ps.

**One setting decides.** The memory has to end its lines in a resistor inside the chip. The FPGA's design tool starts with that switched off, and then only 36 ps are left when writing.

</div>
</div>

<div class="new"></div>

## B. Camera sensor board

<div class="split w75">
<div>

{{ fig("docs/assets/img/boards/sensor-board.png", "Camera sensor board, 23.4 x 23.4 mm. Front with the sensor, back with everything else.", 5.6, height=2.05) }}
{{ results("sensor-board", ["loops", "rails", "thermal", "impedance", "returns"]) }}

</div>
<div>

One behind each low-light lens. The front carries only the image sensor. Its back has three quiet supplies and the plug for the camera flex. Lands and supplies agree with Sony's data sheet (Q-50).

The sensor wants 1.1, 1.8 and 3.3 V in this order and the reverse when it is switched off. Resistors, capacitors and two diodes do it, so no firmware can get it wrong. Five more resistors hold its inputs down until the FPGA is loaded (D-105).

Both sensors take their timing from the FPGA, so both eyes see the same instant.

The board gives off 1.0 W, most of it in the sensor. The camera cell is its heat sink: in the goggle the sensor stands 5 °C above the housing. On the hottest day it comes to 83 °C at most, and 85 are allowed. It should never run bare for long.

{{ plot("sensor-board", "1.8 V enable, typical thresholds", "The three supplies switched on and off, simulated.", inches=4.0, height=1.45) }}
{{ results("sensor-board", ["spice"]) }}

</div>
</div>

<div class="new"></div>

## C. Thermal flex and camera flex

<div class="split">
<div>

{{ fig("docs/assets/img/boards/thermal-flex.png", "Thermal flex, 41.0 mm long. The wide end plugs into the core, the tail into the main board.", 4.7, height=1.85) }}

The thermal core's plug is on its back, the main board lies below it. A flexible circuit of two copper layers folds down between them in three bends of 1.2 mm radius. It carries 16 bits per pixel side by side, the clock, the control lines, the core's USB and its supply. Two resistor dividers on it hold two of the core's inputs at the level the maker asks for.

{{ results("thermal-flex") }}

</div>
<div>

{{ fig("docs/assets/img/boards/camera-flex.png", "Camera flex, 12.0 x 25.1 mm, one per camera.", 4.7, height=1.85) }}

The camera flex has no parts, only 39 straight conductors over a ground plane. Five pairs of them carry the picture, each with a ground on both sides. The contacts are numbered so that no pair crosses another between the sensor and the FPGA.

Both flexes are made to be bent once. Before they are ordered, paper copies will be folded into a printed housing (Q-71).

{{ results("camera-flex") }}

</div>
</div>

<div class="new"></div>

## D. Screen board

<div class="split w75">
<div>

{{ fig("docs/assets/img/boards/display-board.png", "Screen board, 33.4 x 34.1 mm. All parts are on the front; the back is bare, so that soft pads can cool it.", 5.6, height=2.3) }}
{{ results("display-board", ["loops", "impedance", "returns"]) }}

</div>
<div>

One behind each screen. It makes the three supplies the screen needs: 1.8 V, 5.9 V and minus 4.5 V.

**The screen can be damaged if they come in the wrong order.** A sequencer chip starts them in steps of 30 ms and takes them back in reverse, whatever the main board does. A pulled plug doesn't break that order either: see the next page. Until all three stand, the board holds the screen in reset, and the firmware speaks to it only after that (D-111).

The picture comes in through 30 coax wires, each about as thin as a hair, in a cable that bends when the pod slides. Three of them carry the supply (Q-59).

**It feels how warm and how damp it is** beside the screen (D-144). So the firmware darkens the screens in time, and says DAMP when the bag that dries the pod is full.

{{ results("display-board", ["rails", "thermal"]) }}

</div>
</div>

<div class="new"></div>

## When a plug is pulled

<div class="split w75">
<div>

{{ plot("display-board", "Battery plug pulled, white picture", "The battery plug pulled on an all-white picture, simulated. The board starts at the left; the plug lets go at 160 ms.", inches=5.0) }}

</div>
<div>

The battery plug can be taken off while the goggle runs, and a pod's own cable can come loose. Nobody has switched off first. The screen board then ends the picture by itself:

- **0.2 ms after the pull** the reset falls and the minus supply goes off.
- **2.8 ms later** the 5.9 V goes off.
- **The 1.8 V stays about 5 ms longer** and goes last.

Five capacitors, 500 µF together, hold the charge for this. A switch keeps it from flowing back into the cable, and two small watch chips see to the order. No firmware takes part (D-71).

**The same switch keeps every start gentle** (D-144): the capacitors fill in 30 ms with 0.1 A, however suddenly the 5.3 V come. It never lets more than 1.15 A through for long, so a short on one screen's board leaves the other eye its picture.

All fourteen simulated cases pass. In the tightest, a pod's cable pulled at the lowest voltage, the 1.8 V still stays 2.1 ms longer than the 5.9 V. What the screen draws in these milliseconds is stated nowhere: the simulation assumes 0.2 A.

{{ results("display-board", ["spice"]) }}

</div>
</div>

<div class="new"></div>

## E. Battery board

<div class="split w75">
<div>

{{ fig("docs/assets/img/boards/battery-board.png", "Battery board, 56.0 x 15.2 mm, with USB-C and the plug of the cable to the front.", 5.6, height=2.6) }}
{{ results("battery-board", ["loops", "rails", "spice"]) }}

</div>
<div>

It sits under the four 21700 cells in the pack and does four jobs.

- **Protects** each cell from too much and too little voltage and from a short circuit, with a 5 A fuse behind that.
- **Balances and measures**, so that the goggle can show the charge left.
- **Charges** from any 5 V USB-C source at 1.5 A, which takes four cells about 8 h. A soft pad under the charger leads its heat into the metal case. The goggle can run meanwhile.
- **Limits the cable** to 2.24 A, so a crushed cable on the helmet does no harm.

**Its protection chip first has to learn this pack.** As delivered it keeps the pack off, and would cut the goggle off below 0 °C. A Raspberry Pi writes its 78 settings in (D-109).

{{ plot("battery-board", "Charging at 1.5 A in the pack, soft pad to the tray, 35 °C outside", "Heat while charging in the closed pack, 35 °C outside, on the outer and the first inner copper layer. The hottest place: {result}. The table below shows what the pad is worth.", inches=4.0, crop=[0.035, 0.24, 0.5, 0.55]) }}
{{ results("battery-board", ["thermal"]) }}

</div>
</div>

<div class="new"></div>

## F. Buttons, light drivers and light boards

<div class="split w75">
<div>

{{ fig("docs/assets/img/boards/ui-board.png", "Button and light driver board, 25.6 x 23.1 mm. Outer side with the buttons, inner side with the drivers.", 5.6, height=2.9) }}
{{ results("ui-board") }}

</div>
<div>

Three buttons and two drivers for the infrared LEDs. Each driver holds the current at 0.90 A by a resistor, so no fault in the FPGA or firmware can raise it. A light is on only while the microcontroller **and** the FPGA both ask for it. When the housing gets warm, the program lowers them.

{{ fig("docs/assets/img/boards/led-boards.png", "The infrared light boards: two floods and the round spot, on aluminium.", 4.0, height=2.2) }}
{{ results("led-boards") }}

</div>
</div>

<div class="new"></div>

## The first prototype

{{ fig("docs/assets/img/bench/wiring.svg", "One eye on a table, from above, with every connector where it really is. Grey comes in the kit's box, blue is ours, white is bought. The numbers are those of the wire tables on the page about the bench.", height=4.3) }}

<div class="split">
<div>

Before any board of the goggle is ordered, one eye is built on a table around the FPGA maker's development kit, which carries the same FPGA as the main board. A bought camera module, a used thermal core and a $5.79 board with the same microcontroller complete it.

Every plug and every wire is worked out, and a program follows each through the boards as they are drawn, from the FPGA's ball to the last pin.

</div>
<div>

That turned up two things that the kit's guide doesn't say:

- The slow lines of the screens' connectors lead nowhere as the kit is sold. They go by wire from another card.
- The kit starts an example design by itself. It drives the pins on which the thermal core will sit, so it is erased first.

</div>
</div>

<div class="new"></div>

## Thermal adapter, for the bench

<div class="split w75">
<div>

{{ fig("docs/assets/img/boards/thermal-adapter.png", "Thermal adapter, 51.5 x 46.0 mm.", 5.6, height=2.2) }}
{{ results("thermal-adapter", ["loops", "rails", "thermal", "impedance"]) }}

</div>
<div>

It joins a thermal core to the kit. Because that is an unproven host for an expensive core, every signal is buffered at 1.8 V and the supply is switched, filtered and limited.

The input stands a wrong 12 V supply: the fuse chip lets the board's 5 V rise to 5.4 V, which its parts stand, and then switches off.

In the goggle the thermal flex takes its place.

{{ results("thermal-adapter", ["returns", "spice"]) }}

</div>
</div>

<div class="new"></div>

## Screen adapter, for the bench

<div class="split w57">
<div>

{{ fig("docs/assets/img/boards/screen-adapter.png", "Screen adapter, 42.0 x 23.1 mm.", 4.4, height=2.3) }}

It joins the kit to the goggle's own screen cable, so that the same screen board and the same cable are tried as in the goggle (D-95). The screen must never see more than 5.5 V: a fuse chip holds the supply under that, also when it is turned up to 12 V.

### Checked against the makers' drawings

No part's footprint was taken on trust. Our own drawings of the unusual parts were compared with the makers' drawings and files, pad by pad, and the plugs with photographs of the kit. This found four mistakes that no rule check sees, all corrected:

- LED pads 0.4 mm off,
- copper under a connector's contacts,
- a screen connector that faced the wrong way,
- and a thermal adapter whose plug was turned round, so that it would have lain across the kit's card.

</div>
<div>

{{ results("screen-adapter") }}

</div>
</div>

<div class="new"></div>

## Inside the FPGA

<div class="split w75">
<div>

{{ fig("docs/assets/img/gateware/view-heat.jpg", "What the simulated chip sends to the left eye, seen through the eyepiece: heat in amber over low light. The scene is our own drawing: a boar at the fence, a deer at the edge of the wood, and in the middle, as a white point, the dot of a rifle's sight. Green: the signs for the wearer, all of them at once.", 5.5) }}

{{ fig("docs/assets/img/gateware/view-heat.jpg", "The signs, larger: battery with the hours left, the mode, what the heat is lined up for, and a warning that the goggle's own infrared light is on", 5.4, crop=(0.38, 0.868, 0.62, 0.912)) }}

</div>
<div>

The way of the picture is written, for both eyes. It was simulated at full size and in real time with made-up cameras that keep the timing of the real ones, and every pixel for the screens was compared with an exact calculation. No FPGA has run it yet.

**It fits.** Both eyes take 66 % of the chip's logic, 80 % of its memory blocks and 53 % of its multipliers, by our own count.

**It is quick.** From a camera pixel's arrival to its departure for the screen it takes 0.12 to 0.51 ms, by starlight up to 0.59. Behind the shorter lens it is up to 0.72.

**It is right.** Half a brightness step of 255 off, no pixel missing. Everything is within 0.11 mrad of its place on average, and at the left and right edge within 1.

**It holds up.** When the thermal core stops, the heat goes and the low-light picture stays as it was. When its picture comes too early or late, the goggle moves its start (D-103). When a camera stops, its eye still gets the heat, and the other eye loses nothing (D-99). When the memory chip stops, the night picture is only noisier.

**Is the chip fast enough?** Only its maker's tool can say (Q-15).

### What it changed

- **The main board's clock** is 27 MHz instead of 25 ([chapter 11](#c-11)).
- **The memory chip is out of the picture's way.** The FPGA holds up to 83 camera rows and 96 thermal rows itself.
- **The screens have to be drawn slowly,** without long pauses. That is the first thing to try on a real one (Q-86).
- **The cameras have to sit straight,** to 1°. A camera that is turned needs more rows than the chip has room for (D-149).
- **Cameras and screens keep step.** By the lens, the cameras read fewer rows (D-93) or the screens show fewer (D-98). So lenses from 5 to 8.5 mm fit that draw their edge 17 to 26 % shorter.

</div>
</div>

<div class="new"></div>

### By starlight

<div class="two">

{{ fig("docs/assets/img/gateware/starlight-one.png", "One picture, a sixtieth of a second, on a clear night without a moon: one electron in a pixel. The eye would average about six of these by itself.", 4.7) }}

{{ fig("docs/assets/img/gateware/starlight-clean.png", "The same with noise reduction: the edge of the wood, the fence and the boar. The wearer walks, and so does the boar.", 4.7) }}

</div>

<div class="two">

**The chip averages up to 16 pictures.** A head is never still, so the microcontroller works out from the motion sensor how far each of 135 parts of the picture has moved since the last one, and the chip lays the average there. In clear starlight that is worth 8 times the light (D-77).

**What moves by itself leaves no ghost.** Where the new picture differs from the average by more than graininess explains, the average starts anew.

**It costs 0.09 ms.** The new picture goes straight through, and the average comes to it from the memory chip.

**It has limits.** What moves by itself stays grainier than what holds still. While the wearer walks, the ground near the feet may blur, because the motion sensor feels how the head turns but not that it moves forward (Q-88). And what is the same in every picture, such as a warm sensor's own pattern, doesn't average out (Q-87).

</div>

<div class="new"></div>

### While the head is still

<div class="two">

{{ fig("docs/assets/img/gateware/clouds-one.png", "Under clouds without a moon, with noise reduction: one electron in a pixel in five pictures. The outline of the wood shows, posts and boar can only be guessed.", 4.7) }}

{{ fig("docs/assets/img/gateware/clouds-four.png", "The same light, with exposures of four pictures' time: the trees, the posts and wires of the fence, and the boar as a dark patch.", 4.7) }}

</div>

<div class="two">

**The cameras can gather light for longer.** They add noise of their own each time they are read, under clouds far more than the light brings. So while the head is still, the chip leaves out one or three starts in a row, and the cameras expose for the time of two or four pictures (D-82). In clear starlight noise reduction is then worth 20 times the light.

**The wearer still sees 60 pictures a second.** The chip fills the ones between from the average in the memory chip, moved to where the head has turned.

**It costs hardly anything.** 600 logic cells, no memory and no part. What moves by itself is renewed 30 or 15 times a second and smears over that time. The heat stays as quick as it was.

**It has to be tried on the camera.** Sony describes this way of exposing longer in the data sheets of two sister sensors, not in this one's (Q-90).

</div>

<div class="new"></div>

{{ fig("docs/assets/img/gateware/screens.jpg", "Both screens as the FPGA draws them. The picture is bent and its colours lie a little apart, so that the lens straightens the one and joins the others.", 9.7, height=1.4) }}

<div class="four">

{{ fig("docs/assets/img/gateware/view-highlight.jpg", "Only what is hot is coloured", 2.4) }}
{{ fig("docs/assets/img/gateware/view-outline.jpg", "An outline round it, for aiming", 2.4) }}
{{ fig("docs/assets/img/gateware/view-low-light.jpg", "Low light alone", 2.4) }}
{{ fig("docs/assets/img/gateware/view-heat-only.jpg", "Heat alone", 2.4) }}

</div>

### Its blocks

{{ gateware_blocks() }}

<div class="new"></div>

## Lining up both eyes and the heat

<div class="split w75">
<div>

{{ fig("docs/assets/img/calibration/before-after.jpg", "What each eye sees of a made-up goggle, before and after it was corrected. Orange is the outline of the heat. The blue lines stand in the same place for both eyes.", 5.5) }}

{{ page_table("docs/calibration.md", "What comes out", cls="tight") }}

</div>
<div>

**No two goggles come out alike.** A camera looks a third of a degree to the side, a screen sits a tenth of a millimetre too low, one lens draws 1 % larger than its twin. Together that is up to 2 degrees between the two eyes. The Army allows its AN/PVS-5 half a degree up and down, because eyes can't turn apart that way.

**So each finished goggle is photographed through its own eyepieces.** A program finds out from the photographs what is off, and the goggle takes it out of its picture (D-94). That way cameras, lenses, screens and eyepieces are measured all at once, just as the wearer sees them.

**It works on goggles that exist only in the computer.** The table holds six of them, in degrees. How crooked their parts sit is a guess. A real goggle may be off in ways that nobody thought of (Q-99).

**First each eyepiece's lenses go to the middle of the ring that turns them** (D-127). They turn with it when the wearer makes the picture sharp, and never sit quite in its middle, so the picture wanders, for each eye another way. As drawn, one goggle in ten would be 0.6° off between the eyes after a single dioptre, and its calibration spent in vain. Five photographs of a cross, the ring turned a little further for each, tell a program how far to push the lenses and which way. Only then is their glass sealed.

{{ page_table("docs/calibration.md", "First: the lenses in the middle of their eyepiece", cls="tight") }}

</div>
</div>

<div class="new"></div>

{{ fig("docs/assets/img/calibration/stand.svg", "Two small cameras stand where the eyes go and look at a board with dots. The dots are bare metal on black paint, so low light and heat both see them.", height=3.1) }}

<div class="split w75">
<div>

{{ fig("docs/assets/img/calibration/photographs.jpg", "Four of the photographs for the left eye, as the simulation draws them.", 5.3) }}

</div>
<div>

**Five photographs for each eye.** First the board alone. Then through the goggle: in low light, its heat alone, and a cross on the dark screens. Then the board alone once more, to show that the small cameras haven't moved. Where a dot lies in the first and where it appears in the next: the difference is the error.

**One round is enough.** The photographs are taken again to make sure of it.

**It refuses wrong photographs** and says why: upside down, left and right mixed up, a small camera that was knocked by a tenth of a degree.

**All it takes** is two camera modules, a Raspberry Pi, foil-faced insulation board, round labels, black paint and thin plastic films: about $290.

</div>
</div>

<div class="new"></div>

## The three buttons

<div class="split">
<div>

They sit on the wearer's left: one in front, one behind it, and one below, between the two (D-84).

{{ page_table("docs/firmware.md", "The three buttons", nth=0, cls="tight") }}

What others can see, and what takes the picture away, must not happen by accident. So the infrared light and switching off need a longer press, and they happen when the button is let go. Until then the line in the picture says what will happen.

</div>
<div>

{{ fig("docs/assets/img/firmware/signs.png", "The line in the picture after each press, drawn by the program itself in the simulation.", 4.7) }}

### The settings

They come one after the other in the same line. The lower button goes on to the next, the front one means less and the rear one more.

{{ page_table("docs/firmware.md", "The three buttons", nth=1, cls="tight") }}

</div>
</div>

<div class="new"></div>

## Do the buttons click?

{{ fig("docs/assets/img/keys.svg", "Left, how hard a finger has to press, right, how far a cold night closes the switch by itself, for every room that may be left between key and switch. Calculated, not measured.", height=3.95) }}

<div class="three small">

**Between a finger and the click** lie a rubber key, which keeps the water out as well, and five parts whose thicknesses add up. A program presses such a key at every size that drawings and makers allow.

**The last version's took 0.8 to 12 N,** depending on the parts. The US military's standard asks for 2.8 to 11, and five in six of the keys took less.

**The cold presses them.** The housing is closed for good. At -46 °C the air in it is down to 79 kPa, and the winter's air outside pushes the keys in like 2.6 m of water. In one goggle in six a key would have pressed itself.

**Both are cured** (D-124): a deeper recess in the plate, a stiffer switch of the same size, slightly harder silicone. A finger now needs 2.8 to 4.9 N, and no key presses itself.

**One that stays down,** by dirt, a strap or a broken switch, took the others with it. After ten seconds it is now left out, on and off still work, and the line says KEY STUCK (D-125).

**What only a hand can say:** whether one finds them blind and hits one at a time. They are 12 mm apart, closer than in a cockpit. The printed goggle will show it (Q-95).

</div>

<div class="new"></div>

## What it does by itself

{{ page_table("docs/firmware.md", "What it does by itself", cls="tight snug named") }}

<div class="new"></div>

## Updates without opening the goggle

<div class="split">
<div>

The goggle is sealed, so new software comes in through the battery's socket. The adapter, a Raspberry Pi Pico 2 with a diode and a socket like the pack's, takes the pack's place at the end of the battery cable, and a program on a computer has the rest (D-91). No board had to change for it. Nothing is signed.

**What works stays until the new one has proved itself** (D-89). Both chips have room for two versions. An update goes where nothing is in use, counts when all of it has arrived, and is on trial until both eyes have had a picture for ten seconds.

</div>
<div>

**A small first design in the FPGA** opens the way to its flash memory, which nothing else can reach, and then has it load the big design (D-90). It lies in a part of the memory that is locked while anything is written.

**A program alone takes 3.5 seconds,** a new design for the FPGA 2.7 to 5.2 minutes, most of it on the socket's two data lines.

**All of it is simulated,** with the real program of the loader, of the adapter and of the computer. Next it has to be tried on a development kit (Q-97).

</div>
</div>

{{ fig("docs/assets/img/firmware/update.svg", "The way of an update, and what lies in the two flash memories.", height=2.45) }}

{{ page_table("docs/firmware.md", "Updates without opening the goggle", cls="tight") }}

<div class="new"></div>

## Inside the microcontroller

<div class="split">
<div>

Its program is everything that is not a pixel. It is written, in plain C for the bare chip (D-86), and no real chip has run it yet. But the finished program ran, instruction by instruction, in a simulated chip inside a simulated goggle.

**Sixty times a second** it tells the FPGA how far each of 135 parts of each eye's night picture has moved, how long the cameras shall expose, and how bright the picture shall be. The buttons and all the rest wait for a pause in between.

{{ page_table("docs/firmware.md", "How it was tried", nth=0, cls="tight") }}

</div>
<div>

**The motion sensor's zero** wanders with its temperature. So the program learns it while the goggle is worn: what is left when all the wobbling of a head is averaged out must be the sensor's own.

{{ page_table("docs/firmware.md", "How it was tried", nth=1, cls="tight") }}

</div>
</div>

### The gravest mistakes that came out, all corrected

<div class="two">

- The screens would have stayed dark: the program spoke to them while their own boards still held them in reset.
- The settings' flash would have been worn out after some 2,000 hours.
- One flash of light made the next picture ten times too dark.
- Just after the start the battery's sign promised four times too many hours.
- The cameras lost their supplies before they were asleep.
- A nearly empty battery might have cut out. Now the lights dim in time.
- The USB-C socket led any voltage to the thermal core, which takes 5.25 V.
- The heat was wanted at a moment that FLIR gives only roughly.
- The FPGA began to load too early, and pushed a little current into the thermal core before that was on.
- In great cold its clock runs slow, and numbers for the picture came too late. In the heat it would have run faster than it may.
- A thermometer that may be 15 °C off would have darkened the screens on a warm night. By the one that took over they got too hot in the sun. Now each has its own.
- Two faults of the chip itself, on its maker's list, could have spoiled a start after a quick change of the battery.
- Four in the updates: one wrong bit could stop them for good, calling back twice brought the newer version back, the data lines ran too fast, and a bouncing battery plug passed for the adapter.

</div>

<div class="new"></div>

<div class="split w48">
<div>

## What still has to be written

- **The links** to cameras and screens and the way into the memory chip. They are ready-made blocks of the FPGA's maker, put in with its design tool.
- **Perhaps a correction for every pixel,** if a warm sensor shows a pattern of its own (Q-87).

The commands that wake the screens, and most of the camera's, come from data sheets that may not be passed on. They stay out of the public files and are added when one goggle's own calibration is made (D-87).

</div>
<div>

## What the FPGA waits for

{{ page_table("firmware/README.md", "What the FPGA wants, and when", cls="tight snug") }}

</div>
</div>

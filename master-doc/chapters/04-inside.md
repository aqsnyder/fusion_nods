+++
title = "Inside, part by part"
lead = "Every picture here is drawn from the CAD model with the real circuit boards in it. Each part is pulled out the way it is fitted, so an exploded view can be read as the order of assembly."
reads = ["docs/inside.md", "docs/mechanical.md", "docs/boards.md", "hw/main-board/README.md", "docs/viewer/build-order.json", "docs/display-optics.md", "docs/power.md", "docs/low-light.md#Illuminator"]
own_numbers = []
+++
{{ fig("docs/assets/img/exploded/goggle.png", "The whole goggle apart: the housing in the middle, cameras and thermal core behind it, boards and cables below, the bridge for the helmet mount on top, a display pod for each eye.", height=5.2) }}

<div class="new"></div>

<div class="split w92">
<div>

{{ fig("docs/assets/img/exploded/head.png", "The sensor head, every part, with its part number.", 7.1) }}

</div>
<div>

## The sensor head

One block of aluminium carries everything. The thermal core and the two camera modules slide in from behind. The main board comes up from below with its cables already in its upper side, and lies with its chips against the housing's ceiling. Board F stands on the wearer's left, behind the button cover. On top sit the carrier, which holds the two pods behind the housing, and the bridge with the shoe for the helmet mount. Two flaps on the bridge swing before the low-light cameras, one with a lens for near things and one with a small hole.

Every opening has a seal, and every camera a window in front.

</div>
</div>

<div class="new"></div>

## The electronics in their places

Where a circuit board sits is decided by what it serves. The sensors sit right behind their lenses. The main board lies under them, so that the flexes stay short. Each screen has its own small board behind it, because its supplies must be close to it.

{{ fig("docs/assets/img/exploded/electronics.png", "The electronics with the housing as a ghost: main board, two camera boards, thermal core, two screen boards, buttons and light drivers.", height=5.75) }}

<div class="new"></div>

## Boards and cables pulled apart

Five kinds of cable join the boards. Two are flexible circuits of our own, one from each camera and one from the thermal core. The others are stock parts: a fine coax cable to each screen, a flat cable to the buttons, and wires to the lights and to the battery's socket.

{{ fig("docs/assets/img/exploded/connections.png", "What plugs into what. The dashed lines run from each connector to its place on the cable.", height=5.75) }}

<div class="new"></div>

## What plugs in where, seen from below

All fast connectors of the main board are on its lower side, where the bottom cover comes off. So a camera, the thermal core or a screen can be unplugged without taking the goggle apart.

{{ fig("docs/assets/img/exploded/cables.png", "The same electronics from below, housing taken away. A: J4 means connector J4 on board A.", height=5.75) }}

<div class="new"></div>

## The camera module

Sensor board, lens and cell are one unit. It is focused and squared on the bench, then slides into the housing from behind. Its sapphire window comes from the front, in a cap that can be changed by hand. The cell is also the sensor's heat sink: the board's whole front face bears on it, with a thin film between them that insulates but lets heat pass.

{{ fig("docs/assets/img/exploded/camera.png", "The camera module, two alike.") }}

<div class="new"></div>

## The display pod

The screen sits on an aluminium carrier, in a paste that leads its heat into the metal. Board D sits right behind it, on soft pads that take the heat of its converters to the carrier. The screen's own flexible tail folds up and over the board's edge into its connector. In front, three lenses with two stacks of film between them sit in a cell that turns in a fine thread: that is the focus for the wearer's eye, and the soft eyecup is what the fingers turn. A ring of rubber behind the thread keeps the water out while it turns.

{{ fig("docs/assets/img/exploded/pod.png", "The display pod, the same part for the left and the right eye.") }}

<div class="new"></div>

## The battery pack

Four 21700 cells and board E in a case milled from aluminium, 108 x 108 x 37 mm and bent like the helmet. The board protects the cells, measures their charge and charges them from any 5 V USB-C charger, through a socket under a screw cap. A soft pad leads the charger's heat into the metal. The case is as watertight as the goggle, and a small valve lets air out where it is thin outside. Should a cell fail, its gas pushes two light plates out of the upper end ([chapter 8](#c-08)). One cable, 390 mm long, goes over the helmet to the goggle and unplugs at both ends. A metal braid in it keeps it from acting as an antenna.

{{ fig("docs/assets/img/exploded/pack.png", "The battery pack that rides on the back of the helmet.", height=5.0) }}

<div class="new"></div>

## The battery plug

The battery's cable unplugs at the goggle, as on the AN/PVS-31A, a goggle that US special operations forces wear. So the goggle comes off the helmet clean, and the battery stays where it is. The plug sits in the hollow end of the mount bridge, under the arm of the helmet mount, where no branch or sling can catch it. It is a small one of the same series as that goggle's, sealed whether it is in or out, with a key of its own: neither goggle's battery fits the other. A pull on the cable doesn't open it, a pull on its sleeve does. New software comes in the same way, from an adapter in the battery pack's place ([chapter 7](#c-07)).

{{ fig("docs/assets/img/exploded/plug.png", "The plug with its elbow, the socket with its ring nut and screw cap, the hollow bridge, and the six wires that run down through it to the main board.", height=5.2) }}

<div class="new"></div>

## Cut open: one camera and one eye

{{ fig("docs/assets/img/exploded/cut-eye.png", "All on one line: the low-light lens looks out to the left, with the image sensor right behind it. Behind that the screen shines to the right through three lenses into the eye.", height=6.2) }}

<div class="new"></div>

## Cut open: the thermal core

{{ fig("docs/assets/img/exploded/cut-core.png", "The core fills the middle of the housing, behind its germanium window. Its flex plugs in at the back, folds down and enters the main board from behind. The FPGA lies right below the core.", height=6.1) }}

<div class="new"></div>

## Cut open: the electronics bay

{{ fig("docs/assets/img/exploded/cut-bay.png", "A cut across the main board. The housing reaches down to the hot chips, the FPGA, the memory and six converters, and touches them through soft pads. On the hottest day the board's warmest place is then at 87 °C in the simulation; with a pad on the FPGA alone it would be 117 °C.", height=5.9) }}

<div class="new"></div>

## The soft pads between chips and metal

<div class="split">
<div>

A hot chip leans on the metal through a soft pad, because bare metal would touch it at a few points only. The pad has to touch the lowest chip that a maker may deliver, and it must not press the highest one harder than its solder balls bear for years. The FPGA alone comes anywhere between 1.19 and 1.40 mm high.

</div>
<div>

A small program works that out for every pad. In the last version the two large ones were too thin: over a low chip a tenth of a millimetre of air would have been left, and with nothing but low chips the main board would have reached 118 °C on the hottest day. Now they are thicker and softer, and two more hold the thermal core against its seat (D-119).

</div>
</div>

{{ fig("docs/assets/img/pads.svg", "How far each pad is squeezed, from the widest room on the left to the tightest on the right. The dot is where it will usually be. In the orange zone the pad doesn't touch. Calculated from the pad maker's curves, not measured yet.", height=4.1) }}

<div class="new"></div>

## Five films

Click a picture to play the film. They are on the project's public website, so no account is needed. On the same site the goggle can be [turned, taken apart, cut open, put on a helmet and held behind a rifle](viewer/index.html) in the browser.

<div class="films">

{{ fig("docs/assets/video/worn.jpg", "**On the helmet**: worn, plugged in, flipped up, and cut through the eye.", 4.6, link="assets/video/worn.mp4") }}
{{ fig("docs/assets/video/build.jpg", "**Building the goggle**, all steps in order, with every screw.", 4.6, link="assets/video/build.mp4") }}
{{ fig("docs/assets/video/apart.jpg", "**Taken apart and put back**, all parts at once.", 3.05, link="assets/video/apart.mp4") }}
{{ fig("docs/assets/video/cut.jpg", "**Cut open**: through one eye, the thermal core and the electronics bay.", 3.05, link="assets/video/cut.mp4") }}
{{ fig("docs/assets/video/signals.jpg", "**The electronics at work**: pictures, power, heat and light.", 3.05, link="assets/video/signals.mp4") }}

</div>

+++
title = "Inside, part by part"
lead = "Every picture here is drawn from the CAD model with the real circuit boards in it. Each part is pulled out the way it is fitted, so an exploded view can be read as the order of assembly."
reads = ["docs/inside.md", "docs/mechanical.md", "docs/boards.md", "hw/main-board/README.md", "docs/viewer/build-order.json", "docs/display-optics.md", "docs/power.md", "docs/low-light.md#Illuminator"]
own_numbers = ["1920"]
+++
{{ fig("docs/assets/img/exploded/goggle.png", "The whole goggle apart: the housing in the middle, cameras and thermal core behind it, boards and cables below, a display pod for each eye.", height=5.2) }}

<div class="new"></div>

## The sensor head

One block of aluminium carries everything. The thermal core and the two camera modules slide in from behind. The main board comes up from below with its cables already in its upper side, and lies with its chips against the housing's ceiling. Board F stands on the wearer's left, behind the button cover. The carrier below holds the two pods, the bridge on top the shoe for the helmet mount.

{{ fig("docs/assets/img/exploded/head.png", "The sensor head, every part, with its part number.", height=5.75) }}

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

Sensor board, lens and cell are one unit. It is focused and squared on the bench, then slides into the housing from behind. The cell is also the sensor's heat sink: the board's whole front face bears on it, with a thin film between them that insulates but lets heat pass.

{{ fig("docs/assets/img/exploded/camera.png", "The camera module, two alike.") }}

<div class="new"></div>

## The display pod

The screen is bonded to an aluminium carrier. Board D sits right behind it, on soft pads that take the heat of its converters to the carrier. The screen's own flexible tail folds up and over the board's edge into its connector. In front, three lenses sit in a cell that turns in a fine thread: that is the focus for the wearer's eye.

{{ fig("docs/assets/img/exploded/pod.png", "The display pod, the same part for the left and the right eye.") }}

<div class="new"></div>

## The battery pack

Two 21700 cells and board E in a printed nylon case, 76 x 67 x 27 mm. The board protects the cells, measures their charge and charges them from any 5 V USB-C charger. One cable goes over the helmet to the goggle, where it unplugs.

{{ fig("docs/assets/img/exploded/pack.png", "The battery pack that rides on the back of the helmet.", height=5.0) }}

<div class="new"></div>

## The battery plug

The cable from the battery ends in a plug on the goggle's right side, as on the AN/PVS-31A, a goggle that US special operations forces wear. So the goggle comes off the helmet clean, and the battery stays where it is. The plug is a small one of the same series, sealed whether it is in or out, with a key of its own: neither goggle's battery fits the other. The socket sits on an end plate of its own. Another connector would change only that plate.

{{ fig("docs/assets/img/exploded/plug.png", "The plug with its elbow, the socket on its end plate, and the six short wires to the main board.", height=5.2) }}

<div class="new"></div>

## Cut open: one camera and one eye

{{ fig("docs/assets/img/exploded/cut-eye.png", "Above, the low-light lens looks out to the left, with the image sensor right behind it. Below, the screen shines to the right through three lenses into the eye.", height=6.2) }}

<div class="new"></div>

## Cut open: the thermal core

{{ fig("docs/assets/img/exploded/cut-core.png", "The core fills the middle of the housing. Its flex plugs in at the back, folds down and enters the main board from behind. The FPGA lies right below the core.", height=6.1) }}

<div class="new"></div>

## Cut open: the electronics bay

{{ fig("docs/assets/img/exploded/cut-bay.png", "A cut across the main board. The housing reaches down to the hot chips, the FPGA, the memory and three converters, and touches them through soft pads. With them the hottest part of the board stays at 85 °C in the simulation, without them it would reach 114 °C.", height=5.9) }}

<div class="new"></div>

## Five films

Click a picture to play the film. They are on the project's public website, so no account is needed. On the same site the goggle can be [turned, taken apart, cut open and put on a helmet](viewer/index.html) in the browser.

<div class="films">

{{ fig("docs/assets/video/worn.jpg", "**On the helmet**: worn, plugged in, flipped up, and cut through the eye.", 4.6, link="assets/video/worn.mp4") }}
{{ fig("docs/assets/video/build.jpg", "**Building the goggle**, all steps in order, with every screw.", 4.6, link="assets/video/build.mp4") }}
{{ fig("docs/assets/video/apart.jpg", "**Taken apart and put back**, all parts at once.", 4.6, link="assets/video/apart.mp4") }}
{{ fig("docs/assets/video/cut.jpg", "**Cut open**: through one eye, the thermal core and the electronics bay.", 4.6, link="assets/video/cut.mp4") }}
{{ fig("docs/assets/video/signals.jpg", "**The electronics at work**: pictures, power, heat and light.", 4.6, link="assets/video/signals.mp4") }}

</div>

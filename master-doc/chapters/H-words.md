+++
title = "Words used here"
lead = "Short meanings, for readers from another field."
reads = ["docs/processing.md", "docs/low-light.md", "docs/display-optics.md", "docs/mechanical.md", "docs/export-control.md", "docs/boards.md"]
own_numbers = []
+++
<div class="three">

**Binning.** Adding neighbouring pixels into one larger pixel. Less detail, much less noise.

**Boresight.** Lining up a mark in the picture with something else, for example the heat picture with the low-light one.

**Dioptre.** The unit of a lens's strength. The focus range of -4 to +2 replaces most glasses.

**Dowel pin.** A ground steel pin that brings two parts together in the same place every time.

**ECCN, EAR.** The US export control list and rules. EAR99 means that a part is on no special list.

**Eye relief.** The distance from the last lens to the eye at which the whole picture is seen.

**Flex.** A circuit on thin bendable film instead of a stiff board.

**FPGA.** A chip whose logic is designed by its user. It works on many things at once and with a fixed delay, unlike a processor.

**Gateware.** The design loaded into an FPGA, as firmware is for a microcontroller.

**Glass to glass.** From light entering the camera lens to light leaving the screen.

**Interpupillary distance, eye spacing.** The distance between the pupils, 58 to 72 mm here.

**LPDDR4.** A fast, low-power memory, as in phones.

**LWIR.** Long-wave infrared, the heat that everything around us gives off. Glass blocks it, so the thermal lens is made of germanium.

**Micro-OLED.** A very small screen on a silicon chip whose pixels make their own light.

**MIPI CSI-2 and DSI.** The usual fast connections for cameras (CSI-2) and screens (DSI).

**mlux.** A thousandth of a lux. A quarter moon gives about 10 mlux, clear starlight about 1 mlux.

**Pancake lens.** A thin eyepiece that folds the light with a half mirror and polarisers.

**Parallax.** Two cameras at different places see a near object in different directions.

**Rail.** One supply voltage of a circuit.

**Shoe.** The dovetail on the goggle that slides into the helmet mount.

**STEP.** A file format for solid shapes that every CAD program and machine shop can read.

</div>

## How this document is made

It is built from the files of the project's repository. Tables, pictures, study results, costs and lists are read from there at every build. The text between them is written by hand; a check compares every number in it with the page it came from, and reports a chapter when one of its sources has changed since the chapter was last read. A change to the project can't be merged without a warning while this document is behind it.

{{ history_table(18) }}

+++
title = "Words used here"
lead = "Short meanings, for readers from another field."
reads = ["docs/processing.md", "docs/low-light.md", "docs/display-optics.md", "docs/mechanical.md", "docs/export-control.md", "docs/boards.md", "docs/firmware.md", "docs/calibration.md"]
own_numbers = []
+++
<div class="three">

**AN/PVS-31A.** The night vision binocular that US special operations forces wear, with one image tube per eye. The yardstick for this goggle.

**Binning.** Adding neighbouring pixels into one larger pixel. Less detail, much less noise.

**Boresight.** Lining up a mark in the picture with something else, for example the heat picture with the low-light one.

**Calibration.** What is special about one single goggle: how its cameras point, how its lenses bend, which pixels are bad. And finding that out, by photographs through its eyepieces.

**dB, decibel.** A ratio, told in steps. 10 dB less is a tenth of the power, 20 dB less a hundredth.

**Dioptre.** The unit of a lens's strength. The focus range of -4 to +2 replaces most glasses.

**Dowel pin.** A ground steel pin that brings two parts together in the same place every time.

**Dew point.** The temperature at which air can't hold its water any longer. Glass that is colder fogs.

**Drying agent.** Beads of molecular sieve, a mineral full of holes as small as a molecule of water. They take up a tenth of their weight even in very dry air.

**ECCN, EAR.** The US export control list and rules. EAR99 means that a part is on no special list.

**EPDM.** A rubber that lets little of water's vapour through and stays soft in the cold. Oil makes it swell.

**Eye relief.** The distance from the last lens to the eye at which the whole picture is seen.

**Finite elements.** A way to calculate how a part bends: it is cut into many small blocks, and each one is worked out against its neighbours.

**Firmware.** The program of a microcontroller, the small processor that minds buttons, supplies and battery.

**Flash.** A memory that keeps its content without power. Each place in it can be erased only so many times.

**Flex.** A circuit on thin bendable film instead of a stiff board.

**FPGA.** A chip whose logic is designed by its user. It works on many things at once and with a fixed delay, unlike a processor.

**Gateware.** The design loaded into an FPGA, as firmware is for a microcontroller.

**Glass to glass.** From light entering the camera lens to light leaving the screen.

**Interpupillary distance, eye spacing.** The distance between the pupils, 58 to 72 mm here.

**ITAR.** The US rules for weapons and military equipment, stricter than the EAR.

**Loader.** The small program that runs first after every start of a chip. It decides which of two versions follows, and takes in new ones.

**LPDDR4.** A fast, low-power memory, as in phones.

**LWIR.** Long-wave infrared, the heat that everything around us gives off. Glass blocks it, so the thermal lens is made of germanium.

**Micro-OLED.** A very small screen on a silicon chip whose pixels make their own light.

**MIPI CSI-2 and DSI.** The usual fast connections for cameras (CSI-2) and screens (DSI). Several lanes, each a pair of wires, run beside one that carries their clock.

**MIL-STD-810H.** The US military's handbook of tests for heat, cold, water, dust, knocks and more.

**mlux.** A thousandth of a lux. A quarter moon gives about 10 mlux, clear starlight about 1 mlux.

**mrad, milliradian.** A small angle: 1 cm at a distance of 10 m.

**Noise reduction.** Averaging the last pictures, so that the graininess goes and what holds still stays.

**O-ring.** A rubber ring, squeezed in a groove, that closes a joint.

**Pancake lens.** A thin eyepiece that folds the light with a half mirror and polarisers.

**Parallax.** Two cameras at different places see a near object in different directions.

**ps, picosecond.** A millionth of a millionth of a second. Light gets 0.3 mm far in it.

**Rail.** One supply voltage of a circuit.

**Red dot sight.** A small window on a gun that shows a dot of light on the target. It has no magnification, and the eye may be anywhere behind it.

**Shoe.** The dovetail on the goggle that slides into the helmet mount.

**SPI.** A simple connection between two chips, four wires.

**STEP.** A file format for solid shapes that every CAD program and machine shop can read.

</div>

## How this document is made

It is built from the files of the project's repository. Tables, pictures, study results, costs and lists are read from there at every build. The text between them is written by hand; a check compares every number in it with the page it came from, and reports a chapter when one of its sources has changed since the chapter was last read. A change to the project can't be merged without a warning while this document is behind it.

{{ history_table(18) }}

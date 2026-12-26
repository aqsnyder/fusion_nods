+++
title = "Water, cold, heat and knocks"
lead = "The goggle is drawn to work in any climate and to survive a dive and a fall. Nothing has been tested yet. This chapter shows what was calculated on the parts as drawn, and where they still fall short."
reads = ["docs/toughness.md", "docs/requirements.md#Toughness", "mechanical/strength/README.md", "mechanical/heat/README.md", "mechanical/strength/results.json", "mechanical/heat/results.json"]
own_numbers = []
+++
## What it has to survive

For water the yardstick is the AN/PVS-31A, the goggle of US special operations forces: 20 m deep for 2 hours. For the rest its maker states nothing, so the levels are those of MIL-STD-810H, the US military's handbook for testing equipment that a person carries.

{{ page_table("docs/toughness.md", "The levels, and whose they are", cols=[0, 1, 3, 4], cls="tight") }}

<div class="new"></div>

## How the water stays out

{{ fig("docs/assets/img/exploded/seals.png", "The head unit as a ghost, with everything that keeps water out.", height=3.75) }}

<div class="two">

**Every joint has a rubber ring**, an O-ring. It sits in a groove round the rim of its cover and presses on the wall of the opening. A cover may bulge a little under water, and the ring stays squeezed. Every ring can be changed.

**Every camera has a window.** Sapphire before the two low-light lenses, germanium before the thermal lens, because ordinary glass blocks heat. When a stone hits, the window is changed and not the camera.

**Each display pod is a room of its own.** Its cable runs through a silicone boot, and the gaps between the 30 wires are filled with silicone at both ends. So a leak in one room shouldn't reach the next. Two small samples will show whether silicone seals round such thin wires, before a real cable is filled (Q-103).

**A small port** in the bottom cover lets the closed goggle be pumped out, watched for leaks and filled with dry nitrogen, so that nothing fogs up inside when it goes from the warmth into the cold.

**The battery case has a valve** that lets the gas of a failing cell out and no water in.

</div>

<div class="new"></div>

## Where a pod's cable goes through

{{ fig("docs/assets/img/exploded/cut-cable.png", "Cut through the silicone boot between the housing, left, and a display pod, right. It bends when the pod slides to fit the wearer's eyes.", height=4.6) }}

A search through the CAD model with a ball of 0.6 mm finds no way in, neither to the housing, nor to a pod, nor to the battery case.

<div class="new"></div>

## Strong enough

{{ fig("docs/assets/img/strength.png", "Stress in eight machined parts. The darker, the closer the metal is to staying bent.", height=3.15) }}

<div class="split">
<div>

The numbers say how many times the load could grow before the metal stays bent. The battery case has the least to spare, because it is large and flat.

{{ page_table("docs/toughness.md", "Strength", nth=0, cls="tight") }}

</div>
<div>

**Knocks.** When the helmet mount is stopped dead, the bridge gives first. 1 g is the pull of the goggle's own weight.

{{ page_table("docs/toughness.md", "Strength", nth=1, cls="tight") }}

On concrete, without its case, the carrier of the pods starts to bend in a fall from 0.3 to 0.75 m, depending on the direction, and from 0.1 m if the goggle lands straight on one eyepiece. On earth it stays straight. That it is the carrier that gives is on purpose: it is a cheap part with four screws, and the chip lines the pictures up again after it was changed.

</div>
</div>

<div class="new"></div>

## When it falls

{{ fig("docs/assets/img/fall.png", "How far the faces of three circuit boards stretch when the goggle falls from 1.5 m onto concrete, without its case. On the left as drawn today, on the right with one more screw, or two soft strips.", height=3.3) }}

<div class="split w57">
<div>

The housing stops within a millisecond. What is inside swings on. Three things aren't held well enough for that yet, and the next version of the model holds them better.

**The battery's cells** have 2 mm of air at either end. In a hard fall they would strike the battery board. Ledges in the case will carry them, and foam press them onto the lower ones.

**The thermal core** gets up to 3.4 times what its maker tests it with. A lanyard and the hard case are its protection. Four screws into its back will keep it in its place.

</div>
<div>

**The circuit boards** bend between their screws, and the solder joints have to follow. Chips bear that a few dozen times: boards as large as a phone's have been dropped on purpose to find out. Long ceramic capacitors crack sooner. The battery board has four of them, and shorter ones take their place.

{{ page_table("docs/toughness.md", "A fall, and what is inside", cols=[0, 2, 3, 4], cls="tight") }}

</div>
</div>

<div class="new"></div>

## Shaken

{{ fig("docs/assets/img/vibration.png", "How much harder the thermal core is shaken than the goggle's mount, at each frequency.", height=3.7) }}

<div class="split">
<div>

Everything has frequencies at which it rings, as a glass does. Shaken there, it swings many times as far. The goggle first rings at 140 Hz, 140 times a second. Its circuit boards ring from 1,080 Hz up.

**On the head** it moves as one solid piece. A body follows its seat most strongly at about 5 Hz, far below.

**In a truck,** strapped down without its case, the thermal core gets 1.2 to 1.4 g on average. It allows 4.3 g.

</div>
<div>

**The standard's general test** shakes far harder than a truck: 7.7 g, an hour in each direction. The core would get 24 to 28 g. That is too much for it, so a dummy is tested in its place, and the goggle travels in its case.

**The screws** get a drop of a weak glue, so that shaking can't turn them out. A screwdriver still can.

</div>
</div>

<div class="new"></div>

## Warm enough, cool enough

{{ fig("docs/assets/img/heat.png", "The goggle cut open, coloured by how much warmer than the air it is, with a night picture in still air.", height=2.4) }}

The whole outside of the goggle gets rid of the heat. So many degrees above the air, once everything is warm:

{{ page_table("docs/toughness.md", "Cold and heat", nth=0, cls="tight metal") }}

What limits the goggle are its large parts, not the metal. All 149 part numbers on the boards are made for -40 to 85 °C or more, except the image sensor. Four of them, on the main board, would still get warmer than that on the hottest day. The next two pages say more.

{{ page_table("docs/toughness.md", "Cold and heat", nth=1, cls="tight metal") }}

<div class="new"></div>

## What still falls short

{{ page_table("docs/toughness.md", "What falls short", cls="tight") }}

<div class="new"></div>

### Board by board, on the hottest day: still air of 49 °C

{{ page_table("docs/toughness.md", "Cold and heat", nth=2, cls="tight") }}

<div class="keep">

## How it will be tested

{{ page_text("docs/toughness.md", "How it will be tested") }}

</div>

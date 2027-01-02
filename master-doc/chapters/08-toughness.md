+++
title = "Water, cold, heat and knocks"
lead = "The goggle is drawn to work in any climate and to survive a dive and a fall. Nothing has been tested yet. This chapter shows what was calculated on the parts as drawn, and where they still fall short."
reads = ["docs/toughness.md", "docs/mechanical.md#Does every screw clamp?", "docs/mechanical.md#How tight is each screw turned?", "docs/mechanical.md#Do the rings reach their stops?", "docs/mechanical.md#The case it travels in", "docs/requirements.md#Toughness", "docs/power.md#In the cold", "docs/power.md#If a cell fails", "mechanical/strength/README.md", "mechanical/heat/README.md", "mechanical/radio/README.md", "mechanical/strength/results.json", "mechanical/heat/results.json"]
own_numbers = []
+++
## What it has to survive

For water the yardstick is the AN/PVS-31A, the goggle of US special operations forces: 20 m deep for 2 hours. For the rest its maker states nothing. So the levels are those of MIL-STD-810H, the US military's handbook of tests. Seventeen of its 29 concern something worn on a head, and each of those was gone through.

{{ page_table("docs/toughness.md", "The levels, and whose they are", cols=[0, 1, 3, 4], cls="tight snug") }}

<div class="new"></div>

## How the water stays out

{{ fig("docs/assets/img/exploded/seals.png", "The head unit as a ghost, with everything that keeps water out.", height=3.75) }}

<div class="two">

**Every joint has a rubber ring**, an O-ring. It sits in a groove round the rim of its cover and presses on the wall of the opening. A cover may bulge a little under water, and the ring stays squeezed. Every ring can be changed.

**Every camera has a window.** Sapphire before the two low-light lenses, germanium before the thermal lens, because ordinary glass blocks heat. When a stone hits, the window is changed and not the camera.

**Each display pod is a room of its own.** Its cable runs through a silicone boot, and the gaps between the 30 wires are filled with silicone at both ends. So a leak in one room shouldn't reach the next. Two small samples will show whether silicone seals round such thin wires, before a real cable is filled (Q-103).

**A small port** in the bottom cover lets the closed goggle be pumped out and watched for leaks.

**The battery case has a valve** that lets air out, high up or in the heat, and no water in.

**All of this chapter is about the goggle with its custom lens.** The eyepiece that can be bought is made for -20 to 55 °C, and its maker says nothing of water ([chapter 5](#c-05)).

</div>

<div class="new"></div>

## Where a pod's cable goes through

{{ fig("docs/assets/img/exploded/cut-cable.png", "Cut through the silicone boot between the housing, left, and a display pod, right. It bends when the pod slides to fit the wearer's eyes.", height=2.8) }}

{{ fig("docs/assets/img/boots.png", "Calculated: the boot at the end of the pod's way, 20 m under water, and under a hot jet, and one of the three keys under that jet. The darker, the more the rubber is stretched.", height=2.05) }}

<div class="two small">

**Thin rubber has to stay in its seat.** The boots of the cables and the three keys are shut by rims that get squeezed. Under 20 m of water the flat walls of a boot fold in until they lie on each other, and pull at those rims. A jet tips the keys. By friction alone it would pull a key's rim out.

**So every rim is glued down** on one side, with the same silicone as the windows. Then the seals press with *1.7 times* the pressure of that water or more, wherever the eyepieces stand.

A ball of 0.6 mm finds no way in through the CAD model. A finer one found two narrow ones: the page after next.

</div>

<div class="new"></div>

## How hard the seals are squeezed

{{ fig("docs/assets/img/squeeze.svg", "How hard each seal is squeezed, from the widest groove on the left to the tightest on the right. The dot is where it will usually be. In the orange zone the seal doesn't touch its wall. Calculated from the shop drawings, not measured.", height=4.55) }}

<div class="two">

**A rubber ring seals only while it is squeezed.** Ours are 1 mm thick, and ring, groove and wall may each come out a few hundredths of a millimetre off. In the model's last version a ring was usually squeezed by a fifth. With every size at its worst it would have missed its wall by up to 0.04 mm.

**Three kinds of seal couldn't have worked at all.** Nothing pressed on the rims of the three keys, the screws that should press the cable boots stood on the bottom of their holes first, and the ring in the battery's charging cap lay half on a thread.

**This version** has shallower grooves, closer covers, a round bead on keys and boots, and a new cap. Even at the worst every seal keeps 7 % or more, and some of that at -46 °C and after years.

**Every ring is measured** before it goes in, and every closed goggle is tested for leaks.

</div>

<div class="new"></div>

## Do the rings touch all the way round?

{{ fig("docs/assets/img/rings-all-round.svg", "Two of the goggle's rings, cut through along the ring: in the model's last version on the left, in this one on the right. In orange, where a ring had no wall to press on. Calculated from the CAD model.", height=4.3) }}

<div class="two">

**A ring seals only if it presses on metal all the way round.** A program follows each of the 20 rings in the CAD model. In the last version two of 18 had no wall in some places, because a room or a slot beside them cut into it. Water would have got in there. Now all 20 touch on their whole length.

**The drawing looked right.** It asked for the proper corner, but a machine shop cuts by the 3D file. And the older search only looked for gaps wider than 0.6 mm.

**Where there is no ring, salt water creeps in:** along each thread, under each screw's head. Inside the goggle stays dry even so. Outside, the water reaches 53 screws and pins, and by the sea it eats bare aluminium that lies on steel, year by year.

**So nothing stays empty out there.** Screws are set in glue up to their heads, threads that are opened again are filled with grease, and bare metal lies only behind a seal.

</div>

<div class="new"></div>

## Under a hot jet

{{ fig("docs/assets/img/jets.png", "The goggle as the nozzle sees it in the four parts of the test, with the jet's stripe drawn to scale. Blue is glass, green is rubber.", height=2.75) }}

<div class="two">

**The hardest test of water there is** (IPX9) asks for a flat jet of 80 °C and up to 100 bar from a hand's length away, for two minutes in all, from four heights. The jet pushes with *0.6 N* on each millimetre of its stripe, and that comes to *1.2 to 4.5 bar*. 20 m of water are 2.

**It gets in nowhere.** Seen from 400 sides it reaches 53 kinds of parts of the goggle and 15 of the battery pack, and none that belongs inside. At their usual sizes all seals press on their walls with more than the jet at its hardest. Where all sizes come out as loose as the drawings allow, it is still twice what the stripe brings once it has widened as usual: *7.4 bar* at an O-ring, *3.0* at a cable boot, *3.7* at a key.

**It breaks nothing.** The jet tips a key until it leans on its lid, lifts the lens flaps and pushes the eyepieces along. All of them come back. The sudden heat is harder on the windows than the push. Even so the one of the thermal camera gets no more than *six tenths* of what its maker allows, and the sapphire ones *half*.

**But it is no way to wash the goggle.** In two minutes all of it gets as hot as the water, and the screens may be stored at 80 °C at most. So the test is for the empty housing. Mud comes off with cool water from a tap.

</div>

<div class="new"></div>

## Does it fog inside?

{{ fig("docs/assets/img/damp.svg", "Below which temperature the sensor head fogs inside, over the days that it lies in a room. In grey what was planned at first, in blue what the goggle has now. Calculated from the CAD model, not measured.", height=4.6) }}

<div class="two">

**Rubber keeps water out, but not its vapour.** Behind the rings planned at first the air is as damp as the room after a few hours, whatever it was filled with. Carried from the warmth into the cold, such a goggle fogs on the inside of its glass, where nobody can wipe it.

**Another rubber helps most.** The rings are of EPDM now, which lets only a 36th as much vapour through. A bead of silicone shuts off the chamber behind the three soft buttons, because they let in more than everything else.

**Small bags of drying agent take up the rest:** 1 g in the housing, 0.3 g behind each screen, 0.8 g in the battery pack. They are changed every two months, in the tropics every three weeks. Each is weighed when it comes out, and that shows whether the sum was right. A sensor behind each screen says DAMP when its bag is full (D-144).

**One small room had been forgotten.** The air between each camera's window and its lens was shut off from the rest, so no bag could dry it. Three nicks in the lens's rim open it.

</div>

<div class="new"></div>

## Does it fog outside?

{{ fig("docs/assets/img/fog.svg", "Above the line the glass before an eye stays clear, below it fogs. Blue: our goggle at 6.2 to 9.3 W. Grey: glass as cold as the air, like an image tube's. Calculated, not measured.", height=3.95) }}

<div class="split">
<div>

**Glass fogs when it is colder than the dew point** of the air before it, and right behind an eyepiece is a warm, damp face. An image tube gives off next to no heat, so its glass gets as cold as the air. Soldiers complained about that with both goggles that the Army compared.

**Ours keeps itself warm.** It turns 6 to 9 W into heat, and the glass before the eyes stands up to 14.5 °C above the air. Before a face that drips with sweat it stays clear down to:

{{ page_table("docs/toughness.md", "Does it fog outside?", cls="tight") }}

</div>
<div>

**So nothing is added against fog** (D-141), no heated glass and no film. And the eyecups stand open on purpose, by 17 mm on the outside. Pressed on all round they would keep the damp in.

**The weak spot is a cold goggle before a wet face.** Switched on only then, it takes 18 minutes at 10 °C and 28 at 0 °C until the glass is clear. So in the cold it is switched on 10 to 20 minutes before hard work.

**Out of a cooled car into a hot, damp night** everything is wet at once. The cameras see again after 10 minutes, the eyes after 19.

Each of these numbers may be 10 °C off. A round piece of window glass in the printed goggle can show this winter how good they are (Q-110).

</div>
</div>

<div class="new"></div>

## Sparks, ice and fuel

<div class="split">
<div>

{{ fig("docs/assets/img/spark.svg", "Beside each cover stands how far behind it the nearest electronic part is. Calculated from the CAD model.") }}

**Whoever slides off a car's seat in the frost** carries thousands of volts. The test for it gives the goggle 8,000 by touch and 15,000 through the air. What hits the housing runs off on its outside. But covers lie on a coat that insulates, until a spark breaks through it under a screw.

**Two capacitors stood too near.** They were 0.20 and 0.34 mm behind the cover of each eyepiece's pod, and a spark might have jumped to them first. So that board was laid out again with smaller ones (D-144).

**Into an eyepiece** a spark goes along the shields of the screen's cable. A row or two of one picture may be wrong. No chip is harmed, and none behind the battery's socket either.

</div>
<div>

**Freezing rain.** The test lets 6 mm of ice grow on the goggle. Its own heat keeps most of it away:

{{ page_table("docs/toughness.md", "In freezing rain", head=["", "Still air", "Walking", "Running"], cls="tight") }}

One that was off has its keys frozen in: the ice over a key bears about 100 N, more than a finger presses. It is knocked off beside them with the handle of a knife. Nobody scrapes the thermal window.

**Petrol and diesel** soak into the soft keys and eyecups, half a millimetre deep in ten minutes, and dry out again. Polycarbonate doesn't bear them at all, so the near lens is of another plastic now, Trivex, just as hard to break (D-142). Strong cleaners eat the coat of the metal.

**Nobody has tried any of this yet.** Ice, sparks and fuel cost a freezer, a gas lighter and a few offcuts (Q-111 to Q-113).

</div>
</div>

<div class="new"></div>

## In dust and sand

{{ fig("docs/assets/img/sand.svg", "The slit behind an eyepiece's focus ring, cut through, with sand of the military test in its true size: in the model's last version on the left, in this one on the right. Drawn from the CAD model.", height=4.4) }}

<div class="two">

**What keeps water out keeps dust out too.** But sand also gets to what moves outside the seals. A gap that stays narrower than a grain never sees one, and a wide one lets it fall out again. What jams is a gap that opens, takes a grain in and closes.

**The first focus rings did just that.** A program moved each part of the CAD model along its way and looked for the thickest grain that gets in beside it. One grain of 0.3 mm behind the ring bears more than a hand usually presses. Now the soft eyecup is the ring that one turns, wide enough for gloves, and its lip closes the slit at every setting.

**Sapphire is harder than sand, germanium is not.** Sapphire stands before the cameras, germanium before the thermal core. Under a helicopter a minute of blowing sand takes 1 to 3 % of its light. So while sand blows, a piece of a freezer bag goes over it, which lets four fifths of the heat's light through.

**Afterwards: rinse first, wipe then.** A dry cloth drags the grains over the glass. And one grain under a ring is a leak, so nothing is opened before all is clean.

</div>

<div class="new"></div>

## In a radio's waves

{{ fig("docs/assets/img/radio.svg", "What a radio's waves drive along the shields of a screen's cable, over the frequency that the radio sends at. Grey: without a cure, as the coats may turn out. Blue: with magnetic foil round the cables, as the goggle has it.", height=3.75) }}

<div class="two">

**The metal keeps a radio out.** A hand-held radio of 5 W makes about 50 V/m at a distance of 0.3 m, as much as the Army tests its equipment with. A program let such waves run against the CAD model on a wearer's head, in a million small cells. At the circuit boards at most 6 of the 50 are left. At the faces of the screens it is 14 to 63, because lenses are no obstacle, and no maker says what a screen bears there.

**But each eyepiece is a tuned circuit.** It hangs on two steel pins, and hard coats lie between them and the housing. They insulate. To radio waves such a coat is a capacitor, and the shields of the screen's cable close the ring. Somewhere between 70 and 148 MHz it resonates, and near 100 MHz the battery cable helps as an antenna. On that channel the picture may flicker or tear while somebody close by talks.

**Thin magnetic foil cures it on paper.** It is wound round each screen's cable inside the housing and round the battery cable on the helmet, and turns the swing into a little warmth, like the lump on a monitor's cable. What is left is at most 0.2 times what the screens' inputs bear, and 0.3 times when the goggle lies on a table, where no head damps it.

**It works the other way round too.** Without the foil a radio on the wearer's chest would lose stations far away. With it hardly anything of the goggle gets out. All of this is calculated. A real radio beside the first goggle has to show it.

</div>

<div class="new"></div>

## Does every screw clamp?

{{ fig("docs/assets/img/reach.svg", "The room left before the tip of each kind of screw when it clamps its part, from the worst case on the left to what the model draws on the right. The dot is what is usual. In the orange zone the screw stands on the bottom of its hole first.", height=4.7) }}

<div class="two">

**A screw that stands on the bottom of its hole** feels tight and clamps nothing. In the model every screw has room before its tip. A real one sits deeper, may be longer than it is called, and finds no thread right at the bottom.

**At 6 of 16 places** the last version's screws would usually have stood on the bottom before they clamp, or just as they do. Now none does: most of them are shorter there, and some of the holes deeper.

</div>

<div class="new"></div>

## Do the rings and caps reach their stops?

{{ fig("docs/assets/img/eyepiece-stop.svg", "The upper edge of an eyepiece cut through, the eye on the left. In the model's last version, left, the pod's thread ran out before the step, and the lens cell jammed there. Now it ends in a free groove, and in that lies a nylon line.", height=2.9) }}

{{ page_table("docs/mechanical.md", "Do the rings reach their stops?", cls="tight") }}

<div class="two">

**No tool cuts a full thread right up to a shoulder.** In its last shallow turns whatever is screwed on jams, before it touches its stop. In the last version that happened to all six kinds of rings and caps, and three of them are there to press a seal. Now each thread ends in a free groove.

**An eyepiece needs a stop at both ends.** It could have been turned out of its seal, and after three turns out of the pod. Now the nylon line stops it. Pulled out through a small window, the line lets the lenses go again.

</div>

<div class="new"></div>

## Strong enough

{{ fig("docs/assets/img/strength.png", "Stress in eight machined parts. The darker, the closer the metal is to staying bent.", height=3.15) }}

<div class="split">
<div>

The numbers say how many times the load could grow before the metal stays bent. The battery case has the least to spare, because it is large and flat.

{{ page_table("docs/toughness.md", "Strength", nth=0, cls="tight") }}

</div>
<div>

**Knocks.** 1 g is the pull of the goggle's own weight. The metal bears far more than is asked for, and so do its screws: the next page.

{{ page_table("docs/toughness.md", "Strength", nth=1, cls="tight") }}

On earth nothing bends in a fall. On concrete the carrier of the pods has to give way.

</div>
</div>

<div class="new"></div>

## Do the screws hold?

<div class="split w57">
<div>

**Both eyepieces hang on four screws,** and the whole goggle on four others. Ordinary ones of stainless steel would be the weakest link. In a hard knock those under the eyepieces would stretch long before the bracket that they hold gives way, and those in the shoe of the helmet mount would have nothing to spare.

**In a fall on concrete** they would tear. That is the wrong order: a bracket that bends still holds the eyepieces, a screw without its head doesn't. So the screws there are of titanium and of a harder steel, two of them thicker. Now the bracket bends. It is a cheap part, and once it is changed the chip lines the pictures up again.

**Every screw gets its torque.** No drawing gave one, and the smallest breaks at 0.15 N·m, less than a hand easily turns. One small torque screwdriver does them all.

</div>
<div>

{{ fig("docs/assets/img/bend.svg", "What each of the two rear screws of the bracket has to hold until it has taken up a fall. Calculated, not measured.") }}

</div>
</div>

{{ page_table("docs/mechanical.md", "How tight is each screw turned?", cls="tight") }}

<div class="new"></div>

## When it falls

{{ fig("docs/assets/img/fall.png", "How far the faces of three circuit boards stretch when the goggle falls from 1.5 m onto concrete, without its case. On the left in the model's last version, on the right in this one, with one more screw, or two soft strips.", height=3.3) }}

<div class="split w57">
<div>

The housing stops within a millisecond. What is inside swings on. In the model's last version three things weren't held well enough for that. Two of them are now.

**The battery's cells** had 2 mm of air at either end. In a hard fall they would have struck the battery board. Now ledges in the case bear them, and foam presses them onto the lower ones.

**The thermal core** gets up to 3.4 times what its maker tests it with. A lanyard and the hard case of the next page are its protection. Four screws into its back will keep it in its place, once its maker's drawing shows where.

</div>
<div>

**The circuit boards** bend between their screws, and the solder joints have to follow. Chips bear that a few dozen times: boards as large as a phone's have been dropped on purpose to find out. Long ceramic capacitors crack sooner. The battery board had four of them, and shorter ones took their place.

{{ page_table("docs/toughness.md", "A fall, and what is inside", cols=[0, 2, 3, 4], cls="tight") }}

</div>
</div>

<div class="new"></div>

## When a corner lands first

{{ fig("docs/assets/img/dent.png", "A front corner of the underside after a fall from 1.5 m onto concrete, in two cuts. The redder, the more the metal was stretched. Thin lines: where it stood before. Green: the room of the O-ring.", height=3.9) }}

<div class="split">
<div>

**In one fall of five the cover of the underside meets the floor first,** mostly with a front corner. Nothing soft is there. The dent gets 1.3 mm deep, and nothing inside is touched.

**The O-ring behind it holds.** Beside the corner its room gets up to a tenth of a millimetre wider, so the ring has less to spare, and a dented corner gets a new ring and a leak test. With thin walls in the corners too it would have opened two to four times as far: that is why these are 1.8 mm thick, and 1.2 between them.

</div>
<div>

**In one fall of four it is the shoe of the helmet mount.** Then the floor pushes back the bridge that carries the goggle. Its four screws would have torn, right beside the seal under its foot. Now the foot leans on a low ridge of the housing, and they bear more than twice as much.

**What gives first** are the four screws that hold the shoe, from half a metre on if all of the fall goes straight into them. Then the goggle is off its mount, but whole and tight.

**Most other falls** land on a soft eyecup.

</div>
</div>

<div class="new"></div>

## In its case

<div class="split w75">
<div>

{{ fig("docs/assets/img/case.svg", "The case cut open, and what goggle and battery pack feel in each of its 26 falls. Calculated, not measured.") }}

</div>
<div>

**The standard lets the closed case fall 26 times** from 1.22 m, once onto each face, edge and corner, on steel over concrete. The case stops at once, and what lies in it goes on into the foam.

**So the foam decides.** Usually it is cut to fit all round. In the cold, when it is stiffest, that would stop the goggle with over 400 g. Here it touches only where a push does no harm, and stands 20 mm back everywhere else.

**A small hard case is enough,** for $70 to 100, with foam cut from two sheets ([chapter 13](#c-13)). The hardest fall brings the goggle 130 to 170 g. Its weakest screws stretch at 230.

**The battery pack stands level with what stops it.** An inch higher, and in the heat it would have turned over in its place.

**A cheap trial comes first:** the printed goggle, made as heavy as the real one with coins, falls 26 times with a sensor in it.
</div>
</div>

{{ page_table("docs/toughness.md", "In its case", cls="tight") }}

<div class="new"></div>

## Shaken

{{ fig("docs/assets/img/vibration.png", "How much harder the thermal core is shaken than the goggle's mount, at each frequency.", height=3.7) }}

<div class="split">
<div>

Everything has frequencies at which it rings, as a glass does. Shaken there, it swings many times as far. The goggle first rings at 141 Hz, 141 times a second. Its circuit boards ring from 1,580 Hz up.

**On the head** it moves as one solid piece. A body follows its seat most strongly at about 5 Hz, far below.

**In a truck,** strapped down without its case, the thermal core gets 1.3 to 1.4 g on average. It allows 4.3 g.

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

What limits the goggle are its large parts, not the metal. All 149 part numbers on the boards are made for -40 to 85 °C or more, except the image sensor, and even on the hottest day each stays within its limit. The next two pages say more.

{{ page_table("docs/toughness.md", "Cold and heat", nth=1, cls="tight metal") }}

<div class="new"></div>

## In the sun

<div class="split w57">
<div>

At noon of a desert's hottest day the sun puts 8.6 W into the black goggle, nearly as much as its own electronics do.

**Switched off it bears that,** with screens of 70 °C. Switched on they would come to 90, and they may not even be stored above 80. So it says TOO HOT and goes dark by itself before that, at 76, by a thermometer beside each screen (D-134, D-144). By night it works on in air of 49 °C.

**The cameras may look into the sun,** and so may the thermal core.

**An eyepiece may not.** It works backwards too, and draws a small, bright picture of the sun on its screen. That is how cameras lose their viewfinders, and VR headsets their screens, in less than a minute.

Ours doesn't burn. A folded lens lets only a tenth of the light through, and the silicon under the screen spreads the heat. But light ages such a screen: after some days with the sun on it a line stays in the picture.

**So by day two soft caps close the eyepieces** (D-133), as is done on an AN/PVS-31A, or the goggle lies with them turned down.

</div>
<div>

{{ fig("docs/assets/img/optics-sun.png", "The sun's rays go through the folded lens onto the screen, and what lands there. Calculated with the custom lens at its worst place.", 5.6) }}

So many degrees above the air, once everything is warm:

{{ page_table("docs/toughness.md", "In the sun", cls="tight metal") }}

</div>
</div>

<div class="new"></div>

## The battery in the cold

{{ fig("docs/assets/img/cold.svg", "Left: how long one charge lasts, for the least, the usual and the most that the goggle takes. In the bands lie nine in ten of the laws that agree with what was measured on such cells. Right: the voltage that arrives at the goggle. Calculated, not measured.", height=3.9) }}

<div class="two">

**What a cold cell gives depends on the current.** The maker of ours shows 87 % of the charge at -40 °C, but at a current eight times the goggle's. There a cell warms itself by 30 °C. In our pack it stays cold, and at so low a current no maker shows anything. A cell made for endurance gives next to nothing then.

**So a program looked for the law behind the curves.** In the cold the liquid between a cell's layers gets thick, and the lithium passes more slowly through the skin of the grains, in and out. Many laws agree with 18 measured curves of three such cells. The goggle was run on 400 of them.

**It runs 7.9 hours at -20 °C and 6.3 at -40,** where a warm room gives 8.6. What the frost keeps back isn't lost: taken into a room, the pack that went dark at -40 °C gives an hour and a half more. Since 1 January 2027 the goggle goes on to 5.4 V and not only to 5.8, which brings 26 minutes in a warm room and 38 at -40 °C (D-150).

**The infrared light would end it early.** It pulls the voltage of a cold battery down. Switched on in the last 35 minutes at -40 °C, it would make everything dark. So it fades in time, and the goggle goes on (D-140).

**What helps is foam,** 10 mm of it round the pack: half an hour more at -40 °C. A heater would take more than the goggle does. One cell, a resistor and a freezer will tell which law is the right one (Q-109).

</div>

<div class="new"></div>

## When a battery cell fails

{{ fig("docs/assets/img/cell-fails.svg", "How high the pressure in the battery's case gets when a cell fails, and how hot the cell beside it. The model's last version in grey, this one in blue. Calculated from what others have measured with such cells, not tested.", height=2.75) }}

<div class="split">
<div>

Any lithium-ion cell can fail by itself. With good ones that happens to fewer than one in ten million, but these four hang at the back of the head. A full one lets out 12 l of burning gas within a fifth of a second and throws out half its weight as glowing dust.

**The first case would have burst.** Its small valve is made for air. The lid's screws would have torn after a hundredth of a second, and the lid flown off backwards. The cell beside the failed one would have got hotter than good cells have borne in NASA's trials.

**This one lets the gas out.** It pushes two light plates out of the case's upper end, away from the neck, and the case stays whole. Fibre paper between the cells holds back the heat. A narrow neck in the strip to each cell melts like a fuse.

NASA came to much the same with the battery of its spacesuits' helmet lights. In the first one all 45 cells went, one after the other.

</div>
<div>

**What no case can do:** on the hottest day, at the worst, a second cell still follows after ten seconds. So when the battery hisses, smells or smokes, or when the picture says BATTERY HOT and no sun explains it:

- **Helmet off, at once,** and away from it. Not the pack by hand: within seconds its case is too hot to hold.
- **Don't breathe the gas.** There is carbon monoxide in it, and hydrogen fluoride. Get out of the car or the room.
- **Then water on it, a lot.** No blanket and no ice, and nobody touches it for a quarter of an hour.

It charges where nothing round it burns, and not where somebody sleeps. No pack is worn before one like it has been made to fail in a trial (Q-104). Until then a camera battery from a shop runs the goggle (D-132).

</div>
</div>

<div class="new"></div>

## What still falls short

{{ page_table("docs/toughness.md", "What falls short", cls="tight snug") }}

### Board by board, on the hottest day: still air of 49 °C

{{ page_table("docs/toughness.md", "Cold and heat", nth=2, cls="tight snug") }}

<div class="keep">

## How it will be tested

{{ page_text("docs/toughness.md", "How it will be tested") }}

</div>

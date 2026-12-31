+++
title = "Making and building it"
lead = "Twenty-eight parts are made for it, the rest is bought. The order of assembly was found by taking the model apart."
reads = ["docs/mechanical.md", "docs/try-on.md", "mechanical/parts/README.md", "docs/viewer/build-order.json", "order/README.md", "hw/README.md#Every board goes through every tool", "hw/main-board/README.md#Bring-up order", "docs/roadmap.md", "docs/thermal.md#Bring-up checklist (Boson 320 first)", "docs/boards.md#The frame that a board is held in"]
own_numbers = []
+++
## The metal parts

{{ page_table("mechanical/parts/README.md", "Metal", nth=0, cols=[0, 1, 4, 5], cls="tight metal") }}

Three more are cut from 7075, a harder aluminium, because they carry the load:

{{ page_table("mechanical/parts/README.md", "Metal", nth=1, cols=[0, 1, 4, 5], cls="tight metal") }}

<div class="new"></div>

<div class="split w75">
<div>

## The fits that decide whether it works

{{ page_table("docs/mechanical.md", "Making the parts", cls="tight") }}

</div>
<div>

## Who can make them

A mill and a lathe can cut all 23 metal parts, but for a few slits that do no harm: the next page. They are hard anodised black, 0.025 mm thick. The eyecups, the keys and the boots of the pod cables are cast in black silicone, the lens flaps are printed in nylon. An optician cuts the near lens for one of them.

The drawings of all metal parts are in [appendix F](#c-F).

## Before any metal is cut

The model's next version has to be finished, with other grooves, another rubber and whole walls for the seals, shorter screws, stronger ones where they carry the goggle, threads on which rings and caps reach their stops ([chapter 8](#c-08)), buttons that click at every size ([chapter 7](#c-07)), eyepieces that slide without jamming, two pages on, focus rings that sand can't stop, and foil against a radio's waves ([chapter 8](#c-08)). A goggle of plastic is tried on, as shown after that. And the bought parts that others are built around are measured: the thermal core, the shoe of the helmet mount, the low-light lens and the battery plug.

{{ page_table("mechanical/parts/README.md", nth=0, cls="tight") }}

</div>
</div>

<div class="new"></div>

## Can a cutter get everywhere?

<div class="split w75">
<div>

{{ fig("docs/assets/img/cutters.png", "Mount bridge and housing, each spot in the colour of the tool that gets to it. Orange is what none gets to.", height=4.1) }}

</div>
<div>

**A model can have a shape that no tool can cut,** and nothing in it says so. So a program lets drills and mills of real length down on every metal part, from all sides, and looks what they leave standing. Usual tools get to *97 %* of the metal, long ones to *2 %* more, and a tap gets into every threaded hole.

**What it found does no harm,** but a shop would ask about each of these places, or charge for a special cutter. In the next version most of them are gone.

**One cap doesn't go straight in today.** It closes the round chamber of the battery socket, and the front edge of the plate above stands in its way as it does in the cutter's. It has to come from below. The check of the assembly had overlooked that, because it left out all that happens between two parts which screw into each other. Now it leaves out their threads alone.

</div>
</div>

{{ page_table("docs/mechanical.md", "Can a cutter get everywhere?", cls="tight") }}

<div class="new"></div>

## Do the eyepieces slide?

<div class="split w75">
<div>

{{ fig("docs/assets/img/slide.svg", "Both pins of an eyepiece, cut across, and how many eyepieces keep their picture within how many arcminutes. Calculated, not measured.", height=4.05) }}

</div>
<div>

**Each eyepiece hangs on two pins** and slides on them to the width of the wearer's eyes. On the way its picture may tilt by 3 arcminutes at most, about two pixels. A program puts 400 of them together, every size somewhere between the limits that the drawings allow, and slides them.

**As drawn today some jam.** The distance between the pins is fixed twice, by the holes in the carrier and by those in the eyepiece. Each may be a little off, and only the play of the rear pin makes up for it.

**The cure is a slot** for that pin, in the model's next version. It points at the front one. So the distance no longer matters, and the slot's width can be made close.

**The screw that keeps an eyepiece in its place** presses on nylon today, which is so hard that one cold night takes away its force. With a slice of rubber behind the nylon it keeps it.

</div>
</div>

{{ page_table("docs/mechanical.md", "Do the eyepieces slide?", nth=0, cls="tight") }}

<div class="new"></div>

## A goggle of plastic first

<div class="split">
<div>

Thirteen files for a 3D printer make a goggle with the real one's outside and nothing inside. It answers what no calculation can: does it fit this wearer's face, helmet and mount, and does the wearer get behind a red dot sight with it?

</div>
<div>

**It weighs what the real one will.** Slots take US nickels, 5.00 g each, until it is at 445 g. **And one can see through it.** A hole runs along each low-light camera's line. A dot that the wearer sees through it, behind an unloaded rifle, is one that the camera will see too.

</div>
</div>

{{ fig("docs/assets/img/try-on/worn.png", "The printed goggle on a head with helmet and mount. The numbers are the first eight things to find out, on the next page.", 9.7, height=4.75) }}

<div class="new"></div>

{{ page_table("docs/try-on.md", "What to find out", nth=0, cols=[0, 1, 2, 3], cls="tight") }}

<div class="split w75">
<div>

{{ fig("docs/assets/img/try-on/apart.png", "Taken apart: the printed pieces, their screws, two steel rods and 39 nickels.", 5.6, height=3.85) }}

</div>
<div>

### How it is made

A script makes the files from the 3D model and compares them with it after every change: closed, printable, the same outline from the side, from ahead and from above to 0.5 mm, no two pieces in one place, the right weight and balance.

{{ page_table("docs/try-on.md", "What to print", nth=0, cols=[0, 2, 3], cls="tight") }}

It is about ten hours of printing and 310 g of plastic. Nobody has printed it yet.

</div>
</div>

<div class="new"></div>

## Step by step: the camera module, twice

Every screw but the drag screw of the eyepiece gets a drop of low-strength threadlocker, a weak glue that keeps shaking from turning it out. A screwdriver still can. How tight each is turned stands in [chapter 8](#c-08).

{{ steps("camera", across=5) }}

## Step by step: the display pod, twice

{{ steps("pod", across=5) }}

<div class="new"></div>

## Step by step: the pods on their carrier

{{ steps("carrier", across=5) }}

## Step by step: the sensor head

{{ steps("head", across=5) }}

## Step by step: the battery pack

As the case is drawn today, no cell goes into it. It first gets a way out for the gas of one that fails, in the model's next version ([chapter 8](#c-08)).

{{ steps("pack", across=5) }}

<div class="keep">

## What glues, seals and greases it

Chosen from the makers' data sheets, not tried yet. Bonded parts lie for a week before they go in: what silicone gives off while it hardens would settle on the lenses. A bag of drying agent is closed in with every room, because damp goes through the rubber ([chapter 8](#c-08)).

{{ page_table("docs/mechanical.md", "Glue, sealant and grease", cls="tight snug glues") }}

</div>

<div class="split w75 keep">
<div>

## Switching it on for the first time

Each board is powered alone first, with a limited current and without what it feeds. The main board's order:

{{ page_text("hw/main-board/README.md", "Bring-up order") }}

</div>
<div>

## Ordering the electronics

The parts of all boards are added up in one order sheet: {{ repo.rows("order/parts.csv") | length }} different parts for one goggle and the two adapters for the bench, with spares, and one list of the bare boards. It is computed from the schematics, so it changes with them. Price, stock and state of every part were read on 23 December 2026. [Chapter 14](#c-14) says which parts are hard to get and which were swapped.

Every board has an assembly drawing for each side and a pick list. A fab package was built from each as a trial, and every check of it passed.

</div>
</div>

<div class="new"></div>

## The case it travels in

<div class="split">
<div>

{{ fig("docs/assets/img/case/packed.png", "Goggle and battery pack in the foam, seen from the front and above, without the lid.") }}

**A Nanuk T20,** 274 x 180 x 229 mm inside, holds goggle and pack through 26 falls ([chapter 8](#c-08)). It is watertight, and a valve lets its air out on a mountain.

**To pack it,** close the flaps and stand the goggle on its eyepieces, the mount away from the latches. The pack stands beside it on its charging spout, its bulging side towards the goggle. A spare carrier for the pods, a canister of silica gel and on top of them the unplugged cable go into the pocket. All together weighs 2.9 kg.

</div>
<div>

{{ fig("docs/assets/img/case/sheets.png", "The foam sheet by sheet, counted from the floor.") }}

**The foam** is closed-cell polyethylene an inch thick, nine pieces out of two sheets for $33. It touches goggle and pack only where a push does no harm.

**The pattern is in the repository,** seven pages to print at true size and to cut after, along a ruler with a long sharp blade. The first piece is fitted before the others are cut, because the case is rounded in its corners. Contact glue holds them together.

</div>
</div>

<div class="new"></div>

<div class="split w57">
<div>

## The frame that the boards come in

A fab's assembly line takes no board as small as these. It puts a frame round each one, joins the two by a few tabs, and cuts them apart at the end, or leaves that to whoever ordered.

**Nothing may be left standing where the housing is close.** Beside the camera board there are 0.20 mm of room. A stub there would push the board out of its place, and the image sensor with it. So the order sheets name the places where a frame may hold each board.

**The tabs are cut, not broken off.** Breaking bends the board, and ceramic capacitors crack from that. None stands nearer than 1.5 mm to a tab.

A check looks at the places again whenever a part or an outline has moved.

**Every label has to be legible.** The fab prints letters from 1.0 mm of height on. On the main board there is only room for 0.8 mm at some places, so its order asks for a finer printing. The battery board's labels are still that small, and grow with its next layout.

**A screw may sit off centre.** In the widest hole that the fab may drill it stands up to 0.17 mm beside the middle. On two boards its head, or the post under it, could then have got to a supply line, with only lacquer between them. Those lines run further away now, and a check watches it.

**No open hole in a pad.** Where a hole from one side of the board to the other opens in a pad, it draws the solder of the joint in. Four boards had 56 of them. They have none now, and the battery board follows. A check watches that, too.

</div>
<div>

{{ fig("docs/assets/img/boards/tabs.svg", "The goggle's five boards from the front, at one scale. Orange: where a frame may hold them. Red: edges that have to stay clear, with the room beside them in mm.", 5.6) }}

</div>
</div>

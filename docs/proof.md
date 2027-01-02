---
title: Where each requirement stands
nav_order: 3.5
---

# Where each requirement stands
{: .no_toc }

What speaks for each of the [requirements](requirements.md) today, and what is still to be shown.

{: .guess }
**Nothing has been built, so nothing has been measured.** What stands here comes from drawings, calculations and simulations. When a measurement replaces one, it goes into its row with its date.

| State | What it means | Which |
|---|---|---|
| **Drawn** | The drawings have it, and there was nothing to work out | 10: SYS-1, LAT-3, THM-1, THM-3, LL-5, REG-4, PWR-2, MEC-4, MEC-6, ENV-11 |
| **Calculated** | Worked out from the drawings and the makers' figures | 31: LL-3, LL-4, LL-6, LL-7, DSP-2, DSP-3, DSP-4, DSP-5, DSP-7, PWR-4, PWR-5, MEC-1, MEC-2, MEC-3, MEC-5, MEC-7, ENV-2, ENV-3, ENV-4, ENV-6, ENV-7, ENV-8, ENV-12, ENV-13, ENV-15, ENV-16, ENV-17, ENV-18, AIM-1, AIM-2, AIM-5 |
| **Simulated** | Our own code, or a circuit, has done it with simulated parts around it | 19: SYS-2, SYS-3, SYS-4, SYS-6, SYS-7, LAT-1, LAT-2, THM-2, THM-5, THM-6, LL-1, DSP-1, DSP-6, REG-1, REG-2, REG-3, PWR-3, ENV-14, AIM-3 |
| **Falls short** | Not met in every case, as far as we can tell | 5: PWR-1, ENV-1, ENV-5, ENV-9, ENV-10 |
| **Open** | Nothing says yet that it is met | 8: SYS-8, SYS-9, LAT-4, LAT-5, THM-4, LL-2, AIM-4, AIM-7 |
| **Rule** | Nothing to try: we keep to it | 5: SYS-5, AIM-6, EXP-1, EXP-2, EXP-3 |

`master-doc/build.py --check` holds this page against the others. Each requirement needs its row, and the numbers in it have to stand where its links lead. After a change of a row, `python3 master-doc/build.py --states` writes the list above anew.

1. TOC
{:toc}

## System

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| SYS-1 | Drawn | One core, two cameras, two screens and one FPGA in the [model](mechanical.md), on the [boards](boards.md) and in the [code](picture-path.md) | The finished goggle. The bench has one eye |
| SYS-2 | Simulated | After five photographs for each eye things stand *0.05 to 0.06°* from where they are, on average ([calibration](calibration.md#what-comes-out)) | The same through a real eyepiece, first [on the bench](bench.md#what-it-has-to-prove). Whether 45 of the 49 degrees are enough is Aaron's choice (Q-34) |
| SYS-3 | Simulated | All five modes, in the [FPGA's code](picture-path.md#what-the-wearer-would-see) and at the [rear button](firmware.md#the-three-buttons) | On the bench |
| SYS-4 | Simulated | Without a core, or while it starts or corrects itself, [the low light goes on](firmware.md#what-it-does-by-itself) | On the bench: without a core, while one starts, while its shutter clicks |
| SYS-5 | Rule | Each part and its class: [export control](export-control.md) | |
| SYS-6 | Simulated | One line of [signs](picture-path.md#what-the-wearer-would-see), painted by the simulated chip in time | Whether they can be read at night and don't disturb |
| SYS-7 | Simulated | Both ends of the line, with bad bits and a pulled plug: [updates](firmware.md#updates-without-opening-the-goggle) | Whether a real FPGA goes from its first design to the big one (Q-97), on the development kit |
| SYS-8 | Open | Nothing is drawn. The two screens [take all four](processing.md#who-does-what) of the FPGA's MIPI transmitters, so it would need another way out | Only if a recording is wanted |
| SYS-9 | Open | Nothing is written | Only if the shift between heat and low light [disturbs](display-optics.md#layout-and-parallax) up close |

## Latency

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| LAT-1 | Simulated | *0.1 to 0.7 ms* in the FPGA and its links, behind the shorter lens up to *1.0* ([budget](processing.md#latency-budget)) | What the screen adds (Q-14), with the [rig](processing.md#measuring-it) |
| LAT-2 | Simulated | *8 to 10 ms:* about 8 of the core's own by its maker's data sheet, the rest in the FPGA ([budget](processing.md#latency-budget)) | With the Boson+ in the goggle. The older Boson of the bench takes 24 by itself |
| LAT-3 | Drawn | No picture is kept on its way to the eye, and one counter in the FPGA sets the pace for all ([picture path](picture-path.md#how-it-works)) | The delay is the same after an hour |
| LAT-4 | Open | The rig is [described](processing.md#measuring-it) | It has to be built, together with the bench |
| LAT-5 | Open | Nothing is written. The motion sensor for it is on board A | Only if heat trails behind when the head turns |

## Thermal channel

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| THM-1 | Drawn | The Boson+ 640 with its 9.2 mm lens shows 49.9 x 39.3° by its [data sheet](thermal.md#chosen-parts) | |
| THM-2 | Simulated | The FPGA's code takes the 16 lines as they come and makes the contrast itself ([picture path](picture-path.md)) | With the used Boson 320 on the bench |
| THM-3 | Drawn | An [adapter board](thermal.md#board-c) for the bench, a flex for the goggle | |
| THM-4 | Open | Board C's own [list](https://github.com/aqsnyder/fusion_nods/blob/main/hw/thermal-adapter/README.md#bring-up-in-this-order) of steps | Board C and a Boson 320 have to be bought first |
| THM-5 | Simulated | The program moves the core's sync until its pictures [come when they are due](thermal.md#when-its-picture-comes) (D-103) | With a real core. An old one needs software of release 2.1 or newer |
| THM-6 | Simulated | It waits in aim mode, and FLAT FIELD NOW? in the [settings](firmware.md#the-three-buttons) sets it off | With a real core. One without a shutter is [for sale](thermal.md#chosen-parts), with the same lens |

## Low-light channel

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| LL-1 | Simulated | The FPGA's code takes all columns and the rows that are asked for. The sensor's registers are known from its data sheet and two public drivers | All rows of a real camera, then only some, 60 times a second (Q-90, Q-96, Q-98) |
| LL-2 | Open | Two lenses that fit by their maker's sheets ([the lens](low-light.md#the-lens)). How sharp they are in infrared these don't say | Three of each are bought first: size, sharpness in both lights, focus in cold and heat (Q-34, Q-84) |
| LL-3 | Calculated | *5 electrons* in a pixel, and with noise reduction the signal stands *8 times* above the noise ([at night](low-light.md#what-to-expect-at-night)) | [An evening outside](evening.md) with the first camera (Q-12) |
| LL-4 | Calculated | *2.5 times* above the noise, *4.6* while the head is still ([at night](low-light.md#what-to-expect-at-night)): trees, fences and animals, but grainy. An AN/PVS-31A [sees better](pvs-31a.md#in-the-dark) | The same evening |
| LL-5 | Drawn | [One source](low-light.md#two-sensors-final-unit) in the FPGA drives both | A short flash has to stand in the same rows of both pictures. The bench has one camera |
| LL-6 | Calculated | By IEC 62471 the wide light is exempt and the narrow one in risk group 1 ([eye safety](low-light.md#eye-safety)). The FPGA dims both by [25 pulses in every picture](processing.md#gateware-function-list) | No bands in the picture, on the bench |
| LL-7 | Calculated | Behind the left flap's lens it is sharp from *41 to 47 cm* ([close work](low-light.md#close-work)) | A map, through a bought pair of reading glasses (Q-92) |

## Display and eyepiece

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| DSP-1 | Simulated | The FPGA's code draws every pixel where the lens needs it, and as bright as the exact calculation to *half a step* of 255 ([picture path](picture-path.md#what-it-answers)) | A real screen takes it, at 60 Hz over both ports |
| DSP-2 | Calculated | Eight steps, each half as bright as the one before: at the eye *150* down to *1.2 cd/m2* ([the chain](display-optics.md#the-optical-chain-per-eye)) | The screen at its darkest beside white paper, [on the bench](bench.md#what-it-has-to-prove) |
| DSP-3 | Calculated | *72°*, blurred over *0.9 pixels* at 20° as designed, *1.1* as an ordinary workshop makes it ([ray trace](display-optics.md#eyepiece-ray-trace-results)) | No such lens has been ordered. A bought one shows first what this kind of lens looks like (Q-21) |
| DSP-4 | Calculated | *20 mm* from the lens to the eye, 19 from the glass before it. It is sharp while the eye turns by *20°* to any side, and that takes light over *12 mm* ([ray trace](display-optics.md#eyepiece-ray-trace-results)) | The same bought lens, then the custom one |
| DSP-5 | Calculated | The thread goes from -4 to +2 dioptres and [stops there](mechanical.md#do-the-rings-reach-their-stops) | Turned by hand, a hundred times |
| DSP-6 | Simulated | Between the eyes *0.02 to 0.05°* up and down and *0.03 to 0.07°* sideways are left ([calibration](calibration.md#what-comes-out)) | Two real eyepieces, their lenses [pushed to the middle](calibration.md#first-the-lenses-in-the-middle-of-their-eyepiece) first (D-127) |
| DSP-7 | Calculated | *29 g*, with cell, rings and eyecup ([masses](mechanical.md#mass-budget-head-unit)) | A scale |

## Registration

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| REG-1 | Simulated | *0.04 to 0.07°* between heat and what is warm, *0.20* at the worst place ([calibration](calibration.md#what-comes-out)) | On the bench, then on a chimney 100 m away |
| REG-2 | Simulated | HEAT ACROSS and HEAT DOWN in the [settings](firmware.md#the-three-buttons), in halves of a thermal pixel, kept in the flash | Still there after switching off and on |
| REG-3 | Simulated | The [lower button](firmware.md#the-three-buttons), for 2 m or what is set | A hand 2 m ahead |
| REG-4 | Drawn | Nothing is left to do, because only the pods with the screens move (D-59) | |

## Power

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| PWR-1 | Falls short | *7.3 to 10.5 h* in a warm room on [four cells](power.md#battery), so it is enough up to *8.0 W*. At 7.5 W *7.9 h* at -20 °C and *6.3* at -40 | The current of each supply on the bench. A cell in the freezer (Q-109) |
| PWR-2 | Drawn | [Board E](power.md#board-e) and the pack. The gauge's settings were tried on a simulated chip | A pack, charged and emptied in cold and heat. None is built before Q-104's trial |
| PWR-3 | Simulated | A chip on [board D](https://github.com/aqsnyder/fusion_nods/blob/main/hw/display-board/README.md) switches the screen's supplies in their order, whatever the program does and also when the plug is pulled (D-50, D-71). A buffer on board A holds the core in reset until the FPGA is loaded. That the core gets its supply first is up to the program (D-104) | A scope on boards C and D, without a core or a screen |
| PWR-4 | Calculated | Every board has its record of kicad-physics, and [toolcheck](boards.md#tool-flow) asks for a new one after each change | Ripple and ringing on the first boards |
| PWR-5 | Calculated | The case opens upwards at *2 bar*, and the next cell stays at *122 °C* as a rule ([if a cell fails](power.md#if-a-cell-fails)) | A pack that is made to fail (Q-104) |

## Mechanical

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| MEC-1 | Calculated | *438 g* as modelled. Glue, solder and grease bring it to *about 441* ([masses](mechanical.md#mass-budget-head-unit)) | A scale |
| MEC-2 | Calculated | Every eyepiece slides, whatever the sizes of its parts, and 99 of 100 stay within the goal ([do they slide?](mechanical.md#do-the-eyepieces-slide)) | Each pod slides dry before any glue, then a photograph at both ends of its way |
| MEC-3 | Calculated | *2 mm* ahead of the mount's hinge ([the model](mechanical.md#the-model)) | How it sits: [the printed goggle](try-on.md), weighted |
| MEC-4 | Drawn | A bought Wilcox shoe on the mount bridge ([on the helmet](mechanical.md#on-the-helmet)) | The places of its holes have to be measured (Q-32) |
| MEC-5 | Calculated | Each of the 20 rings touches [all the way round](toughness.md#do-the-rings-touch-all-the-way-round) | The leak test, at first with the empty metal |
| MEC-6 | Drawn | Camera board, cell and lens are [one module](mechanical.md#putting-it-together) with a seat that is [square within 0.02 mm](mechanical.md#making-the-parts) | A camera on the bench: is it equally sharp in all corners? |
| MEC-7 | Calculated | The FPGA stands *27.7 °C* above still air ([how warm](toughness.md#cold-and-heat)). Its soft pad [touches at every size](mechanical.md#how-the-soft-pads-are-squeezed) | The main board in its housing, with thermocouples |

## Toughness

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| ENV-1 | Falls short | Every small part holds the climate. The screens are only made for -20 °C ([cold and heat](toughness.md#cold-and-heat)) | A cold test of the first screen (Q-77), then the goggle in a chamber |
| ENV-2 | Calculated | The metal bears *2.6 times* the load [or more](toughness.md#strength), every ring [seals](toughness.md#how-hard-the-seals-are-squeezed), and boots and keys [stay in their seats](toughness.md#do-the-soft-seals-stay-in-their-seats). Only the battery socket is open: its maker states [2 m for 24 hours](toughness.md#what-falls-short) and leaves 20 m to the application | The empty housing and the bare socket [in a pressure pot](toughness.md#how-it-will-be-tested) |
| ENV-3 | Calculated | What keeps water out keeps dust out. Outside the seals no grain of [sand](toughness.md#in-dust-and-sand) gets into the focus thread, and slide, flaps and keys don't jam | A trial with play sand (Q-108). Blowing sand frosts the thermal window, so a film goes over it (D-138) |
| ENV-4 | Calculated | The metal is *3.4 times* or more [below its yield stress](toughness.md#strength), the ring that holds the front of each eyepiece *4.5 times* | A chamber that is pumped out, empty housing first |
| ENV-5 | Falls short | Goggle and boards bear it. The battery's cells are made for 60 °C at most ([what falls short](toughness.md#what-falls-short)) | A goggle without its cells in the chamber. The pack doesn't stay in a hot car |
| ENV-6 | Calculated | Rings that let little damp through and bags of drying agent keep it clear for [two to four months](toughness.md#does-it-fog-inside) | Two weeks over wet salt (Q-106), then the chamber |
| ENV-7 | Calculated | All stays dry inside, and only parts that bear salt lie outside ([where it gets to](toughness.md#where-salt-water-gets-to)). The bags of drying agent last [one to two weeks](toughness.md#does-it-fog-inside) there | The pressure pot, two days of salt fog, then every screw has to come out by hand |
| ENV-8 | Calculated | Metal and screws hold on the mount. [In its case](toughness.md#in-its-case) the worst fall brings at most *170 g*, and the pod carrier, which gives first, does so [at *820 g*](mechanical.md#how-tight-is-each-screw-turned) | 26 falls with the printed goggle (Q-107), then with the metal one |
| ENV-9 | Falls short | The pod carrier bends and its screws hold. Those of the mount's shoe [may tear](toughness.md#what-gives-in-a-fall), outside of every seal. A corner gets [a dent](toughness.md#when-a-corner-lands-first), and the O-ring beside it still holds at its usual size. The thermal core gets [more than its maker tests](toughness.md#a-fall-and-what-is-inside) | Its four threads, once FLIR's drawing is there (Q-28), then falls with a dummy |
| ENV-10 | Falls short | In a truck the core gets a third of what it allows. The standard's general test is [too much for it](toughness.md#vibration), whatever holds it | The shaker, with a dummy in its place |
| ENV-11 | Drawn | Windows sit in caps that turn, eyecups are pushed on, the cable has a plug ([water](toughness.md#how-the-water-stays-out)) | With gloves, on the [printed goggle](try-on.md) |
| ENV-12 | Calculated | Pins and screen's cable are [a ring that resonates](toughness.md#in-a-radios-waves). Magnetic foil round the cables takes what it brings to the screens' inputs down to *at most 0.2 times* what these bear on the head and *0.3 times* on a table, and the goggle stays *9 dB* below what the Army lets such things send (D-139) | The ring gone on a network analyser, then a real radio beside the goggle (Q-85) |
| ENV-13 | Calculated | The jet [gets in nowhere and breaks nothing](toughness.md#under-a-hot-jet): every seal presses with *3.0 bar* or more. But the screens get as warm as they may be stored, so it is no way to wash the goggle | A pressure washer, last of all, on the empty housing |
| ENV-14 | Simulated | By a thermometer beside each screen it says TOO HOT and [goes dark in time](toughness.md#in-the-sun) (D-134, D-144). Switched off its screens come to *70 °C* and may be stored at 80 | The two [caps](try-on.md#what-to-print) tried on. A clear summer noon |
| ENV-15 | Calculated | The goggle's own heat holds that glass *14.5 °C* above the air standing and *9.5* walking, so that it stays clear [down to *-5 °C* and further](toughness.md#does-it-fog-outside), and nothing is added against fog (D-141) | A glass disc in the printed goggle, on a cold evening (Q-110) |
| ENV-16 | Calculated | Ice locks keys, flaps, focus and slide, but finds no closed hollow that it could burst. Switched on it [thaws itself free](toughness.md#in-freezing-rain) in still air, and a knock frees the keys | The printed goggle's keys in a freezer (Q-111) |
| ENV-17 | Calculated | What a spark leaves for the chips is [a fifth of what they bear](toughness.md#when-a-spark-jumps-over) or less. Nothing behind a cover stands so near that it jumps there first (D-144) | A lighter's spark on the closed housing, then a spark gun (Q-112) |
| ENV-18 | Calculated | In ten minutes petrol gets *half a millimetre* deep into the soft parts. The two that couldn't bear it or weren't chosen [are now](toughness.md#what-fuel-and-cleaners-do) of other stuff (D-142) | Offcuts in petrol, oil and repellent (Q-113) |

## Aiming

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| AIM-1 | Calculated | The head tips *10°* and turns *5°* at 2.91 inches, at 2.26 it is *5 to 10°* each way ([which height](aiming.md#which-height)) | The printed goggle, and a rifle that is not loaded |
| AIM-2 | Calculated | *47 mm* to the rifle [at 2.91 inches](aiming.md#which-height), and as much or more [to the sight](aiming.md#which-sight) | The same |
| AIM-3 | Simulated | One press there, one back. The [outline](aiming.md#aim-mode) comes from the FPGA's code | A warm mug behind the sight, on the bench |
| AIM-4 | Open | The scene sets the exposure, not the dot, in the simulation too. Whether the lens draws a halo no maker says | A red dot sight before the first camera |
| AIM-5 | Calculated | The front sight is blurred over *2.2 mrad* instead of 12 ([iron sights](aiming.md#iron-sights-and-the-flaps)) | The flaps with gloves, on the printed goggle |
| AIM-6 | Rule | Neither the code nor a board has any of it | |
| AIM-7 | Open | It depends on the lens, as LL-2 | An infrared LED 10 m away, before the first camera |

## Compliance

| ID | State | What speaks for it | What is still to be shown |
|---|---|---|---|
| EXP-1 | Rule | [Working rules](export-control.md#working-rules-for-this-project) | |
| EXP-2 | Rule | The same | Before each order |
| EXP-3 | Rule | It stands on the [front page](https://github.com/aqsnyder/fusion_nods#readme) | |

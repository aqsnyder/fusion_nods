---
title: Buttons and firmware
nav_order: 7.7
---

# Buttons and firmware
{: .no_toc }

**The microcontroller's program is written and runs in simulation** (2026-12-23): what the three buttons do, what the goggle does by itself, and the work behind every picture. The
finished program, as it would go into the chip, was run instruction by instruction inside a simulated goggle. No real chip has run it yet. The code, how to build it and how to run
the simulation: [`firmware/`](https://github.com/aqsnyder/fusion_nods/tree/main/firmware).

1. TOC
{:toc}

## The three buttons

They sit on the wearer's left, 12 mm apart: one in front, one behind it, and one below, between the two (D-84).

| Button | Pressed | Held for a second, then let go |
|---|---|---|
| **Front** | Aim mode, and back: heat is only an outline (AIM-3). It counts as soon as the button goes down | |
| **Rear** | The next way to show heat: laid over, only what is hot, outline, heat alone, no heat (SYS-3). Not in aim mode | Infrared light on, and off (LL-6) |
| **Lower** | Heat fits at close range, and back (REG-3). That is 2 m, or what is set | The settings, and back |
| **Front and rear** | | The goggle goes off, and on |
| **Lower held,** and meanwhile front or rear | Brighter, darker, in eight steps (DSP-2) | |
| **All three** | Nothing: that is what water does at depth | Nothing |

What others can see and what takes the picture away must not happen by accident. So the infrared light and switching off need a longer press, and they happen when the button is let go. Until
then the line in the picture says what will happen, and whoever holds on for four seconds calls it off.

![The line in the picture after each press: battery, hours left, how heat is shown, close range, and the warning for the infrared light](assets/img/firmware/signs.png)

The program drew these lines itself, in the simulation. In the goggle they stand 18.6° below the middle of the picture (D-78).

**The settings** come one after the other. The lower button goes on to the next, the front one means less and the rear one more. They close by themselves after ten seconds without a press.

| Setting | |
|---|---|
| LIGHT | Flood, spot, or both |
| POWER | 3, 10, 30 or 100 % of the infrared light |
| HEAT ACROSS, HEAT DOWN | Moves the heat over the low-light picture by half a thermal pixel a step, up to 40 pixels each way (REG-2). A cross shows the middle meanwhile |
| FLAT FIELD NOW? | The thermal core corrects its flat field when it is asked to (THM-6) |
| NEAR | The distance for the lower button: 1, 1.5, 2, 3 or 5 m |

What is set stays, also when the battery is taken out.

## What it does by itself

| When | What happens | In the simulation |
|---|---|---|
| **Flipped up** | Both eyepieces and the infrared light go dark, so that nothing shines at the helmet's brim. Looking up steeply doesn't count, up to 110° | *0.7 s* after the flip begins |
| **Flipped down** | The picture is back, and the light as it was | *0.24 s* after it begins |
| **Up for five minutes** | Everything goes off, except the motion sensor (D-85) | The chip sleeps for 99.7 % of the time |
| **Down again after that** | It goes on by itself. The infrared light stays off | A picture after *1.6 s* |
| **Left on a table for ten minutes** | It goes off, unless it runs on USB | After 598 s |
| **The battery is changed** while it was on | It goes on by itself with the next one, as it was set | A picture after *1.1 s* |
| **Dusk and dawn** | The cameras begin or stop adding 2 x 2 pixels (D-76), once each way | Dark for *73 ms* |
| **Out of daylight into a dark room** | Exposure, gain and the FPGA's brightness follow together | Right again after *0.64 s* |
| **A shot, or another flash** | One bright picture alone doesn't count, so those after it are no darker | Eight flashes, each a thousand times as bright as the scene: no change |
| **The head holds still in the dark** | Exposures of two or four pictures (D-82), and back as soon as it moves | Four pictures all the time at rest, one all the time when the head moves |
| **In aim mode** | The thermal core has to wait with its own corrections, which freeze the heat for a moment (THM-6) | |
| **The infrared light goes on** | The hours left change in one step to what they are with it, and back when it goes off | After 5 s, within *3 %* of the truth |
| **Half an hour of battery left** | The battery's sign blinks | At 30 minutes |
| **Battery empty** | Everything goes off in its right order, before the pack cuts the supply | At 5.6 V |
| **Too hot** | The infrared lights dim by their own sensor from 70 °C on, the screens step by step from 10 °C below their limit | In air of 30 °C both lights settle at *79 °C* and half their power |
| **Something fails** | It is switched off and tried again, each time a little later. The rest goes on, and the line says what is missing: LEFT OUT, RIGHT OUT, HEAT OUT, MOTION | A screen is back after *2 to 3 s*, the whole goggle after a fault of the FPGA in *2 s* |

Switched on by hand it shows a picture for ten seconds even if it hangs flipped up, because whoever presses the buttons wants to see something.

**In the cold the screens start at once,** without a wait (Q-77). Three minutes of the goggle's own heat would make them less than a degree warmer.

## The work behind every picture

Sixty times a second, a little before each picture, the FPGA calls the microcontroller. It then has to say

- how far each of 2 x 135 pieces of the night picture has moved since the last one, worked out from the motion sensor. The noise reduction needs the first row of them when the picture begins
  and the last 15 ms later;
- how long the cameras shall expose, and how much brighter the FPGA shall make the picture, from the light that the FPGA has measured;
- whether the cameras shall go on exposing instead of sending the next picture.

Everything else, from the buttons to the lights, waits for a pause in between. When nothing is left to do the processor rests until the next call.

**The motion sensor's zero** wanders with its temperature, and noise reduction needs it to 0.1 degrees per second. So the program learns it while the goggle is worn: what is left of the
turning when all the wobbling of a head is averaged out must be the sensor's own.

## How it was tried

There are three simulated goggles, each with its cameras, screens, thermal core, lights, battery, motion sensor and a wearer's head. They complain when something is done to a part that its maker doesn't
allow, such as a supply taken away too early.

| Simulated goggle | What it is for |
|---|---|
| The program's source on a computer, with a model of the FPGA | All that is in the tables above, and 160 storms of random buttons, flips, light and broken parts, half with the slowest and half with the fastest clock that the chip may have |
| The same with [the FPGA's real code](picture-path.md) | Do the two understand each other? In three seconds of start, day, night and stop the same 2,337 things happen, within *0.01 ms*, and all 24,226 words of the FPGA's tables agree |
| The finished program, instruction by instruction, in a simulated STM32G474 | Does it still work on the chip, and in time? The same 2,337 things happen, never more than *5 ms* apart, because the buttons are looked at every 5 ms |

| Question | Answer |
|---|---|
| How long until both eyes see? | *1.1 s* after the buttons are let go; heat *2.2 s* later. How fast the real FPGA loads and the real core starts is a guess in this |
| Do the shifts for the noise reduction come in time? | **Yes, all of them,** on the simulated chip at least *0.2 ms* before they are wanted |
| Are they right? | Over 16 pictures they stay within *0.8 pixels* of the exact calculation on average (rms), 2 at most |
| How busy is the processor? | *22 to 30 %* of its time |
| Does it fit? | 47 of 256 KB of flash, and 83 KB of another 256 for this goggle's own tables. 39 of 128 KB of memory |
| Is anything treated wrongly? | **No.** In all these tests no part complained |

**What went wrong first, and is corrected:**

- The settings were written into the flash every six seconds, which would have worn it out after some 2,000 hours.
- Erasing an old page of them held up everything for 22 ms.
- A single flash of light made the next picture ten times too dark.
- Just after the start the sign promised four times too many hours, because the pack's gauge begins its average with the current of a goggle that is off.
- The microcontroller has no crystal, and at -40 °C its clock may be *3 % slow*. Then one in nine of the shifts for the noise reduction came too late. Now it keeps time by the pictures of the FPGA, which has a crystal.

{: .guess }
All of this is a simulation, and its parts behave as their makers describe them, or as we guess where they don't say. What only real parts can show stands below.

## What is still open

- **Two signals reach the chip at 1.8 V,** where a 3.3 V input of this chip needs [at least 1.9 V](https://community.st.com/stm32-mcus-products-25/stm32g4-i-o-input-high-level-voltage-129545):
  "supplies are good" and "FPGA is loaded". Both pins can measure voltages as well, so the program does that. The board stays as it is.
- **An update without opening the goggle** (SYS-7) needs a way of our own, because the loader that ST has built into the chip can't use the two data lines of the battery socket (Q-93).
- **The screens' start-up commands and most of the camera's** come from data sheets that may not be passed on. They stay out of the repository and are added when the calibration of a goggle is made (D-87).
  The simulation uses stand-ins.
- How the motion sensor lies on the board (Q-94), whether the buttons' times and the angle of the flip suit a wearer (Q-95), and from which picture on a camera uses a new exposure (Q-96).
- **The shift from the eye spacing** (REG-4) needs no firmware. The cameras stay where they are when the pods are moved, and heat is laid over their picture before it goes to the screens.

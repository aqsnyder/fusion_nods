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
| **Flipped up** | Eyepieces and infrared light go dark, so nothing shines there, and the cameras sleep. Looking up to 110° doesn't count | *0.7 s* after the flip begins |
| **Flipped down** | The picture is back, and the light as it was | *0.24 s* after it begins |
| **Up for five minutes** | Everything goes off, except the motion sensor (D-85) | The chip sleeps for 99.7 % of the time |
| **Down again after that** | It goes on by itself. The infrared light stays off | A picture after *1.4 s* |
| **Heat alone, or none** | What isn't shown sleeps (D-151), for [two to three hours more](power.md#what-isnt-shown-sleeps): with the heat alone the infrared light at once and the cameras after 5 s, without heat the thermal core after a minute, but not in aim mode, nor while a computer talks to it | The low light is back after *0.23 s*, the heat after *2.9 s*. Until then the line says HEAT WAKES |
| **Ten minutes on a table** | It goes off, unless it runs on USB | After 599 s |
| **The battery is changed** | It goes on by itself with the next one, as it was set | A picture after *0.9 s* |
| **Dusk and dawn** | The cameras begin or stop adding 2 x 2 pixels (D-76), once each way. For that they have to fall asleep, and after waking their first 8 pictures aren't steady (D-99) | The low light is away for *0.22 s*, the heat stays |
| **From day into the dark** | Exposure, gain and the FPGA's brightness follow together | Right again after *0.8 s* |
| **A shot, or another flash** | One bright picture alone doesn't count, so those after it are no darker | Eight flashes, each 1,000 times as bright: no change |
| **Head still in the dark** | Exposures of two or four pictures (D-82), and back as soon as it moves | Four pictures at rest, one when the head moves |
| **In aim mode** | The thermal core has to wait with its own corrections, which freeze the heat for a moment (THM-6) | |
| **Thermal core slow or fast** | The FPGA notes when its pictures come, and the program moves its sync until they come [when they are due](thermal.md#when-its-picture-comes) (D-103). What it has found it keeps until the battery is taken out | In step *1.8 s* after the first picture of a core that takes 2.4 ms longer than its maker says, at once from the next start on |
| **The infrared light goes on** | The hours left change in one step to what they are with it, and back when it goes off | After 5 s, within *3 %* of the truth |
| **Half an hour left** | The battery's sign blinks | At 30 minutes |
| **A nearly empty battery** | The infrared lights give way first (D-140): the pack [surely gives 2.05 A, no more](power.md#board-e), and [in the cold its voltage sinks](power.md#in-the-cold). Always *40 ms* before the core's shutter moves or the screens get brighter. At last the screens' two brightest steps go too | At -40 °C the flood light at *half* 45 minutes before the end. Never more than *2.01 A* |
| **A computer on USB-C** | At board A's socket it reaches the thermal core, for [FLIR's own app](thermal.md#what-has-to-be-set-once), as long as the goggle runs and 4.4 to 5.1 V stand there. The core takes 5.25 V at most, a USB-C charger may give 5.5 | 4.5, 5.0 and 5.1 V are let through, 4.1, 5.3 and 5.5 V not |
| **Battery empty** | Everything goes off in its right order, before the pack cuts the supply | At 5.4 V (D-150) |
| **A new battery's gauge** | Its maker sets it for other cells, by which ours pass for empty when they are half full. Until it has been told ours (Q-43), the goggle goes by the battery's voltage and shows no hours | A gauge that hasn't been told isn't believed. The hours of one that has stand there with the first picture |
| **Too hot** | A thermometer beside each screen tells how warm these are (D-144). From 60 °C on they dim, at 70 °C the line says TOO HOT, and at 76 the goggle goes dark (D-134). If neither answers, the program reckons by a sensor in the housing's metal (D-107), and then stops 5 °C earlier by day. By that sensor the infrared lights dim too, from 70 °C on | In air of 30 °C the lights settle at *79 °C*. In [full sun at 47 °C](toughness.md#in-the-sun) it goes dark after *6 minutes*, with screens of *75 °C*. Without the thermometers *14 minutes* and *80 °C* |
| **A drying bag is full** | The line says DAMP for the first minute after switching on, if there is more than 10 % of relative humidity [beside a screen](toughness.md#does-it-fog-inside) (D-144). Once is enough, because the bags can't be changed outdoors | At 4 % nothing, at 15 % the word |
| **The battery gets too hot** | The line blinks BATTERY HOT, before any other warning: from 60 °C on, or when it warms by 5 °C within a minute. In the sun of a hot day that means shade, else [helmet off](power.md#if-a-cell-fails). At 75 °C the pack switches itself off | After *3 s*. Neither the way from the frost into a warm room nor a slow rise to 59 °C sets it off |
| **A button stays down** | By dirt or a broken switch: after ten seconds without another press the others work without it, and the line says KEY STUCK (D-125). Front and rear held still switch the goggle off and on: whoever presses both presses the one that sticks as well | Each of the three, also after a dive. Switched off the goggle sleeps. Awake it would empty a full battery in *two months* |
| **Something fails** | It is switched off and tried again, each time a little later. The rest goes on, and the line says what is missing: LEFT OUT, RIGHT OUT, HEAT OUT, MOTION. HEAT SYNC and HEAT ROWS mean that the thermal core isn't [set as it should be](thermal.md#what-has-to-be-set-once). Without a camera both eyes still get the heat | A screen is back after *3 s*, the whole goggle after a fault of the FPGA in *1.3 s* |

Switched on by hand it shows a picture for ten seconds even if it hangs flipped up, because whoever presses the buttons wants to see something.

**In the cold the screens start at once,** without a wait (Q-77). Three minutes of the goggle's own heat would make them less than a degree warmer.

## Updates without opening the goggle

The goggle is sealed, so new software comes in through the battery's socket (SYS-7). The adapter for it, a [Raspberry Pi Pico 2](https://www.raspberrypi.com/products/raspberry-pi-pico-2/) with a
diode and a socket like the pack's, takes the pack's place at the end of the battery cable, and a computer has the rest (D-91). No board had to change for it.
Whoever holds the goggle can put a program in: nothing is signed. For Aaron's own goggle that is enough. One for sale would need a proper programmer, and a loader that takes signed programs only.

1. On the computer: `python3 firmware/tools/update.py send goggle.zip`.
2. The pack comes off the battery cable, the adapter's plug goes there instead. The goggle knows the adapter by its voltage: 5 V from USB, where even an empty pack has about 6. It stays
   dark and asks the computer for what is new.
3. When the computer says that the update is in the goggle, the pack goes back, and the goggle works as always.

![The computer, the adapter, the microcontroller and the FPGA in a row, and below them what lies in the two flash memories: what is in use, what the next update takes, and what no update touches](assets/img/firmware/update.svg)

**What works stays until the new one has proved itself** (D-89). There are two places for the program, each with the calibration that belongs to it, and two for the FPGA's big design. An update only goes where
nothing is in use. It counts when all of it has arrived, and is on trial until both eyes have had a picture for ten seconds.

| What goes wrong | What happens | In the simulation |
|---|---|---|
| **The plug is pulled,** or the computer stops | The version before starts with the next battery. The update can be sent again at any time | Pulled at 235 moments of an update |
| **Something arrives garbled** | Each piece of 4 KB carries a check, and is asked for once more | With one bad message in a hundred it takes half as long again |
| **The file doesn't fit:** another board, damaged, a part missing | The goggle refuses it, and the computer says why | 16 kinds |
| **The new program hangs or crashes** | After five starts the version before is back, by itself | *2.6 s* later |
| **The new FPGA design doesn't work** | The same | A picture *12 s* after the buttons were pressed |
| **The version before was better** | `update.py back` | |

**How long it takes:** a program alone *3.5 s*. A new design for the FPGA *2.7 to 5.2 minutes*, depending on how much smaller it gets when it is compressed. More than half of that is the two data lines of the socket.
A design that the goggle has already isn't sent again.

**The FPGA's flash can only be reached through the FPGA.** So that one always loads a small design of ours first (D-90), from a quarter of the flash that is locked while anything is written. It leads the
microcontroller through to the flash, and has the FPGA load one of the two big designs. That makes every start *0.15 s* longer.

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
allow, such as a supply taken away too early. For the cameras that is Sony's [data sheet](https://dl.khadas.com/products/add-ons/cameras/imx585/datasheet/imx585-datasheet.pdf), for the FPGA [Efinix's](https://www.efinixinc.com/docs/titanium180-ds-v3.8.pdf), for the thermometers [Sensirion's](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf).

| Simulated goggle | What it is for |
|---|---|
| The program's source on a computer, with a model of the FPGA | All that is in the tables above, and 160 storms of random buttons, flips, light and broken parts, a button that sticks and sleeping cameras among them, half with the slowest and half with the fastest clock that the chip may have |
| The same with [the FPGA's real code](picture-path.md) | Do the two understand each other? In three seconds of start, day, night and stop the same 2,558 things happen. The FPGA's signals agree within *0.01 ms*, messages within *0.5*, and going off, for which the program looks at the buttons every 5 ms, within *0.8*. All 24,402 words of the FPGA's tables are the same. From the pictures the FPGA reads that the cameras do what they were told |
| The finished program, instruction by instruction, in a simulated STM32G474 | Does it still work on the chip, and in time? The same 2,558 things happen, never more than *5 ms* apart, because the buttons are looked at every 5 ms |

The FPGA's small first design is its real code in all three. The updates run in the first and the third, and once more with the adapter's own program and the computer's own at the other end of the line.
The version for the [bench](bench.md#what-is-different-from-the-goggle), where the chip sits on a bought board without a battery and with one eye, runs in the third: from its first start to an update.

| Question | Answer |
|---|---|
| How long until both eyes see? | *0.9 s* after the buttons are let go; heat *2.6 s* later. How fast the real FPGA loads and the real core starts is a guess in this |
| Do the shifts for the noise reduction come in time? | **Yes, all of them,** on the simulated chip at least *0.13 ms* before they are wanted, also when the line in the picture changes just then |
| Are they right? | Over 16 pictures they stay within *0.7 pixels* of the exact calculation on average (rms), *2.4* at most. They know the curve of each goggle's lenses: without it they would be *4 to 6 pixels* off with the [longer ones](low-light.md#the-lens), and *12 to 15* with two unequal shorter ones |
| How busy is the processor? | *29 to 43 %* of its time |
| Does it fit? | 56 of the 116 KB in each of its two places, and 85 of 126 KB for this goggle's own tables. The loader: 10 of 16 KB. 41 of 128 KB of memory |
| Is anything treated wrongly? | **No.** In all these tests no part complained |

**What went wrong first, and is corrected:**

- The settings were written into the flash every six seconds, which would have worn it out after some 2,000 hours.
- Erasing an old page of them held up everything for 22 ms.
- A single flash of light made the next picture ten times too dark.
- Just after the start the sign promised four times too many hours, because the pack's gauge begins its average with the current of a goggle that is off.
- The microcontroller has no crystal, and at -40 °C its clock may be *3 % slow*. Then one in nine of the shifts for the noise reduction came too late. Now it keeps time by the pictures of the FPGA, which has a crystal.
- The cameras lost their signals and supplies while they were awake. Sony wants them to fall asleep first and to finish their picture. That came out when its data sheet turned up (D-99).
- With both infrared lights at full power and a nearly empty battery it asked the pack for *2.3 A*. The pack's limiter may hold back from 2.05 A on, and the wearer would have stood in the dark.
  Later FLIR's data sheet showed the same for the moment in which the thermal core's shutter moves, and with all white screens at their brightest.
- With a battery that gives way in the frost as the real one will, the flood light switched on 45 minutes before the end made the whole goggle dark, and both lights together asked for *2.1 A* until the program saw how far they pulled the
  voltage down. Now they brighten in steps and fade in time (D-140).
- Whatever stood at the USB-C socket was led to the thermal core's own USB pin. That takes 5.25 V, and a USB-C charger may give 5.5.
- The thermal core's pictures were wanted at the very moment that its maker names, and the data sheet says *about*. One that came a few µs later would have left gaps in the heat. Now the goggle measures it.
- After a loose cable the heat could stay out of step until the next start: the core's answer to a question from before it stopped was taken for its answer to the new one.
- The FPGA began to load while its supplies were still rising. Efinix wants them to stand for 4.5 ms first. The loader had the same fault, and that one stays in a goggle for good. Now both wait (D-106).
- The thermal core was switched on only after the FPGA had loaded. Until then that pulls all of its lines up, and so into a core without supply. Now the core comes first (D-104).
- By the motion sensor's thermometer the screens would have gone to their darkest step on a night of 28 °C, for nothing. It may be [15 °C off](https://cdn.sparkfun.com/assets/4/1/8/e/2/lsm6dsv16x.pdf), and it lies on the warm main board. Now the
  thermistor beside the flood light counts (D-107).
- By that one the screens had *80 °C* in full sun before the goggle went dark, as much as they may have in store. Since 2027-01-01 each has a thermometer of its own beside it (D-144).
- For 76 ms after it is switched on the gyroscope [swings before it settles](https://cdn.sparkfun.com/assets/0/a/c/c/9/an5763-lsm6dsv16x-6axis-imu-with-embedded-sensor-fusion-ai-qvar-for-highend-applications-stmicroelectronics.pdf). The program took that for turns of the head.
- After a quick change of the battery a part of the microcontroller [can wake in any state](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf): two buttons dead, and 3.4 V at a pin of the FPGA that is made for 1.8. The first number stored in each block of its
  memory could be lost as well. Both are on ST's own list of the chip's faults, and the simulated chip has them now. The old program didn't even start on it.
- In the heat the processor would have run at 174 MHz, where 170 are allowed (D-108).
- Switched off just while it spoke with the battery's gauge, the goggle held one of its two lines down as long as it was off. That takes *0.8 mA*, nearly as much as [all the rest](power.md#board-e). Now it ends the message first.
- The screens would have stayed dark. Each one's own board holds it in reset until a capacitor is full, 130 ms after its start as a rule and 224 at most, and the program spoke to it after 125. The simulated screens had
  been quicker than that. Now they are as slow as the slowest parts allow, the capacitor is smaller, and the program waits for longer (D-111).
- At dusk and dawn the last step has to fall into the 0.3 ms after a picture's call. The program looked for them once in each round of its jobs, every 0.3 to 0.6 ms, and so it missed them now and then: the low light stayed
  away for up to *two pictures* longer. Now that step goes before all other jobs.
- In the last light of dusk the program asked the cameras for less gain than they have in their quiet mode, [10.2 dB at least](https://github.com/will127534/imx585-v4l2-driver). Now it goes no lower, and the FPGA makes the picture darker behind them.
- Behind the shorter lens the cameras are to read only some of their rows (D-93). The program asked for that with the number that a sister of the sensor wants. Its own one is [public by now](https://github.com/Kurokesu/imx585-rpi-driver), and the program and the simulated
  camera go by it.
- One wrong bit in what the goggle says of itself stopped an update for good.
- Called back twice in a row, the goggle went back to the version that had just been given up.
- The values that ST lists for 400 kHz count on slow edges. With quick ones the socket's data lines ran at 444. Now it is 360 at most.
- A battery whose plug bounces could be taken for the adapter, and the goggle would have stayed dark until it was plugged in again.
- A button that stayed down took the other two with it. By hand the goggle could no longer be switched on or off, and switched off it never slept (D-125).
- When the line in the picture changed just before a picture began, painting all of it at once took *0.3 ms*, and the first shifts for the noise reduction came only *0.04 ms* before they were wanted. Now it is painted a few letters
  at a time.
- When a supply gave way for a moment during the start, the FPGA began to load as soon as it was back, where Efinix wants 4.5 ms first. Now the start begins anew, and the picture comes *1.3 s* later.

{: .guess }
All of this is a simulation, and its parts behave as their makers describe them, or as we guess where they don't say. What only real parts can show stands below.

## What is still open

- **Two signals reach the chip at 1.8 V,** where a 3.3 V input of this chip needs [at least 1.9 V](https://community.st.com/stm32-mcus-products-25/stm32g4-i-o-input-high-level-voltage-129545):
  "supplies are good" and "FPGA is loaded". Both pins can measure voltages as well, so the program does that. The board stays as it is.
- **The update on real parts** (Q-97): above all, whether the FPGA goes from its first design to a big one as its maker describes it. That can be tried on the development kit,
  with [the bench's program and wires](bench.md).
- **The screens' start-up commands and most of the camera's** come from data sheets that may not be passed on. They stay out of the repository and are added when the calibration of a goggle is made (D-87).
  The simulation uses stand-ins.
- How the motion sensor lies on the board (Q-94), whether the buttons' times and the angle of the flip suit a wearer (Q-95), and whether a camera uses a new exposure from the picture on that its data sheet names (Q-96).
- **The shift from the eye spacing** (REG-4) needs no firmware. The cameras stay where they are when the pods are moved, and heat is laid over their picture before it goes to the screens.

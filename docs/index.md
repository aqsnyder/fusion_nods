---
title: Overview
nav_order: 1
---

# Fusion NODs
{: .fs-9 }

A home-built binocular goggle that overlays long-wave thermal imagery on digital low-light imagery, with no
perceptible delay, made from parts an individual in the US can buy.
{: .fs-6 .fw-300 }

By Aaron Snyder ([@aqsnyder](https://github.com/aqsnyder)), with help from Claude Code.
{: .text-grey-dk-000 }

{: .important }
A 30/60 Hz thermal core and any goggle built around it are export controlled. Legal to build and use in the US;
not to be taken, shipped or sold abroad without a licence. See [Export control](export-control.md).

## The idea in one paragraph

Fielded fusion goggles put a thermal image on top of an image-intensifier tube. This project does the same with
a digital low-light sensor in place of the tube. Two Sony IMX585 mono cameras stand level with the eyes, 62 mm apart. Each eye looks
at its own 1.03" micro-OLED through a thin pancake lens, at exactly 1.00x magnification over a field of 72 x 45 degrees, more
than twice the area of a 40 degree tube. One Teledyne FLIR Boson+ 640 thermal core sits between the cameras and is
warped into the middle of both pictures as an overlay. An Efinix Ti180 FPGA carries every pixel from sensor to screen
without a frame buffer in the low-light path, which is what keeps the delay under 5 ms. A small microcontroller
handles the controls, calibration and battery. The battery rides on the back of the helmet as a counterweight.
The goggle is drawn to be used in any climate and behind a rifle's red dot sight, and to meet or beat the
[AN/PVS-31A](pvs-31a.md) that special operations forces wear.

<p>
<img src="assets/img/exploded/wearing.png" width="42%" alt="The goggle on a helmet, in front of the wearer's eyes">
<img src="assets/img/goggle-render.png" width="55%" alt="The goggle from the front, from behind and from below, and the battery pack">
</p>

The head is the NIOSH medium headform by tprestero, <a href="https://3d.nih.gov/entries/3DPX-015142">NIH 3D</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
{: .fs-2 }

## Two stages

| Stage | What it is | What it is for |
|---|---|---|
| 1. Monocular bench prototype | One camera and one screen on the Ti180 development kit, with a used Boson 320 standing in for the Boson+ on the same connector and a ready-made pancake lens | Proves genlock, latency, screen bring-up, night performance, the Boson interface and the calibration method before the $5,847 core is bought |
| 2. Final binocular unit | Custom boards A to F, Boson+ 640, two eyes, one machined housing with sliding display pods | The goggle |

## Targets and where they stand

| Target | Design figure | Status |
|---|---|---|
| Thermal 640x512 at 60 Hz | Boson+ 640, 50 degree lens | Chosen, not ordered |
| Field of view | 72 x 45 degrees low light, 50 x 40 degrees thermal | Ray trace and data sheets. A [shorter lens](low-light.md#the-lens) shows 72 x 50 but gathers less light |
| Low light | IMX585 mono: clean at a quarter moon, grainy in clear starlight | [Worked out](low-light.md#what-to-expect-at-night), with [noise reduction in simulation](picture-path.md#by-starlight); to be measured in stage 1 |
| Glass-to-glass latency under 20 ms | Under 5 ms low light, 8-10 ms thermal | The FPGA's part, less than 0.4 ms, is [simulated](picture-path.md); the rest is an estimate |
| Head-unit mass under 450 g | 440 g as modelled, *about 442 g* with glue and solder | Estimate, from [the modelled parts](mechanical.md#mass-budget-head-unit) |
| Battery life 8 h or more | 6.9-10.0 h on four 21700 cells in a warm room, 5.7 h at -40 °C, infrared light off | Estimate |
| 20 m of water for 2 hours, -40 to 49 °C | Every part holds 2.6 times the water's load or more; the screens below -20 °C are open | [Simulated](toughness.md), nothing tested |
| Aiming through a rifle's red dot sight | Lines up at every usual mount height | [Calculated](aiming.md) |
| Parts cost | $17-21k programme with ready-made pancake lenses; a custom pair adds *$10-18k* | [Estimate](cost.md), from checked prices and a rule of thumb |

{: .guess }
Every figure on this site is a design estimate until a measurement replaces it. In the study, **[V]** marks a
figure checked against a vendor page and **[E]** marks an engineering estimate.

## Where to go next

- [Architecture study](01-architecture-study.md): candidates, trade-offs and reasoning (revision H)
- [Requirements](requirements.md): numbered, testable, and [where each of them stands](proof.md)
- Subsystems: [Thermal](thermal.md), [Low light](low-light.md), [Display and optics](display-optics.md),
  [Processing and latency](processing.md) with the [picture path in simulation](picture-path.md), [Calibration](calibration.md), [Buttons and firmware](firmware.md), [Electronics and boards](boards.md), [Power](power.md),
  [Mechanical](mechanical.md) with [exploded views and films](inside.md)
- [The bench](bench.md): the first prototype on a table, every plug and wire of it
- [An evening outside](evening.md) with the first camera: is the night picture good enough, and through which lens?
- [Toughness](toughness.md): water, cold, heat, fog, ice, sparks, falls, and what still falls short
- [Aiming with a gun](aiming.md)
- [Printed goggle to try on](try-on.md), before any metal is cut
- [Against the AN/PVS-31A](pvs-31a.md), point by point
- [The goggle in 3D](viewer/index.html), to turn, take apart and cut open
- [The whole project in one PDF](https://github.com/aqsnyder/fusion_nods/releases/download/master-document/fusion-nods.pdf), rebuilt after every change
- [Cost](cost.md), [Part forecast](part-forecast.md) and [Export control](export-control.md)
- [Open questions](open-questions.md), [Decisions](decisions.md), [Roadmap](roadmap.md)

## Status

Layout chosen on 2026-12-22 (D-29), cameras moved to eye height on 2026-12-23 (D-59), and modelled as real parts. All ten boards are drawn and routed, those of the goggle fitted to the
model. The FPGA's [picture path](picture-path.md) and the microcontroller's [firmware](firmware.md) are written and simulated, and so is the [calibration](calibration.md) that lines up both eyes and the heat. Nothing is built, ordered or measured. The [Roadmap](roadmap.md) lists the next tasks, and `CLAUDE.md` at the root of the
repository is the handoff for a working session.

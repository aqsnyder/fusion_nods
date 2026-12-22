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
a digital low-light sensor in place of the tube. Each eye gets a Sony IMX585 mono sensor behind a 12 mm lens, a
Sony ECX335S micro-OLED and an eyepiece, set up for exactly 1.00x magnification over a 40 x 31 degree field. One
Teledyne FLIR Boson+ 640 thermal core sits on the centreline and is warped into both eyes as an overlay. An
Efinix Ti180 FPGA carries every pixel from sensor to panel without a frame buffer in the low-light path, which
is what keeps the delay under 5 ms. A small microcontroller handles the controls, calibration and battery. The
battery rides on the back of the helmet as a counterweight.

## Two stages

| Stage | What it is | What it is for |
|---|---|---|
| 1. Monocular bench prototype | One eye of the final design on the Ti180 development kit, with a used Boson 320 standing in for the Boson+ on the same connector | Proves genlock, latency, panel bring-up, night performance, the Boson interface and the calibration method before the $5,580 core is bought |
| 2. Final binocular unit | Custom boards A to F, Boson+ 640, two eyes, custom eyepieces, bridge with interpupillary adjustment | The goggle |

## Targets and where they stand

| Target | Design figure | Status |
|---|---|---|
| Thermal 640x512 at 60 Hz | Boson+ 640, 50 degree lens | Chosen, not ordered |
| Low light | IMX585 mono, clean to about quarter moon, grainy in clear starlight | Estimate, to be measured in stage 1 |
| Glass-to-glass latency under 20 ms | Under 5 ms low light, 7-8 ms thermal | Estimate, to be measured |
| Head-unit mass | 560-590 g | Estimate, from [the modelled parts](mechanical.md) |
| Battery life 4 h or more | About 6 h on two 21700 cells | Estimate |
| Parts cost | $10.5-13k programme | Estimate from checked prices |

{: .guess }
Every figure on this site is a design estimate until a measurement replaces it. In the study, **[V]** marks a
figure checked against a vendor page and **[E]** marks an engineering estimate.

## Where to go next

- [Architecture study](01-architecture-study.md): candidates, trade-offs and reasoning (revision D)
- [Requirements](requirements.md): numbered, testable
- Subsystems: [Thermal](thermal.md), [Low light](low-light.md), [Display and optics](display-optics.md),
  [Processing and latency](processing.md), [Electronics and boards](boards.md), [Power](power.md),
  [Mechanical](mechanical.md)
- [Cost](cost.md) and [Export control](export-control.md)
- [Open questions](open-questions.md), [Decisions](decisions.md), [Roadmap](roadmap.md)

## Status

Front-end study finished, configuration chosen. Nothing is built, ordered or measured. Board C (thermal adapter)
and board E (battery pack) are drawn and laid out in KiCad, in review. The [Roadmap](roadmap.md) lists the next
tasks, and `CLAUDE.md` at the root of the repository is the handoff for a working session.

# CLAUDE.md: handoff for working sessions

This repository is a **head-mounted thermal + digital low-light fusion goggle**, built from commercial parts for
Aaron's personal use. The final unit is binocular (one FLIR Boson+ 640 fused into both eyes; two Sony IMX585 mono
cameras level with the eyes, in front of the screens; per eye a 1.03" micro-OLED behind a pancake lens; one Efinix Ti180 FPGA). A monocular bench
prototype on the Ti180 development kit, with a used Boson 320 as the thermal stand-in, comes first. Right now the
repository holds **documents, the scripts behind the Onshape model, the KiCad boards, all as revision 0.1, and the code of the FPGA and the
microcontroller, both run in simulation only**. Nothing has been built.
Read this file, then the docs below, before changing anything.

## Who and why

- Owner: Aaron (GitHub `aqsnyder`). Experienced hardware engineer: KiCad, board bring-up, contract fabs.
  Engineering depth is welcome; don't explain basics.
- Goal: the most capable system (D-1). Cost is secondary to performance, but the $5,847 thermal core has no
  spare, so nothing touches it until it is proven on cheaper hardware.
- The repository is **public**.

## Export control

A 30/60 Hz thermal core and the finished goggle are controlled under the EAR (ECCN 6A003.b.4). Keep the notice
on the README and `docs/export-control.md` intact. Do not commit vendor documents that came with an export or
non-disclosure restriction; link to the vendor instead.

## Read first

| File | What it gives you |
|---|---|
| `docs/01-architecture-study.md` | The study (revision H): candidates, trade-offs, budgets, sources. Other documents cite its section numbers, so don't renumber sections. |
| `docs/requirements.md` | Numbered requirements (SYS-, LAT-, THM-, LL-, DSP-, REG-, PWR-, MEC-, ENV-, AIM-, EXP-). Cite IDs in commits, schematics and tests. |
| `docs/proof.md` | Where each requirement stands: what speaks for it, what is still to be shown. A new finding, study or measurement changes its row; then `python3 master-doc/build.py --states` |
| `docs/decisions.md` | D-1 onward. Confirmed means Aaron said so. Don't silently contradict one; add a superseding entry. |
| `docs/open-questions.md` | Q-1 onward. If a task depends on one, ask Aaron or make the most reversible choice and note it. |
| `docs/roadmap.md` | Phased tasks with done-when lines. **Start here for what to do next.** |
| `docs/thermal.md`, `low-light.md`, `display-optics.md`, `processing.md`, `power.md`, `mechanical.md` | One working page per subsystem: chosen parts, interfaces, bring-up checklists. |
| `docs/toughness.md`, `aiming.md`, `pvs-31a.md`, `part-forecast.md` | What Aaron asked for on 2026-12-22 and 23: any climate and the highest MIL level, a red dot on a rifle, no worse than an AN/PVS-31A, no discontinued parts. A change to a part, a seal or a board has to keep to them. |
| `docs/try-on.md`, `mechanical/try-on/README.md` | A printed goggle to try on before any metal is cut, and what to find out with it. Its files are made from the model |
| `docs/picture-path.md`, `gateware/README.md` | What the FPGA's code does, what came out of its simulation, and how to run it. A change to the lens, a camera's or a screen's timing has to keep to its limits. |
| `docs/calibration.md`, `calibration/README.md` | How an eyepiece's lenses are centred and a finished goggle is measured, both by photographs through the eyepieces, and what came out of the trials. A change to where the lenses sit, to a screen or an eyepiece concerns it. After one to the lens cell or its thread run `mechanical/optics/turn.py` |
| `docs/firmware.md`, `firmware/README.md` | What the buttons and the microcontroller do, how that was simulated, and how to run it. A change to a pin, a supply's order or a register concerns it |
| `docs/boards.md`, `hw/README.md` | The boards, their folder names, and how `hw/` is set up. |
| `docs/bench.md`, `gateware/boards/` | The first prototype on a table: what plugs in where, every wire, the first start. A change to a pin of board A, C or D, of the kit or of the update adapter concerns it: `python3 gateware/boards/pins.py` compares them |
| `docs/evening.md`, `gateware/preview/README.md` | The night test with the first camera, and the program on the Raspberry Pi that is worked from a phone. After a change to it run `gateware/preview/outside_trial.py`, after one to `preview.py` its `--trial` too |
| `bom/` | What things cost and, later, what was paid. |

## Conventions

- **Estimates are marked.** In the study, `[V]` is a figure checked on a vendor page and `[E]` an engineering
  estimate. On the other pages, estimates sit under a `{: .guess }` callout or in *italics*. When a measurement
  or a quote replaces one, change the number, give the source and date, and close the open question.
- **The study is the record of reasoning; the subsystem pages are the working state.** New findings go on the
  subsystem page and, when they change a conclusion, into a new study revision.
- **Decisions and questions keep their IDs.** Strike or supersede, never renumber.
- Docs are Jekyll + just-the-docs, meant for GitHub Pages from `/docs` on `main`. Every page needs front matter
  with `title` and `nav_order`. Link between pages with relative `.md` links, and to files outside `docs/` with
  full GitHub URLs. Diagrams are Mermaid code blocks or SVG files in `docs/assets/img/`.
- After editing `bom/parts.csv`, run `python3 bom/bom_cost.py` and paste the table into `docs/cost.md`.
- Never put Aaron's personal email address or vendor correspondence in the repository.
- Work on a branch and open a pull request against `main`.

## The master document

[`master-doc/`](master-doc/README.md) makes one PDF about the whole project, for people without GitHub. Aaron, 2026-12-22: "make it in
such a way that it always stays in sync with the repo". Its tables, pictures and study results come from the repository by themselves;
its text does not. So after **any** change here, before the pull request:

```bash
python3 master-doc/build.py --check       # names what is missing and which chapters are behind; the workflow fails on the same
python3 master-doc/build.py --changed     # what changed in their sources
```

Correct those chapters, then `--read` them. A new subsystem, board, study or film needs its place in a chapter. After a change to the
model or a board, the 3D file, the exploded views and the board's picture come first: `mechanical/ONSHAPE.md`, "One 3D file of
everything", and `python3 hw/tools/boardphotos.py <board>`. Where only values or part numbers of a board changed, both take `--values` and are done in a second; so does `export.py` after a change of `bom/goggle-parts.csv`. After new tracks alone `export.py --copper` does without Onshape.

## Layout

| Path | What goes there |
|---|---|
| `docs/` | Documentation site, <https://aqsnyder.github.io/fusion_nods/>, with the 3D viewer in `docs/viewer/` |
| `master-doc/` | The master document: its text, and the scripts that build and check it |
| `bom/` | Programme parts and cost |
| `hw/` | KiCad 10 boards, one folder each (`main-board`, `sensor-board`, `thermal-flex`, `display-board`, `battery-board`, `ui-board`, `camera-flex`, `led-boards`, and for the bench `thermal-adapter` and `screen-adapter`), and `hw/lib/`. `battery-board/gauge/` holds the settings of the battery's gauge: after a change to them, or to a resistor they go by, run its `gauge.py` and `trial.py` |
| `order/` | Parts and bare boards for one goggle, from every board's schematic, with each part's state, stock and temperature range. A new part number needs an entry in `catalog.json` and `climate.csv` |
| `gateware/` | RTL for the Ti180, its simulation and the count of what it takes. After a change run `sim/run.py` and `synth/count.py`, then `check.py`. The small first design, `rtl/first`, is simulated with the firmware instead. The Efinity project is still missing; the pins and clocks for it are lists in `boards/`. `preview/` takes a real camera's raw pictures and shows what the goggle would make of them |
| `firmware/` | The microcontroller's program and its loader in C, the update adapter's program and `tools/update.py` in Python, with a simulated goggle and a simulated chip. After a change here or in `gateware/regs`, `gateware/model` and `gateware/rtl/first` run `sim/run.py`, then `check.py`. The loader stays in a goggle for good, so a change to `loader/`, or to what it shares, only reaches new boards. Commands from data sheets that may not be published go into `firmware/private/`, which git ignores |
| `calibration/` | The program that measures a goggle by photographs, and its trial on made-up ones. After a change here, in `gateware/model`, `gateware/sim/scene.py` or `firmware/tools/calibration.py` run `sim.py`, six minutes, and `centre.py --trial`, and correct the numbers on the page |
| `mechanical/` | Exports from Onshape and the MCAD to ECAD interface files. The model is generated from scripts: read `mechanical/ONSHAPE.md` before changing it, and try a change with `onshape/local.py` first, which builds the model without a call to Onshape. `strength/`, `heat/` and `aiming/` calculate on it: run them again after a change to a metal part, to what gives off heat, or to where the cameras stand, `strength/fall.py` after one to a board's outline, screws, layers or larger parts, `strength/pads.py` after one to a soft pad, to what it presses on, or to its room, `strength/squeeze.py`, `strength/water.py` and `strength/damp.py` after one to a seal, its groove or what cuts into the wall beside it, `strength/reach.py` after one to a screw or its hole, `strength/rings.py` after one to a threaded ring, nut or cap, `strength/cutters.py` after one to the shape of a metal part, `strength/keys.py` after one to a button's key, its plate or its switch, `strength/boots.py` after one to a key, a cable boot, what presses on their rims or how the pods fold down, `strength/jets.py` after one to the outer shape, a window or a seal, `strength/slide.py` after one to the pins that the eyepieces slide on, their holes or the drag screw, `strength/sand.py` after one to the eyecup, to the focus thread, or to what moves outside the seals, `strength/tight.py` and `strength/bend.py` after one to a screw that carries something, to the pod carrier, to a pod's lugs, to the mount bridge or to the ridge behind its foot, `strength/case.py` after one to the outer shape or the weight of goggle or pack, `strength/dent.py` after one to the walls round the main board's bay, to their corners or to the bottom cover, `heat/cell.py` after one to the battery pack, `heat/cold.py` after one to its cells, to what the goggle takes or to the voltage at which it goes dark, `heat/fog.py` after one to the eyecups, to the glass before the eyes or to what the goggle takes, `optics/check.py`, `tolerance.py`, `ring.py`, `ghosts.py`, `turn.py`, `sun.py` and `drawings.py` after one to the eyepiece's lenses, and then the gateware's model, which draws through them, `optics/near.py` after one to the near lens, and `radio/radio.py` after one to the pins that the eyepieces hang on, their holes, the pod carrier, the pods, the screens' cables or the way of the battery cable, and then `radio/spark.py`, that one also after a change to what stands behind a cover or to the coats. `try-on/` makes the printed goggle from it: run it again after any change to a part that shows. `camera-stand/` stands for itself: printed parts for the first camera |

## ECAD tools (KiCad sessions)

Use Aaron's own KiCad 10 tools for every board. Each repository's README is the manual; don't reinvent what
they do.

| Tool | Use it for |
|---|---|
| [kicad-project-template](https://github.com/aqsnyder/kicad-project-template) | `init-repo` once, then `new-board hw/<board>` per board. Gives the title block, front pages, fab profiles and checks, net classes and the `hardware` CI workflow. Don't edit the files it copies into `hw/`. |
| [kicad-part-importer](https://github.com/aqsnyder/kicad-part-importer) | Every non-stock part, with a 3D model, into `hw/lib`; `--check-3d` and `--verify-3d` after every change to the library. The makers' files may not be committed here: compare them with our footprints by `hw/vendorcheck.py` and note the result in `hw/lib/CHECKED.md`. |
| [kicad-physics](https://github.com/aqsnyder/kicad-physics) (was kicad-loop-inductance) | Hot loops, rail drops, heat, return paths and impedance, from `hw/<board>/<board>.physics.toml`. Run `all` on the finished board and commit `<board>.physics/` with it. The screen's two supplies and the FPGA core rail matter most. |
| [kicad-spice](https://github.com/aqsnyder/kicad-spice) | Supplies, switches, sequencing and analogue circuits, from `hw/<board>/<board>.spice.toml`. Commit `<board>.spice/`, but not the makers' model files. |
| [kicad-assembly-kit](https://github.com/aqsnyder/kicad-assembly-kit) | Assembly drawings and pick list of every board (`assembly.json`, `assembly/`, both committed), and one order sheet for the whole goggle in [`order/`](order/): run it again after a change to a schematic. |
| [kicad-review](https://github.com/aqsnyder/kicad-review) | One page per board with sheets, copper, 3D, the other tools' records and our notes for a reviewer (`<board>.review.toml`, committed; the page isn't). After a change on a board correct its notes, then `kicad-review check`. |
| [kicad-fab-package](https://github.com/aqsnyder/kicad-fab-package) | The fab package at a git tag (`hw-v*`). Before that, a trial run of `kicad-macrofab-bom` and `kicad-fab-export` on the commit must pass every check. |

**Every board goes through all of them** (Aaron, 2026-12-22). `python3 hw/toolcheck.py` says what is missing, failing
or older than the board. After new copper on board A, B, D or the camera flex run `python3 hw/tools/lanes.py` too: it adds up the
lanes of cameras and screens over all boards. Record the results in a table in the board's README. The versions are pinned in
`hw/requirements-tools.txt` and `hw/requirements-spice.txt`. Layers and copper weights come from `hw/tools/stackups.py`, never
from KiCad's Board Setup (D-116). Where a fab's frame may hold a board stands in `hw/tools/tabs.py`; toolcheck says when a part or
an outline has come in its way. What screws and posts touch stands in `hw/tools/screws.py` (D-118).
Labels large enough for the fab, and no open via hole in a soldered pad: `hw/tools/labels.py`, `holes.py`; toolcheck asks all three. How to run
KiCad and the tools in a cloud session: `hw/README.md`.

Mechanics are in Onshape (link in `mechanical/README.md`). Board outlines and connector positions come from
there through `mechanical/ecad/`, and each board's STEP goes back for a fit check.

## Things to check with Aaron before doing

- Anything that costs money: ordering boards or parts.
- Anything sent to a vendor or distributor.
- Choosing between options an open question lists, when the choice is hard to reverse (connector families,
  stack-ups, the MCU).
- Changing a Confirmed decision.
- Connecting anything new to a Boson+ or a micro-OLED screen.

# Hardware (KiCad 10)

One KiCad project per board, laid out by
[kicad-project-template](https://github.com/aqsnyder/kicad-project-template). `init-repo` (library prefix `fn_`)
and `new-board hw/thermal-adapter` were run on 2026-12-15; later boards only need `new-board`.

## Boards

| Board | Folder | Qty per unit | State |
|---|---|---|---|
| A. Main (Ti180, LPDDR4, MCU, IMU, regulators) | `hw/main-board/` | 1 | Revision 0.1 drawn and laid out, in review. [Notes](main-board/README.md) |
| B. Low-light sensor (IMX585) | `hw/sensor-board/` | 2 | Revision 0.1 drawn and laid out, in review. [Notes](sensor-board/README.md). Purchased module first |
| C. Thermal adapter for the bench (Boson 80-pin) | `hw/thermal-adapter/` | 1 | Revision 0.1 drawn and laid out, in review. [Notes](thermal-adapter/README.md) |
| C. Thermal flex for the goggle | `hw/thermal-flex/` | 1 | Revision 0.1 drawn and laid out, in review. [Notes](thermal-flex/README.md) |
| D. Display (1.03" screen, its supplies, sequencing) | `hw/display-board/` | 2 | Revision 0.1 drawn and laid out, in review. [Notes](display-board/README.md) |
| E. Battery pack (2S protection, gauge, USB-C charge) | `hw/battery-board/` | 1 | Revision 0.1 drawn and laid out, in review. [Notes](battery-board/README.md) |
| F. UI (buttons, illuminator driver) | `hw/ui-board/` | 1 | Revision 0.1 drawn and routed, in review. [Notes](ui-board/README.md) |
| Camera flex | `hw/camera-flex/` | 2 | Revision 0.1 drawn and laid out, in review. [Notes](camera-flex/README.md) |
| LED boards, aluminium core | `hw/led-boards/` | 3 | Revision 0.1 drawn and laid out, in review. [Notes](led-boards/README.md) |
| Screen adapter for the bench: the development kit to the screen's cable | `hw/screen-adapter/` | 0 | Revision 0.1 drawn and laid out, in review. [Notes](screen-adapter/README.md) |

Contents, stack-ups and what joins the boards: [docs/boards.md](../docs/boards.md). The folder name becomes the
KiCad project name and the prefix of every fab output, so keep to the names above.

## Layout

```text
kicad-fab.toml                     kicad-fab-package settings (repository root)
.github/workflows/hardware.yml     library check, ERC, DRC, fab check on every push; fab packages on hw-v* tags
hw/
  requirements-tools.txt           the KiCad tools, pinned to a release or a commit
  requirements-spice.txt           kicad-spice, installed after them (the file says why)
  toolcheck.py, toolcheck.toml     which board still needs which tool, and why a board may skip one
  vendorcheck.py                   compares our footprints and symbols with a maker's downloaded files
  drawing-sheet.kicad_wks          the repository's drawing sheet
  fab.py, fabs/                    fab profiles and the script that switches and checks them
  theme.py, themes/                KiCad colour themes
  tools/                           front-page and title-block scripts from the template, and nine of our own:
    boardphotos.py                 a picture of every board, for the documentation
    onlyvalues.py                  has more than values and part numbers, or more than copper, changed on a board? For --values of boardphotos.py and export.py, and
                                   its --copper
    standins.py                    our own 3D models of parts whose maker's model may not be passed on
    partfields.py                  copies part numbers from the schematic onto a finished board, after a swap that fits the same pads
    padheat.py                     a board's heat with soft pads against metal, from <board>.pads.toml: kicad-physics can't describe them.
                                   It holds each part's warmth against order/climate.csv too
    membus.py                      whether a fast parallel bus works as routed, from <board>.membus.toml: the memory of the main board
    lanes.py                       whether the lanes of cameras and screens arrive together with their clocks, over all boards and cables on the way
    stackups.py                    the layers of every board, as a fab lists them
    tabs.py                        where a fab may hold each board in a frame while its parts go on, and the line about it for the order sheet
    screws.py                      what the heads of the screws and the posts under them touch on each board: bare ground, or no copper at all
  lanes.toml, lanes.json           those ways, and the record. Run it again after new copper on board A, B, D or the camera flex: a minute
  lib/                             part library (kicad-part-importer), reached as ${KIPRJMOD}/../lib
    CHECKED.md                     what each of our own footprints was checked against
  <board>/                         one KiCad project per board
    <board>.physics.toml           loops, rails, heat, lines and their limits for kicad-physics
    <board>.physics/               its records, made from the committed board
    <board>.pads.toml, .pads/      the board in the goggle or the pack on the hottest day, with its soft pads, for padheat.py, and its record
    <board>.membus.toml, .membus/  the memory bus for membus.py, where a board has one, and its record
    <board>.spice.toml, .spice/    circuits and limits for kicad-spice, and its records
    assembly.json, assembly/       notes for kicad-assembly, and its drawings and pick list
    fab-rules.toml                 order settings, consigned parts and remarks for the fab package
    mfg/v<revision>/               released fab package for that revision
```

## How it was set up, and adding a board

```bash
git clone https://github.com/aqsnyder/kicad-project-template ~/src/kicad-project-template
pip install -r ~/src/kicad-project-template/repo-files/requirements-tools.txt
python3 ~/src/kicad-project-template/scripts/kicad_template.py init-repo . --prefix fn_
python3 ~/src/kicad-project-template/scripts/kicad_template.py new-board hw/thermal-adapter \
    --title "Thermal adapter" --project "Fusion NODs" --company "Aaron Snyder" --revision 0.1
```

For another board, run only the `new-board` line with its folder and title. The library prefix is `fn_`
(`fn_connectors`, `fn_power_management`, ...); it is awkward to change once parts use it. The template's README is the manual for
everything in this folder.

## Every board goes through every tool

```bash
pip install -r hw/requirements-tools.txt && pip install --no-deps -r hw/requirements-spice.txt
kicad-physics fasthenry                                                        # builds the loop solver, once
sudo apt install ngspice                                                       # kicad-spice's simulator. battery-board needs 44 or newer, 42 stops in its short circuit

B=hw/<board>/<board>
kicad-part-importer --library hw/lib --check-3d --verify-3d                    # every footprint's 3D model loads
python3 hw/vendorcheck.py ~/Downloads/<part>.zip                               # our footprint against the maker's
kicad-spice run   $B.kicad_sch                                                 # writes $B.spice/
kicad-physics all $B.kicad_pcb                                                 # writes $B.physics/
kicad-assembly    hw/<board>                                                   # writes hw/<board>/assembly/
kicad-order-sheet                                                              # writes order/: parts for the whole goggle
git commit ...                                                                 # the next two read the commit
kicad-macrofab-bom HEAD --project-dir hw/<board> --out ../fab/<board>/bom
kicad-fab-export   HEAD --project-dir hw/<board> --out ../fab/<board>          # a trial: every check passes, not committed
python3 hw/tools/lanes.py                                                      # if a camera's or a screen's lanes cross the board: hw/lanes.json
python3 hw/toolcheck.py                                                        # what is missing or older than its board
python3 hw/tools/boardphotos.py <board>                                        # its picture in docs/assets/img/boards/; --values when only values or part numbers changed
```

Then the board goes into the 3D file of the whole goggle and into the master document: [CLAUDE.md](../CLAUDE.md#the-master-document).

**When a tool has a new version,** move its pin in `requirements-tools.txt` or `requirements-spice.txt`, copy the template's scripts by its `update-repo`, and run every board through all of it again. `kicad-physics` and
`kicad-spice` say themselves what has moved since the last record. If nothing has, the old records stay: `toolcheck.py` goes by the board and not by the tool. Last done on 2026-12-24, when the tools learnt KiCad 9 and 11: nothing
moved on any of the ten boards.

Records are committed together with the board that they were made from, without `report.html`. A maker's simulation
model is not ours to pass on: keep it out of the repository, and the decks that contain it too. The board's README
has a table with the result of each tool. What a passing package needs, learnt on the first boards:

- Layers, copper weights and thickness come from [`tools/stackups.py`](tools/stackups.py), the list of what JLCPCB and PCBWay really build (D-116); `gen/layout.py` writes them into the board. Never set them in KiCad's Board Setup.
- The order sheet takes the layers from the board and the rest from `[spec]` in `fab-rules.toml`: the stack-up's name, the copper inside, which nets want which impedance, and which test. Without the row `impedance` it says "Impedance control: None".
- An assembly line takes boards from 70 x 70 mm only, so ours get a frame. Where it may hold them stands in [`tools/tabs.py`](tools/tabs.py); its line for each board goes into `[notes] fab` of `fab-rules.toml`.
- KiCad's check of copper against the board's edge passes over pads of the kind "edge connector", and the pads round a screw hole are of that kind. Boards B, D and F look at them by a rule of their own in `.kicad_dru`.
- To KiCad a screw has no width: whether its head meets the pad under it, or rests on the solder mask round it, is for [`tools/screws.py`](tools/screws.py) (D-118). A hole of another size, a wider head or a new post needs its list `BOARDS`.
- A place that stays empty has no solder paste (`fn_passives:R_0402_1005Metric_NoPaste`).
- Wire pads, test points and jumpers that are in the schematic must not be excluded from the position files.
- Finish, solder mask and silkscreen colours are set in Board Setup or in `fab-rules.toml`.
- Our own footprint has its origin in the middle of its pads. The package compares positions on such parts only.
- Our own footprint has its name, `${REFERENCE}`, on `F.Fab`: from there the package's own assembly drawing takes it. With `kicad-fab-package[toml,pdf]` the trial looks for every name on that drawing, and since 2026-12-25 it finds
  them all on all ten boards. CI installs it without `pdf`, which only gives a warning. KiCad's test points, jumpers and wire pads have no such text: `gen/layout.py` puts their own name there.
- Values are hidden on `F.Fab`. KiCad writes them larger than most of our parts are, and they cover the names.

**Left for the model's next version:** on `sensor-board` the stand-in for the image sensor is 2.0 mm high where the real one has 2.62 (`gen/mklib.py`, `tools/standins.py`). The camera's metal cell has to make room for it at the
same time ([`mechanical/ONSHAPE.md`](../mechanical/ONSHAPE.md), "Left for the next version").

Two more things that the tools do not say by themselves:

- Some connectors want no other copper under their contacts. KiCad's footprints leave that out: read the maker's drawing
  ([`lib/CHECKED.md`](lib/CHECKED.md)).
- TI's PSpice models run in kicad-spice after one change: `^` between two conditions means "exclusive or" there and a power
  in ngspice. Write `!=` ([example](thermal-adapter/spice-models/models.toml)).

**KiCad in a container** (a cloud session, CI): the image `kicad/kicad:10.0-full` has KiCad and its 3D models. For
the tools, `KICAD_CLI` and `KICAD10_PYTHON` name two small scripts that run `kicad-cli` and `python3` in it with the
repository mounted at the same path. `kicad-fab-export` also wants git beside KiCad, so run it inside the container,
as the `hardware` workflow does. `hw/thermal-adapter/gen/README.md` has the commands.

## Rules

- Do not edit the files `init-repo` copies into `hw/` (`hw/template-files.json` lists them). Change the template and
  run `update-repo`.
- Every non-stock part is in `hw/lib` with a 3D model, and in `hw/lib/CHECKED.md` with what it was checked against.
- Every buck and boost has its hot loop in the board's `.physics.toml`.
- Outline, holes and connector positions come from Onshape through [`mechanical/ecad/`](../mechanical/ecad/).
- Measure rails and sequencing with the load absent before a Boson+ or a screen is connected.

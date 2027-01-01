# How this board is generated

Edit the scripts, not the KiCad files: the next run overwrites them. The helpers are board F's and board C's
(`hw/ui-board/gen`, `hw/thermal-adapter/gen`; [board C's notes](../../thermal-adapter/gen/README.md) say how to set up
KiCad).

| Script | Writes |
|---|---|
| `design.py` | Nothing. It holds the screen's pin list and the pod cable's; run it to print the cable |
| `mklib.py` | In `hw/lib`: the symbols of the screen and of two chips, the footprints of the pod connector and of the switch U10 from their makers' drawings, and five stand-in 3D models |
| `gen_sch.py` | The four sheets, the root sheet's symbols and `frontpages.json` |
| `layout.py build WORK` | `display-board.kicad_pcb`: outline, placement, DSI pairs, converter copper; and `WORK/route.in` |
| `route.cpp` | A maze router for the supplies and the logic: reads `route.in`, writes `route.out` |
| `add_track.py` | The router's input for one more track of a net it has already joined |
| `routes.txt` | The routes of this revision |
| `layout.py finish WORK` | Adds the routes, takes out what they made needless, fills the zones |

```bash
python3 hw/display-board/gen/mklib.py
python3 hw/display-board/gen/gen_sch.py
python3 hw/tools/frontpages.py hw/display-board
python3 hw/display-board/gen/layout.py build /tmp/work
cp hw/display-board/gen/routes.txt /tmp/work/route.out            # the routes of revision 0.1
python3 hw/display-board/gen/layout.py finish /tmp/work
python3 hw/tools/frontpages.py hw/display-board                   # the cover's board views
kicad-physics all hw/display-board/display-board.kicad_pcb
```

`routes.txt` is the router's result and one more track of `+1V8`. The router joins a net once, as a tree, and so would feed J2 the long
way round, with *30 mV* lost. The second way, from a via under L2 to contact 56, brings that to *15 mV*. As long as no part or
hand-drawn track moves, it fits. After such a move, route again:

```bash
g++ -O3 -march=native -o /tmp/work/route hw/display-board/gen/route.cpp
/tmp/work/route 15 1.4 50 < /tmp/work/route.in > /tmp/work/route.out     # some minutes, must end with "0 open, 0 clashes"
```

Then the second way of `+1V8`:

```bash
python3 hw/display-board/gen/add_track.py /tmp/work +1V8 0.2 3.0,-3.675 12.45,5.45 > /tmp/work/extra.in
/tmp/work/route < /tmp/work/extra.in >> /tmp/work/route.out
```

The router's result depends on its three settings (grudge, growth, ceiling). After a change that leaves clashes, try
others, several at once; every tenth round it names the nets that still touch. Once nothing touches, it looks four times for a shorter
way for each net. Together with a rule that keeps two holes of one net apart, that leaves 785 pieces of track and 140 vias here, before the second way.

No via stands in a pad or beside one, where its hole would draw the solder in: `no_via_in_pads` keeps the router's away, and
[`tools/holes.py`](../../tools/holes.py) looks at every one. On L3 the 5 V has to get from the right half of the board to the left by a
way 0.6 mm wide. What must not cross it stands at the end of `write_route_input`; the rule check would find the net open.

`finish` also tidies up. `one_hole` drops one of two holes of a net that stand closer than 0.28 mm, where the router changed layer twice,
and joins their tracks. `idle_vias` takes out hand-drawn vias that the routes left with copper on one layer only.

The DSI pairs are drawn by `dsi()` in `layout.py`. J2 carries the two halves of a pair in its two rows of contacts, so
one half drops through a via between the rows, the other through a via in front of them, and the pair then runs on the
back to J1. Contact k of J2 touches finger k of the tail: [JAE's sheet](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/567/FF08_Series.pdf)
numbers the tail from the right, seen on its contacts with the tip down, and so does the screen's maker.

At J1 the shell stands on pads on both sides of the contacts, which leaves room for only one half of each pair on a side.
So one half comes up through a via inside the connector, and the other passes under the contacts and comes up outside.
Pin 1 is at the right, seen from above with the cable leaving downwards.

The footprint of J1 is drawn from I-PEX's drawing 20682 (revision 20, sheet 5: 30 contacts, 13 shell pads). It was laid over
the feet of I-PEX's own 3D model: every foot stands inside its pad. Drawing and model are free on
[I-PEX's page](https://www.i-pex.com/product/cabline-ca-ii), but their terms do not let us copy them here.

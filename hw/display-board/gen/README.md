# How this board is generated

Edit the scripts, not the KiCad files: the next run overwrites them. The helpers are board F's and board C's
(`hw/ui-board/gen`, `hw/thermal-adapter/gen`; [board C's notes](../../thermal-adapter/gen/README.md) say how to set up
KiCad).

| Script | Writes |
|---|---|
| `design.py` | Nothing. It holds the screen's pin list and the pod cable's; run it to print the cable |
| `mklib.py` | The screen's symbol, the pod connector's footprint from I-PEX's drawing, and three stand-in 3D models, in `hw/lib` |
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

`routes.txt` is the router's result and one more track of `+1V8`. The router joins a net once, as a tree, and so fed J2 the long way
round, with 33 mV lost. The second way, from the via beside R30 to contact 56, brings that to 14 mV. As long as no part or hand-drawn track moves, it fits. After such a move, route again:

```bash
g++ -O3 -march=native -o /tmp/work/route hw/display-board/gen/route.cpp
/tmp/work/route 20 1.3 30 < /tmp/work/route.in > /tmp/work/route.out     # 4 minutes, must end with "0 open, 0 clashes"
```

For the second way of `+1V8`, then take out the router's own first via and start its track at the one beside R30, at 6.75, 2.85, because
the two holes would be too close:

```bash
python3 hw/display-board/gen/add_track.py /tmp/work +1V8 0.2 3.0,-3.675 7.0,3.04 > /tmp/work/extra.in
/tmp/work/route < /tmp/work/extra.in >> /tmp/work/route.out
```

The router's result depends on its three settings (grudge, growth, ceiling). After a change that leaves clashes, try
others, several at once.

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

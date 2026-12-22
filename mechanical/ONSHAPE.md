# The Onshape model

[Document](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/e1b48b349e0a2677c52fa95b)
(private to Aaron). Results and open guesses: [docs/mechanical.md](../docs/mechanical.md).

## Tabs

| Tab | What it is |
|---|---|
| Head unit layout | Part studio: both eye pods, thermal core, boards, bridge, mount shoe, as sized blocks with their masses |
| Battery pack layout | Part studio: two 21700 cells, board E and the case. Drawn about its own origin |
| Layout variables | Variable studio that drives the head unit: eye spacing, eye relief, eyepiece size, sensor option, stack-up |
| Layout part (feature) | Feature studio with the custom feature every block is made of |
| Part Studio 1, Assembly 1 | Aaron's, untouched |

Frame: the origin is midway between the pupils, +X is the wearer's left, +Z is up, and the goggle points along -Y so
that Onshape's Front view shows its front. In the feature and in the scripts, "forward" is the distance ahead of the
eyes.

## Trying a change

- **In Onshape:** edit a value in *Layout variables*. `ipd` moves the pods from 58 to 72 mm. `sionyx` set to 1 swaps in
  the XRB-1350S, its larger lenses and the raised thermal core.
- **From the repository:** edit the table in `onshape/layout.py`, then `check`, `push` and `verify`. A push writes the
  table over the variables and the layout features of the same name, so carry any change made in Onshape back to the table
  first. It touches no other tab.

```bash
python3 mechanical/onshape/layout.py check     # mass, balance, clearances, thermal view; no Onshape needed
python3 mechanical/onshape/layout.py push      # update Onshape
python3 mechanical/onshape/layout.py verify    # Onshape's own mass, balance and interference check
python3 mechanical/onshape/layout.py version "v0.2 layout" "what changed"
python3 mechanical/onshape/boards.py "v0.2 layout" <version id>    # mechanical/ecad/
python3 mechanical/onshape/drawing.py          # docs/assets/img/layout.svg
```

`docs/assets/img/layout-render.png` is Onshape's own shaded view of v0.1; retake it when the layout changes.

`push`, `verify` and `version` need Onshape access: a cloud session with Onshape connected adds the credentials.

## Version log

| Version | Id | Date | What changed |
|---|---|---|---|
| v0.1 layout | `e51699586bfd95eba478f5dd` | 2026-12-22 | First space layout. 528 g head unit with the IMX585, 667 g with the SiOnyx core; no unplanned clashes at 58, 64 and 72 mm |

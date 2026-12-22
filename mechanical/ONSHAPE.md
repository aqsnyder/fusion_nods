# The Onshape model

[Document](https://cad.onshape.com/documents/6920d4ee4a4d1613863cb3b9/w/4c32ca1ff58fd607b6e56618/e/46ec84ef49291b50b29a1805)
(private to Aaron). Results and open guesses: [docs/mechanical.md](../docs/mechanical.md).

## Tabs

| Tab | What it is |
|---|---|
| **Goggle** | The assembly: bridge at the eyes, thermal core, two eye pods on slider mates (29 to 36 mm each side), battery pack |
| Eye pod assembly, Bridge assembly, Thermal core assembly, Battery pack assembly | One subassembly per unit, its parts grouped |
| Eye pod, Bridge, Thermal core, Battery pack | Part studios with the real parts, one custom feature in each |
| Goggle parts (features) | Feature studio with those four features, from `onshape/goggle.fs` |
| Head unit layout | Part studio: both eye pods, thermal core, boards, bridge, mount shoe, as sized blocks with their masses |
| Battery pack layout | Part studio: two 21700 cells, board E and the case. Drawn about its own origin |
| Layout variables | Variable studio that drives the layout and the real parts: eye relief, eyepiece size, stack-up, wall, shoe, sensor option |
| Layout part (feature) | Feature studio with the custom feature every block is made of |
| Part Studio 1, Assembly 1 | Aaron's, untouched |

Frame: the origin is midway between the pupils, +X is the wearer's left, +Z is up, and the goggle points along -Y so
that Onshape's Front view shows its front. In the feature and in the scripts, "forward" is the distance ahead of the
eyes.

Part numbers: FN-1xx are parts to make, FN-2xx boards and what is on them, FN-3xx bought parts. Bought parts carry the maker
in *Vendor* and the maker's number in *Title 1*, and their density is set to give the catalogue mass.

## Trying a change

- **Eye spacing:** drag a pod in *Goggle*, or run `model.py pose 58`.
- **A size:** edit the value in *Layout variables*, and the parts follow. The real parts are drawn for the IMX585 only; leave
  `sionyx` at 0 for them.
- **To keep it:** put the change into the table in `onshape/layout.py` or the part in `onshape/goggle.fs`, then run the steps
  below. A push writes the repository's version over the variables and features of the same name. It touches no other tab.

```bash
cd mechanical/onshape                          # needs manifold3d and numpy for clash and section
python3 layout.py check                        # mass, balance, clearances of the block layout; no Onshape needed
python3 layout.py push                         # variables and block layout
python3 model.py push                          # the four part studios
python3 model.py assemble                      # subassemblies, mates, eye spacing back to 64 mm
python3 model.py clash                         # solid overlaps inside each unit and at 58, 64 and 72 mm
python3 model.py mass                          # parts and masses
python3 layout.py version "v0.3 parts" "what changed"
python3 boards.py "v0.3 parts" <version id>    # mechanical/ecad/
python3 section.py                             # docs/assets/img/section.svg
python3 drawing.py                             # docs/assets/img/layout.svg
```

`docs/assets/img/goggle-render.png` is made from Onshape's own shaded views; retake it when the shape changes. Everything but
`check` and `drawing.py` needs Onshape access: a cloud session with Onshape connected adds the credentials.

## Version log

| Version | Id | Date | What changed |
|---|---|---|---|
| v0.1 layout | `e51699586bfd95eba478f5dd` | 2026-12-22 | First space layout. 528 g head unit with the IMX585, 667 g with the SiOnyx core; no unplanned clashes at 58, 64 and 72 mm |
| v0.2 parts | `3d3000f34c1fc065996c4b39` | 2026-12-22 | Eye pod, bridge, thermal core housing and battery pack as real parts, with the *Goggle* assembly |
| v0.2.1 parts | `0529d858ca836542afe7ceb6` | 2026-12-22 | Board A gains two ears for the pod flex connectors. 535 g head unit, no overlaps |

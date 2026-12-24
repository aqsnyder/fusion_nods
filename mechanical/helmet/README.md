# The goggle on a helmet

A head, the helmet and its mount in 3D, to see where the goggle may be and whether it fits there: `docs/viewer/helmet.glb`. They
are for looking at and for checking the room around the goggle. Nothing here is made. Results:
[docs/mechanical.md](../../docs/mechanical.md#on-the-helmet), decision D-56.

```bash
python3 mechanical/helmet/helmet.py head.stl     # write docs/viewer/helmet.glb: about half a minute
python3 mechanical/helmet/helmet.py --check      # goggle against helmet, mount and head, worn and on its way up, and what the cameras see
python3 mechanical/onshape/worn.py               # the same three in Onshape, with the goggle hanging on the mount
```

`helmet.py` needs `numpy` and `manifold3d`, and `fast-simplification` to write the file. `head.stl` is *Medium* of
[3DPX-015142](https://3d.nih.gov/entries/3DPX-015142), downloaded by hand. The order after a change to the goggle: `model.py push`,
`model.py assemble`, `export.py`, `helmet.py head.stl`, because mount and cable follow the goggle, `helmet.py --check`, `worn.py`.

| File | What it holds |
|---|---|
| `helmet.py` | Shell, brim, rails, pads, front plate, where the mount stands, the battery cable's way, and the checks |
| `mount.py` | The Wilcox G24 as simple solids |

## What it is made from

No maker publishes a drawing of the helmet, the mount or the shoe. Aaron, 2026-12-22: use what U.S. special operations forces use.

| Part | Source | How sure |
|---|---|---|
| Head | [NIOSH medium headform](https://3d.nih.gov/entries/3DPX-015142) by tprestero, NIH 3D, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Scaled to 57.8 cm round the forehead, smoothed, simplified and cut off at the neck. Size L of the helmet is for 56 to 59 cm | Measured on thousands of people, but one average. *Its own eyes are about 62 mm apart* |
| Shell | Ops-Core FAST SF, size L: 5.58 mm thick, covers 955 cm² ([data sheet](https://cdn.shopify.com/s/files/1/1664/1057/files/FAST_SF_Ops-Core_Data_Sheet_1.pdf)). Laid over the head at 19 mm, the thickness of the standard pad | *2 to 3 mm* |
| Brim | 13 mm above the eyebrow: the Army's manual allows no more than half an inch ([TM 10-8470-204-10](https://ciehub.info/ref/TM/10-8470-204-10_2015.pdf)), Ops-Core half an inch to an inch ([manual](https://shop.gentexcorp.com/content/fast_helmet_system_manual.pdf)). A photograph of an AN/PVS-31A being worn agrees within 2 mm | Every wearer sets it. The checks try 13, 19 and 25 mm |
| Mount, outer size and travel | Wilcox G24 [data sheet](https://www.agmglobalvision.com/image/catalog/product-pdf-doc/1707847995_Wilcox-TDS271-G24-MOUNT.pdf): 101 x 66 x 61 mm, 33 mm fore and aft, 23 mm up and down, 15° of tilt. [Operator manual](https://wilcoxind.com/backend/wp-content/uploads/2021/01/Wilcox-G24-Operator-Manual.pdf): it flips up 130° | Maker's figures |
| Mount, everything else | Measured on a seller's [photographs](https://www.atomicdefense.com/collections/new-products/products/wilcox-g24) from above and from the side: hinge, arm, receiver, front plate, how far the plate leans back | *1 mm on the mount, 2 to 3 mm for where it stands on the helmet* |
| Shoe, Wilcox 51700G01 | Measured on a seller's [photographs](https://www.hcctac.com/products/bnvd-dovetail-shoe); the seller gives 25.4 mm between two holes and 14 g. Drawn in `../onshape/goggle.fs` | *0.5 mm.* Measure a bought one before the bridge is cut (Q-32) |
| Battery cable | Our own way: from the plug's elbow under the mount's arm (D-65) past the hinge, over the helmet, under three clips, to the corner between pack and helmet, bent no tighter than 20 mm, four times its thickness | *The bend is an estimate* |

The sellers' photographs are not in this repository.

## What it found

The first run, on model v0.8, found that the goggle could not be worn: the housing ran into the brim by up to 8 mm, and a G24 can
bring its receiver no closer than about 92 mm ahead of the eyes, while the shoe stood at 56 mm. v0.9 moved the housing, put the
pods on their own carrier and the shoe on a bridge. v0.11 brought the cameras down in front of the eyes, where the brim is out of the way, and the battery plug under the mount. The numbers of the last run are in
[docs/mechanical.md](../../docs/mechanical.md#on-the-helmet). *0 things don't fit* is the line to look for.

What it leaves out: chin strap, headset, the goggle's play in the mount, and other heads. The [printed goggle](../try-on/README.md) on the real helmet
answers those (Q-32).

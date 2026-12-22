# The goggle on a helmet

A head, the helmet and the mount as 3D reference parts, to see whether the goggle fits them: `docs/viewer/helmet.glb`.
They are for looking at and for checking clearance. Nothing here is made.

```bash
python3 mechanical/helmet/helmet.py head.stl     # write docs/viewer/helmet.glb
python3 mechanical/helmet/helmet.py --check      # the room between the goggle and the helmet, mount and head
```

## What it is made from

| Part | Source | How sure |
|---|---|---|
| Head | [NIOSH medium headform](https://3d.nih.gov/entries/3DPX-015142) by tprestero, NIH 3D, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Scaled to a head of 57.8 cm, smoothed, simplified and cut off at the neck | Measured from thousands of people, but one average |
| Shell | Ops-Core FAST SF, size L: 5.58 mm thick, covers 955 cm² ([data sheet](https://cdn.shopify.com/s/files/1/1664/1057/files/FAST_SF_Ops-Core_Data_Sheet_1.pdf)). Laid over the head at 19 mm, the thickness of the standard pad. No maker publishes a drawing | *A few millimetres* |
| Brim | 13 mm above the eyebrow: the Army's manual allows no more than half an inch ([TM 10-8470-204-10](https://ciehub.info/ref/TM/10-8470-204-10_2015.pdf)), Ops-Core half an inch to an inch ([manual](https://shop.gentexcorp.com/content/fast_helmet_system_manual.pdf)) | Every wearer sets it |

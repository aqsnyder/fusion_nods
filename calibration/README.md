# Calibration

Measures a finished goggle by photographs through its eyepieces and works out the data that belong to it, so that both eyes and the heat line up. What it takes,
how it goes and what came out of the trial: [Calibration](https://aqsnyder.github.io/fusion_nods/calibration.html) (D-94).

| File | What it is |
|---|---|
| `centre.py` | Before that: says from photographs of the cross how to push an eyepiece's lenses to the middle of the ring that turns them (D-127). `centre.json` holds what came out of its own trial, `centre.py --trial` |
| `align.py` | Finds the dots on the photographs, says how far everything appears from where it is, and writes what the goggle needs. `firmware/tools/calibration.py` makes the goggle's calibration from that |
| `board.toml` | The sizes of board, stand and small cameras. When the real ones differ, change them here |
| `sim.py` | The trial. It makes up goggles whose parts sit crooked, photographs them, has `align.py` correct them, and photographs them again |
| `results.json` | What came out of it, with every word that `align.py` said |

After a change here, in `gateware/model`, in `gateware/sim/scene.py` or in `firmware/tools/calibration.py`:

```bash
pip install -r calibration/requirements.txt
python3 calibration/sim.py            # 5 min on four cores. Also draws the pictures for the page
python3 calibration/sim.py --check    # do the results belong to the programs as they are now?
python3 calibration/centre.py --trial            # 1 min. After a change to centre.py, align.py or sim.py
python3 calibration/centre.py --trial --check
```

It fails when a goggle comes out worse than DSP-6 and REG-1 ask for, when `align.py` calls a bad one good, and when it doesn't notice a wrong photograph.
The drawing of the stand on the page, `docs/assets/img/calibration/stand.svg`, was made by hand from `board.toml`.

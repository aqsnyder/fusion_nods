# MCAD to ECAD handoff

One set of files per board, exported from a named Onshape version:

| File | What it holds |
|---|---|
| `<board>_outline.dxf` | Board outline and cut-outs |
| `<board>_interface.json` | Onshape version id, origin, mounting holes, connector positions and orientations, keep-outs, height limits each side |

The board session applies these to the KiCad board before placement. After layout, the board's STEP is checked
in Onshape and both version ids (Onshape version, board git commit) are recorded here.

Nothing is exported yet. Board C's outline is set by the Boson's mounting pattern and the bench mount; until
that exists in Onshape, the board session takes the dimensions from the FLIR mechanical drawing and records
them here.

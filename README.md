# fusion_nods

A head-mounted goggle that overlays long-wave thermal imagery on digital low-light imagery, built from
commercially available parts for personal use.

## Status

Front-end study, nothing built yet.

## Documents

- [Architecture and component selection study](docs/01-architecture-study.md): system architecture, candidate
  parts, latency, optics, power, mass, cost, export control, board partition.

## Planned layout

```
docs/   studies, budgets, calibration and test procedures
hw/     KiCad projects, one folder per board (main, sensor, thermal adapter, display, battery, UI)
fpga/   gateware
fw/     microcontroller firmware
mech/   exports and notes from the Onshape document
```

## Export control

A 30/60 Hz thermal core and any device built around it are controlled under the US Export Administration
Regulations. Do not ship or carry the hardware outside the United States without a licence. See section 12 of
the study.

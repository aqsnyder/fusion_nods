# Gateware

The FPGA design for the Efinix Titanium Ti180 (J484), built with Efinity. It owns every pixel from the sensors
to the panels. Not started. Design notes: [docs/processing.md](../docs/processing.md).

## Planned layout

```text
gateware/
  rtl/            synthesizable source, one folder per block
    csi2_rx/        IMX585 receive, crop, bin
    lens_map/       scale and lens correction for each eye, per colour, from a few camera rows
    correct/        black level, defect, fixed pattern, gain, tone LUT
    tnr/            temporal noise reduction (LPDDR4 frame store)
    thermal/        Boson parallel capture, frame buffer, AGC or CLAHE, upscale, warp
    fusion/         blend modes and symbology
    dsi_tx/         MIPI DSI transmit, two ports per screen
    genlock/        display and thermal sync from sensor timing
    regs/           register map shared with the firmware
  sim/            testbenches and test vectors
  boards/
    ti180-devkit/   constraints and Efinity project for the TI180J484C-DK (prototype)
    main-board/     constraints and Efinity project for board A
  docs/           register map, timing diagrams
```

## Rules

- No frame buffer in the low-light path to the display (LAT-3).
- The register map is one source file that generates both the RTL and the firmware header.
- Each block has a simulation that runs in CI before it is used on hardware.
- Keep the two-eye design building from the start, so a resource problem on the Ti180 shows early (Q-15).
- On board A, set the memory's terminations and drive strengths in Efinity [as calculated](../hw/main-board/README.md#the-memory-lines-at-full-speed). The terminations start switched off.

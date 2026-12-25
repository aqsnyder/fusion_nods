// The lines that switch the cameras, the screens, the thermal core and the lights. No input of a camera may stand above the camera's own
// supply, so its reset, its clock and everything else wait until that is there, in the order that its maker asks for, and go down before
// it. This doesn't depend on the firmware.
module lines
  import regs_pkg::*;
(
  input  logic        clk, rst,
  input  regs_t       r,
  input  logic        running,              // the frame's clock runs
  input  logic [21:0] t,                    // and stands there
  input  logic [11:0] cam_y,                // rows since the cameras' last sync
  output logic [1:0]  hush,                 // no message to this camera may begin now
  output logic [1:0]  cam_en, cam_xclr, cam_inck,   // left, right: supplies on, out of reset, clock of 37.125 MHz
  output logic [1:0]  cam_ready,            // the other lines may be used
  output logic [1:0]  scr_en, scr_run,      // supplies on, out of reset
  output logic        core_reset,           // pull the thermal core's reset down
  output logic        flood, spot,          // lights on
  output logic        irq                   // to the microcontroller, high for 1.7 us
);
  logic [1:0] quarter;
  always_ff @(posedge clk) quarter <= quarter + 2'd1;

  for (genvar e = 0; e < 2; e++) begin : camera
    logic [24:0] age;                       // clocks since it went on or off, up to CAM_WAIT
    logic [12:0] after;                     // and since it left its reset
    logic        waited;
    assign waited = age >= r.cam_wait;
    always_ff @(posedge clk) begin
      if (rst || (cam_en[e] && !r.lines[e])) {cam_en[e], age, after} <= '0;
      else if (!waited) age <= age + 25'd1;
      else if (!cam_en[e]) begin            // its supplies are down since a while
        cam_en[e] <= r.lines[e];
        if (r.lines[e]) age <= '0;
      end else if (!(&after)) after <= after + 13'd1;
      cam_xclr[e]  <= !rst && cam_en[e] && r.lines[e] && waited;
      cam_inck[e]  <= !rst && cam_en[e] && r.lines[e] && after[12:8] != 0 && quarter[1];        // 1.7 us later
      cam_ready[e] <= !rst && cam_en[e] && r.lines[e] && &after;        // 55 us later
    end
  end

  // A camera that runs takes over what it was told from the third to the fifth row after its sync, and may not be spoken to then. So no
  // message to it begins from the interrupt before the sync until eight rows after it
  logic soon;
  assign hush = {2{soon}} & r.ctrl[5:4];
  always_ff @(posedge clk)
    if (!running || cam_y == 12'd8) soon <= 1'b0;
    else if (t == r.irq_at) soon <= 1'b1;

  logic [21:0] n;
  always_ff @(posedge clk) begin
    scr_en     <= rst ? 2'b00 : r.lines[3:2];
    scr_run    <= rst ? 2'b00 : r.lines[5:4] & r.lines[3:2];
    core_reset <= !rst && r.ctrl[6] && r.lines[6];
    n          <= !running || t == 0 || n + 22'd1 >= r.lamp_every ? '0 : n + 22'd1;
    flood      <= running && n < r.flood_on;
    spot       <= running && n < r.spot_on;
    irq        <= running && t >= r.irq_at && t < r.irq_at + 22'd256;
  end
endmodule

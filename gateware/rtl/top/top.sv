// The picture path with the microcontroller's SPI in front of it. This is what goes into the FPGA, between Efinix's MIPI cores.
module top (
  input  logic         clk, rst,            // 148.5 MHz
  input  logic         sck, cs_n, mosi,
  output logic         miso,
  output logic [1:0]   cam_xvs, cam_xhs,    // left, right. Low for the first clocks of a frame and row, and low while a camera is off:
                                            // no input of the sensor may stand above its supply
  input  logic [1:0]   cam_frame, cam_row, cam_valid,
  input  logic [1:0][47:0] cam_px,
  output logic         core_sync,           // to the thermal core, high for 1.7 us; low while it is off
  input  logic         heat_clk, heat_vsync, heat_valid,
  input  logic [15:0]  heat_data,
  output logic [1:0]   scr_vs, scr_hs, scr_valid,
  output logic [1:0][1:0][2:0][7:0] scr_px
);
  logic        we, vs, hs, heat_sync;
  logic [2:0]  power;
  logic [19:0] a;
  logic [31:0] d, q;
  spi host (.clk, .rst, .sck, .cs_n, .mosi, .miso, .we, .a, .d, .q);
  goggle path (.clk, .rst, .we, .a, .d, .q, .cam_vs(vs), .cam_hs(hs), .cam_frame, .cam_row, .cam_valid, .cam_px, .power,
    .heat_sync, .heat_clk, .heat_vsync, .heat_valid, .heat_data, .scr_vs, .scr_hs, .scr_valid, .scr_px, .o_valid(), .o_ok());
  always_ff @(posedge clk) begin
    cam_xvs   <= rst ? 2'b00 : power[1:0] & {2{!vs}};
    cam_xhs   <= rst ? 2'b00 : power[1:0] & {2{!hs}};
    core_sync <= !rst && power[2] && heat_sync;
  end
endmodule

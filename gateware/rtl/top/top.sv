// The picture path with the microcontroller's SPI in front of it. This is what goes into the FPGA, between Efinix's MIPI cores.
module top (
  input  logic         clk, rst,            // 148.5 MHz
  input  logic         sck, cs_n, mosi,
  output logic         miso,
  output logic         cam_xvs, cam_xhs,
  input  logic [1:0]   cam_frame, cam_row, cam_valid,
  input  logic [1:0][47:0] cam_px,
  output logic         heat_sync,
  input  logic         heat_clk, heat_vsync, heat_valid,
  input  logic [15:0]  heat_data,
  output logic [1:0]   scr_vs, scr_hs, scr_valid,
  output logic [1:0][1:0][2:0][7:0] scr_px
);
  logic        we;
  logic [19:0] a;
  logic [31:0] d, q;
  spi host (.clk, .rst, .sck, .cs_n, .mosi, .miso, .we, .a, .d, .q);
  goggle path (.clk, .rst, .we, .a, .d, .q, .cam_xvs, .cam_xhs, .cam_frame, .cam_row, .cam_valid, .cam_px,
    .heat_sync, .heat_clk, .heat_vsync, .heat_valid, .heat_data, .scr_vs, .scr_hs, .scr_valid, .scr_px, .o_valid(), .o_ok());
endmodule

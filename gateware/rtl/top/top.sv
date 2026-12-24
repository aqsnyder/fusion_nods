// All of it: the picture path, the microcontroller's SPI in front of it, and the slow lines that switch and set up the cameras, the
// screens, the thermal core and the lights. This is what goes into the FPGA, between Efinix's MIPI cores and its memory controller.
module top
  import goggle_pkg::*, regs_pkg::*;
(
  input  logic         clk, rst,            // 148.5 MHz
  input  logic         sck, cs_n, mosi,     // the microcontroller
  output logic         miso, irq,
  input  logic         uart_rx,             // its serial line for the thermal core
  output logic         uart_tx,

  // Cameras: left, right. All of these lines are low while a camera is off, and nobody pulls at its I2C
  output logic [1:0]   cam_en, cam_xclr, cam_inck, cam_xvs, cam_xhs,
  input  logic [1:0]   cam_valid,           // from the CSI-2 receivers, see csi_rx/row_in.sv
  input  logic [1:0][5:0]  cam_type,
  input  logic [1:0][63:0] cam_data,

  output logic         core_on,             // Thermal core. The next three lines are undriven while this is low
  output logic         core_sync, core_sin, core_reset,     // sync, high for 1.7 us; serial line; reset, which is only ever pulled down
  input  logic         core_sout,
  input  logic         heat_clk, heat_vsync, heat_valid,
  input  logic [15:0]  heat_data,

  output logic [1:0]   pod_en, pod_rst_n,   // Screens: left, right
  output logic [1:0]   scr_vs, scr_hs, scr_valid,           // to the DSI transmitters
  output logic [1:0][1:0][2:0][7:0] scr_px,

  input  logic [3:0]   scl, sda,            // I2C: left and right camera, left and right screen
  output logic [3:0]   scl_low, sda_low,    // pull down

  output logic         flood, spot,         // lights

  output logic [1:0]        ar_valid, r_ready, aw_valid, w_valid, b_ready,      // LPDDR4: a port of the memory controller for each eye, 512 bits
  output logic [1:0][32:0]  ar_addr, aw_addr,
  output logic [1:0][7:0]   ar_len,         // bursts that count up, in words of 64 bytes, less one. Written is one word at a time, all bytes of it
  output logic [1:0][511:0] w_data,
  input  logic [1:0]        ar_ready, r_valid, r_last, aw_ready, w_ready, b_valid,
  input  logic [1:0][511:0] r_data
);
  logic        we, vs, hs, heat_sync, running;
  logic [19:0] a;
  logic [21:0] now;
  logic [11:0] cam_y;
  logic [1:0]  hush;
  logic [31:0] d, q, q_path, q_lines;
  regs_t       r;
  spi host (.clk, .rst, .sck, .cs_n, .mosi, .miso, .we, .a, .d, .q);

  logic [1:0][23:0] ar_at, aw_at;
  logic [1:0][2:0]  words;
  goggle path (.clk, .rst, .we, .a, .d, .q(q_path), .settings(r), .running, .now, .cam_vs(vs), .cam_hs(hs), .cam_y, .cam_valid, .cam_type, .cam_data,
    .heat_sync, .heat_clk, .heat_vsync, .heat_valid, .heat_data, .scr_vs, .scr_hs, .scr_valid, .scr_px,
    .ar_valid, .r_ready, .aw_valid, .w_valid, .ar_addr(ar_at), .aw_addr(aw_at), .ar_len(words), .w_data,
    .ar_ready, .r_valid, .r_last, .aw_ready, .w_ready, .b_valid, .r_data, .o_valid(), .o_ok());
  for (genvar e = 0; e < 2; e++) begin : port
    assign ar_addr[e] = {8'd0, 1'(e), ar_at[e]};                // 16 MB for each eye
    assign aw_addr[e] = {8'd0, 1'(e), aw_at[e]};
    assign ar_len[e]  = {5'd0, words[e]};
    assign b_ready[e] = 1'b1;
  end

  logic [1:0]      ready, use_cam;          // a camera's lines work, and fall in the same clock as its supplies are switched off
  logic [9:0]      waiting;
  logic [3:0][7:0] refused;
  logic [31:0]     got;
  assign use_cam = ready & r.lines[1:0];
  lines switches (.clk, .rst, .r, .running, .t(now), .cam_y, .hush, .cam_en, .cam_xclr, .cam_inck, .cam_ready(ready), .scr_en(pod_en), .scr_run(pod_rst_n),
    .core_reset, .flood, .spot, .irq);
  i2c slow (.clk, .rst, .quarter(r.i2c_quarter), .put(we && a[19:16] == T_I2C), .word(d[15:0]), .on({pod_en, use_cam}), .hush({2'b00, hush}), .scl, .sda, .scl_low, .sda_low,
    .waiting, .refused, .got);

  // The microcontroller talks to the thermal core straight through
  logic [1:0] rx, tx;
  assign core_sin = rx[1];
  assign uart_tx  = tx[1];
  logic from_lines;
  assign q = from_lines ? q_lines : q_path;
  always_ff @(posedge clk) begin
    core_on   <= !rst && r.ctrl[6];
    core_sync <= !rst && r.ctrl[6] && heat_sync;
    cam_xvs   <= rst ? 2'b00 : r.ctrl[5:4] & use_cam & {2{!vs}};
    cam_xhs   <= rst ? 2'b00 : r.ctrl[5:4] & use_cam & {2{!hs}};
    rx        <= {rx[0], uart_rx};
    tx        <= {tx[0], core_sout || !core_on};
    from_lines <= a[3:0] >= 4'(S_I2C_WAITING) && a[3:0] <= 4'(S_I2C_REFUSED);
    case (a[1:0])
      2'(S_I2C_WAITING): q_lines <= {14'd0, ready, 6'd0, waiting};
      2'(S_I2C_READ):    q_lines <= got;
      default:           q_lines <= refused;
    endcase
  end
endmodule

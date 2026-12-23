// The whole picture path: two cameras and the thermal core in, two screens out. The MIPI receivers and transmitters are Efinix's
// own cores and stand outside.
module goggle
  import goggle_pkg::*, regs_pkg::*;
(
  input  logic         clk, rst,            // 148.5 MHz
  input  logic         we,                  // registers and tables: a word d for address a; q answers a clock later
  input  logic [19:0]  a,
  input  logic [31:0]  d,
  output logic [31:0]  q,

  output logic         cam_xvs, cam_xhs,    // to both cameras
  input  logic [1:0]   cam_frame, cam_row, cam_valid,       // left, right
  input  logic [1:0][47:0] cam_px,

  output logic         heat_sync,           // to the thermal core
  input  logic         heat_clk, heat_vsync, heat_valid,
  input  logic [15:0]  heat_data,

  output logic [1:0]   scr_vs, scr_hs, scr_valid,   // left, right: frame begins, row begins, pixels
  output logic [1:0][1:0][2:0][7:0] scr_px,         // by eye, half of the screen and colour

  output logic [1:0]   o_valid, o_ok        // for the tests
);
  regs_t r;
  always_ff @(posedge clk)
    if (rst) r <= DEFAULTS;
    else if (we && a[19:16] == 4'd0) r <= put(r, a[15:0], d);

  logic [21:0] t;
  logic        still;
  assign still = rst || !r.ctrl[0];
  genlock timing (.clk, .rst(still), .frame(r.frame), .cam_at(r.cam_at), .heat_at(r.heat_at), .cam_row(r.cam_row),
    .t, .cam_xvs, .cam_xhs, .heat_sync);

  // Heat
  logic        c_valid, c_first, c_row, g_valid, g_first, g_row, alive, ready, late;
  logic [15:0] c_px;
  logic [7:0]  g_px;
  logic [1:0][11:0] heat_at;
  logic [1:0][7:0]  heat_word;
  logic [1:0][31:0] heat;
  capture core (.pclk(heat_clk), .vsync(heat_vsync), .valid(heat_valid), .data(heat_data), .clk, .rst,
    .o_valid(c_valid), .o_first(c_first), .o_row(c_row), .o_px(c_px), .alive);
  agc spread (.clk, .rst, .plateau(r.plateau), .even(r.even), .fixed(r.ctrl[3]), .lo(r.agc_lo), .shift(r.agc_shift), .alive, .ready,
    .i_valid(c_valid), .i_first(c_first), .i_row(c_row), .i_px(c_px), .o_valid(g_valid), .o_first(g_first), .o_row(g_row), .o_px(g_px));
  heat_layer layer (.clk, .rst, .tab_u(we && a[19:16] == T_HEAT && !a[0]), .tab_v(we && a[19:16] == T_HEAT && a[0]), .tab_a(a[10:1]), .tab_d(d[19:0]),
    .trim_u({r.heat_right[15:0], r.heat_left[15:0]}), .trim_v({r.heat_right[31:16], r.heat_left[31:16]}),
    .on(r.ctrl[1] && ready), .outline(r.ctrl[2]), .limit(r.limit),
    .i_valid(g_valid), .i_first(g_first), .i_row(g_row), .i_px(g_px),
    .cam_frame(cam_frame[0] && cam_row[0]), .cam_row(cam_row[0]), .r_at(heat_at), .r_word(heat_word), .r_heat(heat), .late);

  for (genvar e = 0; e < 2; e++) begin : side
    logic        mine, prepare, draw, send;
    logic [10:0] next, row, send_row;
    screen_rows rows (.clk, .rst(still), .t, .at(e == 0 ? r.scr_left : r.scr_right), .scr_row(r.scr_row), .out_after(r.out_after),
      .vs(scr_vs[e]), .prepare, .next, .draw, .send, .row, .send_row);
    assign scr_hs[e] = send;
    assign mine = we && (a[19:16] == T_LENS ? a[13] : a[19:16] == T_STORE ? a[8] : a[10]) == 1'(e);
    eye path (.clk, .rst, .we(mine), .block(a[19:16]), .a(a[12:0]), .d(d[19:0]), .r, .trim(e == 0 ? r.trim_left : r.trim_right),
      .cam_frame(cam_frame[e]), .cam_row(cam_row[e]), .cam_valid(cam_valid[e]), .cam_px(cam_px[e]),
      .heat_at(heat_at[e]), .heat_word(heat_word[e]), .heat(heat[e]), .prepare, .draw, .send, .next, .row, .send_row,
      .scr_valid(scr_valid[e]), .scr_px(scr_px[e]), .o_valid(o_valid[e]), .o_ok(o_ok[e]), .o_c(), .o_g());
  end

  // What the microcontroller can read: frames drawn, times that a thermal row came too late, and whether the core is alive
  logic [31:0] frames, lates;
  always_ff @(posedge clk) begin
    if (rst) begin
      frames <= '0;
      lates  <= '0;
    end else begin
      if (scr_vs[0]) frames <= frames + 32'd1;
      if (late)   lates  <= lates + 32'd1;
    end
    case (a[1:0])
      2'd0: q <= frames;
      2'd1: q <= lates;
      2'd2: q <= 32'(alive);
      default: q <= 32'h464e4f44;           // "FNOD"
    endcase
  end
endmodule

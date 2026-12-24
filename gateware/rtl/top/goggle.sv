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

  output regs_t        settings,            // the registers and the frame's clock, for the lines round the picture path
  output logic         running,
  output logic [21:0]  now,

  output logic         cam_vs, cam_hs,      // to both cameras: a frame begins, a row begins
  input  logic [1:0]   cam_frame, cam_row, cam_valid,       // left, right
  input  logic [1:0][47:0] cam_px,

  output logic         heat_sync,           // to the thermal core
  input  logic         heat_clk, heat_vsync, heat_valid,
  input  logic [15:0]  heat_data,

  output logic [1:0]   scr_vs, scr_hs, scr_valid,   // left, right: frame begins, row begins, pixels
  output logic [1:0][1:0][2:0][7:0] scr_px,         // by eye, half of the screen and colour

  output logic [1:0]   ar_valid, r_ready, aw_valid, w_valid,         // to the LPDDR4, AXI4: a port of the memory controller for each eye
  output logic [1:0][23:0]  ar_addr, aw_addr,
  output logic [1:0][2:0]   ar_len,
  output logic [1:0][511:0] w_data,
  input  logic [1:0]   ar_ready, r_valid, r_last, aw_ready, w_ready, b_valid,
  input  logic [1:0][511:0] r_data,

  output logic [1:0]   o_valid, o_ok        // for the tests
);
  regs_t r;
  always_ff @(posedge clk)
    if (rst) r <= DEFAULTS;
    else if (we && a[19:16] == 4'd0) r <= put(r, a[15:0], d);

  logic [21:0] t;
  logic        still, soon, vs;
  assign still = rst || !r.ctrl[0];
  genlock timing (.clk, .rst(still), .frame(r.frame), .cam_at(r.cam_at), .heat_at(r.heat_at), .cam_row(r.cam_row),
    .t, .soon, .cam_vs(vs), .cam_hs, .heat_sync);
  assign {settings, running, now} = {r, !still, t};

  // Camera pictures, counted from when the cameras are told to begin, or would be if they weren't still exposing
  logic        was, begins, sends;
  logic [1:0]  over, safe;
  logic [31:0] picture;
  exposure longer (.clk, .rst(still), .soon, .picture(picture[3:0]), .hold(r.hold), .safe(&safe), .sends, .over);
  assign cam_vs = vs && sends;
  assign begins = vs && !was;
  always_ff @(posedge clk) begin
    was <= vs;
    if (rst) picture <= '0;
    else if (begins) picture <= picture + 32'd1;
  end

  // Heat
  logic        c_valid, c_first, c_row, g_valid, g_first, g_row, h_valid, h_first, h_row, alive, ready, late;
  logic [15:0] c_px;
  logic [7:0]  g_px, h_px;
  logic [1:0]       row_frame, row_begins;
  logic [1:0][30:0] light;
  logic [1:0][11:0] heat_at;
  logic [1:0][7:0]  heat_word;
  logic [1:0][31:0] heat;
  capture core (.pclk(heat_clk), .vsync(heat_vsync), .valid(heat_valid), .data(heat_data), .clk, .rst,
    .o_valid(c_valid), .o_first(c_first), .o_row(c_row), .o_px(c_px), .alive);
  agc spread (.clk, .rst, .plateau(r.plateau), .even(r.even), .fixed(r.ctrl[3]), .lo(r.agc_lo), .shift(r.agc_shift), .alive, .ready,
    .i_valid(c_valid), .i_first(c_first), .i_row(c_row), .i_px(c_px), .o_valid(g_valid), .o_first(g_first), .o_row(g_row), .o_px(g_px));
  fade edges (.clk, .rst, .i_valid(g_valid), .i_first(g_first), .i_row(g_row), .i_px(g_px), .o_valid(h_valid), .o_first(h_first), .o_row(h_row), .o_px(h_px));
  heat_layer layer (.clk, .rst, .tab_u(we && a[19:16] == T_HEAT && !a[0]), .tab_v(we && a[19:16] == T_HEAT && a[0]), .tab_a(a[10:1]), .tab_d(d[19:0]),
    .trim_u({r.heat_right[15:0], r.heat_left[15:0]}), .trim_v({r.heat_right[31:16], r.heat_left[31:16]}),
    .on(r.ctrl[1] && ready), .outline(r.ctrl[2]), .limit(r.limit),
    .i_valid(h_valid), .i_first(h_first), .i_row(h_row), .i_px(h_px),
    .cam_rows(r.cam_rows), .cam_frame(row_frame[0] && row_begins[0]), .cam_row(row_begins[0]), .r_at(heat_at), .r_word(heat_word), .r_heat(heat), .late);

  logic [1:0]  good, past_late;
  for (genvar e = 0; e < 2; e++) begin : side
    logic        mine, prepare, draw, send;
    logic [10:0] next, row, send_row;
    screen_rows rows (.clk, .rst(still), .t, .at(e == 0 ? r.scr_left : r.scr_right), .scr_row(r.scr_row), .skip(r.scr_skip), .out_after(r.out_after),
      .vs(scr_vs[e]), .prepare, .next, .draw, .send, .row, .send_row);
    assign scr_hs[e] = send;
    axi_out_t    o;
    axi_in_t     i;
    assign mine = we && a[19:16] == T_SIGNS || we && (a[19:16] == T_LENS ? a[13] : a[19:16] == T_STORE || a[19:16] == T_SHIFT ? a[8] : a[10]) == 1'(e);
    assign {ar_valid[e], ar_addr[e], ar_len[e], r_ready[e], aw_valid[e], aw_addr[e], w_valid[e], w_data[e]} = o;
    assign i = {ar_ready[e], r_valid[e], r_last[e], r_data[e], aw_ready[e], w_ready[e], b_valid[e]};
    eye path (.clk, .rst, .we(mine), .block(a[19:16]), .a(a[12:0]), .d, .r, .trim(e == 0 ? r.trim_left : r.trim_right),
      .sign_place(e == 0 ? {r.sign_b_left, r.sign_a_left} : {r.sign_b_right, r.sign_a_right}), .vs(begins), .picture(picture[3:0]), .sends, .over,
      .cam_frame(cam_frame[e]), .cam_row(cam_row[e]), .cam_valid(cam_valid[e]), .cam_px(cam_px[e]),
      .row_frame(row_frame[e]), .row_begins(row_begins[e]), .heat_at(heat_at[e]), .heat_word(heat_word[e]), .heat(heat[e]), .prepare, .draw, .send, .next, .row, .send_row,
      .scr_valid(scr_valid[e]), .scr_px(scr_px[e]), .light(light[e]),
      .good(good[e]), .safe(safe[e]), .late(past_late[e]), .mem_o(o), .mem_i(i), .o_valid(o_valid[e]), .o_ok(o_ok[e]), .o_c(), .o_g());
  end

  // What the microcontroller can read, regs/status.csv
  logic [31:0] frames, lates;
  logic [23:0] past_lates;
  always_ff @(posedge clk) begin
    if (rst) begin
      frames <= '0;
      lates  <= '0;
      past_lates <= '0;
    end else begin
      if (scr_vs[0]) frames <= frames + 32'd1;
      if (late)   lates  <= lates + 32'd1;
      if (|past_late) past_lates <= past_lates + 24'd1;
    end
    case (a[2:0])
      3'(S_FRAMES): q <= frames;
      3'(S_LATE):   q <= lates;
      3'(S_ALIVE):  q <= 32'(alive);
      3'(S_LIGHT_LEFT):  q <= 32'(light[0]);
      3'(S_LIGHT_RIGHT): q <= 32'(light[1]);
      3'(S_PICTURE):  q <= picture;
      3'(S_NR_STATE): q <= {good[1], good[0], sends, over, 3'd0, past_lates};
      default: q <= 32'h464e4f44;           // "FNOD"
    endcase
  end
endmodule

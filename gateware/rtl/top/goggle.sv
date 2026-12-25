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
  output logic [11:0]  cam_y,               // rows since the frame began
  input  logic [1:0]   cam_valid,           // left, right: as Efinix's receivers give it, see csi_rx/row_in.sv
  input  logic [1:0][5:0]  cam_type,
  input  logic [1:0][63:0] cam_data,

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
  logic [11:0] cam_n;
  assign still = rst || !r.ctrl[0];
  genlock timing (.clk, .rst(still), .frame(r.frame), .cam_at(r.cam_at), .heat_at(r.heat_at), .cam_row(r.cam_row),
    .t, .soon, .cam_vs(vs), .cam_hs, .y(cam_y), .n(cam_n), .heat_sync);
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

  // What the microcontroller sets for a picture as a whole is taken over between two of them: when the last rows of one are through, and
  // before the first one of the next comes
  regs_t       told, set;
  always_ff @(posedge clk) if (still || (cam_y == 12'd32 && cam_n == 0)) told <= r;
  always_comb begin
    set = r;
    {set.black, set.hot, set.smooth, set.gain} = {told.black, told.hot, told.smooth, told.gain};
    {set.nr_most, set.nr_time_shot, set.nr_time_read} = {told.nr_most, told.nr_time_shot, told.nr_time_read};
    {set.nr_space_shot, set.nr_space_read, set.nr_lift} = {told.nr_space_shot, told.nr_space_read, told.nr_lift};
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
  logic [31:0]      core_sent;
  capture core (.pclk(heat_clk), .vsync(heat_vsync), .valid(heat_valid), .data(heat_data), .clk, .rst,
    .o_valid(c_valid), .o_first(c_first), .o_row(c_row), .o_px(c_px), .alive);
  arrival came (.clk, .rst(still), .t, .i_valid(c_valid), .i_first(c_first), .i_row(c_row), .sent(core_sent));
  agc spread (.clk, .rst, .plateau(r.plateau), .even(r.even), .fixed(r.ctrl[3]), .lo(r.agc_lo), .shift(r.agc_shift), .alive, .is_320(r.core_320), .ready,
    .i_valid(c_valid), .i_first(c_first), .i_row(c_row), .i_px(c_px), .o_valid(g_valid), .o_first(g_first), .o_row(g_row), .o_px(g_px));
  fade edges (.clk, .rst, .is_320(r.core_320), .i_valid(g_valid), .i_first(g_first), .i_row(g_row), .i_px(g_px), .o_valid(h_valid), .o_first(h_first), .o_row(h_row), .o_px(h_px));
  heat_layer layer (.clk, .rst, .tab_u(we && a[19:16] == T_HEAT && !a[0]), .tab_v(we && a[19:16] == T_HEAT && a[0]), .tab_a(a[10:1]), .tab_d(d[19:0]),
    .trim_u({r.heat_right[15:0], r.heat_left[15:0]}), .trim_v({r.heat_right[31:16], r.heat_left[31:16]}),
    .on(r.ctrl[1] && ready), .is_320(r.core_320), .outline(r.ctrl[2]), .limit(r.limit),
    .i_valid(h_valid), .i_first(h_first), .i_row(h_row), .i_px(h_px),
    .cam_rows(r.cam_rows), .cam_frame(row_frame[0] && row_begins[0]), .cam_row(row_begins[0]), .r_at(heat_at), .r_word(heat_word), .r_heat(heat), .late);

  logic [1:0]  good, past_late;
  logic [1:0][31:0] sent, taken;
  for (genvar e = 0; e < 2; e++) begin : side
    logic        i_frame, i_row, i_valid, steady;
    logic [47:0] i_px;
    row_in link (.clk, .rst(still), .r, .on(r.ctrl[4+e]), .vs(begins), .sends, .t, .y(cam_y), .n(cam_n),
      .i_valid(cam_valid[e]), .i_type(cam_type[e]), .i_data(cam_data[e]),
      .o_frame(i_frame), .o_row(i_row), .o_valid(i_valid), .o_px(i_px), .steady, .sent(sent[e]), .taken(taken[e]));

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
    eye path (.clk, .rst, .we(mine), .block(a[19:16]), .a(a[12:0]), .d, .r(set), .trim(e == 0 ? r.trim_left : r.trim_right),
      .sign_place(e == 0 ? {r.sign_b_left, r.sign_a_left} : {r.sign_b_right, r.sign_a_right}), .vs(begins), .picture(picture[3:0]), .sends, .over,
      .cam_frame(i_frame), .cam_row(i_row), .cam_valid(i_valid), .cam_px(i_px), .steady,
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
    case (a[3:0])
      4'(S_FRAMES): q <= frames;
      4'(S_LATE):   q <= lates;
      4'(S_ALIVE):  q <= 32'(alive);
      4'(S_LIGHT_LEFT):  q <= 32'(light[0]);
      4'(S_LIGHT_RIGHT): q <= 32'(light[1]);
      4'(S_PICTURE):  q <= picture;
      4'(S_NR_STATE): q <= {good[1], good[0], sends, over, 3'd0, past_lates};
      4'(S_SENT_LEFT):   q <= sent[0];
      4'(S_SENT_RIGHT):  q <= sent[1];
      4'(S_TAKEN_LEFT):  q <= taken[0];
      4'(S_TAKEN_RIGHT): q <= taken[1];
      4'(S_CORE_SENT):   q <= core_sent;
      default: q <= 32'h464e4f44;           // "FNOD"
    endcase
  end
endmodule

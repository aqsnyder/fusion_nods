// Everything between one camera and one screen.
module eye
  import goggle_pkg::*, regs_pkg::*;
(
  input  logic         clk, rst,
  input  logic         we,                  // tables of this eye
  input  logic [3:0]   block,
  input  logic [12:0]  a,
  input  logic [19:0]  d,
  input  regs_t        r,
  input  logic [31:0]  trim,

  input  logic         cam_frame, cam_row, cam_valid,       // from the CSI-2 receiver, four pixels of 12 bits
  input  logic [47:0]  cam_px,
  output logic         row_frame, row_begins,       // whole rows begin, for the heat: with row_frame the first of a picture
  output logic [11:0]  heat_at,             // the heat's place in the store, and the heat itself two clocks later
  output logic [7:0]   heat_word,
  input  logic [31:0]  heat,

  input  logic         prepare, draw, send, // from the genlock
  input  logic [10:0]  next, row, send_row,
  output logic         scr_valid,           // to the two DSI transmitters
  output logic [1:0][2:0][7:0] scr_px,

  output logic [30:0]  light,               // brightness of the camera's last picture, all pixels added up
  output logic         o_valid, o_ok,       // for the tests and the error counter: a group was drawn, and all was there for it
  output logic [1:0]   o_c,
  output logic [8:0]   o_g
);
  logic        w_frame, w_row, w_valid, f_frame, f_row, f_valid;
  logic [47:0] w_px;
  logic [31:0] f_px;
  widen whole (.clk, .rst, .on(r.ctrl[7]), .cam_row(r.cam_row), .i_frame(cam_frame), .i_row(cam_row), .i_valid(cam_valid), .i_px(cam_px),
    .o_frame(w_frame), .o_row(w_row), .o_valid(w_valid), .o_px(w_px));
  assign {row_frame, row_begins} = {w_frame, w_row};
  front corrections (.clk, .rst, .half(r.ctrl[7]), .black(r.black), .hot(r.hot), .smooth(r.smooth), .gain(r.gain),
    .tab_we(we && block == T_TONE), .tab_a(a[9:0]), .tab_d(d[7:0]),
    .i_frame(w_frame), .i_row(w_row), .i_valid(w_valid), .i_px(w_px),
    .o_frame(f_frame), .o_row(f_row), .o_valid(f_valid), .o_px(f_px));

  logic        four_valid;
  logic [9:0]  four;
  logic [30:0] sum;
  always_ff @(posedge clk) begin
    four       <= 10'(f_px[7:0]) + 10'(f_px[15:8]) + 10'(f_px[23:16]) + 10'(f_px[31:24]);
    four_valid <= f_valid;
    if (rst) {sum, light} <= '0;
    else if (f_row && f_frame) begin
      light <= sum;
      sum   <= '0;
    end else if (four_valid) sum <= sum + 31'(four);
  end

  logic [11:0]           r_row, r_last, r_col;
  logic                  r_ok;
  logic [7:0]            r_in;
  logic [7:0][31:0][7:0] r_px;
  logic [3:0][15:0][7:0] r_heat;
  row_store store (.clk, .rst, .tab_we(we && block == T_STORE), .tab_a(a[7:0]), .tab_d(d[13:0]),
    .w_frame(f_frame), .w_row(f_row), .w_valid(f_valid), .w_px(f_px), .w_at(heat_at), .w_word(heat_word), .w_heat(heat),
    .r_row, .r_last, .r_col(r_col[11:4]), .r_ok, .r_in, .r_px, .r_heat);

  logic [1:0] s_c;
  logic [5:0] s_x;
  stretch_t   s;
  mesh lens (.clk, .rst, .we_u(we && block == T_LENS && !a[0]), .we_v(we && block == T_LENS && a[0]), .wa(a[12:1]), .wd(d),
    .trim_u({3{trim[15:0]}}), .trim_v({3{trim[31:16]}}), .start(prepare), .y(next), .c(s_c), .x(s_x), .s);

  logic            m_valid, f_done;
  logic [1:0]      m_c, f_c;
  logic [8:0]      m_g, f_g;
  logic [7:0][7:0] m_px, m_heat, f_out;
  lens_map map (.clk, .rst, .start(draw), .out_valid(m_valid), .out_c(m_c), .out_g(m_g), .out_ok(o_ok), .out_px(m_px), .out_heat(m_heat),
    .s_c, .s_x, .s, .r_row, .r_last, .r_col, .r_ok, .r_in, .r_px, .r_heat);
  assign {o_valid, o_c, o_g} = {m_valid, m_c, m_g};

  fusion blend (.clk, .tab_we(we && block == T_FUSION), .tab_a(a[9:0]), .tab_d(d[15:0]),
    .i_valid(m_valid), .i_c(m_c), .i_g(m_g), .i_px(m_px), .i_heat(m_heat), .o_valid(f_done), .o_c(f_c), .o_g(f_g), .o_px(f_out));

  logic [7:0] lit;
  round_field field (.clk, .rst, .reach({r.reach_blue, r.reach_green, r.reach_red}), .start(draw), .row, .c(f_c), .g(f_g), .lit);
  logic [7:0][7:0] shown;
  always_comb for (int k = 0; k < 8; k++) shown[k] = f_out[k] & {8{lit[k]}};

  row_out link (.clk, .rst, .i_valid(f_done), .i_row(row[0]), .i_c(f_c), .i_g(f_g), .i_px(shown),
    .start(send), .row(send_row[0]), .o_valid(scr_valid), .o_px(scr_px));
endmodule

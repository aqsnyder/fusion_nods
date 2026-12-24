// One eye's noise reduction alone, with registers and tables written as in the whole design, and what decides about longer exposures.
module calm_bench
  import goggle_pkg::*, regs_pkg::*;
(
  input  logic         clk, rst, we,
  input  logic [19:0]  a,
  input  logic [31:0]  d,
  input  logic         soon,                // a picture begins with the next clock ...
  output logic         sends,               // ... and from then on this says whether the camera is to send it
  input  logic         i_frame, i_row, i_valid,
  input  logic [47:0]  i_px,
  output logic         o_frame, o_row, o_valid, good, late,
  output logic [47:0]  o_px,
  output logic         ar_valid, r_ready, aw_valid, w_valid,
  output logic [23:0]  ar_addr, aw_addr,
  output logic [2:0]   ar_len,
  output logic [511:0] w_data,
  input  logic         ar_ready, r_valid, r_last, aw_ready, w_ready, b_valid,
  input  logic [511:0] r_data
);
  regs_t      r;
  logic       vs, safe;
  logic [1:0] over;
  logic [3:0] picture;
  axi_out_t   o;
  axi_in_t    i;
  exposure longer (.clk, .rst, .soon, .picture, .hold(r.hold), .safe, .sends, .over);
  always_ff @(posedge clk) begin
    vs <= soon;
    if (rst) r <= DEFAULTS;
    else if (we && a[19:16] == 4'd0) r <= put(r, a[15:0], d);
    if (rst) picture <= '0;
    else if (vs) picture <= picture + 4'd1;
  end
  assign i = '{ar_ready: ar_ready, r_valid: r_valid, r_last: r_last, r_data: r_data, aw_ready: aw_ready, w_ready: w_ready, b_valid: b_valid};
  assign {ar_valid, ar_addr, ar_len, r_ready} = {o.ar_valid, o.ar_addr, o.ar_len, o.r_ready};
  assign {aw_valid, aw_addr, w_valid, w_data} = {o.aw_valid, o.aw_addr, o.w_valid, o.w_data};
  calm block (.clk, .rst, .on(r.ctrl[8]), .vs, .picture, .sends, .over, .steady(1'b1), .r, .tab_we(we && a[19:16] == T_SHIFT), .tab_a(a[7:0]), .tab_d(d[19:0]),
    .i_frame, .i_row, .i_valid, .i_px, .o_frame, .o_row, .o_valid, .o_px, .good, .safe, .late, .mem_o(o), .mem_i(i));
endmodule

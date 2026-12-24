// What stands behind the receiver of one camera, alone, with the frame's clock and what decides about longer exposures.
module rows_bench
  import goggle_pkg::*, regs_pkg::*;
(
  input  logic        clk, rst, we,
  input  logic [15:0] a,
  input  logic [31:0] d,
  output logic        begins, asked,        // a picture begins, and the camera is told to send it
  input  logic        i_valid,
  input  logic [5:0]  i_type,
  input  logic [63:0] i_data,
  output logic        o_frame, o_row, o_valid, steady,
  output logic [47:0] o_px,
  output logic [31:0] sent, taken
);
  regs_t       r;
  logic        still, soon, vs, was, sends;
  logic [21:0] t;
  logic [11:0] y, n;
  logic [3:0]  picture;
  assign still  = rst || !r.ctrl[0];
  assign begins = vs && !was;
  assign asked  = begins && sends && r.ctrl[4];
  always_ff @(posedge clk) begin
    was <= vs;
    if (rst) r <= DEFAULTS;
    else if (we) r <= put(r, a, d);
    if (rst) picture <= '0;
    else if (begins) picture <= picture + 4'd1;
  end
  genlock timing (.clk, .rst(still), .frame(r.frame), .cam_at(r.cam_at), .heat_at(r.heat_at), .cam_row(r.cam_row), .t, .soon, .cam_vs(vs), .cam_hs(), .y, .n, .heat_sync());
  exposure longer (.clk, .rst(still), .soon, .picture, .hold(r.hold), .safe(1'b1), .sends, .over());
  row_in rows (.clk, .rst(still), .r, .on(r.ctrl[4]), .vs(begins), .sends, .t, .y, .n, .i_valid, .i_type, .i_data,
    .o_frame, .o_row, .o_valid, .o_px, .steady, .sent, .taken);
endmodule

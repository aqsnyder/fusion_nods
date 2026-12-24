// The picture out of all that a camera sends, behind Efinix's CSI-2 receiver. An IMX585 begins every picture with a row that says how it was
// taken. Black rows follow, and round the picture itself lies a margin. What leaves here is the picture with one row more above and one
// below, which the night filter and the doubling of the night's rows need.
//
// The receiver says of what kind its data are. A new picture has begun when the FPGA has told the camera so, because nothing is under way then.
// And a new row shows in the pause before it: the link needs 964 clocks for a row of 1100 or more.
//
// When no camera is there, or none that sends, the rows come all the same, at the time when they are due, and dark: the heat is laid over them, in
// both eyes over the left one's. The first pictures after a camera's start aren't steady yet. The light meter sees them, the wearer doesn't.
module row_in
  import goggle_pkg::*, regs_pkg::*;
(
  input  logic         clk, rst,            // rst as long as no picture runs
  input  regs_t        r,
  input  logic         on,                  // the camera gets its sync
  input  logic         vs, sends,           // a picture begins, and the camera is to send it
  input  logic [21:0]  t,                   // clock of the frame
  input  logic [11:0]  y, n,                // rows since vs, and clock of the row

  input  logic         i_valid,
  input  logic [5:0]   i_type,              // CSI-2's number for this kind of data
  input  logic [63:0]  i_data,              // eight bytes, or four pixels of 12 bits, the first one in the lowest bits

  output logic         o_frame, o_row, o_valid,     // o_frame comes with the first o_row, and the first pixels of a row one clock after it or later
  output logic [47:0]  o_px,
  output logic         steady,              // this picture is to be seen, from its first row on
  output logic [31:0]  sent, taken          // SENT_LEFT and TAKEN_LEFT in regs/status.csv
);
  localparam logic [5:0] PIXELS = 6'h2c, ABOUT = 6'h12;        // RAW12, and the embedded data that say how the picture was taken

  logic        half, asked, came, due, own, fresh, valid;
  logic [5:0]  pause;                       // clocks without data, up to 32: then a new row begins
  logic [3:0]  seen;                        // pictures that it has sent since it gets its sync, up to 15
  assign half  = r.ctrl[7];
  assign valid = i_valid && on;             // a camera that is off may let its lines float
  assign due   = asked && y == 12'(CAM_FIRST - 1) && n == 0;            // by now the row about the picture and the black ones have come
  assign own   = asked && !came && y >= 12'(CAM_FIRST) && !(half && y[0]) && n < 12'd1000;       // or else the rows are our own
  assign fresh = own ? n == 0 : pause[5];
  always_ff @(posedge clk) begin
    pause <= rst ? 6'd32 : valid ? 6'd0 : pause + 6'(!pause[5]);
    if (rst) {asked, came} <= '0;
    else if (vs) {asked, came} <= {sends, 1'b0};
    else if (valid) came <= 1'b1;
    if (rst || !on) seen <= '0;
    else if (due && came && !(&seen)) seen <= seen + 4'd1;
    if (rst) steady <= 1'b0;
    else if (due) steady <= came && seen >= r.cam_skip[9:6];
  end

  // 1: which row with pixels this is, and which word of the row
  logic        px1, about1, first1;
  logic [9:0]  n1;
  logic [11:0] row;                         // all ones before the first
  logic [63:0] d1;
  always_ff @(posedge clk) begin
    px1    <= !rst && (own || (valid && i_type == PIXELS));
    about1 <= !rst && !own && valid && i_type == ABOUT;
    first1 <= fresh;
    d1     <= own ? '0 : i_data;
    if (own || valid) n1 <= fresh ? '0 : n1 + 10'd1;
    if (rst || vs) row <= '1;
    else if (fresh && (own || (valid && i_type == PIXELS))) row <= row + 12'd1;
  end

  // 2: is it one of those that are wanted? A row that lies before them has a very large number here
  logic        v2;
  logic [47:0] d2;
  logic [11:0] at, rows;
  logic [9:0]  x;
  assign at = row - 12'(r.cam_skip[3:0]);
  assign x  = n1 - 10'(r.cam_skip[5:4]);
  always_ff @(posedge clk) begin
    rows    <= (half ? {1'b0, r.cam_rows[11:1]} : r.cam_rows) + 12'd2;
    o_row   <= px1 && first1 && at < rows;
    o_frame <= px1 && first1 && at == 0;
    v2      <= px1 && at < rows && x < (half ? 10'd480 : 10'd960);
    d2      <= d1[47:0];
    o_valid <= v2;
    o_px    <= d2;
  end

  // What the microcontroller and whoever sets the goggle up can read about it
  logic [19:0] when;
  always_ff @(posedge clk) begin
    if (px1 && first1 && row == 0) when <= t[21:2];
    if (rst) sent <= '0;
    else if (vs) sent <= (asked && !came) || &row ? '0 : {when, row + 12'd1};
    if (rst || !on) taken <= '0;
    else if (about1 && &row) begin          // of each three bytes the third says nothing
      if (n1 == 10'd0) {taken[20], taken[28:24]} <= {d1[29], d1[12:8]};            // HREVERSE, WINMODE
      if (n1 == 10'd1) taken[21] <= d1[37];                                        // VREVERSE
      if (n1 == 10'd2) taken[23:22] <= d1[2:1];                                    // ADDMODE
      if (n1 == 10'd4) taken[19:0] <= {d1[43:40], d1[39:32], d1[23:16]};           // SHR0
    end
  end
endmodule

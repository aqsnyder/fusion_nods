// From the camera's numbers to brightness: black level, a night filter over 3 x 3 pixels, gain and the tone table. The picture comes in
// as whole rows of 3840 pixels, one row more at the top and at the bottom than it has. It leaves as CAM_COLS columns of eight
// bits, one row later.
module front
  import goggle_pkg::*;
(
  input  logic         clk, rst,
  input  logic [11:0]  black,
  input  logic [7:0]   smooth,              // night filter: share of each neighbour in 1/256. 0 is off, 64 is 1-2-1, 85 is flat
  input  logic [11:0]  gain,                // 4.8
  input  logic         tab_we,
  input  logic [9:0]   tab_a,
  input  logic [7:0]   tab_d,

  input  logic         i_frame, i_row, i_valid,     // i_frame comes with the first i_row
  input  logic [47:0]  i_px,
  output logic         o_frame, o_row, o_valid,
  output logic [31:0]  o_px
);
  localparam int FIRST = (3840 - CAM_COLS) / 8;     // group of four pixels where the kept columns begin

  // Rows and groups. Every stage works when a group comes in, so the groups stand side by side in it
  logic [1:0]       rows;                   // rows seen, up to two
  logic [7:0][9:0]  n;                      // n[k] is the group that stands in stage k; n[0] comes next
  logic             ce;
  assign ce = i_valid;
  always_ff @(posedge clk) begin
    o_frame <= 1'b0;
    o_row   <= 1'b0;
    if (rst) rows <= '0;
    else if (i_row) begin
      n[0]    <= '0;
      rows    <= i_frame ? 2'd0 : rows == 2'd3 ? 2'd3 : rows + 2'd1;
      o_frame <= !i_frame && rows == 2'd1;
      o_row   <= !i_frame && rows != 2'd0;
    end else if (ce) n[0] <= n[0] + 10'd1;
    if (ce) n[7:1] <= n[6:0];
  end

  // 1: black level, and beside it the two rows before
  logic [3:0][11:0] h, top, mid;
  always_ff @(posedge clk) if (ce) for (int p = 0; p < 4; p++) h[p] <= i_px[12*p +: 12] > black ? i_px[12*p +: 12] - black : '0;
  ram #(.W(96), .D(1024)) rows_ram (.wclk(clk), .we(ce && n[1] < 10'd960), .wa(n[1]), .wd({mid, h}),
    .rclk(clk), .re(ce), .ra(n[0] + 10'd1), .rd({top, mid}));

  // Night filter, 2 to 4 down and 5 to 8 across: the middle, and a share of how far its two neighbours lie from it. 12.2
  logic signed [3:0][13:0] d2;
  logic signed [3:0][22:0] q3;
  logic signed [3:0][15:0] d6;
  logic signed [3:0][24:0] q7;
  logic [3:0][11:0]        c2, c3;
  logic [3:0][13:0]        v4, v5, v6, c6, c7, s8;
  logic [11:0][13:0]       vw;
  assign vw = {v4, v5, v6};
  always_ff @(posedge clk) if (ce) begin
    v5 <= v4;
    v6 <= v5;
    c2 <= mid;
    c3 <= c2;
    c7 <= c6;
    for (int p = 0; p < 4; p++) begin
      d2[p] <= 14'(signed'({2'b0, top[p]}) + signed'({2'b0, h[p]}) - signed'({1'b0, mid[p], 1'b0}));
      q3[p] <= $signed(d2[p]) * $signed({1'b0, smooth});
      v4[p] <= 14'(signed'({1'b0, c3[p], 2'd0}) + 15'((signed'(q3[p]) + 23'sd32) >>> 6));
      c6[p] <= vw[p+4];
      d6[p] <= 16'(signed'({2'b0, vw[p+3]}) + signed'({2'b0, vw[p+5]}) - signed'({1'b0, vw[p+4], 1'b0}));
      q7[p] <= $signed(d6[p]) * $signed({1'b0, smooth});
      s8[p] <= 14'(signed'({1'b0, c7[p]}) + 15'((signed'(q7[p]) + 25'sd128) >>> 8));
    end
  end

  // Gain, then the table. Its 1024 entries are close together where it is dark
  logic [3:0][25:0] g9;
  logic [3:0][9:0]  i10;
  logic             on8, on9, on10, on11, on12;
  function automatic logic [9:0] fold(input logic [11:0] x);
    if (x < 12'd512)       fold = x[9:0];
    else if (x < 12'd1024) fold = 10'd512 + 10'(x[8:2]);
    else if (x < 12'd2048) fold = 10'd640 + 10'(x[9:3]);
    else                   fold = 10'd768 + 10'(x[10:3]);
  endfunction
  always_ff @(posedge clk) begin
    on8 <= ce && n[7] >= 10'(FIRST) && n[7] < 10'(FIRST + CAM_COLS / 4) && rows >= 2'd2;
    for (int p = 0; p < 4; p++) begin
      g9[p]  <= s8[p] * gain;
      i10[p] <= fold(|g9[p][25:22] ? 12'hfff : g9[p][21:10]);
    end
    {on9, on10, on11, on12} <= {on8, on9, on10, on11};
  end
  for (genvar p = 0; p < 4; p++) begin : tone
    ram #(.W(8), .D(1024)) t (.wclk(clk), .we(tab_we), .wa(tab_a), .wd(tab_d), .rclk(clk), .re(1'b1), .ra(i10[p]), .rd(o_px[8*p +: 8]));
  end
  assign o_valid = on12;
endmodule
